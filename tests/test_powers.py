"""The sector's eleven countries: who they are and what they hold.

The political map is drawn once, from the chart. These pin the two
things that makes it worth having — that it is the same map in every
campaign, so which half of Natuna the Sultanate holds is knowledge worth
keeping; and that a realm is named for itself rather than for a place,
so a country and the ground it stands on stay different things.
"""
import os
os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'
import unittest
from simulation import World
from diplomacy import (found_powers, tier_of, scale_of, REALM_ROOTS,
                       REALM_FORMS, UNCLAIMED, PEACE, WAR)


def quiet(seed=77, player=13, enemy=15):
    w = World(seed, player, enemy)
    w.ai_timer = 1e9
    w.ai_purchase_at = 1e9
    w.operation_timer = 1e9
    return w


class FoundingTests(unittest.TestCase):
    def setUp(self):
        self.w = quiet()
        self.realms = [p for k, p in self.w.powers.items()
                       if k not in ('Blue', 'Red')]

    def test_the_sector_holds_eleven_countries_besides_the_belligerents(self):
        self.assertEqual(len(self.realms), 11)
        self.assertEqual(len(self.w.powers), 13)

    def test_nothing_on_the_board_is_unclaimed(self):
        """Every harbour belongs to somebody, which is the whole point."""
        loose = [i.name for i in self.w.islands if i.side == UNCLAIMED]
        self.assertEqual(loose, [])

    def test_every_settlement_belongs_to_exactly_one_power(self):
        for i in self.w.islands:
            with self.subTest(i.name):
                self.assertIn(i.side, self.w.powers)

    def test_the_tiers_come_out_as_designed(self):
        tiers = {}
        for p in self.realms:
            tiers[p.tier] = tiers.get(p.tier, 0)+1
        self.assertEqual(tiers, {'Great': 2, 'Middle': 4,
                                 'Small': 1, 'City state': 4})

    def test_tier_follows_the_ground_held(self):
        self.assertEqual(tier_of(8), 'Great')
        self.assertEqual(tier_of(6), 'Great')
        self.assertEqual(tier_of(5), 'Middle')
        self.assertEqual(tier_of(3), 'Middle')
        self.assertEqual(tier_of(2), 'Small')
        self.assertEqual(tier_of(1), 'City state')

    def test_every_power_has_one_capital_and_holds_it(self):
        capitals = [i for i in self.w.islands if i.capital]
        self.assertEqual(len(capitals), len(self.w.powers))
        for p in self.w.powers.values():
            seat = self.w.entity(p.capital)
            with self.subTest(p.short or p.key):
                self.assertIsNotNone(seat)
                self.assertTrue(seat.capital)
                self.assertEqual(seat.side, p.key)

    def test_a_belligerent_seat_is_chosen_the_same_way_as_anybody_else(self):
        """`main` buys nothing. It is a fact about the map and no more.

        Blue and Red were founded before there was ground to count, so
        they carried no capital at all while every realm had one, and
        the harbour the map generator flagged was their seat by fiat —
        along with being the only capture that ended the campaign, and
        carrying port 5, battery 65, garrison 130 and a hundred feet of
        runway when every other capital in the sector got 3, 34 and 70.

        Their seat is now whichever settlement `seat_of_government`
        picks, which is standing first and then people: the same test
        `found_powers` makes for the other eleven. On this board that
        moves both of them off the flagged harbour.
        """
        for key in self.w.belligerents:
            with self.subTest(key):
                seat = self.w.seat_of_government(key)
                self.assertIsNotNone(seat)
                self.assertTrue(seat.capital)
                self.assertEqual(self.w.powers[key].capital, seat.id)

    def test_the_flag_carries_no_privilege(self):
        flagged = [i for i in self.w.islands if i.main]
        self.assertEqual(len(flagged), 2, 'the map still has two of them')
        for i in flagged:
            with self.subTest(i.name):
                if i.capital:
                    continue
                # An ordinary harbour: none of the capital's defences,
                # and none of the hundred-foot runway it used to carry.
                self.assertLess(i.battery, self.w.CAPITAL_BATTERY)
                self.assertLess(i.garrison, self.w.CAPITAL_GARRISON)
                self.assertEqual(i.runway, 60)

    def test_every_seat_of_government_is_defended_alike(self):
        for i in self.w.islands:
            if not i.capital or i.landlocked:
                continue
            with self.subTest(i.name):
                self.assertEqual(i.battery, self.w.CAPITAL_BATTERY)
                self.assertEqual(i.garrison, self.w.CAPITAL_GARRISON)

    def test_the_belligerents_are_weighed_like_everybody_else(self):
        for key in self.w.belligerents:
            power = self.w.powers[key]
            held = sum(1 for i in self.w.islands if i.side == key)
            with self.subTest(key):
                self.assertEqual(power.scale, scale_of(held))
                self.assertEqual(power.tier, tier_of(held))

    def test_the_two_giants_carry_two_realms_each(self):
        lands = {}
        for p in self.realms:
            lands[p.home_land] = lands.get(p.home_land, 0)+1
        divided = sorted(k for k, v in lands.items() if v == 2)
        self.assertEqual(len(divided), 2)
        acres = [self.w.board.landform.land_area(k) for k in divided]
        for area in acres:
            with self.subTest(area=area):
                self.assertGreater(area, 30_000)

    def test_a_divided_island_has_a_dominant_realm_and_a_lesser_one(self):
        held = {}
        for i in self.w.islands:
            held[i.side] = held.get(i.side, 0)+1
        lands = {}
        for p in self.realms:
            lands.setdefault(p.home_land, []).append(p)
        for land, pair in lands.items():
            if len(pair) != 2:
                continue
            counts = sorted(held[p.key] for p in pair)
            with self.subTest(land=land):
                self.assertGreater(counts[1], counts[0],
                                   'an even split is not a rivalry')

    def test_powers_are_enrolled_in_every_side_keyed_book(self):
        for name in ('money', 'stock', 'contacts', 'enemy_memory', 'visible',
                     'convoy_at', 'merchant_pool', 'merchant_yard',
                     'reconstitute_at', 'port_intel', 'logistics_at',
                     'staff_at', 'fleet_names', 'nations'):
            with self.subTest(name):
                self.assertEqual(set(getattr(self.w, name)),
                                 set(self.w.powers), name)


class NamingTests(unittest.TestCase):
    def setUp(self):
        self.w = quiet()
        self.realms = [p for k, p in self.w.powers.items()
                       if k not in ('Blue', 'Red')]

    def test_no_realm_is_named_after_a_place_on_the_map(self):
        """A country and the ground it stands on are different things.

        The one exception is deliberate and is tested below: a
        principality is named for the island it rules.
        """
        places = {i.name for i in self.w.islands}
        places |= {p['name'] for p in self.w.board.landform.provinces}
        places |= {i.district for i in self.w.islands if i.district}
        for p in self.realms:
            if p.tradition == 'principality':
                continue
            with self.subTest(p.short):
                self.assertNotIn(p.short, places)

    def test_the_principality_is_named_for_its_island(self):
        royal = [p for p in self.realms
                 if p.tradition == 'principality' and p.tier != 'City state']
        self.assertTrue(royal)
        lands = {l['id']: l['name'].replace(' Island', '').replace(' Islet', '')
                 for l in self.w.board.land}
        for p in royal:
            with self.subTest(p.short):
                self.assertEqual(p.short, lands[p.home_land])
                self.assertTrue(p.name.startswith('the Principality of'))

    def test_every_name_and_key_is_unique(self):
        self.assertEqual(len({p.key for p in self.w.powers.values()}),
                         len(self.w.powers))
        self.assertEqual(len({p.name for p in self.w.powers.values()}),
                         len(self.w.powers))

    def test_a_realm_keeps_its_island_s_tradition(self):
        """One island, one culture: the realm reads like its districts."""
        for p in self.realms:
            here = [i for i in self.w.islands
                    if i.side == p.key and i.district]
            if not here:
                continue
            with self.subTest(p.short):
                self.assertIn(p.tradition, REALM_FORMS)

    def test_the_sector_is_not_a_list_of_the_same_shape(self):
        """Too many 'the X of Y' and the political map reads as a form."""
        ofs = [p.name for p in self.realms if ' of ' in p.name]
        self.assertLessEqual(len(ofs), 2, ofs)
        self.assertGreaterEqual(len({p.name.split()[-1] for p in self.realms}), 5)

    def test_one_city_state_is_named_as_a_city(self):
        towns = [p for p in self.realms if p.tier == 'City state']
        self.assertEqual(len([p for p in towns if p.name.endswith(' City')]), 1)

    def test_two_city_states_are_just_their_own_name(self):
        towns = [p for p in self.realms if p.tier == 'City state']
        self.assertEqual(len([p for p in towns if p.name == p.short]), 2)

    def test_each_realm_draws_its_ships_from_its_own_navy(self):
        palettes = [p.palette for p in self.w.powers.values()]
        self.assertEqual(len(set(palettes)), len(palettes))


class StabilityTests(unittest.TestCase):
    """The political map is a feature of the chart, not of the campaign."""

    def setUp(self):
        self.worlds = [quiet(77, 13, 15), quiet(404, 7, 22), quiet(1, 0, None)]

    def summary(self, w):
        return {p.key: (p.name, p.tier, p.tradition, p.home_land)
                for k, p in w.powers.items() if k not in ('Blue', 'Red')}

    def test_the_same_countries_in_every_campaign(self):
        first = self.summary(self.worlds[0])
        for other in self.worlds[1:]:
            self.assertEqual(self.summary(other), first)

    def test_the_frontier_does_not_move_between_campaigns(self):
        """Settlement sites shift a little; which realm holds them must not.

        Compared by position, because the settlement *names* are rolled
        per campaign — the same harbour is called something else in the
        next war, so comparing by name proves nothing.
        """
        maps = []
        for w in self.worlds:
            maps.append({(round(i.x), round(i.y)): i.side
                         for i in w.islands if i.side not in ('Blue', 'Red')})
        shared = set(maps[0])
        for other in maps[1:]:
            shared &= set(other)
        self.assertGreater(len(shared), 15, 'too few common sites to judge')
        for site in sorted(shared):
            with self.subTest(site=site):
                self.assertEqual(len({m[site] for m in maps}), 1)


class StandingTests(unittest.TestCase):
    def setUp(self):
        self.w = quiet()

    def test_the_sector_opens_with_one_war_and_no_others(self):
        wars = [(a, b) for a in self.w.powers for b in self.w.powers
                if a < b and self.w.at_war(a, b)]
        self.assertEqual(wars, [('Blue', 'Red')])

    def test_everybody_else_is_at_peace_with_everybody(self):
        for key in self.w.powers:
            if key in ('Blue', 'Red'):
                continue
            with self.subTest(key):
                self.assertEqual(self.w.stance('Blue', key), PEACE)
                self.assertEqual(self.w.stance('Red', key), PEACE)

    def test_their_ground_is_held_rather_than_derelict(self):
        """Owned floors apply: a realm's harbour is defended and supplied."""
        for i in self.w.islands:
            if i.side in ('Blue', 'Red') or i.landlocked or i.main:
                continue
            with self.subTest(i.name):
                self.assertGreaterEqual(i.battery, 30)
                self.assertGreaterEqual(i.garrison, 50)
                self.assertEqual(i.supplies, 600)
                self.assertGreaterEqual(i.runway, 60)

    def test_a_realm_lands_its_trade_at_its_capital(self):
        for key, power in self.w.powers.items():
            if key in ('Blue', 'Red'):
                continue
            home = self.w.home_port(key)
            with self.subTest(key):
                self.assertIsNotNone(home)
                self.assertEqual(home.side, key)

    def test_a_city_state_keeps_a_smaller_register_than_a_home_island(self):
        town = next(p for p in self.w.powers.values() if p.tier == 'City state')
        self.assertLess(self.w.merchant_cap(town.key),
                        self.w.merchant_cap('Blue'))


class ProvocationTests(unittest.TestCase):
    """The first shot is the declaration."""

    def setUp(self):
        self.w = quiet()
        self.realm = next(k for k in self.w.powers
                          if k not in ('Blue', 'Red'))

    def test_shelling_a_harbour_declares_war_on_its_country(self):
        port = next(i for i in self.w.islands
                    if i.side == self.realm and i.naval)
        gun = next(s for s in self.w.ships
                   if s.side == 'Blue' and s.kind in ('CL', 'CA'))
        self.assertFalse(self.w.at_war('Blue', self.realm))
        self.w.damage(port, 5.0, 'test', 'gunfire', attacker=gun)
        self.assertTrue(self.w.at_war('Blue', self.realm))

    def test_their_guns_stay_silent_until_then(self):
        port = next(i for i in self.w.islands
                    if i.side == self.realm and i.naval and i.battery > 0)
        ship = next(s for s in self.w.ships
                    if s.side == 'Blue' and s.kind == 'CL')
        ship.x, ship.y = port.anchor
        ship.order = 'Hold'
        ship.weapons = 'Hold fire'
        port.cooldown = 0
        before = ship.hp
        for _ in range(8):
            self.w.step(.25)
        self.assertEqual(ship.hp, before,
                         'a country at peace opened fire on a passing ship')

    def test_a_landing_declares_war_even_where_nobody_fires(self):
        port = next(i for i in self.w.islands
                    if i.side == self.realm and i.naval)
        # Opening transports sail empty — the sector's army starts
        # ashore — so the troops go aboard before she can land any.
        ship = next(s for s in self.w.ships
                    if s.side == 'Blue' and s.kind == 'AP')
        unit = next(u for u in self.w.infantry if u.side == 'Blue')
        ship.x, ship.y = unit.x, unit.y
        self.assertTrue(self.w.embark(unit, ship)[0])
        ship.x, ship.y = port.anchor
        self.assertFalse(self.w.at_war('Blue', self.realm))
        self.w.landing(ship, port, 1.0)
        self.assertTrue(self.w.at_war('Blue', self.realm))

    def test_the_declaration_is_announced_and_written_down(self):
        port = next(i for i in self.w.islands
                    if i.side == self.realm and i.naval)
        gun = next(s for s in self.w.ships if s.side == 'Blue')
        self.w.damage(port, 5.0, 'test', 'gunfire', attacker=gun)
        self.assertTrue(any(k == 'stance_changed' and p['stance'] == WAR
                            and self.realm in (p['a'], p['b'])
                            for _t, k, p in self.w.chronicle.events))
        self.assertTrue(any('at war with' in line for _t, line in self.w.log))

    def test_it_does_not_fire_twice_for_the_same_war(self):
        port = next(i for i in self.w.islands
                    if i.side == self.realm and i.naval)
        gun = next(s for s in self.w.ships if s.side == 'Blue')
        self.w.damage(port, 5.0, 'test', 'gunfire', attacker=gun)
        before = len(self.w.chronicle.events)
        for _ in range(5):
            self.w.damage(port, 5.0, 'test', 'gunfire', attacker=gun)
        declarations = [1 for _t, k, _p in self.w.chronicle.events
                        if k == 'stance_changed']
        self.assertEqual(len(declarations), 1)

    def test_a_power_is_never_provoked_into_war_with_itself(self):
        own = next(i for i in self.w.islands if i.side == 'Blue')
        gun = next(s for s in self.w.ships if s.side == 'Blue')
        self.w.damage(own, 5.0, 'test', 'gunfire', attacker=gun)
        self.assertFalse(self.w.at_war('Blue', 'Blue'))


class PersistenceTests(unittest.TestCase):
    def test_the_whole_register_survives_a_save(self):
        import json
        import tempfile
        from pathlib import Path
        w = quiet()
        before = {k: (p.name, p.tier, p.capital, p.palette, tuple(p.colour))
                  for k, p in w.powers.items()}
        holdings = {i.id: (i.side, i.capital) for i in w.islands}
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'save.json'
            w.save(path)
            back = World.load(path)
        self.assertEqual({k: (p.name, p.tier, p.capital, p.palette,
                              tuple(p.colour))
                          for k, p in back.powers.items()}, before)
        self.assertEqual({i.id: (i.side, i.capital) for i in back.islands},
                         holdings)
        self.assertEqual(back.stance('Blue', 'Red'), WAR)

    def test_a_war_declared_mid_campaign_survives_a_save(self):
        import tempfile
        from pathlib import Path
        w = quiet()
        realm = next(k for k in w.powers if k not in ('Blue', 'Red'))
        w.set_stance('Blue', realm, WAR, 'test')
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'save.json'
            w.save(path)
            back = World.load(path)
        self.assertTrue(back.at_war('Blue', realm))
        self.assertEqual(back.enemies_of('Blue'), frozenset({'Red', realm}))


if __name__ == '__main__':
    unittest.main()
