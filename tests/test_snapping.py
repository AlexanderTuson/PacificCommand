"""Closing the gaps in a hand-drawn map.

The point of these is the restraint as much as the joining: a drawn map is
the player's work, and the only thing the game is allowed to move is an
endpoint that plainly meant to touch something.
"""
import math
import unittest

import geography
import mapink
import snapping
from simulation import World


def board_with(rivers=(), roads=()):
    """A world whose drawn map is exactly what the test asked for."""
    geography._INK = ink = mapink.MapInk(geography.MAP_SEED)
    w = World(23, 13, 15)
    land = max(w.board.land, key=lambda l: l['r'])
    lf = w.board.landform
    return w, ink, land, lf


def dry_run(lf, land, length=40, angle=0.0):
    """A line of points across dry ground, as the player would click it."""
    out = []
    for k in range(length):
        for tries in range(400):
            a = angle+tries*.21
            d = land['r']*(.05+.40*k/max(1, length-1))
            x, y = land['x']+math.cos(a)*d, land['y']+math.sin(a)*d
            if lf.solid(int(x), int(y)):
                out.append([x, y])
                break
    return out


def seaward_run(lf, land, short_by=5):
    """A straight course from the middle of an island towards a coast.

    Stops a few miles inland of the water, which is what a drawn river
    does and what the snapping is there to finish.
    """
    best = []
    for k in range(24):
        a = math.tau*k/24
        line = []
        for d in range(2, int(land['r']*2)):
            x, y = land['x']+math.cos(a)*d, land['y']+math.sin(a)*d
            if not lf.solid(int(x), int(y)):
                break
            line.append([x, y])
        if len(line) > len(best):
            best = line
    return best[:-short_by] if len(best) > short_by+3 else best


class SnapTests(unittest.TestCase):
    def land(self, rivers=(), roads=(), sea=100):
        from types import SimpleNamespace
        return SimpleNamespace(rivers=list(rivers), roads=list(roads),
            solid=lambda x,y: 0<=x<sea and 0<=y<100, owner={},
            board=SimpleNamespace(sites=[],inland_sites=[]))

    def stroke(self, points, ident=0, island=1):
        return {'path':[list(p) for p in points], 'drawn':True, 'land':island,
                'stroke_id':ident, 'flow':200}

    def test_thresholds_are_small(self):
        self.assertEqual(snapping.SNAP_JOIN,.5)
        self.assertEqual(snapping.SNAP_RIVER,.5)
        self.assertEqual(snapping.SNAP_PLACE,.5)
        self.assertLessEqual(snapping.SNAP_SEA,1)

    def test_road_joins_segment_not_sample_vertex(self):
        trunk=self.stroke([(10,20),(30,20)],0)
        branch=self.stroke([(20,10),(20,19.7)],1)
        land=self.land(roads=[trunk,branch]);snapping.snap_drawn(land)
        self.assertEqual(branch['path'][-1],[20,20])
        self.assertEqual(trunk['path'],[[10,20],[30,20]])

    def test_nearby_parallel_roads_are_left_alone(self):
        a=self.stroke([(10,20),(30,20)])
        b=self.stroke([(15,20.3),(25,20.3)],1)
        land=self.land(roads=[a,b]);snapping.snap_drawn(land)
        self.assertEqual(b['path'],[[15,20.3],[25,20.3]])

    def test_far_town_does_not_drag_a_road(self):
        road=self.stroke([(10,20),(20,20)])
        snapping.snap_drawn(self.land(roads=[road]),places=[[25,20]])
        self.assertEqual(road['path'][-1],[20,20])

    def test_close_town_in_direction_of_travel_connects(self):
        road=self.stroke([(10,20),(20,20)])
        snapping.snap_drawn(self.land(roads=[road]),places=[[20.3,20]])
        self.assertEqual(road['path'][-1],[20.3,20])

    def test_roads_do_not_join_across_islands(self):
        a=self.stroke([(10,20),(20,20)],0,1)
        b=self.stroke([(20.3,20),(30,20)],1,2)
        snapping.snap_drawn(self.land(roads=[a,b]))
        self.assertEqual(a['path'][-1],[20,20])

    def test_connection_cannot_cross_water(self):
        a=self.stroke([(10,20),(19.8,20)],0)
        b=self.stroke([(20.2,20),(30,20)],1)
        land=self.land(roads=[a,b]);land.solid=lambda x,y:x!=20
        snapping.snap_drawn(land)
        self.assertEqual(a['path'][-1],[19.8,20])

    def test_separate_sea_reaching_rivers_do_not_join_heads(self):
        a=self.stroke([(20,20),(99.8,20)],0)
        b=self.stroke([(20,20.3),(99.8,40)],1)
        land=self.land(rivers=[a,b]);snapping.snap_drawn(land)
        self.assertEqual(a['path'][0],[20,20])
        self.assertEqual(b['path'][0],[20,20.3])
        self.assertIsNone(a['drains_to']);self.assertIsNone(b['drains_to'])

    def test_tributary_joins_downstream_and_has_no_own_mouth(self):
        trunk=self.stroke([(10,20),(99.8,20)],0)
        branch=self.stroke([(50,10),(50,19.7)],1)
        land=self.land(rivers=[branch,trunk]);snapping.snap_drawn(land)
        self.assertEqual(branch['path'][-1],[50,20])
        self.assertEqual(branch['downstream_end'],-1)
        self.assertEqual(branch['drains_to'],0)
        self.assertIsNone(branch['mouth'])

    def test_reverse_drawn_tributary_still_connects_downstream(self):
        trunk=self.stroke([(99.8,20),(10,20)],0)
        branch=self.stroke([(50,19.7),(50,10)],1)
        land=self.land(rivers=[branch,trunk]);snapping.snap_drawn(land)
        self.assertLess(math.dist(branch['path'][0],[50,20]),1e-6)
        self.assertEqual(branch['downstream_end'],0)

    def test_unrooted_streams_do_not_create_a_cycle(self):
        a=self.stroke([(20,20),(40,20)],0)
        b=self.stroke([(40,20.2),(20,20.2)],1)
        land=self.land(rivers=[a,b]);snapping.snap_drawn(land)
        self.assertIsNone(a['drains_to']);self.assertIsNone(b['drains_to'])
        self.assertEqual(len(land.connection_audit['issues']),2)

    def test_submile_mouth_extension_works_without_sideways_search(self):
        from unittest.mock import patch
        river=self.stroke([(90,20),(99.8,20)])
        with patch.object(snapping,'SNAP_SEA',.5):
            snapping.snap_drawn(self.land(rivers=[river]))
        self.assertGreaterEqual(river['path'][-1][0],100)
        self.assertEqual(river['path'][-1][1],20)
        parallel=self.stroke([(99,10),(99,30)])
        snapping.snap_drawn(self.land(rivers=[parallel]))
        self.assertIsNone(parallel['mouth'])

    def test_roads_are_order_independent_and_junctions_stay_put(self):
        import copy
        roads=[self.stroke([(10,20),(19.8,20)],0),
               self.stroke([(20.2,20),(30,20)],1),
               self.stroke([(20,10),(20,19.7)],2)]
        a=self.land(roads=copy.deepcopy(roads));b=self.land(roads=copy.deepcopy(roads[::-1]))
        snapping.snap_drawn(a);snapping.snap_drawn(b)
        self.assertEqual({r['stroke_id']:r['path'] for r in a.roads},
                         {r['stroke_id']:r['path'] for r in b.roads})
        for change in a.connection_audit['changes']:
            if change['kind']=='junction':
                target=next(r for r in a.roads if r['stroke_id']==change['target'])
                self.assertLess(min(snapping.project(change['after'],x,y)[0]
                                    for x,y in zip(target['path'],target['path'][1:])),1e-6)

    def test_ambiguous_target_is_left_alone(self):
        a=self.stroke([(10,20),(20,20)],0)
        b=self.stroke([(20.3,19.8),(30,19.8)],1)
        c=self.stroke([(20.3,20.2),(30,20.2)],2)
        snapping.snap_drawn(self.land(roads=[a,b,c]))
        self.assertEqual(a['path'][-1],[20,20])

    def test_bridge_is_an_intersection_not_nearby_parallel_paint(self):
        from landform import Landform
        river=self.stroke([(10,20),(30,20)])
        crossing=self.stroke([(20,10),(20,30)])
        parallel=self.stroke([(10,20.3),(30,20.3)],1)
        land=self.land(rivers=[river],roads=[crossing,parallel])
        bridges=Landform.span_rivers(land,land.roads)
        self.assertEqual(len(bridges),1)
        self.assertAlmostEqual(bridges[0]['x'],20)
        self.assertAlmostEqual(bridges[0]['y'],20)
        self.assertIsNone(parallel['bridge'])

    def test_reversed_mouth_flag_is_at_coast_not_headwater(self):
        from demographics import mark_routes
        river=self.stroke([(100,20),(99,20),(10,20)])
        river.update(mouth=[100,20],downstream_end=0)
        land=self.land(rivers=[river]);land.provinces=[{'land':1},{'land':1}]
        land.province_at=lambda x,y:land.provinces[1 if x>50 else 0] if x<100 else None
        mark_routes(land)
        self.assertFalse(land.provinces[0]['mouth'])
        self.assertTrue(land.provinces[1]['mouth'])
        river['mouth']=None
        mark_routes(land)
        self.assertFalse(any(p['mouth'] for p in land.provinces))

    def test_original_drawn_coast_crossing_can_be_restored_without_guessing(self):
        river=self.stroke([(30,30),(98.5,30)])
        river['coast_hints']={-1:[100.1,30]}
        land=self.land(rivers=[river]);snapping.snap_drawn(land)
        self.assertEqual(river['mouth'],[100.1,30])
        self.assertEqual(river['path'][:-1],[[30,30],[98.5,30]])
        far=self.stroke([(30,30),(97,30)])
        far['coast_hints']={-1:[100.1,30]}
        land=self.land(rivers=[far]);snapping.snap_drawn(land)
        self.assertIsNone(far['mouth'])
        self.assertTrue(land.connection_audit['issues'])

    def test_real_drawing_keeps_smoothing_and_interior_coordinates(self):
        import copy,json,hashlib
        from pathlib import Path
        from unittest.mock import patch
        path=Path(mapink.INK_FILE);digest=hashlib.sha256(path.read_bytes()).hexdigest()
        raw=json.loads(path.read_text());ink=mapink.MapInk.load(geography.MAP_SEED)
        w=World(23,13,15);lf=w.board.landform
        plain_r=[lf._ink_river(s,i) for i,s in enumerate(ink.rivers)]
        plain_d=[lf._ink_road(s,i) for i,s in enumerate(ink.roads)]
        w.board.apply_ink(ink)
        rivers=[r for r in lf.rivers if r.get('drawn')]
        roads=[r for r in lf.roads if r.get('drawn')]
        self.assertEqual(len(rivers),len(raw['rivers']))
        self.assertEqual(len(roads),len(raw['roads']))
        by_id={r['stroke_id']:r for r in rivers}
        for river in rivers:
            seen=set();node=river
            while node['drains_to'] is not None:
                self.assertNotIn(node['stroke_id'],seen)
                seen.add(node['stroke_id']);node=by_id[node['drains_to']]
            if river['drains_to'] is not None:self.assertIsNotNone(node['mouth'])
        for old,new in zip(plain_d,roads):
            self.assertEqual(old['path'][1:-1],new['path'][1:-1])
            self.assertTrue(all(math.dist(old['path'][e],new['path'][e])<=.500001 for e in (0,-1)))
        for old,new in zip(plain_r,rivers):
            start=1 if new['mouth'] is not None and new['downstream_end']==0 and len(new['path'])>len(old['path']) else 0
            self.assertEqual(old['path'][1:-1],new['path'][start+1:start+len(old['path'])-1])
        once=copy.deepcopy((rivers,roads))
        w.board.apply_ink(ink)
        self.assertEqual(once,([r for r in lf.rivers if r.get('drawn')],
                               [r for r in lf.roads if r.get('drawn')]))
        self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(),digest)


class HamletTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        geography._INK = mapink.MapInk(geography.MAP_SEED)
        cls.world = World(23, 13, 15)

    def test_nothing_in_the_sector_is_a_hamlet(self):
        board = self.world.board
        for site in board.inland_sites:
            self.assertNotEqual(site['settlement'], 'Hamlet')
        for place in self.world.islands:
            self.assertNotEqual(place.place, 'Hamlet')

    def test_the_editor_has_no_hamlet_tool(self):
        import mapeditor
        self.assertEqual(set(mapeditor.TOOLS), {mapink.RIVER, mapink.ROAD})
        self.assertNotIn('hamlet', [t.lower() for t in mapeditor.TOOL_LABEL.values()])

    def test_an_old_ink_file_with_hamlets_still_loads(self):
        import json
        import os
        import tempfile
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, 'ink.json')
            with open(path, 'w', encoding='utf-8') as fh:
                json.dump({'seed': geography.MAP_SEED,
                           'rivers': [{'path': [[10, 10], [20, 20]], 'land': 0}],
                           'roads': [],
                           'hamlets': [{'x': 5, 'y': 5, 'name': 'Old', 'land': 0}],
                           'hand': [0]}, fh)
            ink = mapink.MapInk.load(geography.MAP_SEED, path)
        self.assertEqual(len(ink.rivers), 1, 'the rest of the file was lost')
        self.assertEqual(ink.hamlets, [], 'a hamlet survived the load')
        self.assertEqual(ink.hand, {0})


if __name__ == '__main__':
    unittest.main()
