"""The ground, made passable.

Everything a marching column needs to know about the land is baked into
one number per square mile: what the biome costs, what the slope adds,
whether there is a road down it and whether there is a river across it.
These tests pin that field and the search that reads it.

The sector is 34% jungle, 19% forest, 11% marsh, 11% mangrove — and only
4.6% plains. Off-road is slow almost everywhere, which is the whole
reason a road is worth taking.
"""
import os
os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'
import math
import unittest
from landform import (BIOMES, GOING, ROAD_GOING, RIVER_GOING, B_PEAK,
                      B_PLAINS, B_JUNGLE, B_MOUNTAIN)
from simulation import World

MARCH = 4.0        # knots in open country, divided by the going


class CostFieldTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.w = World(77, 13, 15)
        cls.lf = cls.w.board.landform

    def test_the_field_covers_every_square_mile_of_land(self):
        lf = self.lf
        self.assertIsNotNone(lf.going)
        for x, y in list(lf.cells)[::311]:
            with self.subTest(at=(x, y)):
                self.assertLess(lf.going_at(x, y), float('inf'))
                self.assertGreater(lf.going_at(x, y), 0)

    def test_the_sea_is_not_merely_expensive_but_impossible(self):
        """This is what stops a column walking to the next island."""
        lf = self.lf
        wet = [(x, y) for x in range(100, 900, 37) for y in range(100, 600, 41)
               if (x, y) not in self.w.board._solid]
        self.assertTrue(wet)
        for x, y in wet[:40]:
            with self.subTest(at=(x, y)):
                self.assertEqual(lf.going_at(x, y), float('inf'))

    def test_the_going_gets_worse_in_the_order_it_should(self):
        lf = self.lf
        mean = {}
        for x, y in lf.cells:
            if (x, y) in lf.road_cells or (x, y) in lf.river_cells:
                continue
            name = BIOMES[lf.biome[y*960+x]]
            got = mean.setdefault(name, [0.0, 0])
            got[0] += lf.going_at(x, y)
            got[1] += 1
        avg = {k: v[0]/v[1] for k, v in mean.items() if v[1] > 40}
        order = ['Plains', 'Savanna', 'Forest', 'Jungle', 'Mountain', 'Peak']
        present = [b for b in order if b in avg]
        for a, b in zip(present, present[1:]):
            with self.subTest(f'{a} < {b}'):
                self.assertLess(avg[a], avg[b])

    def test_a_road_is_the_fastest_going_there_is(self):
        lf = self.lf
        self.assertEqual(ROAD_GOING, min([ROAD_GOING]+list(GOING.values())))
        road = next((x, y) for (x, y) in lf.cells
                    if (x, y) in lf.road_cells and (x, y) not in lf.river_cells)
        self.assertAlmostEqual(lf.going_at(*road), ROAD_GOING, places=3)
        self.assertAlmostEqual(MARCH/lf.going_at(*road), 8.0, places=2)

    def test_a_peak_is_the_slowest_and_is_marked_as_punishing(self):
        lf = self.lf
        peak = next(((x, y) for (x, y) in lf.cells
                     if lf.biome[y*960+x] == B_PEAK
                     and (x, y) not in lf.road_cells), None)
        if peak is None:
            self.skipTest('no peak on this map')
        self.assertGreaterEqual(lf.going_at(*peak), GOING[B_PEAK])
        self.assertTrue(lf.punishing(*peak))
        plains = next(((x, y) for (x, y) in lf.cells
                       if lf.biome[y*960+x] == B_PLAINS), None)
        if plains:
            self.assertFalse(lf.punishing(*plains))

    def test_a_river_is_hard_to_cross_except_at_a_bridge(self):
        """And a road over or beside one is still a road.

        The river index is dilated three cells wide so that a crossing
        actually costs something, which means a road running along a bank
        falls inside it. Charging that as a ford made a made road the
        slowest going on the map.
        """
        lf = self.lf
        wet = [(x, y) for (x, y) in lf.cells
               if (x, y) in lf.river_cells and (x, y) not in lf.bridge_cells
               and (x, y) not in lf.road_cells]
        self.assertTrue(wet, 'no unbridged river cells at all')
        for cell in wet[:30]:
            with self.subTest(at=cell):
                self.assertGreaterEqual(lf.going_at(*cell), RIVER_GOING)
        spans = [c for c in lf.bridge_cells if c in lf.cells]
        self.assertTrue(spans, 'no bridges')
        for cell in spans[:30]:
            with self.subTest(bridge=cell):
                self.assertLess(lf.going_at(*cell), RIVER_GOING)
        roaded = [(x, y) for (x, y) in lf.cells
                  if (x, y) in lf.river_cells and (x, y) in lf.road_cells]
        for cell in roaded[:30]:
            with self.subTest(road_at_river=cell):
                self.assertAlmostEqual(lf.going_at(*cell), ROAD_GOING, places=3)

    def test_climbing_costs_more_than_the_same_ground_flat(self):
        """Slope is charged on top of the biome, not instead of it."""
        lf = self.lf
        flat, steep = [], []
        for x, y in lf.cells:
            if lf.biome[y*960+x] != B_JUNGLE or (x, y) in lf.road_cells:
                continue
            if (x, y) in lf.river_cells:
                continue
            here = lf.height[y*960+x]
            rise = max(abs(lf.height[(y+dy)*960+(x+dx)]-here)
                       for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                       if 0 <= x+dx < 960 and 0 <= y+dy < 640)
            (steep if rise > 6 else flat).append(lf.going_at(x, y))
        if not steep or not flat:
            self.skipTest('no slope contrast in jungle on this map')
        self.assertGreater(sum(steep)/len(steep), sum(flat)/len(flat))


class RoadNetworkTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.w = World(77, 13, 15)
        cls.lf = cls.w.board.landform

    def test_each_island_has_one_road_network_not_several(self):
        """A stretch of road that goes nowhere is not a road system.

        The generator lays a ring round the coast and a saddle or two
        inland and leaves them disjoint on paper; rasterising them a cell
        wide joins the ones that touch, and `link_roads` welds whatever is
        left.
        """
        split = {land: len(pieces)
                 for land, pieces in self.lf.road_components().items()
                 if land is not None and len(pieces) > 1}
        self.assertEqual(split, {})

    def test_link_roads_welds_a_network_that_has_been_broken(self):
        """The repair is a no-op on the generated map, so break it first."""
        lf = self.lf
        land = max((l['id'] for l in self.w.board.land),
                   key=lambda i: lf.land_area(i))
        kept = [r for r in lf.roads if r.get('land') != land]
        mine = [r for r in lf.roads if r.get('land') == land]
        if len(mine) < 2:
            self.skipTest('that island has only one road to begin with')
        # Put back only the two furthest-apart roads, so they are disjoint.
        mine.sort(key=lambda r: r['path'][0][0])
        lf.roads = kept+[mine[0], mine[-1]]
        lf._index_roads()
        before = len(lf.road_components().get(land, []))
        made = lf.link_roads()
        after = len(lf.road_components().get(land, []))
        try:
            if before > 1:
                self.assertGreater(made, 0, 'nothing was laid to join them')
                self.assertLess(after, before)
        finally:
            self.w.board.apply_ink(self.w.board.ink)

    def test_a_linking_road_stays_on_dry_land(self):
        lf = self.lf
        for road in lf.roads:
            if road.get('kind') != 'link':
                continue
            for px, py in road['path']:
                with self.subTest(road=road.get('from')):
                    self.assertTrue(lf.solid(int(px), int(py)))


class LandRouteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.w = World(77, 13, 15)
        cls.b = cls.w.board
        cls.lf = cls.b.landform
        byland = {}
        for i in cls.w.islands:
            byland.setdefault(cls.lf.island_at(int(i.x), int(i.y)), []).append(i)
        cls.land, cls.group = max(((k, v) for k, v in byland.items() if k is not None),
                                  key=lambda kv: len(kv[1]))

    def route(self, a, c):
        return self.b.land_route([a.x, a.y], [c.x, c.y])

    def test_two_towns_on_one_island_are_joined(self):
        a, c = self.group[0], self.group[1]
        self.assertTrue(self.route(a, c))

    def test_a_route_never_touches_the_water(self):
        a, c = self.group[0], self.group[1]
        for point in self.route(a, c):
            with self.subTest(at=point):
                self.assertIn((int(point[0]), int(point[1])), self.b._solid)

    def test_a_route_never_leaves_the_island_it_started_on(self):
        a, c = self.group[0], self.group[1]
        for point in self.route(a, c):
            with self.subTest(at=point):
                self.assertEqual(self.lf.island_at(int(point[0]), int(point[1])),
                                 self.land)

    def test_there_is_no_route_to_another_island(self):
        """A column cannot swim, however near the next island looks."""
        here = self.group[0]
        away = next(i for i in self.w.islands
                    if self.lf.island_at(int(i.x), int(i.y)) not in (self.land, None))
        self.assertEqual(self.route(here, away), [])

    def test_the_search_takes_the_road_rather_than_the_short_way(self):
        """The thing a sight-line smoother gets wrong.

        A straight line between two towns is passable — it is all land —
        so a smoother that only asks 'can I walk this' throws the road
        away and marches over the mountain. The route has to be compared
        on cost, not on whether it is possible.
        """
        a, c = self.group[0], self.group[1]
        path = self.route(a, c)
        self.assertTrue(path)
        full = [[a.x, a.y]]+path
        took = self.b.land_cost(full)
        straight = self.b.land_cost([[a.x, a.y], [c.x, c.y]])
        self.assertLess(took, straight*.5,
                        'the route is no better than walking straight over')
        on_road = sum(1 for p in path
                      if (int(p[0]), int(p[1])) in self.lf.road_cells)
        self.assertGreater(on_road/len(path), .5,
                           'most of a march between two towns should be on a road')

    def test_the_pace_comes_out_where_it_was_designed_to(self):
        a, c = self.group[0], self.group[1]
        path = self.route(a, c)
        full = [[a.x, a.y]]+path
        walked = sum(math.dist(p, q) for p, q in zip(full, full[1:]))
        hours = self.b.land_cost(full)/MARCH
        self.assertGreater(walked/hours, 5.0, 'slower than a road march should be')
        self.assertLess(walked/hours, 8.1, 'faster than a road allows')

    def test_a_route_is_cached_and_the_same_every_time(self):
        a, c = self.group[0], self.group[1]
        first = self.route(a, c)
        self.assertEqual(first, self.route(a, c))
        self.assertTrue(self.b._land_routes)

    def test_a_column_already_where_it_is_going_gets_no_route(self):
        a = self.group[0]
        self.assertEqual(self.b.land_route([a.x, a.y], [a.x, a.y]), [])

    def test_an_inland_town_can_be_marched_to(self):
        """The nine landlocked towns no ship can ever reach."""
        inland = [i for i in self.w.islands if i.landlocked]
        self.assertTrue(inland, 'no inland towns on this map')
        reached = 0
        for town in inland:
            land = self.lf.island_at(int(town.x), int(town.y))
            friends = [i for i in self.w.islands
                       if i is not town
                       and self.lf.island_at(int(i.x), int(i.y)) == land]
            if friends and self.b.land_route([friends[0].x, friends[0].y],
                                             [town.x, town.y]):
                reached += 1
        self.assertGreater(reached, 0,
                           'not one inland town can be reached on foot')


if __name__ == '__main__':
    unittest.main()
