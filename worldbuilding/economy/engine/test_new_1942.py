import copy
import unittest
from collections import Counter
from pathlib import Path
from types import SimpleNamespace

import currency
import modern_world as world
import new_1942 as new
from build_trade_atlas import read_json
from trade_economy import DEMAND_FACTORS, Month

HERE = Path(__file__).resolve().parent
STEPS = ["fold", "materials", "ports", "farms", "fertilizer"]


def opening(*more):
    w = read_json(HERE / "Military Industrial Stage 8.atlas.json")["frames"][0]["world"]
    world.apply(w, {"world_steps": [*STEPS, *more], "policies": [], "balance_rules": True})
    return w["economy"]


def made(e, realm, good):
    works = sum(p["potential_output_tonnes_year"] for p in e["industries"] if p["realm_id"] == realm and p["commodity"] == good)
    return works + sum(s["products_tonnes_year"].get(good, 0) for s in e["sites"] if s["realm_id"] == realm and s["status"] == "operating")


class WorldTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.old, cls.people, cls.full = opening(), opening("people"), opening("people", "industry")
        cls.ids = {n["name"]: n["id"] for n in cls.old["nations"]}

    def test_every_nation_has_its_approved_population(self):
        self.assertEqual({n["name"]: n["pop_m"] for n in self.people["nations"]}, new.PEOPLE)

    def test_armies_and_fleets_stay_the_same(self):
        for a, b in zip(self.old["nations"], self.full["nations"]):
            self.assertEqual((a["army"], a["warships"]), (b["army"], b["warships"]))
        arms = lambda e: {b["realm_id"]: b["civilian_and_public_demand_tonnes_year"] for b in e["balances"] if b["commodity"] == "military"}
        self.assertEqual(arms(self.old), arms(self.full))

    def test_people_eat_in_step_with_their_number(self):
        need = lambda e: sum(b["civilian_and_public_demand_tonnes_year"] for b in e["balances"] if b["realm_id"] == self.ids["Farvik"] and b["commodity"] == "wheat")
        self.assertAlmostEqual(need(self.people) / need(self.old), 10 / 6)

    def test_industry_changes_by_the_stated_tonnes(self):
        for name, row in new.INDUSTRY.items():
            for good, kilotonnes in row.items():
                change = made(self.full, self.ids[name], good) - made(self.people, self.ids[name], good)
                self.assertAlmostEqual(change / 1000, kilotonnes, 3, f"{name} {good}")

    def test_new_works_add_the_stated_tonnes(self):
        before = opening("people", "industry", "modern_goods", "arms", "luxuries")
        after = opening("people", "industry", "modern_goods", "arms", "luxuries", "new_works")
        for name, goods in new.NEW_WORKS.items():
            for c, kilotonnes in goods.items():
                self.assertAlmostEqual(made(after, self.ids[name], c) - made(before, self.ids[name], c), kilotonnes * 1000, delta=1)

    def test_no_nation_farms_more_land_than_it_has(self):
        for n in self.ids.values():
            fields = lambda e: [world.land(s) for s in e["sites"] if s["realm_id"] == n and s["status"] == "operating" and s.get("region_class") == "agriculture"]
            self.assertLessEqual(sum(a for a, _ in fields(self.full)), sum(b for _, b in fields(self.old)) * 1.0001, n)

    def test_extra_purchases_survive_the_market_scaling(self):
        good, name = "food", "Oravento"
        need = lambda e: next(b["civilian_and_public_demand_tonnes_year"] for b in e["balances"] if b["realm_id"] == self.ids[name] and b["commodity"] == good)
        self.assertAlmostEqual((need(self.full) - need(self.people)) * DEMAND_FACTORS[good] / 1000, new.BUYING[name][good], 3)


class DebtTests(unittest.TestCase):
    def market(self, crown=1e9, stance="neutral"):
        names = {n for d, row in new.WAR_DEBTS.items() for n in (d, *row)}
        m = SimpleNamespace(realms={n: {"name": n} for n in names}, cash=Counter({(n, a): crown for n in names for a in ("crown", "fx")}), rate={n: 1. for n in names},
                            home_money=Counter(), diplomacy=SimpleNamespace(stance=lambda *_: stance))
        m.transfer = lambda month, *a: currency.exchange(m, month, *a)
        new.open_debts(m)
        return m

    def test_debts_add_up_to_the_approved_total(self):
        self.assertEqual(sum(q for row in new.WAR_DEBTS.values() for q in row.values()), 2145)
        self.assertFalse(set(new.WAR_DEBTS) - set(new.PEOPLE))

    def test_a_year_costs_three_percent_interest_and_three_percent_repayment(self):
        m, month = self.market(), Month()
        before = sum(m.cash[n, "fx"] for n in m.realms)
        for number in range(1, 13):
            new.pay_debts(m, month, number)
        self.assertAlmostEqual(new.owed(m, "Navarisse") / 560e6, .97, 5)
        self.assertAlmostEqual(month.finance["Navarisse", "war_debt_interest_paid"] / 560e6, .03, 3)
        self.assertAlmostEqual(sum(m.cash[n, "fx"] for n in m.realms), before, 1)

    def test_what_cannot_be_paid_is_carried_forward(self):
        m = self.market(crown=0)
        new.pay_debts(m, Month(), 1)
        self.assertAlmostEqual(m.war_debt_arrears["Varmeya", "Aravela"], 160e6 * .03 / 12, 1)
        self.assertEqual(new.owed(m, "Aravela"), 160e6)

    def test_war_between_the_two_stops_payment(self):
        m = self.market(stance="war")
        before = copy.copy(m.cash)
        new.pay_debts(m, Month(), 1)
        self.assertEqual(m.cash, before)


if __name__ == "__main__":
    unittest.main()
