import unittest
from collections import Counter
from types import SimpleNamespace

import crowding
import modern_world as world
import new_industries
import pacts


def market(*features):
    """Nation a sells to b through a strait run by c. Every place can handle 100 tonnes a month."""
    place = lambda r: {"realm": r, "monthly_tonnes": 100., "capacity": {"bulk": 60.}}
    m = SimpleNamespace(config={"warfighting_features": features}, realms=dict.fromkeys("abc"), current_month=7, port_commitments=Counter(), gate_commitments=Counter(),
                        network=SimpleNamespace(ports={"pa": place("a"), "pb": place("b")}, gates={"g": {"realm": "c", "name": "Narrows", "monthly_tonnes": 100.}}),
                        profiles={r: {"services_value_month": 1e6} for r in "abc"}, paid=[])
    m.development = SimpleNamespace(projects={r: [] for r in "abc"}, new_id=0)
    m.transfer = lambda month, kind, payer, payee, q: m.paid.append((payer, payee, round(q, 6))) or q
    crowding.open_crowding(m)
    return m


SEA = {"mode": "bulk", "from_port": "pa", "to_port": "pb", "passages": ["g"]}


class DuesTests(unittest.TestCase):
    def test_dues_rise_while_full_and_fall_to_nothing_when_there_is_room(self):
        m = market("dues")
        m.gate_commitments[7, "g"] = 100
        for want in (.4, .8, 1.2):
            crowding.set_dues(m, 7)
            self.assertAlmostEqual(m.dues["g", "total"], want)
        self.assertNotIn(("pa", "total"), m.dues)
        for _ in range(20):
            crowding.set_dues(m, 7)
        self.assertEqual(m.dues["g", "total"], crowding.MOST)
        m.gate_commitments[7, "g"] = 50
        for _ in range(6):
            crowding.set_dues(m, 7)
        self.assertEqual(m.dues, {})

    def test_each_side_pays_for_its_own_harbor_and_the_strait_earns(self):
        m = market("dues")
        m.dues = {("pa", "total"): 1., ("pa", "bulk"): 2., ("pb", "total"): 4., ("g", "total"): 8.}
        price, landing, others = crowding.bill(m, SEA, "a", "b", "coal")
        self.assertEqual((price, landing, others), (11, 4, [("c", 8.)]))
        crowding.settle(m, None, SEA, "a", "b", "coal", 10)
        self.assertEqual(m.paid, [(("a", "fx"), ("c", "fx"), 80)])

    def test_a_landlocked_seller_pays_the_harbor_of_its_partner(self):
        m = market("dues")
        m.dues = {("pa", "total"): 1.}
        self.assertEqual(crowding.bill(m, SEA, "c", "b", "coal"), (1, 0, [("a", 1.)]))

    def test_land_routes_and_switched_off_dues_cost_nothing(self):
        m = market("dues")
        m.dues = {("pa", "total"): 1.}
        self.assertEqual(crowding.bill(m, {**SEA, "mode": "land"}, "a", "b", "coal"), (0, 0, ()))
        m.config["warfighting_features"] = ()
        self.assertEqual(crowding.bill(m, SEA, "a", "b", "coal"), (0, 0, ()))

    def test_only_what_fills_the_stores_waits(self):
        m = market("dues")
        m.working_inputs = lambda key: 10
        month = SimpleNamespace(goods={("a", "oil"): {"needs": (20, 5, 5)}})
        self.assertEqual(crowding.waits(m, month, ("a", "oil"), 100), 60)
        self.assertEqual(crowding.waits(m, month, ("a", "oil"), 30), 0)
        m.config["warfighting_features"] = ()
        self.assertEqual(crowding.waits(m, month, ("a", "oil"), 100), 0)


class DredgingTests(unittest.TestCase):
    def test_a_full_strait_is_deepened_and_never_beyond_its_limit(self):
        m = market("dredging", "docks")
        m.strait_full["g"] = .99
        crowding.deepen(m, 7)
        crowding.deepen(m, 10)
        self.assertEqual(len(m.development.projects["c"]), 1)       # one at a time
        project = m.development.projects["c"][0]
        self.assertAlmostEqual(project["added"]["total"], 15)
        self.assertAlmostEqual(project["budget"], 15 * crowding.STRAIT_COST)
        project["remaining"] = 0
        crowding.open_strait(m, "c", project)
        self.assertEqual(m.network.gates["g"]["monthly_tonnes"], 115)
        m.network.gates["g"]["monthly_tonnes"] = 300
        crowding.deepen(m, 13)
        self.assertEqual(len(m.development.projects["c"]), 1)

    def test_a_strait_with_room_is_left_alone(self):
        m = market("dredging", "docks")
        m.strait_full["g"] = .7
        crowding.deepen(m, 7)
        self.assertEqual(m.development.projects["c"], [])


class ReleaseTests(unittest.TestCase):
    def test_room_is_only_given_back_in_the_month_that_is_ending(self):
        m = market("release")
        self.assertFalse(crowding.free_now(m, 7))
        m.release = True
        self.assertTrue(crowding.free_now(m, 7))
        self.assertFalse(crowding.free_now(m, 8))


class BayTests(unittest.TestCase):
    def test_the_bay_of_teluk_ramba_never_limits_its_harbors(self):
        """259,182 tonnes a month was guessed from the width of the water; the two harbors inside handle about 1.7 million."""
        self.assertGreater(259182 * world.DREDGED["Teluk Ramba approach"], 3 * 1.7e6)


if __name__ == "__main__":
    unittest.main()
