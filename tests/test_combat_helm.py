"""Behavioral checks for local naval movement, not only attack-state flags."""
import copy
import math
import tempfile
import unittest
from pathlib import Path
from simulation import World, Ship, Torpedo
from operations import Formation
from geography import Board


class CombatHelmTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.template=World(77,11,6)

    def setUp(self):
        self.w=copy.deepcopy(self.template)
        self.w.board=Board(data={'seed':0,'land':[],'regions':[],'features':[]})
        self.w.ships=[];self.w.formations=[];self.w.torpedoes=[]
        self.w.islands=[];self.w.contacts={'Blue':{},'Red':{}}

    def ship(self,ident,kind,side,x,y):
        s=Ship(ident,str(ident),kind,side,'Test',x,y,100)
        s.hp=s.max_hp;s.torpedoes=s.spec[5]
        self.w.ships.append(s)
        return s

    def advance(self,s,enemies,minutes):
        for _ in range(int(minutes*4)):
            self.w.time+=.25
            self.w.tactical_move(s,.25,enemies,s.destination)

    def test_outward_runner_opens_range_with_old_inward_destination(self):
        s=self.ship(10001,'DD','Red',500,300);e=self.ship(10002,'CA','Blue',506,300)
        s.attack_run='out';s.order='Engage';s.destination=[506,300]
        self.advance(s,[e],20)
        self.assertGreater(math.hypot(s.x-e.x,s.y-e.y),12)
        self.assertEqual(s.destination,[506,300])

    def test_escape_updates_beyond_gun_range_and_regroups_before_reattack(self):
        s=self.ship(10001,'DD','Red',500,300);e=self.ship(10002,'CA','Blue',514,300)
        s.attack_run='out';s.attack_origin=[514,300];s.heading=math.pi
        self.advance(s,[e],1)
        self.assertEqual(s.attack_run,'regroup')
        self.advance(s,[],9)
        self.assertEqual(s.attack_run,'')

    def test_remote_repairer_does_not_slow_healthy_cruiser(self):
        a=self.ship(10001,'CL','Red',500,300);b=self.ship(10002,'CL','Red',700,500)
        a.order='Move';b.order='Repair';b.hp=b.max_hp*.25;b.engine=.8
        self.w.formations=[Formation(11000,'Group','Red','Task force',members=[a.id,b.id])]
        self.assertEqual(self.w.group_speed(a),self.w.ship_speed(a))
        b.x,b.y=501,300;b.order='Move'
        self.assertEqual(self.w.group_speed(a),self.w.ship_speed(b))

    def test_bb_and_dd_do_not_share_destroyer_range(self):
        a=self.ship(10001,'BB','Red',500,300);b=self.ship(10002,'DD','Red',500,303)
        e=self.ship(10003,'CA','Blue',520,300)
        f=Formation(11000,'Group','Red','Task force',members=[a.id,b.id]);self.w.formations=[f]
        self.w.plan_line_of_battle(f,[a,b],e)
        self.assertGreater(math.dist(a.station,[e.x,e.y]),14)
        self.assertLess(math.dist(b.station,[e.x,e.y]),9)

    def test_retiring_runner_is_not_reassigned_to_attack(self):
        a=self.ship(10001,'DD','Red',500,300);e=self.ship(10002,'CA','Blue',506,300)
        f=Formation(11000,'Group','Red','Task force',members=[a.id]);self.w.formations=[f]
        a.attack_run='out';a.destination=[480,300];a.order='Move'
        self.w.plan_torpedo_strike(f,[a],e)
        self.assertEqual(a.destination,[480,300])
        self.w.order_ships([a.id],'Engage',[503,300],e.id,manual=False)
        self.assertEqual(a.order,'Move')

    def test_repair_escape_preserves_port_and_opens_distance(self):
        a=self.ship(10001,'CA','Red',500,300);e=self.ship(10002,'BB','Blue',508,300)
        a.order='Repair';a.target=123;a.destination=[530,300]
        self.advance(a,[e],15)
        self.assertGreater(math.hypot(a.x-e.x,a.y-e.y),12)
        self.assertEqual((a.order,a.target,a.destination),('Repair',123,[530,300]))

    def test_gunline_does_not_keep_closing_on_destroyer(self):
        a=self.ship(10001,'CA','Red',500,300);e=self.ship(10002,'DD','Blue',510,300)
        a.order='Engage';a.target=e.id;a.tactical_role='gunline'
        self.advance(a,[e],20)
        self.assertGreater(math.hypot(a.x-e.x,a.y-e.y),8)

    def test_unseen_enemy_does_not_trigger_repair_evasion(self):
        a=self.ship(10001,'CA','Red',500,300);self.ship(10002,'BB','Blue',508,300)
        a.order='Repair';a.destination=[530,300]
        self.assertFalse(self.w.tactical_move(a,.25,[],a.destination))

    def test_only_near_approaching_wakes_trigger_evasion(self):
        a=self.ship(10001,'CA','Red',500,300);a.order='Move';a.destination=[530,300]
        t=Torpedo('Blue',510,300,-1,0);self.w.torpedoes=[t]
        self.assertFalse(self.w.tactical_move(a,.25,[],a.destination))
        t.x=502
        self.assertTrue(self.w.tactical_move(a,.25,[],a.destination))
        self.assertNotEqual(a.heading,0)

    def test_fast_attacker_stages_for_nearby_partner(self):
        a=self.ship(10001,'DD','Red',508,300);b=self.ship(10002,'DD','Red',500,300)
        e=self.ship(10003,'BB','Blue',520,300)
        f=Formation(11000,'Group','Red','Task force',members=[a.id,b.id]);self.w.formations=[f]
        self.w.plan_torpedo_strike(f,[a,b],e)
        self.assertEqual(a.tactical_role,'rally');self.assertEqual(b.tactical_role,'torpedo')
        a.attack_run='in'
        self.w.plan_torpedo_strike(f,[a,b],e)
        self.assertEqual(a.tactical_role,'torpedo')

    def test_helm_obeys_turn_limit(self):
        a=self.ship(10001,'DD','Red',500,300);e=self.ship(10002,'CA','Blue',506,300)
        a.attack_run='out';before=a.heading;limit=self.w.turn_rate(a)*.25
        self.w.tactical_move(a,.25,[e])
        self.assertLessEqual(abs(a.heading-before),limit+1e-9)

    def test_escape_point_avoids_threat_on_route_home(self):
        a=self.ship(10001,'CA','Red',500,300)
        point=self.w.escape_point(a,[[508,300]])
        self.assertLess(point[0],500)

    def test_manual_move_is_not_replaced_by_an_unrequested_gun_duel(self):
        a=self.ship(10001,'CA','Blue',500,300);e=self.ship(10002,'BB','Red',508,300)
        a.order='Move';a.destination=[530,300]
        self.assertFalse(self.w.tactical_move(a,.25,[e],a.destination))

    def test_ai_transit_avoids_immediate_heavy_gunfire(self):
        a=self.ship(10001,'CL','Red',500,300);e=self.ship(10002,'BB','Blue',516,300)
        a.order='Move';a.destination=[530,300]
        self.advance(a,[e],10)
        self.assertGreater(math.hypot(a.x-e.x,a.y-e.y),18)
        self.assertEqual(a.destination,[530,300])

    def test_distant_reinforcement_cannot_disguise_local_inferiority(self):
        a=self.ship(10001,'DD','Red',500,300);e=self.ship(10002,'BB','Blue',508,300)
        b=self.ship(10003,'BB','Red',700,500)
        f=Formation(11000,'Group','Red','Task force',members=[a.id,b.id]);self.w.formations=[f]
        self.w.contacts['Red'][e.id]=[e.x,e.y,self.w.time,e.kind,e.hp]
        self.assertIsNotNone(self.w.heavier_force_near(f))

    def test_tick_does_not_move_or_turn_a_combat_ship_twice(self):
        w=copy.deepcopy(self.template)
        w.ai_timer=w.ai_purchase_at=w.operation_timer=1e9
        a=Ship(10001,'Runner','DD','Red','Test',850,180,55,attack_run='out',
               attack_origin=[856,180],destination=[856,180],order='Engage')
        e=Ship(10002,'Enemy','CA','Blue','Test',856,180,115,weapons='Hold fire')
        w.ships=[a,e];w.formations=[];w.campaigns=[];w._entity_count=-1;w.detect()
        start=[a.x,a.y];speed=w.ship_speed(a);limit=w.turn_rate(a)*.25
        w.tick(.25)
        self.assertLessEqual(math.dist(start,[a.x,a.y]),speed/60*.25+1e-8)
        self.assertLessEqual(abs(a.heading),limit+1e-8)

    def test_torpedo_leads_combat_motion_without_destination(self):
        a=self.ship(10001,'DD','Red',500,300);e=self.ship(10002,'CA','Blue',504,300)
        a.heading=math.radians(30);a.target=e.id;e.velocity=[0,.5]
        self.w.visible={'Red':{e.id},'Blue':{a.id}}
        self.w._entity_count=-1;self.w._aimed={}
        self.w.ship_combat(a,maneuver=False)
        self.assertTrue(self.w.torpedoes)
        self.assertGreater(self.w.torpedoes[0].dy,.4)

    def test_immediate_destroyer_threat_overrides_distant_preferred_target(self):
        a=self.ship(10001,'CA','Red',500,300);e=self.ship(10002,'BB','Blue',511,300)
        dd=self.ship(10003,'DD','Blue',506,300);a.target=e.id
        self.w.visible={'Red':{e.id,dd.id},'Blue':{a.id}}
        self.w._entity_count=-1;self.w._aimed={}
        self.w.ship_combat(a,maneuver=False)
        self.assertEqual(a.firing,dd.id)
        self.assertEqual(a.target,e.id)

    def test_player_repair_route_avoids_recent_known_ship_threats(self):
        a=self.ship(10001,'CA','Blue',500,300)
        a.order='Repair';a.destination=[550,300]
        self.w.contacts['Blue'][999]=[525,300,self.w.time,'BB',210]
        seen=[];route=self.w.board.route
        def capture(*args,**kwargs):
            seen.extend(kwargs.get('avoid',()))
            return route(*args,**kwargs)
        self.w.board.route=capture
        self.w.move(a,a.destination,self.w.ship_speed(a),.25)
        self.assertIn((525,300,19.0),seen)

    def test_new_maneuver_state_round_trips(self):
        # Keep the normal world's ports for the save loader's campaign invariants.
        w=copy.deepcopy(self.template);a=w.ships[0]
        a.attack_run='regroup';a.attack_origin=[500,300];a.attack_ready_at=900
        a.tactical_role='gunline';a.tactical_range=15
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'save.json';w.save(path);loaded=World.load(path)
        b=loaded.entity(a.id)
        self.assertEqual((b.attack_run,b.attack_origin,b.attack_ready_at,b.tactical_range),
                         ('regroup',[500,300],900,15))


if __name__=='__main__':unittest.main()
