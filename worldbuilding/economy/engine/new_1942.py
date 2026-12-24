"""New 1942, step 2: the approved starting conditions.

World steps, made in memory as the world loads:
  people    the approved populations, with farms and workshops for the crowns that grow
  industry  farms, factories and refineries moved so that every nation starts close to paying its way
Feature, switched on in warfighting_features:
  war_debts what nations still owe from the wars of 1906-1937, with interest and yearly repayment
"""
import copy

import defaults
import modern_world as world

# Millions of people, approved 22 December 2026.
PEOPLE = {
    "Navarisse": 76, "Varmeya": 68, "Nurakai": 62, "Talumara": 56, "Samarvan": 56, "Chavaran": 54, "Mazheran": 52,
    "Indravai": 48, "Merekhet": 43, "Zhaoren": 42, "Aravela": 34, "Suravena": 34, "Oravento": 32, "Vardburg": 28,
    "Seyakara": 27, "Doramet": 27, "Veyland": 27, "Walim": 27, "Koralen": 26, "Savarene": 24, "Dunseol": 21,
    "Rakhthai": 21, "Daranow": 21, "Ner": 21, "Taluyr": 18, "Nalaru": 18, "Naviraya": 17, "Omarvik": 15,
    "Isandlmarke": 14, "Orunaka": 11, "Farvik": 10, "Tamaruq": 10, "Aruhanga": 10, "Yaxara": 10, "Maravia": 10,
    "Tharawa": 10, "Walaroa": 2.8, "Vairao": 2.4,
}
# What growing crowns make more of, in step with their people. Fuel, mines and heavy exports are left alone.
HOME_CROPS = ("wheat", "rice", "fish", "livestock", "fruit", "sugar", "cotton", "wool")
HOME_WORKS = ("food", "textiles", "consumer", "machinery", "chemicals", "paper", "ceramics", "luxury")

# Millions still owed in January 1942: debtor -> lender -> amount. Approved 22 December 2026.
WAR_DEBTS = {
    "Navarisse": {"Suravena": 200, "Indravai": 180, "Mazheran": 120, "Walim": 60},
    "Chavaran": {"Oravento": 250, "Vardburg": 150},
    "Merekhet": {"Samarvan": 160, "Nurakai": 100},
    "Seyakara": {"Vardburg": 100, "Veyland": 60, "Orunaka": 40},
    "Savarene": {"Nurakai": 80, "Daranow": 60, "Suravena": 40},
    "Aravela": {"Varmeya": 160},
    "Koralen": {"Tamaruq": 60, "Aravela": 40, "Vardburg": 40},
    "Omarvik": {"Mazheran": 60, "Suravena": 30},
    "Farvik": {"Veyland": 40, "Suravena": 30},
    "Yaxara": {"Talumara": 25, "Varmeya": 20},
    "Tharawa": {"Rakhthai": 25, "Daranow": 15},
}
INTEREST = .03   # a year, on what is still owed
REPAYMENT = .03  # a year, of the original loan

# Change in yearly output, in thousand tonnes. Raw goods come from mines and farms, the rest from factories.
INDUSTRY = {
    "Navarisse": {"steel": 300, "paper": 140, "refined": 830, "cement": 790, "machinery": 140, "textiles": 130},
    "Varmeya": {"refined": 830, "steel": 700, "consumer": 170, "cement": 790, "machinery": 140, "textiles": 130},
    "Samarvan": {"refined": 1400, "cement": 1100, "consumer": 140, "machinery": 140},
    "Chavaran": {"cement": 1100, "consumer": 110, "machinery": 140, "textiles": 67},
    "Indravai": {"cotton": 250, "refined": 830, "cement": 1100, "textiles": 170, "machinery": 57},
    "Merekhet": {"fertilizer": -1600, "chemicals": 440, "consumer": 43, "machinery": 29},
    "Aravela": {"iron": 1000, "consumer": 57, "textiles": 100, "machinery": 110, "paper": 140},
    "Suravena": {"refined": 690, "cement": 390, "luxury": 5.6, "machinery": 29, "paper": 190},
    "Seyakara": {"machinery": 360, "consumer": 140, "textiles": 160, "paper": 180, "food": 310, "fish": 960,
        "steel": 640, "chemicals": 150, "tea": 91, "ceramics": 140, "luxury": 8.8},
    "Koralen": {"food": 230, "textiles": 67, "military": 13, "refined": 490, "machinery": 43, "steel": 100},
    "Savarene": {"wine": 120, "consumer": 29, "machinery": 29},
    "Doramet": {"food": 460, "textiles": 120, "consumer": 43, "coffee": 61, "cotton": 120, "copper": 29},
    "Dunseol": {"consumer": 170, "steel": 750, "cement": 590, "machinery": 130},
    "Rakhthai": {"textiles": 220, "consumer": 57, "livestock": 140, "fish": 300, "silk": 7.1, "tin": 9.4},
    "Taluyr": {"food": 380, "sulfur": 360, "textiles": 83, "consumer": 43, "wool": 120, "wheat": 710, "paper": 76},
    "Naviraya": {"tea": 100, "food": 150, "refined": 220, "gems": 0.0052, "fish": 580, "spices": 40, "rubber": 63,
        "coffee": 48, "textiles": 52},
    "Isandlmarke": {"food": 120, "gold": 0.0089, "consumer": 17, "copper": 21},
    "Farvik": {"paper": 190, "fish": 530, "consumer": 17, "timber": 620, "gold": 0.0089, "copper": 29},
    "Tharawa": {"paper": 290, "tea": 29, "textiles": 67, "consumer": 29},
    "Maravia": {"consumer": 25, "cement": 580, "paper": 63, "silver": 0.3, "fish": 330, "fruit": 120},
    "Yaxara": {"aluminum": 140, "rubber": 100, "fish": 1100, "consumer": 73, "rice": 230, "cocoa": 92},
    "Mazheran": {"refined": -1700, "steel": 500, "machinery": 140},
    "Oravento": {"refined": -2800, "sugar": -310},
    "Tamaruq": {"refined": 170, "fish": -450},
    "Vardburg": {"rice": -1000, "coal": -1900, "machinery": 71, "electrical_equipment": 29, "precision_instruments": 16},
    "Veyland": {"refined": 420, "sugar": -310},
    "Daranow": {"cement": -1600, "livestock": -290, "rice": -1100},
    "Ner": {"cement": -790, "wine": 64},
    "Omarvik": {"livestock": -360, "fish": -500},
    "Orunaka": {"fish": -500, "livestock": -180},
    "Aruhanga": {"fish": -200, "coffee": 15, "food": 38},
    "Nurakai": {"textiles": 130, "machinery": 86, "refined": -560},
    "Talumara": {"chemicals": 94, "fertilizer": 130, "machinery": 86},
    "Zhaoren": {"consumer": 86, "textiles": 83, "machinery": 110, "paper": 140},
    "Walim": {"paper": 76, "aluminum": 17, "cement": -530},
    "Nalaru": {"sugar": -450, "cotton": -310, "food": 62, "textiles": 20},
    "Vairao": {"rice": -440, "iron": -500},
    "Walaroa": {"rice": -130, "cocoa": 7.1},
}
# Industries for the two nations that otherwise live at the bare basics, in thousand tonnes a year. Approved 23 December 2026.
# Phosphates were on the list too, but Maravia's present mines already lack buyers, so their money went to canning and medicine.
NEW_WORKS = {
    "Samarvan": {"canned_food": 240, "refined": 830, "electrical_equipment": 48, "wine": 160, "tobacco": 55},
    "Maravia": {"canned_food": 120, "pharmaceuticals": 31},
}
# Extra goods that families and businesses buy, in thousand tonnes a year. This helps bring each nation's trade close to balance.
BUYING = {
    "Navarisse": {"food": 1400, "fish": 410, "livestock": 440, "textiles": 210, "chemicals": 390},
    "Varmeya": {"food": 430, "fish": 120, "livestock": 130, "textiles": 62, "chemicals": 120},
    "Samarvan": {"food": 170, "fish": 48, "livestock": 51, "textiles": 24, "chemicals": 45},
    "Chavaran": {"food": 400, "fish": 120, "livestock": 130, "textiles": 58, "chemicals": 110},
    "Indravai": {"food": 980, "fish": 280, "livestock": 300, "textiles": 140, "chemicals": 270},
    "Merekhet": {"food": 280, "fish": 80, "livestock": 86, "textiles": 40, "chemicals": 75},
    "Aravela": {"food": 310, "fish": 89, "livestock": 95, "textiles": 44, "chemicals": 84},
    "Suravena": {"food": 420, "fish": 120, "livestock": 130, "textiles": 61, "chemicals": 110},
    "Koralen": {"food": 240, "fish": 69, "livestock": 74, "textiles": 35, "chemicals": 65},
    "Savarene": {"food": 630, "fish": 180, "livestock": 190, "textiles": 91, "chemicals": 170},
    "Doramet": {"food": 370, "fish": 110, "livestock": 110, "textiles": 54, "chemicals": 100},
    "Rakhthai": {"food": 11},
    "Taluyr": {"food": 370, "fish": 110, "livestock": 110, "textiles": 53, "chemicals": 100},
    "Isandlmarke": {"food": 310, "fish": 90, "livestock": 96, "textiles": 45, "chemicals": 84},
    "Farvik": {"food": 190, "fish": 56, "livestock": 60, "textiles": 28, "chemicals": 52},
    "Tharawa": {"food": 39, "fish": 11, "livestock": 12, "textiles": 5.7, "chemicals": 11},
    "Mazheran": {"food": 1200, "livestock": 380, "fish": 440, "fruit": 470, "chemicals": 280, "textiles": 180,
        "machinery": 170, "cement": 900},
    "Oravento": {"food": 1700, "livestock": 480, "fish": 560, "fruit": 590, "chemicals": 410, "textiles": 250,
        "machinery": 210, "cement": 1100},
    "Tamaruq": {"food": 760, "livestock": 240, "fish": 280, "fruit": 300, "chemicals": 180, "textiles": 110,
        "machinery": 100},
    "Vardburg": {"food": 590, "livestock": 190, "fish": 220, "fruit": 230, "chemicals": 140, "textiles": 88,
        "machinery": 82},
    "Veyland": {"food": 610, "livestock": 200, "fish": 230, "fruit": 240, "chemicals": 140, "textiles": 91,
        "machinery": 84},
    "Daranow": {"food": 760, "livestock": 240, "fish": 280, "fruit": 300, "chemicals": 180, "textiles": 110,
        "machinery": 110},
    "Ner": {"food": 390, "livestock": 120, "fish": 140, "fruit": 150, "chemicals": 90, "textiles": 57, "machinery": 53},
    "Omarvik": {"food": 710, "livestock": 160, "fish": 190, "fruit": 200, "chemicals": 120, "textiles": 76,
        "machinery": 70},
    "Orunaka": {"food": 510, "livestock": 160, "fish": 190, "fruit": 200, "chemicals": 120, "textiles": 75,
        "machinery": 70},
    "Aruhanga": {"food": 270, "livestock": 86, "fish": 100, "fruit": 110, "chemicals": 63, "textiles": 40,
        "machinery": 37},
    "Nurakai": {"food": 370, "livestock": 120, "fish": 140, "fruit": 150, "chemicals": 87, "textiles": 56,
        "machinery": 52},
    "Talumara": {"food": 490, "livestock": 160, "fish": 180, "fruit": 200, "chemicals": 110, "textiles": 73,
        "machinery": 68},
    "Zhaoren": {"food": 580, "livestock": 170, "fish": 200, "fruit": 210, "chemicals": 120, "textiles": 78,
        "machinery": 72},
    "Walim": {"food": 83, "livestock": 26, "fish": 31, "fruit": 33, "chemicals": 19, "textiles": 12, "machinery": 12},
    "Nalaru": {"food": 340, "livestock": 210, "fish": 130, "fruit": 130, "chemicals": 140, "textiles": 80,
        "machinery": 47},
    "Vairao": {"food": 12},
    "Walaroa": {"food": 22, "livestock": 7.0, "fish": 8.2, "chemicals": 5.1, "textiles": 3.3, "machinery": 3.0},
}


# ---- People ----

def settle(world_map):
    e = world_map["economy"]
    growth = {}
    for row in e["nations"]:
        growth[row["id"]] = PEOPLE[row["name"]] / row["pop_m"]
        row["pop_m"] = PEOPLE[row["name"]]
    for row in e["balances"]:
        if row["commodity"] != "military":  # armies and fleets do not change
            for key in ("civilian_and_public_demand_tonnes_year", "indicative_imports_tonnes_year"):
                row[key] *= growth[row["realm_id"]]
    for r, k in growth.items():
        if k <= 1:
            continue
        for s in e["sites"]:
            if s["realm_id"] == r and s["status"] == "operating":
                room = 1e9
                if (s.get("production_basis") or {}).get("worked_hectares"):
                    worked, possible = world.land(s)
                    room = possible / worked
                for c in HOME_CROPS:
                    if s["products_tonnes_year"].get(c):
                        world.raise_output(s, c, min(k, room))
        for p in e["industries"]:
            if p["realm_id"] == r and p["commodity"] in HOME_WORKS:
                world.enlarge(p, k)


# ---- Industry ----

def change_works(e, realm, commodity, tonnes, seat=None):
    """Enlarge or shrink a nation's works, or open new ones at the given seat or beside its largest factory."""
    here = [p for p in e["industries"] if p["realm_id"] == realm and p["commodity"] == commodity]
    now = sum(p["potential_output_tonnes_year"] for p in here)
    if now + tonnes < 0:
        raise ValueError(f"{realm} makes only {now:,.0f} t of {commodity}")
    if now:
        for p in here:
            world.enlarge(p, 1 + tonnes / now)
        return
    near = [p for p in e["industries"] if p["realm_id"] == realm and p["commodity"] != "shipyard"]
    seat = seat or max(near, key=lambda p: p["potential_output_tonnes_year"])
    bill = {c: tonnes * q for c, q in e["catalog"][commodity]["inputs_tonnes_per_output_tonne"].items()}
    new = {**copy.deepcopy(seat), "id": f"NEW-{realm}-{commodity}", "commodity": commodity, "output_tonnes_year": tonnes,
           "potential_output_tonnes_year": tonnes, "potential_inputs_tonnes_year": bill, "inputs_tonnes_year": dict(bill),
           "market_recipe_revision": "balanced"}
    for old in ("industry_specialty", "optional_market_inputs", "rubber_sensitive_output"):
        new.pop(old, None)
    e["industries"].append(new)


def change_raw(e, realm, commodity, tonnes):
    here = [s for s in e["sites"] if s["realm_id"] == realm and s["status"] == "operating" and s["products_tonnes_year"].get(commodity)]
    now = sum(s["products_tonnes_year"][commodity] for s in here)
    if not now or now + tonnes < 0:
        raise ValueError(f"{realm} produces only {now:,.0f} t of {commodity}")
    for s in here:
        world.raise_output(s, commodity, 1 + tonnes / now)


def reshape(world_map, table, buying):
    from trade_economy import DEMAND_FACTORS
    e = world_map["economy"]
    ids = {n["name"]: n["id"] for n in e["nations"]}
    for name, changes in table.items():
        for c, kilotonnes in changes.items():
            made = e["catalog"][c].get("inputs_tonnes_per_output_tonne")
            (change_works if made else change_raw)(e, ids[name], c, kilotonnes * 1000)
    rows = {(b["realm_id"], b["commodity"]): b for b in e["balances"]}
    for name, goods in buying.items():
        for c, kilotonnes in goods.items():
            # The market later scales ordinary demand by these factors, so they are divided out here.
            rows[ids[name], c]["civilian_and_public_demand_tonnes_year"] += kilotonnes * 1000 / DEMAND_FACTORS.get(c, 1)


# ---- New works for Samarvan and Maravia ----

def add_works(world_map, table):
    """The world step "new_works": the industries of NEW_WORKS on top of everything else, open in January 1942."""
    reshape(world_map, table, {})


# ---- War debts ----

def open_debts(m):
    ids = {row["name"]: r for r, row in m.realms.items()}
    m.war_debts = {(ids[lender], ids[debtor]): q * 1e6 for debtor, row in WAR_DEBTS.items() for lender, q in row.items()}
    m.war_debts_opening = dict(m.war_debts)
    m.war_debt_arrears = {pair: 0 for pair in m.war_debts}


def owed(m, r):
    return sum(q for (_, debtor), q in getattr(m, "war_debts", {}).items() if debtor == r)


def pay_debts(m, month, number):
    """Crown pays crown each month. What a debtor cannot pay is carried forward; war between the two stops payment."""
    for (lender, debtor), left in m.war_debts.items():
        pair = lender, debtor
        if left <= 0 or defaults.in_default(m, debtor) or m.diplomacy.stance(lender, debtor, number) == "war":
            continue
        due = left * INTEREST / 12 + m.war_debt_arrears[pair]
        paid = m.transfer(month, "war_debt_interest", (debtor, "crown"), (lender, "crown"), due)
        m.war_debt_arrears[pair] = round(due - paid, 2)
        if paid >= due - 1:
            m.war_debts[pair] -= m.transfer(month, "war_debt_repayment", (debtor, "crown"), (lender, "crown"),
                                            min(left, m.war_debts_opening[pair] * REPAYMENT / 12))
