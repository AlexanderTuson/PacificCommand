"""1940s economy, stages 3 and 4: changes to the opening world, made in memory as it loads.

Switches go in the scenario's world_steps list. None is on by default and the atlas file is never rewritten.
  fold       27 small goods return to the larger goods they were split from, and uranium leaves the game
  materials  more rubber, copper, cotton, coffee and other scarce materials, with new growers (stage 4)
  ports      bigger docks in the ports that were full in 1942, and the wide natural mouth of the bay of Teluk Ramba
  farms      nations that live on imported food farm more of their own unworked land and mill more of it
  fertilizer more nations make fertilizer, most of all Talumara, which has gas and idle chemical works
  straits    natural straits pass more cargo, so they matter in war rather than in ordinary trade
  people     the approved New 1942 populations; see new_1942.py
  industry   industries moved so nations start close to paying their way; see new_1942.py
  resources  more timber, hardwood and marble, and richer Isandlan mines; see pacts.py
  modern_goods  nine new industries, from motor vehicles to canned food; see new_industries.py
  arms       tanks, artillery, ammunition and small arms instead of one arms good; see arms.py
"""
import copy
from collections import Counter

import new_industries

WORLD_STEPS = ("fold", "materials", "ports", "farms", "fertilizer", "straits", "people", "industry", "resources", "modern_goods", "arms", "luxuries", "new_works")

# Small good -> the good that takes over its customers.
FOLD = {
    "flour": "food", "milled_rice": "food", "canned_fish": "food", "meat_dairy": "food", "preserves": "food",
    "refined_sugar": "food", "edible_oils": "food", "roasted_coffee": "coffee", "packed_tea": "tea",
    "lumber": "timber", "pulp": "paper", "packaging": "paper",
    "furniture": "consumer", "leather": "consumer", "clothing": "consumer", "rubber_products": "consumer",
    "plastics": "chemicals", "petrochemicals": "chemicals", "industrial_chemicals": "chemicals",
    "lubricants": "refined", "ore_concentrate": "iron", "refined_copper": "copper", "fabricated_steel": "steel",
    "farm_equipment": "machinery", "rail_equipment": "machinery", "marine_engines": "machinery",
    "machine_tools": "precision_instruments",
}
KEPT = ("pharmaceuticals", "explosives", "electrical_equipment", "motor_vehicles", "precision_instruments")
RAW = ("coffee", "tea", "timber", "iron", "copper")  # folded into the raw material itself, tonne for tonne of content
OUTPUTS = ("potential_output_tonnes_year", "output_tonnes_year")
INPUTS = ("potential_inputs_tonnes_year", "inputs_tonnes_year", "optional_market_inputs")

# Stage 4. World target in tonnes a year, then each grower's share of it in percent. No nation is ever cut:
# one that already makes more than its share keeps what it has, so the final shares differ slightly from these.
GROWERS = {
    "rubber": (1_140_000, {"Yaxara": 22, "Talumara": 18, "Veyland": 16, "Navarisse": 10, "Indravai": 8, "Varmeya": 8,
                           "Naviraya": 6, "Aruhanga": 5, "Walim": 4}),
    "tobacco": (796_000, {"Oravento": 27, "Suravena": 14, "Vardburg": 12, "Nalaru": 12, "Merekhet": 10, "Samarvan": 10,
                          "Indravai": 10, "Walim": 5}),
    "cocoa": (411_000, {"Yaxara": 34, "Walaroa": 18, "Talumara": 13, "Oravento": 11, "Chavaran": 10, "Naviraya": 8,
                        "Aruhanga": 6}),
    "coffee": (864_000, {"Aruhanga": 24, "Doramet": 17, "Talumara": 13, "Oravento": 12, "Varmeya": 10, "Indravai": 9,
                         "Navarisse": 7, "Naviraya": 5, "Suravena": 3}),
    "tea": (545_000, {"Suravena": 19, "Naviraya": 18, "Seyakara": 15, "Tharawa": 13, "Indravai": 11, "Doramet": 6,
                      "Navarisse": 6, "Varmeya": 5, "Aravela": 3, "Dunseol": 4}),
    "silk": (73_300, {"Varmeya": 24, "Rakhthai": 23, "Dunseol": 14, "Suravena": 12, "Ner": 8, "Tharawa": 8, "Zhaoren": 6,
                      "Nurakai": 5}),
    "wine": (2_310_000, {"Savarene": 36, "Ner": 24, "Suravena": 10, "Samarvan": 10, "Daranow": 8, "Mazheran": 7,
                         "Varmeya": 5}),
    "olives": (1_410_000, {"Ner": 44, "Suravena": 17, "Mazheran": 17, "Savarene": 8, "Samarvan": 7, "Merekhet": 4,
                           "Daranow": 3}),
    "cotton": (7_350_000, {"Indravai": 23, "Varmeya": 22, "Merekhet": 14, "Talumara": 11, "Nalaru": 11, "Samarvan": 5,
                           "Suravena": 5, "Oravento": 5, "Mazheran": 2, "Naviraya": 1, "Doramet": 1}),
    "copper": (1_424_000, {"Samarvan": 18, "Koralen": 12.5, "Maravia": 10, "Isandlmarke": 9, "Mazheran": 9, "Seyakara": 8,
                           "Doramet": 5, "Nurakai": 4, "Navarisse": 4, "Savarene": 4, "Orunaka": 4, "Farvik": 3, "Walim": 3}),
}
PORT_GROWTH = 1.25  # for the ports in Harbour Upgrades 1942.json
# Teluk Ramba is a great natural bay, like San Francisco's: its deep mouth never holds up the cities on it. The size guessed from the
# width of the water was wrong for it, so it is made far larger than the harbors inside could ever fill.
DREDGED = {"Teluk Ramba approach": 40}
STRAIT_GROWTH = 2.5  # every passage except those already dredged
# Extra food grown at home, in thousand tonnes a year. "food" is mills and canneries, not land.
HOME_FARMS = {
    "Navarisse": {"wheat": 6500, "rice": 1500, "livestock": 700},
    "Talumara": {"rice": 2500, "wheat": 600, "livestock": 450, "food": 700},
    "Samarvan": {"wheat": 2400, "rice": 300, "livestock": 300, "food": 800},
    "Seyakara": {"wheat": 800, "rice": 500, "food": 300},
    "Naviraya": {"rice": 900},
    "Indravai": {"rice": 1300, "livestock": 250},
    "Varmeya": {"wheat": 500, "livestock": 400, "food": 400},
    "Chavaran": {"wheat": 600, "livestock": 500, "food": 700},
    "Nurakai": {"wheat": 1800, "livestock": 400, "food": 600},
    "Tharawa": {"rice": 500},
    "Yaxara": {"rice": 600},
    "Dunseol": {"livestock": 200},
}
# New fertilizer works in thousand tonnes a year, and the material each is built on.
FERTILIZER = {"Talumara": (1200, "gas"), "Samarvan": (500, "phosphates"), "Seyakara": (450, "phosphates"),
              "Nurakai": (450, "gas"), "Navarisse": (450, "coal"), "Chavaran": (300, "coal")}
FERTILIZER_RECIPES = {"gas": {"gas": .55, "chemicals": .18, "coal": .12}, "coal": {"coal": .70, "chemicals": .30},
                      "phosphates": {"phosphates": .84, "chemicals": .11, "coal": .09}}
IRON_GROWTH = 1.10
STEEL_GROWTH = 1.11  # on top of the 3.5% that folding returned: about 15% more than the yardstick
# Where a crop may be planted: yearly temperature (C), rain (mm) and height (m), each lowest and highest.
CLIMATE = {
    "rubber": ((20, 30), (1400, 9999), (0, 700)), "tobacco": ((16, 27), (500, 1800), (0, 1200)),
    "cocoa": ((21, 30), (1300, 9999), (0, 600)), "coffee": ((16, 25.5), (950, 2600), (100, 1800)),
    "wine": ((9, 20), (400, 1000), (0, 1300)), "olives": ((12, 20.5), (350, 900), (0, 900)),
    # Step F. Chili is an annual, so cool winters do not matter.
    "chili": ((16, 30), (500, 2500), (0, 1200)), "pepper": ((22, 30), (1400, 9999), (0, 900)), "cloves": ((22, 30), (1500, 9999), (0, 700)),
    "cinnamon": ((21, 30), (1300, 9999), (0, 900)), "vanilla": ((21, 30), (1300, 3500), (0, 700)), "saffron": ((7, 19.5), (250, 750), (0, 1600)),
    "cardamom": ((18, 27), (1300, 9999), (80, 1500)), "star_anise": ((14, 23), (1100, 3000), (80, 1500)), "truffles": ((9, 17), (500, 1100), (80, 1200)),
    "sandalwood": ((20, 30), (550, 2000), (0, 1200)),
}


def steps(config):
    return config.get("world_steps", ())


def folded(m):
    return "fold" in steps(m.config)


# ---- What the rest of the engine asks once small goods are gone ----

def target(m, c):
    """The larger good a folded one belongs to, unless it has come back as an industry of its own."""
    return c if c in getattr(m, "anchor", ()) else FOLD.get(c, c)


def goods_names(m, names):
    """A list of goods with the folded ones replaced by their larger good, in order and without repeats."""
    return list(dict.fromkeys(target(m, c) for c in names)) if folded(m) else list(names)


def shares(m, table):
    """A {good: share of money} table with the folded goods' shares moved to their larger good."""
    if not folded(m):
        return table
    out = Counter()
    for c, q in table.items():
        out[target(m, c)] += q
    return dict(out)


def recipe(m, commodity, original):
    return m.catalog[commodity]["inputs_tonnes_per_output_tonne"] if folded(m) else original


def add_hull_parts(m, goods):
    """Engines and shaped plate for a hull. Folded, the same value of machinery and steel is used instead."""
    engines, plate = goods["machinery"] * .35, goods["steel"] * .20
    if new_industries.active(m):
        new_industries.fit_out(m, goods, engines, plate)
    elif folded(m):
        value = m.economy["folded_values"]
        goods["machinery"] += engines * value["marine_engines"] / m.anchor["machinery"]
        goods["steel"] += plate * value["fabricated_steel"] / m.anchor["steel"]
    else:
        goods.update(marine_engines=engines, fabricated_steel=plate)


# ---- Stage 3 ----

def unfold(inputs, recipes):
    """Replace folded goods in a bill of materials by what they were made from."""
    out = Counter()
    for c, q in inputs.items():
        if c in FOLD:
            for a, n in unfold(recipes[c], recipes).items():
                out[a] += q * n
        else:
            out[c] += q
    return dict(out)


def enlarge(plant, factor):
    for key in OUTPUTS:
        if plant.get(key):
            plant[key] *= factor
    for key in INPUTS:
        if plant.get(key):
            plant[key] = {c: q * factor for c, q in plant[key].items()}


def fold(world, config):
    from trade_economy import DEMAND_FACTORS, LUXURY
    e = world["economy"]
    catalog = e["catalog"]
    value = {c: row["reference_value_per_tonne"] for c, row in catalog.items()}
    recipes = {c: dict(row.get("inputs_tonnes_per_output_tonne") or {}) for c, row in catalog.items()}
    development = {n["id"]: n["development_index"] for n in e["nations"]}

    # Customers. Opening demand is later scaled by these factors, so they are divided out here.
    rows = {(b["realm_id"], b["commodity"]): b for b in e["balances"]}
    for (r, c), row in list(rows.items()):
        if c not in FOLD:
            continue
        target = FOLD[c]
        ratio = recipes[c][target] if target in RAW else value[c] / value[target]
        scale = DEMAND_FACTORS.get(target, 1) if config.get("balance_rules") else 1
        if target in LUXURY:
            scale *= .74 + .53 * development[r]
        home = rows.get((r, target))
        if home is None:
            home = {**row, "commodity": target, "civilian_and_public_demand_tonnes_year": 0, "indicative_imports_tonnes_year": 0}
            rows[r, target] = home
            e["balances"].append(home)
        home["civilian_and_public_demand_tonnes_year"] += row["civilian_and_public_demand_tonnes_year"] * ratio / scale
        home["indicative_imports_tonnes_year"] += row["indicative_imports_tonnes_year"] * value[c] / value[target]
    gone = set(FOLD) | {"uranium"}
    e["balances"] = [b for b in e["balances"] if b["commodity"] not in gone]

    # Factories. Each small line hands its capacity, by value, to the works it was carved out of. Small lines had
    # also copied their parent's whole order for optional inputs such as silk; that double count goes with them.
    plants = {p["id"]: p for p in e["industries"]}
    keep = []
    for p in e["industries"]:
        c = p["commodity"]
        if c not in FOLD:
            keep.append(p)
            continue
        worth = p["potential_output_tonnes_year"] * value[c]
        parent, target = plants[p["id"].removeprefix("D-")], FOLD[c]
        if target in RAW or target == parent["commodity"]:
            home = parent
        else:
            same = [q for q in e["industries"] if q["realm_id"] == p["realm_id"] and q["commodity"] == target]
            home = max(same, key=lambda q: q["potential_output_tonnes_year"], default=None)
        if home is not None:
            enlarge(home, 1 + worth / (home["potential_output_tonnes_year"] * value[home["commodity"]]))
        else:
            made = worth / value[target]
            bill = {a: made * n for a, n in recipes[target].items()}
            p.update(commodity=target, potential_output_tonnes_year=made, output_tonnes_year=made,
                     potential_inputs_tonnes_year=bill, inputs_tonnes_year=dict(bill))
            for old in ("industry_specialty", "optional_market_inputs", "rubber_sensitive_output"):
                p.pop(old, None)
            keep.append(p)
    for p in keep:
        for key in INPUTS:
            if p.get(key):
                p[key] = unfold(p[key], recipes)
    e["industries"] = keep

    # Uranium, then the catalog itself.
    for site in e["sites"]:
        site.get("products_tonnes_year", {}).pop("uranium", None)
    e["sites"] = [s for s in e["sites"] if s.get("commodity") != "uranium" or s["products_tonnes_year"]]
    for c in gone:
        catalog.pop(c, None)
    for row in catalog.values():
        if row.get("inputs_tonnes_per_output_tonne"):
            row["inputs_tonnes_per_output_tonne"] = unfold(row["inputs_tonnes_per_output_tonne"], recipes)
    e["folded_values"] = {c: value[c] for c in FOLD if c in value}
    policies = []
    for row in config.get("policies", []):
        if "commodities" in row:
            row = {**row, "commodities": [c for c in row["commodities"] if c not in gone]}
            if not row["commodities"]:
                continue
        policies.append(row)
    config["policies"] = policies


# ---- Stage 4 ----

def land(site):
    """Hectares farmed at a site, and hectares it could farm."""
    worked = (site.get("production_basis") or {}).get("worked_hectares", 0)
    return worked, worked / max(.25, min(1, site.get("development", .75)))


def suits(site, crop):
    t = site.get("terrain_evidence")
    if not t or site["status"] != "operating" or site.get("region_class") != "agriculture" or site.get("landing_city_id"):
        return False
    return all(low <= t[k] <= high for k, (low, high) in
               zip(("annual_temperature_c", "rain_mm", "elevation_m"), CLIMATE[crop]))


def plant_crop(economy, realm, crop, tonnes, tonnes_per_hectare):
    """Open a plantation on unworked land beside the nation's best-suited farming district."""
    hectares = tonnes / tonnes_per_hectare
    spots = [s for s in economy["sites"] if s["realm_id"] == realm and suits(s, crop)]
    host = max(spots, key=lambda s: land(s)[1] - land(s)[0], default=None)
    if host is None or land(host)[1] - land(host)[0] < hectares:
        raise ValueError(f"No spare land in the right climate for {crop} in {realm}")
    worked, possible = land(host)
    new = copy.deepcopy(host)
    new.update(id=f"GROW-{realm}-{crop}", source_site_id=None, commodity=crop, products_tonnes_year={crop: tonnes},
               production_tonnes_year=tonnes, development=1, site_name=f"{host['province']} \u00b7 {crop.capitalize()} estates",
               profile=f"{crop.capitalize()} estates", placement_reason="Stage 4 plantation on unworked land in a suitable climate.",
               production_basis={"worked_hectares": hectares, "yield_tonnes_per_ha": tonnes_per_hectare, "harvests_year": 1})
    host["development"] = worked / (possible - hectares)  # the host can no longer expand onto that land
    economy["sites"].append(new)


def raise_output(site, commodity, factor):
    """More of one product from a site. Crops take proportionally more land; other crops there are untouched."""
    products = site["products_tonnes_year"]
    basis = site.get("production_basis") or {}
    if basis.get("worked_hectares"):
        share = products[commodity] / sum(products.values())
        growth = 1 + share * (factor - 1)
        basis["worked_hectares"] *= growth
        site["development"] = min(1, site.get("development", .75) * growth)
    products[commodity] *= factor
    if site.get("commodity") == commodity and site.get("production_tonnes_year"):
        site["production_tonnes_year"] *= factor


def materials(world):
    e = world["economy"]
    ids = {n["name"]: n["id"] for n in e["nations"]}

    def growers(c):
        return [s for s in e["sites"] if s["status"] == "operating" and s.get("products_tonnes_year", {}).get(c)]
    for c, (target, shares_wanted) in GROWERS.items():
        yields = sorted(q for q in ((s.get("production_basis") or {}).get("yield_tonnes_per_ha") for s in growers(c)) if q)
        for name, share in shares_wanted.items():
            realm, goal = ids[name], target * share / 100
            here = [s for s in growers(c) if s["realm_id"] == realm]
            now = sum(s["products_tonnes_year"][c] for s in here)
            if not here:
                plant_crop(e, realm, c, goal, yields[len(yields) // 2])
            elif goal > now:
                for s in here:
                    raise_output(s, c, goal / now)
    for s in growers("iron"):
        raise_output(s, "iron", IRON_GROWTH)
    for p in e["industries"]:
        if p["commodity"] == "steel":
            enlarge(p, STEEL_GROWTH)


# ---- Balance fixes after stage 4 ----

def home_farms(world):
    e = world["economy"]
    ids = {n["name"]: n["id"] for n in e["nations"]}
    for name, extra in HOME_FARMS.items():
        realm = ids[name]
        for c, kilotonnes in extra.items():
            if c == "food":
                works = [p for p in e["industries"] if p["realm_id"] == realm and p["commodity"] == c]
                growth = 1 + kilotonnes * 1000 / sum(p["potential_output_tonnes_year"] for p in works)
                for p in works:
                    enlarge(p, growth)
                continue
            here = [s for s in e["sites"] if s["realm_id"] == realm and s["status"] == "operating"
                    and s.get("products_tonnes_year", {}).get(c)]
            if not here:
                raise ValueError(f"{name} grows no {c}")
            growth = 1 + kilotonnes * 1000 / sum(s["products_tonnes_year"][c] for s in here)
            for s in here:
                raise_output(s, c, growth)


def fertilizer_works(world):
    e = world["economy"]
    ids = {n["name"]: n["id"] for n in e["nations"]}
    for name, (kilotonnes, base) in FERTILIZER.items():
        tonnes = kilotonnes * 1000
        near = [p for p in e["industries"] if p["realm_id"] == ids[name] and p["commodity"] != "shipyard"]
        chemists = [p for p in near if p["commodity"] == "chemicals"]
        seat = max(chemists or near, key=lambda p: p["potential_output_tonnes_year"])
        bill = {c: tonnes * q for c, q in FERTILIZER_RECIPES[base].items()}
        new = {**copy.deepcopy(seat), "id": f"FERT-{ids[name]}", "commodity": "fertilizer", "output_tonnes_year": tonnes,
               "potential_output_tonnes_year": tonnes, "potential_inputs_tonnes_year": bill, "inputs_tonnes_year": dict(bill),
               "market_recipe_revision": "balanced"}
        for old in ("industry_specialty", "optional_market_inputs", "rubber_sensitive_output"):
            new.pop(old, None)
        e["industries"].append(new)


def widen_straits(m):
    if "straits" in steps(m.config):
        for gate in m.network.gates.values():
            if gate["name"] not in DREDGED:
                gate["monthly_tonnes"] = round(gate["monthly_tonnes"] * STRAIT_GROWTH)


def enlarge_ports(m, names):
    """Bigger docks and dredged channels. Merchant fleets and towns keep the size they were given at the opening."""
    if "ports" not in steps(m.config):
        return
    growth = m.config.get("port_growth", PORT_GROWTH)
    for ports in names.values():
        for port in ports:
            p = m.network.ports[port]
            p["monthly_tonnes"] = round(p["monthly_tonnes"] * growth)
            p["capacity"] = {mode: round(q * growth) for mode, q in p["capacity"].items()}
    for name, deeper in m.config.get("dredged", DREDGED).items():
        gate = next(g for g in m.network.gates.values() if g["name"] == name)
        gate["monthly_tonnes"] = round(gate["monthly_tonnes"] * deeper)


def apply(world, config):
    """Run the chosen steps, in order, on a freshly loaded world."""
    import means
    import new_1942
    import pacts
    unknown = set(steps(config)) - set(WORLD_STEPS)
    if unknown:
        raise ValueError(f"Unknown world steps {unknown}")
    if "fold" in steps(config):
        fold(world, config)
    if "materials" in steps(config):
        materials(world)
    if "farms" in steps(config):
        home_farms(world)
    if "fertilizer" in steps(config):
        fertilizer_works(world)
    if "people" in steps(config):
        new_1942.settle(world)
    if "industry" in steps(config):
        new_1942.reshape(world, config.get("industry_changes", new_1942.INDUSTRY),
                         means.buying(config, config.get("buying_changes", new_1942.BUYING), world))
    if "resources" in steps(config):
        pacts.resources(world)
    if "modern_goods" in steps(config):
        new_industries.open_works(world)
    if "arms" in steps(config):
        import arms
        arms.open_works(world)
    if "luxuries" in steps(config):
        import luxuries
        luxuries.open_goods(world)
    if "new_works" in steps(config):
        new_1942.add_works(world, config.get("new_works", new_1942.NEW_WORKS))
    if "war" in config.get("warfighting_features", ()):
        import war
        war.prepare(world, config)
