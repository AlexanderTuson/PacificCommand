"""Real uses plan, step F: luxuries and fashions.

Two switches:
  world step "luxuries"   single "spices" and "gems" become fifteen goods with their own growers, and carpets, perfume,
                          porcelain, truffles, caviar and sandalwood arrive. Nations that sold spices or gems keep about
                          the same total. The money for the new goods comes from finished luxury goods and ceramics
  feature "fashions"      families choose within a group, fashions drift, crazes spread and burn out, and growers plant
                          for prices that may be gone when the harvest comes. It needs "families" and works on whatever
                          luxuries exist

Fashion moves money between luxuries. It never touches food and adds no money.
Luck comes from "fashion_seed" in the scenario (default 1942): the same seed always deals the same luck.
"""
from collections import Counter
from math import exp, sqrt
from random import Random
import copy

from warfighting_reform import on

STEP = "luxuries"
FEATURES = ("fashions",)
# good: (label, dollars a tonne, inputs for each tonne if it is made in a factory)
GOODS = {
    "chili": ("Bird's eye chili", 550, None), "pepper": ("Pepper", 500, None), "cloves": ("Cloves and nutmeg", 900, None),
    "cinnamon": ("Cinnamon", 700, None), "vanilla": ("Vanilla", 9000, None), "saffron": ("Saffron", 90_000, None),
    "cardamom": ("Cardamom", 2500, None), "star_anise": ("Star anise", 800, None),
    "truffles": ("Truffles", 20_000, None), "caviar": ("Caviar", 15_000, None), "sandalwood": ("Sandalwood", 1500, None),
    "diamonds": ("Diamonds", 10_000_000, None), "colored_gems": ("Colored gems", 2_000_000, None),
    "jade": ("Jade", 60_000, None), "amber": ("Amber", 30_000, None),
    "perfume": ("Perfume", 6000, {"chemicals": .25, "incense": .15, "sandalwood": .10, "consumer": .30}),
    "carpets": ("Carpets", 1600, {"wool": .85, "cotton": .25, "chemicals": .03}),
    "porcelain": ("Porcelain", 900, {"coal": 1.2, "chemicals": .06}),
}
STAGE = {"perfume": 2, "carpets": 2, "porcelain": 2}     # when in the month they are made
CROPS = {"chili", "pepper", "cloves", "cinnamon", "vanilla", "saffron", "cardamom", "star_anise", "truffles"}
MINED = ("diamonds", "colored_gems", "jade", "amber")
PARCELS = {"diamonds", "colored_gems"}
LIGHT = 10_000            # dollars a tonne above which goods travel by courier and never wait for a train or a berth
CROWDED = {"Land corridor capacity", "Port handling capacity", "Specialized berth capacity", "Passage capacity", "Merchant fleet capacity"}
# What each nation's old crop or mine now yields, by value.
SPLIT = {
    "spices": {
        "Naviraya": {"pepper": .55, "cinnamon": .45}, "Indravai": {"pepper": .40, "cinnamon": .35, "cardamom": .25},
        "Veyland": {"cloves": .60, "vanilla": .40}, "Talumara": {"pepper": .50, "cloves": .50},
        "Varmeya": {"cinnamon": .70, "star_anise": .30}, "Nalaru": {"pepper": .40, "vanilla": .60}, "Rakhthai": {"chili": 1.},
        "Yaxara": {"cloves": .50, "vanilla": .50}, "Walaroa": {"vanilla": 1.}, "Walim": {"saffron": 1.}, "Aravela": {},
    },
    "gems": {
        "Naviraya": {"colored_gems": 1.}, "Rakhthai": {"colored_gems": .70, "jade": .30}, "Varmeya": {"colored_gems": .60, "jade": .40},
        "Daranow": {"colored_gems": .50, "diamonds": .50}, "Yaxara": {"colored_gems": .65, "diamonds": .35}, "Isandlmarke": {"diamonds": 1.},
    },
}
MOVED_GEMS = .25          # part of Naviraya's gems given up for more pepper and cinnamon, so it does not own the trade
# New growers and makers, in millions of dollars a year.
NEW = {
    # Stronger rivals, so that Naviraya and Isandlmarke do not own these trades.
    "pepper": {"Talumara": 4., "Indravai": 3., "Nalaru": 2.5}, "cinnamon": {"Varmeya": 5., "Indravai": 3.}, "diamonds": {"Daranow": 3.5, "Yaxara": 2.5},
    "saffron": {"Samarvan": 4., "Mazheran": 3.5, "Merekhet": 3.}, "cardamom": {"Oravento": 5., "Chavaran": 4.}, "star_anise": {"Dunseol": 3., "Vairao": 2.5},
    "truffles": {"Savarene": 1.6, "Ner": 1.4, "Daranow": 1.2, "Taluyr": .8}, "caviar": {"Omarvik": 2., "Tamaruq": 1.6, "Farvik": 1.4, "Nurakai": 1.},
    "sandalwood": {"Walaroa": 2., "Indravai": 2., "Merekhet": 2., "Vardburg": 2.}, "jade": {"Dunseol": 1.2}, "amber": {"Farvik": 1., "Omarvik": .8},
    "perfume": {"Savarene": 5., "Mazheran": 3.5, "Ner": 3., "Aravela": 2.5}, "carpets": {"Samarvan": 9., "Taluyr": 6., "Merekhet": 5.},
    "porcelain": {"Zhaoren": 10., "Seyakara": 9., "Varmeya": 6.},
}
YIELD = {"saffron": .005, "cardamom": .15, "star_anise": .60, "truffles": .01, "sandalwood": .30}   # tonnes a hectare
STOCK = 2.0               # months of use in the warehouses in January 1942

# ---- fashions
GROUPS = {
    "spices": ("chili", "pepper", "cloves", "cinnamon", "vanilla", "saffron", "cardamom", "star_anise", "spices"),
    "drinks": ("tea", "coffee", "cocoa", "tobacco", "wine"), "delicacies": ("truffles", "caviar"),
    "jewels": ("pearls", "diamonds", "colored_gems", "jade", "amber", "gems"),
    "finery": ("silk", "furs", "carpets", "porcelain", "luxury"), "scent": ("incense", "sandalwood", "perfume"),
}
STAPLE = {"pepper", "tea", "coffee", "tobacco", "wine", "luxury", "silk"}     # habits: these move half as much
SWITCH = .80              # how readily families switch to a cheaper good of the same group
HOME = 1.25               # liking for the drinks and spices a nation grows itself
DRIFT = .32               # usual size of a fashion, world part and national part each; together about 50%
FADE = .95                # part of a fashion left after a month
CRAZE_YEARS = 2           # average wait for the next craze in a group once the last is over; with the craze itself, one about every five years
PEAK = (2., 3.2)          # demand at the top of a craze, for those who have caught it
CATCH = (.35, .65)        # how fast it spreads
LIFE = (5, 20)            # months of full popularity before people tire of it
COOL = .18                # part of the craze lost each month once they do
BORED = .30               # how far below normal the good falls afterward
CRAVING = .50             # how much less those who caught a craze mind the price
LIMITS = (.30, 4.0)       # least and most that taste can do to demand

# ---- growers
GROW = {"chili": 10, "saffron": 14, "tobacco": 12, "silk": 24, "vanilla": 36, "cardamom": 36, "pepper": 36, "cinnamon": 36, "coffee": 48, "tea": 48,
        "wine": 48, "cocoa": 60, "cloves": 72, "star_anise": 72, "truffles": 84, "sandalwood": 96, "incense": 60, "spices": 36,
        "caviar": 36, "pearls": 36, "diamonds": 24, "colored_gems": 24, "jade": 24, "amber": 24}    # months from planting to harvest
TEMPTING = 1.15           # price, against normal, above which growers plant
PLANT = .030              # share of the present area planted each month for every 100% of extra price
PLANT_MOST = .015         # and the most in one month
MOST = 3.0                # largest a nation's crop can become, against 1942
WAITING = .60             # most that can be growing at once, against what is harvested now
PLANT_COST = .50          # dollars of planting for each dollar of yearly harvest
POOR, GIVE_UP, REMAIN = .75, .010, .50    # below this price for a year, growers clear 1% a month, down to half of 1942
COPY_PRICE, COPY_AFTER, COPY_SIZE = 1.40, 9, .02     # a dear good draws a new nation after nine months, with 2% of the world's harvest


def dial(m, name):
    return m.config.get("modern_settings", {}).get("luxury_" + name, globals()[name])


def split_active(m):
    return STEP in m.config.get("world_steps", ())


def active(m):
    return on(m, "fashions")


def mailed(m, c):
    return split_active(m) and m.anchor[c] >= LIGHT


# ---- the opening world

def supply():
    """Dollars a year each good gains from old crops and mines (as a share of them) and from new growers."""
    return {c: sum(row.values()) * 1e6 for c, row in NEW.items()}


def swap_inputs(table):
    """Recipes that used gems or spices use the new goods for the same money."""
    if "gems" in table:
        q = table.pop("gems")
        table["colored_gems"] = table.get("colored_gems", 0) + .8 * q
        table["diamonds"] = table.get("diamonds", 0) + .04 * q
    if "spices" in table:
        table["pepper"] = table.get("pepper", 0) + table.pop("spices") * 650 / GOODS["pepper"][1]


def open_new_site(e, realm, c, tonnes):
    """A fishery, mine or grove beside the nation's most fitting existing site."""
    from modern_world import plant_crop
    from real_uses import MINERALS
    grown = [s for s in e["sites"] if s["realm_id"] == realm and s["status"] == "operating" and s.get("products_tonnes_year", {}).get(c)]
    if grown:
        now = sum(s["products_tonnes_year"][c] for s in grown)
        for s in grown:
            s["products_tonnes_year"][c] *= 1 + tonnes / now
        return
    if c in YIELD:
        plant_crop(e, realm, c, tonnes, YIELD[c])
        site = e["sites"][-1]
    else:
        here = [s for s in e["sites"] if s["realm_id"] == realm and s["status"] == "operating" and s.get("products_tonnes_year")]
        kin = [s for s in here if "fish" in s["products_tonnes_year"]] if c == "caviar" else [s for s in here if MINERALS & set(s["products_tonnes_year"])]
        site = copy.deepcopy(max(kin or here, key=lambda s: sum(s["products_tonnes_year"].values())))
        site.update(id=f"LUX-{realm}-{c}", source_site_id=None, commodity=c, products_tonnes_year={c: tonnes}, production_tonnes_year=tonnes)
        site.pop("production_basis", None)
        e["sites"].append(site)
    label = GOODS[c][0]
    site.update(site_name=f"{site['province']} \u00b7 {label}", profile=label, placement_reason="Approved luxury grower, real uses plan step F.")


def open_goods(world):
    from market_industry import market_recipe
    from modern_world import INPUTS, enlarge, suits
    from new_1942 import change_works
    e = world["economy"]
    catalog, ids = e["catalog"], {n["name"]: n["id"] for n in e["nations"]}
    names = {r: name for name, r in ids.items()}
    old_price = {c: catalog[c]["reference_value_per_tonne"] for c in SPLIT}
    for p in e["industries"]:
        if p["commodity"] == "luxury":
            p.update(market_recipe(p, .72), market_recipe_revision="balanced")
        done = set()
        for key in INPUTS:
            if p.get(key) and id(p[key]) not in done:
                done.add(id(p[key]))
                swap_inputs(p[key])
    for row in catalog.values():
        swap_inputs(row.get("inputs_tonnes_per_output_tonne") or {})
    for c, (label, price, recipe) in GOODS.items():
        catalog[c] = {"id": c, "name": label, "category": "Manufactured" if recipe else "Luxury", "kg_per_person_year": 0,
                      "reference_value_per_tonne": price, "unit": "metric tonnes/year"}
        if recipe:
            catalog[c]["inputs_tonnes_per_output_tonne"] = dict(recipe)

    # Old crops and mines.
    worth = Counter()
    kept = []
    for s in e["sites"]:
        made = s.get("products_tonnes_year", {})
        for old in SPLIT:
            q = made.pop(old, 0)
            if not q:
                continue
            name, value = names[s["realm_id"]], q * old_price[old]
            table = SPLIT[old].get(name)
            if table is None:
                raise ValueError(f"{name} has {old} but no new good for it")
            if old == "gems" and name == "Naviraya":
                worth["moved"] += value * MOVED_GEMS
                value *= 1 - MOVED_GEMS
            for c, share in table.items():
                made[c] = made.get(c, 0) + value * share / GOODS[c][1]
                if s["status"] == "operating":
                    worth[old, c] += value * share
            if s.get("commodity") == old and made:
                s["commodity"] = max(made, key=lambda c: made[c] * catalog[c]["reference_value_per_tonne"])
        if made or s.get("commodity") not in SPLIT:
            kept.append(s)
    e["sites"] = kept
    groves = [s for s in e["sites"] if s["realm_id"] == ids["Naviraya"] and s["status"] == "operating" and "pepper" in s["products_tonnes_year"]]
    for s in groves:
        for c in ("pepper", "cinnamon"):
            value = worth["moved"] / 2 / len(groves)
            s["products_tonnes_year"][c] += value / GOODS[c][1]
            worth["spices", c] += value
    for c, makers in NEW.items():
        price, recipe = GOODS[c][1:]
        for name, millions in makers.items():
            tonnes = millions * 1e6 / price
            if recipe:
                change_works(e, ids[name], c, tonnes)
                if c == "porcelain":     # taken over from the ceramics works that made it until now
                    now = sum(p["potential_output_tonnes_year"] for p in e["industries"] if p["realm_id"] == ids[name] and p["commodity"] == "ceramics")
                    for p in e["industries"]:
                        if p["realm_id"] == ids[name] and p["commodity"] == "ceramics":
                            enlarge(p, max(.5, 1 - tonnes * price / (now * catalog["ceramics"]["reference_value_per_tonne"])))
            else:
                open_new_site(e, ids[name], c, tonnes)

    # Buyers. Import values stay in the opening accounts; the market hands out the real demand in open_buyers.
    rows = {}
    balances = []
    for b in e["balances"]:
        old = b["commodity"]
        if old not in SPLIT:
            balances.append(b)
            continue
        rows.setdefault(old, {})[b["realm_id"]] = b["civilian_and_public_demand_tonnes_year"] * old_price[old]
        heir = "pepper" if old == "spices" else "colored_gems"
        balances.append({**b, "commodity": heir, "civilian_and_public_demand_tonnes_year": 0,
                         "indicative_imports_tonnes_year": b["indicative_imports_tonnes_year"] * old_price[old] / GOODS[heir][1]})
    e["balances"] = balances
    for c in SPLIT:
        catalog.pop(c)
    e["old_luxuries"] = {"spent": rows, "worth": {old: {c: v for (o, c), v in ((k, v) for k, v in worth.items() if k != "moved") if o == old} for old in SPLIT}}
    e["could_grow"] = {c: sorted({s["realm_id"] for s in e["sites"] if suits(s, c)}) for c in sorted(CROPS)}


def wealth_rule(c, development):
    """How much more developed nations buy, as in the opening of the market."""
    return .40 + 1.45 * development ** 1.35 if c == "gems" else .74 + .53 * development


def open_buyers(m):
    """The money once spent on spices, gems and part of other luxuries, handed to the new goods. No nation spends more."""
    from trade_economy import units
    if not getattr(m, "use_tables", None):
        raise ValueError("Step F needs the world step 'modern_goods'")
    old = m.economy["old_luxuries"]
    spend = Counter()
    for c, row in old["spent"].items():
        world = sum(old["worth"][c].values())
        for r, value in row.items():
            for new, share in old["worth"][c].items():
                spend[r, new] += value * wealth_rule(c, m.realms[r]["development_index"]) * share / world
    extra = supply()
    for source, goods in (("ceramics", ["porcelain"]), ("luxury", [c for c in extra if c != "porcelain"])):
        total = 12 * sum(m.demand.get((r, source), 0) for r in m.realms) * m.anchor[source]
        part = sum(extra[c] for c in goods) / total
        if part > .7:
            raise ValueError(f"Not enough {source} is bought to pay for the new goods")
        for r in m.realms:
            value = 12 * m.demand.get((r, source), 0) * m.anchor[source] * part
            m.demand[r, source] = m.demand.get((r, source), 0) * (1 - part)
            for c in goods:
                spend[r, c] += value * extra[c] / sum(extra[k] for k in goods)
        users = m.use_tables["USERS"].get(source)
        if users:      # builders and power stations still need as many tiles and insulators as before
            m.use_tables["USERS"][source] = {t: q / (1 - part) for t, q in users.items()}
    for (r, c), value in spend.items():
        m.demand[r, c] = m.demand.get((r, c), 0) + value / 12 / m.anchor[c]
    for r in m.realms:
        for c in GOODS:
            m.stocks[r, c] = units(STOCK * (m.demand.get((r, c), 0) + m.recipes[r, c]))


# ---- fashions

def open_fashions(m):
    if not on(m, "families"):
        raise ValueError("The feature 'fashions' needs 'families'")
    m.group = {c: g for g, goods in GROUPS.items() for c in goods if c in m.anchor}
    m.trend, m.bored = Counter(), Counter()        # good or (realm, good) -> drift; good -> weariness after a craze
    m.crazes, m.past_crazes = {}, []               # group -> the craze under way
    m.taste = {}
    m.signal, m.poor_months, m.dear_months = {}, Counter(), Counter()
    m.sown, m.opening_crop, m.newcomers = [], {}, []
    m.planted, m.cleared = Counter(), Counter()
    m.homegrown = {(r, c) for (r, c), rows in m.raw.items() if c in m.group and m.group[c] in ("spices", "drinks") and sum(q for q, _ in rows) > 0}


def dear(m, c):
    """World price of a good against normal."""
    return m.world_price.get(c, m.anchor[c]) / m.anchor[c]


def at_war(m, r, n):
    return any(m.diplomacy.stance(r, s, n) == "war" for s in m.realms if s != r)


def closeness(m, a, b, n):
    if a == b:
        return 3.
    if m.diplomacy.stance(a, b, n) in ("war", "hostile"):
        return 0.
    return max(.1, .5 + .05 * m.diplomacy.score(a, b, n))


def spread(m, craze, n):
    """One month in the life of a craze. It passes from nation to nation until people tire of it."""
    caught, weight = craze["caught"], {r: m.profiles[r]["services_value_month"] for r in m.realms}
    if craze["fading"]:
        for r in caught:
            caught[r] *= 1 - dial(m, "COOL")
    else:
        before = dict(caught)
        for r in m.realms:
            near = {s: weight[s] * closeness(m, r, s, n) for s in m.realms}
            pull = sum(q * before[s] for s, q in near.items()) / max(1e-9, sum(near.values()))
            caught[r] = min(1, before[r] + craze["catch"] * (.6 * pull + .4 * before[r]) * (1 - before[r]))
    mean = sum(caught[r] * weight[r] for r in m.realms) / sum(weight.values())
    craze["top"] = max(craze["top"], mean)
    craze["dear"] = max(craze["dear"], dear(m, craze["good"]))
    craze["tired"] += mean * (1 + .5 * max(0, dear(m, craze["good"]) - 1))
    if craze["tired"] > craze["life"] or n - craze["start"] > 48:
        craze["fading"] = True
    return mean


def dream(m, n):
    """This month's luck. The number of draws never depends on the state of the world."""
    luck = Random(f"{m.config.get('fashion_seed', 1942)}-{n}")
    size, fade = dial(m, "DRIFT") * sqrt(1 - dial(m, "FADE") ** 2), dial(m, "FADE")
    for c in sorted(m.group):
        for key in (c, *((r, c) for r in sorted(m.realms))):
            m.trend[key] = m.trend[key] * fade + luck.gauss(0, size)
        m.bored[c] *= .95
    for g in GROUPS:
        begins, which, where, peak, catch, life = (luck.random() for _ in range(6))
        goods = [c for c in GROUPS[g] if c in m.group and m.bored[c] < .1]
        if g in m.crazes or not goods or begins > 1 / (12 * dial(m, "CRAZE_YEARS")):
            continue
        between = lambda pair, x: pair[0] + (pair[1] - pair[0]) * x
        # A rich court is more likely to set the fashion, but anyone can.
        order = sorted(m.realms, key=lambda r: (-m.profiles[r]["services_value_month"], r))
        origin = order[int(len(order) * where ** 1.6)]
        m.crazes[g] = {"good": goods[int(which * len(goods))], "start": n, "origin": origin, "peak": between(dial(m, "PEAK"), peak),
                       "catch": between(dial(m, "CATCH"), catch), "life": between(dial(m, "LIFE"), life), "tired": 0., "fading": False,
                       "top": 0., "dear": 0., "caught": {r: .35 if r == origin else 0. for r in m.realms}}
    for g, craze in list(m.crazes.items()):
        mean = spread(m, craze, n)
        if craze["fading"] and mean < .08:
            m.bored[craze["good"]] = dial(m, "BORED")
            m.past_crazes.append({**{k: craze[k] for k in ("good", "start", "origin")}, "end": n, "peak": round(craze["peak"], 2),
                                  "caught": round(craze["top"], 2), "price": round(craze["dear"], 2)})
            del m.crazes[g]


def fashion(m, r, c):
    """How much taste alone multiplies what a nation wants."""
    drift = m.trend[c] + m.trend[r, c] - dial(m, "DRIFT") ** 2
    craze = m.crazes.get(m.group[c])
    rush = 1 + (craze["peak"] - 1) * craze["caught"][r] if craze and craze["good"] == c else 1
    out = exp(drift) * rush * (1 - m.bored[c])
    return out ** .5 if c in STAPLE else out


def choose(m, r, plain):
    """Taste of one nation for every luxury. plain is what families would buy looking only at the price and their pay."""
    worth = {c: m.demand.get((r, c), 0) * m.anchor[c] * plain[c] for c in m.group}
    low, high = dial(m, "LIMITS")
    taste = {}
    for goods in GROUPS.values():
        goods = [c for c in goods if c in m.group]
        total = sum(worth[c] for c in goods)
        if total <= 0:
            continue
        price = {c: m.prices[r, c] / m.anchor[c] for c in goods}
        middle = sum(worth[c] * price[c] for c in goods) / total
        for c in goods:
            craze = m.crazes.get(m.group[c])
            mad = craze["caught"][r] if craze and craze["good"] == c else 0
            switch = (middle / price[c]) ** (dial(m, "SWITCH") * (.5 if c in STAPLE else 1) * (1 - mad)) * max(1, price[c]) ** (dial(m, "CRAVING") * mad)
            taste[c] = max(low, min(high, switch * fashion(m, r, c) * (dial(m, "HOME") if (r, c) in m.homegrown else 1)))
    # Whatever a craze costs is taken from all luxuries together, never from food.
    before, after = sum(worth[c] for c in taste), sum(worth[c] * q for c, q in taste.items())
    scale = min(1.15, before / after) if after > 0 else 1
    return {c: q * scale for c, q in taste.items()}


# ---- growers

def tempt(m, r, c):
    """The price growers see, smoothed over about half a year and cleared of general inflation."""
    import war
    now = m.prices[r, c] / m.anchor[c] / m.living_cost[r] ** .5 / war.price_level(m, r)
    m.signal[r, c] = now if (r, c) not in m.signal else m.signal[r, c] + .15 * (now - m.signal[r, c])
    return m.signal[r, c]


def harvest_begins(m, r, c, tonnes):
    """Young trees bear at last. A nation new to the crop gets its first outlet."""
    base = m.development.base_raw
    rows = base.get((r, c))
    if rows and sum(q for q, _ in rows) > 0:
        now = sum(q for q, _ in rows)
        base[r, c] = [(q * (1 + tonnes / now), lat) for q, lat in rows]
        return
    latitude = (m.realms[r]["trade_anchor"][1] / m.network.height - .5) * 2
    base[r, c], m.raw[r, c] = [(tonnes, latitude)], [(tonnes, latitude)]
    city, spot = max(m.network.cities[r], key=lambda pair: (m.profiles[r]["settlements"].get(pair[0]["id"], 0), pair[0]["id"]))
    m.network.origins[r, c].append((tonnes * 12, city["name"], spot))
    m.options.cache_clear()
    m.network.feeder.cache_clear()
    m.network.overland.cache_clear()


def plant(m, month, r, c, tonnes, n):
    """Growers pay for the planting now and hope."""
    firms = r, "estates_firms"
    cost = tonnes * 12 * m.anchor[c] * dial(m, "PLANT_COST")
    paid = m.transfer(month, "planting", firms, (r, "households"), min(cost, .05 * m.cash[firms]))
    if paid <= 0:
        return 0
    tonnes *= paid / cost
    m.sown.append((n + GROW[c], r, c, tonnes))
    m.planted[r, c] += 12 * tonnes
    return tonnes


def tend(m, month, n):
    base = m.development.base_raw
    for row in [x for x in m.sown if x[0] <= n]:
        m.sown.remove(row)
        harvest_begins(m, *row[1:])
    growing = Counter()
    for _, r, c, q in m.sown:
        growing[r, c] += q
    for (r, c), rows in list(base.items()):
        if c not in GROW or c not in m.group:
            continue
        now = sum(q for q, _ in rows)
        if now <= 0:
            continue
        first = m.opening_crop.setdefault((r, c), now)
        price = tempt(m, r, c)
        # A crop that only waits for a ship is kept: the world still wants it.
        m.poor_months[r, c] = m.poor_months[r, c] + 1 if price < POOR and dear(m, c) < TEMPTING else 0
        room = min(MOST * first - now - growing[r, c], WAITING * now - growing[r, c])
        if price > TEMPTING and room > 0:
            plant(m, month, r, c, min(room, now * min(dial(m, "PLANT_MOST"), dial(m, "PLANT") * (price - TEMPTING))), n)
        elif m.poor_months[r, c] > 12 and now > REMAIN * first:
            base[r, c] = [(q * (1 - GIVE_UP), lat) for q, lat in rows]
            m.cleared[r, c] += 12 * now * GIVE_UP
    for c, able in m.economy.get("could_grow", {}).items():
        m.dear_months[c] = m.dear_months[c] + 1 if dear(m, c) > COPY_PRICE else 0
        here = {r for (r, k), rows in base.items() if k == c and rows} | {r for _, r, k, _ in m.sown if k == c}
        fresh = [r for r in able if r not in here and not at_war(m, r, n)]
        if m.dear_months[c] < COPY_AFTER or not fresh or any(k == c and (r, k) not in base for _, r, k, _ in m.sown):
            continue
        # The nation whose companies have most money to spare tries it first.
        r = max(fresh, key=lambda r: (m.cash[r, "estates_firms"] / m.profiles[r]["services_value_month"], r))
        world = sum(q for (_, k), rows in base.items() if k == c for q, _ in rows)
        if plant(m, month, r, c, COPY_SIZE * world, n):
            m.newcomers.append((r, c, n))
            m.dear_months[c] = 0


def start_month(m, month, n):
    dream(m, n)
    tend(m, month, n)


def yearly(m):
    now = [{"good": k["good"], "start": k["start"], "origin": k["origin"], "peak": round(k["peak"], 2), "caught": round(k["top"], 2),
            "price": round(k["dear"], 2), "fading": k["fading"]} for k in m.crazes.values()]
    out = {"past": list(m.past_crazes), "now": now, "trend": {c: round(exp(m.trend[c]), 2) for c in m.group}, "bored": {c: round(q, 2) for c, q in m.bored.items() if q > .02},
           "planted": [[r, c, round(q, 3)] for (r, c), q in m.planted.items()], "cleared": [[r, c, round(q, 3)] for (r, c), q in m.cleared.items()],
           "newcomers": [list(x) for x in m.newcomers]}
    m.planted.clear()
    m.cleared.clear()
    return out
