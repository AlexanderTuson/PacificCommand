import unittest
from collections import Counter, defaultdict
from types import SimpleNamespace

import modern_world as world
import pacts
from test_new_1942 import made, opening
from trade_economy import Month


def market(war=()):
    """High is landlocked. Coast has a port next door; Far lies beyond Coast; Sea is overseas."""
    ports = {q: {"city": (x, 0), "monthly_tonnes": 1000.} for q, x in (("c1", 10), ("f1", 30), ("s1", 90))}
    net = SimpleNamespace(ports=ports, port_ids=defaultdict(list, Coast=["c1"], Far=["f1"], Sea=["s1"]), destinations=defaultdict(list), cities={"High": [({"name": "Top"}, (0, 0))]},
                          origins=defaultdict(list, {("High", "gold"): [(1, "Mine", (0, 0))]}),
                          _ground=lambda realms, a, b: (abs(a[0] - b[0]) * 100., abs(a[0] - b[0]) * 100., [a, b]),
                          feeder=lambda port, c, out: {"place": port, "cost_km": 10}, sea=lambda a, b, mode, closed=(): {"id": f"{a}/{b}", "from_port": a, "to_port": b})
    m = SimpleNamespace(config={"warfighting_reform_stage": 2, "warfighting_features": ["pacts"]}, network=net, current_month=1, anchor={"gold": 9., "iron": 1.}, cash=Counter({("High", "fx"): 1e6}),
                        realms={n: {"name": n} for n in ("High", "Coast", "Far", "Sea")}, border_capacity=lambda pair: 100.)
    m.diplomacy = SimpleNamespace(monthly_terms={1: []}, stance=lambda a, b, n: "war" if {a, b} == set(war) else "neutral")
    m._port_pairs = lambda a, b, mode: [(1, x, y) for x in net.port_ids[a] for y in net.port_ids[b]]
    m.pacts, m.tolls = {"High": {"Coast": (), "Far": ("Coast",)}}, {}
    m.kind, m.lane_used, m.lanes, m.quays = {"tea": "luxury", "gold": "luxury", "livestock": "food"}, Counter(), {("Coast", "High")}, {"c1", "f1"}

    def transfer(month, kind, a, b, q):
        m.cash[a] -= q
        m.cash[b] += q
        return q
    m.transfer = transfer
    return m


class TransitTests(unittest.TestCase):
    def test_overseas_goods_reach_a_landlocked_nation_through_both_partners(self):
        found = pacts.options(market(), "Sea", "High", "tea", "general", ())
        self.assertEqual([r["to_port"] for r, *_ in found], ["c1", "f1"])
        self.assertEqual(found[1][0]["pact"]["pairs"], [("Coast", "High"), ("Coast", "Far")])

    def test_its_own_goods_go_out_the_same_way(self):
        found = pacts.options(market(), "High", "Sea", "gold", "general", ())
        self.assertEqual([r["from_port"] for r, *_ in found], ["c1", "f1"])
        self.assertFalse(found[0][0]["pact"]["inbound"])

    def test_nations_without_a_pact_get_nothing_new(self):
        self.assertEqual(pacts.options(market(), "Sea", "Far", "tea", "general", ()), [])

    def test_the_toll_replaces_the_rail_charge(self):
        route = pacts.options(market(), "Sea", "High", "tea", "general", ())[0][0]
        rail = pacts.RAIL * 1000
        price, freight = pacts.price(route, 50, 20)
        self.assertEqual(price, 50)
        self.assertAlmostEqual(freight, 20 - rail * (1 - pacts.TOLL))
        out = pacts.options(market(), "High", "Sea", "gold", "general", ())[0][0]
        self.assertAlmostEqual(sum(pacts.price(out, 50, 20)), 70 - rail * (1 - pacts.TOLL))

    def test_partners_are_paid_and_no_money_appears(self):
        m, month = market(), Month()
        route = pacts.options(m, "Sea", "High", "tea", "general", ())[1][0]
        paid = pacts.settle(m, month, route, 40)
        self.assertAlmostEqual(paid, 40 * route["pact"]["toll"])
        self.assertAlmostEqual(m.cash["Far", "fx"], m.cash["Coast", "fx"])
        self.assertAlmostEqual(sum(m.cash.values()), 1e6)
        self.assertEqual(month.corridor["Coast", "High"], 40)
        self.assertEqual(min(pacts.limits(m, month, route, "High", "tea"))[0], 23)

    def test_a_guest_cannot_fill_its_partners_port(self):
        m, month = market(), Month()
        m.border_capacity = lambda pair: 1e6
        route = pacts.options(m, "Sea", "High", "tea", "general", ())[0][0]
        pacts.settle(m, month, route, 390)
        self.assertAlmostEqual(min(pacts.limits(m, month, route, "High", "tea"))[0], 10)

    def test_war_with_a_nation_on_the_way_closes_the_route(self):
        m = market(war=("Coast", "Sea"))
        route = pacts.options(m, "Sea", "High", "tea", "general", ())[1][0]
        self.assertEqual(pacts.limits(m, Month(), route, "High", "tea")[0][0], 0)

    def test_some_room_is_kept_for_the_landlocked_nations_purchases(self):
        m, border = market(), ("Coast", "High")
        self.assertAlmostEqual(pacts.kept(m, border, 100, 1, "High", "tea"), 37)
        self.assertAlmostEqual(pacts.kept(m, border, 100, 1, "High", "livestock"), 50)
        self.assertAlmostEqual(pacts.kept(m, border, 100, 1, "Sea", "gold"), 60)
        self.assertAlmostEqual(pacts.kept(m, "c1", 100, 1, "Sea", "gold"), 5)
        self.assertEqual(pacts.kept(m, "s1", 100, 1, "Sea", "gold"), 0)
        pacts.book(m, "High", "tea", [(1, border)], 20)
        self.assertEqual(pacts.kept(m, border, 100, 1, "Sea", "gold"), 40)
        self.assertEqual(pacts.kept(m, border, 100, 2, "Sea", "gold"), 60)

    def test_kept_room_that_nobody_uses_is_given_back(self):
        m, border = market(), ("Coast", "High")
        m.current_month = 10
        self.assertAlmostEqual(pacts.kept(m, border, 100, 10, "Sea", "gold"), 60 * pacts.UNUSED)
        pacts.book(m, "High", "tea", [(9, border)], 15)
        self.assertAlmostEqual(pacts.kept(m, border, 100, 10, "Sea", "gold"), 1.3 * 15 + 37 * pacts.UNUSED)


class ResourceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.old, cls.new = opening("people", "industry"), opening("people", "industry", "resources")
        cls.ids = {n["name"]: n["id"] for n in cls.old["nations"]}

    def test_approved_tonnes_are_added(self):
        change = lambda n, c: (made(self.new, self.ids[n], c) - made(self.old, self.ids[n], c)) / 1000
        for n, (_, goods) in pacts.FORESTS.items():
            for c, q in goods.items():
                self.assertAlmostEqual(change(n, c), q, 3)
        for n, q in pacts.QUARRIES.items():
            self.assertAlmostEqual(change(n, "marble"), q, 3)

    def test_only_isandlan_mines_are_richer(self):
        ratio = lambda c: made(self.new, self.ids["Isandlmarke"], c) / made(self.old, self.ids["Isandlmarke"], c)
        self.assertAlmostEqual(ratio("gold"), 1.25)
        self.assertAlmostEqual(ratio("copper"), 1.25)
        self.assertAlmostEqual(ratio("wheat"), 1)

    def test_forests_fit_their_land(self):
        for s in self.new["sites"]:
            if s.get("region_class") == "forestry":
                self.assertLessEqual(s["development"], 1, s["id"])


if __name__ == "__main__":
    unittest.main()
