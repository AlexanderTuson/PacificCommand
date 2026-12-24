"""Real uses plan, step E: war and mobilization.

One switch, the feature "war". It needs the world step "arms" and the features of step B. Without a war or a
mobilization in the scenario nothing changes.

  wars            [{"a": nation, "b": nation, "first_month": 25, "last_month": 48, "intensity": 1, "level": "war"}]
  mobilizations   [{"realm": nation, "first_month": 13, "last_month": 24, "level": "mobilized"}]
Nations are given by name or id. "intensity" is how hard the fighting is: 0 is a quiet front, 1 is heavy fighting.
Levels are "mobilized", "war" and "total". Battles are not simulated; real ones can set the intensity later.

  men         are called up month by month, only as fast as there are rifles, packs and uniforms for them. They leave
              farms, factories and offices, and some of them do not come back
  equipment   tanks, guns, trucks and small arms are in service for years. Fighting destroys them and burns shells and fuel
  factories   the crown retools works that make consumer goods, machinery and cloth into arms works, and back afterwards
  money       higher taxes, then war bonds, then printing. Printed money raises prices and weakens the currency
  peace       soldiers go home, arms orders stop until the surplus is worn out, and bonds are paid back

Only printed money is created here, and it is counted in m.printed.
"""
from collections import Counter

import arms
import currency
import levers
from warfighting_reform import on

FEATURES = ("war",)
LEVELS = ("peace", "mobilized", "war", "total")
MEN = {"mobilized": .02, "war": .05, "total": .08}     # share of the population in the army, standing army included
TAX = {"mobilized": .05, "war": .15, "total": .20}     # most that is added to the tax rate
TAXED = .80                # points added to the tax rate for each point of output the war costs: about half is paid by taxes
FIGHT = {"mobilized": 1, "war": 1, "total": 1.4}      # shells and fuel used by each man at the front, by level
TAX_PACE = .012            # most a tax rate moves in a month
CALL_UP = .0035            # most of the population called up in a month
CAMP = 1.15                # men in the army for each full set of small arms
HOMEWARD = .08             # share of the called-up men who go home each month of peace
THIN = {"small_arms": .30, "tanks": .35, "artillery": .35, "motor_vehicles": .40}   # equipment for each man of a mass army, against the small peacetime army
KIT = ("tanks", "artillery", "small_arms", "motor_vehicles")
ISSUE = 9                  # months over which missing equipment is ordered
WORTH = {"small_arms": .40, "tanks": .20, "artillery": .20, "motor_vehicles": .20}   # weight of each in readiness
LOST = {"tanks": .040, "artillery": .020, "small_arms": .020, "motor_vehicles": .030}  # share of equipment lost a month in heavy fighting
FIRED = {"ammunition": .20, "refined": .35, "pharmaceuticals": .004, "explosives": .010}  # extra tonnes a man a year in heavy fighting
# How a called-up man's use compares with a peacetime soldier's, whose figure also covers barracks, bases and fleets.
SCALE = {"food": .25, "wheat": .25, "rice": .25, "canned_food": 1, "textiles": .50, "refined": .15, "coal": .25, "steel": .25, "machinery": .15,
         "pharmaceuticals": .70, "rubber_products": .50, "electrical_equipment": .40, "precision_instruments": .30, "alloy_steel": .20,
         "ammunition": 1}
AT_SEA = 1.3               # fuel burned by a navy at war, against peace
KILLED, HURT = .0035, .0035  # share of the army killed, and sent home for good, each month of heavy fighting
SHIPS_LOST = .008          # share of the fleet sunk each month of heavy fighting
CARGO_LOST = .010          # share of the merchant fleet sunk each month
REBUILD = .015             # share of the lost merchant fleet replaced each month
CARGO_PRICE = 45           # dollars for each tonne of monthly cargo room rebuilt
SOLDIER = 10               # dollars a month for a called-up man: pay, transport, depots and his family's allowance
MISSED = .50               # work lost on farms and in offices for each man who left; neighbours and women take up the rest
MISSED_WORKS = .65         # the same for factories
HUNGER = .60               # industrial output lost when a nation has no food at all, beyond the first 2%
RETOOL = .03               # share of a works that can be turned over to arms each month
TURNED = {"consumer": .60, "luxury": .80, "perfume": .80, "carpets": .60, "porcelain": .50, "machinery": .25, "electrical_equipment": .20, "motor_vehicles": .15, "textiles": .15, "paper": .10}
RETOOL_COST = .35          # crown pays this part of the value of the works turned over
BONDS = .10                # share of families' and companies' spare money lent to the crown each month
BOND_INTEREST, BOND_REPAY = .0025, .010
PRINT = .05                # most new money a month, as a share of the nation's money
MONEY_PRICES = .70         # how far prices follow the amount of printed money
RETIRE = .010              # share of the printed money that stops raising prices each month of peace, as trade recovers and absorbs it


def dial(m, name):
    return m.config.get("modern_settings", {}).get("war_" + name, globals()[name])


def active(m):
    return on(m, "war")


# ---- the scenario

def prepare(world, config):
    """Turn names into ids and tell the diplomats who is at war. Runs before the market is made."""
    ids = {n["name"]: n["id"] for n in world["economy"]["nations"]}
    known = set(ids.values())
    def realm(x):
        r = ids.get(x, x)
        if r not in known:
            raise ValueError(f"Unknown nation in a war: {x}")
        return r
    config["wars"] = [{"intensity": 1, "level": "war", **row, "a": realm(row["a"]), "b": realm(row["b"])} for row in config.get("wars", ())]
    config["mobilizations"] = [{"level": "mobilized", **row, "realm": realm(row["realm"])} for row in config.get("mobilizations", ())]
    for row in (*config["wars"], *config["mobilizations"]):
        if row["level"] not in MEN or not 0 <= row.get("intensity", 1) <= 2 or not 1 <= row["first_month"] <= row["last_month"]:
            raise ValueError(f"Invalid war or mobilization: {row}")
    config["relations"] = [*config.get("relations", ()), *({"a": w["a"], "b": w["b"], "stance": "war", "score": -10, "first_month": w["first_month"],
                                                          "last_month": w["last_month"]} for w in config["wars"])]


def open_war(m):
    if not (arms.active(m) and on(m, "uses") and on(m, "factories") and currency.active(m)):
        raise ValueError("Step E needs the world step 'arms' and the features 'uses', 'factories' and 'currency'")
    m.level = {r: "peace" for r in m.realms}
    m.called, m.killed, m.hurt = Counter(), Counter(), Counter()
    m.war_factor, m.war_extra = {}, {}          # (realm, good) -> what an army order is multiplied by, and tonnes added
    m.kit = {(r, c): 12 * arms.LIFE / 12 * m.needs(r, c, 1)[2] for r in m.realms for c in KIT}
    m.kit_each = {(r, c): m.kit[r, c] / max(1, m.profiles[r]["army"]) for r in m.realms for c in KIT}
    m.fought = set()                            # nations whose army has been larger than in peace
    m.ready, m.supplied = {r: 1. for r in m.realms}, {r: 1. for r in m.realms}
    m.peace_tax = {r: p["tax_rate"] for r, p in m.profiles.items()}
    m.turned, m.turned_into = Counter(), Counter()   # (realm, plant id) -> tonnes; (realm, arms good) -> tonnes
    m.works_before = {}
    m.war_bonds, m.printed = Counter(), Counter()
    m.sunk, m.sinking, m.cargo_before, m.cargo_lost = Counter(), Counter(), {}, {}
    m.burden, m.peace_burden = {}, {}           # military spending as a share of output, lately and before the war
    m.recent_arms = Counter()                   # (realm, arms good) -> tonnes imported lately each month


# ---- who is fighting

def fronts(m, r, n):
    """Enemies and how hard the fighting is, for one nation this month."""
    return [(w["b"] if w["a"] == r else w["a"], w["intensity"]) for w in m.config["wars"] if r in (w["a"], w["b"]) and w["first_month"] <= n <= w["last_month"]]


def level(m, r, n):
    rows = [w["level"] for w in m.config["wars"] if r in (w["a"], w["b"]) and w["first_month"] <= n <= w["last_month"]]
    rows += [w["level"] for w in m.config["mobilizations"] if w["realm"] == r and w["first_month"] <= n <= w["last_month"]]
    return max(rows, key=LEVELS.index, default="peace")


def first(m, r):
    """The crown's orders come before everyone else's."""
    return active(m) and m.level[r] != "peace"


def regulars(m, r):
    return m.profiles[r]["army"] + m.procurement.recruited[r]


def men(m, r):
    return regulars(m, r) + m.called[r]


def heat(m, r, n):
    return min(1.5, sum(q for _, q in fronts(m, r, n)))


# ---- effects the rest of the engine asks for

def order(m, r, c, forces):
    """An army's order this month, with what mobilization and fighting add."""
    if (r, c) not in m.war_factor:
        return forces
    return forces * m.war_factor[r, c] + m.war_extra[r, c]


def away(m, r):
    """Workers' share now in uniform."""
    if not active(m):
        return 0
    return m.called[r] / max(1, .48 * m.development.data[r]["population"])


def at_work(m, r):
    return 1 - MISSED * away(m, r)


def factory_hands(m, r):
    return 1 - MISSED_WORKS * away(m, r)


def fed(m, r):
    """Hungry people work less."""
    if not active(m):
        return 1
    return 1 - HUNGER * max(0, m.development.last.get(r, {}).get("food_gap", 0) - .02)


def pay(m, r):
    return m.called[r] * SOLDIER if active(m) else 0


def price_level(m, r):
    """Printed money chases the same goods."""
    if not active(m) or not m.printed[r]:
        return 1
    return 1 + dial(m, "MONEY_PRICES") * m.printed[r] / max(1, m.home_money[r] - m.printed[r])


def weaker_money(m, r):
    """Monthly fall of a currency while its crown prints."""
    return min(.02, .10 * (price_level(m, r) - 1)) if active(m) and m.level[r] != "peace" else 0


# ---- the start of a month

def target(m, r):
    """Men the crown wants under arms."""
    return max(regulars(m, r), dial(m, "MEN").get(m.level[r], 0) * m.development.data[r]["population"])


def call_up(m, r, n):
    p, people = m.profiles[r], m.development.data[r]["population"]
    now = m.level[r]
    if now == "peace":
        m.called[r] = m.called[r] * (1 - HOMEWARD) if m.called[r] > 500 else 0
        return
    m.fought.add(r)
    small = m.kit_each[r, "small_arms"] * THIN["small_arms"]
    limit = max(regulars(m, r), m.kit[r, "small_arms"] / small * CAMP if small else 0)
    goal = min(limit, target(m, r)) - regulars(m, r)
    step = dial(m, "CALL_UP") * people * fed(m, r)
    m.called[r] = max(0, m.called[r] + min(step, goal - m.called[r]) if goal > m.called[r] else m.called[r] - min(step, m.called[r] - max(0, goal)))


def requirement(m, r, c, force=None):
    """Equipment the whole army should have. A regular soldier's share never falls below the thin wartime scale."""
    return m.kit_each[r, c] * max(regulars(m, r), THIN[c] * (force or men(m, r)))


def plan_orders(m, r, n):
    """What the army asks for on top of, or instead of, its peacetime orders."""
    for c in set(SCALE) | set(FIRED) | set(KIT):
        m.war_factor.pop((r, c), None)
        m.war_extra.pop((r, c), None)
    if r not in m.fought:
        return
    p, force, hot = m.profiles[r], men(m, r), heat(m, r, n)
    more = m.called[r] / max(1, regulars(m, r))
    # Rifles and guns are ordered for the army that is coming, not only for the one that is there.
    coming = max(force, min(target(m, r), force + ISSUE * dial(m, "CALL_UP") * m.development.data[r]["population"])) if m.level[r] != "peace" else force
    for c in set(SCALE) | set(FIRED):
        if c in m.anchor:
            factor = 1 + SCALE.get(c, 0) * more
            if c == "refined" and hot:
                factor += AT_SEA - 1
            m.war_factor[r, c] = factor
            m.war_extra[r, c] = FIRED.get(c, 0) / 12 * force * hot * m.ready[r] * FIGHT.get(m.level[r], 1)
    for c in KIT:
        want = m.kit[r, c] / arms.LIFE + LOST[c] * hot * m.kit[r, c]
        gap = requirement(m, r, c, coming) - m.kit[r, c]
        want += gap / ISSUE if gap > 0 else gap / 24     # surplus equipment is used up before new is ordered
        m.war_factor[r, c], m.war_extra[r, c] = 0, max(0, want)
        if m.level[r] == "peace" and not m.called[r] and gap > -.05 * m.kit[r, c]:
            del m.war_factor[r, c], m.war_extra[r, c]    # back to normal orders
    if m.level[r] == "peace" and not m.called[r] and not any((r, c) in m.war_factor for c in KIT):
        for c in set(SCALE) | set(FIRED):
            m.war_factor.pop((r, c), None)
            m.war_extra.pop((r, c), None)
        m.fought.discard(r)


def set_taxes(m, r):
    p = m.profiles[r]
    cost = m.burden.get(r, 0) - m.peace_burden.get(r, 0)
    goal = m.peace_tax[r] + levers.tax(m, r) + max(0, min(TAX.get(m.level[r], 0), TAXED * cost))
    if m.level[r] == "peace" and m.war_bonds[r] > .5 * p["services_value_month"]:
        goal += .02      # paying back the war
    goal = max(.02, goal * levers.obeyed(m, r))
    p["tax_rate"] += max(-TAX_PACE, min(TAX_PACE, goal - p["tax_rate"]))


# ---- factories turned over to arms

def new_works(m, r, c):
    """An empty arms works in the city of the nation's largest factory."""
    import modern_world
    import real_uses
    seat = max((p for p in m.plants[r]), key=lambda p: p["potential_output_tonnes_year"] * m.anchor[p["commodity"]])
    recipe = {x: 1. * q for x, q in m.catalog[c]["inputs_tonnes_per_output_tonne"].items()}
    p = {**seat, "id": f"WAR-{r}-{c}", "commodity": c, "potential_output_tonnes_year": 1., "output_tonnes_year": 1., "potential_inputs_tonnes_year": recipe,
         "inputs_tonnes_year": recipe, "optional_market_inputs": {}, "rubber_sensitive_output": 0}
    real_uses.add_small_inputs(m, p)
    m.plants[r].append(p)
    m.economy["industries"].append(p)
    spot = p["x"], p["y"]
    m.network.origins[r, c].append((1., p["city"], spot))
    for x, q in recipe.items():
        m.network.destinations[r, x].append((q, p["city"], spot))
    m.options.cache_clear()
    m.network.feeder.cache_clear()
    m.network.overland.cache_clear()
    return p


def arms_works(m, r, c):
    return max((p for p in m.plants[r] if p["commodity"] == c), key=lambda p: p["potential_output_tonnes_year"], default=None)


def turn_over(m, month, r):
    """Retool other works for the arms the nation cannot get, as far as the crown can pay."""
    from market_response import resize
    lack = {}
    for c in arms.GOODS:
        here = sum(p["potential_output_tonnes_year"] for p in m.plants[r] if p["commodity"] == c)
        gap = 12 * (order(m, r, c, 0) - m.recent_arms[r, c]) - .95 * here
        if gap > 0:
            lack[c] = gap * m.anchor[c]
    works = []
    for p in m.plants[r]:
        limit = TURNED.get(p["commodity"])
        if limit:
            key = r, p["id"]
            size = m.works_before.setdefault(key, p["potential_output_tonnes_year"])
            q = min(RETOOL * size, limit * size - m.turned[key], p["potential_output_tonnes_year"] - .1 * size)
            if q > 0:
                works.append((p, key, q))
    value = sum(q * m.anchor[p["commodity"]] for p, _, q in works)
    want = min(value, .5 * sum(lack.values()))
    if want <= 1000:
        return
    paid = m.transfer(month, "war_retooling", (r, "crown"), (r, "estates_firms"), RETOOL_COST * want)
    want = paid / RETOOL_COST
    for p, key, q in works:
        q *= want / value
        m.turned[key] += q
        resize(p, 1 - q / p["potential_output_tonnes_year"])
    for c, q in lack.items():
        made = want * q / sum(lack.values()) / m.anchor[c]
        p = arms_works(m, r, c) or new_works(m, r, c)
        resize(p, 1 + made / p["potential_output_tonnes_year"])
        m.turned_into[r, c] += made


def turn_back(m, r):
    from market_response import resize
    rows = [(p, (r, p["id"])) for p in m.plants[r] if m.turned[r, p["id"]] > 0]
    if not rows:
        return
    part = 1
    for p, key in rows:
        q = min(m.turned[key], RETOOL * 1.3 * m.works_before[key])
        part = min(part, q / m.turned[key])
    for p, key in rows:
        q = m.turned[key] * part
        resize(p, 1 + q / p["potential_output_tonnes_year"])
        m.turned[key] -= q
    for c in arms.GOODS:
        q, p = m.turned_into[r, c] * part, arms_works(m, r, c)
        if q > 0:
            resize(p, max(.05, 1 - q / p["potential_output_tonnes_year"]))
            m.turned_into[r, c] -= q


def start_month(m, month, n):
    """Before anything else happens: levels, men, orders, taxes and factories."""
    for r in m.realms:
        m.level[r] = level(m, r, n)
        call_up(m, r, n)
        plan_orders(m, r, n)
        if r in m.fought or m.profiles[r]["tax_rate"] != m.peace_tax[r] or levers.tax(m, r) or levers.obeyed(m, r) < 1:
            set_taxes(m, r)
        if first(m, r):
            turn_over(m, month, r)
        else:
            turn_back(m, r)
        m.profiles[r]["production_multiplier"] = at_work(m, r) * m.config.get("realms", {}).get(r, {}).get("production_multiplier", 1)


# ---- money

def finance(m, month, r):
    """Fill the hole in the war chest: bonds first, then the printing press."""
    from warfighting_reform import outlay_reserve
    crown, homes, firms = (r, "crown"), (r, "households"), (r, "estates_firms")
    base = m.profiles[r]["services_value_month"]
    owed = m.war_bonds[r]
    if owed > 0:
        m.transfer(month, "war_bond_interest", crown, homes, owed * BOND_INTEREST)
    gap = outlay_reserve(m, r) - m.cash[crown]
    if first(m, r):
        for account, keep in ((homes, .20), (firms, .50)):
            q = m.transfer(month, "war_bond_sale", account, crown, min(max(0, gap), BONDS * max(0, m.cash[account] - keep * base)))
            m.war_bonds[r] += q
            gap -= q
        if gap > 0:
            new = currency.home_change(m, crown, min(gap, dial(m, "PRINT") * m.home_money[r]))
            m.printed[r] += new
            month.finance[r, "war_money_printed_received"] += new
    else:
        if owed > 0 and gap < 0:
            m.war_bonds[r] -= m.transfer(month, "war_bond_repayment", crown, homes, min(owed * BOND_REPAY, -gap * .25))
        m.printed[r] = m.printed[r] * (1 - RETIRE) if m.printed[r] > 1000 else 0


# ---- the end of a month

def coverage(m, month, r, c):
    row = month.goods[r, c]
    need = row["needs"][2]
    return min(1, (row["use"][2] + row["substituted"][2]) / need) if need > 0 else 1


def strength(m, r):
    """Men who can really fight: equipped and supplied."""
    return men(m, r) * m.ready[r] * (.3 + .7 * m.supplied[r])


MILITARY = ("forces_procurement_paid", "standing_force_payroll_paid", "expanded_force_payroll_paid", "war_payroll_paid", "program_procurement_paid", "war_retooling_paid")


def close_month(m, month, n, summaries):
    power = {r: strength(m, r) for r in m.realms}
    for r in m.realms:
        hot, d = heat(m, r, n), m.development.data[r]
        share = sum(month.finance[r, k] for k in MILITARY) / max(1, summaries[r]["gdp"])
        m.burden[r] = .75 * m.burden.get(r, share) + .25 * share
        if r not in m.fought:
            m.peace_burden[r] = m.burden[r]
        if r in m.fought:
            for c in arms.GOODS:
                m.recent_arms[r, c] = .7 * m.recent_arms[r, c] + .3 * month.imports[r, c]
        for c in KIT:
            m.kit[r, c] *= 1 - 1 / arms.LIFE - LOST[c] * hot
            m.kit[r, c] += month.goods[r, c]["use"][2]
        if r not in m.fought:
            continue
        rows = {c: q for c, q in WORTH.items() if m.kit_each[r, c] > 0}
        m.ready[r] = sum(q * min(1, m.kit[r, c] / requirement(m, r, c)) for c, q in rows.items()) / sum(rows.values())
        m.supplied[r] = min(coverage(m, month, r, "ammunition"), coverage(m, month, r, "refined"), .5 + .5 * coverage(m, month, r, "canned_food"))
        if not hot:
            continue
        foes = fronts(m, r, n)
        odds = max(.5, min(2, sum(power[e] for e, _ in foes) / max(1, power[r])))
        dead, out = (min(m.called[r] * .1, rate * men(m, r) * hot * odds) for rate in (KILLED, HURT))
        m.called[r] -= dead + out
        m.killed[r] += dead
        m.hurt[r] += out
        d["population"] -= round(dead)
        d["deaths"] += round(dead)
        fleet = m.profiles[r]["warships"] + m.procurement.commissioned[r]
        theirs = sum(m.profiles[e]["warships"] + m.procurement.commissioned[e] for e, _ in foes)
        if fleet > 0 and theirs > 0:
            m.sinking[r] += SHIPS_LOST * hot * fleet * max(.5, min(1.5, theirs / fleet))
            gone = min(int(m.sinking[r]), fleet)
            m.sinking[r] -= gone
            m.sunk[r] += gone
            m.procurement.commissioned[r] -= gone
            m.cargo_before.setdefault(r, dict(m.profiles[r]["merchant_payload"]))
            for mode, q in m.profiles[r]["merchant_payload"].items():
                m.profiles[r]["merchant_payload"][mode] = q * (1 - CARGO_LOST * hot)
                m.cargo_lost[r, mode] = m.cargo_lost.get((r, mode), 0) + q * CARGO_LOST * hot
    for (r, mode), q in m.cargo_lost.items():
        if q > 1:
            paid = m.transfer(month, "merchant_fleet_rebuilding", (r, "merchants"), (r, "estates_firms"), q * REBUILD * CARGO_PRICE)
            m.profiles[r]["merchant_payload"][mode] += paid / CARGO_PRICE
            m.cargo_lost[r, mode] -= paid / CARGO_PRICE


def yearly(m):
    """State of every nation that has fought or mobilized."""
    out = {}
    for r in m.realms:
        if r in m.fought or m.killed[r] or m.war_bonds[r] > 1 or m.printed[r]:
            out[r] = {"level": m.level[r], "men": round(men(m, r)), "called": round(m.called[r]), "killed": round(m.killed[r]), "ready": round(m.ready[r], 3),
                      "supplied": round(m.supplied[r], 3), "strength": round(strength(m, r)), "kit": {c: round(m.kit[r, c]) for c in KIT},
                      "wanted": {c: round(requirement(m, r, c)) for c in KIT}, "burden": round(m.burden[r], 3), "tax_rate": round(m.profiles[r]["tax_rate"], 3),
                      "bonds": round(m.war_bonds[r]), "printed": round(m.printed[r]), "price_level": round(price_level(m, r), 3), "sunk": m.sunk[r],
                      "turned": round(sum(q * m.anchor[p["commodity"]] for p in m.plants[r] for q in [m.turned[r, p["id"]]])),
                      "turned_into": {c: round(m.turned_into[r, c]) for c in arms.GOODS}, "away": round(away(m, r), 4)}
    return out
