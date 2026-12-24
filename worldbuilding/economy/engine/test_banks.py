import unittest
from collections import Counter
from types import SimpleNamespace

import banks
import currency
import free_market
import modern_economy as modern

NAMES = {"s": "Suravena", "o": "Oravento", "w": "Walim", "rich": "Rich", "poor": "Poor", "foe": "Foe"}


def month():
    return SimpleNamespace(finance=Counter(), external=Counter())


def market(scores=(), stances=(), **config):
    """Three banking centers, a nation with money to spare, one that is short, and one that hates the poor nation."""
    m = SimpleNamespace(config={"warfighting_features": ("currency", "lenders"), **config}, realms={r: {"name": n} for r, n in NAMES.items()},
                        debt=Counter(), war_debts={}, current_month=20, commodities=[], stocks=Counter(), anchor={})
    m.profiles = {r: {"services_value_month": 1e6, "opening_fx": 1e6} for r in m.realms}
    m.campaign = SimpleNamespace(import_history=Counter({r: 1e6 for r in m.realms}), earnings_history=Counter({r: 1e6 for r in m.realms}))
    m.cash = Counter({modern.WORLD_BANK: 3e6})
    for r in m.realms:
        m.cash.update({(r, "households"): 2e6, (r, "estates_firms"): 2e6, (r, "crown"): 2e6, (r, "merchants"): 1e6, (r, "bank"): 0, (r, "fx"): 2e6})
    m.cash["rich", "fx"], m.cash["poor", "fx"] = 6e6, 1e6
    pair = lambda rows: {tuple(sorted(k)): v for k, v in rows}
    points, moods = pair(scores), pair(stances)
    m.diplomacy = SimpleNamespace(score=lambda a, b, n: points.get(tuple(sorted((a, b))), 0), stance=lambda a, b, n: moods.get(tuple(sorted((a, b))), "neutral"))
    banks.open_banks(m)
    currency.open_currencies(m)
    m.transfer = lambda *a: currency.exchange(m, *a)
    return m


def run(m, months=6, drain=.4e6):
    for n in range(1, months + 1):
        mo = month()
        banks.start_month(m, mo, n)
        m.cash["poor", "fx"] = m.cash["poor", "fx"] - min(drain, m.cash["poor", "fx"])
        m.foreign_money = currency.foreign_total(m)
    return mo


class BankTests(unittest.TestCase):
    def test_opening_moves_money_and_makes_none(self):
        m = market()
        self.assertAlmostEqual(sum(q for (r, _), q in m.cash.items() if r.startswith("bank:")) + m.cash[modern.WORLD_BANK], 3e6, 0)
        self.assertGreater(m.cash[banks.vault("s")], m.cash[banks.vault("w")])
        self.assertTrue(currency.check(m))

    def test_a_short_nation_borrows_from_named_lenders_and_money_is_conserved(self):
        m = market()
        for n in range(1, 8):
            banks.start_month(m, month(), n)
            self.assertTrue(currency.check(m))
            self.assertTrue(banks.balanced(m))
        lenders = {a for (a, b, _), q in m.loans.items() if b == "poor" and q > 0}
        self.assertTrue(lenders)
        self.assertGreater(m.cash["poor", "fx"], 1e6)

    def test_small_banks_get_business_too(self):
        m = market()
        run(m)
        self.assertEqual({a for (a, b, _) in m.loans if a.startswith("bank:") and b == "poor"}, {"bank:s", "bank:o", "bank:w"})

    def test_savers_place_money_and_earn_interest(self):
        m = market()
        mo = run(m, 12, 1e5)
        self.assertGreater(sum(q for (a, _), q in m.deposits.items() if a == "rich"), 0)
        self.assertGreater(mo.finance["rich", "saver_interest_received"], 0)
        self.assertGreater(mo.finance["s", "bank_margin_received"], 0)
        self.assertGreater(mo.finance["poor", "loan_interest_paid"], 0)

    def test_friends_lend_straight_and_cheaper(self):
        m = market(scores=[(("rich", "poor"), 6)])
        run(m)
        self.assertGreater(m.loans["rich", "poor", "bond"], 0)
        self.assertLess(m.loan_rate["rich", "poor", "bond"], m.loan_rate["bank:s", "poor", "credit"])

    def test_rivals_and_friends_of_the_enemy_refuse(self):
        m = market(scores=[(("s", "poor"), -3), (("o", "foe"), 6)], stances=[(("poor", "foe"), "war")])
        self.assertFalse(banks.willing(m, "s", "poor", 1))
        self.assertFalse(banks.willing(m, "o", "poor", 1))
        self.assertTrue(banks.willing(m, "w", "poor", 1))
        run(m)
        self.assertEqual({a for (a, b, _) in m.loans if b == "poor"}, {"bank:w"})

    def test_debt_makes_loans_dearer_until_nobody_lends(self):
        m = market()
        rates = [banks.interest(m, banks.risk(m, "poor", 1, debt)) for debt in (0, 1e7, 2e7, 3e7)]
        self.assertEqual(rates, sorted(rates))
        self.assertLess(rates[0], .04)
        m.loans["bank:s", "poor", "bond"], m.loan_rate["bank:s", "poor", "bond"] = 40e6, .1
        self.assertGreaterEqual(banks.risk(m, "poor", 1), 1)
        self.assertNotIn("poor", banks.wishes(m, 1))
        self.assertEqual(banks.strain(m, "poor"), 1)
        self.assertEqual(banks.strain(m, "rich"), 0)

    def test_war_raises_the_price(self):
        self.assertGreater(banks.risk(market(stances=[(("poor", "foe"), "war")]), "poor", 1), banks.risk(market(), "poor", 1))

    def test_missed_interest_is_still_owed_and_stops_new_loans(self):
        m = market()
        m.loans["bank:s", "poor", "bond"], m.loan_rate["bank:s", "poor", "bond"] = 5e6, .06
        m.cash["poor", "fx"] = 0
        for n in range(1, 4):
            banks.serve_loans(m, month(), n)
        self.assertGreater(m.arrears["bank:s", "poor", "bond"], 0)
        self.assertGreater(banks.owed(m, "poor"), 5e6)
        self.assertEqual(m.late["poor"], 3)
        self.assertNotIn("poor", banks.wishes(m, 4))

    def test_lenders_leave_a_nation_most_of_what_it_earns(self):
        m = market()
        m.loans["bank:s", "poor", "bond"], m.loan_rate["bank:s", "poor", "bond"] = 40e6, .12
        m.cash["poor", "fx"] = 5e6
        mo = month()
        banks.serve_loans(m, mo, 1)
        self.assertAlmostEqual(mo.finance["poor", "loan_interest_paid"], banks.SERVICE * 1e6, 0)

    def test_missed_interest_is_paid_when_better_times_come(self):
        m = market()
        key = "bank:s", "poor", "bond"
        m.loans[key], m.loan_rate[key], m.arrears[key] = 2e6, .05, 5e4
        banks.serve_loans(m, month(), 1)
        self.assertLess(m.arrears[key], 1)
        self.assertLess(m.loans[key], 2e6)

    def test_a_nation_with_spare_money_clears_its_own_debts_first(self):
        m = market()
        m.loans["bank:s", "rich", "bond"], m.loan_rate["bank:s", "rich", "bond"] = 5e6, .06
        banks.savers(m, month(), 1)
        self.assertLess(m.loans["bank:s", "rich", "bond"], 5e6)
        self.assertEqual(sum(q for (a, _), q in m.deposits.items() if a == "rich"), 0)

    def test_savers_take_money_back_when_short(self):
        m = market()
        m.deposits["poor", "s"] = 5e5
        m.cash["poor", "fx"] = 5e5
        banks.savers(m, month(), 1)
        self.assertLess(m.deposits["poor", "s"], 5e5)
        self.assertGreater(m.cash["poor", "fx"], 5e5)

    def test_the_emergency_fund_is_small_and_only_for_food_and_fuel(self):
        m = market()
        self.assertLessEqual(modern.lifeline(m, "poor", 0), 1e6)
        m.debt["poor"] = 1e6
        self.assertEqual(modern.lifeline(m, "poor", 0), 0)

    def test_an_empty_reserve_makes_money_fall_faster(self):
        falls = []
        for features in (("currency",), ("currency", "lenders")):
            m = market()
            m.config["warfighting_features"] = features
            m.cash["poor", "fx"] = 1e5
            mo = month()
            mo.imports, mo.production = Counter(), Counter()
            currency.close_month(m, mo, {r: {"gdp": 1e6} for r in m.realms})
            falls.append(1 - m.rate["poor"])
        self.assertGreater(falls[1], falls[0])
        self.assertLessEqual(falls[1], .02)

    def test_currencies_move_trade_prices_more_with_real_lenders(self):
        m = market()
        m.rate["poor"] = .5
        strong = currency.quote(m, "poor")
        m.config["warfighting_features"] = ("currency",)
        self.assertLess(strong, currency.quote(m, "poor"))
        self.assertAlmostEqual(currency.quote(m, "poor"), .5 ** currency.QUOTE_PASS)

    def test_imports_are_not_sold_far_below_cost(self):
        m = SimpleNamespace(config={"warfighting_features": ("true_prices",)}, landed={("r", "cotton"): 2.}, import_share=Counter({("r", "cotton"): 1.}), anchor={"cotton": 100})
        self.assertAlmostEqual(banks.recover_cost(m, "r", "cotton", 90), 180)
        self.assertEqual(banks.recover_cost(m, "r", "cotton", 250), 250)
        m.config["warfighting_features"] = ()
        self.assertEqual(banks.recover_cost(m, "r", "cotton", 90), 90)

    def test_banks_need_floating_money(self):
        with self.assertRaises(ValueError):
            banks.open_banks(SimpleNamespace(config={"warfighting_features": ("lenders",)}))


if __name__ == "__main__":
    unittest.main()
