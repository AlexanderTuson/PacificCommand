import unittest
from collections import Counter
from types import SimpleNamespace

import currency
import modern_economy as modern

BANK = modern.WORLD_BANK


def month():
    return SimpleNamespace(finance=Counter(), external=Counter(), imports=Counter(), production=Counter(), procurement_used=Counter())


def market():
    """A nation that only buys and one that only sells, with equal home money and reserves."""
    m = SimpleNamespace(config={"warfighting_features": ("currency", "gold")}, realms={"buyer": {}, "seller": {}}, commodities=["steel"],
                        anchor={"gold": 100}, stocks=Counter({("seller", "gold"): 10}), opening_money=0, minted=0)
    m.profiles = {r: {"services_value_month": 1000, "opening_fx": 1000} for r in m.realms}
    m.campaign = SimpleNamespace(import_history=Counter())
    m.cash = Counter({BANK: 5000})
    for r in m.realms:
        m.cash.update({(r, "households"): 850, (r, "estates_firms"): 1700, (r, "crown"): 550, (r, "merchants"): 400, (r, "bank"): 0, (r, "fx"): 1000})
    currency.open_currencies(m)
    m.transfer = lambda *a: currency.exchange(m, *a)
    return m


class CurrencyTests(unittest.TestCase):
    def test_imports_use_foreign_money_and_never_touch_wages_or_taxes(self):
        m = market()
        m.rate["buyer"] = .5
        paid = m.transfer(month(), "cargo", ("buyer", "fx"), ("seller", "fx"), 100)
        self.assertEqual(paid, 100)
        self.assertEqual((m.cash["buyer", "fx"], m.cash["seller", "fx"]), (900, 1100))
        self.assertEqual(m.cash["buyer", "estates_firms"], 1500)  # weak money: the same goods cost twice as much at home
        self.assertEqual(m.cash["seller", "estates_firms"], 1800)
        self.assertEqual((m.cash["buyer", "households"], m.cash["buyer", "crown"]), (850, 550))
        self.assertTrue(currency.check(m))

    def test_a_nation_cannot_spend_foreign_money_it_does_not_have(self):
        m = market()
        self.assertEqual(m.transfer(month(), "cargo", ("buyer", "fx"), ("seller", "fx"), 5000), 1000)
        self.assertEqual(m.transfer(month(), "order_cash_conversion", ("buyer", "merchants"), ("buyer", "fx"), 100), 0)
        self.assertEqual(m.cash["buyer", "fx"], 0)
        self.assertTrue(currency.check(m))

    def test_loans_bring_foreign_money_and_lenders_keep_their_reserve(self):
        m = market()
        lent = m.transfer(month(), "foreign_bond_sale", ("seller", "households"), ("buyer", "crown"), 700)
        self.assertEqual(lent, 500)
        self.assertEqual((m.cash["buyer", "fx"], m.cash["buyer", "crown"], m.cash["seller", "households"]), (1500, 1050, 350))
        self.assertTrue(currency.check(m))

    def test_money_falls_for_the_buyer_rises_for_the_seller_and_stays_within_the_monthly_limit(self):
        m = market()
        summaries = {r: {"gdp": 1000} for r in m.realms}
        for _ in range(5):
            before, mo = dict(m.rate), month()
            m.transfer(mo, "cargo", ("buyer", "fx"), ("seller", "fx"), 100)
            currency.close_month(m, mo, summaries)
            self.assertTrue(all(abs(m.rate[r] / before[r] - 1) <= currency.RATE_LIMIT + 1e-9 for r in m.realms))
        self.assertLess(m.rate["buyer"], 1)
        self.assertGreater(m.rate["seller"], 1)
        self.assertLess(currency.quote(m, "buyer"), currency.quote(m, "seller"))
        self.assertTrue(currency.check(m))

    def test_the_central_bank_refills_home_money_drained_by_imports(self):
        m = market()
        m.transfer(month(), "cargo", ("buyer", "fx"), ("seller", "fx"), 1000)
        for _ in range(40):
            currency.close_month(m, month(), {r: {"gdp": 1000} for r in m.realms})
        self.assertAlmostEqual(currency.home_total(m, "buyer"), 3500, 0)
        self.assertAlmostEqual(currency.home_total(m, "seller"), 3500, 0)
        self.assertTrue(currency.check(m))

    def test_people_buy_fewer_imports_when_money_is_weak_but_food_barely_moves(self):
        m = market()
        m.luxury, m.rate["buyer"] = {"wine"}, .6
        m.import_share.update({("buyer", c): 1 for c in ("wine", "wheat", "steel")})
        wine, wheat, steel = (currency.appetite(m, "buyer", c) for c in ("wine", "wheat", "steel"))
        self.assertLess(wine, steel)
        self.assertGreater(wheat, .9)
        self.assertGreater(currency.import_cost(m, "buyer", "wine"), 1.4)
        self.assertEqual(currency.appetite(m, "buyer", "local"), 1)

    def test_gold_adds_to_the_reserve(self):
        m, mo = market(), month()
        mo.production["seller", "gold"] = 10
        modern.mint_gold(m, mo)
        self.assertEqual(m.cash["seller", "fx"], 1700)
        self.assertTrue(currency.check(m))


if __name__ == "__main__":
    unittest.main()
