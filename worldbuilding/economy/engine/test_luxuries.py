import unittest
from collections import Counter, defaultdict
from types import SimpleNamespace

import luxuries as lux
import new_industries as ni
import arms
from test_new_1942 import made, opening

BEFORE = ("people", "industry", "resources", ni.STEP, arms.STEP)


class OpeningTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.old, cls.new = opening(*BEFORE), opening(*BEFORE, lux.STEP)
        cls.ids = {n["name"]: n["id"] for n in cls.old["nations"]}

    def worth(self, e, name, goods):
        return sum(made(e, self.ids[name], c) * e["catalog"][c]["reference_value_per_tonne"] for c in goods if c in e["catalog"])

    def test_the_old_goods_are_gone_everywhere(self):
        for old in lux.SPLIT:
            self.assertNotIn(old, self.new["catalog"])
            self.assertNotIn(old, {b["commodity"] for b in self.new["balances"]})
            self.assertFalse([s for s in self.new["sites"] if old in s.get("products_tonnes_year", {}) or s.get("commodity") == old])
            for row in (*self.new["catalog"].values(), *self.new["industries"]):
                for key in ("inputs_tonnes_per_output_tonne", "potential_inputs_tonnes_year", "optional_market_inputs"):
                    self.assertNotIn(old, row.get(key) or {})

    def test_growers_are_the_approved_ones(self):
        for c in lux.GOODS:
            want = {name for old in lux.SPLIT.values() for name, row in old.items() if c in row} | set(lux.NEW.get(c, ()))
            have = {name for name, r in self.ids.items() if made(self.new, r, c) > 0}
            self.assertEqual(have, want, c)
        self.assertEqual({n for n, r in self.ids.items() if made(self.new, r, "chili") > 0}, {"Rakhthai"})

    def test_no_nation_earns_less_from_spices_and_gems(self):
        heirs = [c for c, (_, _, recipe) in lux.GOODS.items() if not recipe]
        for name in self.ids:
            before, after = self.worth(self.old, name, lux.SPLIT), self.worth(self.new, name, heirs)
            self.assertGreaterEqual(after, .999 * before - (4e6 if name == "Aravela" else 0), name)

    def test_no_leader_is_much_above_half_except_in_chili(self):
        for c in lux.GOODS:
            shares = [made(self.new, r, c) for r in self.ids.values()]
            self.assertLess(max(shares) / sum(shares), 1.01 if c == "chili" else .60, c)

    def test_recipes_use_goods_that_exist_and_leave_room_for_wages(self):
        catalog = self.new["catalog"]
        for c, (_, price, recipe) in lux.GOODS.items():
            if recipe:
                self.assertIn(c, lux.STAGE)
                self.assertLess(sum(q * catalog[x]["reference_value_per_tonne"] for x, q in recipe.items()), .6 * price, c)

    def test_porcelain_came_out_of_the_ceramics_works(self):
        for name in lux.NEW["porcelain"]:
            before, after = (self.worth(e, name, ("ceramics", "porcelain")) for e in (self.old, self.new))
            if self.worth(self.old, name, ("ceramics",)):
                self.assertAlmostEqual(after / before, 1, 6, name)

    def test_every_grown_good_belongs_to_one_group_and_has_a_growing_time(self):
        grouped = [c for goods in lux.GROUPS.values() for c in goods]
        self.assertEqual(len(grouped), len(set(grouped)))
        for c, (_, _, recipe) in lux.GOODS.items():
            self.assertIn(c, grouped)
            self.assertEqual(c in lux.GROW, recipe is None, c)


REALMS = ("a", "b", "c", "d")


def fixture(**config):
    """Four nations with a few luxuries at normal prices. a grows cloves; c could."""
    m = SimpleNamespace(config={"warfighting_features": ["fashions", "families"], "world_steps": (lux.STEP,), **config}, realms={
        r: {"trade_anchor": (10, 50), "development_index": .5} for r in REALMS})
    m.anchor = {"cloves": 900., "pepper": 500., "tea": 350., "coffee": 330., "pearls": 3e6, "silk": 2100., "wheat": 60.}
    m.demand = {(r, c): 1e6 / q for r in REALMS for c, q in m.anchor.items()}
    m.prices = {(r, c): q for r in REALMS for c, q in m.anchor.items()}
    m.world_price = dict(m.anchor)
    m.profiles = {r: {"services_value_month": 1e7 * (4 - i), "settlements": {"x": 5}} for i, r in enumerate(REALMS)}
    m.living_cost = {r: 1. for r in REALMS}
    m.war = False
    m.raw = defaultdict(list, {("a", "cloves"): [(100., .1)]})
    m.development = SimpleNamespace(base_raw={("a", "cloves"): [(100., .1)]})
    m.economy = {"could_grow": {"cloves": ["a", "c"]}}
    m.diplomacy = SimpleNamespace(stance=lambda a, b, n: "neutral", score=lambda a, b, n: 0)
    m.cash = Counter({(r, k): 1e9 for r in REALMS for k in ("estates_firms", "households")})
    m.options = m_cache()
    m.network = SimpleNamespace(height=100, cities={r: [({"id": "x", "name": "X"}, (1, 1))] for r in REALMS}, origins=defaultdict(list), feeder=m_cache(), overland=m_cache())

    def transfer(month, name, origin, destination, amount):
        paid = max(0, min(amount, m.cash[origin]))
        m.cash[origin] -= paid
        m.cash[destination] += paid
        return paid
    m.transfer = transfer
    lux.open_fashions(m)
    return m


def m_cache():
    return SimpleNamespace(cache_clear=lambda: None)


PLAIN = Counter({c: 1. for c in ("cloves", "pepper", "tea", "coffee", "pearls", "silk", "wheat")})


def craze(good, peak=3., **more):
    return {"good": good, "start": 1, "origin": "a", "peak": peak, "catch": .4, "life": 10., "tired": 0., "fading": False, "top": 0., "dear": 0.,
            "caught": {r: 1. if r == "a" else 0. for r in REALMS}, **more}


class TasteTests(unittest.TestCase):
    def test_without_fashion_and_at_normal_prices_nothing_changes(self):
        m = fixture()
        m.homegrown.clear()
        m.trend.clear()
        old, lux.DRIFT = lux.DRIFT, 0
        try:
            self.assertTrue(all(abs(q - 1) < 1e-9 for q in lux.choose(m, "b", PLAIN).values()))
        finally:
            lux.DRIFT = old

    def test_a_craze_is_paid_for_by_other_luxuries_and_never_by_food(self):
        m = fixture()
        calm = lux.choose(m, "a", PLAIN)
        m.crazes["spices"] = craze("cloves")
        wild = lux.choose(m, "a", PLAIN)
        self.assertGreater(wild["cloves"], 2 * calm["cloves"])
        self.assertLess(wild["silk"], calm["silk"])
        self.assertNotIn("wheat", wild)
        spent = lambda taste: sum(m.demand["a", c] * m.anchor[c] * q for c, q in taste.items())
        self.assertLessEqual(spent(wild), 1.0001 * 6e6)

    def test_families_switch_within_a_group(self):
        m = fixture()
        calm = lux.choose(m, "b", PLAIN)
        m.prices["b", "cloves"] *= 2
        dear = lux.choose(m, "b", PLAIN)
        self.assertLess(dear["cloves"], calm["cloves"])
        self.assertGreater(dear["pepper"], calm["pepper"])

    def test_habits_move_less_than_novelties(self):
        m = fixture()
        m.trend["pepper"] = m.trend["cloves"] = .8
        self.assertGreater(lux.fashion(m, "b", "cloves"), lux.fashion(m, "b", "pepper"))


class CrazeTests(unittest.TestCase):
    def live(self, m, months):
        for n in range(1, months + 1):
            lux.dream(m, n)

    def test_the_same_seed_gives_the_same_fashions(self):
        runs = []
        for seed in (1942, 1942, 7):
            m = fixture(fashion_seed=seed)
            self.live(m, 240)
            runs.append((m.past_crazes, dict(m.trend)))
        self.assertEqual(runs[0], runs[1])
        self.assertNotEqual(runs[0], runs[2])

    def test_crazes_come_and_go_about_as_often_as_planned(self):
        count, groups = 0, 4      # the fixture has goods in four of the six groups
        for seed in range(12):
            m = fixture(fashion_seed=seed)
            self.live(m, 240)
            count += len(m.past_crazes) + len(m.crazes)
            for k in m.past_crazes:
                self.assertLessEqual(k["end"] - k["start"], 66)
                self.assertGreater(k["caught"], 0)
        each = count / 12 / groups / 20      # crazes for each group and year; none can start while one is on
        self.assertTrue(.15 < each < .26, each)

    def test_a_craze_spreads_but_not_to_enemies(self):
        m = fixture()
        m.diplomacy.stance = lambda a, b, n: "war" if "d" in (a, b) else "neutral"
        k = craze("cloves")
        for n in range(8):
            lux.spread(m, k, n)
        self.assertGreater(k["caught"]["b"], .2)
        self.assertEqual(k["caught"]["d"], 0)

    def test_people_tire_and_then_like_it_less_than_before(self):
        m = fixture()
        m.crazes["spices"] = craze("cloves", life=.1)
        old, lux.CRAZE_YEARS = lux.CRAZE_YEARS, 1e9
        try:
            self.live(m, 60)
        finally:
            lux.CRAZE_YEARS = old
        self.assertFalse(m.crazes)
        self.assertGreater(m.past_crazes[0]["end"], 5)
        self.assertGreater(m.bored["cloves"], 0)


class GrowerTests(unittest.TestCase):
    def test_a_boom_is_planted_now_and_harvested_years_later(self):
        m = fixture()
        for r in REALMS:
            m.prices[r, "cloves"] *= 2
        lux.tend(m, None, 1)
        self.assertTrue(m.sown)
        self.assertEqual(m.sown[0][0], 1 + lux.GROW["cloves"])
        self.assertEqual(sum(q for q, _ in m.development.base_raw["a", "cloves"]), 100)
        self.assertLess(m.cash["a", "estates_firms"], 1e9)
        self.assertEqual(sum(m.cash.values()), 8e9)
        m.prices.update({(r, "cloves"): 900. for r in REALMS})
        lux.tend(m, None, 1 + lux.GROW["cloves"])
        self.assertGreater(sum(q for q, _ in m.development.base_raw["a", "cloves"]), 100)

    def test_a_crop_never_grows_past_its_limit(self):
        m = fixture()
        for n in range(1, 700):
            m.prices["a", "cloves"] = 2700.
            lux.tend(m, None, n)
        self.assertLessEqual(sum(q for q, _ in m.development.base_raw["a", "cloves"]), lux.MOST * 100 + 1e-6)

    def test_growers_clear_a_worthless_crop_but_keep_one_that_waits_for_a_ship(self):
        for world, kept in ((900., False), (1800., True)):
            m = fixture()
            m.prices["a", "cloves"], m.world_price["cloves"] = 400., world
            for n in range(1, 40):
                lux.tend(m, None, n)
            self.assertEqual(sum(q for q, _ in m.development.base_raw["a", "cloves"]) == 100, kept)

    def test_a_dear_good_draws_a_new_nation_with_the_right_climate(self):
        m = fixture()
        m.world_price["cloves"] = 1800.
        for n in range(1, lux.COPY_AFTER + 1):
            lux.tend(m, None, n)
        self.assertEqual([row[:2] for row in m.newcomers], [("c", "cloves")])
        for n in range(20, 20 + lux.GROW["cloves"]):
            lux.tend(m, None, n)
        self.assertGreater(m.development.base_raw["c", "cloves"][0][0], 0)
        self.assertTrue(m.network.origins["c", "cloves"])


class SwitchTests(unittest.TestCase):
    def test_couriers_carry_only_precious_goods_and_only_with_the_new_luxuries(self):
        m = fixture()
        self.assertTrue(lux.mailed(m, "pearls"))
        self.assertFalse(lux.mailed(m, "silk"))
        m.config["world_steps"] = ()
        self.assertFalse(lux.mailed(m, "pearls"))

    def test_fashions_need_families(self):
        with self.assertRaises(ValueError):
            lux.open_fashions(SimpleNamespace(config={"warfighting_features": ["fashions"]}))


if __name__ == "__main__":
    unittest.main()
