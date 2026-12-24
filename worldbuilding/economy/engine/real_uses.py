"""Real uses plan, step B: materials go to the people and factories that really use them.

One switch, the feature "uses". It needs "families" and "factories" from step 4.

Today most cement, copper, tungsten and so on is bought by a vague crowd called "families". Here that same amount is
handed to its real users, so the world needs about as much as before:
  trades     builders, power stations, transport, mines, farms, and offices with schools and hospitals. Each trade
             buys more when it is busier, and works less well when its materials run short
  factories  small extra inputs, such as tungsten for machine tools or tin for cans. A missing one slows the factory
             little by little as its stock runs out, and some can be replaced by something else at a cost
What is left is what homes themselves buy.

Nothing here creates goods or money.
"""
from collections import Counter

from warfighting_reform import on
import new_industries

FEATURES = ("uses",)
TRADES = ("building", "power", "transport", "mines", "farms", "offices")

# Share of what "families" bought in 1942 that belongs to each trade. Factories take their part first; homes keep the rest.
USERS = {
    "cement": {"building": .68, "transport": .12, "power": .10, "farms": .05},
    "steel": {"building": .38, "transport": .24, "mines": .08, "farms": .08, "power": .05},
    "coal": {"power": .34, "transport": .20},
    "gas": {"power": .40},
    "refined": {"transport": .50, "farms": .12, "power": .06},
    "timber": {"building": .48, "mines": .10, "transport": .05, "offices": .05},
    "hardwood": {"building": .42, "transport": .15},
    "machinery": {"farms": .30, "transport": .24, "mines": .17, "power": .12, "building": .10},
    "copper": {"power": .42, "building": .22, "transport": .08},
    "aluminum": {"power": .35, "building": .12, "transport": .10},
    "ceramics": {"building": .42, "power": .22, "farms": .03},
    "rubber": {"transport": .50, "mines": .08, "power": .08, "farms": .05},
    "tin": {"building": .05, "power": .05},
    "tungsten": {"power": .10},
    "nickel": {"transport": .20, "power": .10, "offices": .05},
    "chemicals": {"offices": .22, "mines": .15, "farms": .12, "building": .12},
    "paper": {"offices": .70},
    "fertilizer": {"farms": .97},
    "electrical_equipment": {"power": .35, "offices": .20, "building": .15, "transport": .05},
    "precision_instruments": {"offices": .55, "transport": .20, "power": .10},
    "salt": {"farms": .18},
    "sulfur": {"farms": .70},
    "marble": {"building": .75},
}
# Small inputs of factories: tonnes for each tonne made, and the share of output lost when there is none at all.
SMALL_INPUTS = {
    "steel": {"ceramics": (.003, .35), "nickel": (.0007, .10), "tungsten": (.00005, .05)},
    "machinery": {"tungsten": (.0007, .30), "nickel": (.0025, .15), "tin": (.003, .15), "aluminum": (.012, .10)},
    "military": {"tungsten": (.0025, .30), "nickel": (.010, .30), "copper": (.050, .50)},
    "food": {"tin": (.0007, .08), "steel": (.010, .10), "salt": (.020, .15)},
    "chemicals": {"ceramics": (.005, .10)},
}
# Side ingredients the recipes already had. They used to stop the whole factory; now they run down slowly too.
SIDE_INPUTS = {
    "consumer": {"tin": .30, "copper": .25, "rubber": .25, "aluminum": .25, "chemicals": .30, "hardwood": .20, "paper": .15},
    "electrical_equipment": {"copper": .80, "rubber": .40, "chemicals": .10},
    "precision_instruments": {"copper": .40, "aluminum": .30},
    "machinery": {"copper": .50},
    "textiles": {"wool": .10, "chemicals": .30},
}
SUBSTITUTES = {"copper": ("aluminum", .6), "tin": ("aluminum", .5), "nickel": ("tungsten", .4), "tungsten": ("nickel", 3.),
               "rubber": ("chemicals", 1.6)}   # wanted: (what replaces it, tonnes of that for each tonne)
SUBSTITUTE_LIMIT = .6    # most of a gap that a substitute can fill
# How much a trade suffers when it has none of a good. Goods a nation does not use are left out of the sum.
NEEDED = {
    "building": {"cement": .45, "steel": .20, "timber": .20, "copper": .05, "ceramics": .05, "machinery": .05},
    "power": {"coal": .35, "copper": .15, "ceramics": .15, "electrical_equipment": .10, "machinery": .10, "refined": .10, "aluminum": .05},
    "transport": {"coal": .30, "refined": .25, "rubber": .20, "steel": .10, "machinery": .10, "timber": .05},
    "mines": {"machinery": .30, "timber": .25, "chemicals": .20, "steel": .15, "rubber": .10},
    "farms": {"fertilizer": .35, "machinery": .30, "refined": .20, "chemicals": .10, "steel": .05},
    "offices": {"paper": .40, "chemicals": .25, "electrical_equipment": .20, "precision_instruments": .15},
}
# Most a trade's work can fall: building work, factory power, land and freight traffic, mining, harvests, public services.
LOSS = {"building": .80, "power": .50, "transport": .50, "mines": .60, "farms": .35, "offices": .30}
STOCK = .20              # share of a trade's or factory's readiness renewed each month; about five months of stock
OUTBID = .50             # how far trades outbid homes when a good is short
PRICE_REACTION = .15     # cut in a trade's purchases when a price rises
AT_WORK = .85            # how full factories are assumed to be when the 1942 total is divided
LOCAL = .70              # share of mine and farm supplies placed where the mines and farms are
BUILDERS = .40           # part of building that follows real investment; the rest follows people and incomes
MINERALS = set("coal iron copper tin nickel bauxite tungsten sulfur phosphates salt gold silver gems marble oil gas diamonds colored_gems jade amber".split())


def dial(m, name):
    return m.config.get("modern_settings", {}).get("uses_" + name, globals()[name])


def table(m, name):
    """One of the tables above, or the version that knows the step C industries."""
    return getattr(m, "use_tables", {}).get(name) or globals()[name]


def active(m):
    return on(m, "uses")


def crops():
    from trade_economy import FARMS
    return FARMS - {"fish"}


def open_uses(m):
    if not (on(m, "families") and on(m, "factories") and m.development):
        raise ValueError("Step B needs the features 'families' and 'factories'")
    m.work = {}                          # (realm, good) -> tonnes the trades want this month
    m.supply = {}                        # (realm, plant, good) -> how well a factory is stocked, 0 to 1
    m.health = {(r, t): 1. for r in m.realms for t in TRADES}
    m.normal_health = {}
    m.busy = {(r, t): 1. for r in m.realms for t in TRADES}      # activity against 1942
    m.pace, m.normal_pace = {}, {}
    m.invested_so_far = Counter()
    m.use_year = Counter()               # (good, user) -> tonnes
    if "canned_food" in m.kind:
        m.kind["canned_food"] = "food"
    families = {(r, c): m.needs(r, c, 1)[0] for r in m.realms for c in m.commodities}
    world = Counter()
    for (_, c), q in families.items():
        world[c] += q
    taken = Counter()
    for r, plants in m.plants.items():
        for p in plants:
            for c, q in add_small_inputs(m, p).items():
                m.recipes[r, c] += q / 12
                taken[c] += q / 12 * dial(m, "AT_WORK")
            if new_industries.active(m):
                # Step C counted factories among the buyers of its goods, so their whole use comes out of the total.
                for c, q in p["potential_inputs_tonnes_year"].items():
                    if c in new_industries.GOODS:
                        taken[c] += q / 12 * dial(m, "AT_WORK")
    place = {"mines": Counter(), "farms": Counter()}
    fields = crops()
    for (r, c), rows in m.raw.items():
        kind = "mines" if c in MINERALS else "farms" if c in fields else None
        if kind and c in m.anchor:
            place[kind][r] += sum(q for q, _ in rows) * m.anchor[c]
    m.home_left, m.trade_base = {}, {}
    for c in m.commodities:
        users = table(m, "USERS").get(c, {})
        if world[c] <= 0 or not (users or taken[c]):
            continue
        m.home_left[c] = max(.02, 1 - sum(users.values()) - taken[c] / world[c])
        for r in m.realms:
            row = {}
            for t, share in users.items():
                q = families[r, c]
                if t in place and sum(place[t].values()) > 0:
                    local = dial(m, "LOCAL")
                    q = (1 - local) * q + local * world[c] * place[t][r] / sum(place[t].values())
                row[t] = share * q
            m.trade_base[r, c] = row


def add_small_inputs(m, p):
    """Give a factory its small inputs, unless it already has one of that kind. Returns what was added."""
    size, added = p["potential_output_tonnes_year"], {}
    for c, (rate, _) in table(m, "SMALL_INPUTS").get(p["commodity"], {}).items():
        extra = p.setdefault("optional_market_inputs", {})
        if c in m.anchor and c not in extra:
            had = p["potential_inputs_tonnes_year"].pop(c, 0)     # a trace in the old recipe would stop the factory
            extra[c] = max(had, size * rate)
            added[c] = extra[c] - had
    return added


# ---- trades

def wanted(m, r, c, growth):
    """Tonnes each trade wants this month."""
    row = m.trade_base.get((r, c))
    if not row:
        return {}
    price = (m.prices[r, c] / m.anchor[c]) ** -dial(m, "PRICE_REACTION")
    return {t: q * price * m.busy[r, t] * (growth if t in ("building", "offices") else 1) for t, q in row.items()}


def growth(m, r):
    """People and incomes against 1942, as the economy already counts them for ordinary goods."""
    if r in getattr(m, "plain_growth", {}):
        return m.plain_growth[r]   # taken before step C moves money to vehicles and electricity
    base = m.development.base_demand.get((r, "consumer"), 0)
    return m.demand[r, "consumer"] / base if base > 0 else 1


def effect(m, r, trade):
    """1 when a trade is as well supplied as in early 1942, falling to 1 - LOSS when it has nothing."""
    if not on(m, "uses") or (r, trade) not in m.normal_health:
        return 1
    return 1 - dial(m, "LOSS")[trade] * (1 - min(1, m.health[r, trade] / m.normal_health[r, trade]))


def output_effect(m, r, c):
    """Effect on a mine or a harvest."""
    if not on(m, "uses"):
        return 1
    return effect(m, r, "mines") if c in MINERALS else effect(m, r, "farms") if c in crops() else 1


def services(m, r, values):
    """Building and freight earn by the work really done; schools, hospitals and offices need supplies."""
    values["construction"] *= m.busy[r, "building"] * effect(m, r, "building")
    values["freight"] *= effect(m, r, "transport")
    for s in ("education", "healthcare", "professional"):
        values[s] *= effect(m, r, "offices")


def covered(m, got):
    """Trades outbid homes, but not completely."""
    return min(1, got * (1 + dial(m, "OUTBID") * (1 - got)))


def follow(m, key, value, n):
    """Yearly average of an activity against its 1942 average."""
    if n <= 12:
        m.normal_pace[key] = m.normal_pace.get(key, 0) + (value - m.normal_pace.get(key, 0)) / n
        m.pace[key] = m.normal_pace[key]
        return 1
    m.pace[key] += (value - m.pace[key]) / 12
    return m.pace[key] / m.normal_pace[key] if m.normal_pace[key] > 0 else 1


def close_month(m, month, n):
    fields, needed = crops(), table(m, "NEEDED")
    for r in m.realms:
        lack, weight = Counter(), Counter()
        moved = mined = grown = 0
        for c in m.commodities:
            g = month.goods[r, c]
            made = month.production[r, c]
            if c != "gas":
                moved += made + g["arrived"]
            mined += made * m.anchor[c] * (c in MINERALS)
            grown += made * m.anchor[c] * (c in fields)
            need, use = g["needs"][0], g["use"][0] + g["substituted"][0]
            got = covered(m, min(1, use / need)) if need > 0 else 1
            parts = m.work.get((r, c), {})
            left = use
            for t, q in parts.items():
                took = min(left, q * got)
                left -= took
                m.use_year[c, t] += took
                if q > 0 and c in needed[t]:
                    weight[t] += needed[t][c]
                    lack[t] += needed[t][c] * (1 - got)
            m.use_year[c, "homes"] += left
            for name, q in (("crown", g["use"][1] + g["substituted"][1]), ("forces", g["use"][2] + g["substituted"][2] + month.procurement_used[r, c]),
                            ("factories", month.intermediate[r, c]), ("projects", month.investment_used[r, c])):
                m.use_year[c, name] += q
        for t in TRADES:
            now = 1 - lack[t] / weight[t] if weight[t] else 1
            m.health[r, t] += dial(m, "STOCK") * (now - m.health[r, t])
            if n <= 6:
                m.normal_health[r, t] = max(.3, m.health[r, t])
        d, p = m.development.data[r], m.profiles[r]
        spent = d["investment"] - m.invested_so_far[r]
        m.invested_so_far[r] = d["investment"]
        projects = max(.5, min(2, follow(m, (r, "building"), spent, n)))
        m.busy[r, "building"] = 1 + dial(m, "BUILDERS") * (projects - 1)
        for t, value in (("transport", moved), ("mines", mined), ("farms", grown), ("power", p["electricity_mwh_month"]["demand"])):
            m.busy[r, t] = max(.3, min(3, follow(m, (r, t), value, n)))


# ---- factories

def losses(m, commodity):
    """Share of output lost without each input that runs down slowly."""
    return {**{c: loss for c, (_, loss) in table(m, "SMALL_INPUTS").get(commodity, {}).items()}, **table(m, "SIDE_INPUTS").get(commodity, {})}


def slow(m, commodity):
    """Inputs of the main recipe that do not stop the factory."""
    return table(m, "SIDE_INPUTS").get(commodity, {}) if on(m, "uses") else ()


def fitness(m, r, p):
    """Share of its normal output a factory can reach with the small inputs it has in stock."""
    if not on(m, "uses"):
        return 1
    out = 1
    for c, loss in losses(m, p["commodity"]).items():
        out *= 1 - loss * (1 - m.supply.get((r, p["id"], c), 1))
    return out


def draw(m, month, r, p, c, want, number):
    """Take a small input from the warehouse, or something that can replace it."""
    from trade_economy import units
    def spare(x, keep):
        return units(max(0, m.stocks[r, x] - keep * sum(m.needs(r, x, number)) - m.development.reserved[r, x]))
    if want <= 0:
        return
    used = min(units(want), spare(c, .45))
    m.stocks[r, c] -= used
    month.intermediate[r, c] += used
    gap = want - used
    swaps = table(m, "SUBSTITUTES")
    if gap > 0 and c in swaps and swaps[c][0] in m.anchor:
        other, rate = swaps[c]
        taken = min(units(gap * dial(m, "SUBSTITUTE_LIMIT") * rate), spare(other, 1))
        m.stocks[r, other] -= taken
        month.intermediate[r, other] += taken
        gap -= taken / rate
    key = r, p["id"], c
    old = m.supply.get(key, 1)
    m.supply[key] = old + dial(m, "STOCK") * (1 - max(0, gap) / want - old)


def yearly(m):
    uses = {}
    for (c, user), q in m.use_year.items():
        if q > 0:
            uses.setdefault(c, {})[user] = round(q, 3)
    m.use_year.clear()
    return {"used_by": uses, "health": {r: {t: round(effect(m, r, t), 3) for t in TRADES} for r in m.realms},
            "busy": {r: {t: round(m.busy[r, t], 3) for t in TRADES} for r in m.realms},
            "fitness": {r: {p["commodity"]: round(fitness(m, r, p), 3) for p in m.plants[r] if losses(m, p["commodity"])} for r in m.realms}}
