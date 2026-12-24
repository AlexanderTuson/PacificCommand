import unittest
from collections import Counter, defaultdict
from types import SimpleNamespace

import arms
import currency
import war

BASE = {"warfighting_features": ["war", "uses", "factories", "currency"], "warfighting_reform_stage": 1}


def fixture(level="war", people=10_000_000, **config):
    """Two nations, a and b, at war from month 1 to 12, each with a small peacetime army."""
    realms = {"a": {}, "b": {}}
    m = SimpleNamespace(config={"wars": [{"a": "a", "b": "b", "first_month": 1, "last_month": 12, "intensity": 1, "level": level}],
                                "mobilizations": [], **config}, realms=realms)
    m.anchor = {**{c: row[1] for c, row in arms.GOODS.items()}, "consumer": 300., "motor_vehicles": 900., "refined": 72., "food": 130.}
    m.profiles = {r: {"army": 60_000, "warships": 20, "tax_rate": .17, "services_value_month": 1e7, "merchant_payload": {"bulk": 1000.}} for r in realms}
    m.procurement = SimpleNamespace(recruited=Counter(), commissioned=Counter())
    m.development = SimpleNamespace(data={r: {"population": people, "deaths": 0} for r in realms}, last={})
    m.level = {r: "peace" for r in realms}
    m.called, m.killed, m.hurt, m.recent_arms = Counter(), Counter(), Counter(), Counter()
    m.war_factor, m.war_extra, m.works_before, m.cargo_before, m.cargo_lost = {}, {}, {}, {}, {}
    m.turned, m.turned_into, m.war_bonds, m.printed, m.sunk, m.sinking = (Counter() for _ in range(6))
    m.kit = {(r, c): 6_000. for r in realms for c in war.KIT}
    m.kit_each = {k: .1 for k in m.kit}
    m.fought, m.ready, m.supplied = set(), {r: 1. for r in realms}, {r: 1. for r in realms}
    m.peace_tax, m.burden, m.peace_burden = {r: .17 for r in realms}, {r: .04 for r in realms}, {r: .04 for r in realms}
    m.cash = {(r, k): 0. for r in realms for k in ("crown", "households", "estates_firms", "merchants")}
    m.plants = {"a": [{"id": "shop", "commodity": "consumer", "potential_output_tonnes_year": 1000., "potential_inputs_tonnes_year": {"steel": 100.}},
                      {"id": "guns", "commodity": "artillery", "potential_output_tonnes_year": 100., "potential_inputs_tonnes_year": {"steel": 50.}},
                      {"id": "mill", "commodity": "steel", "potential_output_tonnes_year": 500., "potential_inputs_tonnes_year": {}}], "b": []}

    def transfer(month, name, origin, destination, amount):
        paid = max(0, min(amount, m.cash[origin]))
        m.cash[origin] -= paid
        m.cash[destination] += paid
        return paid
    m.transfer = transfer
    return m


def month(m, short=()):
    goods = {(r, c): {"needs": [0, 0, 100], "use": [0, 0, 40 if c in short else 100], "substituted": [0, 0, 0]} for r in m.realms for c in (*m.anchor, "canned_food")}
    return SimpleNamespace(goods=goods, imports=Counter(), finance=defaultdict(float))


SUMMARY = {r: {"gdp": 1e8} for r in "ab"}


class ScenarioTests(unittest.TestCase):
    world = {"economy": {"nations": [{"name": "Varmeya", "id": "x"}, {"name": "Chavaran", "id": "y"}]}}

    def test_names_become_ids_and_enemies_stop_trading(self):
        config = {"wars": [{"a": "Varmeya", "b": "y", "first_month": 3, "last_month": 9}]}
        war.prepare(self.world, config)
        row = config["wars"][0]
        self.assertEqual((row["a"], row["b"], row["intensity"], row["level"]), ("x", "y", 1, "war"))
        self.assertEqual((config["relations"][0]["stance"], config["relations"][0]["first_month"]), ("war", 3))

    def test_mistakes_in_a_scenario_are_refused(self):
        good = {"a": "x", "b": "y", "first_month": 3, "last_month": 9}
        for wrong in ({"a": "Nowhere"}, {"level": "peace"}, {"intensity": 3}, {"last_month": 2}):
            with self.assertRaises(ValueError):
                war.prepare(self.world, {"wars": [{**good, **wrong}]})

    def test_the_higher_level_counts(self):
        m = fixture()
        m.config["mobilizations"] = [{"realm": "a", "first_month": 1, "last_month": 24, "level": "mobilized"}]
        self.assertEqual([war.level(m, "a", n) for n in (1, 13, 25)], ["war", "mobilized", "peace"])
        self.assertEqual(war.level(m, "b", 13), "peace")


class ArmyTests(unittest.TestCase):
    def grow(self, m, months):
        for _ in range(months):
            m.level["a"] = "war"
            war.call_up(m, "a", 1)

    def test_no_more_men_than_rifles(self):
        m = fixture()
        self.grow(m, 30)
        limit = 6_000 / (.1 * war.THIN["small_arms"]) * war.CAMP
        self.assertAlmostEqual(war.men(m, "a"), limit, 0)
        self.assertLess(limit, war.target(m, "a"))

    def test_with_rifles_the_army_reaches_its_share_of_the_people_gradually(self):
        m = fixture()
        m.kit["a", "small_arms"] = 1e6
        self.grow(m, 1)
        self.assertAlmostEqual(m.called["a"], war.CALL_UP * 10_000_000)
        self.grow(m, 30)
        self.assertAlmostEqual(war.men(m, "a"), war.MEN["war"] * 10_000_000)

    def test_soldiers_leave_work_and_go_home_in_peace(self):
        m = fixture(**BASE)
        self.assertEqual(war.factory_hands(m, "a"), 1)
        m.called["a"] = 400_000
        busy = war.factory_hands(m, "a")
        self.assertLess(busy, 1)
        for _ in range(120):
            war.call_up(m, "a", 1)
        self.assertEqual(m.called["a"], 0)
        self.assertEqual(war.factory_hands(m, "a"), 1)

    def test_hungry_nations_call_up_fewer(self):
        m = fixture(**BASE)
        m.level["a"], m.kit["a", "small_arms"] = "war", 1e6
        m.development.last["a"] = {"food_gap": .30}
        war.call_up(m, "a", 1)
        self.assertLess(m.called["a"], war.CALL_UP * 10_000_000)

    def test_rifles_are_ordered_for_the_army_that_is_coming(self):
        m = fixture()
        war.plan_orders(m, "a", 1)
        self.assertNotIn(("a", "small_arms"), m.war_extra)     # a nation at peace keeps its ordinary orders
        m.level["a"] = "war"
        m.fought.add("a")
        war.plan_orders(m, "a", 1)
        replaced = m.kit["a", "small_arms"] * (1 / arms.LIFE + war.LOST["small_arms"])
        self.assertGreater(war.order(m, "a", "small_arms", 0), 1.5 * replaced)

    def test_total_war_burns_more_shells(self):
        used = {}
        for level in ("war", "total"):
            m = fixture(level)
            m.level["a"] = level
            m.fought.add("a")
            war.plan_orders(m, "a", 1)
            used[level] = m.war_extra["a", "ammunition"]
        self.assertAlmostEqual(used["total"] / used["war"], war.FIGHT["total"])


class FightingTests(unittest.TestCase):
    def fight(self, short=(), n=1):
        m = fixture()
        m.fought = {"a", "b"}
        m.called.update(a=100_000, b=100_000)
        war.close_month(m, month(m, short), n, SUMMARY)
        return m

    def test_battle_costs_men_ships_and_equipment(self):
        m = self.fight()
        self.assertGreater(m.killed["a"], 0)
        self.assertEqual(m.development.data["a"]["population"], 10_000_000 - round(m.killed["a"]))
        self.assertAlmostEqual(m.called["a"], 100_000 - m.killed["a"] - m.hurt["a"])
        self.assertLess(m.profiles["a"]["merchant_payload"]["bulk"], 1000)
        self.assertLess(m.kit["a", "tanks"], 6_000 + 100 - 6_000 * war.LOST["tanks"])

    def test_nothing_is_lost_on_a_quiet_front(self):
        m = self.fight(n=13)
        self.assertEqual((m.killed["a"], m.sunk["a"], m.profiles["a"]["merchant_payload"]["bulk"]), (0, 0, 1000))

    def test_an_army_without_shells_is_weaker(self):
        self.assertLess(war.strength(self.fight(("ammunition",)), "a"), .7 * war.strength(self.fight(), "a"))


class FactoryTests(unittest.TestCase):
    def test_works_are_turned_over_and_back(self):
        m = fixture()
        shop, guns, mill = m.plants["a"]
        m.cash["a", "crown"], m.level["a"] = 1e6, "war"
        m.war_factor["a", "artillery"], m.war_extra["a", "artillery"] = 0, 50
        for _ in range(40):
            war.turn_over(m, None, "a")
        self.assertLess(shop["potential_output_tonnes_year"], 1000)
        self.assertGreaterEqual(shop["potential_output_tonnes_year"], 1000 * (1 - war.TURNED["consumer"]) - 1e-6)
        self.assertEqual(mill["potential_output_tonnes_year"], 500)      # steel is needed too
        lost = (1000 - shop["potential_output_tonnes_year"]) * m.anchor["consumer"]
        self.assertAlmostEqual((guns["potential_output_tonnes_year"] - 100) * m.anchor["artillery"], lost, 3)
        self.assertAlmostEqual(m.cash["a", "estates_firms"], war.RETOOL_COST * lost, 3)
        for _ in range(60):
            war.turn_back(m, "a")
        self.assertAlmostEqual(shop["potential_output_tonnes_year"], 1000, 3)
        self.assertAlmostEqual(guns["potential_output_tonnes_year"], 100, 3)

    def test_a_crown_without_money_cannot_retool(self):
        m = fixture()
        m.war_factor["a", "artillery"], m.war_extra["a", "artillery"] = 0, 50
        war.turn_over(m, None, "a")
        self.assertEqual(m.plants["a"][0]["potential_output_tonnes_year"], 1000)


class MoneyTests(unittest.TestCase):
    def test_taxes_follow_the_cost_of_the_war_and_come_back(self):
        m = fixture()
        m.level["a"] = "war"
        for burden, extra in ((.04, 0), (.10, war.TAXED * .06), (.60, war.TAX["war"])):
            m.burden["a"] = burden
            for _ in range(20):
                war.set_taxes(m, "a")
            self.assertAlmostEqual(m.profiles["a"]["tax_rate"], .17 + extra)
        m.level["a"] = "peace"
        for _ in range(20):
            war.set_taxes(m, "a")
        self.assertAlmostEqual(m.profiles["a"]["tax_rate"], .17)

    def finance(self, savings, level="war"):
        m = fixture(**BASE)
        m.level["a"], m.cash["a", "households"] = level, savings
        m.home_money = {"a": 1e8 + savings, "b": 1e8}
        import warfighting_reform
        old, warfighting_reform.outlay_reserve = warfighting_reform.outlay_reserve, lambda *_: 5e6
        try:
            before, ledger = sum(m.cash.values()), month(m)
            war.finance(m, ledger, "a")
        finally:
            warfighting_reform.outlay_reserve = old
        return m, sum(m.cash.values()) - before, ledger

    def test_bonds_come_before_printing(self):
        m, new, _ = self.finance(1e9)
        self.assertAlmostEqual(m.war_bonds["a"], 5e6)
        self.assertEqual((new, m.printed["a"]), (0, 0))

    def test_only_printed_money_is_new_and_it_raises_prices(self):
        m, new, ledger = self.finance(0)
        self.assertAlmostEqual(new, m.printed["a"])
        self.assertAlmostEqual(ledger.finance["a", "war_money_printed_received"], new)
        self.assertGreater(new, 0)
        self.assertGreater(war.price_level(m, "a"), 1)
        self.assertEqual(war.price_level(m, "b"), 1)

    def test_nothing_is_borrowed_in_peace(self):
        m, new, _ = self.finance(1e9, "peace")
        self.assertEqual((new, m.war_bonds["a"], m.printed["a"]), (0, 0, 0))


class SwitchTests(unittest.TestCase):
    def test_everything_is_neutral_when_the_feature_is_off(self):
        m = SimpleNamespace(config={})
        self.assertEqual((war.away(m, "a"), war.fed(m, "a"), war.pay(m, "a"), war.price_level(m, "a"), war.weaker_money(m, "a"), war.first(m, "a")),
                         (0, 1, 0, 1, 0, False))

    def test_it_needs_the_arms_works(self):
        with self.assertRaises(ValueError):
            war.open_war(SimpleNamespace(config={}))


if __name__ == "__main__":
    unittest.main()
