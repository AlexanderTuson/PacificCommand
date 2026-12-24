import json
import re
import unittest
from collections import Counter
from pathlib import Path
from types import SimpleNamespace

import arms
import market_response as mr
import new_industries as ni
import warfighting_reform as reform
from public_procurement import NAVAL, RECRUIT_GOODS
from test_new_1942 import made, opening
from trade_policy import Diplomacy

STEPS = ("people", "industry", "resources", ni.STEP)
CANON = Path(__file__).resolve().parents[3] / "canon" / "FORCE_ESTABLISHMENTS_1942.md"


def fixture(*steps, **more):
    m = SimpleNamespace(config={"world_steps": steps}, anchor={c: row[1] for c, row in arms.GOODS.items()}, realms={"a": {}, "b": {}, "c": {}},
                        equipment=Counter(), economy={"folded_values": {"marine_engines": 500., "fabricated_steel": 150.}})
    m.anchor.update(military=600., steel=100., machinery=350., marine_engines=542., alloy_steel=220., electrical_equipment=520.,
                    precision_instruments=616., textiles=300., refined=72., food=130.)
    m.__dict__.update(more)
    return m


class OpeningTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.old, cls.new = opening(*STEPS), opening(*STEPS, arms.STEP)
        cls.ids = {n["name"]: n["id"] for n in cls.old["nations"]}

    def spent(self, e, realm=None, good=None):
        return sum(b["civilian_and_public_demand_tonnes_year"] * e["catalog"][b["commodity"]]["reference_value_per_tonne"] for b in e["balances"]
                   if b["commodity"] in (arms.OLD, *arms.GOODS) and realm in (None, b["realm_id"]) and good in (None, b["commodity"]))

    def test_the_old_good_is_gone(self):
        self.assertNotIn(arms.OLD, self.new["catalog"])
        self.assertNotIn(arms.OLD, {b["commodity"] for b in self.new["balances"]} | {p["commodity"] for p in self.new["industries"]})

    def test_works_open_in_the_approved_nations(self):
        for c, makers in arms.MAKERS.items():
            self.assertEqual(sum(makers.values()), 100, c)
            for name, share in makers.items():
                self.assertAlmostEqual(made(self.new, self.ids[name], c), arms.WORLD[c] * share / 100, 3, (c, name))

    def test_no_nation_spends_more_or_less_on_arms(self):
        for name, r in self.ids.items():
            self.assertAlmostEqual(self.spent(self.new, r) / self.spent(self.old, r), 1, 6, name)
        for c, share in arms.SPENT.items():
            self.assertAlmostEqual(self.spent(self.new, good=c) / self.spent(self.old), share, 4, c)

    def test_only_armor_divisions_buy_tanks(self):
        for name, (_, _, armor, _) in arms.DIVISIONS.items():
            self.assertEqual(self.spent(self.new, self.ids[name], "tanks") > 0, armor > 0, name)

    def test_divisions_match_the_canon_table(self):
        canon = {}
        for line in CANON.read_text(encoding="utf8").splitlines():
            cells = [c.strip() for c in line.strip("|").split("|")]
            if len(cells) == 14 and re.fullmatch(r"\d\d[A-Z]", cells[0]):
                canon[cells[1]] = tuple(int(q) for q in cells[4:8])
        for row in json.loads(CANON.with_name("rename_history.json").read_text(encoding="utf8")):      # the game may still use a nation's former name
            if row["name"] in set(canon) - set(arms.DIVISIONS) and row["previous_name"] in arms.DIVISIONS:
                canon[row["previous_name"]] = canon.pop(row["name"])
        self.assertEqual(arms.DIVISIONS, canon)

    def test_recipes_use_goods_that_exist_and_leave_room_for_wages(self):
        catalog = self.new["catalog"]
        for c, (_, price, recipe) in arms.GOODS.items():
            bill = {**recipe, **{x: q for x, (q, _) in arms.SMALL_INPUTS.get(c, {}).items()}}
            self.assertLessEqual(set(bill), set(catalog))
            self.assertLess(sum(q * catalog[x]["reference_value_per_tonne"] for x, q in bill.items()), .6 * price, c)
            self.assertLess(set(arms.SIDE_INPUTS[c]), set(recipe), c)     # at least one main material stops the works


class TradeTests(unittest.TestCase):
    def test_rivals_cannot_buy_any_arms(self):
        profiles = {r: {"tariff_rate": .05, "export_duty": .02} for r in "abc"}
        d = Diplomacy("abc", arms.GOODS, {"relations": [{"a": "a", "b": "b", "stance": "rival"}]})
        for c in arms.GOODS:
            self.assertTrue(d.terms("a", "b", c, 1, profiles)["blocked"], c)
            self.assertFalse(d.terms("a", "c", c, 1, profiles)["blocked"], c)

    def test_a_buyer_prefers_the_maker_of_its_equipment_until_it_wears_out(self):
        m = fixture(arms.STEP)
        self.assertEqual(arms.loyalty(m, "a", "b", "ammunition"), 1)
        arms.deliver(m, "a", "b", "tanks", 30)
        arms.deliver(m, "a", "c", "tanks", 10)
        arms.deliver(m, "a", "c", "ammunition", 1000)     # shells are fired, not kept in service
        self.assertAlmostEqual(arms.loyalty(m, "a", "b", "ammunition"), 1 - .75 * arms.LOYAL)
        self.assertEqual(arms.loyalty(m, "a", "b", "steel"), 1)
        for _ in range(arms.LIFE):
            arms.wear_out(m)
        arms.deliver(m, "a", "c", "tanks", 100)
        self.assertGreater(arms.loyalty(m, "a", "b", "tanks"), 1 - .25 * arms.LOYAL)


class SpendingTests(unittest.TestCase):
    def test_a_warship_carries_guns_for_the_same_money(self):
        worth = lambda m, spec: (lambda parts, other: other + sum(q * m.anchor[c] for c, q in parts.items()))(*arms.hull(m, spec))
        for spec in NAVAL.values():
            old, new = fixture("fold", ni.STEP), fixture("fold", ni.STEP, arms.STEP)
            self.assertAlmostEqual(worth(old, spec), worth(new, spec), 4)
            self.assertNotIn("artillery", arms.hull(old, spec)[0])
            self.assertGreater(arms.hull(new, spec)[0]["artillery"], 0)

    def test_a_recruit_and_a_war_reserve_cost_what_they_did(self):
        m = fixture(arms.STEP)
        kit = arms.swap(m, RECRUIT_GOODS, arms.RECRUIT)
        self.assertNotIn(arms.OLD, kit)
        self.assertAlmostEqual(sum(q * m.anchor[c] for c, q in kit.items()) / sum(q * m.anchor[c] for c, q in RECRUIT_GOODS.items()), 1, 2)
        self.assertAlmostEqual(sum(arms.ARSENAL.values()), reform.ARSENAL[arms.OLD])

    def test_war_reserves_fill_slowly(self):
        self.assertEqual(arms.reserve_order(fixture(arms.STEP), "tanks", 48), 48 / arms.RESERVE_PACE)
        self.assertEqual(arms.reserve_order(fixture(arms.STEP), "refined", 48), 48)

    def test_a_crown_can_order_more_for_a_while(self):
        m = fixture(arms.STEP)
        m.config["arms_orders"] = [{"realm": "a", "goods": {"tanks": 5}, "first_month": 13, "last_month": 24}]
        self.assertEqual([arms.orders(m, "a", "tanks", n) for n in (12, 13, 24, 25)], [1, 5, 5, 1])
        self.assertEqual((arms.orders(m, "a", "artillery", 13), arms.orders(m, "b", "tanks", 13)), (1, 1))

    def test_the_treasury_enlarges_only_the_works_whose_goods_are_dear(self):
        m = fixture(arms.STEP, prices={("a", "tanks"): 1300., ("a", "artillery"): 1000.})
        self.assertEqual(mr.arsenals(m, "a"), ("tanks",))


class SwitchTests(unittest.TestCase):
    def test_everything_is_as_before_when_the_switch_is_off(self):
        m = fixture("fold", ni.STEP)
        self.assertEqual(arms.goods(m), (arms.OLD,))
        self.assertIs(arms.swap(m, RECRUIT_GOODS, arms.RECRUIT), RECRUIT_GOODS)
        self.assertEqual(arms.reserve_order(m, arms.OLD, 48), 48)
        self.assertEqual(arms.loyalty(m, "a", "b", arms.OLD), 1)
        self.assertEqual(arms.hull(m, NAVAL["escort"])[1], NAVAL["escort"]["monthly_cost"])

    def test_it_needs_step_c(self):
        with self.assertRaises(ValueError):
            arms.open_buyers(fixture(arms.STEP))


if __name__ == "__main__":
    unittest.main()
