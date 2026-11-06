"""Losing: a capital, a country, and what the rest of the sector does.

Phase 3 took the victory condition out on purpose — there is no "win
the sector" any more — but a game where nothing can end is a game
where nothing is at stake. These are the two endings that are left.
A country driven out of its capital stops fighting, because what it
was fighting over is gone. A country driven off every acre it held
stops existing, and its treaties go with it. Both can happen to you.

The doctrine tests belong here for the same reason: the repertoire a
staff will attempt follows the weight of the country behind it, and
the weight now moves as the ground does.
"""
import os
os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'
import unittest
from simulation import World, PORT_MIN_BUILD
from chart import ChartArtwork
from diplomacy import WAR, PEACE, scale_of, tier_of


def quiet(seed=77, player=13, enemy=15):
    w = World(seed, player, enemy)
    w.ai_timer = 1e9
    w.ai_purchase_at = 1e9
    w.operation_timer = 1e9
    return w


def holdings(w, side):
    return [i for i in w.islands if i.side == side]


class CapitulationTests(unittest.TestCase):
    def setUp(self):
        self.w = quiet()
        # A realm with somewhere to move the government to.
        self.realm = max((p for p in self.w.powers.values()
                          if len(holdings(self.w, p.key)) >= 3),
                         key=lambda p: p.scale)
        self.foe = next(s for s in self.w.powers if s != self.realm.key)
        self.w.set_stance(self.realm.key, self.foe, WAR, 'test')
        self.seat = self.w.entity(self.realm.capital)

    def test_a_power_that_loses_its_capital_sues_for_peace(self):
        self.assertTrue(self.w.at_war(self.realm.key, self.foe))
        self.w.take_settlement(self.seat, self.foe, None)
        self.assertFalse(self.w.at_war(self.realm.key, self.foe))
        self.assertEqual(self.w.stance(self.realm.key, self.foe), PEACE)

    def test_it_sues_to_everybody_it_is_fighting_at_once(self):
        """There is no foreign office yet, so there are no terms.

        A country with its capital in enemy hands is not in a position
        to go on fighting one war because it only lost the other.
        """
        third = next(s for s in self.w.powers
                     if s not in (self.realm.key, self.foe))
        self.w.set_stance(self.realm.key, third, WAR, 'test')
        self.w.take_settlement(self.seat, self.foe, None)
        self.assertEqual(self.w.enemies_of(self.realm.key), frozenset())

    def test_the_government_moves_to_whatever_city_is_left(self):
        self.w.take_settlement(self.seat, self.foe, None)
        seat = self.w.entity(self.realm.capital)
        self.assertIsNotNone(seat)
        self.assertEqual(seat.side, self.realm.key)
        self.assertTrue(seat.capital)
        self.assertNotEqual(seat.id, self.seat.id)
        # And a seat has a slipway, which is the whole of what the
        # capital floor in `grade_ports` is for. A realm that cannot
        # lay down a hull anywhere is a realm that has been beaten
        # twice for losing once.
        if not seat.landlocked:
            self.assertGreaterEqual(seat.level, PORT_MIN_BUILD)

    def test_a_captured_capital_is_not_the_captors_capital(self):
        self.w.take_settlement(self.seat, self.foe, None)
        self.assertFalse(self.seat.capital)
        for key, power in self.w.powers.items():
            if power.extinct:
                continue
            flagged = [i for i in self.w.islands
                       if i.capital and i.side == key]
            with self.subTest(key):
                self.assertEqual(len(flagged), 1, [i.name for i in flagged])
                self.assertEqual(flagged[0].id, power.capital)

    def test_losing_an_ordinary_town_is_not_a_capitulation(self):
        town = next(i for i in holdings(self.w, self.realm.key)
                    if not i.capital)
        self.w.take_settlement(town, self.foe, None)
        self.assertTrue(self.w.at_war(self.realm.key, self.foe))

    def test_it_is_announced_and_written_down(self):
        self.w.take_settlement(self.seat, self.foe, None)
        self.assertTrue(any(k == 'capitulation' and p['side'] == self.realm.key
                            for _t, k, p in self.w.chronicle.events))
        self.assertTrue(any('sues for peace' in line
                            for _t, line in self.w.log))


class StrikingOffTests(unittest.TestCase):
    def setUp(self):
        self.w = quiet()
        self.small = min(self.w.powers.values(),
                         key=lambda p: len(holdings(self.w, p.key)))
        self.foe = next(s for s in self.w.powers if s != self.small.key)
        self.w.set_stance(self.small.key, self.foe, WAR, 'test')

    def overrun(self):
        for i in holdings(self.w, self.small.key):
            self.w.take_settlement(i, self.foe, None)

    def test_a_power_that_holds_nothing_ceases_to_exist(self):
        self.overrun()
        self.assertTrue(self.small.extinct)
        self.assertEqual(self.small.capital, -1)

    def test_its_treaties_go_with_it(self):
        self.overrun()
        left = [k for k in self.w.relations if self.small.key in k]
        self.assertEqual(left, [])
        self.assertEqual(self.w.enemies_of(self.foe)-{'Blue', 'Red'},
                         frozenset())

    def test_it_keeps_no_staff(self):
        self.overrun()
        self.assertNotIn(self.small.key, self.w.staff_order())
        self.assertNotIn(self.small.key, self.w.army_sides)
        self.assertFalse(self.w.automatic(self.small.key))

    def test_it_earns_nothing_more(self):
        self.overrun()
        before = self.w.money.get(self.small.key, 0.0)
        self.w.economy(600.0)
        self.assertAlmostEqual(self.w.money[self.small.key], before)

    def test_its_ships_are_still_where_they_were(self):
        """Being overrun does not sink a squadron at sea.

        It leaves one with nowhere to refuel, which settles the matter
        soon enough and settles it where the player can watch.
        """
        afloat = [s for s in self.w.ships
                  if s.side == self.small.key and s.alive]
        self.overrun()
        self.assertEqual([s for s in self.w.ships
                          if s.side == self.small.key and s.alive], afloat)

    def test_the_sector_runs_on_without_it(self):
        self.overrun()
        self.w.step(120)
        self.assertIsNone(self.w.winner)

    def test_it_is_written_down(self):
        self.overrun()
        self.assertTrue(any(k == 'struck_off' and p['side'] == self.small.key
                            for _t, k, p in self.w.chronicle.events))


class WeightTests(unittest.TestCase):
    """`scale` is the ground a country holds, so it has to move with it."""

    def setUp(self):
        self.w = quiet()

    def test_a_conquest_is_worth_something_and_a_loss_costs(self):
        taker = 'Blue'
        loser = max((p for p in self.w.powers.values()
                     if p.key not in ('Blue', 'Red')),
                    key=lambda p: len(holdings(self.w, p.key)))
        before = (self.w.powers[taker].scale, loser.scale)
        town = next(i for i in holdings(self.w, loser.key) if not i.capital)
        self.w.take_settlement(town, taker, None)
        self.assertGreater(self.w.powers[taker].scale, before[0])
        self.assertLess(loser.scale, before[1])
        self.assertEqual(self.w.powers[taker].scale,
                         scale_of(len(holdings(self.w, taker))))
        self.assertEqual(loser.tier, tier_of(len(holdings(self.w, loser.key))))

    def test_taking_ground_moves_a_country_into_a_bigger_band(self):
        """What conquest buys is no longer a larger establishment —
        there is none — but a larger *band*, and above all the trade
        to build with. The band is what a fresh campaign would deal
        this country if it opened at this size.
        """
        side = 'Blue'
        before = sum(hi for _lo, hi in self.w.naval_band(side).values())
        loser = next(p for p in self.w.powers.values()
                     if p.key not in ('Blue', 'Red')
                     and len(holdings(self.w, p.key)) >= 4)
        for i in holdings(self.w, loser.key)[:3]:
            self.w.take_settlement(i, side, None)
        self.assertGreater(
            sum(hi for _lo, hi in self.w.naval_band(side).values()), before)


# `EstablishmentTests` and `DemobilisationTests` stood here, and both
# went with the establishment itself. They pinned a staff building up
# to a target and discharging back down to it: one division garrisoning
# every settlement, a ceiling on the whole army, a peacetime cadre, and
# men sent home when a realm lost the ground that paid for them.
#
# None of that exists. A realm opens on a roll inside its band and then
# grows for as long as its trade will carry it, with nothing to come
# back down to — so losing ground costs a country the trade and the
# towns, not the troops it has already raised. What the opening roll
# guarantees is pinned in `tests/test_chancellery.py`
# (`OrderOfBattleTests`) and what the depots raise afterwards in
# `tests/test_army_command.py` (`RaisingPolicyTests`); neither belongs
# in a module about losing.


class TruceTests(unittest.TestCase):
    """A capitulation the winner undoes on the next tick is not one.

    The first shot being the declaration cuts both ways: it is what
    lets a war begin without a foreign office, and it is what would
    restart one the instant a besieging division pressed home against
    the country that had just given in.
    """

    def setUp(self):
        self.w = quiet()
        self.realm = max((p for p in self.w.powers.values()
                          if len(holdings(self.w, p.key)) >= 3),
                         key=lambda p: p.scale)
        self.foe = 'Blue'
        self.w.set_stance(self.realm.key, self.foe, WAR, 'test')
        self.w.take_settlement(self.w.entity(self.realm.capital),
                               self.foe, None)

    def test_the_surrender_buys_a_truce(self):
        self.assertTrue(self.w.truce(self.realm.key, self.foe))

    def test_the_war_cannot_simply_restart(self):
        port = next(i for i in holdings(self.w, self.realm.key) if i.naval)
        gun = next(s for s in self.w.ships if s.side == self.foe)
        self.assertFalse(self.w.provoke(self.foe, self.realm.key, 'test'))
        self.w.damage(port, 5.0, 'test', 'gunfire', attacker=gun)
        self.assertFalse(self.w.at_war(self.foe, self.realm.key))

    def test_a_landing_during_a_truce_is_called_off(self):
        port = next(i for i in holdings(self.w, self.realm.key) if i.naval)
        # Nothing opens loaded now: the whole sector's army starts
        # ashore, so the troops have to be put aboard to make a
        # landing to call off.
        ship = next(s for s in self.w.ships
                    if s.side == self.foe and s.kind == 'AP')
        unit = next(u for u in self.w.infantry if u.side == self.foe)
        ship.x, ship.y = unit.x, unit.y
        self.assertTrue(self.w.embark(unit, ship)[0])
        ship.x, ship.y = port.anchor
        ashore = len([u for u in self.w.infantry if u.alive])
        self.w.landing(ship, port, 1.0)
        self.assertFalse(self.w.at_war(self.foe, self.realm.key))
        self.assertEqual(len([u for u in self.w.infantry if u.alive]), ashore)
        self.assertEqual(ship.order, 'Hold')

    def test_it_runs_out(self):
        self.w.time += self.w.TRUCE+1
        self.assertFalse(self.w.truce(self.realm.key, self.foe))
        self.assertTrue(self.w.provoke(self.foe, self.realm.key, 'test'))

    def test_a_truce_survives_a_save(self):
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'save.json'
            self.w.save(path)
            back = World.load(path)
        self.assertTrue(back.truce(self.realm.key, self.foe))


class MarchingOrdersTests(unittest.TestCase):
    """An army takes ground from somebody it is already fighting.

    This was `i.side != side`, which is the same thing only while
    'not mine' and 'the enemy's' mean the same. With thirteen
    countries it meant every army marched on its neighbours' towns and
    `provoke` turned each one into a war nobody chose: seven wars by
    the second day of a measured campaign, and ten of the thirteen
    countries in one.
    """

    def setUp(self):
        self.w = quiet()

    def test_a_neighbour_at_peace_is_not_an_objective(self):
        side = 'Blue'
        other = next(i for i in self.w.islands
                     if i.side not in (side, 'Neutral')
                     and not self.w.at_war(side, i.side))
        self.assertFalse(self.w.may_march_on(side, other))

    def test_an_enemy_town_is(self):
        side = 'Blue'
        enemy = next(i for i in self.w.islands if i.side == 'Red')
        self.assertTrue(self.w.may_march_on(side, enemy))

    def test_declaring_war_makes_it_one(self):
        side = 'Blue'
        other = next(i for i in self.w.islands
                     if i.side not in (side, 'Neutral', 'Red'))
        self.assertFalse(self.w.may_march_on(side, other))
        self.w.set_stance(side, other.side, WAR, 'test')
        self.assertTrue(self.w.may_march_on(side, other))

    def test_nobody_marches_on_his_own_ground(self):
        own = next(i for i in self.w.islands if i.side == 'Blue')
        self.assertFalse(self.w.may_march_on('Blue', own))


# `EstablishmentTests` and `DemobilisationTests` stood here, and both
# went with the establishment itself. They pinned a staff building up
# to a target and discharging back down to it: one division garrisoning
# every settlement, a ceiling on the whole army, a peacetime cadre, and
# men sent home when a realm lost the ground that paid for them.
#
# None of that exists. A realm opens on a roll inside its band and then
# grows for as long as its trade will carry it, with nothing to come
# back down to — so losing ground costs a country the trade and the
# towns, not the troops it has already raised. What the opening roll
# guarantees is pinned in `tests/test_chancellery.py`
# (`OrderOfBattleTests`) and what the depots raise afterwards in
# `tests/test_army_command.py` (`RaisingPolicyTests`); neither belongs
# in a module about losing.


class DoctrineTests(unittest.TestCase):
    """What a staff will attempt follows the weight behind it."""

    def setUp(self):
        self.w = quiet()
        self.great = next(p for p in self.w.powers.values()
                          if p.tier == 'Great')
        self.middle = next(p for p in self.w.powers.values()
                           if p.tier == 'Middle')
        self.town = next(p for p in self.w.powers.values()
                         if p.tier == 'City state')

    def test_a_great_power_runs_the_whole_repertoire(self):
        for kind in ('Rebuild', 'Raid', 'Escort', 'Seize', 'Hunt', 'Defend'):
            with self.subTest(kind):
                self.assertTrue(self.w.may_open(self.great.key, kind))

    def test_a_middle_power_does_not_seek_a_fleet_action(self):
        self.assertFalse(self.w.may_open(self.middle.key, 'Hunt'))
        self.assertTrue(self.w.may_open(self.middle.key, 'Seize'))
        self.assertTrue(self.w.may_open(self.middle.key, 'Raid'))

    def test_a_city_state_neither_hunts_nor_raids(self):
        self.assertFalse(self.w.may_open(self.town.key, 'Hunt'))
        self.assertFalse(self.w.may_open(self.town.key, 'Raid'))
        self.assertTrue(self.w.may_open(self.town.key, 'Defend'))
        self.assertTrue(self.w.may_open(self.town.key, 'Escort'))

    def test_the_repertoire_follows_the_ground_and_not_the_founding(self):
        """A city-state that conquers its island stops being one."""
        town = self.town
        victim = next(p for p in self.w.powers.values()
                      if p.key != town.key and len(holdings(self.w, p.key)) >= 4)
        self.assertFalse(self.w.may_open(town.key, 'Hunt'))
        for i in holdings(self.w, victim.key)[:5]:
            self.w.take_settlement(i, town.key, None)
        self.assertEqual(town.tier, 'Great')
        self.assertTrue(self.w.may_open(town.key, 'Hunt'))

    def test_a_small_power_lands_only_on_ground_it_can_see_from_home(self):
        town = self.town
        far = next(i for i in self.w.islands
                   if i.naval and i.geo_id != town.home_land
                   and i.side not in (town.key, 'Neutral'))
        far.garrison = 0.0
        far.battery = 0.0
        self.w.set_stance(town.key, far.side, WAR, 'test')
        picture = self.w.war_picture(town.key)
        picture['theirs'] = [far]
        picture['loose'] = []
        picture['enemies'] = (far.side,)
        self.assertIsNone(self.w.best_objective(town.key, picture, set()))
        # And a great power, handed the same chart, takes it on.
        great = self.great
        self.w.set_stance(great.key, far.side, WAR, 'test')
        bigger = self.w.war_picture(great.key)
        bigger['theirs'] = [far]
        bigger['loose'] = []
        bigger['enemies'] = (far.side,)
        self.assertIs(self.w.best_objective(great.key, bigger, set()), far)


class Marker(ChartArtwork):
    """Just enough of the chart to ask it what it would draw."""

    def __init__(self, world):
        self.world = world


class StandingMarkTests(unittest.TestCase):
    """Colour says who they are; the ring says where you stand.

    Thirteen national colours cannot also carry blue-for-friendly and
    red-for-enemy, and several of them are reddish, so the two markings
    differ in shape as well as in hue: a friend wears a closed ring and
    an enemy a broken one.
    """

    def setUp(self):
        self.w = quiet()
        self.art = Marker(self.w)
        self.me = self.w.me

    def test_your_own_wears_the_friendly_ring(self):
        mark = self.art.standing_ring(self.me)
        self.assertIsNotNone(mark)
        colour, broken = mark
        self.assertEqual(colour, Marker.FRIEND_RING)
        self.assertFalse(broken)

    def test_an_enemy_wears_a_broken_one(self):
        foe = self.w.principal_foe(self.me)
        self.assertIsNotNone(foe)
        colour, broken = self.art.standing_ring(foe)
        self.assertEqual(colour, Marker.FOE_RING)
        self.assertTrue(broken)

    def test_a_country_you_have_no_quarrel_with_is_drawn_plain(self):
        other = next(k for k in self.w.powers
                     if k != self.me and not self.w.at_war(self.me, k))
        self.assertIsNone(self.art.standing_ring(other))

    def test_the_marking_moves_the_moment_a_war_begins(self):
        other = next(k for k in self.w.powers
                     if k != self.me and not self.w.at_war(self.me, k))
        self.assertIsNone(self.art.standing_ring(other))
        self.w.set_stance(self.me, other, WAR, 'test')
        self.assertEqual(self.art.standing_ring(other),
                         (Marker.FOE_RING, True))
        self.w.set_stance(self.me, other, PEACE, 'test')
        self.assertIsNone(self.art.standing_ring(other))

    def test_unclaimed_ground_is_never_marked(self):
        self.assertIsNone(self.art.standing_ring('Neutral'))

    def test_the_enemy_is_whoever_you_are_fighting_rather_than_whoever_is_red(self):
        other = next(k for k in self.w.powers
                     if k not in (self.me, 'Red')
                     and not self.w.at_war(self.me, k))
        self.assertNotIn('enemy', self.art.holder(other))
        self.w.set_stance(self.me, other, WAR, 'test')
        self.assertIn('enemy', self.art.holder(other))


class DeadWeightTests(unittest.TestCase):
    """The single-opponent assessment is gone, not merely unread."""

    def test_the_five_vestigial_fields_are_not_written_any_more(self):
        w = quiet()
        for name in ('ai_strategy', 'ai_reason', 'ai_enemy_estimate',
                     'ai_budget', 'ai_assessment_at'):
            with self.subTest(name):
                self.assertFalse(hasattr(w, name))
        for name in ('assess_ai', 'ai_recovery'):
            with self.subTest(name):
                self.assertFalse(hasattr(w, name))

    def test_a_save_carries_none_of_them(self):
        import json
        import tempfile
        from pathlib import Path
        w = quiet()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'save.json'
            w.save(path)
            data = json.loads(path.read_text())
            for name in ('ai_strategy', 'ai_reason', 'ai_enemy_estimate',
                         'ai_budget'):
                with self.subTest(name):
                    self.assertNotIn(name, data)
            World.load(path)


if __name__ == '__main__':
    unittest.main()
