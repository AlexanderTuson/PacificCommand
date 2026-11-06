"""The opponent's land staff: what it raises, and what it does with it.

Three things are being pinned. That it buys an army at all — which it
could not do while the yards spent every credit as it arrived. That the
army it buys is of mixed arms and each arm is used for what it is good
at. And that the orders it gives are *stable*: the failure that cost
more than any other was two divisions swapping garrisons for ever, each
marching past the other, twenty-seven thousand orders in one campaign.
"""
import os
os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'
import math
import unittest
from collections import Counter
from simulation import World
from armycommand import ARMS


def quiet(seed=77, buying=('Red',)):
    w = World(seed, 13, 15)
    w.ai_timer = 1e9
    w.ai_purchase_at = 1e9
    w.operation_timer = 1e9
    w.army_sides = buying
    return w


def home_of(w, side='Red'):
    return next(i for i in w.islands if i.side == side and i.main)


def disband(w, side='Red'):
    """Take the realm's opening army off the board.

    Every realm now opens with a division garrisoning each of its
    settlements and a field force at the seat of government, which is
    the right opening and the wrong fixture: a test about what the
    staff does with three divisions wants three divisions, not three
    on top of the seven the country already has. Clearing them first
    leaves each test saying exactly what it is about.
    """
    for u in [u for u in w.infantry if u.side == side]:
        if u.aboard is not None:
            ship = w.entity(u.aboard)
            if ship is not None and u.id in ship.hold:
                ship.hold.remove(u.id)
        u.regiments = []
    w.infantry = [u for u in w.infantry if u.side != side]


def transport(w, side='Red', quayside=False):
    """A transport of this side: the nearest one home, or one alongside.

    Not simply the first in the list. Where each hull moors is decided
    by `berth_point` from its fleet's roster, so trimming the opening
    establishment moved every one of them — and a test that wants a
    ship a division can walk down to wants the near one, not whichever
    happens to come first.
    """
    aps = [s for s in w.ships if s.side == side and s.kind == 'AP' and s.alive]
    if quayside:
        alongside = [s for s in aps if w.quay(s) is not None]
        assert alongside, 'no transport lies alongside a harbour'
        return alongside[0]
    home = home_of(w, side)
    return min(aps, key=lambda s: math.dist([s.x, s.y], [home.x, home.y]))


def ashore_near(w, side, place, kinds):
    out = []
    for n, kind in enumerate(kinds):
        a = math.tau*n/max(1, len(kinds))
        spot = None
        for radius in (1.5, 3.0, 5.0, 8.0):
            spot = w.dry_ground([place.x+math.cos(a)*radius,
                                 place.y+math.sin(a)*radius])
            if spot is not None:
                break
        u = w.add_infantry(side, *(spot or [place.x, place.y]), kind)
        if u is not None:
            out.append(u)
    return out


class RaisingPolicyTests(unittest.TestCase):
    """What the depots raise, now that there is nothing to raise *to*.

    There is no establishment. A realm grows its army for as long as
    it can pay for one, and what its character decides is the shape
    it grows into — so the question these ask is no longer "is it
    short of the target" but "is it raising the arm it is light on".
    """

    def setUp(self):
        self.w = quiet()

    def test_there_is_no_target_to_be_short_of(self):
        self.assertFalse(hasattr(self.w, 'army_wanted'))
        self.assertFalse(hasattr(self.w, 'army_shortfall'))
        self.assertFalse(hasattr(self.w, 'army_stand_down'))

    def test_the_shape_is_the_character_and_sums_to_one(self):
        shape = self.w.army_shape('Red')
        self.assertEqual(set(shape), set(ARMS))
        self.assertAlmostEqual(sum(shape.values()), 1.0)

    def test_with_nothing_raised_it_reaches_for_what_it_likes_most(self):
        shape = self.w.army_shape('Red')
        self.assertEqual(self.w.next_division('Red', {a: 0 for a in ARMS}),
                         max(shape, key=shape.get))

    def test_a_lopsided_army_is_corrected_toward_the_shape(self):
        shape = self.w.army_shape('Red')
        thin = min(shape, key=shape.get)
        glut = {a: (0 if a == thin else 40) for a in ARMS}
        self.assertEqual(self.w.next_division('Red', glut), thin)

    def test_a_line_army_and_a_mechanised_one_want_different_things(self):
        line = self.w.ARMY_CHARACTER['Line']
        tanks = self.w.ARMY_CHARACTER['Mechanised']
        self.assertGreater(line['Infantry'], tanks['Infantry'])
        self.assertGreater(tanks['Armour'], line['Armour'])

    def test_the_rolled_army_stays_inside_its_band(self):
        for side in self.w.powers:
            band = self.w.army_band(side)
            for arm, (lo, hi) in band.items():
                with self.subTest(side=side, arm=arm):
                    have = sum(1 for u in self.w.infantry
                               if u.side == side and u.kind == arm and u.alive)
                    self.assertGreaterEqual(have, lo)
                    self.assertLessEqual(have, hi)

    def test_a_bigger_country_is_in_a_bigger_band(self):
        big = self.w.army_band('Malay')
        small = self.w.army_band('Abra')
        self.assertGreater(sum(hi for _lo, hi in big.values()),
                           sum(hi for _lo, hi in small.values()))

    def test_but_the_bands_overlap(self):
        """A city-state can draw five infantry and Malay can draw
        five, which is the whole of how a small realm ever gets an
        opening worth playing."""
        big = self.w.army_band('Malay')['Infantry']
        small = self.w.army_band('Abra')['Infantry']
        self.assertLessEqual(big[0], small[1])

    def test_it_orders_the_arm_it_is_light_on(self):
        disband(self.w)
        self.w.money['Red'] = 9000
        placed = self.w.army_purchase('Red')
        self.assertGreater(placed, 0)
        ordered = [q['item'] for q in self.w.build_queue if q['side'] == 'Red']
        self.assertTrue(all(i in ARMS for i in ordered))

    def test_it_keeps_raising_with_nothing_to_stop_it(self):
        """The establishment used to stop here. Nothing does now but
        the treasury and the granary."""
        side = 'Red'
        self.w.money[side] = 200_000
        for material in self.w.stock[side]:
            self.w.stock[side][material] = 90_000
        before = sum(1 for u in self.w.infantry
                     if u.side == side and u.alive)
        for _ in range(12):
            self.w.army_purchase(side)
            for q in list(self.w.build_queue):
                q['finish'] = self.w.time-1
            self.w.economy(1.0)
        after = sum(1 for u in self.w.infantry if u.side == side and u.alive)
        self.assertGreater(after, before+4)

    def test_over_a_few_conferences_it_buys_every_arm_it_wants(self):
        side = max(self.w.powers,
                   key=lambda k: sum(1 for i in self.w.islands if i.side == k))
        for u in [u for u in self.w.infantry if u.side == side]:
            u.regiments = []
        self.w.money[side] = 60000
        for material in self.w.stock[side]:
            self.w.stock[side][material] = 9000
        for _ in range(26):
            self.w.army_purchase(side)
            for q in list(self.w.build_queue):
                q['finish'] = self.w.time-1
            self.w.economy(1.0)
        raised = Counter(u.kind for u in self.w.infantry
                         if u.side == side and u.alive)
        for arm in ARMS:
            self.assertGreater(raised[arm], 0, f'never raised any {arm}')

    def test_marines_are_raised_at_harbours(self):
        for base in self.w.recruiting_bases('Red', 'Marines'):
            self.assertTrue(base.naval)

    def test_it_will_not_raise_men_at_a_place_under_attack(self):
        home = home_of(self.w)
        self.w.add_infantry('Blue', home.x, home.y)
        self.assertNotIn(home, self.w.recruiting_bases('Red'))


class PurseTests(unittest.TestCase):
    def setUp(self):
        self.w = quiet()

    def test_the_yards_leave_the_army_its_share(self):
        self.w.money['Red'] = 400.0
        base = next(i for i in self.w.islands
                    if i.side == 'Red' and self.w.can_build_at('Red', i))
        self.assertGreater(self.w.army_reserve('Red'), 0)
        ok, why = self.w.yard_purchase('Red', base.id, 'DD')
        self.assertFalse(ok)
        self.assertIn('army', why.lower())

    def test_lift_is_never_held_back_from(self):
        self.w.money['Red'] = 400.0
        base = next(i for i in self.w.islands
                    if i.side == 'Red' and self.w.can_build_at('Red', i))
        ok, _why = self.w.yard_purchase('Red', base.id, 'AP')
        self.assertTrue(ok)

    def test_the_share_is_a_share_of_the_purse(self):
        """It used to be `ARMY_SHARE` per division the army was short
        of the establishment. With no establishment there is nothing
        to be short of, so the two services split the treasury and
        the land staff's claim rises and falls with it."""
        self.w.money['Red'] = 400.0
        lean = self.w.army_reserve('Red')
        self.w.money['Red'] = 2000.0
        self.assertGreater(self.w.army_reserve('Red'), lean)

    def test_the_player_is_not_taxed_for_an_army_he_did_not_ask_for(self):
        self.assertEqual(self.w.army_reserve('Blue'), 0.0)

    def test_nothing_is_held_back_that_cannot_be_spent(self):
        for i in self.w.islands:
            if i.side == 'Red':
                i.side = 'Neutral'
        self.assertEqual(self.w.army_reserve('Red'), 0.0)


class ObjectiveTests(unittest.TestCase):
    """The town is the objective, not the army standing in it.

    `army_orders` read `if enemy: fight_for; elif hostile: advance_on`,
    and `advance_on` is the only place a Besiege order is ever issued.
    That was written when a settlement stood empty, so the only troops
    on an island were a field army. Giving every settlement a garrison
    made `enemy` permanently non-empty, and on any contested island the
    staff spent the whole war chasing the field army while
    `advance_on` became unreachable code.

    Measured over six days of a land war between two realms sharing
    Natuna: twelve of thirteen divisions marching every day, six
    divisions lost between them, and not one of the enemy's towns ever
    with a division of ours inside reach. With the town as the
    objective the same war costs Marudu every settlement it holds in
    nine days.
    """

    def setUp(self):
        self.w = quiet()
        # Two realms sharing one island, so there is ground to march on.
        self.a, self.b = 'Malay', 'Marudu'
        self.w.army_sides = (self.a,)
        self.w.set_stance(self.a, self.b, 'War', 'test')

    def mine(self):
        return [u for u in self.w.infantry
                if u.alive and u.side == self.a and not u.embarked]

    def test_a_garrisoned_town_is_still_besieged(self):
        # The fixture only means anything while his towns are held.
        defended = [i for i in self.w.islands if i.side == self.b
                    and any(u.side == self.b and u.alive and not u.embarked
                            and math.dist([u.x, u.y], [i.x, i.y]) <= 3.0
                            for u in self.w.infantry)]
        self.assertTrue(defended, 'his towns have no garrisons to ignore')
        self.w.army_orders(self.a)
        self.assertTrue(any(u.order == 'Besiege' for u in self.mine()),
                        'the staff never ordered a siege of anything')

    def test_an_enemy_on_our_own_ground_is_dealt_with_first(self):
        town = next(i for i in self.w.islands if i.side == self.a)
        spot = self.w.dry_ground([town.x+2, town.y]) or [town.x, town.y]
        raider = self.w.add_infantry(self.b, spot[0], spot[1])
        self.assertIsNotNone(raider)
        self.w.army_orders(self.a)
        self.assertFalse(any(u.order == 'Besiege' for u in self.mine()),
                         'it marched off to besiege with an enemy at home')

    def test_a_staff_with_nothing_to_fight_garrisons_and_stages(self):
        self.w.set_stance(self.a, self.b, 'Peace', 'test')
        self.w.army_orders(self.a)
        self.assertFalse(any(u.order == 'Besiege' for u in self.mine()))


class DeploymentTests(unittest.TestCase):
    def setUp(self):
        self.w = quiet()
        disband(self.w)
        self.home = home_of(self.w)

    def test_a_settlement_gets_a_garrison(self):
        # The threat is put there rather than hoped for. A garrison is
        # dealt only to ground somebody is coming for, and this passed
        # for a while on the accident that a Blue destroyer happened to
        # lie within `THREATENED` of Red's harbour at the opening — so
        # redealing the opening squadrons, which moved her, broke a
        # test about garrisons. An enemy ship offshore and in sight is
        # the cheapest honest threat: she is not a division, so the
        # staff does not read her as an incursion to be fought.
        watcher = next(s for s in self.w.ships
                       if s.side == 'Blue' and s.alive and not s.convoy)
        watcher.x, watcher.y = self.home.x+8, self.home.y
        self.w.visible.setdefault('Red', set()).add(watcher.id)
        self.assertTrue(self.w.threatened('Red', self.home))
        army = ashore_near(self.w, 'Red', self.home,
                           ['Infantry']*2+['Marines'])
        for u in army:
            u.x, u.y = self.w.dry_ground([self.home.x+14, self.home.y]) \
                or [u.x, u.y]
        self.w.army_orders('Red')
        self.assertTrue(any(u.order == 'March' and u.destination
                            and math.dist(u.destination,
                                          [self.home.x, self.home.y]) < 3
                            for u in army))

    def test_garrisons_are_not_re_dealt_every_cycle(self):
        ashore_near(self.w, 'Red', self.home, ['Infantry']*4)
        self.w.army_orders('Red')
        self.w.army_orders('Red')
        before = sum(1 for _t, k, _p in self.w.chronicle.events
                     if k == 'march_order')
        for _ in range(8):
            self.w.army_orders('Red')
        after = sum(1 for _t, k, _p in self.w.chronicle.events
                    if k == 'march_order')
        self.assertEqual(after, before,
                         'the staff re-issued orders that had not changed')

    def test_surplus_divisions_stage_at_the_harbour(self):
        army = ashore_near(self.w, 'Red', self.home, ['Infantry']*6)
        port = self.w.embarkation_port('Red', self.w.land_of(
            [self.home.x, self.home.y]))
        self.assertIsNotNone(port)
        for _ in range(3):
            self.w.army_orders('Red')
        bound = [u for u in army
                 if u.destination
                 and math.dist(u.destination, [port.x, port.y]) < 3]
        standing = [u for u in army
                    if math.dist([u.x, u.y], [port.x, port.y])
                    <= self.w.GARRISON_REACH]
        self.assertTrue(bound or standing)

    def test_artillery_stands_off_behind_the_line(self):
        gun = ashore_near(self.w, 'Red', self.home, ['Artillery'])[0]
        spot = self.w.dry_ground([self.home.x+10, self.home.y])
        self.assertIsNotNone(spot)
        foe = self.w.add_infantry('Blue', spot[0], spot[1])
        ashore_near(self.w, 'Red', self.home, ['Infantry']*2)
        self.w.army_orders('Red')
        if gun.destination:
            self.assertGreater(math.dist(gun.destination, [foe.x, foe.y]),
                               self.w.GUN_LINE*.6)

    def test_armour_is_not_sent_into_ground_it_cannot_fight_on(self):
        lf = self.w.board.landform
        tank = ashore_near(self.w, 'Red', self.home, ['Armour'])[0]
        bad = None
        for radius in range(3, 30):
            for n in range(24):
                a = math.tau*n/24
                spot = self.w.dry_ground([self.home.x+math.cos(a)*radius,
                                          self.home.y+math.sin(a)*radius])
                if spot and lf.armour_at(int(spot[0]), int(spot[1])) < .5:
                    bad = spot
                    break
            if bad:
                break
        if bad is None:
            self.skipTest('no country bad for armour near this base')
        foe = self.w.add_infantry('Blue', bad[0], bad[1])
        # Enough of ours to be pressing, so the refusal is the ground.
        ashore_near(self.w, 'Red', self.home, ['Infantry']*4)
        self.w.army_orders('Red')
        if tank.destination:
            self.assertGreater(math.dist(tank.destination, [foe.x, foe.y]), 2.0)

    def test_a_division_on_its_own_falls_back_instead_of_attacking(self):
        lone = ashore_near(self.w, 'Red', self.home, ['Infantry'])[0]
        spot = self.w.dry_ground([self.home.x+8, self.home.y])
        self.assertIsNotNone(spot)
        for n in range(3):
            self.w.add_infantry('Blue', spot[0], spot[1]+n*.4)
        self.w.army_orders('Red')
        if lone.destination:
            self.assertLess(math.dist(lone.destination, spot),
                            math.dist([lone.x, lone.y], spot)+1e-6)
            self.assertGreater(math.dist(lone.destination, spot), 3.0)


class DiggingTests(unittest.TestCase):
    def setUp(self):
        self.w = quiet()
        self.home = home_of(self.w)

    def test_it_marks_a_line_where_there_is_something_to_defend(self):
        work = self.w.army_fortify('Red')
        self.assertIsNotNone(work)
        self.assertEqual(work.side, 'Red')
        self.assertGreaterEqual(work.length, 1.0)

    def test_it_does_not_cover_the_same_place_twice(self):
        first = self.w.army_fortify('Red')
        self.assertIsNotNone(first)
        first.progress = 100.0
        first.finished_at = self.w.time
        again = self.w.army_fortify('Red')
        if again is not None:
            self.assertGreater(
                self.w.near_line([self.home.x, self.home.y], again)[0],
                self.w.LINE_STAND)

    def test_spare_infantry_are_put_on_the_line(self):
        work = self.w.army_fortify('Red')
        self.assertIsNotNone(work)
        army = ashore_near(self.w, 'Red', self.home, ['Infantry']*4)
        for _ in range(3):
            self.w.army_orders('Red')
        self.assertTrue(any(u.order == 'Fortify' for u in army))


class EmbarkationTests(unittest.TestCase):
    def setUp(self):
        self.w = quiet()
        self.home = home_of(self.w)

    def part_loaded(self):
        """A transport with two of her three berths full.

        She used to open that way: a hull commissioned with two
        regiments aboard, which was also the sector's only source of
        troops. The opening army is written out now and a starting
        hull sails empty, so a test about the third berth has to load
        the first two itself.
        """
        s = next(x for x in self.w.ships if x.side == 'Red' and x.kind == 'AP')
        s.hold = []
        for _ in range(2):
            u = self.w.add_infantry('Red', s.x, s.y, aboard=s, regiments=1)
            self.assertIsNotNone(u)
        return s

    def test_a_transport_lifts_three_regiments(self):
        s = self.part_loaded()
        self.assertEqual(self.w.regiments_aboard(s), 2)
        self.assertEqual(self.w.lift(s), 1)

    def test_a_starting_transport_sails_empty(self):
        for s in self.w.ships:
            if s.kind == 'AP':
                self.assertEqual(self.w.regiments_aboard(s), 0, s.name)

    def test_a_transport_built_in_the_war_still_brings_her_complement(self):
        s = self.w.add_ship('Trial', 'AP', 'Red', None,
                            self.home.anchor[0], self.home.anchor[1])
        self.assertEqual(self.w.regiments_aboard(s), 2)

    def test_a_division_will_not_fit_in_one_spare_berth(self):
        s = self.part_loaded()
        u = self.w.add_infantry('Red', self.home.x, self.home.y)
        u.x, u.y = s.x, s.y
        ok, why = self.w.embark(u, s)
        self.assertFalse(ok)
        self.assertIn('berth', why)

    def test_an_emptied_transport_takes_a_division(self):
        s = next(x for x in self.w.ships if x.side == 'Red' and x.kind == 'AP')
        for unit in self.w.embarked(s):
            unit.aboard = None
        s.hold = []
        u = self.w.add_infantry('Red', self.home.x, self.home.y)
        u.x, u.y = s.x, s.y
        ok, _why = self.w.embark(u, s)
        self.assertTrue(ok)
        self.assertEqual(self.w.lift(s), 0)

    def test_the_embark_order_walks_a_division_down_to_the_ship(self):
        # She has to be able to walk to it, so the ship wanted here is
        # one lying alongside a harbour and the ground wanted is inland
        # of *that* harbour. The transport nearest the headquarters
        # moors 28 miles offshore, and no division walks over water.
        s = transport(self.w, quayside=True)
        port = self.w.quay(s)
        for unit in list(self.w.embarked(s)):
            unit.aboard = None
            self.w.infantry.remove(unit)
        s.hold = []
        inland = self.w.dry_ground([port.x+6, port.y]) or [port.x, port.y]
        u = self.w.add_infantry('Red', inland[0], inland[1])
        self.w.order_troops([u.id], 'Embark', [s.x, s.y], s.id)
        for _ in range(60*24*4):
            self.w.tick(1.0)
            if u.embarked or u.order != 'Embark':
                break
        self.assertTrue(u.embarked, f'she never got aboard ({u.order})')
        self.assertIn(u.id, s.hold)

    def test_a_division_in_the_town_can_board_a_ship_at_the_anchorage(self):
        """The quay is the reach, not the distance over the water."""
        s = transport(self.w, quayside=True)
        for unit in list(self.w.embarked(s)):
            unit.aboard = None
            self.w.infantry.remove(unit)
        s.hold = []
        port = self.w.quay(s)
        self.assertIsNotNone(port, 'no harbour under the opening moorings')
        u = self.w.add_infantry('Red', port.x, port.y)
        ok, why = self.w.embark(u, s)
        self.assertTrue(ok, why)

    def test_the_quayside_no_longer_conjures_troops(self):
        s = next(x for x in self.w.ships if x.side == 'Red' and x.kind == 'AP')
        for unit in self.w.embarked(s):
            unit.aboard = None
        s.hold = []
        port = next(i for i in self.w.islands if i.side == 'Red' and i.naval)
        port.supplies = 600
        s.x, s.y = port.anchor
        s.order = 'Repair'
        s.target = port.id
        before = len(self.w.infantry)
        for _ in range(60*8):
            self.w.tick(1.0)
        self.assertLessEqual(len(self.w.infantry), before,
                             'a transport invented a division alongside')

    def test_it_never_strips_a_landmass_of_its_last_division(self):
        s = next(x for x in self.w.ships if x.side == 'Red' and x.kind == 'AP')
        for unit in self.w.embarked(s):
            unit.aboard = None
        s.hold = []
        s.order = 'Hold'
        port = self.w.quay(s) or self.home
        only = self.w.add_infantry('Red', port.x, port.y)
        self.w.infantry = [u for u in self.w.infantry
                           if u is only or u.side != 'Red']
        self.w.army_embark('Red')
        self.assertNotEqual(only.order, 'Embark')


if __name__ == '__main__':
    unittest.main()
