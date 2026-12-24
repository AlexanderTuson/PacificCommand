import unittest
from collections import Counter, defaultdict
from types import SimpleNamespace

import market_response as mr


def market(**config):
    """Two friendly nations. Steel takes 2 t of iron: normal value added 80, normal running cost 40, normal profit 40."""
    goods = ["iron", "steel", "wheat", "consumer", "wine", "cement", "machinery"]
    realms = {"home": {}, "host": {}}
    m = SimpleNamespace(config={"warfighting_features": ("prices", *mr.FEATURES), **config}, floating=False, react=True, commodities=goods, realms=realms,
                        anchor={"iron": 10., "steel": 100., "wheat": 50., "consumer": 200., "wine": 300., "cement": 38., "machinery": 350.}, current_month=1,
                        kind={"iron": "goods", "steel": "goods", "wheat": "food", "consumer": "goods", "wine": "luxury", "cement": "goods", "machinery": "goods"},
                        plants=defaultdict(list), raw=defaultdict(list), recipes=Counter(), demand={}, cash=Counter(), global_pressure=Counter(), world_price={}, paid=[])
    m.prices = {(r, c): m.anchor[c] for r in realms for c in goods}
    m.catalog = {c: {} for c in goods}
    m.catalog["steel"] = {"inputs_tonnes_per_output_tonne": {"iron": 2}}
    m.profiles = {r: {"services_value_month": 1e6, "estate_share": .3, "factory_jobs": 100, "factory_workers": 100} for r in realms}
    m.network = SimpleNamespace(port_ids={r: ["port"] for r in realms})
    m.development = SimpleNamespace(data={r: {"capital": 1e6} for r in realms}, initial_capital={r: 1e6 for r in realms}, last={}, projects=defaultdict(list),
                                    new_id=0, last_real_income={})
    m.diplomacy = SimpleNamespace(stance=lambda *_: "neutral", score=lambda *_: 2)
    m.needs = lambda r, c, n: (m.demand.get((r, c), 0) * .8, m.demand.get((r, c), 0) * .1, m.demand.get((r, c), 0) * .1)
    def transfer(month, label, a, b, q):
        q = min(q, m.cash[a]); m.cash[a] -= q; m.cash[b] += q; m.paid.append((label, a, b, q))
        return q
    m.transfer = transfer
    mr.open_response(m)
    m.last_need, m.last_short = Counter(), Counter()
    m.plants["home"].append(plant("P1", 1000))
    return m


def plant(name, size, good="steel"):
    return {"id": name, "commodity": good, "potential_output_tonnes_year": float(size), "potential_inputs_tonnes_year": {"iron": 2. * size}}


class FamilyTests(unittest.TestCase):
    def test_luxuries_are_cut_first_and_food_last_when_prices_double(self):
        m = market()
        for c in m.commodities:
            m.prices["home", c] *= 2
        wants = [mr.appetite(m, "home", c) for c in ("wine", "consumer", "wheat")]
        self.assertEqual(wants, sorted(wants))
        self.assertLess(wants[0], .6)
        self.assertGreater(wants[2], .9)

    def test_lower_pay_cuts_luxuries_first(self):
        m = market()
        m.normal_pay["home"], m.pay["home"] = 100, 70
        wants = [mr.appetite(m, "home", c) for c in ("wine", "consumer", "wheat")]
        self.assertEqual(wants, sorted(wants))
        self.assertLess(wants[2], 1)

    def test_only_the_family_part_of_demand_changes(self):
        m = market()
        m.demand["home", "wine"], m.prices["home", "wine"] = 100., 600.
        mr.family_demand(m, "home", 2)
        change, blend = m.family["home", "wine"]
        self.assertAlmostEqual(m.demand["home", "wine"], 20 + 80 * change)
        self.assertAlmostEqual(m.demand["home", "wine"] / blend, 100)


class FactoryTests(unittest.TestCase):
    def test_a_losing_line_cuts_output_and_then_closes_but_leaves_a_remnant(self):
        m = market()
        m.prices["home", "steel"] = 45.
        for _ in range(12):
            mr.steer_factories(m)
        self.assertLess(mr.run_rate(m, "home", m.plants["home"][0]), .8)
        self.assertEqual(m.plants["home"][0]["potential_output_tonnes_year"], 1000)
        for _ in range(600):
            mr.steer_factories(m)
        p = m.plants["home"][0]
        self.assertTrue(98 < p["potential_output_tonnes_year"] <= 100)
        self.assertAlmostEqual(p["potential_inputs_tonnes_year"]["iron"], 2 * p["potential_output_tonnes_year"])

    def test_a_normal_line_keeps_running_and_a_very_profitable_one_adds_a_shift(self):
        m = market()
        self.assertAlmostEqual(mr.margin(m, "home", m.plants["home"][0]), 1)
        mr.steer_factories(m)
        self.assertEqual(mr.run_rate(m, "home", m.plants["home"][0]), 1)
        m.prices["home", "steel"] = 300.
        for _ in range(40):
            mr.steer_factories(m)
        self.assertAlmostEqual(mr.run_rate(m, "home", m.plants["home"][0]), 1.1, 2)

    def test_arsenals_never_close(self):
        m = market()
        m.plants["home"][0]["commodity"] = "steel"
        m.plants["home"].append(plant("P2", 500, "military"))
        m.anchor["military"] = 100.
        m.prices["home", "military"] = 30.
        for _ in range(60):
            mr.steer_factories(m)
        self.assertEqual(m.plants["home"][1]["potential_output_tonnes_year"], 500)

    def test_a_line_that_stands_still_orders_fewer_materials(self):
        m = market()
        m.prices["home", "steel"] = 45.
        for _ in range(12):
            mr.steer_factories(m)
        mr.count_inputs(m)
        self.assertAlmostEqual(m.recipes["home", "iron"], 2000 / 12 * mr.run_rate(m, "home", m.plants["home"][0]))


class WageTests(unittest.TestCase):
    def test_wages_rise_when_factories_need_more_workers_and_the_paid_share_is_capped(self):
        m = market()
        for n in range(1, 13):
            mr.steer_wages(m, n)
        self.assertEqual(m.wage["home"], 1)
        m.profiles["home"]["factory_jobs"] = 400
        for n in range(13, 200):
            mr.steer_wages(m, n)
        self.assertAlmostEqual(m.wage["home"], 1.5, 2)
        self.assertGreater(m.development.data["home"]["joined"], 1)
        self.assertLessEqual(mr.wage_share(m, "home"), .80)


class InvestorTests(unittest.TestCase):
    def ready(self):
        m = market()
        m.last_need["home", "steel"], m.last_short["home", "steel"] = 1000, 500
        return m

    def test_a_dear_scarce_good_is_worth_building_and_a_glutted_one_is_not(self):
        m = self.ready()
        m.prices["home", "steel"] = 250.
        self.assertGreater(mr.expected_return(m, "home", "steel", mr.world_view(m)), .3)
        m.prices["home", "steel"] = 50.
        self.assertLess(mr.expected_return(m, "home", "steel", mr.world_view(m)), mr.HURDLE)

    def test_nobody_builds_when_enough_is_already_coming(self):
        m = self.ready()
        m.prices["home", "steel"] = 250.
        m.development.projects["host"].append({"kind": "factory", "commodity": "steel", "remaining": 3, "budget": 1e9})
        self.assertEqual(mr.expected_return(m, "home", "steel", mr.world_view(m)), 0)

    def test_foreign_money_really_moves_and_its_owner_is_remembered(self):
        m = self.ready()
        m.prices["host", "steel"], m.prices["home", "steel"] = 350., 60.
        m.cash["home", "estates_firms"] = 5e6
        before = sum(m.cash.values())
        mr.invest(m, None, 4)
        foreign = [o for o in m.development.projects["host"] if o["owner"] == "home"]
        self.assertEqual(len(foreign), 1)
        self.assertAlmostEqual(sum(q for label, *_, q in m.paid if label == "foreign_investment"), foreign[0]["budget"])
        self.assertAlmostEqual(sum(m.cash.values()), before)

    def test_a_market_too_small_to_matter_is_ignored(self):
        m = self.ready()
        m.last_need["home", "steel"], m.last_short["home", "steel"] = 10, 5
        m.prices["home", "steel"], m.cash["home", "estates_firms"] = 350., 5e6
        mr.invest(m, None, 4)
        self.assertFalse(m.development.projects["home"])

    def test_the_treasury_builds_arsenals_only_while_arms_are_dear(self):
        m = market()
        m.anchor["military"], m.prices["home", "military"] = 600., 600.
        self.assertEqual(mr.arsenals(m, "home"), ())
        m.prices["home", "military"] = 900.
        self.assertEqual(mr.arsenals(m, "home"), ("military",))

    def test_owners_are_paid_only_from_profit(self):
        m = self.ready()
        month = SimpleNamespace(industry={"P1": [80., []]})
        m.owners["host", "home", "P1"], m.cash["home", "estates_firms"] = 500., 1e6
        mr.pay_owners(m, month)
        self.assertAlmostEqual(m.cash["host", "estates_firms"], 80 * .5 * 40 * mr.OWNER_SHARE)
        m.prices["home", "steel"] = 40.
        mr.pay_owners(m, month)
        self.assertAlmostEqual(m.cash["host", "estates_firms"], 80 * .5 * 40 * mr.OWNER_SHARE)


if __name__ == "__main__":
    unittest.main()
