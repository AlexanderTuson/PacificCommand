"""Rulers who choose, in the tiny world of four nations from test_levers.py."""
import unittest
from collections import Counter
from types import SimpleNamespace

import dynasties
import levers
import rulers
import test_levers
from world_1942 import CHARACTER, TRAITS

PLAIN = dict.fromkeys(TRAITS, 5.5)


def world(scores=(), traits=None, **config):
    m = test_levers.world(scores, features=test_levers.FEATURES + ("luck", "dynasties", "rulers"), world_number=5, luck_level="off", **config)
    dynasties.open_dynasties(m)
    for r in m.realms:
        m.character[dynasties.governs(m, r)["id"]] = {**PLAIN, **(traits or {}).get(m.realms[r]["name"], {})}
    for d in m.development.data.values():
        d.update(education=.65, health=.65, housing=.65)
    m.development.revenue = Counter({r: 7e6 for r in m.realms})         # .43 months of tax in the treasury, as usual
    m.campaign.import_history = Counter({r: 1e6 for r in m.realms})
    m.ready, m.supplied, m.called = (dict.fromkeys(m.realms, 1.) for _ in range(3))
    m.called = Counter()
    m.demand = {k: 0. for k in m.demand}
    rulers.open_rulers(m)
    m.leans = {r: set() for r in m.realms}
    return m


def view(m, r="b"):
    return rulers.look(m, r, rulers.survey(m), m.current_month)


def found(m, r="b"):
    return {(o[0], o[1], o[2]): o[4] for o in rulers.options(m, view(m, r))}


def insult(m, a, b, lever="tariff", good=None):
    act = levers.pull(m, a, lever, b, good)
    assert "refused" not in act, act
    return act


class Looking(unittest.TestCase):
    def test_every_nation_has_habits_that_exist(self):
        self.assertEqual(set(rulers.LEANS), set(CHARACTER))
        for row in rulers.LEANS.values():
            self.assertLessEqual({x.strip() for x in row.split(",")}, set(levers.LEVERS) | {"nothing"})
        self.assertLessEqual(rulers.MAJOR | rulers.AGAINST | rulers.SPENDS, set(levers.LEVERS))

    def test_it_needs_families_and_levers(self):
        with self.assertRaises(ValueError):
            rulers.open_rulers(SimpleNamespace(config={"warfighting_features": ("rulers",)}))

    def test_a_content_nation_has_nothing_urgent(self):
        m = world()
        self.assertTrue(all(q < rulers.URGENT for q in found(m).values()))

    def test_hunger_points_to_food(self):
        m = world()
        m.development.last["b"] = {"food_gap": .06}
        q = found(m)
        self.assertGreater(q["food subsidy", None, None], rulers.URGENT)
        self.assertIn(("ration", None, "food"), q)

    def test_an_empty_treasury_points_to_money(self):
        m = world()
        self.assertNotIn(("taxes", None, None), found(m))
        m.cash["b", "crown"] = .5e6
        self.assertIn(("taxes", None, None), found(m))
        self.assertIn(("levy", None, None), found(m))

    def test_a_little_missing_fuel_is_no_emergency(self):
        m = world()
        m.last_need, m.last_short = Counter({("b", "coal"): 1000, ("b", "gas"): 10}), Counter({("b", "gas"): 8})
        self.assertNotIn(("ration", None, "fuel"), found(m))
        m.last_short["b", "coal"] = 200
        self.assertIn(("ration", None, "fuel"), found(m))


class Quarrels(unittest.TestCase):
    def test_temper_decides_how_an_insult_is_taken(self):
        heat = []
        for temper in (1, 10):
            m = world([("Suravena", "Ner", -2)], {"Ner": {"temper": temper}})
            insult(m, "a", "b")
            heat.append(rulers.anger(m, view(m), "a"))
        self.assertGreater(heat[1], 2 * heat[0])

    def test_quarrels_climb_one_step_at_a_time_and_an_even_answer_settles_them(self):
        m = world([("Suravena", "Ner", -2)], {"Ner": {"temper": 7}})
        insult(m, "a", "b")
        steps = {k[0] for k in found(m) if k[1] == "a"} & rulers.AGAINST
        self.assertEqual(steps, {"tariff"})
        self.assertTrue(rulers.act_on(m, "b", "tariff", "a", None, .1, "", m.current_month))
        m.current_month += 13
        self.assertFalse({k[0] for k in found(m) if k[1] == "a"} & rulers.AGAINST)
        insult(m, "a", "b", "ban good", "steel")
        self.assertIn("ban good", {k[0] for k in found(m) if k[1] == "a"})

    def test_friends_do_not_start_quarrels(self):
        m = world([("Suravena", "Ner", 6)], {"Ner": {"temper": 10}})
        self.assertFalse({k[0] for k in found(m)} & (rulers.AGAINST - {"toll"}))

    def test_a_quarrel_that_has_cooled_is_ended(self):
        m = world([("Suravena", "Ner", 0)])
        self.assertTrue(rulers.act_on(m, "b", "tariff", "a", None, .1, "", 20))
        act = m.acts[-1]
        m.current_month = 33
        rulers.review(m, view(m))
        self.assertTrue(act["done"])

    def test_an_act_that_hurts_is_dropped_after_two_seasons_but_later_by_the_proud(self):
        for temper, seasons in ((4, rulers.STRIKES), (9, rulers.PROUD)):
            m = world([("Suravena", "Ner", -6)], {"Ner": {"temper": temper}})
            rulers.act_on(m, "b", "tariff", "a", None, .1, "", 20)
            m.campaign.earnings_history["b"] *= .7
            for k in range(1, seasons + 1):
                self.assertFalse(m.acts[-1]["done"])
                m.current_month = 20 + 3 * k
                rulers.review(m, view(m))
            self.assertTrue(m.acts[-1]["done"], temper)


class Healing(unittest.TestCase):
    def test_everyday_quarrels_never_add_up_to_hatred(self):
        import relations
        m = world([("Suravena", "Ner", -5)])
        for _ in range(12):
            m.diplomacy.remember("a", "b", "tariff", 20)
        q = relations.remembered(m, 20)
        self.assertAlmostEqual(q[m.place["a"], m.place["b"]], -relations.MOST_PETTY)
        for _ in range(3):
            m.diplomacy.remember("a", "b", "trade ban", 20)
        self.assertAlmostEqual(relations.remembered(m, 20)[m.place["a"], m.place["b"]], -relations.MOST_PETTY - 4)

    def test_a_settlement_ends_everything_both_sides_did(self):
        m = world([("Suravena", "Ner", -5)], modern_settings={"rulers_PEACEMAKING": 1})
        rulers.act_on(m, "b", "tariff", "a", None, .1, "", 20)
        rulers.act_on(m, "a", "tariff", "b", None, .1, "", 20)
        rulers.make_up(m, view(m))
        self.assertTrue(all(a["done"] for a in m.acts))
        self.assertEqual([e["what"] for e in m.lever_news[-1:]], ["settlement"])
        self.assertFalse({k[0] for k in found(m) if k[1] == "a"} & rulers.AGAINST)

    def test_two_crowns_do_not_settle_twice_in_three_years(self):
        m = world([("Suravena", "Ner", -9)], modern_settings={"rulers_PEACEMAKING": 1})
        for month, told in ((20, 1), (23, 1), (20 + rulers.SETTLED, 2)):
            m.current_month = month
            rulers.make_up(m, view(m))
            self.assertEqual(sum(e["what"] == "settlement" and {e["nation"], e["target"]} == {"a", "b"} for e in m.lever_news), told, month)

    def test_an_incident_can_start_a_quarrel_between_nations_that_had_none(self):
        m = world([("Suravena", "Ner", 0)], {"Ner": {"temper": 9}})
        self.assertFalse({k[0] for k in found(m)} & {"tariff"})
        m.diplomacy.remember("a", "b", "incident", 18)
        self.assertIn(("tariff", "a", None), found(m))


class Ministers(unittest.TestCase):
    def ask(self, m, *o, r="b"):
        return rulers.ministers(m, view(m, r), (*o, 1, 1, "")[:6])

    def test_never_against_a_nation_that_feeds_or_fuels_it(self):
        m = world([("Suravena", "Ner", -6)])
        m.demand["b", "oil"] = 40.
        for lever in ("tariff", "trade ban"):
            self.assertIn("food or fuel", self.ask(m, lever, "a", None))
        m.recent_suppliers["b", "oil", "a"] = 0
        for c in levers.GROUPS["food"] + levers.GROUPS["fuel"]:
            m.recent_suppliers["b", c, "a"] = 0
        self.assertNotIn("food or fuel", self.ask(m, "tariff", "a", None) or "")

    def test_no_food_ban_on_the_hungry(self):
        m = world([("Suravena", "Ner", -6)])
        m.demand["b", "oil"] = m.demand["a", "oil"] = 1e6
        m.development.last["a"] = {"food_gap": .05}
        self.assertIn("hungry", self.ask(m, "ban good", "a", "wheat"))

    def test_no_act_that_costs_too_much_trade(self):
        m = world([("Suravena", "Ner", -6)])
        m.demand["b", "oil"] = m.demand["a", "oil"] = 1e6
        self.assertIn("too much trade", self.ask(m, "ban good", "a", "tanks"))
        self.assertIsNone(self.ask(m, "ban good", "a", "coal"))

    def test_no_new_spending_near_a_default(self):
        m = world()
        self.assertIsNone(self.ask(m, "build", None, "steel"))
        m.debt["b"] = 1e9
        self.assertIn("default", self.ask(m, "build", None, "steel"))


class Choosing(unittest.TestCase):
    def play(self, m, first, last):
        for n in range(first, last + 1):
            m.current_month = n
            rulers.start_month(m, n)
        return [(a["realm"], a["lever"], a["target"], a["good"], a["began"]) for a in m.acts]

    def tense(self, **more):
        return world([("Suravena", "Ner", -7), ("Isandlmarke", "Varmeya", 5)], {"Ner": {"temper": 9, "ambition": 9}}, **more)

    def test_the_same_world_makes_the_same_choices(self):
        self.assertEqual(self.play(self.tense(), 13, 60), self.play(self.tense(), 13, 60))
        self.assertTrue(self.play(self.tense(), 13, 60))

    def test_speed_limits(self):
        m = self.tense()
        acts = self.play(m, 13, 72)
        for r in m.realms:
            big = sorted(n for q, lever, _, _, n in acts if q == r and lever in rulers.MAJOR)
            self.assertTrue(all(b - a >= rulers.MAJOR_EVERY for a, b in zip(big, big[1:])))
            self.assertLessEqual(max(Counter(n for q, _, _, _, n in acts if q == r).values(), default=0), rulers.SMALL_ACTS + 1)

    def test_a_human_seat_is_left_alone(self):
        self.assertFalse([a for a in self.play(self.tense(seat=["Ner"]), 13, 72) if a[0] == "b"])

    def test_nothing_happens_before_trade_has_started_or_at_war(self):
        self.assertFalse(self.play(self.tense(), 1, rulers.FIRST - 1))
        m = self.tense()
        m.level = dict.fromkeys(m.level, "war")
        self.assertFalse(self.play(m, 13, 40))

    def test_caution_keeps_a_ruler_quiet(self):
        count = []
        for caution in (1, 10):
            m = world(traits=dict.fromkeys(test_levers.NATIONS, {"caution": caution}))
            count.append(len(self.play(m, 13, 100)))
        self.assertGreater(count[0], count[1])

    def test_a_refused_lever_leaves_no_trace(self):
        m = world()
        self.assertFalse(rulers.act_on(m, "b", "treaty", "a", None, .3, "", 20))
        self.assertEqual(m.lever_news, [])


class Changing(unittest.TestCase):
    def test_a_tax_moves_in_steps_and_goes_back(self):
        m = world()
        rulers.act_on(m, "b", "taxes", None, None, .01, "", 20)
        m.current_month = 27
        rulers.act_on(m, "b", "taxes", None, None, .02, "", 27)
        self.assertEqual(len(m.acts), 1)
        self.assertAlmostEqual(levers.tax(m, "b"), .02)
        for n in (40, 53):
            m.current_month = n
            rulers.review(m, view(m))
        self.assertAlmostEqual(levers.tax(m, "b"), 0)

    def test_only_a_higher_toll_is_an_insult(self):
        m = world()
        m.passing["passage-1", "a", "d"] = 1000
        act = insult(m, "b", None, "toll", "Vinh Talo")
        before = test_levers.felt(m, "a", "b")
        levers.change(m, act, .1)
        self.assertEqual(test_levers.felt(m, "a", "b"), before)
        levers.change(m, act, .5)
        self.assertLess(test_levers.felt(m, "a", "b"), before)


if __name__ == "__main__":
    unittest.main()
