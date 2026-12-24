"""Atlas terrain, ownership and access used to place 1942 production districts."""

from collections import defaultdict
from itertools import groupby

import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
from shapely import contains_xy, make_valid, segmentize, union_all
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import nearest_points


PILOT_PROVINCES = {
    "Andravolo", "Varman Basin", "Sreva", "Dar Mezir", "Tazrimet", "Nahravan",
    "Bandar Kemet", "Nahr Sagara", "Thesara", "Siku", "Koruq Plateau",
    "Arshavan Islands", "Kautharan Archipelago",
}
# Coordinates in the report and saved polygons use source map pixels.
# This tolerance is approximately 250 m² at the scenario's provisional scale.
AREA_TOLERANCE = 1e-5


def polygons(geometry):
    if geometry.geom_type == "Polygon":
        if not geometry.is_empty:
            yield geometry
    elif hasattr(geometry, "geoms"):
        for part in geometry.geoms:
            yield from polygons(part)


def region_geometry(row):
    geometry = Polygon()
    for ring in row.get("rings", []):
        geometry = geometry.symmetric_difference(make_valid(Polygon(ring)))
    return geometry


def outline(geometry):
    return [
        [[round(x, 8), round(y, 8)] for x, y in ring.coords]
        for part in polygons(geometry)
        for ring in [part.exterior, *part.interiors]
    ]


def soften_ring(ring):
    points = list(ring.coords)[:-1]
    return [(a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1]))
            for a, b in zip(points, points[1:] + points[:1]) for t in (.22, .78)]


class Geography:
    def __init__(self, world, fields, km):
        self.world = world
        self.km = km
        self.step = fields["step"]
        self.cell_km = self.step * km
        self.cell_area = self.cell_km ** 2
        self.biomes = fields["biomes"]
        self.biome = fields["biome"]
        self.elevation = fields["elevation"]
        self.annual = fields["annual"]
        self.rain = fields["rain"]
        self.warm = np.maximum(fields["january"], fields["july"])
        self.cold = np.minimum(fields["january"], fields["july"])
        self.shape = self.elevation.shape
        self.bounds = box(0, 0, self.shape[1] * self.step, self.shape[0] * self.step)
        self.provinces = {row["id"]: row for row in world["provinces"]}
        self.province_ids = list(self.provinces)
        self.province_index = {id_: i for i, id_ in enumerate(self.province_ids)}
        self.nations = {row["id"]: row for row in world["nations"]}
        self.cities = [row for row in world["features"] if row["kind"] == "city"]
        self.cities_by_province = defaultdict(list)
        self.rivers = [row for row in world["features"] if row["type"] == "River"]
        pieces = defaultdict(list)
        land = []
        for row in world["pieces"]:
            geom = make_valid(Polygon(row["poly"][0], row["poly"][1:]))
            land.append(geom)
            if row.get("prov") in self.provinces:
                pieces[row["prov"]].append(geom)
        self.land_shape = union_all(land)
        self.province_shapes = {key: union_all(pieces[key]) for key in self.province_ids}
        self.province_cells = {}
        self.owner = np.full(self.shape, -1, dtype=np.int16)
        for key, geom in self.province_shapes.items():
            if geom.is_empty:
                continue
            yr, xr, mask = self.rasterize(geom)
            self.owner[yr, xr][mask] = self.province_index[key]
            for city in self.cities:
                point = Point(city["pts"][0])
                if geom.covers(point):
                    self.cities_by_province[key].append(city)
            y, x = np.where(mask)
            self.province_cells[key] = (y + yr.start, x + xr.start)
        # Native raster drives terrain signals, vector ownership excludes pixel spillover.
        self.land = fields["land"].astype(bool) & (self.owner >= 0)
        self.water = ~fields["land"].astype(bool)
        self.water_shape = self.bounds.difference(self.land_shape)
        self.coast_distance, shore = ndimage.distance_transform_edt(self.water, return_indices=True)
        self.sea_temperature = self.annual[tuple(shore)]
        self.coast_distance = np.where(self.water, self.coast_distance, ndimage.distance_transform_edt(~self.water))
        self.coast_distance *= self.cell_km
        self.shelter = ndimage.uniform_filter((~self.water).astype(np.float32), size=9)
        self.relief = self.local_relief()
        self.access, self.access_distance = self.city_access()
        self.map_rivers()

    def xy(self, y, x):
        return (x + .5) * self.step, (y + .5) * self.step

    def cell(self, xy):
        x, y = xy
        return (min(self.shape[0] - 1, max(0, int(y / self.step))),
                min(self.shape[1] - 1, max(0, int(x / self.step))))

    def rasterize(self, geom):
        left, top, right, bottom = geom.bounds
        yr = slice(max(0, int(top / self.step)), min(self.shape[0], int(np.ceil(bottom / self.step))))
        xr = slice(max(0, int(left / self.step)), min(self.shape[1], int(np.ceil(right / self.step))))
        y, x = np.mgrid[yr, xr]
        px, py = self.xy(y, x)
        return yr, xr, contains_xy(geom, px, py)

    def in_biomes(self, names):
        return np.isin(self.biome, [self.biomes.index(name) for name in names if name in self.biomes])

    def local_relief(self):
        maximum = ndimage.maximum_filter(np.where(self.water, -np.inf, self.elevation), size=5)
        minimum = ndimage.minimum_filter(np.where(self.water, np.inf, self.elevation), size=5)
        relief = np.zeros(self.shape, dtype=np.float32)
        np.subtract(maximum, minimum, out=relief, where=~self.water)
        return relief

    def city_access(self):
        # Measure land access within continuous landmasses. A town across a
        # strait is not automatically the closest local market.
        islands, _ = ndimage.label(~self.water)
        by_island = defaultdict(list)
        for city in self.cities:
            point = city["pts"][0]
            island = islands[self.cell(point)]
            if island:
                by_island[island].append(point)
        distance = np.full(self.shape, 750., dtype=np.float32)
        y, x = np.where(self.land)
        island_ids = islands[y, x]
        order = np.argsort(island_ids, kind="stable")
        ordered_islands = island_ids[order]
        breaks = np.r_[0, np.flatnonzero(np.diff(ordered_islands)) + 1, len(order)]
        for start, end in zip(breaks[:-1], breaks[1:]):
            cities = by_island.get(ordered_islands[start])
            if not cities:
                continue
            indices = order[start:end]
            px, py = self.xy(y[indices], x[indices])
            distances, _ = cKDTree(cities).query(np.column_stack((px, py)))
            distance[y[indices], x[indices]] = distances * self.km
        return np.exp(-distance / 160).astype(np.float32), distance

    def map_rivers(self):
        positions, ids, progress, heights, supplies, widths = [], [], [], [], [], []
        for i, river in enumerate(self.rivers):
            line = LineString(river["pts"])
            fractions = np.linspace(0, 1, max(3, int(line.length / (self.step * .48))))
            points = [line.interpolate(fraction, normalized=True).coords[0] for fraction in fractions]
            indices = tuple(np.asarray([self.cell(p) for p in points]).T)
            width = river.get("width", 2)
            upstream_rain = np.median(self.rain[indices][:max(3, len(points) // 3)])
            supplies.append(bool(width >= 3 and upstream_rain >= 350))
            widths.append(width)
            positions.extend(points)
            ids.extend([i] * len(points))
            progress.extend(fractions)
            heights.extend(self.elevation[indices])
        self.river_distance = np.full(self.shape, np.inf, dtype=np.float32)
        self.river_id = np.full(self.shape, -1, dtype=np.int16)
        self.river_progress = np.zeros(self.shape, dtype=np.float32)
        self.above_river = np.full(self.shape, np.inf, dtype=np.float32)
        self.irrigable = np.zeros(self.shape, dtype=bool)
        y, x = np.where(self.land)
        px, py = self.xy(y, x)
        dist, idx = cKDTree(positions).query(np.column_stack((px, py)))
        river_id = np.asarray(ids)[idx]
        rwidth = np.asarray(widths)[river_id]
        dist *= self.km
        above = self.elevation[y, x] - np.asarray(heights)[idx]
        self.river_distance[y, x] = dist
        self.river_id[y, x] = river_id
        self.river_progress[y, x] = np.asarray(progress)[idx]
        self.above_river[y, x] = above
        low_ground = (above <= 125) & (above >= -80) & (self.relief[y, x] <= 425)
        reach = (self.river_progress[y, x] > .28)
        self.irrigable[y, x] = (
            np.asarray(supplies)[river_id] & low_ground & reach &
            (dist <= 24 + 7 * rwidth) & (self.access_distance[y, x] <= 185)
        )
        self.valley = (
            (self.river_distance <= 70) & (self.above_river <= 155) &
            (self.above_river >= -95) & (self.relief <= 500)
        ) | (self.in_biomes(("Floodplain", "River delta")) & (self.river_distance <= 95))

    def marine_window(self, province, distance):
        shore = self.province_shapes[province]
        if shore.is_empty:
            return None
        return self.rasterize(shore.buffer(distance / self.km))

    def landing(self, province, location):
        candidates = self.cities_by_province[province]
        point = Point(location)
        # Atlas has city points and provincial seats, but a city near the sea
        # is evidence of access, not confirmation of a developed fishing port.
        coastal = [c for c in candidates if self.land_shape.boundary.distance(Point(c["pts"][0])) * self.km < 100]
        if coastal:
            city = min(coastal, key=lambda row: point.distance(Point(row["pts"][0])))
            return city["name"], city["pts"][0], city["id"]
        record = self.provinces[province]
        seat = record.get("seatAnchor")
        if seat and self.land_shape.boundary.distance(Point(seat)) * self.km < 100:
            return record.get("seat") or record["name"], seat, None
        _, boundary = nearest_points(point, self.province_shapes[province].boundary)
        return record["name"] + " coast", list(boundary.coords[0]), None

    def polygonize(self, cells, boundary, *, multipart=False, occupied=()):
        rectangles = []
        for y, row in groupby(sorted(cells), key=lambda cell: cell[0]):
            values = [x for _, x in row]
            starts = [0, *[i for i in range(1, len(values)) if values[i] != values[i - 1] + 1], len(values)]
            for left, right in zip(starts[:-1], starts[1:]):
                rectangles.append(box(
                    values[left] * self.step, y * self.step,
                    (values[right - 1] + 1) * self.step, (y + 1) * self.step,
                ))
        g = union_all(rectangles)
        # Generalize the stair steps at the sampling scale, then round the
        # corners along short segments. The allowed transition band is less
        # than a third of a terrain cell. Re-clip against the authoritative
        # vectors and prior allocations after changing the outline.
        simplified = segmentize(g.simplify(self.step * .58, preserve_topology=True), self.step * .68)
        rounded = union_all([
            make_valid(Polygon(soften_ring(part.exterior), [soften_ring(hole) for hole in part.interiors]))
            for part in polygons(simplified)
        ])
        clipped = rounded.intersection(g.buffer(self.step * .29)).intersection(boundary)
        overlapping = [shape for shape in occupied if shape.intersects(clipped)]
        if overlapping:
            clipped = clipped.difference(union_all(overlapping))
        parts = sorted(polygons(clipped), key=lambda part: -part.area)
        if not parts:
            return Polygon()
        if not multipart:
            return parts[0]
        return union_all([part for part in parts if part.area >= self.step ** 2 * .16])
