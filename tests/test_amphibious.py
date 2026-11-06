"""Landings: how much force goes ashore, and what happens when it is spent.

The failure these were written against is a measured one. Over twenty
days the opponent opened three landing operations and abandoned all
three; it lost every transport it had by the seventh day, rebuilt at
most two, and took no ground at all for the last thirteen. The landings
it did make put one regiment on a beach because nothing ever asked how
much force the place wanted.
"""
import os
os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'
import math
import unittest
from simulation import World


def quiet(seed=77):
    w = World(seed, 13, 15)
    w.ai_timer = 1e9
    w.ai_purchase_at = 1e9
    w.operation_timer = 1e9
    w.army_sides = ('Red',)
    return w


def home_of(w, side='Red'):
    return next(i for i in w.islands if i.side == side and i.main)


class ForceSizingTests(unittest.TestCase):
    def setUp(self):
        self.w = quiet()
        self.place = next(i for i in self.w.islands
                          if i.side not in ('Blue', 'Red') and i.naval)

    def test_two_regiments_is_the_floor(self):
        self.place.garrison = 0
        self.place.battery = 0
        lf = self.w.board.landform
        land = lf.island_at(int(self.place.x), int(self.place.y))
        alone = next((i for i in self.w.islands
                      if i.side not in ('Blue', 'Red') and i.naval
                      and lf.island_at(int(i.x), int(i.y)) == land
                      and sum(1 for j in self.w.islands
                              if j is not i and j.side != 'Red'
                              and lf.island_at(int(j.x), int(j.y)) == land) == 0),
                     None)
        if alone is None:
            self.skipTest('every harbour here shares its island')
        alone.garrison = 0
        alone.battery = 0
        self.assertEqual(self.w.troops_wanted('Red', alone), 2)

    def test_a_crowded_island_wants_more_than_an_empty_one(self):
        lf = self.w.board.landform
        counts = {}
        for i in self.w.islands:
            if i.side not in ('Blue', 'Red') and i.naval:
                land = lf.island_at(int(i.x), int(i.y))
                counts.setdefault(land, []).append(i)
        crowded = max(counts.values(), key=len)
        if len(crowded) < 2:
            self.skipTest('no island here carries two harbours')
        busy = crowded[0]
        for i in self.w.islands:
            i.garrison = 0
            i.battery = 0
        lonely = min((v[0] for v in counts.values() if len(v) == 1),
                     key=lambda i: i.id, default=None)
        if lonely is None:
            self.skipTest('every harbour here shares its island')
        self.assertGreater(self.w.troops_wanted('Red', busy),
                           self.w.troops_wanted('Red', lonely))

    def test_a_stronger_garrison_wants_more_men(self):
        self.place.garrison = 10
        light = self.w.troops_wanted('Red', self.place)
        self.place.garrison = 160
        heavy = self.w.troops_wanted('Red', self.place)
        self.assertGreater(heavy, light)

    def test_guns_count_too(self):
        self.place.battery = 0
        quiet_ = self.w.troops_wanted('Red', self.place)
        self.place.battery = 100
        armed = self.w.troops_wanted('Red', self.place)
        self.assertGreater(armed, quiet_)

    def test_an_enemy_army_on_the_ground_counts_most(self):
        self.place.garrison = 20
        self.place.battery = 0
        alone = self.w.troops_wanted('Red', self.place)
        for n in range(2):
            spot = self.w.dry_ground([self.place.x+n, self.place.y])
            if spot:
                self.w.add_infantry('Blue', spot[0], spot[1])
        self.assertGreater(self.w.troops_wanted('Red', self.place), alone)

    def test_it_never_asks_for_more_than_it_could_ever_lift(self):
        self.place.garrison = 900
        self.place.battery = 900
        self.assertLessEqual(self.w.troops_wanted('Red', self.place), 6)

    def test_the_staff_does_not_pick_what_it_cannot_lift(self):
        for s in list(self.w.ships):
            if s.side == 'Red' and s.kind == 'AP':
                s.hp = 0
        self.w.ships = [s for s in self.w.ships if s.alive]
        self.assertEqual(self.w.berths('Red'), 0)
        picture = self.w.war_picture('Red')
        prize = self.w.best_objective('Red', picture, set())
        if prize is not None:
            self.assertLessEqual(self.w.troops_wanted('Red', prize), 2)


class ReadinessTests(unittest.TestCase):
    """An operation does not sail with one regiment if it could take four."""

    def setUp(self):
        self.w = quiet()
        self.place = next(i for i in self.w.islands
                          if i.side not in ('Blue', 'Red') and i.naval)
        self.place.garrison = 120
        self.force = next(f for f in self.w.formations
                          if f.side == 'Red' and f.kind == 'Task force'
                          and any(s.kind == 'AP'
                                  for s in self.w.members(f)))
        self.campaign = self.w.open_campaign('Red', 'Seize', self.place.id,
                                             2.8, 'test')
        self.campaign.forces.append(self.force.id)
        self.embark()
        self.concentrate()

    def embark(self, regiments=1):
        """Put a regiment in each hold.

        A transport commissioned at the founding sails empty: the
        sector's opening army stands in its towns and the staff embarks
        it when it wants a landing. Every test below is about what the
        hold holds, so the fixture fills it rather than run a staff that
        is switched off here.

        One apiece, not two, because a landing squadron is three
        transports now and `troops_wanted` never asks for more than
        six: load it two deep and the force is already up to strength
        against anything, so the tests about waiting for a fuller ship
        have nothing left to wait for.
        """
        for s in self.transports():
            for _ in range(regiments):
                self.w.add_infantry('Red', s.x, s.y, regiments=1, aboard=s)

    def concentrate(self):
        """Put the force together before asking whether it will sail.

        What these tests are about is the hold: how many regiments it
        takes to be worth landing and how long the ships wait for
        them. `operation_ready` also wants two escorts within 25 miles
        of a transport, which at the opening moorings is a fact about
        where `berth_point` happened to drop each hull — measured, the
        First Fleet's transport lies 28 miles out while its escorts
        cluster between 3 and 17, so the rule failed for reasons that
        have nothing to do with the men aboard. In play the force
        gathers before it sails; so it does here.
        """
        ships = self.w.members(self.force)
        lead = ships[0]
        for n, s in enumerate(ships[1:], 1):
            s.x, s.y = lead.x+(n % 3)*2.0, lead.y+(n//3)*2.0

    def transports(self):
        return [s for s in self.w.members(self.force) if s.kind == 'AP']

    def test_a_half_empty_transport_waits_while_men_are_available(self):
        for s in self.transports():
            for unit in self.w.embarked(s)[1:]:
                unit.aboard = None
                unit.x, unit.y = s.x, s.y
            s.hold = [u.id for u in self.w.embarked(s)]
        self.assertFalse(self.w.operation_ready(self.campaign, [self.force]))

    def test_one_regiment_is_never_a_landing(self):
        # One regiment in the whole squadron, not one in each hull:
        # the bar is what the force can put on the beach.
        kept = False
        for s in self.transports():
            for unit in self.w.embarked(s):
                if not kept:
                    kept = True
                    continue
                unit.aboard = None
                self.w.infantry.remove(unit)
            s.hold = [u.id for u in self.w.embarked(s)]
        # Nobody left ashore to make it up, and it still will not sail:
        # a single regiment put on a defended beach is a regiment lost.
        for u in list(self.w.infantry):
            if u.side == 'Red' and not u.embarked:
                self.w.infantry.remove(u)
        self.assertEqual(sum(self.w.regiments_aboard(s)
                             for s in self.transports()), 1)
        self.assertFalse(self.w.operation_ready(self.campaign, [self.force]))

    def test_a_weak_and_lonely_place_wants_only_what_is_aboard(self):
        # Nothing else on the island to walk down to the beachhead, no
        # guns and almost no garrison: the two regiments already in the
        # hold are the whole of what it takes.
        lf = self.w.board.landform
        land = lf.island_at(int(self.place.x), int(self.place.y))
        for i in self.w.islands:
            if (i is not self.place and i.side != 'Red'
                    and lf.island_at(int(i.x), int(i.y)) == land):
                i.side = 'Red'
        self.place.garrison = 20
        self.place.battery = 0
        self.assertEqual(self.w.troops_wanted('Red', self.place), 2)
        self.assertGreaterEqual(sum(self.w.regiments_aboard(s)
                                    for s in self.transports()), 2)
        self.assertTrue(self.w.operation_ready(self.campaign, [self.force]))

    def test_against_a_strong_place_it_fills_the_ships_first(self):
        self.place.garrison = 200
        self.place.battery = 100
        home = home_of(self.w)
        self.w.add_infantry('Red', home.x, home.y)   # somebody left to load
        self.assertGreater(self.w.troops_wanted('Red', self.place), 2)
        # A spare berth in every hull, and a place that wants more men
        # than the hulls will hold: fill them before sailing.
        self.assertTrue(any(self.w.lift(s) > 0 for s in self.transports()))
        self.assertFalse(self.w.operation_ready(self.campaign, [self.force]))

    def test_a_full_ship_sails_against_anything(self):
        self.place.garrison = 200
        self.place.battery = 100
        for s in self.transports():
            while self.w.lift(s) > 0:
                extra = self.w.add_infantry('Red', s.x, s.y, regiments=1,
                                            aboard=s)
                self.assertIsNotNone(extra)
            self.assertEqual(self.w.lift(s), 0)
        self.assertTrue(self.w.operation_ready(self.campaign, [self.force]),
                        'a full transport still would not sail')

    def test_after_two_days_it_sails_with_what_it_has(self):
        self.place.garrison = 200
        self.place.battery = 100
        home = home_of(self.w)
        self.w.add_infantry('Red', home.x, home.y)
        self.assertFalse(self.w.operation_ready(self.campaign, [self.force]))
        self.campaign.opened = self.w.time-self.w.LOADING_PATIENCE-1
        self.assertTrue(self.w.operation_ready(self.campaign, [self.force]),
                        'it sat at its moorings rather than go short-handed')

    def test_with_nobody_ashore_to_load_it_does_not_wait_at_all(self):
        self.place.garrison = 200
        self.place.battery = 100
        for u in list(self.w.infantry):
            if u.side == 'Red' and not u.embarked:
                self.w.infantry.remove(u)
        self.assertTrue(self.w.operation_ready(self.campaign, [self.force]),
                        'it waited for a second wave that does not exist')

    def test_landing_strength_counts_men_ashore_as_well_as_afloat(self):
        spot = self.w.dry_ground([self.place.x, self.place.y])
        self.assertIsNotNone(spot)
        self.w.add_infantry('Red', spot[0], spot[1])
        have, _want = self.w.landing_strength(self.campaign, [self.force],
                                              self.place)
        self.assertGreaterEqual(have, 3)


class SecondWaveTests(unittest.TestCase):
    def setUp(self):
        self.w = quiet()

    def test_an_emptied_transport_is_sent_back_to_load(self):
        ship = next(s for s in self.w.ships
                    if s.side == 'Red' and s.kind == 'AP')
        for unit in self.w.embarked(ship):
            unit.aboard = None
        ship.hold = []
        campaign = self.w.open_campaign('Red', 'Seize', None, 2.8, 'test')
        self.w.fetch_reinforcements(campaign, ship)
        self.assertEqual(ship.order, 'Repair')
        port = self.w.entity(ship.target)
        self.assertIsNotNone(port)
        self.assertEqual(port.side, 'Red')

    def test_she_goes_where_the_troops_are_waiting(self):
        ship = next(s for s in self.w.ships
                    if s.side == 'Red' and s.kind == 'AP')
        for unit in self.w.embarked(ship):
            unit.aboard = None
        ship.hold = []
        ports = [i for i in self.w.islands
                 if i.side == 'Red' and i.naval and i.supplies > 0]
        if len(ports) < 2:
            self.skipTest('one harbour: no choice to make')
        far = max(ports, key=lambda i: math.dist([ship.x, ship.y], i.anchor))
        spot = self.w.dry_ground([far.x, far.y])
        self.assertIsNotNone(spot)
        for _ in range(3):
            self.w.add_infantry('Red', spot[0], spot[1])
        campaign = self.w.open_campaign('Red', 'Seize', None, 2.8, 'test')
        self.w.fetch_reinforcements(campaign, ship)
        self.assertEqual(ship.target, far.id)

    def test_the_second_wave_is_written_down(self):
        ship = next(s for s in self.w.ships
                    if s.side == 'Red' and s.kind == 'AP')
        for unit in self.w.embarked(ship):
            unit.aboard = None
        ship.hold = []
        campaign = self.w.open_campaign('Red', 'Seize', None, 2.8, 'test')
        self.w.fetch_reinforcements(campaign, ship)
        self.assertTrue(any(k == 'second_wave'
                            for _t, k, _p in self.w.chronicle.events))


class LiftTests(unittest.TestCase):
    def test_the_yards_want_a_second_transport_before_anything_else(self):
        w = quiet()
        for s in list(w.ships):
            if s.side == 'Red' and s.kind == 'AP':
                s.hp = 0
        w.ships = [s for s in w.ships if s.alive]
        w.money['Red'] = 4000
        for material in w.stock['Red']:
            w.stock['Red'][material] = 4000
        w.ai_purchase()
        ordered = [q['item'] for q in w.build_queue if q['side'] == 'Red']
        self.assertIn('AP', ordered)


if __name__ == '__main__':
    unittest.main()
