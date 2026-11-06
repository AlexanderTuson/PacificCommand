"""How the opponent's staff decides things.

Everything here came out of one real save: three and a half days in which
the opponent opened eighteen campaigns, abandoned fourteen, proposed the
same landing thirteen times, took no ground at all, and put a battleship
on the player's home anchorage before a single hull had been sighted.
"""
import os
os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'
import math
import unittest
from aicommand import RAIDER_WORTH, WARSHIPS
from simulation import World, DAY


class HighCommandTests(unittest.TestCase):
    def setUp(self):
        self.w = World(77, 13, 15)

    # -- the opening ------------------------------------------------------

    def test_the_staff_does_not_meet_on_the_opening_tick(self):
        w = self.w
        self.assertGreaterEqual(w.staff_at['Red'], w.FIRST_CONFERENCE)
        self.assertFalse([c for c in w.campaigns if c.side == 'Red'],
                         'the war is planned before it has started')

    def test_every_opening_fleet_lies_at_its_own_harbours(self):
        w = self.w
        for side in ('Blue', 'Red'):
            home = {i.geo_id for i in w.islands if i.side == side}
            ours = [i for i in w.islands if i.side == side]
            for s in w.ships:
                if s.side != side or s.convoy:
                    continue
                near = min(math.dist((s.x, s.y), (i.x, i.y)) for i in ours)
                with self.subTest(ship=s.name):
                    self.assertLess(near, 60, f'{s.name} starts away from home')

    def test_the_first_raid_is_not_aimed_at_the_enemy_capital(self):
        # With nothing sighted there is nothing to know. The staff used to
        # fall straight back on the water off the player's headquarters.
        w = self.w
        w.contacts['Red'] = {}
        lane = w.richest_lane('Red')
        theirs = w.board.region_at(*w.home_port('Blue').anchor)
        self.assertIsNotNone(lane)
        if theirs:
            self.assertNotEqual(lane, theirs['id'])

    def test_a_battleship_is_never_sent_out_as_a_raider(self):
        self.assertEqual(RAIDER_WORTH['BB'], 0)
        w = self.w
        campaign = w.open_campaign('Red', 'Raid', None, 1.4, 'test')
        for _ in range(6):
            squadron = w.form_raider('Red', campaign)
            if squadron is None:
                break
            for s in w.members(squadron):
                self.assertNotEqual(s.kind, 'BB',
                                    'a capital ship was detached to the trade routes')

    # -- commitment -------------------------------------------------------

    def test_an_objective_given_up_is_left_alone_for_a_while(self):
        w = self.w
        island = next(i for i in w.islands if i.side not in ('Blue', 'Red') and i.naval)
        c = w.open_campaign('Red', 'Seize', island.id, 2.8, 'test')
        c.state = 'Abandoned'
        self.assertTrue(w.regretted('Red', 'Seize', island.id))
        w.time += w.REGRET+1
        self.assertFalse(w.regretted('Red', 'Seize', island.id))

    def test_the_staff_runs_a_few_campaigns_rather_than_many(self):
        w = self.w
        w.time = w.FIRST_CONFERENCE
        for _ in range(8):
            w.think('Red')
            w.time += w.THINK_EVERY
        self.assertLessEqual(len(w.committed('Red')), w.MAX_CAMPAIGNS)

    def test_a_landing_is_not_proposed_with_nobody_to_carry_it_out(self):
        w = self.w
        # Empty every transport's hold: there is now no landing party.
        for s in w.ships:
            if s.kind == 'AP' and s.side == 'Red':
                for unit in w.embarked(s):
                    unit.aboard = None
                s.hold = []
        self.assertFalse(w.landing_party('Red'))
        w.time = w.FIRST_CONFERENCE
        for _ in range(6):
            w.think('Red')
            w.time += w.THINK_EVERY
        self.assertFalse([c for c in w.campaigns
                          if c.side == 'Red' and c.kind == 'Seize'])

    def test_a_force_short_of_its_allocation_stays_at_its_moorings(self):
        w = self.w
        self.assertGreaterEqual(w.FORCES_WANTED['Seize'], 3)
        self.assertGreaterEqual(w.FORCES_WANTED['Hunt'], 3)
        self.assertGreater(w.FORCE_MARGIN, 1.0)

    # -- readiness --------------------------------------------------------

    def test_a_tired_ship_does_not_make_the_whole_fleet_ineligible(self):
        """The deadlock that stopped the opponent taking any ground.

        Allocation demanded every ship above 70%, nothing sent a ship at
        55% home, so no force was ever eligible and every landing starved.
        """
        w = self.w
        f = next(v for v in w.formations
                 if v.side == 'Red' and v.kind == 'Task force'
                 and len(w.combat_members(v)) >= 3)
        guns = w.combat_members(f)
        guns[0].hp = guns[0].max_hp*.56       # one tired destroyer
        self.assertFalse(w.force_ready(f), 'the strict test should still fail')
        self.assertTrue(w.force_fit(f), 'the force is still worth using')

    def test_a_half_dead_ship_is_sent_home(self):
        w = self.w
        f = next(v for v in w.formations if v.side == 'Red' and w.members(v))
        ship = w.combat_members(f)[0]
        ship.hp = ship.max_hp*.5
        bases = [i for i in w.islands if i.side == 'Red' and i.level >= 1]
        w.send_to_dock('Red', bases)
        self.assertEqual(ship.order, 'Repair')

    # -- raiding ----------------------------------------------------------

    def test_a_raider_goes_home_once_she_has_taken_a_prize(self):
        w = self.w
        campaign = w.open_campaign('Red', 'Raid', None, 1.4, 'test')
        squadron = w.form_raider('Red', campaign)
        self.assertIsNotNone(squadron)
        squadron.raid_started = w.time
        squadron.raid_kills_base = w.raid_kills(squadron)
        w.step_raid(campaign, [squadron])
        self.assertFalse(squadron.raid_returning, 'nothing sunk yet')
        # Credit the squadron with one merchantman.
        for s in w.members(squadron):
            w.chronicle.dossiers.setdefault(s.id, {}).setdefault('kills', []).append(
                {'time': w.time, 'victim': 'a freighter', 'kind': 'AK',
                 'side': 'Blue', 'place': 'at sea'})
            break
        w.step_raid(campaign, [squadron])
        self.assertTrue(squadron.raid_returning,
                        'a raider that has been seen should not linger')


if __name__ == '__main__':
    unittest.main()
