import unittest
from collections import Counter
from types import SimpleNamespace

import modern_economy as modern
from economy_checks import concentration, same

BANK = modern.WORLD_BANK


def market(*features):
    """A drained nation, a comfortable one and the world bank. Service output is 1,000 a month each."""
    m = SimpleNamespace(config={"warfighting_features": features}, realms={"poor": {}, "rich": {}},
                        stability_loans=Counter(), debt=Counter(), minted=0, anchor={"gold": 100},
                        stocks=Counter({("rich", "gold"): 10}))
    m.profiles = {r: {"services_value_month": 1000, "tax_rate": .2} for r in m.realms}
    m.campaign = SimpleNamespace(clearing_deposits=Counter({"rich": 1000}), opening_credit={"poor": 400, "rich": 400})
    m.cash = Counter({("poor", "estates_firms"): 900, ("rich", "households"): 1000, ("rich", "estates_firms"): 1900, BANK: 5000})
    m.opening_money = sum(m.cash.values())

    def transfer(month, label, src, dst, amount):
        amount = round(max(0, min(amount, m.cash[src])), 2)
        m.cash[src] -= amount
        m.cash[dst] += amount
        return amount
    m.transfer = transfer
    return m


def month():
    return SimpleNamespace(production=Counter({("rich", "gold"): 10}), procurement_used=Counter(), finance=Counter())


class ModernTests(unittest.TestCase):
    def balanced(self, m):
        self.assertAlmostEqual(sum(m.cash.values()), m.opening_money, 2)
        self.assertTrue(all(v >= 0 for v in m.cash.values()))

    def test_payrolls_help_only_empty_households(self):
        m = market()
        paid = modern.release_payrolls(m, month(), "poor")
        self.assertAlmostEqual(paid, 360)
        self.assertEqual(m.cash["poor", "crown"], 0)
        self.assertEqual(modern.release_payrolls(m, month(), "rich"), 0)
        self.balanced(m)

    def test_companies_keep_their_floor(self):
        m = market()
        m.cash["poor", "estates_firms"] = 510
        m.opening_money = sum(m.cash.values())
        self.assertAlmostEqual(modern.release_payrolls(m, month(), "poor"), 10)
        self.balanced(m)

    def test_stability_loans_reach_the_drained_nation_and_stop_at_the_ceiling(self):
        m = market("recycle")
        for _ in range(200):
            modern.start_month(m, month())
            m.cash["poor", "crown"] = 0  # the money is spent abroad every month
            m.opening_money = sum(m.cash.values())
        self.assertGreater(m.stability_loans["poor"], 0)
        self.assertLessEqual(m.stability_loans["poor"], 3000)
        self.assertEqual(m.stability_loans["rich"], 0)
        self.assertGreaterEqual(m.cash[BANK], 300)
        self.balanced(m)

    def test_lifeline_has_a_limit(self):
        m = market("lifeline")
        self.assertGreater(modern.lifeline(m, "poor", 100), 0)
        m.debt["poor"] = 5000
        self.assertEqual(modern.lifeline(m, "poor", 0), 0)
        m.debt["poor"] = 0
        m.cash[BANK] = 0
        self.assertEqual(modern.lifeline(m, "poor", 0), 0)

    def test_licensing_shrinks_optional_imports_as_money_runs_out(self):
        m = market("licensing")
        self.assertEqual(modern.optional_imports(m, "rich"), 1)
        self.assertEqual(modern.optional_imports(m, "poor"), 0)
        m.cash["poor", "estates_firms"] = 1950
        self.assertAlmostEqual(modern.optional_imports(m, "poor"), .5)

    def test_minting_creates_exactly_the_value_of_the_gold(self):
        m, mo = market("gold"), month()
        before = m.opening_money
        modern.mint_gold(m, mo)
        self.assertAlmostEqual(m.stocks["rich", "gold"], 3)
        self.assertAlmostEqual(mo.procurement_used["rich", "gold"], 7)
        self.assertAlmostEqual(m.opening_money - before, 700)
        self.assertAlmostEqual(m.cash["rich", "crown"], 175)
        self.balanced(m)

    def test_the_brake_tightens_as_debt_climbs(self):
        m = market("brake", "licensing")
        m.development = SimpleNamespace(foreign_bonds=Counter())
        for owed, wary in ((0, 0), (5000, 0), (7500, .5), (12000, 1)):
            m.development.foreign_bonds["poor", "rich"] = owed
            self.assertAlmostEqual(modern.strain(m, "rich"), wary)
            self.assertAlmostEqual(modern.optional_imports(m, "rich"), 1 - wary)
        m.config = {}
        self.assertEqual(modern.strain(m, "rich"), 0)

    def test_climbing_debt_is_reported_and_settled_debt_is_not(self):
        import economy_checks
        years = {str(1942 + i): {"up": {"services": 12, "debt": i}, "flat": {"services": 12, "debt": min(i, 5)},
                                 "small": {"services": 12, "debt": i / 5}} for i in range(12)}
        self.assertEqual(list(economy_checks.climbing({"years": years, "names": {k: k for k in ("up", "flat", "small")}})), ["up"])

    def test_nothing_happens_with_the_switches_off(self):
        m = market()
        before = dict(m.cash)
        modern.start_month(m, month())
        self.assertEqual({k: v for k, v in m.cash.items() if v}, before)


class CheckTests(unittest.TestCase):
    def test_same_finds_a_difference(self):
        a = {"names": {"r": "R"}, "years": {"1942": {"r": {"gdp": 1, "old": 5}}}}
        b = {"names": {"r": "R"}, "years": {"1942": {"r": {"gdp": 2, "new": 5}}}}
        self.assertIsNone(same(a, a))
        self.assertIn("gdp", same(a, b))

    def test_concentration(self):
        run = {"goods": {"1942": {"steel": {"a": [60, 0, 0, 0], "b": [39, 0, 0, 0], "c": [1, 0, 0, 0]}}}}
        leader, three, makers = concentration(run, "1942")["steel"]
        self.assertAlmostEqual(leader, .6)
        self.assertEqual((round(three, 6), makers), (1, 2))


if __name__ == "__main__":
    unittest.main()
