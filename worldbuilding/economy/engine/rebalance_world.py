"""Build the balanced 1942 resource and factory inputs from Atlas geography."""

import argparse
from collections import Counter, defaultdict
from math import dist
from pathlib import Path
import json

import numpy as np
from shapely import contains_xy
from shapely.geometry import Point

from atlas_resource_terrain import sample_terrain
from build_trade_atlas import BASE, HERE, SOURCE, read_json
from redistribute_resources import Allocation, geometric_audit
from resource_geography import Geography, region_geometry
from resource_profiles import FOREST, PROFILES, Profile, score_profile


OUTPUT = HERE / "1942 Balanced Economy"
PROJECT = "Pacific Command - 1942 Balanced Resources.atlas.json"
SCENARIO = "1942 Balanced Scenario.json"
CAMPAIGN_OUTPUT = HERE / "1942-1951 Campaign"
CAMPAIGN_FIELDS = (
    ("Laem Dara", "oil", 220_000, "Small onshore working in the proposed southern Rakhthai basin, serving Dara"),
    ("Nakhon Varen", "oil", 130_000, "Second small Rakhthai working along the lower east-central valley"),
    ("Dhonarvik", "oil", 230_000, "Small extension of the mapped Dhonarvik field and landing"),
    ("East Carena", "oil", 180_000, "Small onshore working in the proposed East Carena coastal basin"),
)
CAMPAIGN_RUBBER = (("Balikesar", "rubber", 6), ("Dhonarvik", "rubber", 15), ("Haukora", "rubber", 20), ("Indravati", "rubber", 14))
CAMPAIGN_WORKS = (("Kasenli", "machinery", 82_000), ("Sendaruk", "machinery", 40_000),
                  ("Seran", "machinery", 32_000), ("Port Savi", "machinery", 29_000))

FARM_PLAN = (
    ("Crownleigh", "wheat", 200), ("Fenward", "wheat", 145), ("Kettlemere", "wheat", 67),
    ("Balevan", "wheat", 68), ("Selwyn Island", "wheat", 60), ("Mereland", "wheat", 65),
    ("Crownleigh", "livestock", 117), ("Fenward", "livestock", 70), ("Balevan", "livestock", 69),
    ("Paleinshire", "livestock", 15), ("Ramang Islands", "livestock", 30),
    ("Lian Marches", "wheat", 263), ("Lanyuan", "wheat", 116), ("Qingluo", "wheat", 105),
    ("Lian Marches", "livestock", 101), ("Lanyuan", "livestock", 48), ("Qingluo", "livestock", 65),
    ("Navarograd", "wheat", 111), ("Belavanne", "wheat", 92), ("Kezh-Orda", "wheat", 83),
    ("Navarograd", "livestock", 94), ("Kezh-Orda", "livestock", 111), ("Belavanne", "livestock", 70),
    ("Indravati", "livestock", 94), ("Sundarava", "livestock", 92),
    ("Varman Basin", "cotton", 115), ("Sreva", "cotton", 96), ("Andravolo", "cotton", 115),
    ("Sriwahana", "cotton", 98), ("Bandar Sulaya", "cotton", 100), ("Nahr Sagara", "cotton", 119),
    ("Eshavara", "cotton", 98), ("Indravati", "cotton", 117), ("Kadalavai", "cotton", 65),
    ("Dar Nahrin", "cotton", 75), ("Navarati", "cotton", 62), ("Ibarava", "cotton", 87),
    ("Gunung Sariva", "livestock", 115), ("Sriwahana", "livestock", 93),
    ("Kadamar", "livestock", 76), ("Lusavara", "livestock", 86), ("Esvaran", "livestock", 94),
    ("Torghan", "livestock", 55), ("Qara Sarn", "livestock", 42), ("Gora Sahan", "livestock", 52),
    ("Vijaraya", "sugar", 52), ("Velasora", "sugar", 49), ("Rangadun", "sugar", 43),
    ("Wadi Meret", "sugar", 37), ("Sundarava", "sugar", 40), ("Sanavay", "sugar", 33),
    ("Dhonarvik", "sugar", 34), ("Pulo Rano", "sugar", 30),
    ("Kadamar", "timber", 87), ("Lusavara", "timber", 85), ("Andravolo", "timber", 89),
    ("Gunung Sariva", "timber", 87), ("Bandar Sulaya", "timber", 97), ("Velasora", "timber", 81),
    ("Nusuvara", "timber", 95), ("Shanlu", "timber", 116), ("Lethain", "timber", 70),
    ("Paleinshire", "timber", 70), ("Keshar", "timber", 83), ("Darumara", "timber", 69),
    ("Dar Mezir", "salt", 45), ("Mazralah", "salt", 61), ("Pandavara", "salt", 46),
    ("Bandar Sahl", "salt", 40), ("Pemba de Sal", "salt", 46), ("Dun Hwayeon", "salt", 34),
)

MINERAL_PLAN = (
    ("Kettlemere", "iron", 1_450_000, "Second works in the existing Kettlemere iron district"),
    ("Kalven", "iron", 950_000, "Additional production in the mapped Kalven iron district"),
    ("Araksar", "iron", 1_100_000, "Scenario extension of the Samarvani ore belt toward its domestic mills"),
    ("Dar Mezir", "salt", 740_000, "Rock-salt works in the established Dar Mezir salt basin"),
    ("Mazralah", "salt", 730_000, "Rock-salt workings inland from the established Mazralah salt districts"),
    ("Westermark", "salt", 610_000, "Supplemental workings in the established Westermark salt district"),
    ("Pemba de Sal", "salt", 540_000, "Additional production at the established Pemba de Sal salt basin"),
    ("Bandar Sahl", "salt", 460_000, "Supplemental coastal-basin workings near the existing salt pans"),
    ("Sendara", "sulfur", 480_000, "Second working in the established Seyakaran sulfur district"),
    ("Tazrimet", "sulfur", 420_000, "Opening scenario sulfur working near the Mazherani refining district"),
    ("Talungri", "sulfur", 440_000, "Opening scenario sulfur-bearing working in the Chavari mining district"),
    ("Sreva", "sulfur", 330_000, "Opening scenario sulfur-bearing working near the Sreva industrial district"),
    ("Kom Kadar", "phosphates", 750_000, "Second working in the established Kom Kadar phosphate deposit"),
    ("Ras Menkar", "phosphates", 450_000, "Additional quarry in the established Ras Menkar phosphate district"),
    ("Tamarvik", "oil", 1_200_000, "Additional wells in the existing Tamarvik field, tied to terminal capacity"),
)

FACTORIES = (
    ("Ashenford", "food", 420_000), ("Thazin", "fertilizer", 350_000), ("Ashenford", "machinery", 120_000),
    ("Zhaojing", "food", 620_000), ("Liangang", "chemicals", 440_000), ("Qingluo", "fertilizer", 330_000),
    ("Varmanapura", "textiles", 240_000), ("Kampong Rovel", "chemicals", 380_000),
    ("Banteay Arun", "machinery", 155_000), ("Kampong Rovel", "fertilizer", 275_000),
    ("Lethain", "chemicals", 390_000), ("Sagara", "chemicals", 460_000), ("Per Mara", "fertilizer", 380_000),
    ("Halivak", "chemicals", 280_000), ("Halivak", "fertilizer", 170_000),
    ("Mezir", "chemicals", 480_000), ("Alvarim", "chemicals", 380_000),
    ("Sulaya", "textiles", 260_000), ("Sulaya", "chemicals", 375_000),
    ("Thesara", "food", 340_000), ("Port Sarain", "machinery", 200_000),
    ("Nahrin", "fertilizer", 230_000),
    ("Varmanapura", "military", 48_000), ("Jinpu", "military", 30_000), ("Ashenford", "military", 31_000),
    ("Navarograd", "military", 49_000), ("Sulaya", "military", 34_000), ("Kwandara", "military", 17_000),
    ("Liangang", "machinery", 140_000), ("Vitoria", "machinery", 130_000), ("Sulaya", "machinery", 145_000),
)

WET_GRAIN = Profile("wheat", "Wet-temperate grain and root rotations", (5, 19), (750, 2100),
                    (0, 650), 420, ("Floodplain", "Fertile plains", "Cropland", "Temperate forest", "Mixed forest"),
                    "grain", 1.65, 13)
COOL_GRAIN = Profile("wheat", "Cool valley barley, oats and rye", (1, 15), (390, 1500),
                     (0, 1250), 490, ("Floodplain", "Fertile plains", "Forest steppe", "Mixed forest", "Grassland"),
                     "grain", 1.50, 12)
MANAGED_PASTURE = Profile("livestock", "Managed pasture and hay", (5, 23), (480, 2000), (0, 1050),
                          520, ("Grassland", "Fertile plains", "Forest steppe", "Temperate forest", "Mixed forest"),
                          "pasture", .37, 13)


def farmland(world, terrain, km, campaign=False):
    e = world["economy"]
    g = Geography(world, terrain, km)
    allocation = Allocation(g, e)
    for row in e["sites"]:
        if row["region_class"] not in {"agriculture", "forestry"}:
            continue
        shape = region_geometry(row)
        if shape.is_empty:
            continue
        province = row["province_id"]
        allocation.land_allocations[province].append(shape)
        y, x = g.province_cells[province]
        px, py = g.xy(y, x)
        taken = contains_xy(shape, px, py)
        allocation.used[y[taken], x[taken]] = True
    by_name = {row["name"]: pid for pid, row in g.provinces.items()}
    scores = {}
    rubber_biomes = g.in_biomes(("Rainforest", "Monsoon forest"))
    for name, commodity, area in (*FARM_PLAN, *(CAMPAIGN_RUBBER if campaign else ())):
        province = by_name[name]
        y, x = g.province_cells[province]
        px, py = g.xy(y, x)
        attrs = g.provinces[province]
        access = g.access[y, x].copy()
        if attrs.get("seatAnchor"):
            sx, sy = attrs["seatAnchor"]
            access = np.maximum(access, .68 * np.exp(-np.hypot(px - sx, py - sy) * km / 230))
        if name in {"Mereland", "Ramang Islands"}:
            access = np.maximum(access, .24 + .28 * np.exp(-g.coast_distance[y, x] / 110))
        profiles = [p for p in PROFILES if p.commodity == commodity]
        if commodity == "wheat" and attrs["owner"] in {"12A", "04B", "07A"}:
            profiles += [WET_GRAIN if attrs["owner"] == "12A" else COOL_GRAIN]
        if commodity == "livestock" and attrs["owner"] in {"12A", "04B", "07A"}:
            profiles.append(MANAGED_PASTURE)
        candidates = {}
        for profile in profiles:
            if profile not in scores:
                scores[profile] = score_profile(g, profile)
            score = scores[profile][y, x]
            selected = (score >= .42) & (access >= .15) & ~allocation.used[y, x]
            if commodity == "rubber":
                selected &= rubber_biomes[y, x]
            for i in np.flatnonzero(selected):
                cell = int(y[i]), int(x[i])
                quality = float(score[i])
                merit = .73 * quality + .22 * float(access[i]) + (.05 * float(g.valley[cell]) if commodity == "wheat" else 0)
                if merit > candidates.get(cell, (0,))[0]:
                    candidates[cell] = merit, profile, quality
        patches = allocation.append_district(province, commodity, candidates, area, minimum=3, parts=7, local=True)
        if commodity == "rubber" and not patches:
            print(f"No unallocated suitable rubber land in {name}", flush=True)
        for row in patches:
            row["id"] = "BAL-" + row["id"]
            row["production_basis"]["access_basis"] = "Atlas settlements, district seats and explicitly modeled coastal farm access"
            if commodity == "rubber":
                # Map the suitable districts while starting with only small planted estates.
                row["production_basis"]["worked_hectares"] = round(row["production_basis"]["worked_hectares"] * .14, 2)
                row["production_basis"]["method"] = "Limited opening plantation footprint within suitable jungle district"
                row["development"] = round(row["development"] * .14, 3)
                row["production_tonnes_year"] *= .14
                row["production_tonnes_year"] = round(row["production_tonnes_year"], 3)
                row["products_tonnes_year"][commodity] = row["production_tonnes_year"]
            if commodity == "livestock" and attrs["owner"] in {"12A", "04B", "05C", "02C", "10A", "11B"}:
                row["products_tonnes_year"]["wool"] = round(row["production_basis"]["worked_hectares"] * .024, 3)
    sites = []
    extractions = []
    for i, (name, c, output, evidence) in enumerate((*MINERAL_PLAN, *(CAMPAIGN_FIELDS if campaign else ())), 1):
        pid = by_name[name]
        p = g.provinces[pid]
        y, x = g.province_cells[pid]
        px, py = g.xy(y, x)
        existing = [r for r in [*e["sites"], *sites] if r["region_class"] == "geological"]
        analogues = [r for r in existing if r["province_id"] == pid and c in r["products_tonnes_year"]]
        anchor = analogues[0]["anchor"] if analogues else p.get("seatAnchor")
        if anchor is None:
            raise ValueError(f"A mineral addition needs a working locality in {name}")
        distance = np.hypot(px - anchor[0], py - anchor[1])
        suitable = g.land[y, x] & (g.relief[y, x] < 880)
        if campaign and i > len(MINERAL_PLAN):
            suitable &= (g.elevation[y, x] < 375) & (g.coast_distance[y, x] < 125)
        candidates = np.flatnonzero(suitable)
        for j in candidates[np.argsort(distance[candidates], kind="stable")]:
            point = [float(px[j]), float(py[j])]
            if g.province_shapes[pid].covers(Point(point)) and all(dist(point, row["anchor"]) >= 1.1 for row in existing):
                break
        else:
            raise ValueError(f"No distinct land site in {name}")
        identifier = f"BAL-MINE-{i:02d}"
        r = p["owner"]
        site = {"id": identifier, "kind": "resource-site", "province_id": pid, "province": name, "realm": g.nations[r]["name"],
                "realm_id": r, "commodity": c, "x": point[0], "y": point[1], "anchor": point, "rings": [],
                "geometry_type": "point", "site_name": name + " · " + e["catalog"][c]["name"] + " working",
                "region_class": "geological", "status": "operating", "abundance": 3, "development": .61,
                "production_tonnes_year": output, "products_tonnes_year": {c: output}, "profile": "Opening resource working",
                "placement_reason": evidence, "production_basis": {"method": "Fictional opening capacity estimate", "location_basis": evidence}}
        sites.append(site)
        extractions.append({k: site[k] for k in ("kind", "commodity", "province_id", "realm_id", "x", "y", "status",
                                                  "production_tonnes_year", "products_tonnes_year")} |
                           {"id": "EX-" + identifier, "region_id": identifier})
    e["sites"].extend([*allocation.sites, *sites])
    e["extraction_sites"].extend(extractions)
    audit = geometric_audit(e["sites"], g)
    if any(value for key, value in audit.items() if key != "maximum_area_difference_km2") or audit["maximum_area_difference_km2"] > .001:
        raise ValueError(f"Balanced placement did not pass the geometry audit: {audit}")
    return g, allocation.sites, sites, audit


def industry(world, g, campaign=False):
    e = world["economy"]
    recipes = {"food": {"wheat": 1.26, "salt": .014}, "machinery": {"steel": .63, "copper": .045, "rubber": .018},
               "chemicals": {"sulfur": .18, "salt": .22, "coal": .10}, "fertilizer": {"phosphates": .84, "chemicals": .11, "coal": .085},
               "textiles": {"cotton": 1.10, "chemicals": .022},
               "military": {"steel": .58, "machinery": .05, "textiles": .15}}
    for row in e["industries"]:
        c = row["commodity"]
        capacity = row.get("potential_output_tonnes_year", 0)
        if not capacity:
            continue
        original = row["potential_inputs_tonnes_year"]
        if c == "food" and original.get("fruit", 0) > capacity * .7:
            # A preserves line is smaller than the local basic mill and curing capacity.
            ratios = {"wheat": .45, "fruit": .53, "salt": .018, "sugar": .02}
        elif c == "textiles":
            fiber = "wool" if original.get("wool", 0) > capacity * .8 and row["realm_id"] in {"05C", "02C", "10A", "11B"} else "cotton"
            ratios = {fiber: 1.08, "chemicals": .023}
            if "silk" in original:
                row["optional_market_inputs"] = {"silk": capacity * .03}
        elif c == "chemicals":
            ratios = recipes[c] if row["realm_id"] not in {"01C", "02C", "05B"} else {"oil": .21, "salt": .17, "sulfur": .07}
        elif c in {"machinery", "fertilizer"}:
            ratios = recipes[c]
        elif c == "military":
            ratios = recipes[c]
            # Rubber-using product lines are one part of the aggregate supply category.
            row["optional_market_inputs"] = {"rubber": capacity * .016}
        else:
            continue
        row["potential_inputs_tonnes_year"] = {k: round(capacity * v, 3) for k, v in ratios.items()}
        row["market_recipe_revision"] = "balanced"
    city_provinces = {city["name"]: (city, pid) for pid, cities in g.cities_by_province.items() for city in cities}
    for i, (city, commodity, amount) in enumerate((*FACTORIES, *(CAMPAIGN_WORKS if campaign else ())), 1):
        if city not in city_provinces:
            raise ValueError(f"Unknown or unmapped factory settlement: {city}")
        feature, pid = city_provinces[city]
        p = g.provinces[pid]
        r = p["owner"]
        x, y = feature["pts"][0]
        e["industries"].append({"id": f"BAL-IND-{i:02d}", "city_id": feature["id"], "city": city, "x": x, "y": y,
                                "realm_id": r, "realm": g.nations[r]["name"], "province_id": pid, "province": p["name"],
                                "commodity": commodity, "capacity_tier": 3, "capacity_index": 6, "development": .64,
                                "output_tonnes_year": amount, "potential_output_tonnes_year": amount,
                                "inputs_tonnes_year": {k: round(amount * v, 3) for k, v in recipes[commodity].items()},
                                "potential_inputs_tonnes_year": {k: round(amount * v, 3) for k, v in recipes[commodity].items()},
                                "market_recipe_revision": "balanced", "capacity_used": 1, "limited_by": [],
                                **({"optional_market_inputs": {"rubber": amount * .016}} if commodity == "military" else {})})


def scenario(campaign=False):
    cfg = read_json(HERE / "1942 Public Relations.scenario.json")
    cfg.update({"name": "1942 balanced opening", "balance_rules": True, "bulk_port_factor": 1.65,
                "general_port_factor": 1.19, "tanker_port_factor": 1.85, "border_tonnes_month": 244_000,
                "bank_funding_share": .82})
    cfg["realms"] = {"12A": {"food_credit_months": 2.5}, "04B": {"food_credit_months": 2.2},
                     "07A": {"food_credit_months": 2.2}, "07B": {"food_credit_months": .8}}
    # Opening terminal investment is concentrated at mapped deep-water oil gateways.
    cfg.setdefault("ports", {}).update({
        "3b825c2d9d3840": {"monthly_tonnes": 405_000, "cargo_tonnes": {"tanker": 335_000, "bulk": 105_000, "general": 65_000}},
        "336ea68720a040": {"monthly_tonnes": 188_000, "cargo_tonnes": {"tanker": 130_000, "bulk": 77_000, "general": 60_000}},
    })
    cfg["procurement_programs"] = [
        {"id": "06A-recruitment", "realm": "06A", "kind": "army", "quantity": 20000, "first_month": 1,
         "monthly_budget": 2500000, "name": "Varmeya recruitment and training"},
        {"id": "06A-patrol", "realm": "06A", "kind": "escort", "quantity": 1, "first_month": 2,
         "monthly_budget": 4000000, "name": "Kampong Rovel escort program"},
        {"id": "12A-naval", "realm": "12A", "kind": "capital", "quantity": 1, "first_month": 3,
         "monthly_budget": 5500000, "name": "Aravela capital-ship appropriation"},
        {"id": "04B-training", "realm": "04B", "kind": "army", "quantity": 12000, "first_month": 4,
         "monthly_budget": 1800000, "name": "Zhaoren replacement training"},
    ]
    if campaign:
        cfg.update(name="Pacific Command · 1942–1951", campaign_years=10)
        cfg["policies"].extend({"name": "Seyakaran tropical rubber purchasing agreement", "seller": exporter,
                                "buyer": "03A", "commodities": ["rubber"], "tariff": .015, "preference": -.08}
                               for exporter in ("08B", "07B"))
        cfg["investment_programs"] = [
            {"id": "dara-terminal", "realm": "12B", "kind": "port", "site": "Dara", "first_month": 4,
             "monthly_budget": 480_000, "name": "Dara fuel and freight terminal"},
            {"id": "kasenli-workshop", "realm": "03A", "kind": "factory", "site": "Kasenli", "first_month": 7,
             "monthly_budget": 600_000, "name": "Kasenli machine-tool expansion"},
            {"id": "aravewaddy-yard", "realm": "12A", "kind": "yard", "site": "Aravewaddy", "first_month": 16,
             "monthly_budget": 1_000_000, "name": "Aravewaddy yard equipment"},
        ]
    return cfg


def write_resource_inputs(project, raster, output, campaign=False):
    world = next(f["world"] for f in project["frames"] if f["id"] == project["active"])
    g, farms, deposits, audit = farmland(world, raster, project["km"], campaign)
    industry(world, g, campaign)
    e = world["economy"]
    e["revision"] = "campaign-land-resources-v1" if campaign else "balanced-land-resources-v2"
    added = Counter()
    national = defaultdict(Counter)
    for row in [*farms, *deposits]:
        added.update(row["products_tonnes_year"])
        national[row["realm_id"]].update(row["products_tonnes_year"])
    e["balanced_resources"] = {"new_land_regions": len(farms), "new_deposits": len(deposits),
                               "new_factories": len(FACTORIES) + (len(CAMPAIGN_WORKS) if campaign else 0),
                               "added_capacity": {k: round(v) for k, v in added.items()},
                               "added_capacity_by_realm": {r: {k: round(v) for k, v in goods.items()} for r, goods in national.items()},
                               "geometry": audit}
    output.mkdir(parents=True, exist_ok=True)
    (output / PROJECT).write_text(json.dumps(project, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    (output / SCENARIO).write_text(json.dumps(scenario(campaign), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(e["balanced_resources"], ensure_ascii=False), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--campaign", action="store_true")
    args = parser.parse_args()
    output = args.output or (CAMPAIGN_OUTPUT if args.campaign else OUTPUT)
    project = read_json(SOURCE)
    write_resource_inputs(project, sample_terrain(BASE, project), output, args.campaign)


if __name__ == "__main__":
    main()
