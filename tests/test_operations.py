import math
import tempfile
import unittest
from pathlib import Path
from geography import Board, within
from simulation import World
from nations import ship_names


class OperationsTests(unittest.TestCase):
    def setUp(self):
        self.w=World(77)
        self.w.ai_timer=99999;self.w.ai_purchase_at=99999

    def test_rumours_are_grounded_in_something_real(self):
        w=World(2026,13,15)
        for f in w.formations:f.auto=True
        for s in w.ships:s.auto=True
        w.step(30*1440)
        self.assertGreater(len(w.rumours),4,'the sector should be talking')
        self.assertLess(len(w.rumours),60,'rumours should be a trickle, not a feed')
        for r in w.rumours:
            self.assertTrue(r['text'].endswith('.'))
            self.assertIn(r['confidence'],('Reliable','Fair','Doubtful'))
            # Every report is about something that was really happening.
            self.assertTrue(r.get('truth'),r['text'])
            if r['position']:
                self.assertTrue(0<=r['position'][0]<=960 and 0<=r['position'][1]<=640)
                self.assertGreater(r['spread'],0)
        # The details should be wrong often enough to be worth doubting.
        # Counting only the named harbour was too thin a sample to judge on:
        # two or three reports in a month name one at all, so whether the
        # test passed came down to a coin toss. Every detail that can be
        # held against what was really so is counted instead.
        checked=wrong=0
        for r in w.rumours:
            truth=r['truth']
            if r['destination'] and truth.get('destination'):
                checked+=1;wrong+=r['destination']!=truth['destination']
            if r['strength'] is not None and truth.get('ships') is not None:
                checked+=1;wrong+=r['strength']!=truth['ships']
            if r['position'] and truth.get('position'):
                checked+=1;wrong+=math.dist(r['position'],truth['position'])>1.0
        self.assertGreater(checked,8,'too few details to judge the reporting on')
        self.assertGreater(wrong,0,'every detail of every report was exactly right')
        self.assertTrue(any(e[1]=='rumour' for e in w.chronicle.events))

    def test_rumours_survive_a_save(self):
        w=World(5,13,15)
        for f in w.formations:f.auto=True
        w.step(12*1440)
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'save.json';w.save(path);loaded=World.load(path)
            self.assertEqual(loaded.rumours,w.rumours)
            self.assertEqual(loaded.rumour_at,w.rumour_at)

    def test_fixed_reference_map_and_named_features(self):
        # The sector is deliberately the same chart in every campaign, whatever
        # the seed: knowing the ground is worth more than fresh geography.
        a=Board(77);b=Board(77);c=Board(78)
        self.assertEqual(a.data(),b.data())
        self.assertEqual(a.land,c.land)
        self.assertEqual([s['place'] for s in a.sites],[s['place'] for s in c.sites])
        self.assertGreaterEqual(len(a.land),40)
        self.assertGreaterEqual(sum(i['large'] for i in a.land),4)
        self.assertGreaterEqual(len(a.features),150)
        self.assertEqual(len({f['name'] for f in a.features}),len(a.features))
        self.assertTrue(all(f['name'] for f in a.features))
        # Every surveyed harbour is a named place, and no name is used twice.
        places=[s['place'] for s in a.sites]
        self.assertTrue(all(places))
        self.assertEqual(len(set(places)),len(places))
        self.assertTrue(set(s['settlement'] for s in a.sites)
                        <= {'City','Town','Village','Anchorage'})

    def test_expanded_naming_palettes(self):
        for n in range(40):
            names=ship_names(n)
            self.assertGreaterEqual(len(names),95)
            self.assertEqual(len(names),len(set(names)))

    def test_navigation_routes_around_large_land(self):
        board=self.w.board;land=board.land[26]
        start=board.sea_point([land['x']-land['r']-20,land['y']])
        end=board.sea_point([land['x']+land['r']+20,land['y']])
        self.assertFalse(board.clear(start,end))
        path=board.route(start,end);self.assertGreater(len(path),1)
        point=start
        for waypoint in path:
            self.assertTrue(board.clear(point,waypoint));point=waypoint
        self.assertLess(math.dist(path[-1],end),1)

    def test_task_force_membership_and_independent_orders(self):
        w=self.w;ships=[s for s in w.ships if s.side=='Blue'][:3]
        f=w.make_formation([s.id for s in ships],'Test force')
        self.assertTrue(all(w.formation_for(s.id)==f for s in ships))
        w.command_formation(f,'Move',[450,300])
        self.assertEqual(len(w.members(f)),3)
        w.order_ships([ships[0].id],'Move',[470,300])
        self.assertEqual(w.formation_for(ships[0].id),f)
        self.assertEqual(len(w.members(f)),3)

    def test_polygon_patrol_and_invalid_land_corner(self):
        w=self.w;f=next(f for f in w.formations if f.side=='Blue' and f.kind=='Task force')
        polygon=[[840,180],[920,180],[920,240],[840,240]]
        ok,msg=w.patrol(f,polygon);self.assertTrue(ok,msg)
        self.assertEqual(f.mission,'Patrol')
        self.assertTrue(all(w.entity(i).order=='Move' for i in f.members))
        land=w.board.land[26]
        ok,msg=w.patrol(f,[[land['x'],land['y']],[550,280],[550,320]])
        self.assertFalse(ok)
        self.assertEqual(f.polygon,polygon)




    def test_sighting_does_not_start_battle_but_committed_attack_does(self):
        w=self.w;a=next(s for s in w.ships if s.side=='Blue' and s.kind=='DD')
        b=next(s for s in w.ships if s.side=='Red' and s.kind=='DD')
        a.x,a.y=850,180;b.x,b.y=856,180
        w.detect();self.assertFalse(w.battles)
        w.ship_combat(a);self.assertEqual(len(w.battles),1)
        w.ship_combat(b);self.assertEqual(len(w.battles),1)

    def test_battle_archive_freezes_results_and_survives_save(self):
        w=self.w;a=next(s for s in w.ships if s.side=='Blue' and s.kind=='DD')
        b=next(s for s in w.ships if s.side=='Red' and s.kind=='DD')
        a.x,a.y=850,180;b.x,b.y=855,180
        battle=w.commit(a,b);w.damage(b,999)
        w.time+=30;w.update_battles()
        self.assertEqual(battle.result,'Blue tactical advantage')
        self.assertEqual(len(battle.losses),1)
        old=w.battle_report(battle)
        w.damage(a,20)
        self.assertEqual(old,w.battle_report(battle))
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'save.json';w.save(path);restored=World.load(path)
            self.assertEqual(restored.battle_report(restored.battles[0]),old)
            self.assertEqual(restored.board.data(),w.board.data())
            self.assertEqual([f.members for f in restored.formations],[f.members for f in w.formations])

    def test_a_lull_does_not_start_a_new_battle(self):
        """An action that goes quiet and flares up again is the same action.

        Treating every lull as a fresh engagement turned one landing into
        hundreds of records, each announcing itself to the commander.
        """
        w=self.w;a=w.ships[0];b=next(s for s in w.ships if s.side=='Red')
        first=w.commit(a,b)
        w.finish_battle(first)
        self.assertIsNotNone(first.ended)
        w.time+=120
        resumed=w.commit(a,b)
        self.assertIs(resumed,first)
        self.assertIsNone(resumed.ended,'the battle should be open again')
        self.assertEqual(len(w.battles),1)

    def test_a_later_action_in_the_same_place_is_a_new_engagement(self):
        w=self.w;a=w.ships[0];b=next(s for s in w.ships if s.side=='Red')
        first=w.commit(a,b);w.finish_battle(first)
        w.time+=w.SAME_BATTLE_WINDOW+60
        second=w.commit(a,b)
        self.assertIsNot(second,first)
        self.assertNotEqual(first.name,second.name)
        self.assertIn('engagement 2',second.name)



if __name__=='__main__':unittest.main()
