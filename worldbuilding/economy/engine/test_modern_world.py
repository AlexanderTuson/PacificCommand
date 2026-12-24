import copy
import unittest
from types import SimpleNamespace

import modern_world as world


def opening():
    """One nation with a cloth mill, an engine works and the small lines carved out of them."""
    price = {"steel": 100, "copper": 280, "coal": 16, "textiles": 300, "chemicals": 160, "consumer": 350, "machinery": 350,
             "coffee": 330, "roasted_coffee": 500, "clothing": 450, "machine_tools": 420, "marine_engines": 445,
             "refined_copper": 476, "fabricated_steel": 152, "precision_instruments": 616, "aluminum": 470, "uranium": 3000}
    made_of = {"clothing": {"textiles": .9, "chemicals": .04}, "refined_copper": {"copper": 1.2, "coal": .15},
               "fabricated_steel": {"steel": 1.05, "coal": .08}, "consumer": {"textiles": .3, "steel": .2},
               "machine_tools": {"machinery": .5, "refined_copper": .06}, "roasted_coffee": {"coffee": 1.2, "coal": .04},
               "marine_engines": {"machinery": .7, "fabricated_steel": .25},
               "precision_instruments": {"machinery": .5, "refined_copper": .1, "aluminum": .16}}
    catalog = {c: {"reference_value_per_tonne": v, "inputs_tonnes_per_output_tonne": made_of.get(c)} for c, v in price.items()}

    def plant(i, c, q, **more):
        bill = {a: q * n for a, n in made_of.get(c, {"steel": 1}).items()}
        return {"id": i, "realm_id": "r", "commodity": c, "potential_output_tonnes_year": q, "output_tonnes_year": q,
                "potential_inputs_tonnes_year": bill, "inputs_tonnes_year": dict(bill), **more}

    def need(c, q):
        return {"realm_id": "r", "commodity": c, "civilian_and_public_demand_tonnes_year": q, "indicative_imports_tonnes_year": q / 2}
    economy = {"catalog": catalog, "nations": [{"id": "r", "development_index": .5}],
               "sites": [{"commodity": "uranium", "products_tonnes_year": {"uranium": 5}},
                         {"commodity": "copper", "products_tonnes_year": {"copper": 90}}],
               "industries": [plant("mill", "textiles", 1000), plant("D-mill", "clothing", 50, optional_market_inputs={"silk": 9}),
                              plant("works", "machinery", 1000), plant("D-works", "machine_tools", 40),
                              plant("dock", "machinery", 500), plant("D-dock", "marine_engines", 20)],
               "balances": [need("consumer", 100), need("clothing", 10), need("coffee", 100), need("roasted_coffee", 10),
                            need("machine_tools", 4)]}
    return {"economy": economy}


class FoldTests(unittest.TestCase):
    def setUp(self):
        self.old = opening()["economy"]
        self.config = {"world_steps": ["fold"], "policies": [{"commodities": ["uranium"]}, {"commodities": ["steel", "clothing"]}]}
        after = copy.deepcopy({"economy": self.old})
        world.apply(after, self.config)
        self.new = after["economy"]

    def worth(self, economy, rows, field):
        value = {c: v["reference_value_per_tonne"] for c, v in self.old["catalog"].items()}
        return sum(row[field] * value[row["commodity"]] for row in economy[rows])

    def test_factory_capacity_keeps_its_value(self):
        field = "potential_output_tonnes_year"
        self.assertAlmostEqual(self.worth(self.old, "industries", field), self.worth(self.new, "industries", field), 4)

    def test_import_money_keeps_its_value(self):
        field = "indicative_imports_tonnes_year"
        self.assertAlmostEqual(self.worth(self.old, "balances", field), self.worth(self.new, "balances", field), 4)

    def test_no_folded_good_or_uranium_is_left_anywhere(self):
        gone = set(world.FOLD) | {"uranium"}
        self.assertFalse(gone & set(self.new["catalog"]))
        self.assertFalse(gone & {row["commodity"] for k in ("industries", "balances", "sites") for row in self.new[k]})
        for plant in self.new["industries"]:
            self.assertFalse(gone & set(plant["potential_inputs_tonnes_year"]))
        for row in self.new["catalog"].values():
            self.assertFalse(gone & set(row["inputs_tonnes_per_output_tonne"] or {}))
        self.assertEqual(self.config["policies"], [{"commodities": ["steel"]}])

    def test_machine_tools_become_precision_engineering(self):
        made = [p for p in self.new["industries"] if p["commodity"] == "precision_instruments"]
        self.assertEqual(len(made), 1)
        self.assertAlmostEqual(made[0]["potential_inputs_tonnes_year"]["copper"] / made[0]["potential_output_tonnes_year"], .12)

    def test_coffee_drinkers_need_the_beans_inside_the_roasted_coffee(self):
        row = next(b for b in self.new["balances"] if b["commodity"] == "coffee")
        self.assertAlmostEqual(row["civilian_and_public_demand_tonnes_year"] * (.74 + .53 * .5), 100 * (.74 + .53 * .5) + 12)

    def test_a_hull_costs_the_same_money(self):
        anchor = {c: v["reference_value_per_tonne"] for c, v in self.old["catalog"].items()}
        costs = []
        for config, economy in (({}, self.old), (self.config, self.new)):
            goods = {"steel": 260, "machinery": 36}
            world.add_hull_parts(SimpleNamespace(config=config, economy=economy, anchor=anchor), goods)
            costs.append(sum(q * anchor[c] for c, q in goods.items()))
        self.assertAlmostEqual(*costs)

    def test_switched_off_changes_nothing(self):
        same = {"economy": copy.deepcopy(self.old)}
        world.apply(same, {})
        self.assertEqual(same["economy"], self.old)


def field(realm, crop, tonnes, hectares, development=.5, temperature=24, rain=2000, height=50):
    return {"id": f"{realm}-{crop}", "realm_id": realm, "province": "P", "status": "operating", "region_class": "agriculture",
            "commodity": crop, "products_tonnes_year": {crop: tonnes}, "production_tonnes_year": tonnes, "development": development,
            "production_basis": {"worked_hectares": hectares, "yield_tonnes_per_ha": tonnes / hectares},
            "terrain_evidence": {"annual_temperature_c": temperature, "rain_mm": rain, "elevation_m": height}}


class PortTests(unittest.TestCase):
    def test_only_listed_ports_grow_and_only_when_switched_on(self):
        for config, size in (({"world_steps": ["ports"], "port_growth": 1.5, "dredged": {"Strait": 2}}, 150), ({}, 100)):
            port = lambda: {"monthly_tonnes": 100, "capacity": {"bulk": 100}}
            m = SimpleNamespace(config=config, network=SimpleNamespace(ports={"full": port(), "quiet": port()},
                                gates={"g": {"name": "Strait", "monthly_tonnes": 10}}))
            world.enlarge_ports(m, {"Nation": {"full": "Port"}})
            self.assertEqual(m.network.ports["full"], {"monthly_tonnes": size, "capacity": {"bulk": size}})
            self.assertEqual(m.network.gates["g"]["monthly_tonnes"], 20 if config else 10)
            self.assertEqual(m.network.ports["quiet"], {"monthly_tonnes": 100, "capacity": {"bulk": 100}})


class BalanceTests(unittest.TestCase):
    def test_home_farms_grow_the_stated_tonnes_and_leave_other_nations_alone(self):
        names = list(world.HOME_FARMS)
        crops = ("wheat", "rice", "livestock")
        sites = [field(n, c, 5_000_000, 5_000_000) for n in names + ["Other"] for c in crops]
        mills = [{"realm_id": n, "commodity": "food", "potential_output_tonnes_year": 1e6} for n in names]
        world.home_farms({"economy": {"nations": [{"name": n, "id": n} for n in names], "sites": sites, "industries": mills}})
        for s in sites:
            extra = world.HOME_FARMS.get(s["realm_id"], {}).get(s["commodity"], 0) * 1000
            self.assertAlmostEqual(s["products_tonnes_year"][s["commodity"]], 5_000_000 + extra, 2)

    def test_new_fertilizer_works_have_the_stated_size_and_material(self):
        works = [{"id": n, "realm_id": n, "commodity": "chemicals", "potential_output_tonnes_year": 5} for n in world.FERTILIZER]
        economy = {"nations": [{"name": n, "id": n} for n in world.FERTILIZER], "industries": works}
        world.fertilizer_works({"economy": economy})
        made = {p["realm_id"]: p for p in economy["industries"] if p["commodity"] == "fertilizer"}
        self.assertEqual({n: p["potential_output_tonnes_year"] for n, p in made.items()}, {n: q * 1000 for n, (q, _) in world.FERTILIZER.items()})
        self.assertAlmostEqual(made["Talumara"]["potential_inputs_tonnes_year"]["gas"], 660_000)


class MaterialTests(unittest.TestCase):
    def test_a_new_plantation_uses_only_unworked_land(self):
        rice = field("r", "rice", 1000, 1000)
        economy = {"sites": [rice]}
        before = world.land(rice)[1]
        world.plant_crop(economy, "r", "rubber", 400, .8)
        self.assertEqual(rice["products_tonnes_year"], {"rice": 1000})
        self.assertAlmostEqual(sum(world.land(s)[0] for s in economy["sites"]), 1500)
        self.assertAlmostEqual(sum(world.land(s)[1] for s in economy["sites"]), before)

    def test_no_plantation_without_the_climate_or_the_land(self):
        with self.assertRaises(ValueError):
            world.plant_crop({"sites": [field("r", "wheat", 1000, 1000, temperature=8)]}, "r", "rubber", 10, .8)
        with self.assertRaises(ValueError):
            world.plant_crop({"sites": [field("r", "rice", 1000, 1000)]}, "r", "rubber", 5000, .8)

    def test_raising_one_crop_leaves_its_neighbour_alone(self):
        site = field("r", "cotton", 100, 200)
        site["products_tonnes_year"]["wheat"] = 100
        world.raise_output(site, "cotton", 2)
        self.assertEqual(site["products_tonnes_year"], {"cotton": 200, "wheat": 100})
        self.assertAlmostEqual(site["production_basis"]["worked_hectares"], 300)

    def test_every_material_has_several_growers_and_shares_add_up(self):
        for crop, (_, growers) in world.GROWERS.items():
            self.assertGreaterEqual(len(growers), 6, crop)
            self.assertLessEqual(sum(growers.values()), 101, crop)


if __name__ == "__main__":
    unittest.main()
