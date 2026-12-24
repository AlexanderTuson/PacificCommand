import unittest
from types import SimpleNamespace

import careful_growth as cg
import market_response as mr
from test_market_response import market, plant


def careful(**settings):
    """The two-nation test market with step A switched on: steel is short at home and every steelworks is full."""
    m = market(warfighting_features=("prices", *mr.FEATURES, *cg.FEATURES), modern_settings=settings)
    m.network.ports = {"port": {"name": "Harbour", "monthly_tonnes": 1000, "capacity": {"bulk": 600, "tanker": 400}}}
    m.network.port_ids = {"home": ["port"], "host": []}
    m.last_need["home", "steel"], m.last_short["home", "steel"] = 100, 50
    m.lasting_need["home", "steel"], m.lasting_short["home", "steel"] = 100, 50
    m.home_full["home", "steel"] = m.world_full["steel"] = 1.
    m.prices["home", "steel"] = 250.
    return m


def worth(m, r="home"):
    return mr.expected_return(m, r, "steel", mr.world_view(m))


class CarefulTests(unittest.TestCase):
    def test_a_lasting_shortage_with_full_factories_is_worth_building_for(self):
        self.assertGreater(worth(careful()), mr.HURDLE)

    def test_the_normal_price_no_longer_pays_for_a_new_factory(self):
        m = careful()
        m.prices["home", "steel"] = 100.
        self.assertLess(worth(m), mr.HURDLE)

    def test_nobody_enlarges_a_factory_that_is_not_full(self):
        m = careful()
        m.home_full["home", "steel"] = .8
        self.assertEqual(worth(m), 0)

    def test_idle_factories_elsewhere_stop_growth_but_not_a_lasting_shortage_at_home(self):
        m = careful()
        m.world_full["steel"] = .6
        m.prices["host", "steel"] = 250.
        self.assertGreater(worth(m), 0)
        self.assertEqual(worth(m, "host"), 0)
        m.lasting_short["home", "steel"] = 2
        self.assertEqual(worth(m), 0)

    def test_one_bad_month_is_not_a_lasting_shortage(self):
        m = careful()
        m.lasting_short.clear()
        m.world_full["steel"] = .6
        self.assertEqual(worth(m), 0)

    def test_idle_poorly_paid_lines_wear_out_until_the_rest_are_busy(self):
        m = careful()
        m.prices["home", "steel"], m.home_full["home", "steel"] = 90., .5
        for _ in range(cg.WEAR_AFTER):
            mr.steer_factories(m)
        p = m.plants["home"][0]
        self.assertEqual(p["potential_output_tonnes_year"], 1000)
        for _ in range(12):
            mr.steer_factories(m)
        self.assertLess(p["potential_output_tonnes_year"], 1000)
        self.assertAlmostEqual(p["potential_inputs_tonnes_year"]["iron"], 2 * p["potential_output_tonnes_year"])
        m.home_full["home", "steel"], size = .9, p["potential_output_tonnes_year"]
        mr.steer_factories(m)
        self.assertEqual(p["potential_output_tonnes_year"], size)

    def test_an_idle_line_waiting_for_materials_at_a_high_price_is_kept(self):
        m = careful()
        m.home_full["home", "steel"] = .3
        for _ in range(60):
            mr.steer_factories(m)
        self.assertEqual(m.plants["home"][0]["potential_output_tonnes_year"], 1000)


class ScaleTests(unittest.TestCase):
    def test_big_industries_are_cheaper_and_the_world_average_does_not_move(self):
        m = careful()
        m.plants["host"].append(plant("P2", 500))
        cg.measure(m)
        home, host = cg.size_edge(m, "home", "steel"), cg.size_edge(m, "host", "steel")
        self.assertLess(home, 0)
        self.assertGreater(host, 0)
        self.assertAlmostEqual(1000 * home + 500 * host, 0)
        self.assertLess(mr.running_cost(m, "home", m.plants["home"][0]), mr.running_cost(m, "host", m.plants["host"][0]))

    def test_the_edge_is_limited(self):
        m = careful()
        m.plants["host"].append(plant("P2", 1))
        cg.measure(m)
        self.assertEqual(cg.size_edge(m, "host", "steel"), cg.EDGE_LIMIT)


class PortTests(unittest.TestCase):
    def test_a_port_that_stays_full_is_enlarged_where_it_is_tight(self):
        m = careful()
        m.port_full = {("port", "total"): .99, ("port", "bulk"): .5, ("port", "tanker"): 1.}
        cg.enlarge_ports(m, 13)
        works = m.development.projects["home"]
        self.assertEqual([o["dock"] for o in works], ["port"])
        self.assertAlmostEqual(works[0]["budget"], 1000 * cg.PORT_STEP * cg.PORT_COST)
        cg.enlarge_ports(m, 16)
        self.assertEqual(len(works), 1)
        cg.open_dock(m, "home", works[0])
        self.assertEqual(m.network.ports["port"]["capacity"], {"bulk": 600, "tanker": 448})
        self.assertEqual(m.network.ports["port"]["monthly_tonnes"], 1120)

    def test_a_full_land_border_is_widened_once_by_one_side_and_never_with_an_enemy(self):
        m, pair = careful(), ("home", "host")
        m.border_capacity = lambda key: 1000 + m.border_works[key]
        m.port_full = {(pair, "total"): .99}
        cg.enlarge_ports(m, 13)
        works = [o for r in pair for o in m.development.projects[r]]
        self.assertEqual([(o["dock"], o["kind"]) for o in works], [(pair, "rail")])
        cg.open_dock(m, "home", works[0])
        self.assertEqual(m.border_capacity(pair), 1120)
        works[0]["remaining"] = 0
        m.diplomacy.stance = lambda *_: "war"
        cg.enlarge_ports(m, 25)
        self.assertEqual(sum(len(m.development.projects[r]) for r in pair), 1)

    def test_a_quiet_port_is_left_alone(self):
        m = careful()
        m.port_full = {("port", "total"): .6}
        cg.enlarge_ports(m, 13)
        self.assertFalse(m.development.projects["home"])

    def test_port_works_do_not_use_up_factory_sites(self):
        m = careful()
        m.port_full = {("port", "total"): .99}
        cg.enlarge_ports(m, 13)
        self.assertEqual(mr.under_way(m, "home"), [])


class SwitchTests(unittest.TestCase):
    def test_step_a_needs_investors(self):
        with self.assertRaises(ValueError):
            cg.open_growth(SimpleNamespace(config={"warfighting_features": ("prices", "careful")}))


if __name__ == "__main__":
    unittest.main()
