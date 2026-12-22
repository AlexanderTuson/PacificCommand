"""Rebuild the active 1942 Atlas economy from its encoded local geography."""

import argparse
from collections import Counter, defaultdict
from copy import deepcopy
from dataclasses import asdict
from functools import cached_property
import hashlib
import heapq
import json
import math
from pathlib import Path

import numpy as np
from scipy import ndimage
from shapely import STRtree, contains_xy, union_all
from shapely.geometry import LineString, Point
from shapely.ops import nearest_points

from atlas_resource_terrain import sample_terrain
from build_economic_atlas import build
from resource_balances import rebalance
from resource_geography import AREA_TOLERANCE, PILOT_PROVINCES, Geography, outline, region_geometry
from resource_profiles import PROFILES, score_profile


STAPLES = {"rice", "wheat"}
FOOD = STAPLES | {"fruit", "livestock"}
MARINE = {"fish", "pearls"}
RIVER_PILOTS = ("Ana", "Veya", "Araz", "Tirun", "Meret", "Nuka")


def largest_patch(values, target):
    """Grow a connected district along the best remaining neighboring ground."""
    if not values:
        return []
    y, x = np.asarray(list(values)).T
    origin_y, origin_x = y.min(), x.min()
    mask = np.zeros((y.max() - origin_y + 1, x.max() - origin_x + 1), dtype=bool)
    mask[y - origin_y, x - origin_x] = True
    labels, count = ndimage.label(mask)
    if count == 1:
        pending = set(values)
    else:
        groups = defaultdict(list)
        for cell, label in zip(values, labels[y - origin_y, x - origin_x]):
            groups[label].append(cell)
        best = max(groups.values(), key=lambda points: sum(sorted(
            (values[p] for p in points), reverse=True,
        )[:target]))
        pending = set(best)
    seed = max(pending, key=lambda p: (values[p], -p[0], -p[1]))
    frontier = [(-values[seed], *seed)]
    pending.remove(seed)
    chosen = []
    while frontier and len(chosen) < target:
        _, y, x = heapq.heappop(frontier)
        chosen.append((y, x))
        for point in ((y - 1, x), (y, x - 1), (y, x + 1), (y + 1, x)):
            if point in pending:
                pending.remove(point)
                heapq.heappush(frontier, (-values[point], *point))
    return chosen


class Allocation:
    def __init__(self, geography, economy):
        self.g = geography
        self.old = economy
        self.old_by_province = defaultdict(dict)
        for row in economy["sites"]:
            self.old_by_province[row["province_id"]][row["commodity"]] = row
        self.old_shapes = {row["id"]: region_geometry(row) for row in economy["sites"]}
        self.sites = []
        self.extractions = []
        self.review = []
        self.used = np.zeros(geography.shape, dtype=bool)
        self.processed = set()
        self.irrigation_cells = Counter()
        self.mine_points = []
        self.land_allocations = defaultdict(list)
        self.water_allocations = []
        self._serial = 0
        self.profiles = defaultdict(list)
        for profile in PROFILES:
            self.profiles[profile.commodity].append(profile)

    @cached_property
    def scores(self):
        return {profile: score_profile(self.g, profile) for profile in PROFILES}

    def old_site(self, province, commodity):
        return self.old_by_province[province].get(commodity)

    def current_site(self, province, commodity):
        return any(row["province_id"] == province and
                   (row["commodity"] == commodity or commodity in row.get("products_tonnes_year", {}))
                   for row in self.sites)

    def defer(self, row, reason, **extra):
        self.review.append({
            "site_id": row["id"], "province_id": row["province_id"], "province": row["province"],
            "realm_id": row["realm_id"], "realm": row["realm"], "commodity": row["commodity"],
            "reason": reason, "production_tonnes_year": 0,
            "baseline_production_tonnes_year": row["production_tonnes_year"], **extra,
        })
        self.processed.add(row["id"])

    def candidates(self, province, commodity, reference=None, *, established=False):
        cells = self.g.province_cells.get(province)
        if cells is None:
            return {}
        y, x = cells
        free = ~self.used[y, x]
        access = self.g.access[y, x]
        # Readily worked land is near a mapped settlement on the same island.
        # In a legacy producing province, retain a modest capacity for access
        # represented only by the seat or by incomplete settlement data.
        access_floor = .10 if established else .19
        if commodity in {"livestock", "wool", "timber", "hardwood", "furs", "incense"}:
            access_floor *= .62
        if established and self.g.provinces[province].get("seatAnchor"):
            sx, sy = self.g.provinces[province]["seatAnchor"]
            px, py = self.g.xy(y, x)
            seat_access = np.exp(-np.hypot(px - sx, py - sy) * self.g.km / 180) * .58
            access = np.maximum(access, seat_access)
        free &= access >= access_floor
        winner = np.zeros(len(y), dtype=np.float32)
        by_profile = np.full(len(y), -1, dtype=np.int16)
        quality = np.zeros(len(y), dtype=np.float32)
        for i, profile in enumerate(self.profiles[commodity]):
            values = self.scores[profile][y, x]
            ranked = .82 * values + .18 * access
            eligible = free & (values >= (.33 if established else .43))
            if commodity in STAPLES:
                ranked += (.085 if commodity == "rice" else .04) * self.g.valley[y, x]
            better = eligible & (ranked > winner)
            winner[better] = ranked[better]
            quality[better] = values[better]
            by_profile[better] = i
        useful = by_profile >= 0
        if reference is not None and useful.any():
            px, py = self.g.xy(y[useful], x[useful])
            old_shape = self.old_shapes[reference["id"]]
            old_here = contains_xy(old_shape, px, py)
            delta = np.hypot(px - reference["x"], py - reference["y"]) * self.g.km
            winner[useful] += .115 * old_here + .075 * np.exp(-delta / 180)
        return {
            (int(y[i]), int(x[i])): (float(winner[i]), self.profiles[commodity][by_profile[i]], float(quality[i]))
            for i in np.flatnonzero(useful)
        }

    def _irrigation(self, cell, profile):
        return profile.driver == "irrigated" or (
            profile.irrigation and self.g.rain[cell] < profile.rain[0]
        )

    def _growth_values(self, candidates, province, profile):
        eligible = {}
        for cell, (score, selected, _) in candidates.items():
            if selected != profile:
                continue
            if self._irrigation(cell, profile):
                river = int(self.g.river_id[cell])
                if river < 0 or self.irrigation_cells[province, river] >= self._river_capacity(river):
                    continue
            eligible[cell] = score
        return eligible

    def _river_capacity(self, river):
        width = self.g.rivers[river].get("width", 2)
        # Proxy for 1942 conveyance and settlement capacity. It limits the
        # worked reach relative to a major river, even if many flat cells exist.
        return max(3, int((420 + 340 * width) / self.g.cell_area))

    def append_district(self, province, commodity, candidates, target, previous=None, *, minimum=2,
                        parts=2, local=False):
        g = self.g
        if not candidates or target < minimum:
            return []
        remaining = dict(candidates)
        created = []
        consumed = 0
        for _ in range(parts):
            if len(remaining) < minimum or target - consumed < minimum:
                break
            profiles = sorted({row[1] for row in remaining.values()}, key=lambda p: p.name)
            options = [
                (profile, largest_patch(self._growth_values(remaining, province, profile), target - consumed))
                for profile in profiles
            ]
            options = [(profile, cells) for profile, cells in options if len(cells) >= minimum]
            if not options:
                break
            profile, cells = max(options, key=lambda option: sum(remaining[p][0] for p in option[1]))
            # Reserve the local irrigation budget before drawing the district.
            capacities = Counter()
            valid = []
            for cell in cells:
                if self._irrigation(cell, profile):
                    river = int(g.river_id[cell])
                    key = (province, river)
                    if self.irrigation_cells[key] + capacities[key] >= self._river_capacity(river):
                        continue
                    capacities[key] += 1
                valid.append(cell)
            if len(valid) < minimum:
                break
            shape = g.polygonize(valid, g.province_shapes[province], occupied=self.land_allocations[province])
            if shape.is_empty:
                break
            y, x = (np.asarray(a) for a in zip(*valid))
            location = shape.representative_point()
            access = float(np.mean(g.access[y, x]))
            quality = float(np.mean([remaining[cell][2] for cell in valid]))
            irrigated = sum(capacities.values())
            context = self.land_context(profile, valid, province, irrigated)
            row = self.land_output(
                province, commodity, profile, shape, location, valid, access, quality,
                context, previous if not created else None, local,
            )
            self.sites.append(row)
            self.land_allocations[province].append(shape)
            self.irrigation_cells.update(capacities)
            self.used[y, x] = True
            for cell in cells:
                remaining.pop(cell, None)
            consumed += len(valid)
            created.append(row)
        if created and previous:
            self.processed.add(previous["id"])
        return created

    def identity(self, province, commodity, previous=None):
        p = self.g.provinces[province]
        self._serial += 1
        return {
            "id": previous["id"] if previous else f"REVISED-{self._serial:04}",
            "source_site_id": previous.get("source_site_id", previous["id"]) if previous else None,
            "province_id": province, "province": p["name"],
            "realm_id": p["owner"], "realm": self.g.nations[p["owner"]]["name"],
            "commodity": commodity,
        }

    def land_context(self, profile, cells, province, irrigated):
        g = self.g
        yr, xr = tuple(np.asarray(cells).T)
        near = g.river_distance[yr, xr] <= 80
        rivers = g.river_id[yr, xr][near]
        river = None
        reach = None
        if len(rivers) and len(rivers) >= len(cells) * .34:
            river = int(np.bincount(rivers).argmax())
            position = float(np.median(g.river_progress[yr, xr][g.river_id[yr, xr] == river]))
            reach = "lower" if position >= .72 else "middle" if position >= .31 else "upper"
        if irrigated:
            water = "Irrigation potential inferred from upstream moisture and a settled, low-lying reach"
        elif profile.driver == "paddy":
            water = "Seasonal rainfall and managed lowland water"
        else:
            water = "Rain-fed"
        biome = g.biomes[int(np.bincount(g.biome[yr, xr]).argmax())]
        return {
            "river": g.rivers[river]["name"] if river is not None else None,
            "river_reach": reach,
            "water_management": water,
            "biome": biome,
            "irrigated_cells": irrigated,
            "annual_temperature_c": round(float(np.mean(g.annual[yr, xr])), 1),
            "warm_season_temperature_c": round(float(np.mean(g.warm[yr, xr])), 1),
            "cold_season_temperature_c": round(float(np.mean(g.cold[yr, xr])), 1),
            "rain_mm": round(float(np.mean(g.rain[yr, xr]))),
            "elevation_m": round(float(np.median(g.elevation[yr, xr]))),
            "local_relief_m": round(float(np.median(g.relief[yr, xr]))),
            "access_km": round(float(np.median(g.access_distance[yr, xr]))),
        }

    def land_output(self, province, commodity, profile, shape, location, cells, access, quality,
                    context, previous, local):
        area = shape.area * self.g.km ** 2
        if profile.class_name == "forestry":
            worked_share = .11 + .32 * access
        elif profile.driver == "pasture":
            worked_share = .33 + .47 * access
        elif commodity in STAPLES:
            worked_share = .22 + .39 * access
        elif commodity == "fruit":
            worked_share = .12 + .29 * access
        else:
            worked_share = .16 + .43 * access
        yield_per_ha = profile.yield_per_ha * (.57 + .54 * quality)
        harvests = 1.18 if profile.driver == "paddy" and context["annual_temperature_c"] >= 22 else 1
        hectares = round(area * 100 * worked_share, 2)
        amount = round(hectares * yield_per_ha * harvests, 3)
        location_name = self.g.provinces[province]["name"]
        if base_river := context["river"]:
            location_name += f" · {context['river_reach']} {base_river}"
        if context["irrigated_cells"]:
            explanation = "Low ground close to a river backed by wetter headwaters and local settlement access."
        elif profile.driver == "paddy":
            explanation = "Warm, workable valley flats and river terraces with suitable moisture."
        elif profile.driver in {"grain", "terrace"}:
            explanation = "Suitable local climate and relatively even, drained land within reach of settlements."
        elif profile.driver in {"hills", "plantation"}:
            explanation = "The modeled warmth, rainfall, drainage and elevation fit this crop subtype."
        else:
            explanation = "The modeled vegetation, relief and access fit this use."
        mix = ""
        if local and commodity == "rice":
            mix = "Paddy rice with local pulses and edible roots on the higher margins."
        elif local and commodity == "wheat":
            mix = "Grain with local pulses and cool-season rotations."
        row = {
            **self.identity(province, commodity, previous),
            "kind": "resource-region", "geometry_type": "multi-ring", "rings": outline(shape),
            "x": location.x, "y": location.y, "anchor": list(location.coords[0]),
            "site_name": location_name + " · " + profile.name,
            "region_class": profile.class_name, "area_km2": round(area, 5),
            "status": "operating", "abundance": max(1, min(5, round(quality * 5))),
            "development": round(worked_share, 3),
            "production_tonnes_year": amount,
            "products_tonnes_year": {commodity: amount},
            "profile": profile.name, "placement_reason": explanation,
            "local_crop_mix": mix, "dominant_biome_proxy": context["biome"],
            "estimated_elevation_m_proxy": context["elevation_m"], "terrain_evidence": context,
            "production_basis": {
                "worked_hectares": hectares, "yield_tonnes_per_ha": round(yield_per_ha, 5),
                "harvests_year": harvests, "access_basis": "Modeled settlement and provincial-seat access",
                **({"method": "Raw sugar equivalent after cane processing"} if commodity == "sugar" else {}),
            },
        }
        # Wool and meat from a previously recorded mixed grazing economy are
        # estimates from the same stocking area, with only one surface footprint.
        wool = self.old_site(province, "wool")
        if commodity == "livestock" and wool and wool["id"] not in self.processed:
            row["products_tonnes_year"]["wool"] = round(hectares * .019 * (.6 + .5 * quality), 3)
            row["placement_reason"] += " Livestock and wool share the same worked pasture."
            self.processed.add(wool["id"])
        return row

    def staple_pass(self, provinces):
        for province in provinces:
            competing = []
            for commodity in ("rice", "wheat"):
                old = self.old_site(province, commodity)
                candidates = self.candidates(province, commodity, old, established=bool(old))
                if len(candidates) < (2 if old else 5):
                    continue
                rank = float(np.quantile([row[0] for row in candidates.values()], .78)) + (.14 if old else 0)
                competing.append((rank, commodity, old, candidates))
            for _, commodity, old, candidates in sorted(competing, key=lambda row: (-row[0], row[1])):
                candidates = {cell: row for cell, row in candidates.items() if not self.used[cell]}
                if old:
                    intended = old["area_km2"] / self.g.cell_area
                    target = round(max(intended * 1.55 + 10, 3))
                else:
                    target = round(len(candidates) * (.29 if commodity == "rice" else .20))
                    if commodity == "rice" and all(value[1].driver == "terrace" for value in candidates.values()):
                        target = min(target, 30)
                target = min(target, len(candidates), 240 if old else 92)
                if target >= (2 if old else 4):
                    self.append_district(province, commodity, candidates, target, old,
                                         minimum=2 if old else 4, parts=3, local=True)
        # Local orchards and pasture fill some settled margins, after cereals.
        for province in provinces:
            for commodity in ("fruit", "livestock"):
                old = self.old_site(province, commodity)
                if not old and len(self.g.cities_by_province[province]) < 2:
                    continue
                candidates = self.candidates(province, commodity, old, established=bool(old))
                if not old:
                    candidates = {p: r for p, r in candidates.items() if r[0] >= .59 and self.g.access_distance[p] <= 190}
                if old:
                    desired = old["area_km2"] / self.g.cell_area * (1.12 if commodity == "livestock" else 1)
                elif commodity == "fruit":
                    desired = min(9, len(candidates) * .055)
                else:
                    desired = len(candidates) * .13
                self.append_district(province, commodity, candidates,
                                     min(310 if commodity == "livestock" and old else 180, round(desired)), old,
                                     minimum=2 if old else 4, parts=2)

    def land_specialties(self, provinces):
        owners = defaultdict(list)
        for province in provinces:
            owners[self.g.provinces[province]["owner"]].append(province)
        candidates = [row for row in self.old["sites"] if row["province_id"] in provinces and
                      row["commodity"] in self.profiles and row["id"] not in self.processed]
        # Prioritize staple and specialized cultivated land before broad forestry.
        candidates.sort(key=lambda row: (
            row["commodity"] not in FOOD,
            row["commodity"] in {"timber", "hardwood", "furs"},
            -row["development"], row["id"],
        ))
        for old in candidates:
            if old["id"] in self.processed:
                continue
            commodity = old["commodity"]
            prior = old["province_id"]
            if commodity == "wool" and self.current_site(prior, "wool"):
                self.processed.add(old["id"])
                continue
            desired = int(round(old["area_km2"] / self.g.cell_area))
            if commodity == "sugar":
                # Older areas treated fresh cane weight as marketable sugar.
                # Only expand estates where the allocator finds qualified land.
                desired *= 3
            desired = max(2, min(210, desired))
            origin = Point(old["anchor"])
            choices = [prior, *sorted(
                [key for key in owners[old["realm_id"]] if key != prior and
                 not self.g.province_shapes[key].is_empty and not self.current_site(key, commodity) and
                 self.g.province_shapes[key].distance(origin) * self.g.km < 480],
                key=lambda key: (self.g.province_shapes[key].distance(origin), key),
            )]
            for province in choices:
                same = province == prior
                affordable = self.candidates(province, commodity, old, established=same)
                if not same:
                    affordable = {p: row for p, row in affordable.items() if row[2] >= .53}
                if self.append_district(province, commodity, affordable, desired, old,
                                        minimum=2 if same else 3, parts=2):
                    break
            else:
                self.defer(old, "No connected, accessible ground met the commodity’s climate and terrain screen.")

    def marine_locations(self, provinces):
        g = self.g
        chosen = [row for row in self.old["sites"] if row["province_id"] in provinces and
                  row["commodity"] in MARINE]
        # Rare, habitat-specific pearl beds reserve suitable water before the
        # broader fishery allocation. They still have to pass the habitat screen.
        for old in sorted(chosen, key=lambda row: (row["commodity"] != "pearls", row["id"])):
            province = old["province_id"]
            pearl = old["commodity"] == "pearls"
            radius = 70 if pearl else 175
            window = g.marine_window(province, radius)
            if window is None:
                self.defer(old, "The province has no located shoreline for a landing or fishing ground.")
                continue
            yr, xr, mask = window
            y, x = np.where(mask & g.water[yr, xr] & ~self.used[yr, xr])
            y, x = y + yr.start, x + xr.start
            px, py = g.xy(y, x)
            depth = -g.elevation[y, x]
            shelter = g.shelter[y, x]
            distance = g.coast_distance[y, x]
            if pearl:
                suitable = (depth >= 4) & (depth <= 32) & (shelter >= .23) & (distance <= 39)
                suitable &= g.sea_temperature[y, x] >= 19
                score = .48 * np.minimum(1, shelter * 2) + .52 * (1 - np.minimum(1, abs(depth - 15) / 25))
            else:
                suitable = (depth >= 3) & (depth <= 175) & (distance <= radius)
                score = .52 * (1 - np.minimum(1, abs(depth - 36) / 145)) + .18 * np.minimum(1, shelter * 2)
            harbor, harbor_xy, harbor_id = g.landing(province, old["anchor"])
            access = np.hypot(px - harbor_xy[0], py - harbor_xy[1]) * g.km
            affinity = np.hypot(px - old["x"], py - old["y"]) * g.km
            score += .36 * np.exp(-access / 110) + .14 * np.exp(-affinity / 85)
            suitable &= access <= (105 if pearl else 255)
            values = {(int(y[i]), int(x[i])): float(score[i]) for i in np.flatnonzero(suitable)}
            target = min(36 if pearl else 285, max(2, round(old["area_km2"] / g.cell_area * (.64 if pearl else .9))))
            cells = largest_patch(values, target)
            if not pearl and len(cells) < target * .5:
                occupied = set(cells)
                rest = {cell: score for cell, score in values.items() if cell not in occupied}
                cells += largest_patch(rest, target - len(cells))
            if not cells:
                self.defer(old, "No water-only footprint met the modeled depth, shelter, coastal warmth and landing-access checks.")
                continue
            local_water = g.water_shape.intersection(g.province_shapes[province].buffer(radius / g.km))
            shape = g.polygonize(cells, local_water, multipart=True, occupied=self.water_allocations)
            if shape.is_empty:
                self.defer(old, "The candidate cells did not retain enough water after coastline clipping.")
                continue
            yr2, xr2 = tuple(np.asarray(cells).T)
            self.used[yr2, xr2] = True
            point = shape.representative_point()
            average_depth = round(float(np.median(-g.elevation[yr2, xr2])), 1)
            average_shelter = float(np.mean(g.shelter[yr2, xr2]))
            area = shape.area * g.km ** 2
            use = old["development"]
            if pearl:
                profile = "Sheltered pearl bed"
                status = "operating" if (old["production_tonnes_year"] or 0) > 0 else "undeveloped"
                amount = min(old["production_tonnes_year"] or 0, .00013 * area * use)
                reason = "Sheltered, shallow, warm coastal-water proxy within reach of a landing."
                basis = "Conservative local pearl capacity scaled to the clipped bed"
            else:
                profile = "Inshore bay fishery" if average_shelter >= .24 and average_depth < 45 else (
                    "Shallow shelf fishery" if average_depth < 85 else "Outer bank fishery")
                status = "operating"
                potential = {"Inshore bay fishery": 18, "Shallow shelf fishery": 15, "Outer bank fishery": 9}[profile]
                access_factor = math.exp(-Point(harbor_xy).distance(point) * g.km / 650)
                amount = min(area * potential * use * access_factor,
                             125000 + 630000 * use * access_factor)
                reason = "A continuous bank or sheltered inshore water within the modeled local fleet’s range."
                basis = "Water-only area × habitat catch rate × landing and fleet access"
            row = {
                **self.identity(province, old["commodity"], old),
                "kind": "resource-region", "geometry_type": "multi-ring", "rings": outline(shape),
                "x": point.x, "y": point.y, "anchor": list(point.coords[0]), "profile": profile,
                "site_name": old["province"] + " · " + profile,
                "area_km2": round(area, 5), "region_class": "marine", "status": status,
                "abundance": old["abundance"], "development": use, "production_tonnes_year": round(amount, 3),
                "products_tonnes_year": {old["commodity"]: round(amount, 3)},
                "placement_reason": reason,
                "landing": harbor, "landing_city_id": harbor_id, "landing_xy": harbor_xy,
                "marine_evidence": {
                    "median_depth_m": average_depth, "coast_distance_km": round(g.land_shape.distance(point) * g.km),
                    "landing_distance_km": round(Point(harbor_xy).distance(point) * g.km),
                },
                "production_basis": {"method": basis},
            }
            self.sites.append(row)
            self.water_allocations.append(shape)
            self.processed.add(old["id"])

    def minerals(self, provinces):
        g = self.g
        pending = [row for row in self.old["sites"] if row["province_id"] in provinces and
                   row["id"] not in self.processed and row["region_class"] == "geological"]
        by_province = defaultdict(list)
        for row in pending:
            by_province[row["province_id"]].append(row)
        for province, rows in by_province.items():
            # Koruq's multiple 100%-overlapping dormant estimates establish a
            # prospect area only. Show its commodity list on one review marker.
            prospects = [row for row in rows if row["status"] == "undeveloped"]
            if len(prospects) >= 3:
                self.mineral_point(prospects[0], prospects[1:], prospect=True)
            for row in rows:
                if row["id"] in self.processed:
                    continue
                if row["commodity"] == "gas" and any(
                    oil["commodity"] == "oil" and oil["id"] not in self.processed and oil["status"] == row["status"]
                    for oil in rows
                ):
                    continue
                related = []
                if row["commodity"] == "oil":
                    for gas in rows:
                        if gas["commodity"] != "gas" or gas["id"] in self.processed or gas["status"] != row["status"]:
                            continue
                        reference = self.old_shapes[gas["id"]]
                        if reference.area and reference.intersection(self.old_shapes[row["id"]]).area >= .68 * reference.area:
                            related.append(gas)
                self.mineral_point(row, related)
            for row in rows:
                if row["id"] not in self.processed:
                    self.mineral_point(row, [])

    def mineral_point(self, old, related, *, prospect=False):
        province = old["province_id"]
        g = self.g
        within = g.province_shapes[province].intersection(self.old_shapes[old["id"]])
        original = Point(old["anchor"])
        # Keep the legacy evidence's location. Do not prospect across the map
        # based on elevation alone or put a mine where its old footprint was sea.
        if within.area < AREA_TOLERANCE:
            for row in [old, *related]:
                self.defer(row, "The earlier mineral footprint did not intersect land in its assigned province.")
            return
        nearby = g.province_cells.get(province)
        mineral_points = []
        if nearby is not None:
            px, py = g.xy(*nearby)
            distance = np.hypot(px - original.x, py - original.y)
            valid = contains_xy(within, px, py)
            for i in np.argsort(np.where(valid, distance, np.inf), kind="stable")[:35]:
                if not valid[i]:
                    break
                mineral_points.append(Point(px[i], py[i]))
        at = original if within.contains(original) else within.representative_point()
        points = [at, *mineral_points]
        point = next((point for point in points if within.covers(point) and
                      all(point.distance(other) >= .95 for other in self.mine_points)), None)
        if point is None:
            for row in [old, *related]:
                self.defer(row, "The legacy deposit had no distinct supported site within its original land footprint.")
            return
        if point.distance(original) * g.km > 180:
            for row in [old, *related]:
                self.defer(row, "Correcting the legacy marker would require inferring a deposit too far from its recorded location.")
            return
        self.mine_points.append(point)
        resources = [old, *related]
        status = "undeveloped" if prospect else old["status"]
        cofield = old["commodity"] == "oil" and bool(related) and not prospect
        amounts = {row["commodity"]: round(row["production_tonnes_year"] or 0, 3) if status == "operating" else 0
                   for row in resources}
        if old["commodity"] == "ivory":
            status = "historical stock"
            amounts = {old["commodity"]: 0}
        profile = "Unsurveyed mineral prospects" if prospect else (
            "Oil and gas operation" if cofield else self.old["catalog"][old["commodity"]]["name"] + " site")
        row = {
            **self.identity(province, old["commodity"], old),
            "kind": "resource-site", "geometry_type": "point", "rings": [],
            "x": point.x, "y": point.y, "anchor": list(point.coords[0]),
            "site_name": old["province"] + " · " + profile,
            "region_class": "geological", "status": status,
            "abundance": old["abundance"], "development": old["development"],
            "production_tonnes_year": amounts[old["commodity"]], "products_tonnes_year": amounts,
            "profile": profile,
            "placement_reason": ("The earlier commodity areas overlap and provide no distinct operating sites." if prospect else
                                 "Legacy producing locality retained as a point within its assigned land district."),
            "production_basis": {"method": "Legacy locality’s opening capacity estimate; geological limits are unsurveyed"},
        }
        if old.get("world_reserve_share_pct") is not None:
            row["world_reserve_share_pct"] = old["world_reserve_share_pct"]
        self.sites.append(row)
        self.processed.update(row["id"] for row in resources)
        if status == "operating":
            self.extractions.append({
                "id": "EX-" + old["id"], "region_id": old["id"], "kind": "resource-site",
                "commodity": old["commodity"], "province_id": province, "realm_id": old["realm_id"],
                "x": point.x, "y": point.y, "status": status,
                "production_tonnes_year": amounts[old["commodity"]], "products_tonnes_year": amounts,
            })
        elif prospect:
            for source in resources:
                self.defer(source, "Shared undeveloped province prospect. Distinct deposits require better geological evidence.",
                           prospect_id=old["id"])

    def generate(self, provinces):
        self.staple_pass(provinces)
        self.land_specialties(provinces)
        self.marine_locations(provinces)
        self.minerals(provinces)
        for row in self.old["sites"]:
            if row["province_id"] in provinces and row["id"] not in self.processed:
                self.defer(row, "The legacy record has no supported production location for this opening scenario.")


def geometric_audit(rows, geography, details=None):
    geometry = [region_geometry(row) for row in rows]
    tree = STRtree(geometry)
    collisions = defaultdict(list)
    pairs = marine_over_land = land_over_water = off_province = bad_markers = 0
    area_variance = 0
    for i, (row, shape) in enumerate(zip(rows, geometry)):
        point = Point(row["anchor"])
        province = geography.province_shapes[row["province_id"]]
        marine = row["region_class"] == "marine"
        suitable_marker = not geography.land_shape.contains(point) if marine else province.covers(point)
        if shape.is_empty:
            if row.get("geometry_type") == "point":
                bad_markers += not suitable_marker
            continue
        if not shape.is_valid or not shape.covers(point) or not suitable_marker:
            bad_markers += 1
        limit = AREA_TOLERANCE if row.get("profile") else .1 * shape.area
        on_land = shape.intersection(geography.land_shape).area
        outside = None if marine else shape.difference(province).area
        if marine:
            marine_over_land += on_land > limit
        else:
            off_province += outside > limit
            land_over_water += shape.difference(geography.land_shape).area > limit
        area_variance = max(area_variance, abs(shape.area * geography.km ** 2 - row["area_km2"]))
        for candidate in tree.query(shape, predicate="intersects"):
            j = int(candidate)
            if j > i:
                overlap = shape.intersection(geometry[j])
                if overlap.area > AREA_TOLERANCE:
                    pairs += 1
                    collisions[i].append(overlap)
                    collisions[j].append(overlap)
        if details is not None:
            cell = geography.cell(row["anchor"])
            representative_land = not geography.water[cell]
            distance = geography.river_distance[cell]
            # Evidence at the saved pin is useful even when the footprint
            # extends into different terrain or the pin is misregistered.
            details.append({
                "id": row["id"], "name": row["site_name"],
                "province": row["province"], "realm": row["realm"], "commodity": row["commodity"],
                "region_class": row["region_class"], "status": row["status"],
                "recorded_area_km2": row["area_km2"], "actual_area_km2": round(shape.area * geography.km ** 2, 3),
                "share_on_land": round(on_land / shape.area, 4),
                "share_outside_province": round(outside / shape.area, 4) if outside is not None else None,
                "marker_in_assigned_medium": bool(suitable_marker),
                "production_tonnes_year": row["production_tonnes_year"],
                "marker_terrain": {
                    "elevation_m": round(float(geography.elevation[cell]), 1),
                    "annual_temperature_c": round(float(geography.annual[cell]), 1) if representative_land else None,
                    "rain_mm": round(float(geography.rain[cell])) if representative_land else None,
                    "biome": geography.biomes[geography.biome[cell]] if representative_land else None,
                    "river_distance_km": round(float(distance), 1) if np.isfinite(distance) else None,
                    "coast_distance_km": round(float(geography.coast_distance[cell]), 1),
                    "access_distance_km": round(float(geography.access_distance[cell]), 1) if representative_land else None,
                },
            })
    if details is not None:
        by_id = {row["id"]: i for i, row in enumerate(rows)}
        for row in details:
            i = by_id[row["id"]]
            row["overlap_share"] = round(union_all(collisions[i]).area / geometry[i].area, 4) if i in collisions else 0
    return {"overlapping_pairs": pairs, "overlapping_locations": len(collisions),
            "marine_on_land": marine_over_land, "land_on_water": land_over_water,
            "land_outside_province": off_province, "invalid_or_misplaced_markers": bad_markers,
            "maximum_area_difference_km2": round(area_variance, 6)}


def river_audit(rows, geography):
    placed = [(row, region_geometry(row)) for row in rows if row["commodity"] in STAPLES]
    out = {}
    for name in RIVER_PILOTS:
        river = next(row for row in geography.rivers if row["name"] == name)
        vicinity = LineString(river["pts"]).buffer(60 / geography.km)
        found = [{"site": row["site_name"], "commodity": row["commodity"],
                  "area_within_60_km": round(shape.intersection(vicinity).area * geography.km ** 2),
                  "tonnes_year": row["production_tonnes_year"]}
                 for row, shape in placed if shape.intersection(vicinity).area > AREA_TOLERANCE]
        out[name] = found
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Atlas 1942 project with legacy economic data")
    parser.add_argument("--atlas", type=Path, required=True, help="Existing offline Atlas Economy HTML")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--pilots", action="store_true", help="Audit test provinces without building a world save")
    parser.add_argument("--chrome", type=Path)
    args = parser.parse_args()
    source_data = args.source.read_bytes()
    original = json.loads(source_data)
    project = deepcopy(original)
    frame = next(frame for frame in project["frames"] if frame["id"] == project["active"])
    if original["format"] != "Atlas" or original["version"] != 1 or frame["year"] != 1942:
        raise ValueError("Expected the active 1942 Atlas frame.")
    world = frame["world"]
    economy = world["economy"]
    if economy.get("revision"):
        raise ValueError("Use the pre-revision 1942 save as the distribution’s source.")
    terrain = sample_terrain(args.atlas, project, chrome=args.chrome)
    g = Geography(world, terrain, project["km"])
    allocation = Allocation(g, economy)
    selected = {
        id_ for id_, province in g.provinces.items()
        if not args.pilots or province["name"] in PILOT_PROVINCES
    }
    allocation.generate(sorted(selected))
    baseline_locations = []
    baseline_audit = geometric_audit(economy["sites"], g, baseline_locations)
    revised_audit = geometric_audit(allocation.sites, g)
    if any(n for field, n in revised_audit.items() if field != "maximum_area_difference_km2"):
        raise ValueError(f"The revised placement did not pass its geometry audit: {revised_audit}")
    if revised_audit["maximum_area_difference_km2"] > .001:
        raise ValueError("The encoded outlines do not match their recorded areas.")
    report = {
        "source": args.source.name,
        "baseline_geometry": baseline_audit, "revised_geometry": revised_audit,
        "baseline_locations": baseline_locations,
        "rivers_before": river_audit(economy["sites"], g), "rivers_after": river_audit(allocation.sites, g),
        "regional_examples": [row for row in allocation.sites if row["province"] in PILOT_PROVINCES],
        "review": allocation.review,
    }
    args.output.mkdir(parents=True, exist_ok=True)
    if args.pilots:
        (args.output / "resource-pilots.json").write_text(json.dumps(report, ensure_ascii=False), encoding="utf-8")
        print(json.dumps({"regions": len(allocation.sites), "audit": revised_audit,
                          "grain_districts": {key: len(value) for key, value in report["rivers_after"].items()}}))
        return
    revised = {
        **economy,
        "status": "1942 opening estimates based on Atlas terrain, habitat and settlement access",
        "revision": "terrain-resources-v1",
        "baseline_project": args.source.name,
        "baseline_sha256": hashlib.sha256(source_data).hexdigest(),
        "sites": allocation.sites, "extraction_sites": allocation.extractions,
        "unplaced_candidates": [
            {**row, "production_tonnes_year": 0} for row in economy["unplaced_candidates"]
        ],
        "unplaced_review": [
            {**row, "baseline_production_tonnes_year": row.get("production_tonnes_year", 0),
             "production_tonnes_year": 0} for row in economy["unplaced_review"]
        ] + allocation.review,
    }
    revised.update(rebalance(economy, revised))
    world["economy"] = revised
    baseline_world = next(f for f in original["frames"] if f["id"] == original["active"])["world"]
    assert {k: v for k, v in world.items() if k != "economy"} == {
        k: v for k, v in baseline_world.items() if k != "economy"
    }, "Non-economic map data changed during generation."
    report["totals_before"] = world_totals(economy)
    report["totals_after"] = world_totals(revised)
    report["counts"] = dict(Counter(row["region_class"] for row in allocation.sites))
    report["profiles"] = [asdict(profile) for profile in PROFILES]
    report["industry"] = {
        "factories": len(revised["industries"]),
        "constrained": sum(row.get("capacity_used", 1) < .999 for row in revised["industries"]),
    }
    save = args.output / "Pacific Command - 1942 Revised Resources.atlas.json"
    save.write_text(json.dumps(project, ensure_ascii=False, separators=(",", ":"), allow_nan=False) + "\n",
                    encoding="utf-8")
    build(args.atlas, save, None, args.output)
    (args.output / "Resource Distribution Audit.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({"counts": report["counts"], "geometry": revised_audit,
                      "grain_districts": {key: len(value) for key, value in report["rivers_after"].items()}}))


def world_totals(economy):
    totals = defaultdict(lambda: defaultdict(float))
    for row in economy["balances"]:
        values = totals[row["commodity"]]
        for field in ("production_tonnes_year", "total_demand_tonnes_year", "unserved_tonnes_year",
                      "indicative_exports_tonnes_year"):
            values[field] += row[field] or 0
    return {c: {key: round(v, 3) for key, v in fields.items()} for c, fields in totals.items()}


if __name__ == "__main__":
    main()
