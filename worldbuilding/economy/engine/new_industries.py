"""Real uses plan, step C: nine industries with their own factories, materials and buyers.

One switch, the world step "modern_goods". It needs the world step "fold" and the feature "uses" from step B.

  motor vehicles, electrical goods, precision instruments, alloy steel, explosives, medicine,
  marine engines, rubber goods (tires, hoses, seals) and canned food

Their buyers already existed: farms, freight, builders, mines, hospitals, homes and armies used to buy the same help as
plain machinery, chemicals, steel, rubber or food. MOVED says how much of each buyer's money goes to the new good
instead, so the world does not spend more than before. The old industries shrink by what they lose, and the new ones
open in the approved nations. After January 1942 the market decides who grows and who closes.

As a nation gets richer its people want more vehicles and electrical goods, and buy a little less of other goods.
"""
from collections import Counter

STEP = "modern_goods"

# Price of a tonne, and what one tonne is made of. Prices left out are the ones the good already had.
GOODS = {
    "motor_vehicles": ("Motor vehicles", None, {"machinery": .52, "steel": .32, "alloy_steel": .08, "rubber_products": .09, "electrical_equipment": .02, "aluminum": .01}),
    "electrical_equipment": ("Electrical goods", None, {"machinery": .48, "copper": .317, "rubber": .072, "ceramics": .05, "coal": .039, "chemicals": .012}),
    "precision_instruments": ("Precision instruments", None, {"machinery": .50, "copper": .146, "aluminum": .16, "alloy_steel": .06, "coal": .018}),
    "alloy_steel": ("Alloy steel", 220, {"steel": .95, "coal": .25, "nickel": .025, "tungsten": .006}),
    "explosives": ("Explosives", None, {"chemicals": .80, "fertilizer": .22}),
    "pharmaceuticals": ("Medicine", None, {"chemicals": .40, "salt": .09, "paper": .08}),
    "marine_engines": ("Marine engines", 542, {"machinery": .55, "steel": .12, "alloy_steel": .15, "copper": .04}),
    "rubber_products": ("Rubber goods", 385, {"rubber": .80, "chemicals": .12}),
    "canned_food": ("Canned food", 210, {"steel": .15, "livestock": .35, "fish": .35, "fruit": .25, "salt": .03, "tin": .002}),
}
STAGE = {"alloy_steel": 1, "canned_food": 1}     # when in the month they are made; the others already have a place
WORLD = {}    # tonnes a year the world's factories can make in 1942; filled in below
# Share of each world industry, in percent. Approved in the build plan and the real uses plan.
MAKERS = {
    "motor_vehicles": {"Navarisse": 24, "Samarvan": 17, "Aravela": 12, "Nurakai": 12, "Varmeya": 10, "Chavaran": 8, "Zhaoren": 6, "Vardburg": 6, "Savarene": 5},
    "electrical_equipment": {"Zhaoren": 22, "Varmeya": 16, "Seyakara": 14, "Aravela": 12, "Talumara": 10, "Vardburg": 8, "Nurakai": 8, "Navarisse": 6, "Dunseol": 4},
    "precision_instruments": {"Vardburg": 25, "Seyakara": 20, "Zhaoren": 12, "Aravela": 10, "Dunseol": 9, "Varmeya": 8, "Talumara": 6, "Savarene": 5, "Samarvan": 5},
    "pharmaceuticals": {"Talumara": 24, "Varmeya": 14, "Zhaoren": 10, "Seyakara": 10, "Mazheran": 9, "Aruhanga": 9, "Aravela": 8, "Vardburg": 6, "Indravai": 6, "Savarene": 4},
    "alloy_steel": {"Chavaran": 20, "Dunseol": 16, "Nurakai": 14, "Farvik": 12, "Zhaoren": 10, "Navarisse": 10, "Aravela": 8, "Veyland": 5, "Isandlmarke": 5},
    "explosives": {"Merekhet": 22, "Chavaran": 18, "Navarisse": 15, "Mazheran": 12, "Talumara": 10, "Zhaoren": 8, "Seyakara": 8, "Koralen": 7},
    "marine_engines": {"Aravela": 18, "Varmeya": 16, "Chavaran": 14, "Nurakai": 14, "Talumara": 11, "Savarene": 10, "Seyakara": 9, "Vardburg": 8},
    "rubber_products": {"Talumara": 20, "Navarisse": 18, "Varmeya": 15, "Samarvan": 12, "Veyland": 10, "Nurakai": 10, "Aravela": 8, "Yaxara": 7},
    "canned_food": {"Koralen": 14, "Omarvik": 12, "Navarisse": 12, "Seyakara": 10, "Naviraya": 8, "Farvik": 8, "Merekhet": 8, "Doramet": 8, "Talumara": 8, "Isandlmarke": 6, "Taluyr": 6},
}
WORLD.update(motor_vehicles=1_000_000, electrical_equipment=800_000, precision_instruments=350_000, alloy_steel=1_100_000, explosives=550_000,
             pharmaceuticals=670_000, marine_engines=220_000, rubber_products=900_000, canned_food=3_000_000)
# Size of the older industries that lose these buyers, against before.
OLDER = {"machinery": .76, "chemicals": .82, "consumer": .80, "food": .94, "steel": .94}
# Who now buys the new good instead of the old one: (old good, buyer, new buyer, share of that buyer's purchases).
MOVED = {
    "motor_vehicles": (("machinery", "farms", "farms", .35), ("machinery", "transport", "transport", .30), ("machinery", "crown", "crown", .15),
                       ("machinery", "forces", "forces", .30), ("machinery", "homes", "homes", .20), ("consumer", "homes", "homes", .06)),
    "electrical_equipment": (("machinery", "power", "power", .50), ("machinery", "building", "building", .35), ("machinery", "crown", "offices", .12),
                             ("machinery", "forces", "forces", .08), ("copper", "power", "power", .35), ("copper", "building", "building", .35),
                             ("consumer", "homes", "homes", .11), ("consumer", "crown", "crown", .10)),
    "precision_instruments": (("machinery", "crown", "offices", .15), ("machinery", "transport", "transport", .08), ("machinery", "power", "power", .10),
                              ("machinery", "mines", "homes", .10), ("machinery", "building", "homes", .10), ("machinery", "homes", "homes", .50),
                              ("machinery", "forces", "forces", .10), ("consumer", "homes", "homes", .01)),
    "alloy_steel": (("steel", "mines", "mines", .10), ("steel", "transport", "transport", .08), ("steel", "power", "power", .12),
                    ("steel", "building", "building", .02), ("steel", "forces", "forces", .15), ("steel", "homes", "homes", .40)),
    "explosives": (("chemicals", "mines", "mines", .75), ("chemicals", "building", "building", .15), ("chemicals", "homes", "building", .03)),
    "pharmaceuticals": (("chemicals", "offices", "offices", .60), ("chemicals", "crown", "crown", .35), ("chemicals", "homes", "homes", .30),
                        ("textiles", "forces", "forces", .05), ("food", "forces", "forces", .02)),
    "marine_engines": (("machinery", "transport", "transport", .25), ("machinery", "crown", "crown", .05), ("machinery", "forces", "forces", .10)),
    "rubber_products": (("rubber", "transport", "transport", .90), ("rubber", "mines", "mines", .90), ("rubber", "power", "power", .50),
                        ("rubber", "farms", "farms", .90), ("rubber", "crown", "crown", .50), ("rubber", "forces", "forces", .85),
                        ("rubber", "homes", "homes", .50), ("steel", "transport", "transport", .12), ("steel", "forces", "forces", .08),
                        ("machinery", "transport", "transport", .05), ("machinery", "mines", "mines", .05), ("consumer", "homes", "homes", .04)),
    "canned_food": (("food", "homes", "homes", .045), ("food", "crown", "crown", .04), ("food", "forces", "forces", .25),
                    ("fish", "homes", "homes", .03), ("livestock", "homes", "homes", .02)),
}
RICHER = {"motor_vehicles": 1.4, "electrical_equipment": 1.2}   # how much more developed nations spend on these in 1942
SKEW = (.35, 1.8)                                              # and the limits of that
APPETITE = {"motor_vehicles": 1.5, "electrical_equipment": 1.2} # extra growth in what people want as incomes rise
GIVE_UP = ("consumer", "textiles")                             # what they buy less of to pay for it
GIVE_UP_LIMIT = .12
# Changes to the step B tables. Factory inputs: tonnes for each tonne made, and the share of output lost without any.
SMALL_INPUTS = {
    "machinery": {"alloy_steel": (.050, .35), "precision_instruments": (.008, .20), "electrical_equipment": (.020, .15), "rubber_products": (.015, .20),
                  "tungsten": (.0002, .10), "tin": (.003, .15), "aluminum": (.012, .10)},
    "military": {"alloy_steel": (.160, .40), "explosives": (.040, .35), "precision_instruments": (.010, .25), "rubber_products": (.020, .15),
                 "electrical_equipment": (.010, .15), "tungsten": (.0007, .10), "copper": (.050, .50)},
}
LESS = {"machinery": {"steel": .055, "nickel": 1, "rubber": 1}, "military": {"steel": .17, "nickel": 1, "rubber": 1}}  # tonnes of the old input dropped
SIDE_INPUTS = {
    "motor_vehicles": {"alloy_steel": .30, "rubber_products": .60, "electrical_equipment": .30, "aluminum": .05},
    "electrical_equipment": {"copper": .80, "rubber": .40, "ceramics": .30, "chemicals": .10},
    "precision_instruments": {"copper": .40, "aluminum": .30, "alloy_steel": .30},
    "alloy_steel": {"nickel": .40, "tungsten": .40},
    "marine_engines": {"alloy_steel": .50, "copper": .30},
    "pharmaceuticals": {"salt": .20, "paper": .15},
    "rubber_products": {"chemicals": .30},
    "canned_food": {"livestock": .40, "fish": .40, "fruit": .30, "salt": .30, "tin": .40},
}
SUBSTITUTES = {"alloy_steel": ("steel", 1.5)}
NEEDED = {
    "building": {"cement": .45, "steel": .20, "timber": .20, "electrical_equipment": .06, "ceramics": .05, "explosives": .04},
    "power": {"coal": .35, "electrical_equipment": .20, "ceramics": .12, "refined": .10, "copper": .09, "machinery": .07, "aluminum": .05, "alloy_steel": .02},
    "transport": {"coal": .28, "refined": .25, "rubber_products": .15, "motor_vehicles": .12, "steel": .08, "marine_engines": .06, "timber": .04, "machinery": .02},
    "mines": {"machinery": .27, "timber": .23, "explosives": .22, "steel": .12, "rubber_products": .08, "alloy_steel": .06, "chemicals": .02},
    "farms": {"fertilizer": .35, "refined": .20, "machinery": .18, "motor_vehicles": .14, "chemicals": .08, "rubber_products": .03, "steel": .02},
    "offices": {"paper": .35, "pharmaceuticals": .25, "electrical_equipment": .16, "precision_instruments": .14, "chemicals": .10},
}
STOCK = 2.5           # months of use in the warehouses in January 1942
HULL = {"electrical_equipment": .18, "precision_instruments": .12}   # share of a hull's machinery that these replace
SOFT = ("marine_engines", "alloy_steel", "electrical_equipment", "precision_instruments", "artillery", "ammunition")
LINERS = .15          # share of every port kept for valuable cargo, as long as it is being used
VALUABLE = 300        # dollars a tonne at which cargo travels by liner
UNUSED = .25          # part of that room still kept when it was not used lately
SLOWER = .60          # how much slower a hull is built when it gets none of these


def active(m):
    return STEP in m.config.get("world_steps", ())


# ---- the opening world

def open_works(world):
    """Put the goods in the catalog and their factories in the approved nations, and shrink the works they replace."""
    from new_1942 import change_works
    from modern_world import enlarge, INPUTS
    e = world["economy"]
    ids = {n["name"]: n["id"] for n in e["nations"]}
    catalog = e["catalog"]
    for c, (label, price, recipe) in GOODS.items():
        row = catalog.setdefault(c, {"id": c, "category": "Manufactured", "kg_per_person_year": 0, "unit": "metric tonnes/year"})
        row.update(name=label, inputs_tonnes_per_output_tonne=dict(recipe))
        if price:
            row["reference_value_per_tonne"] = price
        for p in e["industries"]:
            if p["commodity"] == c:
                bill = {x: p["potential_output_tonnes_year"] * q for x, q in recipe.items()}
                p.update(potential_inputs_tonnes_year=bill, inputs_tonnes_year=dict(bill), market_recipe_revision="balanced")
                p.pop("optional_market_inputs", None)
    for p in e["industries"]:
        c = p["commodity"]
        if c in OLDER:
            enlarge(p, OLDER[c])
        for x, less in LESS.get(c, {}).items():
            for key in INPUTS:
                table = p.get(key)
                if table and x in table:
                    made = p["potential_output_tonnes_year" if key != "inputs_tonnes_year" else "output_tonnes_year"]
                    table[x] = max(0, table[x] - less * made)
                    if not table[x]:
                        del table[x]
    for c, x_less in LESS.items():
        bill = catalog[c]["inputs_tonnes_per_output_tonne"]
        for x, less in x_less.items():
            if x in bill:
                bill[x] = max(0, bill[x] - less)
                if not bill[x]:
                    del bill[x]
    for c, makers in MAKERS.items():
        for name, share in makers.items():
            now = sum(p["potential_output_tonnes_year"] for p in e["industries"] if p["realm_id"] == ids[name] and p["commodity"] == c)
            goal = WORLD[c] * share / 100
            if goal > now:
                change_works(e, ids[name], c, goal - now)


# ---- buyers

def skew(m, r, c):
    """Richer nations spend a larger part of the same money on vehicles and electricity."""
    if c not in RICHER:
        return 1
    people = {k: row["pop_m"] for k, row in m.realms.items()}
    middle = sum(people[k] * row["development_index"] for k, row in m.realms.items()) / sum(people.values())
    return max(SKEW[0], min(SKEW[1], (m.realms[r]["development_index"] / middle) ** RICHER[c]))


def open_buyers(m):
    """Hand the buyers over. Called once, before the economy opens, so every later rule sees the new division."""
    import real_uses
    from trade_economy import units
    if not real_uses.active(m):
        raise ValueError("Step C needs the feature 'uses'")
    m.react, m.plain_growth, m.liner_used = False, {}, Counter()
    users = {c: dict(row) for c, row in real_uses.USERS.items()}
    actors = ("families", "crown", "forces")
    before = {(r, c): dict(zip(actors, m.needs(r, c, 1))) for r in m.realms for c in m.commodities}
    amount = Counter()      # (good, buyer) -> dollars a month in the world
    for (r, c), row in before.items():
        for who, q in row.items():
            if who == "families":
                for t, share in users.get(c, {}).items():
                    amount[c, t] += q * share * m.anchor[c]
                q *= 1 - sum(users.get(c, {}).values())
                who = "homes"
            amount[c, who] += q * m.anchor[c]
    touched = set()
    for new, rows in MOVED.items():
        for old, buyer, taker, share in rows:
            if old not in m.anchor:
                continue
            touched |= {old, new}
            for r in m.realms:
                q = before[r, old][buyer] if buyer in ("crown", "forces") else before[r, old]["families"] * (
                    users.get(old, {}).get(buyer, 0) if buyer != "homes" else 1 - sum(users.get(old, {}).values()))
                value = q * m.anchor[old] * min(.9, share * skew(m, r, new))
                m.demand[r, old] -= value / m.anchor[old]
                m.demand[r, new] = m.demand.get((r, new), 0) + value / m.anchor[new]
                amount[old, buyer] -= value
                amount[new, taker] += value
    trades = real_uses.TRADES
    for c in touched:
        families = sum(amount[c, t] for t in (*trades, "homes"))
        users[c] = {t: amount[c, t] / families for t in trades if amount[c, t] > 1e-9 * families} if families else {}
        # The army's and the treasury's part of each national figure, set so that the world totals match.
        total = families + amount[c, "crown"] + amount[c, "forces"]
        for _ in range(2):
            m.force_share.setdefault(c, .1 if amount[c, "forces"] else 0)
            now = [sum(m.needs(r, c, 1)[i] for r in m.realms) * m.anchor[c] for i in range(3)]
            if now[2] > 0:
                m.force_share[c] *= amount[c, "forces"] / total / (now[2] / sum(now))
            if now[1] > 0:
                m.crown_share[c] = m.crown_part(c) * amount[c, "crown"] / total / (now[1] / sum(now))
    m.use_tables = {"USERS": users, "NEEDED": NEEDED, "SMALL_INPUTS": {**real_uses.SMALL_INPUTS, **SMALL_INPUTS},
                    "SIDE_INPUTS": {**real_uses.SIDE_INPUTS, **SIDE_INPUTS}, "SUBSTITUTES": {**real_uses.SUBSTITUTES, **SUBSTITUTES}}
    for r in m.realms:
        for c in GOODS:
            m.stocks[r, c] = units(STOCK * (m.demand.get((r, c), 0) + m.recipes[r, c]))


def richer(m, r, growth):
    """People with higher incomes want more vehicles and electrical goods, paid for with a little less of the rest.

    growth is how far ordinary purchases for each person have risen since 1942.
    """
    if growth <= 0:
        return
    extra = {c: m.demand.get((r, c), 0) * ((1 + growth) ** power - 1) for c, power in APPETITE.items()}
    cost = sum(q * m.anchor[c] for c, q in extra.items())
    spare = sum(m.demand.get((r, c), 0) * m.anchor[c] for c in GIVE_UP) * GIVE_UP_LIMIT
    if cost <= 0 or spare <= 0:
        return
    part = min(1, spare / cost)
    for c, q in extra.items():
        m.demand[r, c] += q * part
    for c in GIVE_UP:
        m.demand[r, c] *= 1 - GIVE_UP_LIMIT * part * cost / spare


# ---- ports

def held(used, now, place, k, full, unused):
    """Kept room follows recent use, so trains and quays that nobody books go back to everyone else."""
    if now <= 3:
        return full
    recent = max(used[t, place, k] for t in range(now - 3, now))
    return min(full, max(unused * full, 1.3 * recent))


def liner_room(m, port, size, n, c):
    """Quay space this cargo may not take, because machines, medicine and the like are using it.

    A few thousand tonnes of valuable goods would otherwise wait behind shiploads of coal and fish.
    """
    import crowding
    if not active(m) or m.anchor[c] >= VALUABLE or crowding.free_now(m, n):
        return 0
    return max(0, held(m.liner_used, m.current_month, port, "", LINERS * size, UNUSED) - m.liner_used[n, port, ""])


def book_liner(m, c, places, quantity):
    if active(m) and m.anchor[c] >= VALUABLE:
        for n, port in places:
            m.liner_used[n, port, ""] += quantity


# ---- ships

def fit_out(m, goods, engines, plate):
    """A hull of the same price, with real engines, armor plate, wiring and instruments in it."""
    value = m.economy["folded_values"]
    machinery = goods["machinery"]
    goods["marine_engines"] = engines * value["marine_engines"] / m.anchor["marine_engines"]
    goods["alloy_steel"] = plate * value["fabricated_steel"] / m.anchor["alloy_steel"]
    for c, share in HULL.items():
        goods[c] = machinery * share * m.anchor["machinery"] / m.anchor[c]
        goods["machinery"] -= machinery * share


def make_do(m, goods, stock):
    """A yard works on without the special parts, but slower. Returns what it can get and its pace."""
    got, pace = dict(goods), 1
    parts = [c for c in SOFT if goods.get(c)]
    for c in parts:
        got[c] = min(goods[c], stock(c))
        pace -= SLOWER / len(parts) * (1 - got[c] / goods[c])
    return got, pace
