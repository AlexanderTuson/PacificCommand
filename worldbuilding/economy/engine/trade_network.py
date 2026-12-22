"""Build a periodic sea graph and terrain-checked freight connections for the Atlas."""

from collections import defaultdict
from functools import lru_cache
from math import ceil, dist, hypot

import numpy as np
import shapely as geo
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
from shapely.affinity import translate
from shapely.geometry import LineString, Point, Polygon


DRAFT = {"general": 5, "bulk": 8, "tanker": 11}
SPEED = {"general": 465, "bulk": 390, "tanker": 430}  # km/day at sea
GRID = 12


def land_geometry(pieces):
    return geo.union_all([geo.make_valid(Polygon(row["poly"][0], row["poly"][1:]))
                          for row in pieces if row["poly"] and len(row["poly"][0]) >= 3])


def rounded(point):
    return [round(float(value), 4) for value in point]


class FreightNetwork:
    def __init__(self, world, terrain, km, config):
        self.world = world
        self.km = km
        self.config = config
        self.terrain = terrain
        self.height, self.width = (size * terrain["step"] for size in terrain["land"].shape)
        self.land = land_geometry(world["pieces"])
        self.periodic_land = geo.union_all([translate(self.land, xoff=i * self.width) for i in (-1, 0, 1)])
        geo.prepare(self.periodic_land)
        self.territory = {}
        pieces = defaultdict(list)
        for row in world["pieces"]:
            pieces[row["owner"]].append(row)
        for realm, rows in pieces.items():
            self.territory[realm] = land_geometry(rows)
            geo.prepare(self.territory[realm])
        self.nx, self.ny = ceil(self.width / GRID), ceil(self.height / GRID)
        x, y = np.meshgrid((np.arange(self.nx) + .5) * self.width / self.nx,
                           (np.arange(self.ny) + .5) * self.height / self.ny)
        self.points = np.column_stack((x.ravel(), y.ravel()))
        self.port_ids = defaultdict(list)
        self.ports = {}
        self.routes = {}
        self.gates = {}
        self.zones = {}
        self.connected = {}
        self.graphs = {}
        self.trees = {}
        self.destinations = defaultdict(list)
        self.origins = defaultdict(list)
        self.cities = defaultdict(list)
        self._build_graphs()
        self._build_endpoints()
        self._build_ports()
        self._build_gates()
        for row in self.config.get("zones", []):
            if row["id"] in self.gates or row["id"] in self.zones or len(row.get("points", [])) < 3:
                raise ValueError(f"Invalid exclusion area: {row}")
            points = [row["points"][0]]
            for point in row["points"][1:]:
                points.append(self.unwrap(points[-1], point).tolist())
            shape = Polygon(points)
            if not shape.is_valid or shape.is_empty or any(not 0 <= p[1] <= self.height for p in points):
                raise ValueError(f"Invalid exclusion area geometry: {row['id']}")
            self.zones[row["id"]] = shape
        self.neighbors = {realm: {other for other, shape in self.territory.items()
                                 if realm != other and self.territory[realm].distance(shape) <= .05}
                          for realm in self.nations}

    def elevation(self, points):
        step = self.terrain["step"]
        ix = (np.asarray(points)[..., 0] % self.width / step).astype(int) % self.terrain["land"].shape[1]
        iy = np.clip((np.asarray(points)[..., 1] / step).astype(int), 0, self.terrain["land"].shape[0] - 1)
        return self.terrain["elevation"][iy, ix]

    def unwrap(self, start, end):
        return np.array([start[0] + ((end[0] - start[0] + self.width / 2) % self.width - self.width / 2), end[1]])

    def _build_graphs(self):
        ids = np.arange(len(self.points)).reshape(self.ny, self.nx)
        source, target = [], []
        for dx, dy in ((1, 0), (0, 1), (1, 1), (-1, 1)):
            source.append(ids[:self.ny - dy].ravel())
            target.append(np.roll(ids[dy:], -dx, axis=1).ravel())
        a, b = np.concatenate(source), np.concatenate(target)
        start, end = self.points[a], self.points[b].copy()
        end[:, 0] = start[:, 0] + ((end[:, 0] - start[:, 0] + self.width / 2) % self.width - self.width / 2)
        samples = np.array([start * (1 - t) + end * t for t in np.linspace(0, 1, 7)])
        depth = -self.elevation(samples).max(axis=0)
        good = np.flatnonzero(depth >= min(DRAFT.values()))
        lines = geo.linestrings(np.stack([start[good], end[good]], axis=1))
        water = good[~geo.intersects(self.periodic_land, lines)]
        size = (len(self.points),) * 2
        for mode, draft in DRAFT.items():
            keys = water[depth[water] >= draft]
            aa, bb = a[keys], b[keys]
            distance = np.linalg.norm(start[keys] - end[keys], axis=1) * self.km
            self.graphs[mode] = coo_matrix((np.r_[distance, distance], (np.r_[aa, bb], np.r_[bb, aa])), shape=size).tocsr()
            usable = np.unique(np.r_[aa, bb])
            pts = self.points[usable]
            self.trees[mode] = (np.tile(usable, 3), cKDTree(np.concatenate(
                [pts + [i * self.width, 0] for i in (-1, 0, 1)])))
        # Inland movement uses a lower-resolution terrain graph and exact land checks.
        land_ids = np.flatnonzero(geo.contains_xy(self.land, self.points[:, 0], self.points[:, 1]))
        interior = np.zeros(len(self.points), dtype=bool)
        interior[land_ids] = True
        on_land = np.flatnonzero(interior[a] & interior[b] & (abs(start[:, 0] - self.points[b, 0]) <= GRID * 2))
        lines = geo.linestrings(np.stack([start[on_land], end[on_land]], axis=1))
        keys = on_land[geo.covers(self.land, lines)]
        aa, bb = a[keys], b[keys]
        distance = np.linalg.norm(start[keys] - end[keys], axis=1) * self.km
        height = self.elevation(samples[:, keys])
        cost = distance * (1 + np.ptp(height, axis=0) / 650 + np.maximum(0, height.mean(axis=0) - 750) / 2800)
        self.land_edges = (aa, bb, cost, size)
        self.land_tree = cKDTree(self.points[land_ids])
        self.land_nodes = land_ids

    def _build_endpoints(self):
        e = self.world["economy"]
        nation_ids = {n["id"] for n in e["nations"]}
        assign = {r["city_id"]: r["realm_id"] for r in e["industries"] if r.get("city_id")}
        for site in e["sites"]:
            if site.get("landing_city_id"):
                assign[site["landing_city_id"]] = site["realm_id"]
            if site["status"] == "operating":
                point = site.get("landing_xy") or site["anchor"]
                for c, amount in site.get("products_tonnes_year", {}).items():
                    self.origins[site["realm_id"], c].append((amount, site.get("landing") or site.get("site_name"), tuple(point)))
        for city in self.world["features"]:
            if city.get("kind") != "city":
                continue
            point = tuple(city["pts"][0])
            realm = assign.get(city["id"]) or next((r for r, shape in self.territory.items()
                                                   if r in nation_ids and shape.covers(Point(point))), None)
            if realm:
                self.cities[realm].append((city, point))
        for industry in e["industries"]:
            r = industry["realm_id"]
            point = (industry["x"], industry["y"])
            for c, amount in industry.get("potential_inputs_tonnes_year", {}).items():
                self.destinations[r, c].append((amount, industry["city"], point))
            self.origins[r, industry["commodity"]].append((industry.get("potential_output_tonnes_year", 0), industry["city"], point))
        self.nations = {row["id"]: row for row in e["nations"]}
        self.coastal_names = defaultdict(set)
        for site in e["sites"]:
            if site.get("landing_city_id"):
                self.coastal_names[site["realm_id"]].add(site["landing_city_id"])

    def _approach(self, shore, mode):
        nodes, tree = self.trees[mode]
        _, ids = tree.query(shore, k=14)
        for node in nodes[ids]:
            point = self.unwrap(shore, self.points[node])
            if dist(shore, point) > 29:
                break
            # The endpoint itself touches the shoreline. Test the open approach.
            margin = np.array(shore) + (point - shore) * .0001
            if self.periodic_land.intersects(LineString([margin, point])):
                continue
            if self.elevation(np.linspace(shore, point, 15)[3:]).max() > -DRAFT[mode]:
                continue
            return int(node)
        return None

    def _build_ports(self):
        shore = self.land.boundary
        plants = defaultdict(set)
        for row in self.world["economy"]["industries"]:
            if row["commodity"] in {"refined", "shipyard"}:
                plants[row["realm_id"], row.get("city_id")].add(row["commodity"])
        for realm, cities in self.cities.items():
            p = self.nations[realm]
            candidates = []
            for city, point in cities:
                waterfront = geo.shortest_line(Point(point), shore)
                if waterfront.is_empty or waterfront.length > 16:
                    continue
                dock = tuple(waterfront.coords[-1])
                if not self.territory[realm].buffer(.02).covers(Point(dock)):
                    continue
                access = {mode: self._approach(dock, mode) for mode in DRAFT}
                if access["general"] is None:
                    continue
                key = city["id"]
                flags = plants[realm, key]
                fish_landing = key in self.coastal_names[realm]
                merit = 22 * ("refined" in flags and access["tanker"] is not None) + 13 * ("shipyard" in flags) + 7 * fish_landing + 5 * (access["bulk"] is not None) - waterfront.length
                override = self.config.get("ports", {}).get(key, {})
                if not override.get("disabled", False):
                    candidates.append((merit + override.get("preference", 0), key, city, point, dock, access, flags, fish_landing, override))
            for _, key, city, point, dock, access, flags, fish, override in sorted(candidates, reverse=True):
                assigned = self.port_ids[realm]
                if len(assigned) >= self.config.get("max_ports_per_realm", 4) or any(dist(dock, self.ports[i]["point"]) < 24 for i in assigned):
                    continue
                handling = round((48_000 + p["pop_m"] * 2800) * (.45 + p["development_index"]) *
                                 (1.32 if "shipyard" in flags else 1) * (1.22 if "refined" in flags else 1))
                if self.config.get("balance_rules"):
                    capacities = {"general": round(handling * self.config.get("general_port_factor", 1)),
                                  "bulk": round(handling * .68 * self.config.get("bulk_port_factor", 1)),
                                  "tanker": round(handling * (.8 if "refined" in flags else .55) * self.config.get("tanker_port_factor", 1))}
                    handling = override.get("monthly_tonnes", round(handling * 1.45))
                else:
                    handling = override.get("monthly_tonnes", handling)
                    capacities = {"general": handling, "bulk": round(handling * .68),
                                  "tanker": round(handling * (.8 if "refined" in flags else .55))}
                capacities.update(override.get("cargo_tonnes", {}))
                assigned.append(key)
                self.ports[key] = {"id": key, "name": city["name"], "realm": realm, "city": rounded(point),
                                   "point": list(dock), "nodes": {mode: node for mode, node in access.items() if node is not None},
                                   "capacity": {mode: capacities[mode] for mode in access if access[mode] is not None},
                                   "monthly_tonnes": handling, "estimated": True,
                                   "evidence": [*sorted(flags), *(["fishing landing"] if fish else []), "mapped coastal settlement"]}

    def _build_gates(self):
        for value in self.config.get("passages", []):
            line = LineString(value["gate"])
            if not all(self.land.buffer(.02).covers(Point(p)) for p in value["gate"]):
                raise ValueError(f'Passage {value["id"]} does not connect two shores')
            self.gates[value["id"]] = {**value, "point": rounded(line.interpolate(.5, normalized=True).coords[0])}
        # Identify sheltered water between two nearby shores. Record the cross-section,
        # then treat it as infrastructure shared by all the routes that cross it.
        if not self.config.get("estimate_passages", True):
            return
        sea = self.trees["general"][0]
        nodes = np.unique(sea)[::4]
        pts = self.points[nodes]
        for dx, dy in ((1, 0), (0, 1), (1, 1), (1, -1)):
            offset = np.array([dx, dy]) * 21
            a, b = pts - offset, pts + offset
            checks = (geo.contains_xy(self.land, a[:, 0], a[:, 1]) & geo.contains_xy(self.land, b[:, 0], b[:, 1]))
            for center, first, last in zip(pts[checks], a[checks], b[checks]):
                cut = LineString([first, last]).difference(self.land)
                if cut.geom_type != "LineString" or not cut.distance(Point(center)) < .01 or not 11 < cut.length < 37:
                    continue
                if any(dist(gate["point"], center) < 65 for gate in self.gates.values()):
                    continue
                near = min(self.ports.values(), key=lambda p: dist(center, p["point"]), default=None)
                if near is None or dist(center, near["point"]) > 130:
                    continue
                perpendicular = offset[::-1] * [1, -1] / np.linalg.norm(offset)
                if any(self.land.intersects(LineString([center, center + perpendicular * sign * 33])) for sign in (-1, 1)):
                    continue
                identifier = f'passage-{len(self.gates) + 1}'
                self.gates[identifier] = {"id": identifier, "name": near["name"] + " approach", "gate": list(map(list, cut.coords)), "realm": near["realm"],
                                          "point": rounded(cut.interpolate(.5, normalized=True).coords[0]),
                                          "monthly_tonnes": round(145_000 + cut.length * 8500), "estimated": True}

    @lru_cache(maxsize=18)
    def _sea_graph(self, mode, closed):
        graph = self.graphs[mode]
        if closed:
            graph = graph.copy()
            aa, bb = graph.nonzero()
            start, end = self.points[aa], self.points[bb].copy()
            end[:, 0] = start[:, 0] + ((end[:, 0] - start[:, 0] + self.width / 2) % self.width - self.width / 2)
            lines = geo.linestrings(np.stack([start, end], axis=1))
            hits = np.zeros(len(aa), dtype=bool)
            for restriction in closed:
                shape = LineString(self.gates[restriction]["gate"]) if restriction in self.gates else self.zones[restriction]
                for shift in (-self.width, 0, self.width):
                    candidate = translate(shape, xoff=shift) if shift else shape
                    geo.prepare(candidate)
                    hits |= geo.intersects(candidate, lines)
            graph.data[hits] = 0
            graph.eliminate_zeros()
        return graph

    @lru_cache(maxsize=150)
    def _sea_search(self, source, mode, closed):
        return dijkstra(self._sea_graph(mode, closed), directed=True, indices=source, return_predecessors=True)

    @lru_cache(maxsize=9000)
    def sea(self, exporter, importer, mode, closed=()):
        a, b = self.ports[exporter], self.ports[importer]
        if mode not in a["nodes"] or mode not in b["nodes"]:
            return None
        src, dst = a["nodes"][mode], b["nodes"][mode]
        if closed:
            # Only rebuild an individual shortest-path tree when the usual route hits a closed gate.
            usual = self.sea(exporter, importer, mode)
            if usual is None or not set(closed).intersection([*usual["passages"], *usual.get("zones", {})]):
                return usual
        distances, previous = self._sea_search(src, mode, closed)
        if not np.isfinite(distances[dst]):
            return None
        nodes = [dst]
        while nodes[-1] != src:
            nodes.append(int(previous[nodes[-1]]))
        points = [a["point"], *self.points[nodes[::-1]].tolist(), b["point"]]
        path = [points[0]]
        for point in points[1:]:
            path.append(self.unwrap(path[-1], point).tolist())
        line = LineString(path)
        gate_position = {}
        x_min, y_min, x_max, y_max = line.bounds
        for identifier, gate in self.gates.items():
            original = LineString(gate["gate"])
            for shift in (-self.width, 0, self.width):
                a_min, b_min, a_max, b_max = original.bounds
                if a_max + shift < x_min or a_min + shift > x_max or b_max < y_min or b_min > y_max:
                    continue
                fence = translate(original, xoff=shift) if shift else original
                crossing = line.intersection(fence)
                if not crossing.is_empty:
                    gate_position[identifier] = line.project(crossing.representative_point(), normalized=True)
        possible = sorted(gate_position, key=gate_position.get)
        zones = {}
        for identifier, shape in self.zones.items():
            positions = []
            for shift in (-self.width, 0, self.width):
                area = translate(shape, xoff=shift) if shift else shape
                if line.intersects(area):
                    crossing = line.intersection(area)
                    positions.extend(line.project(Point(p), normalized=True) for p in geo.get_coordinates(crossing))
            if positions:
                zones[identifier] = [min(positions), max(positions)]
        if set(closed).intersection([*possible, *zones]):
            return None
        # Drop intermediate collinear anchors only. The rendered geometry retains every turn.
        compact = geo.simplify(line, .000001, preserve_topology=False)
        identifier = f"{exporter}/{importer}/{mode}" + ("/" + "+".join(closed) if closed else "")
        route = {"id": identifier, "from_port": exporter, "to_port": importer, "mode": mode,
                 "km": round(line.length * self.km, 2), "path": list(map(rounded, compact.coords)),
                 "wrap": min(x for x, _ in path) < 0 or max(x for x, _ in path) >= self.width,
                 "passages": possible, "passage_positions": gate_position, "zones": zones,
                 "realms": sorted({self.gates[g]["realm"] for g in possible if self.gates[g].get("realm")})}
        return route

    @lru_cache(maxsize=128)
    def _land_graph(self, realms):
        shape = self.territory[realms[0]] if len(realms) == 1 else geo.union_all([self.territory[r] for r in realms])
        geo.prepare(shape)
        aa, bb, cost, size = self.land_edges
        p, q = self.points[aa], self.points[bb]
        near = geo.contains_xy(shape, p[:, 0], p[:, 1]) & geo.contains_xy(shape, q[:, 0], q[:, 1])
        ids = np.flatnonzero(near)
        lines = geo.linestrings(np.stack([p[ids], q[ids]], axis=1))
        ids = ids[geo.covers(shape, lines)]
        a, b = aa[ids], bb[ids]
        graph = coo_matrix((np.tile(cost[ids], 2), (np.r_[a, b], np.r_[b, a])), shape=size).tocsr()
        return shape, graph

    def _land_links(self, point, shape, graph):
        distances, ids = self.land_tree.query(point, k=30)
        return [(float(d), int(n)) for d, n in zip(distances, self.land_nodes[ids])
                if graph.indptr[n+1] > graph.indptr[n] and shape.covers(LineString([point, self.points[n]]))][:3]

    @lru_cache(maxsize=150)
    def _land_search(self, realms, src):
        return dijkstra(self._land_graph(realms)[1], directed=False, indices=src, return_predecessors=True)

    def _ground(self, realms, a, b):
        return self._ground_cached(tuple(sorted(realms)), tuple(a), tuple(b))

    @lru_cache(maxsize=60000)
    def _ground_cached(self, realms, a, b):
        shape, graph = self._land_graph(realms)
        if a == b:
            return 0., 0., [rounded(a), rounded(b)]
        direct = LineString([a, b])
        if dist(a, b) <= 26 and shape.buffer(.005).covers(direct):
            km = dist(a, b) * self.km
            return km, km * 1.15, [rounded(a), rounded(b)]
        starts = self._land_links(a, shape, graph)
        ends = self._land_links(b, shape, graph)
        best = None
        for a_cost, src in starts:
            distances, previous = self._land_search(realms, src)
            for b_cost, dst in ends:
                cost = distances[dst] + (a_cost + b_cost) * self.km
                if np.isfinite(cost) and (best is None or cost < best[0]):
                    best = cost, src, dst, previous
        if best is None:
            if shape.covers(direct):
                km = dist(a, b) * self.km
                return km, km * 1.65, [rounded(a), rounded(b)]
            return None
        cost, src, dst, previous = best
        nodes = [dst]
        while nodes[-1] != src:
            nodes.append(int(previous[nodes[-1]]))
        line = LineString([a, *self.points[nodes[::-1]].tolist(), b])
        return line.length * self.km, cost, list(map(rounded, line.simplify(.000001).coords))

    @lru_cache(maxsize=30000)
    def feeder(self, port, commodity, outgoing):
        p = self.ports[port]
        endpoints = (self.origins if outgoing else self.destinations)[p["realm"], commodity]
        if not endpoints and not outgoing:
            endpoints = [(1, c["name"], point) for c, point in self.cities[p["realm"]]]
        dock = tuple(p["city"])
        # Keep the largest mapped producers competitive with nearby small suppliers.
        scale = max((n for n, _, _ in endpoints), default=1) or 1
        ordered = sorted(endpoints, key=lambda e: dist(e[2], dock) / (1 + 1.6 * e[0] / scale))
        for _, name, point in ordered[:10]:
            path = self._ground((p["realm"],), point, dock)
            if path is not None:
                km, cost, points = path
                points[-1:] = [rounded(p["city"]), rounded(p["point"])]
                return {"place": name, "km": round(km, 1), "cost_km": round(cost, 1), "path": points if outgoing else points[::-1]}
        return None

    @lru_cache(maxsize=600000)
    def overland(self, exporter, importer, commodity):
        if importer not in self.neighbors[exporter]:
            return None
        starts = self.origins[exporter, commodity]
        ends = self.destinations[importer, commodity] or [(1, c["name"], p) for c, p in self.cities[importer]]
        if not starts or not ends:
            return None
        pairs = sorted((dist(a[2], b[2]), a[1], b[1], a[2], b[2]) for a in starts for b in ends)
        for _, source, target, a, b in pairs[:7]:
            result = self._ground((exporter, importer), a, b)
            if result:
                km, cost, path = result
                key = f"land/{exporter}/{importer}/{commodity}"
                return {"id": key, "km": round(km, 2), "cost_km": round(cost, 1), "path": path,
                        "mode": "land", "source": source, "target": target, "passages": [], "realms": [], "wrap": False}
        return None

    def public_ports(self):
        return [{**{k: v for k, v in row.items() if k not in {"nodes", "point"}}, "point": rounded(row["point"])}
                for row in self.ports.values()]
