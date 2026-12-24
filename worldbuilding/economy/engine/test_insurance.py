import unittest
from types import SimpleNamespace
from unittest.mock import patch

import banks
import currency
import free_market
import insurance
import modern_economy as modern
from test_banks import market, month

SEA = {"id": "sea", "mode": "bulk", "path": [[0, 0], [10, 0]]}
LAND = {"id": "land", "mode": "land", "path": [[0, 0], [10, 0]]}


def insured_market(war=False, **more):
    m = market(warfighting_features=("currency", "lenders", "insurance", *(("war", "war_risks") if war else ())), **more)
    m.current_month, m.war = 1, war
    m.level = {r: "peace" for r in m.realms}
    m.config.setdefault("wars", [])
    m.config.setdefault("mobilizations", [])
    for p in m.profiles.values():
        p["merchant_payload"] = {"bulk": 1000}
    m.network = SimpleNamespace(width=1000, km=10, routes={"sea": SEA, "land": LAND},
                                ports={"far": {"realm": "foe", "point": (10, 400)}, "home": {"realm": "poor", "point": (0, 0)}})
    with patch.object(insurance, "INSURERS", {"Suravena": 80, "Walim": 20}):   # Walim stands in for Aravela here
        insurance.open_insurance(m)
    currency.open_currencies(m)
    return m


def cargo(value=1e5, tonnes=1000., to="rich", route="sea"):
    return {"from": "poor", "to": to, "carrier": to, "route": route, "tonnes": tonnes, "supplier": value, "freight_abroad": 0, "insurance": value * .01}


class InsuranceTests(unittest.TestCase):
    def premium(self, m, mo, client, q):
        insurance.account(m, client, m.transfer(mo, "insurance", (client, "fx"), insurance.POOL, q))

    def test_opening_moves_money_and_makes_none(self):
        m = insured_market()
        self.assertTrue(currency.check(m))
        self.assertGreater(m.cash[insurance.purse("s")], m.cash[insurance.purse("w")])
        whole = sum(m.cash[insurance.purse(r)] for r in m.insurers) + m.cash[modern.WORLD_BANK]
        self.assertAlmostEqual(whole + sum(m.cash[banks.vault(c)] for c in m.centers), 3e6, 0)

    def test_owner_is_paid_for_what_sank_and_money_is_conserved(self):
        m, mo = insured_market(), month()
        self.premium(m, mo, "rich", 1000)
        landed = insurance.arrive(m, cargo())
        self.assertAlmostEqual(landed, 1000 * (1 - insurance.STORMS), 3)
        insurance.close_month(m, mo, 1)
        self.assertAlmostEqual(mo.finance["rich", "insurance_claim_received"], 101000 * insurance.STORMS, 0)
        self.assertAlmostEqual(m.cash[insurance.POOL], 0, 0)
        self.assertTrue(currency.check(m))
        self.assertTrue(banks.balanced(m))

    def test_land_cargo_is_left_alone(self):
        m = insured_market()
        self.assertFalse(insurance.insured(m, LAND))
        self.assertEqual(insurance.arrive(m, cargo(route="land")), 1000)

    def test_switched_off_changes_nothing(self):
        m = market()
        self.assertFalse(insurance.insured(m, SEA))
        self.assertEqual(insurance.rate(m, SEA, "poor", "rich", .01), .01)
        self.assertEqual(insurance.arrive(m, cargo()), 1000)

    def test_profit_goes_home_and_reserves_are_lent_on(self):
        m = insured_market()
        for n in range(1, 25):
            mo = month()
            m.current_month = n
            self.premium(m, mo, "rich", 3000)
            insurance.close_month(m, mo, n)
        self.assertGreater(mo.finance["s", "insurance_profit_received"], mo.finance["w", "insurance_profit_received"])
        self.assertGreater(insurance.deposits(m, "s"), 0)
        self.assertTrue(currency.check(m))
        self.assertTrue(banks.balanced(m))

    def test_nobody_insures_an_enemy(self):
        m = insured_market(stances=[(("s", "foe"), "war")])
        self.assertNotIn("s", insurance.split(m, "foe", 1))
        self.assertAlmostEqual(sum(insurance.split(m, "foe", 1).values()), 1)

    def test_premiums_follow_danger_up_to_a_limit(self):
        fight = [{"a": "poor", "b": "foe", "level": "war", "first_month": 1, "last_month": 9, "intensity": 1}]
        calm, m = insured_market(True), insured_market(True, wars=fight)
        self.assertEqual(insurance.rate(calm, SEA, "poor", "rich", .01), .01)
        own, passing = insurance.rate(m, SEA, "poor", "rich", .01), insurance.rate(m, SEA, "s", "rich", .01)
        self.assertGreater(own, passing)
        self.assertGreater(passing, .01)
        m.config["modern_settings"] = {"insurance_WAR_LOSS": 5}
        self.assertAlmostEqual(insurance.rate(m, SEA, "poor", "rich", .01), .01 + insurance.LIMIT)

    def test_the_price_agreed_keeps_the_war_premium(self):
        fight = [{"a": "poor", "b": "foe", "level": "war", "first_month": 1, "last_month": 9, "intensity": 1}]
        m = insured_market(True, wars=fight)
        option = (120, "sea", "poor", SEA, None, None, 100, 10, 1, 0, 0, 5, {"bias": 0, "risk": .01, "tariff": 0})
        paid = free_market.agreed(m, option, 0, 0, 100, "rich")
        self.assertAlmostEqual(paid[9], 110 * (.01 + insurance.LOAD * insurance.WAR_LOSS))

    def test_insurers_help_each_other_before_one_fails(self):
        m, mo = insured_market(True), month()
        m.claims["rich", "estates_firms"] = .5 * sum(insurance.wealth(m, r) for r in m.insurers)
        insurance.close_month(m, mo, 1)
        self.assertFalse(m.insurer_failed)
        m.claims["rich", "estates_firms"] = 1e9
        insurance.close_month(m, mo, 2)
        self.assertTrue(m.insurer_failed)
        self.assertGreater(m.insurance_year["unpaid"], 0)
        self.assertLess(insurance.trust(m, "s"), .5)
        self.assertTrue(currency.check(m))


if __name__ == "__main__":
    unittest.main()