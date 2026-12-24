import unittest
from collections import Counter
from types import SimpleNamespace

import market_response as mr
import real_uses as ru
from test_market_response import market, plant


def world():
    """Two nations. Homes buy 100 t of cement and of nickel a month at home; steel takes a little nickel."""
    m = market(warfighting_features=("prices", *mr.FEATURES))
    for c, price in (("nickel", 450.), ("tungsten", 1200.), ("ceramics", 230.)):
        m.commodities.append(c)
        m.anchor[c], m.kind[c] = price, "goods"
        for r in m.realms:
            m.prices[r, c] = price
    m.demand.update({("home", "cement"): 100., ("home", "nickel"): 100., ("home", "consumer"): 50.})
    d = m.development
    d.base_demand, d.reserved = dict(m.demand), Counter()
    d.data = {r: {"capital": 1e6, "investment": 0.} for r in m.realms}
    for p in m.profiles.values():
        p["electricity_mwh_month"] = {"demand": 10}
    m.stocks = Counter()
    m.config["warfighting_features"] = ("prices", *mr.FEATURES, "uses")
    ru.open_uses(m)
    plain = m.needs
    m.needs = lambda r, c, n: tuple(q + (sum(m.work.get((r, c), {}).values()) if i == 0 else 0) for i, q in enumerate(plain(r, c, n)))
    return m


def month_of(m, **cover):
    """A month in which each named good covers that share of what buyers wanted."""
    goods = {}
    for r in m.realms:
        for c in m.commodities:
            need = (10., 0., 0.) if (r, c) in m.trade_base else (0., 0., 0.)
            goods[r, c] = {"needs": need, "use": [need[0] * cover.get(c, 1), 0., 0.], "substituted": [0., 0., 0.], "arrived": 0.}
    return SimpleNamespace(goods=goods, production=Counter(), intermediate=Counter(), investment_used=Counter(), procurement_used=Counter())


class DivisionTests(unittest.TestCase):
    def test_every_good_leaves_something_for_homes_and_only_known_trades_buy(self):
        for c, users in ru.USERS.items():
            self.assertLess(sum(users.values()), 1, c)
            self.assertLessEqual(set(users), set(ru.TRADES), c)

    def test_the_opening_total_is_handed_over_rather_than_added(self):
        m = world()
        families = 80.
        trades = sum(m.trade_base["home", "cement"].values()) + sum(m.trade_base["host", "cement"].values())
        self.assertAlmostEqual(trades + families * m.home_left["cement"], families)
        factories = 1000 * ru.SMALL_INPUTS["steel"]["nickel"][0] / 12 * ru.AT_WORK
        trades = sum(sum(m.trade_base[r, "nickel"].values()) for r in m.realms)
        self.assertAlmostEqual(families * m.home_left["nickel"] + factories + trades, families)

    def test_family_demand_adds_the_trades_once(self):
        m = world()
        mr.family_demand(m, "home", 1)
        work = sum(m.work["home", "cement"].values())
        self.assertAlmostEqual(m.demand["home", "cement"], 20 + 80 * m.home_left["cement"] + work)


class TradeTests(unittest.TestCase):
    def test_builders_work_less_when_cement_stays_short_but_not_at_once(self):
        m = world()
        mr.family_demand(m, "home", 1)
        for n in range(1, 13):
            ru.close_month(m, month_of(m), n)
        self.assertEqual(ru.effect(m, "home", "building"), 1)
        ru.close_month(m, month_of(m, cement=0), 13)
        first = ru.effect(m, "home", "building")
        for n in range(14, 40):
            ru.close_month(m, month_of(m, cement=0), n)
        later = ru.effect(m, "home", "building")
        self.assertGreater(first, .75)
        self.assertLess(later, first)
        self.assertGreaterEqual(later, 1 - ru.LOSS["building"] - 1e-9)

    def test_trades_outbid_homes_but_nobody_is_served_from_nothing(self):
        m = world()
        self.assertGreater(ru.covered(m, .5), .5)
        self.assertEqual((ru.covered(m, 0), ru.covered(m, 1)), (0, 1))


class FactoryTests(unittest.TestCase):
    def test_a_missing_small_input_slows_a_factory_little_by_little(self):
        m, month = world(), SimpleNamespace(intermediate=Counter())
        p = m.plants["home"][0]
        self.assertEqual(ru.fitness(m, "home", p), 1)
        ru.draw(m, month, "home", p, "ceramics", 5, 1)
        self.assertGreater(ru.fitness(m, "home", p), .9)
        for _ in range(60):
            ru.draw(m, month, "home", p, "ceramics", 5, 1)
        self.assertAlmostEqual(ru.fitness(m, "home", p), 1 - ru.SMALL_INPUTS["steel"]["ceramics"][1], 3)

    def test_a_substitute_fills_part_of_the_gap_and_is_really_used_up(self):
        m, month = world(), SimpleNamespace(intermediate=Counter())
        m.stocks["home", "nickel"] = 1000.
        ru.draw(m, month, "home", m.plants["home"][0], "tungsten", 10, 1)
        taken = 10 * ru.SUBSTITUTE_LIMIT * ru.SUBSTITUTES["tungsten"][1]
        self.assertAlmostEqual(m.stocks["home", "nickel"], 1000 - taken)
        self.assertAlmostEqual(month.intermediate["home", "nickel"], taken)

    def test_side_ingredients_do_not_stop_a_factory_but_main_ones_do(self):
        m = world()
        self.assertIn("tin", ru.slow(m, "consumer"))
        self.assertNotIn("steel", ru.slow(m, "consumer"))
        m.supply["home", "C", "tin"] = 0
        self.assertAlmostEqual(ru.fitness(m, "home", {"id": "C", "commodity": "consumer"}), .70)

    def test_a_trace_in_the_old_recipe_moves_to_the_slow_inputs(self):
        m, p = world(), plant("NEW", 1000)
        p["potential_inputs_tonnes_year"]["nickel"] = .1
        full = 1000 * ru.SMALL_INPUTS["steel"]["nickel"][0]
        self.assertAlmostEqual(ru.add_small_inputs(m, p)["nickel"], full - .1)
        self.assertNotIn("nickel", p["potential_inputs_tonnes_year"])
        self.assertAlmostEqual(p["optional_market_inputs"]["nickel"], full)

    def test_small_inputs_are_not_added_twice(self):
        m = world()
        self.assertEqual(ru.add_small_inputs(m, m.plants["home"][0]), {})
        self.assertIn("nickel", ru.add_small_inputs(m, plant("NEW", 10)))


class SwitchTests(unittest.TestCase):
    def test_everything_is_normal_when_the_switch_is_off(self):
        m = market()
        self.assertFalse(ru.slow(m, "consumer"))
        self.assertEqual((ru.effect(m, "home", "power"), ru.output_effect(m, "home", "iron"), ru.fitness(m, "home", m.plants["home"][0])), (1, 1, 1))


if __name__ == "__main__":
    unittest.main()
