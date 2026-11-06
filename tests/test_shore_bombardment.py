"""Naval gunfire against troops ashore.

The shape being pinned is the one that makes a battleship terrible and
not decisive: she takes hours rather than minutes, she takes longer and
longer the thinner the division gets, and she never finishes it. The
numbers are measured rather than asserted by eye — the yardstick is that
one battleship breaks a fresh division in about half a day on open
ground, and in two days if it has dug in.
"""
import os
os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'
import math
import unittest
import simulation
from simulation import World


def quiet(seed=77):
    w = World(seed, 13, 15)
    w.ai_timer = 1e9
    w.ai_purchase_at = 1e9
    w.operation_timer = 1e9
    return w


def clear_ground(w, land, reach=40.0):
    """Take everybody else's troops off the beach we are measuring on.

    These tests are about what a ship's guns do to a division, and the
    beach `beach()` finds lies 1.1 miles from Honolulu Anchorage — which
    now keeps a garrison standing in it, where before the realms were
    given an opening army there was not a soldier ashore anywhere in the
    sector. Measured, that garrison took 567 men off the mark in an
    hour on its own, so a battleship ordered to Hold looked as deadly as
    one ordered to Engage and the yardsticks read a third too fast.
    """
    for unit in list(w.infantry):
        if not unit.embarked and math.dist([unit.x, unit.y], land) <= reach:
            w.infantry.remove(unit)


def beach(w):
    """Dry land with deep water a few miles off it, and the water."""
    home = next(i for i in w.islands if i.side == 'Blue' and i.main)
    for radius in range(2, 40):
        for n in range(24):
            a = math.tau*n/24
            land = w.dry_ground([home.x+math.cos(a)*radius,
                                 home.y+math.sin(a)*radius])
            if land is None:
                continue
            sea = [land[0]+math.cos(a)*6, land[1]+math.sin(a)*6]
            if w.board.water(sea):
                return land, sea
    raise AssertionError('no beach on this map')


class ShellingTests(unittest.TestCase):
    def setUp(self):
        self.w = quiet()
        self.land, self.sea = beach(self.w)
        clear_ground(self.w, self.land)

    def gun(self, kind='BB', order='Engage', away=0.0):
        s = self.w.add_ship(f'{kind} one', kind, 'Blue', None,
                            self.sea[0]+away, self.sea[1])
        s.order = order
        s.destination = None
        return s

    def mark(self, kind='Infantry', side='Red'):
        return self.w.add_infantry(side, self.land[0], self.land[1], kind)

    def run_for(self, hours):
        for _ in range(int(hours*60*4)):
            self.w.tick(.25)

    def test_a_ship_with_a_fighting_order_shells_troops_in_reach(self):
        u = self.mark()
        self.gun()
        before = u.strength
        self.run_for(1)
        self.assertLess(u.strength, before)

    def test_a_ship_at_anchor_with_no_orders_does_not(self):
        u = self.mark()
        self.gun(order='Hold')
        before = u.strength
        self.run_for(1)
        self.assertEqual(u.strength, before)

    def test_she_does_not_shell_her_own_side(self):
        u = self.mark(side='Blue')
        self.gun()
        before = u.strength
        self.run_for(1)
        self.assertEqual(u.strength, before)

    def test_a_transport_has_nothing_to_shell_with(self):
        u = self.mark()
        self.gun('AP')
        before = u.strength
        self.run_for(1)
        self.assertEqual(u.strength, before)

    def test_out_of_range_is_out_of_range(self):
        u = self.mark()
        s = self.gun()
        s.x += self.w.ship_gun_range(s)+12
        before = u.strength
        self.run_for(1)
        self.assertEqual(u.strength, before)

    def test_something_afloat_comes_first(self):
        u = self.mark()
        s = self.gun()
        enemy = self.w.add_ship('Quarry', 'CL', 'Red', None,
                                self.sea[0]+2, self.sea[1]+2)
        before = u.strength
        # Laid on a ship: the beach waits.
        s.firing = enemy.id
        self.w.shore_bombardment(30.0)
        self.assertEqual(u.strength, before)
        # And the moment she is not, it does not.
        s.firing = None
        self.w.shore_bombardment(30.0)
        self.assertLess(u.strength, before)

    def test_the_heavier_gun_does_the_more_harm(self):
        """Men taken off, counted as they fall.

        Not `max_strength-strength`, which is a measure of how battered
        the division looks rather than of what the guns did: a regiment
        shelled out of existence leaves the roster altogether, taking
        its thousand off *both* sides of that subtraction. Measured, a
        battleship that took 1,134 men off in two hours — destroying
        the first regiment outright — read as 134 by that yardstick and
        so appeared to do less harm than a cruiser that took 640 off
        three regiments and killed none of them.
        """
        tolls = {}
        for kind in ('BB', 'CA', 'DD'):
            self.setUp()
            u = self.mark()
            self.gun(kind)
            taken = 0.0
            for _ in range(2*60*4):
                before = u.strength
                self.w.tick(.25)
                taken += max(0.0, before-u.strength)
            tolls[kind] = taken
        self.assertGreater(tolls['BB'], tolls['CA'])
        self.assertGreater(tolls['CA'], tolls['DD'])


class FalloffTests(unittest.TestCase):
    """The part the whole mechanic is for: it gets harder, not easier."""

    def setUp(self):
        self.w = quiet()
        self.land, self.sea = beach(self.w)
        clear_ground(self.w, self.land)

    def toll_at(self, share):
        # One ship for every measurement: gunnery quality is drawn per
        # hull, so two battleships are not the same battleship.
        if not hasattr(self, 'ship'):
            self.ship = self.w.add_ship('Hammer', 'BB', 'Blue', None,
                                        *self.sea)
        if not hasattr(self, 'unit'):
            self.unit = self.w.add_infantry('Red', self.land[0], self.land[1])
        for r in self.unit.regiments:
            r['men'] = r['max']*share
        return self.w.shore_toll(self.ship, self.unit, 1.0)

    def test_the_toll_falls_with_what_is_left_of_the_division(self):
        full = self.toll_at(1.0)
        half = self.toll_at(.5)
        tenth = self.toll_at(.1)
        self.assertLess(half, full*.5, 'the falloff is not even super-linear')
        self.assertLess(tenth, half*.2)

    def test_the_falloff_is_the_constant_it_says_it_is(self):
        full = self.toll_at(1.0)
        half = self.toll_at(.5)
        self.assertAlmostEqual(half/full, .5**simulation.SHORE_FALLOFF,
                               places=6)

    def test_shooting_from_further_off_is_worth_less(self):
        u = self.w.add_infantry('Red', self.land[0], self.land[1])
        s = self.w.add_ship('Hammer', 'BB', 'Blue', None, *self.sea)
        near = self.w.shore_toll(s, u, 1.0)
        s.x = u.x+self.w.ship_gun_range(s)*.95
        s.y = u.y
        far = self.w.shore_toll(s, u, 1.0)
        self.assertLess(far, near)

    def test_ground_and_entrenchment_protect_against_it(self):
        u = self.w.add_infantry('Red', self.land[0], self.land[1])
        s = self.w.add_ship('Hammer', 'BB', 'Blue', None, *self.sea)
        bare = self.w.shore_toll(s, u, 1.0)
        work, _ = self.w.lay_fortification(
            'Red', [[u.x-2, u.y], [u.x+2, u.y]])
        self.assertIsNotNone(work)
        work.progress = 100.0
        work.finished_at = self.w.time
        dug = self.w.shore_toll(s, u, 1.0)
        self.assertAlmostEqual(bare/dug, simulation.FORT_COVER, places=5)


class YardstickTests(unittest.TestCase):
    """How long it actually takes, which is the point of the whole thing."""

    def setUp(self):
        self.w = quiet()
        self.land, self.sea = beach(self.w)
        clear_ground(self.w, self.land)

    def siege(self, ships=1, dug=False, hours=40):
        u = self.w.add_infantry('Red', self.land[0], self.land[1])
        if dug:
            work, _ = self.w.lay_fortification(
                'Red', [[u.x-2, u.y], [u.x+2, u.y]])
            work.progress = 100.0
            work.finished_at = self.w.time
        for n in range(ships):
            s = self.w.add_ship(f'Hammer {n}', 'BB', 'Blue', None,
                                self.sea[0]+n*1.2, self.sea[1])
            s.order = 'Engage'
            s.destination = None
        broke = None
        for _ in range(int(hours*60*4)):
            self.w.tick(.25)
            if not u.alive:
                break
            if u.order == 'Retreat' and broke is None:
                broke = (self.w.time-360)/60
                break
        return u, broke

    def test_one_battleship_takes_the_better_part_of_a_day(self):
        """Measured at about seven hours, and never a kill."""
        u, broke = self.siege()
        self.assertIsNotNone(broke, 'she never broke the division at all')
        self.assertGreater(broke, 4.0, 'a division was levelled in an afternoon')
        self.assertLess(broke, 20.0, 'a battleship achieved nothing all day')
        self.assertTrue(u.alive, 'gunfire destroyed a division outright')

    def test_three_battleships_take_a_third_as_long(self):
        """Weight of shell adds; it does not compound.

        Three times the fire is three times the rate at every strength,
        so it is exactly a third of the time and not a ninth — the
        falloff does not reward concentration beyond the arithmetic.
        """
        _u, one = self.siege()
        self.setUp()
        _u, three = self.siege(ships=3)
        self.assertIsNotNone(one)
        self.assertIsNotNone(three)
        self.assertAlmostEqual(three/one, 1/3.0, delta=.08)

    def test_digging_in_roughly_doubles_how_long_it_takes(self):
        _u, bare = self.siege()
        self.setUp()
        _u, dug = self.siege(dug=True, hours=72)
        self.assertIsNotNone(dug)
        self.assertGreater(dug, bare*1.6)

    def test_gunfire_alone_cannot_finish_a_division(self):
        # She is kept on the beach — no retreat — and shelled all week.
        u = self.w.add_infantry('Red', self.land[0], self.land[1])
        s = self.w.add_ship('Hammer', 'BB', 'Blue', None, *self.sea)
        s.order = 'Engage'
        s.destination = None
        for _ in range(int(72*60)):
            self.w.tick(1.0)
            if u.order == 'Retreat':
                u.order = 'Hold'
                u.destination = None
            if not u.alive:
                break
        self.assertTrue(u.alive, 'three days of shelling wiped out a division')
        self.assertGreater(u.strength, 1.0)
        self.assertLess(u.strength, u.max_strength*.2)


if __name__ == '__main__':
    unittest.main()
