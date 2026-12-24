import statistics
import unittest
from collections import Counter
from types import SimpleNamespace

import dynasties
import living
import relations
from trade_policy import Diplomacy, cool
from world_1942 import CHARACTER, CULTURE, FAMILIES, HOUSES, OLD_TIES, ROOTS

NATIONS = [b.split("|")[0].strip() for b in FAMILIES.strip().split("\n@")]
NATIONS = [n.lstrip("@") for n in NATIONS]
ALL = ("luck", "dynasties", "relations")


def world(number=7, level="normal", features=ALL, relations_=(), **config):
    ids = {n: f"{i // 3 + 1:02d}{'ABC'[i % 3]}" for i, n in enumerate(NATIONS)}
    rows = [{"a": ids[a], "b": ids[b], "stance": s, "score": q} for a, b, s, q in relations_]
    config = {"warfighting_features": features, "world_number": number, "luck_level": level, "relations": rows, "wars": [], **config}
    m = SimpleNamespace(realms={r: {"name": n} for n, r in ids.items()}, ids=ids, config=config, commodities=["iron", "wheat", "steel"], current_month=1,
                        anchor={"iron": 10., "wheat": 50., "steel": 60.}, network=SimpleNamespace(neighbors={}), recent_suppliers=Counter())
    m.development = SimpleNamespace(base_raw={(r, c): [(100., 0)] for r in m.realms for c in ("iron", "wheat")})
    m.plants = {r: [{"commodity": "steel", "potential_output_tonnes_year": 1200.}] for r in m.realms}
    m.profiles = {r: {"services_value_month": 1e4} for r in m.realms}
    m.diplomacy = Diplomacy(m.realms, m.commodities, config, 240)
    if living.active(m):
        living.open_luck(m)
    if relations.active(m):
        relations.open_relations(m)
    if dynasties.active(m):
        dynasties.open_dynasties(m)
    return m


def go(m, first, last):
    for n in range(first, last + 1):
        m.current_month = n
        living.start_month(m, n)
        relations.start_month(m, n)
        dynasties.start_month(m, None, n)



class LivingTests(unittest.TestCase):
    def setUp(self):
        # The small test map has no cities, so every find enlarges a mine that exists.
        self.kept, living.NEW_ORE = living.NEW_ORE, 0

    def tearDown(self):
        living.NEW_ORE = self.kept

    # ---- the opening tables
    def test_every_nation_has_family_character_culture_and_houses(self):
        self.assertEqual(len(NATIONS), 38)
        for table in (CHARACTER, CULTURE, HOUSES):
            self.assertEqual(set(table), set(NATIONS))
        self.assertTrue(all(len(t) == 6 and all(1 <= q <= 10 for q in t) for t in CHARACTER.values()))
        self.assertTrue(all(x in ROOTS for _, _, roots in CULTURE.values() for x in roots.split()))
        self.assertTrue(all(a in NATIONS and b in NATIONS for a, b in OLD_TIES))

    # ---- luck
    def test_same_number_same_history_and_another_number_another(self):
        def told(number):
            m = world(number)
            go(m, 1, 36)
            return [e["text"] for e in m.luck_news + m.family_news + m.relation_news], dict(m.luck_raw)
        self.assertEqual(told(3), told(3))
        self.assertNotEqual(told(3), told(4))

    def test_off_changes_nothing(self):
        for m in (world(level="off", features=("luck",)), world(features=())):
            go(m, 1, 12)
            r = next(iter(m.realms))
            self.assertEqual((living.raw(m, r, "wheat"), living.works(m, r, "steel"), living.sea(m), living.sickness(m, r)), (1, 1, 1, 1))

    def test_good_and_bad_luck_balance(self):
        got, sea = [], []
        for number in range(6):
            m = world(number, features=("luck",))
            for n in range(1, 121):
                go(m, n, n)
                got += [m.luck_raw[r, "wheat"] for r in m.realms] + [m.luck_works[r, "steel"] for r in m.realms]
                sea.append(m.storms)
        self.assertAlmostEqual(statistics.mean(got), 1, delta=.012)
        self.assertGreater(statistics.pstdev(got), .03)
        self.assertGreater(min(got), .4)
        self.assertAlmostEqual(statistics.mean(sea), 1, delta=.2)

    # ---- families
    def test_the_families_of_1942_are_read_correctly(self):
        m = world()
        named = lambda nation, name: next(p for p in m.people.values() if p["realm"] == m.ids[nation] and p["name"] == name)
        self.assertEqual(named("Varmeya", "Isabela")["parents"][1], named("Varmeya", "Eleanor")["id"])
        self.assertEqual(named("Aravela", "Edward")["spouse"], named("Aravela", "May-Thida")["id"])
        self.assertEqual(dynasties.governs(m, m.ids["Zhaoren"])["name"], "Weitian")
        first = {n: dynasties.heirs(m, m.ids[n])[0]["name"] for n in ("Aravela", "Merekhet", "Tamaruq", "Walim", "Zhaoren", "Nurakai")}
        self.assertEqual(first, {"Aravela": "Arthur", "Merekhet": "Daniel", "Tamaruq": "Nuka", "Walim": "Aliksandar", "Zhaoren": "Zeming", "Nurakai": "Kirana"})
        # Isabela of Varmeya is the last of her line until she has children.
        self.assertEqual([m.realms[r]["name"] for r in m.realms if not dynasties.heirs(m, r)], ["Varmeya"])

    def test_a_son_of_the_ruler_comes_before_a_brother_named_heir(self):
        m = world(level="off", features=("dynasties",))
        r = m.ids["Merekhet"]
        ruler = m.people[m.crown[r]]
        dynasties.person(m, r, "x", "m", 0, name="Son", royal=True, parents=(ruler["id"], ruler["spouse"]))
        m.named_heir[r] = None
        self.assertEqual(dynasties.heirs(m, r)[0]["name"], "Son")

    def test_a_child_ruler_gets_a_regent_and_later_rules(self):
        m = world(features=("dynasties",))
        r = m.ids["Aravela"]
        dynasties.die(m, m.people[m.crown[r]], 1, living.luck(m, "t", 1))
        self.assertEqual(m.people[m.crown[r]]["name"], "Arthur")
        self.assertEqual(dynasties.governs(m, r)["name"], "May-Thida")
        m.people[m.crown[r]]["born"] = 1 - 18 * 12
        dynasties.start_month(m, None, 2)
        self.assertNotIn(r, m.regent)
        self.assertEqual(set(m.character[m.crown[r]]), set(dynasties.TRAITS))

    def test_a_house_takes_an_empty_throne(self):
        m = world(features=("dynasties",))
        r = m.ids["Aravela"]
        for p in dynasties.heirs(m, r):
            p["alive"] = False
        dynasties.die(m, m.people[m.crown[r]], 1, living.luck(m, "t", 1))
        self.assertIn((r, m.dynasty[r]), m.houses)
        self.assertEqual(m.family_news[-1]["what"], "new dynasty")

    def test_marriages_stay_mostly_at_home_and_avoid_enemies(self):
        home = abroad = rulers = 0
        for number in range(3):
            m = world(number, relations_=[(a, b, "trade", 5) for a, b in zip(NATIONS, NATIONS[1:])])
            go(m, 1, 240)
            home += sum(e["what"] in ("wedding", "minor wedding") for e in m.family_news)
            abroad += sum(e["what"] == "royal wedding" for e in m.family_news)
            rulers += sum(e["what"] in ("new ruler", "disputed succession", "new dynasty") for e in m.family_news)
            self.assertTrue(all(m.people[k]["alive"] for k in m.crown.values()))
            self.assertGreater(statistics.mean(len(dynasties.heirs(m, r)) for r in m.realms), 3)
            couples = [(p, m.people[p["spouse"]]) for p in m.people.values() if p["alive"] and p["spouse"]]
            self.assertTrue(all(m.people[q["id"]]["spouse"] == p["id"] and p["sex"] != q["sex"] for p, q in couples))
        self.assertGreater(home, 2 * abroad)
        self.assertGreater(abroad, 5)
        self.assertTrue(24 <= rulers <= 100, rulers)     # a third to nearly all of the 114 thrones in twenty years, about half expected
        m = world(number, relations_=[("Suravena", "Naviraya", "hostile", -9)])
        a, b = (next(p for p in m.people.values() if p["realm"] == m.ids[n] and p["name"] == x) for n, x in (("Suravena", "Leona"), ("Naviraya", "Darius-the-Younger")))
        self.assertEqual(dynasties.weight(m, a, b, 1, True), 0)
        m.houses[m.ids["Suravena"], "Vardesh"]["crown"] = -6
        house = next(p for p in m.people.values() if p["house"] == "Vardesh")
        self.assertEqual(dynasties.weight(m, a, house, 1, True), 0)

    # ---- relationships
    def test_authored_scores_stay_and_other_pairs_start_from_culture(self):
        m = world(level="off", relations_=[("Suravena", "Naviraya", "rival", -6), ("Suravena", "Aravela", "trade", 4)])
        score = lambda a, b: m.diplomacy.score(m.ids[a], m.ids[b], 1)
        self.assertEqual((score("Suravena", "Naviraya"), score("Suravena", "Aravela")), (-6, 4))
        self.assertEqual(m.diplomacy.stance(m.ids["Naviraya"], m.ids["Suravena"], 1), "rival")
        self.assertGreater(score("Aruhanga", "Orunaka"), 0)           # both descend from the wayfinders
        self.assertLess(score("Yaxara", "Maravia"), -1)
        self.assertEqual(score("Yaxara", "Maravia"), score("Maravia", "Yaxara"))

    def test_memory_fades_slowly_and_old_rivalry_stays(self):
        m = world(level="off", features=("relations",), relations_=[("Suravena", "Naviraya", "rival", -6)])
        a, b, c = (m.ids[n] for n in ("Suravena", "Naviraya", "Aravela"))
        before = m.diplomacy.score(a, c, 1)
        m.diplomacy.remember(a, c, "wedding", 1)
        go(m, 1, 2)
        self.assertAlmostEqual(m.diplomacy.score(a, c, 2), before + 2, delta=.1)
        go(m, 3, 181)
        self.assertAlmostEqual(m.diplomacy.score(a, c, 181), before + 1, delta=.4)
        self.assertAlmostEqual(m.diplomacy.score(a, b, 181), -6, delta=.3)
        self.assertEqual(m.diplomacy.stance(a, b, 181), "rival")

    def test_status_follows_the_score_with_a_delay(self):
        m = world(level="off", features=("relations",))
        a, b = m.ids["Suravena"], m.ids["Aravela"]
        i, j = m.place[a], m.place[b]
        def at(q):
            m.diplomacy.points[a, b] = m.diplomacy.points[b, a] = q
            relations.settle(m, 1)
            return m.diplomacy.stance(a, b, 1)
        m.first_root[i, j] = m.first_root[j, i] = 0
        self.assertEqual([at(q) for q in (3, 3.6, 2, 1.4, -3.9, -4.1, -3, -8.2, -7, -6, -2)],
                         ["neutral", "trade", "trade", "neutral", "neutral", "rival", "rival", "hostile", "hostile", "rival", "neutral"])

    def test_war_is_live_and_leaves_bitterness_and_brothers_in_arms(self):
        m = world(level="off", features=("relations",))
        a, b, c = (m.ids[n] for n in ("Suravena", "Naviraya", "Aravela"))
        before = m.diplomacy.score(a, c, 1), m.diplomacy.score(a, b, 1)
        m.config["wars"] += [{"a": x, "b": b, "first_month": 2, "last_month": 25} for x in (a, c)]
        go(m, 1, 2)
        self.assertEqual((m.diplomacy.stance(a, b, 2), m.diplomacy.score(a, b, 2)), ("war", -10))
        self.assertTrue(m.diplomacy.terms(a, b, "iron", 2, {r: {"tariff_rate": .1, "export_duty": 0} for r in m.realms})["blocked"])
        go(m, 3, 27)
        self.assertEqual(m.diplomacy.stance(a, b, 27), "hostile" if m.diplomacy.score(a, b, 27) < -6.5 else "rival")
        self.assertLess(m.diplomacy.score(a, b, 27), before[1] - 5)
        self.assertGreater(m.diplomacy.score(a, c, 27), before[0] + 3)

    def test_slightly_cool_nations_still_lend_and_trade(self):
        m = world(level="off", features=("relations",))
        a, b = m.ids["Suravena"], m.ids["Aravela"]
        m.diplomacy.points[a, b] = -1.5
        self.assertFalse(cool(m.diplomacy, a, b, 1))
        self.assertEqual(m.diplomacy.felt(a, b, 1), -.5)
        m.diplomacy.points[a, b] = 1.5
        self.assertEqual(m.diplomacy.felt(a, b, 1), 1.5)
        m.diplomacy.points[a, b] = -10
        self.assertAlmostEqual(m.diplomacy.felt(a, b, 1), -10)
        m.diplomacy.points[a, b] = -2.5
        self.assertTrue(cool(m.diplomacy, a, b, 1))
        plain = Diplomacy(m.realms, m.commodities, {"relations": [{"a": a, "b": b, "stance": "neutral", "score": -1}]}, 12)
        self.assertTrue(cool(plain, a, b, 1))
        self.assertEqual(plain.felt(a, b, 1), -1)

    def test_a_default_is_remembered_by_lenders_and_noticed_by_all(self):
        m = world(level="off", features=("relations",))
        a, b, c = (m.ids[n] for n in ("Suravena", "Naviraya", "Aravela"))
        before = m.diplomacy.score(a, b, 1), m.diplomacy.score(c, b, 1)
        m.default_since, m.loans = {b: 4}, Counter({("bank:" + a, b, "bond"): 100.})
        go(m, 1, 5)
        self.assertLess(m.diplomacy.score(a, b, 5), before[0] - 2.5)
        self.assertAlmostEqual(m.diplomacy.score(c, b, 5), before[1] - 1, delta=.1)


if __name__ == "__main__":
    unittest.main()
