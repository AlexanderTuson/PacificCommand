"""Torpedo discipline, prize selection and keeping clear of the batteries.

The last campaign's raiders put a quarter of their torpedoes into cargo
hulls, held their attack runs until the last fish had gone, and took most of
the damage that killed them from harbour defences they ran past. These are
the rules that answer that.
"""
import copy
import math
import unittest

from simulation import World, Ship, Island


class RaidingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.template = World(77, 11, 6)

    def setUp(self):
        self.w = copy.deepcopy(self.template)
        self.w.ai_timer = self.w.ai_purchase_at = 1e9

    def pair(self, victim_kind='CA', **victim):
        """A Red destroyer with full tubes, four miles off a Blue ship."""
        w = self.w
        red = Ship(10001, 'Raider', 'DD', 'Red', 'Test', 850, 180, 55,
                   torpedoes=w.ships[0].spec[5] if False else 8,
                   heading=0.0)
        red.torpedoes = red.spec[5]
        blue = Ship(10002, 'Quarry', victim_kind, 'Blue', 'Test', 854, 180,
                    115, heading=0.0, **victim)
        w.ships = [red, blue]
        w.formations = []
        w.campaigns = []
        w.detect()
        red.target = blue.id
        return red, blue

    def run_in(self, red, blue, ticks=40):
        """Tubes ready every tick, and the quarry kept afloat throughout.

        This is about how many torpedoes are spent and when the run breaks
        off, not about whether the target sinks, so she is patched up after
        every exchange rather than being given an impossible hull.
        """
        for _ in range(ticks):
            red.torpedo_cooldown = 0
            blue.hp = blue.max_hp
            blue.fire = blue.flooding = 0.0
            self.w.ship_combat(red)

    # -- torpedoes --------------------------------------------------------

    def test_a_merchantman_is_not_worth_the_whole_outfit(self):
        # Half the outfit is kept back for something that can shoot at us.
        red, blue = self.pair('AK', convoy=True)
        outfit = red.spec[5]
        self.run_in(red, blue)
        self.assertGreaterEqual(red.torpedoes, outfit*.5,
                                'a raider emptied her tubes into a cargo ship')

    def test_a_warship_is_worth_them(self):
        red, blue = self.pair('CA')
        outfit = red.spec[5]
        self.run_in(red, blue)
        self.assertLessEqual(red.torpedoes, outfit*.5)

    def test_she_turns_out_once_a_useful_salvo_has_gone(self):
        red, blue = self.pair('CA')
        outfit = red.spec[5]
        self.run_in(red, blue)
        self.assertEqual(red.attack_run, 'out')
        self.assertGreater(red.torpedoes, 0,
                           'she should break off before the last fish, not after')
        self.assertLessEqual(red.torpedoes, outfit*.5)

    def test_a_refilled_outfit_means_she_will_close_again(self):
        w = self.w
        ship = next(s for s in w.ships if s.side == 'Blue' and s.kind == 'DD')
        base = w.home_port('Blue')
        ship.x, ship.y = base.anchor
        ship.attack_run = 'out'
        ship.torpedoes = 0
        ship.order, ship.target = 'Repair', base.id
        base.supplies = 5000
        for _ in range(400):
            w.tick(1.0)
            if not ship.attack_run:
                break
        self.assertEqual(ship.attack_run, '')

    # -- what a raider goes for -------------------------------------------

    def test_a_laden_cargo_is_worth_a_few_miles(self):
        w = self.w
        from operations import Formation
        red = Ship(10001, 'Raider', 'CA', 'Red', 'Test', 850, 180, 115)
        empty = Ship(10002, 'Coaster', 'AK', 'Blue', '', 856, 180, 80,
                     convoy=True, cargo=90)
        laden = Ship(10003, 'Tanker', 'AK', 'Blue', '', 866, 180, 80,
                     convoy=True, material='Oil', material_amount=30)
        w.ships = [red, empty, laden]
        w.formations = [Formation(11000, 'Raider', 'Red', 'Task force', members=[red.id])]
        w.detect()
        self.assertIs(w.nearest_merchant(w.formations[0]), laden)

    def test_a_coaster_still_wins_when_the_prize_is_far_away(self):
        w = self.w
        from operations import Formation
        red = Ship(10001, 'Raider', 'CA', 'Red', 'Test', 850, 180, 115)
        empty = Ship(10002, 'Coaster', 'AK', 'Blue', '', 854, 180, 80,
                     convoy=True, cargo=90)
        laden = Ship(10003, 'Tanker', 'AK', 'Blue', '', 920, 180, 80,
                     convoy=True, material='Oil', material_amount=30)
        w.ships = [red, empty, laden]
        w.formations = [Formation(11000, 'Raider', 'Red', 'Task force', members=[red.id])]
        w.detect()
        self.assertIs(w.nearest_merchant(w.formations[0]), empty)

    # -- the batteries ----------------------------------------------------

    def test_an_escape_bearing_clears_the_harbour_guns(self):
        w = self.w
        from operations import Formation
        gun = next(i for i in w.islands if i.side == 'Blue' and i.naval)
        gun.battery = 60.0
        red = Ship(10001, 'Raider', 'CA', 'Red', 'Test',
                   gun.anchor[0]-26, gun.anchor[1], 115)
        w.ships = [red]
        f = Formation(11000, 'Raider', 'Red', 'Task force', members=[red.id])
        w.formations = [f]
        # A threat on the far side of the battery: running straight away
        # from it is running straight at the guns.
        threat = [gun.anchor[0]-70, gun.anchor[1]]
        away = w.away_from(f, threat)
        self.assertTrue(w.battery_clear(away, 'Red'),
                        'the escape bearing runs inside a battery')

    def test_a_transport_waits_outside_the_battery(self):
        w = self.w
        target = next(i for i in w.islands if i.side == 'Red' and not i.main)
        target.battery = 60.0
        ap = next(s for s in w.ships if s.side == 'Blue' and s.kind == 'AP')
        room = w.waiting_room(target, ap)
        self.assertGreaterEqual(math.dist(room, target.anchor), w.BATTERY_REACH)

    def sortie(self):
        from operations import Formation, Campaign
        red,blue=self.pair('AK',convoy=True)
        f=Formation(11000,'Raid','Red','Task force',members=[red.id])
        c=Campaign(11001,'Red','Raid','Trade raid',forces=[f.id])
        f.campaign=c.id
        self.w.formations=[f];self.w.campaigns=[c]
        return red,blue,f,c

    def test_successful_sortie_returns_and_stays_committed(self):
        red,blue,f,c=self.sortie()
        self.w.step_raid(c,[f])
        self.w.chronicle.dossier(red)['kills']=[{'kind':'AK'},{'kind':'AK'}]
        self.w.step_raid(c,[f])
        self.assertTrue(f.raid_returning)
        self.assertEqual(red.order,'Repair')
        self.w.step_raid(c,[f])
        self.assertEqual(red.order,'Repair')
        self.w.allocate('Red')
        self.assertNotIn(f.id,c.forces)

    def test_one_prize_returns_after_six_hours_and_refit_resets(self):
        red,blue,f,c=self.sortie()
        self.w.step_raid(c,[f])
        self.w.chronicle.dossier(red)['kills']=[{'kind':'AK'}]
        self.w.time+=360
        self.w.step_raid(c,[f])
        self.assertTrue(f.raid_returning)
        base=self.w.entity(f.home)
        red.x,red.y=base.anchor
        red.hp=red.max_hp;red.engine=1;red.ammo=100;red.torpedoes=red.spec[5];red.order='Hold'
        self.w.return_raider(f)
        self.assertFalse(f.raid_returning)
        self.w.step_raid(c,[f])
        self.assertEqual(f.raid_prizes,0)

    def test_unsafe_prize_does_not_hide_a_safe_merchant(self):
        red,blue,f,c=self.sortie()
        red.kind='CA';red.hp=red.max_hp
        blue.material='Oil';blue.material_amount=100
        battery=Island(12000,'Battery',blue.x,blue.y,'Blue',ax=blue.x,ay=blue.y,battery=60)
        safe=Ship(10003,'Safe cargo','AK','Blue','',825,180,80,convoy=True,cargo=90)
        self.w.ships.append(safe);self.w.islands=[battery]
        self.w.visible['Red']={blue.id,safe.id}
        self.assertIs(self.w.nearest_merchant(f),safe)

    def test_battery_route_checks_segments_not_just_destination(self):
        board=self.w.board
        start,end=[830,180],[890,180]
        avoid=((860,180,15),)
        self.assertFalse(board.safe_leg(start,end,avoid))
        path=board.route(start,end,avoid=avoid)
        self.assertTrue(path)
        for point in path:
            self.assertTrue(board.safe_leg(start,point,avoid))
            start=point
        self.assertEqual(path[-1],end)

    def test_inside_battery_can_escape_but_not_close(self):
        board=self.w.board;avoid=((860,180,15),)
        self.assertTrue(board.safe_leg([850,180],[830,180],avoid))
        self.assertFalse(board.safe_leg([850,180],[855,180],avoid))

    def test_refit_state_round_trips(self):
        import tempfile
        from pathlib import Path
        red,blue,f,c=self.sortie()
        f.raid_returning=True;f.raid_started=100;f.raid_prizes=2
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'save.json'
            self.w.save(path)
            loaded=World.load(path)
        force=next(x for x in loaded.formations if x.id==f.id)
        self.assertTrue(force.raid_returning)
        self.assertEqual(force.raid_prizes,2)

    def test_failed_safe_route_never_falls_back_through_guns(self):
        from unittest.mock import patch
        red,blue,f,c=self.sortie()
        self.w.islands=[Island(12000,'Gun',860,180,'Blue',ax=860,ay=180,battery=60)]
        red.x=840;red.order='Move';red.heading=0
        with patch.object(self.w.board,'route',return_value=[]):
            self.w.move(red,[890,180],30,1)
        self.assertEqual(red.x,840)

    def test_turning_ship_does_not_cut_inside_safe_route(self):
        red,blue,f,c=self.sortie()
        self.w.islands=[Island(12000,'Gun',860,180,'Blue',ax=860,ay=180,battery=60)]
        red.x=844.9;red.order='Move';red.heading=0
        red.route=[[840,160],[890,160]];red.nav_goal=[890,160]
        self.w.move(red,[890,160],30,1)
        self.assertTrue(self.w.battery_clear([red.x,red.y],'Red'))

    def test_known_heavy_escort_rules_out_prize(self):
        red,blue,f,c=self.sortie()
        red.kind='CA';red.hp=red.max_hp
        safe=Ship(10003,'Safe','AK','Blue','',815,180,80,convoy=True,cargo=90)
        self.w.ships.append(safe);self.w.islands=[]
        self.w.visible['Red']={blue.id,safe.id}
        self.w.contacts['Red']={999:[blue.x,blue.y,self.w.time,'BB',210,210]}
        self.assertIs(self.w.nearest_merchant(f),safe)

    def test_hunt_waits_offshore_instead_of_ordering_a_blocked_harbour(self):
        from unittest.mock import patch
        red,blue,f,c=self.sortie()
        c.kind='Hunt'
        with patch.object(self.w,'nearest_warship',return_value=None):
            self.w.step_hunt(c,[f])
        self.assertTrue(self.w.battery_clear(red.destination,'Red'))

    def test_staff_cannot_strip_a_returning_raider(self):
        red,blue,f,c=self.sortie()
        f.raid_returning=True
        for n in range(4):
            ship=Ship(13000+n,'Reserve '+str(n),'CA','Red','',850,180,115)
            self.w.ships.append(ship);f.members.append(ship.id)
        before=list(f.members)
        self.assertIsNone(self.w.form_raider('Red',c))
        self.assertEqual(f.members,before)


if __name__ == '__main__':
    unittest.main()
