import unittest
from collections import Counter
from types import SimpleNamespace

import arms
import modern_world as world
import new_industries as ni
import real_uses as ru
from test_new_1942 import made, opening

ANCHOR = {"machinery": 350., "consumer": 350., "steel": 100., "chemicals": 160., "food": 130., "fish": 100., "livestock": 140., "rubber": 250.,
          "copper": 280., "textiles": 300., "motor_vehicles": 446., "electrical_equipment": 520., "precision_instruments": 616., "alloy_steel": 220.,
          "explosives": 256., "pharmaceuticals": 486., "marine_engines": 542., "rubber_products": 385., "canned_food": 210., "coal": 16.}


def market():
    """A rich and a poor nation that buy 100 t of every older good each month: 70 families, 20 crown, 10 army."""
    m = SimpleNamespace(config={"world_steps": ["fold", ni.STEP], "warfighting_features": ["uses"], "warfighting_reform_stage": 2}, anchor=dict(ANCHOR),
                        commodities=sorted(ANCHOR), realms={"rich": {"pop_m": 10, "development_index": .8}, "poor": {"pop_m": 10, "development_index": .3}},
                        stocks=Counter(), recipes=Counter(), force_share={c: .1 for c in ANCHOR if c not in ni.GOODS}, crown_share={}, current_month=9)
    m.demand = {(r, c): 100. for r in m.realms for c in ANCHOR if c not in ni.GOODS}
    m.crown_part = lambda c: m.crown_share.get(c, 2 / 9)

    def needs(r, c, n):
        q = m.demand.get((r, c), 0)
        forces = q * m.force_share.get(c, 0)
        crown = (q - forces) * m.crown_part(c)
        return q - forces - crown, crown, forces
    m.needs = needs
    return m


def spending(m, part=None):
    return sum((sum(m.needs(r, c, 1)) if part is None else m.needs(r, c, 1)[part]) * m.anchor[c] for r in m.realms for c in m.commodities)


class OpeningTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.old, cls.new = opening("people", "industry", "resources"), opening("people", "industry", "resources", ni.STEP)
        cls.ids = {n["name"]: n["id"] for n in cls.old["nations"]}

    def test_every_good_opens_in_its_approved_nations(self):
        for c, makers in ni.MAKERS.items():
            self.assertAlmostEqual(sum(makers.values()), 100, msg=c)
            self.assertGreaterEqual(len(makers), 6, c)
            for name, share in makers.items():
                self.assertGreaterEqual(made(self.new, self.ids[name], c), ni.WORLD[c] * share / 100 - 1, (c, name))

    def test_recipes_use_only_goods_that_exist_and_leave_room_for_wages(self):
        catalog = self.new["catalog"]
        for c, (_, _, recipe) in ni.GOODS.items():
            self.assertLessEqual(set(recipe), set(catalog), c)
            cost = sum(q * catalog[x]["reference_value_per_tonne"] for x, q in recipe.items())
            self.assertLess(cost, .75 * catalog[c]["reference_value_per_tonne"], c)

    def test_older_works_shrink_and_buy_alloy_steel_instead_of_nickel(self):
        for c, size in ni.OLDER.items():
            total = lambda e: sum(p["potential_output_tonnes_year"] for p in e["industries"] if p["commodity"] == c)
            self.assertAlmostEqual(total(self.new) / total(self.old), size, 6, c)
        for p in self.new["industries"]:
            if p["commodity"] in ni.LESS:
                self.assertNotIn("nickel", {**p["potential_inputs_tonnes_year"], **p.get("optional_market_inputs", {})})


class BuyerTests(unittest.TestCase):
    def test_nobody_spends_more_than_before(self):
        m = market()
        before = [spending(m), *(spending(m, i) for i in range(3))]
        ni.open_buyers(m)
        for i, (a, b) in enumerate(zip(before, [spending(m), *(spending(m, i) for i in range(3))])):
            self.assertAlmostEqual(b / a, 1, delta=1e-6 if i == 0 else .05, msg=i)   # the split between buyers is approximate

    def test_no_buyer_gives_up_more_of_an_older_good_than_it_bought(self):
        taken = Counter()
        for rows in ni.MOVED.values():
            for old, buyer, taker, share in rows:
                taken[old, buyer] += share
                self.assertIn(taker, (*ru.TRADES, "homes", "crown", "forces"))
        self.assertLess(max(taken.values()), 1)
        m = market()
        ni.open_buyers(m)
        self.assertGreaterEqual(min(m.demand.values()), 0)

    def test_every_new_good_has_several_kinds_of_buyer_(self):
        m = market()
        ni.open_buyers(m)
        for c in ni.GOODS:
            users = m.use_tables["USERS"][c]
            factories = [k for table in (ni.SMALL_INPUTS, ni.SIDE_INPUTS) for k, row in table.items() if c in row]
            self.assertLessEqual(sum(users.values()), 1 + 1e-9, c)     # homes buy no marine engines
            self.assertGreaterEqual((sum(users.values()) < .999) + len(users) + len(factories) + (m.force_share[c] > 0) + (m.crown_share.get(c, 0) > 0), 3, c)

    def test_richer_nations_start_with_more_vehicles(self):
        m = market()
        ni.open_buyers(m)
        self.assertGreater(m.demand["rich", "motor_vehicles"], 1.5 * m.demand["poor", "motor_vehicles"])

    def test_needs_tables_add_up_like_the_ones_they_replace(self):
        self.assertEqual(set(ni.NEEDED), set(ru.NEEDED))
        for t, row in ni.NEEDED.items():
            self.assertAlmostEqual(sum(row.values()), 1, 6, t)


class RicherTests(unittest.TestCase):
    def test_higher_incomes_mean_more_vehicles_paid_for_with_other_goods(self):
        m = market()
        ni.open_buyers(m)
        before, cars = spending(m), m.demand["rich", "motor_vehicles"]
        ni.richer(m, "rich", .2)
        self.assertGreater(m.demand["rich", "motor_vehicles"], cars * 1.2)
        self.assertAlmostEqual(spending(m), before, 6)

    def test_nothing_changes_while_incomes_stand_still_and_the_rest_is_never_cut_far(self):
        m = market()
        ni.open_buyers(m)
        before = dict(m.demand)
        ni.richer(m, "rich", 0)
        self.assertEqual(m.demand, before)
        ni.richer(m, "rich", 5)
        self.assertGreaterEqual(m.demand["rich", "consumer"], before["rich", "consumer"] * (1 - ni.GIVE_UP_LIMIT) - 1e-9)


class ShipTests(unittest.TestCase):
    def hull(self, *steps):
        anchor = ANCHOR if ni.STEP in steps else {c: q for c, q in ANCHOR.items() if c not in ni.GOODS}
        goods = {"steel": 260., "machinery": 36., "refined": 50.}
        world.add_hull_parts(SimpleNamespace(config={"world_steps": steps}, anchor=anchor, economy={"folded_values": {"marine_engines": 500., "fabricated_steel": 150.}}), goods)
        return goods

    def test_a_hull_needs_real_engines_and_armor_for_the_same_money(self):
        old, new = self.hull("fold"), self.hull("fold", ni.STEP)
        worth = lambda goods: sum(q * {**ANCHOR, "refined": 72}[c] for c, q in goods.items())
        self.assertAlmostEqual(worth(old), worth(new), 6)
        for c in set(ni.SOFT) - set(arms.GOODS):
            self.assertGreater(new[c], 0)

    def test_missing_parts_slow_a_hull_but_do_not_stop_it(self):
        goods = self.hull("fold", ni.STEP)
        got, pace = ni.make_do(None, goods, lambda c: 0)
        self.assertAlmostEqual(pace, 1 - ni.SLOWER)
        self.assertEqual((got["marine_engines"], got["steel"]), (0, goods["steel"]))
        self.assertEqual(ni.make_do(None, goods, lambda c: 1e9), (goods, 1))


class PortTests(unittest.TestCase):
    def test_valuable_cargo_keeps_its_quay_only_while_it_uses_it(self):
        m = market()
        m.liner_used = Counter()
        full = ni.LINERS * 1000
        self.assertAlmostEqual(ni.liner_room(m, "p", 1000, 9, "coal"), ni.UNUSED * full)
        self.assertEqual(ni.liner_room(m, "p", 1000, 9, "machinery"), 0)
        ni.book_liner(m, "machinery", [(8, "p")], 100)
        self.assertAlmostEqual(ni.liner_room(m, "p", 1000, 9, "coal"), 130)
        ni.book_liner(m, "machinery", [(9, "p")], 90)
        self.assertAlmostEqual(ni.liner_room(m, "p", 1000, 9, "coal"), 40)
        ni.book_liner(m, "coal", [(9, "p")], 500)
        self.assertAlmostEqual(ni.liner_room(m, "p", 1000, 9, "coal"), 40)


class SwitchTests(unittest.TestCase):
    def test_everything_is_as_before_when_the_switch_is_off(self):
        m = SimpleNamespace(config={"world_steps": ["fold"]}, anchor={"machinery": 350.})
        self.assertFalse(ni.active(m))
        self.assertEqual(ni.liner_room(m, "p", 1000, 9, "machinery"), 0)
        self.assertIs(ru.table(m, "NEEDED"), ru.NEEDED)
        self.assertEqual(world.shares(m, {"marine_engines": .1, "machinery": .2}), {"machinery": .1 + .2})
        m.anchor["marine_engines"] = 542.
        self.assertEqual(world.shares(m, {"marine_engines": .1, "machinery": .2}), {"marine_engines": .1, "machinery": .2})


if __name__ == "__main__":
    unittest.main()
