"""New 1942, step 4: families, factories, wages and investors react to prices.

Four features, each with its own switch. All of them need "prices" from step 3.
  families   families buy less of what became dear and more of what became cheap. When real pay falls they cut
             luxuries first, then goods, then fuel, and food last. Crown and army orders do not change
  factories  a line that loses money cuts output, and after a year of losses it starts to close. A line that
             earns very well adds a small extra shift. Crown arsenals keep working,
             and the treasury enlarges them when arms are scarce
  wages      pay follows the need for factory workers, and people move into industry where pay is good
  investors  private money builds factories where they should earn most, at home or in friendly nations.
             The treasury builds only arsenals. Foreign owners are paid part of the profit

Nothing here creates goods or money. Goods that nobody makes anywhere yet are left alone; they come in step 7.
"""
from collections import Counter

import arms
import banks
import insurance
import careful_growth
import crowding
import rulers
import luxuries
import currency
import means
import real_uses
import pacts
import war
import living
import relations
import dynasties
import levers
from trade_policy import cool
from warfighting_reform import on

FEATURES = ("families", "factories", "wages", "investors")
PRICE_REACTION = {"food": .10, "fuel": .25, "works": .40, "goods": .60, "luxury": 1.1}  # cut when a price rises
PAY_REACTION = {"food": .15, "fuel": .25, "works": 0, "goods": .80, "luxury": 1.3}      # cut when real pay falls
WORKS = set("steel fabricated_steel machinery cement chemicals fertilizer iron copper tin nickel bauxite aluminum tungsten sulfur "
            "phosphates timber hardwood rubber electrical_equipment marble explosives cotton wool alloy_steel marine_engines rubber_products".split())
APPETITE_RANGE = (.30, 1.50)   # families never cut or raise a purchase beyond this
RUNNING = .50                  # wages and other running costs, as a share of a line's normal value added
CUTBACK = 1.2                  # how sharply a losing line cuts output
SLOW_DOWN, SPEED_UP = .08, .15 # share of the gap closed each month when cutting back and when recovering
EXTRA_SHIFT = .10              # most a very profitable line adds
CLOSING_AFTER = 12             # months of losses before a line starts to close
CLOSING = .01                  # share of capacity a closing line loses each month
REMNANT = .10                  # share of its best size that is mothballed rather than scrapped
WAGE_PULL = .70                # how strongly wages follow the need for workers
WAGE_RANGE = (.75, 1.50)
WAGE_PACE = .04
MOVE = .01                     # monthly move of workers into industry when wages are double normal
HURDLE = .10                   # yearly profit on the money invested that investors want at home
ABROAD = .04                   # extra profit wanted for investing abroad
RICH = .15                     # how much less profit abroad satisfies a nation whose foreign reserves are overflowing
SMALLEST = .02                 # smallest project worth the trouble, in months of service output
BUILD = .6                     # dollars of yearly output, at normal prices, that a dollar of building buys
CAUTION = .60                  # share of today's unusual price that investors expect to last
SITES = 4                      # private factory projects a nation can have under way
OWNER_SHARE = .50              # part of a foreign-owned line's profit that is sent home


def dial(m, name):
    return m.config.get("modern_settings", {}).get("react_" + name, globals()[name])


def active(m):
    return any(on(m, f) for f in FEATURES)


def open_response(m):
    if not on(m, "prices"):
        raise ValueError("Step 4 needs the feature 'prices'")
    m.lines = {}                    # (realm, plant id) -> run, loss (months), best (largest size), margin
    m.wage = {r: 1. for r in m.realms}
    m.living_cost = {r: 1. for r in m.realms}
    m.family = {}
    m.normal_need, m.normal_pay, m.pay = {}, {}, {}
    m.owners = Counter()            # (investor, host, plant id) -> tonnes a year paid for
    m.capacity_closed, m.capacity_built = Counter(), Counter()
    m.invested = Counter()
    if careful_growth.active(m):
        careful_growth.open_growth(m)
    if crowding.active(m):
        crowding.open_crowding(m)
    if real_uses.active(m):
        real_uses.open_uses(m)
    if means.active(m):
        means.open_means(m)


def kind(m, c):
    k = m.kind[c]
    return "works" if k == "goods" and c in WORKS else k


# ---- families

def appetite(m, r, c):
    """What families want against normal, after looking at the price and at their pay."""
    group = kind(m, c)
    price = m.prices[r, c] * levers.shop_price(m, r, c) / m.anchor[c] / m.living_cost[r] ** .5
    pay = min(1, m.pay[r] / m.normal_pay[r]) if m.normal_pay.get(r) and r in m.pay else 1
    low, high = dial(m, "APPETITE_RANGE")
    return max(low, min(high, price ** -dial(m, "PRICE_REACTION")[group] * max(.05, pay) ** dial(m, "PAY_REACTION")[group]))


def family_demand(m, r, n):
    """Scale the family part of each national demand. Market.needs splits it again with the same two numbers."""
    uses = real_uses.active(m)
    growth = real_uses.growth(m, r) if uses else 1
    taste = luxuries.choose(m, r, {c: appetite(m, r, c) for c in m.group}) if luxuries.active(m) else {}
    for c in m.commodities:
        m.family.pop((r, c), None)
        if uses:
            m.work.pop((r, c), None)
        wants = m.needs(r, c, n)
        if wants[0] > 0:
            share, change = wants[0] / sum(wants), appetite(m, r, c) * taste.get(c, 1) * means.wanted(m, r, c) * levers.allowed(m, r, c)
            if uses:
                change *= m.home_left.get(c, 1)
            blend = 1 - share + share * change
            m.demand[r, c] *= blend
            m.family[r, c] = change, blend
        if uses:
            work = real_uses.wanted(m, r, c, growth)
            if work:
                m.work[r, c] = work
                m.demand[r, c] = m.demand.get((r, c), 0) + sum(work.values())


# ---- factories

def running_cost(m, r, p):
    """Wages and other running costs of a tonne."""
    normal = sum(q * m.anchor[x] for x, q in p["potential_inputs_tonnes_year"].items()) / max(1e-9, p["potential_output_tonnes_year"])
    value = max(m.anchor[p["commodity"]] - normal, .1 * m.anchor[p["commodity"]])
    cost = dial(m, "RUNNING") * value * m.wage[r] * m.living_cost[r] ** .5
    return max(.6 * cost, min(1.4 * cost, cost + careful_growth.size_edge(m, r, p["commodity"]) * m.anchor[p["commodity"]]))


def margin(m, r, p):
    """Profit on a tonne at today's prices, as a multiple of its running costs. A normal line earns about 1."""
    inputs = sum(q * m.prices[r, x] for x, q in p["potential_inputs_tonnes_year"].items()) / max(1e-9, p["potential_output_tonnes_year"])
    cost = running_cost(m, r, p)
    return (m.prices[r, p["commodity"]] + levers.subsidy(m, r, p["commodity"]) - inputs - cost) / cost


def run_target(m, profit):
    if profit < 0:
        return max(0, 1 + dial(m, "CUTBACK") * profit)
    return 1 + dial(m, "EXTRA_SHIFT") * min(1, max(0, profit - 2) / 2)


def line(m, r, p):
    row = m.lines.setdefault((r, p["id"]), {"run": 1., "loss": 0, "best": 0., "margin": 1.})
    row["best"] = max(row["best"], p["potential_output_tonnes_year"])
    return row


def resize(p, factor):
    for key in ("potential_output_tonnes_year", "output_tonnes_year"):
        if key in p:
            p[key] *= factor
    done = set()
    for key in ("potential_inputs_tonnes_year", "inputs_tonnes_year", "optional_market_inputs"):
        # New plants keep the same table under two names; shrink it only once.
        if key in p and id(p[key]) not in done:
            done.add(id(p[key]))
            for x in p[key]:
                p[key][x] *= factor


def shrink(m, r, p, share):
    """Take machines out of a line for good."""
    row = line(m, r, p)
    if p["potential_output_tonnes_year"] <= dial(m, "REMNANT") * row["best"]:
        return
    lost = p["potential_output_tonnes_year"] * share
    resize(p, 1 - share)
    m.capacity_closed[r, p["commodity"]] += lost
    d = m.development.data[r]
    d["capital"] = max(.2 * m.development.initial_capital[r], d["capital"] - lost * m.anchor[p["commodity"]])


def steer_factories(m):
    for r, plants in m.plants.items():
        for p in plants:
            row = line(m, r, p)
            row["margin"] = margin(m, r, p) if p["potential_output_tonnes_year"] > 0 else 0
            if p["commodity"] == "military":
                continue  # crown arsenals work to orders, not for profit
            gap = run_target(m, row["margin"]) - row["run"]
            row["run"] += gap * dial(m, "SPEED_UP" if gap > 0 else "SLOW_DOWN")
            row["loss"] = row["loss"] + 1 if row["margin"] < 0 else max(0, row["loss"] - 2)
            if row["loss"] > dial(m, "CLOSING_AFTER"):
                shrink(m, r, p, dial(m, "CLOSING"))
            elif on(m, "careful"):
                careful_growth.wear(m, r, p, row["margin"], lambda share: shrink(m, r, p, share))


def count_inputs(m):
    """Lines that stand still do not order materials."""
    m.recipes.clear()
    for r, plants in m.plants.items():
        for p in plants:
            run = line(m, r, p)["run"]
            for table in (p["potential_inputs_tonnes_year"], p.get("optional_market_inputs", {})):
                for x, q in table.items():
                    m.recipes[r, x] += q * run / 12


def run_rate(m, r, p):
    return m.lines[r, p["id"]]["run"] if on(m, "factories") and (r, p["id"]) in m.lines else 1


# ---- wages

def steer_wages(m, n):
    for r, p in m.profiles.items():
        work = [(q["potential_output_tonnes_year"] * m.anchor[q["commodity"]], run_rate(m, r, q)) for q in m.plants[r]]
        busy = sum(v * run for v, run in work) / max(1, sum(v for v, _ in work))
        need = p["factory_jobs"] * busy / max(1, p["factory_workers"])
        if n <= 12:
            m.normal_need[r] = m.normal_need.get(r, 0) + (need - m.normal_need.get(r, 0)) / n
            continue
        low, high = dial(m, "WAGE_RANGE")
        aim = max(low, min(high, (need / max(1e-9, m.normal_need[r])) ** dial(m, "WAGE_PULL")))
        m.wage[r] += (aim - m.wage[r]) * dial(m, "WAGE_PACE")
        d = m.development.data[r]
        d["joined"] = max(.85, min(1.30, d.get("joined", 1) * (1 + dial(m, "MOVE") * (m.wage[r] - 1))))


def wage_share(m, r):
    """Part of the value a nation's goods add that is paid as wages."""
    normal = .63 - m.profiles[r]["estate_share"] * .24
    return min(.80, normal * m.wage[r]) if getattr(m, "react", False) and on(m, "wages") else normal


# ---- investors

def makers(m):
    return {p["commodity"] for plants in m.plants.values() for p in plants if p["potential_output_tonnes_year"] > 0}


def world_view(m):
    """What every investor can see: yearly use and shortage of each good, and what is already being built."""
    use, short, coming = Counter(), Counter(), Counter()
    for (r, c), q in m.last_need.items():
        use[c] += 12 * q
        short[c] += 12 * m.last_short[r, c]
    for orders in m.development.projects.values():
        for o in orders:
            if o["kind"] == "factory" and o["remaining"] > 0 and o.get("state") != "cancelled":
                coming[o["commodity"]] += o["budget"] * dial(m, "BUILD") / m.anchor[o["commodity"]]
    return use, short, coming


def recipe_of(m, r, c):
    own = max((p for p in m.plants[r] if p["commodity"] == c), key=lambda p: p["potential_output_tonnes_year"], default=None)
    if own and own["potential_output_tonnes_year"] > 0:
        return {x: q / own["potential_output_tonnes_year"] for x, q in own["potential_inputs_tonnes_year"].items()}, own
    return m.catalog[c].get("inputs_tonnes_per_output_tonne") or None, None


def room(m, r, c, view):
    """Tonnes a year the world could still take before a new factory only adds to a glut."""
    if on(m, "careful"):
        return careful_growth.room(m, r, c, view)
    use, short, coming = view
    return max(0, short[c] + .03 * use[c] - coming[c])


def expected_return(m, r, c, view):
    """Yearly profit on each dollar invested, as a careful investor would guess it."""
    use, short, coming = view
    recipe, own = recipe_of(m, r, c)
    free, careful = room(m, r, c, view), on(m, "careful")
    if recipe is None or free <= 0:
        return 0
    if own is not None and (not careful_growth.full_enough(m, r, c) if careful else m.development.last.get(r, {}).get("use", {}).get(c, 1) < .75):
        return 0  # the present factory is not full, so a larger one would stand idle too
    normal = m.anchor[c]
    price = m.prices[r, c] / normal
    if m.network.port_ids[r] and c in m.world_price:
        price = max(price, .8 * m.world_price[c] / normal / (m.rate[r] if m.floating else 1))
    price = normal * (1 + (price - 1) * dial(m, "CAUTION") * (1 if careful else free / (short[c] + .03 * use[c])))
    cost, secure = 0, 1
    for x, q in recipe.items():
        cost += q * m.prices[r, x]
        lack = max(m.development.last.get(r, {}).get("gaps", {}).get(x, 0) if own is not None else 0, m.global_pressure[x])
        at_home = bool(m.raw[r, x]) or any(p["commodity"] == x for p in m.plants[r])
        if not at_home and not m.network.port_ids[r] and m.last_need[r, x] <= 0:
            return 0  # no way to bring the materials in
        secure = min(secure, 1 - min(1, lack))
    value = max(normal - sum(q * m.anchor[x] for x, q in recipe.items()), .1 * normal)
    profit = price + levers.subsidy(m, r, c) - cost - dial(m, "RUNNING") * value * m.wage[r] * m.living_cost[r] ** .5
    if careful:
        profit -= careful_growth.dial(m, "CAPITAL") * value
    profit -= careful_growth.size_edge(m, r, c, own is None) * normal
    from development import PROJECT_MATERIALS
    from modern_world import shares
    building = 1 + sum(w * (m.prices[r, x] / m.anchor[x] - 1) for x, w in shares(m, PROJECT_MATERIALS["factory"]).items())
    return dial(m, "BUILD") * profit / normal * secure / max(.6, building) * m.profiles[r].get("industrial_operating_factor", 1) + levers.eager(m, r, c)


def order(m, r, c, n, budget, owner=None):
    d = m.development
    d.new_id += 1
    d.projects[r].append(dict(id=f"I{d.new_id:04d}", kind="factory", commodity=c, start=n, remaining=6, months=6, budget=budget, spent=0.,
                              site=None, state="queued", bond_finance=False, stalled=0, private=True, owner=owner))
    m.invested[owner or r, r] += budget


def under_way(m, r):
    return [o for o in m.development.projects[r] if o.get("private") and o["kind"] == "factory" and o["remaining"] > 0 and o.get("state") != "cancelled"]


def invest(m, month, n):
    """Each quarter, investors look at every line at home and in friendly nations and back the best ones."""
    d, known = m.development, sorted(makers(m) - {"military"})
    for r in m.realms:
        for o in under_way(m, r):
            if o["stalled"] >= 9:
                o["state"] = "cancelled"
    view = world_view(m)
    base = {r: p["services_value_month"] for r, p in m.profiles.items()}
    def large_enough(r, c):
        return .5 * room(m, r, c, view) * m.anchor[c] / dial(m, "BUILD") >= dial(m, "SMALLEST") * base[r]

    offers = {r: sorted(((expected_return(m, r, c, view), c) for c in known if large_enough(r, c)), reverse=True) for r in m.realms}

    def size(r, c, gain, money):
        budget = base[r] * (.06 + .30 * min(1, (gain - dial(m, "HURDLE")) / .5))
        return min(budget, money, .5 * room(m, r, c, view) * m.anchor[c] / dial(m, "BUILD"))

    # Richest nations choose first, so the order never depends on how the nations are listed.
    for r in sorted(m.realms, key=lambda r: (-base[r], r)):
        firm = r, "estates_firms"
        money = (max(0, m.cash[firm] - .65 * base[r]) * .5 + .10 * base[r]) * means.building(m, r, n)
        begun = 0
        for gain, c in offers[r]:
            if gain < dial(m, "HURDLE") or begun == 2 or len(under_way(m, r)) >= dial(m, "SITES"):
                break
            if any(o["commodity"] == c for o in under_way(m, r)):
                continue
            budget = size(r, c, gain, money)
            if budget < dial(m, "SMALLEST") * base[r]:
                continue
            order(m, r, c, n, budget)
            view[2][c] += budget * dial(m, "BUILD") / m.anchor[c]
            money -= budget
            begun += 1
        # Money that has nothing better to do at home looks abroad.
        spare = max(0, m.cash[firm] - 1.2 * base[r]) * .25
        busy = {o["commodity"] for o in under_way(m, r)}
        at_home = next((gain for gain, c in offers[r] if c not in busy), 0) if len(under_way(m, r)) < dial(m, "SITES") else 0
        if spare < dial(m, "SMALLEST") * base[r]:
            continue
        full = max(0, min(1, currency.reserve_cover(m, r) - 1.2)) if m.floating else 0
        wanted = max(dial(m, "HURDLE"), at_home + dial(m, "ABROAD") - dial(m, "RICH") * full)
        best = None
        for host in m.realms:
            if host == r or m.diplomacy.stance(r, host, n) in ("war", "hostile", "rival") or cool(m.diplomacy, r, host, n) or levers.shuns(m, r, host, n):
                continue
            if len(under_way(m, host)) >= dial(m, "SITES") + 2:
                continue  # foreign money can open two sites more than home money
            for gain, c in offers[host][:6]:
                worth = gain + .005 * m.diplomacy.score(r, host, n) + levers.welcome(m, host)
                if gain + levers.welcome(m, host) > wanted and large_enough(host, c) and (best is None or worth > best[0]) \
                        and not any(o["commodity"] == c for o in under_way(m, host)):
                    best = worth, host, c, gain
        if best:
            _, host, c, gain = best
            budget = size(host, c, gain + levers.welcome(m, host), spare * (m.rate[r] / m.rate[host] if m.floating else 1))
            if budget < dial(m, "SMALLEST") * base[host]:
                continue
            rate = m.rate[host] if m.floating else 1
            sent = m.transfer(month, "foreign_investment", firm, (host, "estates_firms"), budget * rate) / rate
            if sent > 0:
                order(m, host, c, n, sent, r)
                view[2][c] += sent * dial(m, "BUILD") / m.anchor[c]


def arsenals(m, r):
    """The only factories the treasury still builds: arsenals, while arms are dear."""
    return tuple(c for c in arms.goods(m) if m.prices.get((r, c), 0) > 1.2 * m.anchor.get(c, 1e9))


def installed(m, r, o, plant):
    """Called when a private factory opens."""
    m.capacity_built[r, o["commodity"]] += o["capacity_added"]
    if o.get("owner"):
        m.owners[o["owner"], r, plant["id"]] += o["capacity_added"]


def growth(m, commodity, existing, paid_for):
    """Investors get what they paid for, but one project can't make an industry leap."""
    world = sum(p["potential_output_tonnes_year"] for plants in m.plants.values() for p in plants if p["commodity"] == commodity)
    return min(paid_for, max(.35 * existing, .02 * world))


def pay_owners(m, month):
    for (owner, host, pid), tonnes in m.owners.items():
        plant = next((p for p in m.plants[host] if p["id"] == pid), None)
        if not plant or pid not in month.industry or tonnes <= 0:
            continue
        gain = margin(m, host, plant) * running_cost(m, host, plant)
        if gain <= 0 or m.diplomacy.stance(owner, host, m.current_month) == "war":
            continue
        share = min(1, tonnes / max(1e-9, plant["potential_output_tonnes_year"]))
        due = month.industry[pid][0] * share * gain * dial(m, "OWNER_SHARE") * (m.rate[host] if m.floating else 1)
        m.transfer(month, "foreign_profit", (host, "estates_firms"), (owner, "estates_firms"), due)


# ---- the month

def start_month(m, month, n):
    if means.active(m):
        means.start_month(m, n)
    if luxuries.active(m):
        luxuries.start_month(m, month, n)
    if on(m, "factories") and n > 1:
        steer_factories(m)
        count_inputs(m)
    if on(m, "wages"):
        steer_wages(m, n)
    if on(m, "investors") and n > 3 and n % 3 == 1:
        invest(m, month, n)
    if careful_growth.active(m):
        careful_growth.start_month(m, n)
    if crowding.active(m):
        crowding.start_month(m, n)


def close_month(m, month, n):
    m.last_need, m.last_short = Counter(), Counter()
    for (r, c), row in month.goods.items():
        m.last_need[r, c] = sum(row["needs"]) + m.working_inputs((r, c))
        m.last_short[r, c] = min(m.last_need[r, c], row["final_shortage"] + max(0, m.working_inputs((r, c)) - month.intermediate[r, c]))
    for r in m.realms:
        basket = {c: month.goods[r, c]["needs"][0] for c in m.commodities}
        normal = sum(q * m.anchor[c] for c, q in basket.items())
        if normal > 0:
            m.living_cost[r] += .2 * (sum(q * m.prices[r, c] for c, q in basket.items()) / normal - m.living_cost[r])
        if r in m.development.last_real_income:
            m.pay[r] = m.development.last_real_income[r][1]
            if n <= 12:
                m.normal_pay[r] = m.pay[r]
    if on(m, "investors"):
        pay_owners(m, month)
    if careful_growth.active(m):
        careful_growth.remember(m, month, n)
    if crowding.active(m):
        crowding.close_month(m, n)
    if real_uses.active(m):
        real_uses.close_month(m, month, n)


def yearly(m):
    """Size, running rate and profit of every line, with wages and what investors did this year."""
    lines = {}
    for r, plants in m.plants.items():
        for p in plants:
            row = line(m, r, p)
            lines.setdefault(p["commodity"], {}).setdefault(r, []).append(
                [round(p["potential_output_tonnes_year"]), round(row["run"], 3), round(margin(m, r, p), 3), p["id"]])
    out = {"lines": lines, "wage": {r: round(q, 3) for r, q in m.wage.items()}, "living_cost": {r: round(q, 3) for r, q in m.living_cost.items()},
           "pay": {r: round(m.pay[r] / m.normal_pay[r], 3) for r in m.pay if m.normal_pay.get(r)},
           "built": [[r, c, round(q)] for (r, c), q in m.capacity_built.items()], "closed": [[r, c, round(q)] for (r, c), q in m.capacity_closed.items()],
           "invested": [[a, b, round(q)] for (a, b), q in m.invested.items()]}
    if careful_growth.active(m):
        out["growth"] = careful_growth.yearly(m)
    if crowding.active(m):
        out["crowding"] = crowding.yearly(m)
    if real_uses.active(m):
        out["uses"] = real_uses.yearly(m)
    if pacts.active(m):
        out["tolls"] = pacts.yearly(m)
    if arms.active(m):
        out["armed_by"] = arms.yearly(m)
    if luxuries.active(m):
        out["fashions"] = luxuries.yearly(m)
    if banks.active(m):
        out["banks"] = banks.yearly(m)
    if insurance.active(m):
        out["insurance"] = insurance.yearly(m)
    if means.active(m):
        out["means"] = means.yearly(m)
    if m.war:
        out["war"] = war.yearly(m)
    if living.active(m):
        out["luck"] = living.yearly(m)
    if dynasties.active(m):
        out["dynasties"] = dynasties.yearly(m)
    if relations.active(m):
        out["relations"] = relations.yearly(m)
    if levers.active(m):
        out["levers"] = levers.yearly(m)
    if rulers.active(m):
        out["rulers"] = rulers.yearly(m)
    for table in (m.capacity_built, m.capacity_closed, m.invested):
        table.clear()
    return out
