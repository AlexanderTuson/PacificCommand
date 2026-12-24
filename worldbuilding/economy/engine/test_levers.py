"""Every lever alone, in a tiny world of four nations, without running the economy."""
import unittest
from collections import Counter
from types import SimpleNamespace

import arms
import banks
import currency
import free_market
import insurance
import levers
import market_response
import relations
import war
import warfighting_reform as reform
from trade_policy import Diplomacy

FEATURES = ("currency", "prices", "sellers", "families", "factories", "investors", "war", "lenders", "defaults", "insurance", "war_risks", "pacts", "relations", "levers")
NATIONS = {"Suravena": "a", "Ner": "b", "Isandlmarke": "c", "Varmeya": "d"}
GOODS = {"wheat": 50., "rice": 60., "fish": 80., "livestock": 90., "food": 70., "coal": 10., "oil": 20., "refined": 40., "gas": 15., "steel": 60., "machinery": 300.,
         "small_arms": 700., "tanks": 900.}
RECIPES = {"steel": {"coal": 1.}, "machinery": {"steel": .8}, "small_arms": {"steel": .3}, "tanks": {"steel": .9}}


def new_month():
    return SimpleNamespace(finance=Counter(), external=Counter(), imports=Counter(), exports=Counter(), production=Counter(), procurement_used=Counter(), arsenal_release=Counter(),
                           procurement_orders=Counter(), goods={}, substitution_source=Counter(), military_finance={})


def world(scores=(), features=FEATURES, **config):
    rows = [{"a": NATIONS[a], "b": NATIONS[b], "stance": "neutral", "score": q} for a, b, q in scores]
    config = {"warfighting_features": features, "relations": rows, "wars": [], "mobilizations": [], **config}
    ids = list(NATIONS.values())
    gate = {"id": "passage-1", "name": "Vinh Talo approach", "realm": "b", "point": [0, 0], "monthly_tonnes": 1e6}
    net = SimpleNamespace(gates={"passage-1": gate}, cities={r: [({"name": r}, (x, 0))] for r, x in zip(ids, (900, 10, 950, 990))}, unwrap=lambda a, b: b, km=1,
                          neighbors={"a": {"c"}, "c": {"a"}}, port_ids={"a": ["pa"], "b": ["pb"], "c": [], "d": ["pd"]}, ports={})
    m = SimpleNamespace(realms={r: {"name": n} for n, r in NATIONS.items()}, config=config, commodities=list(GOODS), anchor=dict(GOODS), network=net, current_month=20,
                        catalog={c: {"name": c, "inputs_tonnes_per_output_tonne": RECIPES.get(c)} for c in GOODS}, floating=True, war=True, react=True)
    m.kind = {c: "food" if c in levers.FOODS else "fuel" if c in levers.GROUPS["fuel"] else "goods" for c in GOODS}
    m.cash = Counter({(r, k): q for r in ids for k, q in (("fx", 9e6), ("households", 4e6), ("estates_firms", 6e6), ("crown", 3e6), ("merchants", 1e6))})
    m.rate, m.home_money = {r: 1. for r in ids}, {}
    m.home_money = {r: currency.home_total(m, r) for r in ids}
    m.transfer = lambda month, category, a, b, q: currency.exchange(m, month, category, a, b, q)
    m.profiles = {r: {"services_value_month": 2e6, "population": 1e6, "tax_rate": .15, "opening_fx": 1e6, "army": 1000, "warships": 0, "tariff_rate": .05, "export_duty": .02} for r in ids}
    m.demand = {(r, c): 1000. for r in ids for c in GOODS}
    m.needs = lambda r, c, n: (900., 50., 50.)
    m.working_inputs = lambda key: 0
    m.recent_inputs, m.recent_suppliers = Counter(), Counter({(b, c, s): 100 for b in ids for s in ids if b != s for c in GOODS})
    m.prices = {(r, c): q for r in ids for c, q in GOODS.items()}
    m.stocks, m.arsenal, m.equipment = Counter({(r, c): 5000. for r in ids for c in GOODS}), Counter({(r, "small_arms"): 4000. for r in ids}), Counter()
    m.raw, m.owners, m.pay, m.living_cost, m.wage = {}, Counter(), {}, {r: 1. for r in ids}, {r: 1. for r in ids}
    m.plants = {r: [{"id": "p" + r, "commodity": "steel", "potential_output_tonnes_year": 1000., "potential_inputs_tonnes_year": {"coal": 1000.}, "city": "x"}] for r in ids}
    m.development = SimpleNamespace(last={r: {} for r in ids}, revenue=Counter({r: 1e6 for r in ids}), projects={r: [] for r in ids}, new_id=0,
                                    data={r: {"potential_hectares": 10, "cultivated_hectares": 5} for r in ids})
    m.campaign = SimpleNamespace(import_history=Counter({r: 1e5 for r in ids}), earnings_history=Counter({r: 1e6 for r in ids}))
    m.procurement = SimpleNamespace(yards={"a": [(2, "x", "y")], "b": [], "c": [], "d": []}, recruited=Counter(), commissioned=Counter())
    m.peace_tax, m.level, m.killed, m.war_bonds, m.fought = {r: .15 for r in ids}, {r: "peace" for r in ids}, Counter(), Counter(), set()
    m.burden, m.peace_burden = {}, {}
    m.centers, m.loans, m.loan_rate, m.deposits, m.late, m.arrears, m.bank_year, m.debt = {"a": 10, "d": 5}, Counter(), {}, Counter({("b", "a"): 1e5}), Counter(), Counter(), Counter(), Counter()
    m.default_since, m.deal_month, m.debt_events, m.deals, m.bank_failed = {}, {}, [], {}, {}
    m.insurers = {"a": 80, "d": 20}
    m.insurer_failed, m.sea_news = {}, (20, [{}, {}], 1)
    m.pacts, m.lanes, m.quays, m.options = {"c": {"b": ()}}, set(), set(), SimpleNamespace(cache_clear=lambda: None)
    m.trade_balance = Counter()
    m.diplomacy = Diplomacy(m.realms, GOODS, config, 240)
    relations.open_relations(m)
    m.diplomacy.points = {**{(x, y): 0 for x in ids for y in ids if x != y}, **{k: q for a, b, q in scores for k in ((NATIONS[a], NATIONS[b]), (NATIONS[b], NATIONS[a]))}}
    levers.open_levers(m)
    m.usual_exports.update({(r, c): 200. for r in ids for c in GOODS})
    m.lever_month = new_month()
    m.kept_promise = {}
    return m


def terms(m, seller, buyer, c):
    return m.diplomacy.terms(seller, buyer, c, m.current_month, m.profiles)


def felt(m, a, b):
    return sum(act[1] for act in m.memory.get(tuple(sorted((a, b))), ()))


class Levers(unittest.TestCase):
    def do(self, m, *a, **k):
        act = levers.pull(m, *a, **k)
        self.assertNotIn("refused", act, act)
        return act

    def refused(self, m, *a, **k):
        self.assertIn("refused", levers.pull(m, *a, **k))

    # ---- the table
    def test_every_lever_has_words_and_sense(self):
        self.assertEqual(set(levers.LEVERS), set(levers.SAYS))
        for name, (needs, low, high, usual, months, people, great) in levers.LEVERS.items():
            self.assertTrue(low <= usual <= high and months >= 0, name)
        for table in (levers.CHECKS, levers.DOES, levers.ENDS):
            self.assertLessEqual(set(table), set(levers.LEVERS))

    def test_nothing_pulled_changes_nothing(self):
        m = world()
        self.assertEqual((levers.tax(m, "a"), levers.forces(m, "a"), levers.eager(m, "a", "steel"), levers.subsidy(m, "a", "steel"), levers.interest_pull(m, "a")), (0, 1, 0, 0, 0))
        self.assertEqual((levers.shop_price(m, "a", "rice"), levers.allowed(m, "a", "rice"), levers.obeyed(m, "a"), levers.at_work(m, "a"), levers.dearer_cover(m, "a")), (1, 1, 1, 1, 1))
        plain = Diplomacy.terms(m.diplomacy, "a", "b", "steel", 20, m.profiles)
        self.assertEqual(terms(m, "a", "b", "steel"), plain)

    # ---- trade
    def test_tariff_on_one_nation(self):
        m = world()
        before = terms(m, "b", "a", "steel")["tariff"]
        self.do(m, "a", "tariff", target="b")
        self.assertAlmostEqual(terms(m, "b", "a", "steel")["tariff"], before + .10)
        self.assertAlmostEqual(terms(m, "d", "a", "steel")["tariff"], before)
        self.assertLess(felt(m, "a", "b"), 0)

    def test_export_tax_reaches_the_price(self):
        m = world()
        self.do(m, "a", "export tax", good="oil")
        row = terms(m, "a", "b", "oil")
        self.assertAlmostEqual(row["export_duty"], .12)
        self.assertGreater(row["surcharge"], 1)
        self.assertNotIn("surcharge", terms(m, "a", "b", "coal"))

    def test_bans(self):
        m = world()
        self.do(m, "a", "ban good", target="b", good="food")
        self.assertTrue(terms(m, "a", "b", "rice")["blocked"])
        self.assertFalse(terms(m, "b", "a", "rice")["blocked"] or terms(m, "a", "b", "oil")["blocked"] or terms(m, "a", "d", "rice")["blocked"])
        act = self.do(m, "b", "trade ban", target="d")
        self.assertTrue(terms(m, "d", "b", "oil")["blocked"] and terms(m, "b", "d", "oil")["blocked"] and levers.shut(m, "d", "b"))
        self.assertFalse(banks.willing(m, "b", "d", 20))
        levers.stop(m, act)
        self.assertFalse(terms(m, "d", "b", "oil")["blocked"])

    def test_friends_of_the_victim_mind(self):
        m = world(scores=[("Varmeya", "Ner", 7)])
        self.do(m, "a", "trade ban", target="b")
        self.assertAlmostEqual(felt(m, "a", "b"), -4)
        self.assertAlmostEqual(felt(m, "a", "d"), -4 * levers.HURT_FRIEND)
        self.assertEqual(felt(m, "a", "c"), 0)

    def test_limits_and_producers(self):
        m = world()
        self.do(m, "a", "export limit", good="oil", size=.5)
        self.do(m, "b", "producers", target=["d"], good="coal")
        offer = {("a", "oil"): 900., ("b", "coal"): 900., ("d", "coal"): 100., ("a", "coal"): 900.}
        levers.trim(m, offer)
        self.assertEqual(offer, {("a", "oil"): 100., ("b", "coal"): 160., ("d", "coal"): 100., ("a", "coal"): 900.})
        self.refused(m, "a", "producers", target=["b"], good="tanks nobody makes")

    def test_quota_can_be_saved_for_a_larger_cargo(self):
        m = world()
        self.do(m, "a", "export limit", good="oil", size=.5)
        month = new_month()
        levers.count_quotas(m, month)                             # nothing was shipped
        self.assertAlmostEqual(m.quota_left["a", "oil"], 200)
        for _ in range(9):
            levers.count_quotas(m, month)
        self.assertAlmostEqual(m.quota_left["a", "oil"], levers.CARRY * 100)
        month.exports["a", "oil"] = 300
        levers.count_quotas(m, month)
        self.assertAlmostEqual(m.quota_left["a", "oil"], 100)

    def test_early_limits_look_at_what_can_be_spared(self):
        m = world()
        m.usual_surplus["a", "oil"] = 600.
        self.assertEqual(levers.normal_exports(m, "a", "oil"), 200)
        m.current_month = 4
        self.assertEqual(levers.normal_exports(m, "a", "oil"), 600)
        self.do(m, "a", "export limit", good="oil", size=.5)
        self.assertEqual(m.rules["limit"], {("a", "oil"): 300})
        m.plants["a"][0]["potential_output_tonnes_year"] = 1e6
        self.refused(m, "a", "export limit", good="steel")        # it can make far more than it sells yet
        month = new_month()
        month.production["a", "oil"], m.last_need = 4000, Counter({("a", "oil"): 1000})
        levers.close_month(m, month, 4)
        self.assertGreater(m.rules["limit"]["a", "oil"], 300)
        self.assertEqual(m.usual_exports["a", "oil"], 200)        # a limited seller's sales are no guide

    def test_treaty_needs_warmth_and_breaking_it_costs_trust(self):
        self.refused(world(), "a", "treaty", target="b")
        m = world(scores=[("Suravena", "Ner", 4)])
        before = terms(m, "a", "b", "steel")
        act = self.do(m, "a", "treaty", target="b")
        now = terms(m, "a", "b", "steel")
        self.assertAlmostEqual(now["tariff"], before["tariff"] / 2)
        self.assertLess(now["bias"], before["bias"])
        self.refused(m, "b", "treaty", target="a")
        levers.stop(m, act)
        self.assertLess(felt(m, "a", "b"), -2)
        self.assertGreater(m.stain[m.place["a"]], 0)

    def test_treaty_that_runs_out_is_not_broken(self):
        m = world(scores=[("Suravena", "Ner", 4)])
        act = self.do(m, "a", "treaty", target="b", months=2)
        m.current_month = act["ends"]
        levers.start_month(m, new_month(), m.current_month)
        self.assertTrue(act["done"])
        self.assertGreater(felt(m, "a", "b"), 0)

    def test_preferred_supplier(self):
        m = world()
        before = terms(m, "b", "a", "steel")["bias"]
        self.do(m, "a", "preferred supplier", target="b", good="steel")
        self.assertAlmostEqual(terms(m, "b", "a", "steel")["bias"], before - .12)
        self.assertAlmostEqual(terms(m, "b", "a", "oil")["bias"], before)

    def test_reserve_fills_in_calm_and_opens_in_need(self):
        m = world()
        self.do(m, "a", "reserve", good="rice", size=2)
        month = new_month()
        stock = m.stocks["a", "rice"]
        levers.fill_reserves(m, month, 20)
        held = m.crown_stock["a", "rice"]
        self.assertGreater(held, 0)
        self.assertAlmostEqual(stock - m.stocks["a", "rice"], held)
        self.assertAlmostEqual(month.procurement_used["a", "rice"], held)
        m.last_need, m.last_short = {("a", "rice"): 1000}, {("a", "rice"): 400}
        month = new_month()
        levers.open_reserves(m, month, 21)
        self.assertLess(m.crown_stock["a", "rice"], held)
        self.assertAlmostEqual(month.arsenal_release["a", "rice"], held - m.crown_stock["a", "rice"])

    # ---- the treasury
    def test_taxes_move_slowly_and_come_back(self):
        m = world()
        act = self.do(m, "a", "taxes", size=.03)
        for _ in range(6):
            war.set_taxes(m, "a")
        self.assertAlmostEqual(m.profiles["a"]["tax_rate"], .18)
        self.assertLess(levers.people_aim(m, "a"), levers.people_aim(m, "b"))
        levers.stop(m, act)
        for _ in range(6):
            war.set_taxes(m, "a")
        self.assertAlmostEqual(m.profiles["a"]["tax_rate"], .15)

    def test_levy_lands_and_bonds_bring_money(self):
        for lever in ("levy", "sell lands", "borrow at home"):
            m = world()
            before, total = m.cash["a", "crown"], currency.home_total(m, "a")
            act = self.do(m, "a", lever)
            self.assertAlmostEqual(m.cash["a", "crown"] - before, act["money"], places=1)
            self.assertGreater(act["money"], 1e5)
            self.assertAlmostEqual(currency.home_total(m, "a"), total, places=1)
            self.refused(m, "a", lever)      # too soon
        self.assertGreater(m.war_bonds["a"], 0)

    def test_sold_lands_cost_income_later(self):
        m = world()
        self.do(m, "a", "sell lands")
        before = m.cash["a", "crown"]
        levers.start_month(m, new_month(), 21)
        self.assertLess(m.cash["a", "crown"], before)

    def test_borrow_abroad(self):
        m = world()
        act = self.do(m, "a", "borrow abroad")
        want = levers.loan_wishes(m, {}, 20)
        self.assertGreater(want["a"], 0)
        asked = want["a"]
        want["a"] -= .25 * asked
        levers.loans_made(m, want)
        self.assertAlmostEqual(act["money"], .25 * asked)
        self.assertIn("a", levers.rule(m, "holding"))

    def test_refusing_debts_is_a_default(self):
        m = world()
        self.refused(m, "b", "refuse debts")
        m.loans["bank:a", "b", "bond"], m.loan_rate["bank:a", "b", "bond"] = 5e6, .05
        self.do(m, "b", "refuse debts")
        self.assertEqual(m.default_since, {"b": 20})
        self.assertEqual(m.debt_events[0]["what"], "default")
        relations.debts(m, 21)
        self.assertLess(felt(m, "a", "b"), 0)

    # ---- industry
    def test_building(self):
        m = world()
        self.do(m, "a", "build", good="steel")
        self.do(m, "a", "schools")
        self.do(m, "a", "build", good="port")
        self.assertEqual([o["kind"] for o in m.development.projects["a"]], ["factory", "education", "port"])
        self.refused(m, "a", "health")                        # three at once
        self.refused(m, "c", "build", good="port")            # no coast
        self.refused(m, "b", "build", good="yard_expansion")  # no yard
        self.refused(m, "b", "build", good="coal")            # not made in factories
        self.assertLessEqual(m.development.projects["a"][0]["budget"], .35 * 1000 * 60 / .6 + 1)

    def test_the_crown_pays_back_the_builders(self):
        m = world()
        act = self.do(m, "a", "build", good="steel")
        m.development.projects["a"][0]["spent"] = 5000.
        before = m.cash["a", "crown"]
        levers.grant(m, new_month(), act)
        levers.grant(m, new_month(), act)
        self.assertAlmostEqual(before - m.cash["a", "crown"], 5000)

    def test_support_raises_profit_and_is_paid(self):
        m = world()
        p = m.plants["a"][0]
        before = market_response.margin(m, "a", p)
        self.do(m, "a", "support", good="steel")
        self.assertGreater(market_response.margin(m, "a", p), before)
        month = new_month()
        month.production["a", "steel"] = 100
        month.goods = {}
        crown = m.cash["a", "crown"]
        levers.close_month(m, month, 20)
        self.assertAlmostEqual(crown - m.cash["a", "crown"], .08 * 60 * 100)

    def test_charter_protects_and_attracts(self):
        m = world()
        before = terms(m, "b", "a", "steel")["tariff"]
        act = self.do(m, "a", "charter", good="steel")
        self.assertGreater(act["money"], 0)
        self.assertAlmostEqual(terms(m, "b", "a", "steel")["tariff"], before + .08)
        self.assertAlmostEqual(levers.eager(m, "a", "steel"), levers.CHARTERED)
        self.assertEqual(levers.eager(m, "a", "machinery"), 0)

    def test_direction_is_locked(self):
        m = world(industrial_policy={"a": "commerce"})
        self.do(m, "a", "direction", good="naval")
        self.assertEqual(m.config["industrial_policy"]["a"], "naval")
        self.refused(m, "a", "direction", good="commerce")
        self.refused(m, "b", "direction", good="piracy")

    def test_invite_and_seize(self):
        m = world()
        self.do(m, "a", "invite investors")
        self.assertAlmostEqual(levers.welcome(m, "a"), .03)
        self.refused(m, "a", "seize works")
        m.owners["b", "a", "pa"] = 500
        self.do(m, "a", "seize works", target="b")
        self.assertFalse(m.owners)
        self.assertLess(felt(m, "a", "b"), -4)
        self.assertTrue(levers.shuns(m, "d", "a", 40))
        self.assertFalse(levers.shuns(m, "d", "a", 20 + levers.SHUNNED))

    # ---- food and people
    def test_food_subsidy_and_rationing(self):
        m = world()
        self.do(m, "a", "food subsidy")
        self.assertAlmostEqual(levers.shop_price(m, "a", "rice"), .85)
        self.assertEqual(levers.shop_price(m, "a", "steel"), 1)
        month = new_month()
        month.goods = {("a", c): {"use": (100, 0, 0)} for c in levers.FOODS}
        crown = m.cash["a", "crown"]
        levers.close_month(m, month, 20)
        self.assertAlmostEqual(crown - m.cash["a", "crown"], .15 * 100 * sum(GOODS[c] for c in levers.FOODS))
        self.do(m, "b", "ration", good="food")
        self.assertAlmostEqual(levers.allowed(m, "b", "rice"), .92)
        self.assertGreater(levers.people_aim(m, "a"), levers.people_aim(m, "b"))
        self.refused(m, "b", "ration", good="steel")

    def test_food_aid_moves_real_food(self):
        m = world()
        m.stocks["b", "rice"] = 0
        self.do(m, "a", "send food", target="b")
        month = new_month()
        world_food = sum(q for (_, c), q in m.stocks.items() if c in levers.FOODS)
        levers.ship(m, month, 20)
        self.assertGreater(m.stocks["b", "rice"], 0)
        self.assertAlmostEqual(sum(q for (_, c), q in m.stocks.items() if c in levers.FOODS), world_food)
        self.assertAlmostEqual(sum(month.procurement_used.values()), sum(month.arsenal_release.values()))
        self.assertGreater(felt(m, "a", "b"), 0)
        m.development.last["a"] = {"food_gap": .1}
        self.refused(m, "a", "send food", target="d")

    # ---- banks, insurance and money
    def test_insurers_refuse(self):
        m = world()
        self.refused(m, "b", "refuse insurance", target="c")
        self.do(m, "a", "refuse insurance", target="b")
        self.assertEqual(set(insurance.split(m, "b", 20)), {"d"})
        self.assertGreater(levers.dearer_cover(m, "b"), 1.5)
        self.assertEqual(levers.dearer_cover(m, "c"), 1)
        self.do(m, "d", "refuse insurance", target="b")
        self.assertEqual(insurance.split(m, "b", 20), {})
        self.assertEqual(set(insurance.split(m, "c", 20)), {"a", "d"})

    def test_loans_refused_and_given(self):
        m = world()
        self.assertTrue(banks.willing(m, "a", "b", 20))
        self.do(m, "a", "refuse loans", target="b")
        self.assertFalse(banks.willing(m, "a", "b", 20))
        self.assertTrue(banks.willing(m, "d", "b", 20))
        before = m.cash["d", "crown"]
        act = self.do(m, "a", "rescue loan", target="d")
        self.assertAlmostEqual(m.loans["a", "d", "bond"], act["money"])
        self.assertGreater(m.cash["d", "crown"], before)
        self.assertGreater(felt(m, "a", "d"), 0)

    def test_frozen_money_and_nervous_savers(self):
        m = world()
        self.refused(m, "b", "freeze money", target="a")
        self.refused(m, "a", "freeze money", target="c")
        self.do(m, "a", "freeze money", target="b")
        self.assertTrue(levers.frozen(m, "b", "a"))
        self.assertAlmostEqual(levers.confidence(m, "a", 20), .5)
        self.assertEqual(levers.confidence(m, "a", 20 + levers.NERVE_LIFE), 1)
        self.assertEqual(levers.confidence(m, "d", 20), 1)

    def test_interest_rate(self):
        m = world()
        self.do(m, "a", "interest rate", size=.02)
        self.assertAlmostEqual(levers.eager(m, "a", "steel"), -.02)
        self.assertGreater(levers.interest_pull(m, "a"), 0)

    # ---- straits
    def test_toll_and_closed_strait(self):
        m = world()
        self.refused(m, "a", "toll", good="Vinh Talo")
        self.refused(m, "b", "toll", good="Atlantis")
        self.do(m, "b", "toll", good="Vinh Talo", size=2)
        near, far = {"id": "near", "passages": ["passage-1"]}, {"id": "far", "passages": []}
        m.options = lambda e, i, c, ports, closed: [(near, None, None)] + ([(far, None, None)] if closed else [])
        self.assertEqual(levers.toll(m, near, "a", "d"), 2)
        self.assertEqual(levers.toll(m, near, "a", "b"), 0)       # its own trade is free
        self.assertEqual([x[0]["id"] for x in levers.routes(m, "a", "d", "oil", (), ())], ["near", "far"])
        self.assertLess(felt(m, "b", "d"), 0)                     # Varmeya guards free passage since 1913
        month = new_month()
        crown = m.cash["b", "crown"]
        levers.pass_straits(m, month, near, "a", "d", 1000)
        self.assertAlmostEqual(m.cash["b", "crown"] - crown, 2000)
        self.do(m, "b", "close strait", good="Vinh Talo", target="a")
        self.assertEqual([x[0]["id"] for x in levers.routes(m, "a", "d", "oil", (), ())], ["far"])
        self.assertEqual([x[0]["id"] for x in levers.routes(m, "c", "d", "oil", (), ())], ["near", "far"])

    def test_a_toll_angers_only_those_who_pay(self):
        m = world()
        m.passing["passage-1", "a", "b"] = 1000.                  # the strait's owner trades here itself
        self.refused(m, "b", "toll", good="Vinh Talo")
        m.passing["passage-1", "a", "d"] = 500.
        self.do(m, "b", "toll", good="Vinh Talo")
        self.assertLess(felt(m, "a", "b"), 0)
        self.assertEqual(felt(m, "b", "c"), 0)

    def test_ending_transit_closes_the_roads_beyond_as_well(self):
        m = world()
        m.pacts = {"c": {"a": (), "b": ("a",)}}
        act = self.do(m, "a", "cancel transit", target="c")
        self.assertEqual(m.pacts["c"], {})
        levers.stop(m, act)
        self.assertEqual(m.pacts["c"], {"a": (), "b": ("a",)})

    def test_transit(self):
        m = world()
        self.do(m, "a", "offer transit", target="c")
        self.assertEqual(m.pacts["c"], {"b": (), "a": ()})
        self.refused(m, "a", "offer transit", target="d")
        act = self.do(m, "b", "cancel transit", target="c")
        self.assertEqual(m.pacts["c"], {"a": ()})
        levers.stop(m, act)
        self.assertEqual(m.pacts["c"], {"b": (), "a": ()})

    # ---- arms and courts
    def test_military_budget(self):
        m = world(scores=[("Suravena", "Ner", -5)])
        self.do(m, "a", "military budget", size=.5)
        self.assertEqual(levers.forces(m, "a"), 1.5)
        self.assertAlmostEqual(arms.orders(m, "a", "tanks", 20), 1.3)
        self.assertEqual(arms.orders(m, "b", "tanks", 20), 1)
        self.assertLess(felt(m, "a", "b"), 0)

    def test_arms_gift_comes_out_of_the_givers_stores(self):
        m = world(scores=[("Ner", "Varmeya", -6)])
        total = m.arsenal["a", "small_arms"] + m.arsenal["b", "small_arms"] + m.stocks["a", "small_arms"]
        act = self.do(m, "a", "give arms", target="b", good="small_arms", size=.3)
        levers.ship(m, new_month(), 21)
        self.assertGreater(act["sent"], 0)
        self.assertAlmostEqual(m.arsenal["a", "small_arms"] + m.arsenal["b", "small_arms"] + m.stocks["a", "small_arms"], total, places=2)
        self.assertGreater(felt(m, "a", "b"), 0)
        self.assertLess(felt(m, "a", "d"), 0)

    def test_visit(self):
        m = world(scores=[("Suravena", "Varmeya", -8)])
        self.do(m, "a", "visit", target="b")
        self.assertGreater(felt(m, "a", "b"), 0)
        self.refused(m, "a", "visit", target="b")
        self.refused(m, "a", "visit", target="d")

    # ---- support
    def test_low_support_blocks_dodges_and_strikes(self):
        m = world()
        m.support["a"]["people"] = 15.
        self.refused(m, "a", "taxes")
        self.refused(m, "a", "ration", good="food")
        self.do(m, "a", "food subsidy")
        self.assertLess(levers.obeyed(m, "a"), .9)
        self.assertLess(levers.at_work(m, "a"), 1)
        self.assertGreater(levers.at_work(m, "a"), 1 - levers.STRIKES_MOST)

    def test_hunger_and_war_cost_support(self):
        m = world()
        m.development.last["a"] = {"food_gap": .10}
        m.killed["b"] = 5000
        for n in range(21, 45):
            levers.judge(m, n)
        self.assertLess(m.support["a"]["people"], 35)
        self.assertLess(m.support["b"]["people"], 52)
        self.assertGreater(m.support["d"]["people"], 58)

    def test_a_hated_crown_gives_way(self):
        m = world()
        act = self.do(m, "a", "taxes", size=.06)
        m.development.last["a"] = {"food_gap": .3}
        for n in range(21, 21 + 60):
            m.current_month = n
            levers.judge(m, n)
        self.assertTrue(act["done"])
        self.assertIn("gives way", [e["what"] for e in m.lever_news])

    def test_houses_follow_their_feelings(self):
        m = world()
        m.houses = {("a", "x"): {"power": 9, "crown": 6., "usual": 6.}, ("a", "y"): {"power": 1, "crown": -8., "usual": -8.}}
        self.assertAlmostEqual(levers.houses(m, "a"), 50 + 5 * 4.6)
        self.do(m, "a", "levy")
        self.assertLess(m.houses["a", "x"]["crown"], 6 - 2)

    # ---- scripts
    def test_script(self):
        m = world(levers=[{"month": 21, "nation": "Ner", "lever": "ban good", "target": "Varmeya", "good": "coal"}, {"month": 23, "nation": "Ner", "stop": "ban good", "target": "Varmeya"}])
        for n, blocked in ((21, True), (22, True), (23, False)):
            m.current_month = n
            levers.start_month(m, new_month(), n)
            self.assertEqual(terms(m, "b", "d", "coal")["blocked"], blocked)
        with self.assertRaises(ValueError):
            world(levers=[{"month": 1, "nation": "Ner", "lever": "wish"}])
        with self.assertRaises(ValueError):
            world(levers=[{"month": 1, "nation": "Atlantis", "lever": "visit", "target": "Ner"}])
        self.assertTrue(levers.yearly(m)["events"])


if __name__ == "__main__":
    unittest.main()
