import unittest
from collections import Counter
from types import SimpleNamespace
from unittest.mock import patch

import means

GOODS = ("wheat", "fish", "textiles", "coal", "sugar", "tea")
BOUGHT = {"thrifty": .6, "middle": 1., "lavish": 1.6}     # purchases a person, against the middle nation


def world(features=("means", "families", "lenders"), **settings):
    people = 1000
    m = SimpleNamespace(
        config={"warfighting_features": features, "modern_settings": settings}, realms=tuple(BOUGHT), commodities=GOODS,
        anchor={c: 1. for c in GOODS}, luxury={"tea"}, home_left={}, profiles={r: {"population": people} for r in BOUGHT},
        needs=lambda r, c, n: (BOUGHT[r] * people, 0, 0), trade_balance=Counter(), war=False, called=Counter(), current_month=20)
    if means.active(m):
        means.open_means(m)
    return m


def banking(owed=0., enemies=()):
    """Fixed earnings of 12,000 a year for everyone."""
    return patch.multiple("banks", earnings=lambda m, r: 12000., owed=lambda m, r: owed, enemies=lambda m, r, n: list(enemies))


def months(m, count, first=20):
    for n in range(first, first + count):
        means.start_month(m, n)


def everyday(m, r):
    return sum(BOUGHT[r] * means.wanted(m, r, c) for c in GOODS if c in means.STAPLES or c in means.COMFORTS)


class MeansTests(unittest.TestCase):
    def test_nobody_falls_below_the_same_basic_basket(self):
        m = world()
        m.comfort = {r: means.LOW for r in m.realms}
        for r in m.realms:
            self.assertAlmostEqual(everyday(m, r), m.basic)

    def test_a_nation_that_opened_below_the_basics_is_brought_up_to_them(self):
        m = world()
        self.assertLess(m.everyday["thrifty"], m.basic)
        self.assertAlmostEqual(everyday(m, "thrifty"), m.basic)
        self.assertAlmostEqual(means.wanted(m, "middle", "fish"), 1)

    def test_staples_and_fuel_never_change(self):
        m = world()
        for level in (.2, 3.):
            m.comfort["lavish"] = level
            self.assertEqual(means.wanted(m, "lavish", "wheat"), 1)
            self.assertEqual(means.wanted(m, "lavish", "coal"), 1)

    def test_comforts_follow_the_trade_balance_both_ways(self):
        m = world()
        m.trade_balance.update(middle=-900., lavish=900.)
        with banking():
            months(m, 12)
        self.assertLess(m.comfort["middle"], 1)
        self.assertGreater(m.comfort["lavish"], 1)
        self.assertLess(means.wanted(m, "middle", "tea"), 1)
        self.assertGreaterEqual(m.comfort["middle"], 1 - 12 * means.STEP - 1e-9)

    def test_balanced_trade_changes_nothing(self):
        m = world()
        with banking():
            months(m, 24)
        self.assertEqual(m.comfort["middle"], 1)

    def test_a_debtor_aims_for_a_surplus(self):
        m = world()
        with banking(owed=18000.):
            months(m, 12)
        self.assertLess(m.comfort["middle"], 1)

    def test_everyday_goods_stop_at_plenty(self):
        m = world()
        m.trade_balance["lavish"] = 1e6
        with banking():
            months(m, 400)
        self.assertLessEqual(everyday(m, "lavish"), means.PLENTY * m.basic + 1e-6)

    def test_deep_debt_slows_building(self):
        m = world()
        shares = []
        for owed in (6000., 18000., 60000.):
            with banking(owed=owed):
                shares.append(means.building(m, "middle", 20))
        self.assertEqual(shares[0], 1)
        self.assertTrue(1 > shares[1] > shares[2])
        self.assertAlmostEqual(shares[2], means.BUILD_LEFT)

    def test_a_nation_at_war_is_let_off(self):
        m = world()
        m.trade_balance["middle"] = -900.
        with banking(owed=60000., enemies=("lavish",)):
            months(m, 12)
            self.assertEqual(m.comfort["middle"], 1)
            self.assertEqual(means.building(m, "middle", 20), 1)

    def test_what_debtors_give_up_is_bought_by_nations_with_a_surplus(self):
        m = world()
        m.trade_balance.update(middle=-900., lavish=900.)
        before = sum(means.spending(m, r, m.comfort[r]) for r in m.realms)
        with patch.multiple("banks", earnings=lambda m, r: 12000., owed=lambda m, r: 18000. * (r == "middle"), enemies=lambda m, r, n: []):
            months(m, 6)
        self.assertLess(m.comfort["middle"], 1)
        self.assertAlmostEqual(sum(means.spending(m, r, m.comfort[r]) for r in m.realms) / before, 1, 2)

    def test_the_world_total_is_shared_by_one_formula(self):
        table = {"A": {"fish": 30.}}
        row = lambda r, q: {"realm_id": r, "commodity": "fish", "civilian_and_public_demand_tonnes_year": q}
        atlas = {"economy": {"nations": [{"id": "a", "name": "A"}, {"id": "b", "name": "B"}], "balances": [row("a", 100), row("b", 200)]}}
        shared = means.buying({"warfighting_features": ("means",)}, table, atlas)
        self.assertAlmostEqual(shared["A"]["fish"], 10)
        self.assertAlmostEqual(shared["B"]["fish"], 20)
        self.assertIs(means.buying({"warfighting_features": ()}, table, atlas), table)

    def test_the_exception_ends_with_the_war_and_not_with_the_last_soldier(self):
        m = world()
        m.war, m.level, m.called = True, dict.fromkeys(m.realms, "peace"), Counter(middle=5000)
        with banking():
            self.assertFalse(means.at_war(m, "middle", 20))
            m.level["middle"] = "mobilized"
            self.assertTrue(means.at_war(m, "middle", 20))

    def test_currencies_are_only_faster_with_the_rule(self):
        self.assertEqual(means.currency_dial(world(), "RATE_LIMIT", .01), means.RATE_LIMIT)
        self.assertEqual(means.currency_dial(world(features=()), "RATE_LIMIT", .01), .01)

    def test_the_switch_is_off_by_default_and_needs_lenders(self):
        self.assertEqual(means.wanted(world(features=()), "lavish", "fish"), 1)
        with self.assertRaises(ValueError):
            world(features=("means", "families"))


if __name__ == "__main__":
    unittest.main()
