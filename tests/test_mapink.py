"""The map editor's ink: drawn rivers and roads over the generated map.

Worth testing because none of it is visible from the game's own behaviour. A
drawn road that quietly fails to be filed under the right island, or ink that
survives a change of map seed, would both look like the drawing simply did not
happen — and the player would have lost work without being told.
"""
import math
import os
import tempfile
import unittest

import geography
import mapink
from mapink import MapInk, RIVER, ROAD, island_under
from simulation import World


class InkFileTests(unittest.TestCase):
    """What survives the trip to disk and back."""

    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.dir.name, 'ink.json')

    def tearDown(self):
        self.dir.cleanup()

    def test_strokes_and_islands_round_trip(self):
        ink = MapInk(4242)
        ink.add_stroke(ROAD, [[10, 10], [20, 22], [31, 30]], 3)
        ink.add_stroke(RIVER, [[40, 40], [44, 51]], 3)
        ink.save(self.path)
        back = MapInk.load(4242, self.path)
        self.assertEqual(len(back.roads), 1)
        self.assertEqual(len(back.rivers), 1)
        self.assertEqual(back.roads[0]['land'], 3)
        self.assertEqual(back.hand, {3})
        self.assertEqual(back.roads[0]['path'], [[10, 10], [20, 22], [31, 30]])

    def test_ink_from_another_map_is_ignored(self):
        # The strokes are positions on one particular coastline. Laid over a
        # different map they would be meaningless, so they are dropped
        # rather than drawn in the wrong place.
        ink = MapInk(4242)
        ink.add_stroke(ROAD, [[10, 10], [20, 20]], 1)
        ink.save(self.path)
        self.assertTrue(MapInk.load(999, self.path).empty())

    def test_missing_or_broken_file_gives_an_empty_overlay(self):
        self.assertTrue(MapInk.load(1, os.path.join(self.dir.name, 'nope.json')).empty())
        with open(self.path, 'w', encoding='utf-8') as fh:
            fh.write('{ not json')
        self.assertTrue(MapInk.load(1, self.path).empty())

    def test_a_two_point_stroke_is_the_shortest_accepted(self):
        ink = MapInk(1)
        self.assertFalse(ink.add_stroke(ROAD, [[5, 5]], 0))
        self.assertTrue(ink.add_stroke(ROAD, [[5, 5], [6, 6]], 0))

    def test_undo_and_erase_take_back_one_thing_each(self):
        ink = MapInk(1)
        ink.add_stroke(ROAD, [[10, 10], [20, 20]], 0)
        ink.add_stroke(ROAD, [[90, 90], [95, 95]], 0)
        ink.undo(ROAD)
        self.assertEqual(len(ink.roads), 1)
        self.assertEqual(ink.erase_near(10, 10), ROAD)
        self.assertEqual(ink.roads, [])
        self.assertIsNone(ink.erase_near(500, 500))

    def test_restoring_an_island_takes_its_drawings_with_it(self):
        ink = MapInk(1)
        ink.add_stroke(ROAD, [[10, 10], [20, 20]], 7)
        ink.add_stroke(ROAD, [[60, 60], [70, 70]], 8)
        ink.restore(7)
        self.assertEqual(ink.hand, {8})
        self.assertEqual([s['land'] for s in ink.roads], [8])
        self.assertEqual(ink.hamlets, [])


class InkOnTheMapTests(unittest.TestCase):
    """What the board does with the ink once it is laid over the map."""

    @classmethod
    def setUpClass(cls):
        cls.world = World(31, 13, 15)
        cls.board = cls.world.board
        cls.land = max(cls.board.land, key=lambda l: l['r'])

    def tearDown(self):
        # Every test here edits the shared board, so put it back.
        self.board.apply_ink(MapInk(geography.MAP_SEED))

    def inland_point(self, offset=0.0):
        """Somewhere on the test island that is certainly dry."""
        lf = self.board.landform
        for k in range(400):
            a = offset+k*0.37
            d = self.land['r']*(0.05+0.3*((k % 7)/7.0))
            x = self.land['x']+math.cos(a)*d
            y = self.land['y']+math.sin(a)*d
            if lf.solid(int(x), int(y)):
                return [x, y]
        self.fail('no dry ground found on the test island')

    def drawn_line(self, n=6, offset=0.0):
        return [self.inland_point(offset+k*0.11) for k in range(n)]

    def test_a_drawn_island_keeps_nothing_the_generator_gave_it(self):
        land_id = self.land['id']
        before = [r for r in self.board.roads if r['land'] == land_id]
        self.assertTrue(before, 'the test island should have generated roads')
        ink = MapInk(geography.MAP_SEED)
        ink.add_stroke(ROAD, self.drawn_line(), land_id)
        self.board.apply_ink(ink)
        after = [r for r in self.board.roads if r['land'] == land_id]
        self.assertEqual(len(after), 1)
        self.assertTrue(after[0]['drawn'])

    def test_other_islands_are_left_exactly_as_they_were(self):
        other = min((l for l in self.board.land if l['id'] != self.land['id']),
                    key=lambda l: -l['r'])
        before = len([r for r in self.board.roads if r['land'] == other['id']])
        ink = MapInk(geography.MAP_SEED)
        ink.add_stroke(ROAD, self.drawn_line(), self.land['id'])
        self.board.apply_ink(ink)
        after = len([r for r in self.board.roads if r['land'] == other['id']])
        self.assertEqual(before, after)

    def test_handing_an_island_back_restores_the_generated_map(self):
        land_id = self.land['id']
        before = len([r for r in self.board.roads if r['land'] == land_id])
        ink = MapInk(geography.MAP_SEED)
        ink.add_stroke(ROAD, self.drawn_line(), land_id)
        self.board.apply_ink(ink)
        ink.restore(land_id)
        self.board.apply_ink(ink)
        self.assertEqual(len([r for r in self.board.roads if r['land'] == land_id]),
                         before)

    def test_the_pen_draws_rivers_and_roads_and_nothing_else(self):
        # Hamlets were a third kind of mark and are gone. Drawing on an
        # island must not invent any settlement at all.
        ink = MapInk(geography.MAP_SEED)
        ink.add_stroke(ROAD, self.drawn_line(), self.land['id'])
        self.board.apply_ink(ink)
        self.assertFalse([s for s in self.board.inland_sites if s.get('drawn')])
        self.assertEqual(ink.hamlets, [])

    def test_a_drawn_road_over_a_drawn_river_gets_a_bridge(self):
        ink = MapInk(geography.MAP_SEED)
        x,y=self.inland_point(.8)
        ink.add_stroke(RIVER,[[x-3,y],[x,y],[x+3,y]],self.land['id'])
        ink.add_stroke(ROAD,[[x,y-3],[x,y],[x,y+3]],self.land['id'])
        self.board.apply_ink(ink)
        here=[b for b in self.board.bridges if b['land']==self.land['id']]
        self.assertTrue(here,'a real road/river crossing should be bridged')

    def test_redrawing_bumps_the_stamp_so_the_chart_repaints(self):
        first = self.board.ink_stamp
        self.board.apply_ink(MapInk(geography.MAP_SEED))
        self.assertGreater(self.board.ink_stamp, first)

    def test_a_point_on_land_belongs_to_the_island_it_is_on(self):
        # Taken from the nearest island centre, a point near the edge of a
        # big island was filed under a small neighbour, and the stroke then
        # vanished. The land raster is the authority.
        point = self.inland_point(2.1)
        self.assertEqual(island_under(self.board, *point), self.land['id'])

    def test_open_ocean_belongs_to_no_island(self):
        far = None
        for x in range(20, 940, 20):
            for y in range(20, 620, 20):
                if all(math.hypot(l['x']-x, l['y']-y)-l['r'] > 60 for l in self.board.land):
                    far = (x, y)
                    break
            if far:
                break
        if far is None:
            self.skipTest('this map has no water far enough from any island')
        self.assertIsNone(island_under(self.board, *far))

    def test_nothing_drawn_leaves_the_generated_map_alone(self):
        roads = len(self.board.roads)
        self.board.apply_ink(MapInk(geography.MAP_SEED))
        self.assertEqual(len(self.board.roads), roads)


if __name__ == '__main__':
    unittest.main()
