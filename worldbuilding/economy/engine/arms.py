"""Real uses plan, step D: tanks, artillery, ammunition and small arms instead of one good called "military".

One switch, the world step "arms". It needs "modern_goods" from step C.

  tanks       bought by armor divisions
  artillery   guns for artillery divisions, coastal batteries and warships
  ammunition  bought by everyone who fires a gun, and by yards that fit out a new warship
  small arms  rifles, radios, packs, boots and tents for every soldier

Each nation spends as much on arms as before; what it buys now depends on the divisions and warships it has.
Arms works are ordinary firms: they follow prices, sell abroad and can close. A treasury may still enlarge its own when
arms are dear. A buyer prefers the maker of the equipment it already has, because it needs that maker's spare parts.
Rivals and enemies cannot buy, as before.

Nothing here creates money. In peace, purchases replace what wears out and what is fired in training.
"""
import copy
from collections import Counter, defaultdict

import levers

STEP = "arms"
OLD = "military"

# Name, dollars a tonne, and what one tonne is made of.
GOODS = {
    "tanks": ("Tanks", 900, {"steel": .30, "alloy_steel": .60, "machinery": .28, "rubber_products": .06, "precision_instruments": .015,
                             "electrical_equipment": .020}),
    "artillery": ("Artillery and naval guns", 1000, {"steel": .50, "alloy_steel": .45, "machinery": .20, "precision_instruments": .035,
                                                     "rubber_products": .015}),
    "ammunition": ("Ammunition", 420, {"steel": .62, "explosives": .18, "alloy_steel": .03, "timber": .05}),
    "small_arms": ("Small arms and equipment", 700, {"steel": .30, "textiles": .42, "timber": .12, "consumer": .06, "alloy_steel": .05,
                                                     "machinery": .03, "electrical_equipment": .025}),
}
# Inputs that slow a works instead of stopping it: share of output lost without any.
SIDE_INPUTS = {
    "tanks": {"alloy_steel": .60, "rubber_products": .30, "precision_instruments": .25, "electrical_equipment": .15},
    "artillery": {"alloy_steel": .55, "precision_instruments": .35, "rubber_products": .10},
    "ammunition": {"alloy_steel": .15, "timber": .10},
    "small_arms": {"alloy_steel": .25, "timber": .25, "consumer": .15, "electrical_equipment": .15},
}
# The same, for materials that homes and trades would otherwise have bought: tonnes for each tonne, and the loss.
SMALL_INPUTS = {
    "tanks": {"copper": (.025, .20)},
    "artillery": {"copper": (.020, .15)},
    "ammunition": {"copper": (.090, .50), "tungsten": (.0012, .15)},
}
WORLD = {"tanks": 82_000, "artillery": 105_000, "ammunition": 255_000, "small_arms": 185_000}  # tonnes a year the works can make in 1942
# Opening makers, in percent. Approved in the real uses plan.
MAKERS = {
    "tanks": {"Navarisse": 24, "Samarvan": 17, "Nurakai": 14, "Chavaran": 13, "Varmeya": 10, "Aravela": 8, "Zhaoren": 8, "Vardburg": 6},
    "artillery": {"Chavaran": 20, "Navarisse": 17, "Varmeya": 12, "Nurakai": 11, "Aravela": 10, "Zhaoren": 10, "Vardburg": 8, "Seyakara": 6,
                  "Koralen": 6},
    "ammunition": {"Navarisse": 19, "Chavaran": 14, "Varmeya": 11, "Merekhet": 11, "Nurakai": 10, "Zhaoren": 8, "Samarvan": 8, "Mazheran": 7,
                   "Koralen": 7, "Talumara": 5},
    "small_arms": {"Navarisse": 20, "Varmeya": 13, "Chavaran": 10, "Samarvan": 9, "Zhaoren": 8, "Nurakai": 8, "Koralen": 8, "Vardburg": 7,
                   "Aravela": 6, "Seyakara": 5, "Isandlmarke": 4, "Dunseol": 2},
}
SPENT = {"tanks": .18, "artillery": .22, "ammunition": .25, "small_arms": .35}   # share of peacetime arms money in the whole world
# Opening divisions in canon/FORCE_ESTABLISHMENTS_1942.md: infantry, marines, armor, artillery.
DIVISIONS = {
    "Suravena": (8, 1, 1, 3), "Naviraya": (5, 1, 1, 2), "Mazheran": (14, 1, 3, 5), "Farvik": (3, 1, 0, 1), "Zhaoren": (15, 1, 3, 4),
    "Ner": (6, 1, 1, 2), "Isandlmarke": (7, 0, 1, 3), "Veyland": (5, 2, 1, 2), "Omarvik": (4, 2, 0, 1), "Nurakai": (19, 3, 4, 7),
    "Samarvan": (16, 2, 3, 5), "Merekhet": (14, 1, 2, 5), "Oravento": (10, 1, 3, 3), "Doramet": (10, 0, 1, 3), "Vardburg": (9, 1, 3, 4),
    "Seyakara": (8, 2, 2, 3), "Dunseol": (7, 1, 1, 3), "Taluyr": (7, 0, 1, 3), "Nalaru": (5, 2, 1, 1), "Yaxara": (5, 1, 0, 1),
    "Varmeya": (22, 3, 5, 8), "Talumara": (12, 4, 3, 5), "Chavaran": (16, 4, 3, 6), "Rakhthai": (7, 1, 1, 3), "Aruhanga": (2, 1, 0, 0),
    "Vairao": (2, 1, 0, 0), "Navarisse": (25, 3, 7, 9), "Indravai": (11, 3, 3, 4), "Walim": (9, 1, 2, 3), "Koralen": (16, 0, 5, 7),
    "Orunaka": (2, 2, 0, 1), "Tamaruq": (3, 1, 0, 1), "Walaroa": (2, 1, 0, 0), "Aravela": (7, 4, 1, 3), "Savarene": (6, 1, 1, 3),
    "Daranow": (7, 1, 1, 3), "Tharawa": (4, 1, 0, 1), "Maravia": (4, 0, 0, 2),
}
RECRUIT = {"small_arms": .0125, "ammunition": .0106}     # tonnes for each new soldier, worth what the old kit was
ARSENAL = {"tanks": .15, "artillery": .15, "ammunition": .20, "small_arms": .10}   # share of the money for war reserves
RESERVE_PACE = 24        # months over which a crown fills the gap in its war reserve, so works are not swamped and then left idle
HULL = {"artillery": .035, "ammunition": .010}           # share of a hull's other costs that is really guns and shells
STOCK = 2.5              # months of use in the warehouses in January 1942
LOYAL = .12              # most that a buyer's existing equipment takes off its supplier's price when bids are compared
LIFE = 96                # months until equipment is worn out


def steps(config):
    return STEP in config.get("world_steps", ())


def active(m):
    return steps(m.config)


def goods(m):
    """The goods that arm soldiers, under either set of rules."""
    return tuple(GOODS) if active(m) else (OLD,)


def swap(m, table, new):
    """A table with its line for the old good replaced by lines for the new ones."""
    return {**{c: q for c, q in table.items() if c != OLD}, **new} if active(m) else table


def reserve_order(m, c, gap):
    """Tonnes ordered this month for a war reserve that is this far from full."""
    return gap / RESERVE_PACE if active(m) and c in GOODS else gap


# ---- the opening world

def users(nation):
    """How much a nation's forces use of each good, before scaling to the money it spends."""
    infantry, marines, armor, artillery = DIVISIONS[nation["name"]]
    soldiers, ships = nation["army"] / 10_000, nation["warships"]
    return {"tanks": armor, "artillery": artillery + .05 * (infantry + marines) + .03 * ships + .5 * (ships > 0),
            "ammunition": .5 * soldiers + .5 * armor + artillery + .06 * ships, "small_arms": soldiers}


def divide(money, use):
    """Split each nation's arms money over the goods. World shares match SPENT and no nation spends more or less."""
    world = sum(money.values())
    spent = {r: {c: money[r] * q for c, q in row.items()} for r, row in use.items()}
    for _ in range(60):
        for c, share in SPENT.items():
            scale = share * world / sum(row[c] for row in spent.values())
            for row in spent.values():
                row[c] *= scale
        for r, row in spent.items():
            scale = money[r] / sum(row.values())
            for c in row:
                row[c] *= scale
    return spent


def open_works(world):
    """Replace the old good by the four new ones: catalog, buyers and factories."""
    from new_1942 import change_works
    e = world["economy"]
    ids = {n["name"]: n["id"] for n in e["nations"]}
    old = e["catalog"].pop(OLD)
    price = old["reference_value_per_tonne"]
    for c, (label, dollars, recipe) in GOODS.items():
        e["catalog"][c] = {**old, "id": c, "name": label, "reference_value_per_tonne": dollars, "inputs_tonnes_per_output_tonne": dict(recipe)}
    kept, rows = [], {}
    for b in e["balances"]:
        if b["commodity"] == OLD:
            rows[b["realm_id"]] = b
        else:
            kept.append(b)
    key = "civilian_and_public_demand_tonnes_year"
    money = {r: b[key] * price for r, b in rows.items()}
    spent = divide(money, {n["id"]: users(n) for n in e["nations"]})
    for r, b in rows.items():
        for c, (_, dollars, _) in GOODS.items():
            tonnes = spent[r][c] / dollars
            kept.append({**b, "commodity": c, key: tonnes,
                         "indicative_imports_tonnes_year": b["indicative_imports_tonnes_year"] * price / dollars * spent[r][c] / money[r]})
    e["balances"] = kept
    seats = {}
    for p in e["industries"]:
        if p["commodity"] == OLD:
            best = seats.get(p["realm_id"])
            if best is None or p["potential_output_tonnes_year"] > best["potential_output_tonnes_year"]:
                seats[p["realm_id"]] = copy.deepcopy(p)
    e["industries"] = [p for p in e["industries"] if p["commodity"] != OLD]
    for c, makers in MAKERS.items():
        for name, share in makers.items():
            change_works(e, ids[name], c, WORLD[c] * share / 100, seats.get(ids[name]))


# ---- buyers

def open_buyers(m):
    """Opening stocks, the inputs of the new works, and an empty record of who armed whom."""
    from new_industries import active as modern
    from trade_economy import units
    if not modern(m):
        raise ValueError("Step D needs the world step 'modern_goods'")
    m.use_tables["SMALL_INPUTS"] = {**{c: row for c, row in m.use_tables["SMALL_INPUTS"].items() if c != OLD}, **SMALL_INPUTS}
    m.use_tables["SIDE_INPUTS"] = {**m.use_tables["SIDE_INPUTS"], **SIDE_INPUTS}
    m.equipment = Counter()     # (buyer, maker) -> dollars of foreign equipment still in service
    for r in m.realms:
        for c in GOODS:
            m.stocks[r, c] = units(STOCK * m.demand.get((r, c), 0))


def orders(m, r, c, month):
    """What a crown has chosen to order, against replacing what wears out. Set in the scenario under arms_orders."""
    more = 1
    for row in m.config.get("arms_orders", ()):
        if row["realm"] == r and row.get("first_month", 1) <= month <= row.get("last_month", 10_000):
            more *= row["goods"].get(c, 1)
    return more * (1 + .6 * (levers.forces(m, r) - 1))


# ---- suppliers

def deliver(m, importer, exporter, c, tonnes):
    if active(m) and c in GOODS and c != "ammunition":
        m.equipment[importer, exporter] += tonnes * m.anchor[c]


def wear_out(m):
    if active(m):
        for key in m.equipment:
            m.equipment[key] *= 1 - 1 / LIFE


def suppliers(m):
    """{buyer: {maker: share of the foreign equipment it has in service}}"""
    out = defaultdict(dict)
    total = Counter()
    for (r, _), q in m.equipment.items():
        total[r] += q
    for (r, maker), q in m.equipment.items():
        if q > 0:
            out[r][maker] = q / total[r]
    return out


def loyalty(m, importer, exporter, c):
    """Factor on a seller's bid: its spare parts and shells fit what the buyer already has."""
    if not active(m) or c not in GOODS or not m.equipment[importer, exporter]:
        return 1
    return 1 - LOYAL * m.equipment[importer, exporter] / sum(m.equipment[importer, r] for r in m.realms)


# ---- ships

def hull(m, spec):
    """Goods and other costs of a month's work on a warship. Guns and shells come out of the other costs."""
    from modern_world import add_hull_parts
    parts, cost = dict(spec["monthly_goods"]), spec["monthly_cost"]
    add_hull_parts(m, parts)
    if active(m):
        for c, share in HULL.items():
            parts[c] = spec["monthly_cost"] * share / m.anchor[c]
            cost -= spec["monthly_cost"] * share
    return parts, cost


def yearly(m):
    return {r: {maker: round(q, 3) for maker, q in sorted(row.items(), key=lambda x: -x[1])[:4]} for r, row in suppliers(m).items()}
