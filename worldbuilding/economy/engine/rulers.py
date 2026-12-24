"""Living world, stage 4: rulers who choose. Switched on by the feature "rulers". Peacetime only.

Once a season each ruler looks at the nation and at its neighbors, and may pull one of the levers in levers.py:

  1. look      hunger, debt, a threat, an insult, a friend in trouble, something to sell. Each points to a few levers
  2. weigh     every option gets a worth. Around 1 is worth doing. Character, what this nation leans toward, and what it
               would cost all count. Doing nothing is always on the list and usually wins
  3. ministers strike out what would leave the nation short of food or fuel, cost too much trade, or lead to a default
  4. choose    the best option, with some luck. A ruler with little skill misjudges more

Then the ruler looks back at earlier acts. One whose reason is gone, or that hurts the nation for two seasons, is ended.
At most one major act a year and two small ones a season. Quarrels climb one step at a time.

The same world number always gives the same choices. "seat" in the scenario names nations left to a human.
Nothing here changes the economy directly: everything goes through levers.pull, levers.change and levers.stop.
"""
from collections import Counter
from types import SimpleNamespace

import levers

FEATURES = ("rulers",)
FIRST = 7               # month of the first decisions, once trade has started up
NOTHING = 1.0           # worth of leaving things alone
CARE = .05              # what each point of caution adds to that
NOISE, SKILLED = .10, .025    # how far a ruler misjudges an option, and more for each point of skill below 10
NOTICE = {"visit": .10, "treaty": .12, "preferred supplier": .10, "tariff": .35, "ban good": .35, "military budget": .15, "reserve": .15}   # chance that an option comes up in a season
NOTICED = .25           # the same for all others
URGENT = 1.7            # worth at which it always does
SMALL_ACTS, MAJOR_EVERY = 2, 12     # small acts in a season, and months between major ones
AGAIN = 24              # months before the same lever is used on the same nation again
LEANING, LATER = .25, .10     # what a nation's own habit adds, under the ruler of 1942 and under later ones
COST, COST_THREATENED = .05, .10    # most of its foreign earnings an act may cost, in peace and against an open enemy
NEEDS = .10             # share of its food and fuel bought from a nation that makes a quarrel with it too dangerous
LETHAL = .30            # share of another nation's food and fuel that a crown will not cut off
SOLD_ELSEWHERE = .5     # part of banned trade that is lost for good; the rest finds other buyers
SAFE = .80              # lending risk above which ministers allow no new spending
STAY = 12               # months a policy normally stays
STRIKES, PROUD = 2, 5   # bad seasons before a ruler gives up an act, and before a proud one does
SLIPPING = .96          # share of its usual place in world trade below which a season counts as bad
MOST_TREATIES = 4
QUARREL_STEP, HOT_STEP = 12, 6     # months between two steps in one quarrel, and for a hot-headed ruler
PEACEMAKING = .012      # chance in a season that two ordinary rulers settle a quarrel
MILDER, NEW_HAND, COMMON_FOE = .006, .03, .012     # added for each point of temper below 5.5, for a new ruler on either side, and for a shared enemy
INCIDENT = .35          # anger over a fresh border or naval incident
REST = 36               # months of quiet after a quarrel before a ruler starts it again without a new insult
SETTLED = 36            # months before the same two crowns can settle again
TAX_STEP, MOST_TAX = .01, .04

MAJOR = {"ban good", "trade ban", "levy", "sell lands", "refuse debts", "seize works", "direction", "close strait", "cancel transit", "freeze money", "refuse insurance", "producers", "charter"}
AGAINST = {"tariff", "ban good", "trade ban", "refuse insurance", "refuse loans", "freeze money", "close strait", "cancel transit"}    # quarrels, when aimed at one nation
SPENDS = {"build", "schools", "health", "housing", "support", "food subsidy", "send food", "rescue loan", "reserve", "give arms"}
ESSENTIAL = levers.GROUPS["food"] + levers.GROUPS["fuel"]

# What each nation leans toward, from the approved list in the plan. "nothing" is a habit too.
LEANS = {
    "Suravena": "visit, treaty, rescue loan, interest rate", "Naviraya": "military budget, give arms", "Mazheran": "nothing", "Vardburg": "treaty, visit, schools",
    "Dunseol": "charter, nothing", "Oravento": "nothing, direction, build", "Seyakara": "build, schools", "Doramet": "send food, food subsidy, health",
    "Merekhet": "build, direction, schools", "Farvik": "reserve, taxes", "Zhaoren": "military budget, housing", "Ner": "build, military budget, tariff",
    "Orunaka": "treaty, visit", "Tamaruq": "schools, housing, build", "Koralen": "charter, tariff", "Varmeya": "schools, visit", "Nurakai": "build, military budget",
    "Navarisse": "rescue loan, treaty, visit", "Indravai": "treaty, visit, housing", "Walim": "visit, military budget", "Talumara": "build, treaty", "Aruhanga": "charter, reserve",
    "Chavaran": "toll", "Isandlmarke": "military budget, schools", "Veyland": "build, treaty", "Omarvik": "treaty, visit", "Taluyr": "military budget",
    "Samarvan": "treaty, visit, rescue loan", "Yaxara": "tariff, housing", "Savarene": "military budget, tariff", "Daranow": "build", "Maravia": "tariff, refuse loans, ban good, military budget",
    "Aravela": "military budget, reserve", "Rakhthai": "visit, treaty", "Tharawa": "tariff, ban good", "Vairao": "send food, health", "Walaroa": "export tax, charter", "Nalaru": "housing"}


def dial(m, name):
    return m.config.get("modern_settings", {}).get("rulers_" + name, globals()[name])


def active(m):
    return "rulers" in m.config.get("warfighting_features", ())


def open_rulers(m):
    for need in ("levers", "dynasties"):
        if need not in m.config.get("warfighting_features", ()):
            raise ValueError(f"Rulers who choose need the feature '{need}'")
    m.first_rulers = {r: ruler(m, r) for r in m.realms}
    m.leans = {r: {x.strip() for x in LEANS.get(row["name"], "").split(",")} for r, row in m.realms.items()}
    m.reign = {r: (ruler(m, r), -999) for r in m.realms}      # who rules, and since which month
    m.last_major = Counter({r: -999 for r in m.realms})
    m.last_quarrel = {}         # (nation, other) -> month of its last step against the other
    m.settled = {}              # pair -> month of its last settlement
    m.seat = {levers.nation(m, x) for x in m.config.get("seat", ())}
    m.order_of_court = {r: i % 3 for i, r in enumerate(sorted(m.realms))}      # a third of the courts meet each month
    m.choices, m.held_back = Counter(), Counter()        # for the yearly report


def ruler(m, r):
    import dynasties
    return dynasties.governs(m, r)["id"]


# ---- 1. look

def survey(m):
    """Who buys what from whom, once a month for all courts."""
    v = SimpleNamespace(sold=Counter(), made=Counter(), exports=Counter(), imports=Counter(), world=Counter(), bought=Counter(), vital=Counter())
    for (buyer, c, seller), q in m.recent_suppliers.items():
        value = q * m.anchor[c]
        v.sold[seller, buyer] += value
        v.made[seller, c] += value
        v.exports[seller] += value
        v.imports[buyer] += value
        v.world[c] += value
        v.bought[buyer, c] += value
        if c in ESSENTIAL:
            v.vital[buyer, seller] += value
    use = {r: sum(levers.use_of(m, r, c) * m.anchor[c] for c in ESSENTIAL if c in m.anchor) for r in m.realms}
    # What was bought lately counts for about three months of trade.
    v.vital = Counter({(b, s): q / max(1, 3.3 * use[b]) for (b, s), q in v.vital.items()})
    v.all = sum(v.exports.values())
    prices = {}
    for (r, c), p in m.prices.items():
        prices.setdefault(c, []).append(p * m.rate[r] / m.anchor[c])
    v.price = {c: sorted(x)[len(x) // 2] for c, x in prices.items()}       # the middle nation's price against 1942
    v.building = Counter(o["commodity"] for rows in m.development.projects.values() for o in rows if o["id"].startswith("L") and o["remaining"] > 0 and o.get("state") != "cancelled")
    return v


def look(m, r, v, n):
    import banks
    import currency
    import dynasties
    s = SimpleNamespace(r=r, n=n, v=v, **dynasties.traits(m, r))
    s.lean = m.leans[r]
    s.lean_worth = dial(m, "LEANING") if ruler(m, r) == m.first_rulers[r] else dial(m, "LATER")
    s.hunger = m.development.last.get(r, {}).get("food_gap", 0)
    s.months = m.cash[r, "crown"] / max(1, m.development.revenue[r])
    s.risk, s.cover = banks.risk(m, r, n), currency.reserve_cover(m, r)
    s.need = clip((.34 - s.months) / .15, 0, 1) + clip((s.risk - .45) / .3, 0, 1.5)      # how badly the crown wants money
    s.people, s.houses = m.support[r]["people"], m.support[r]["houses"]
    s.score = {q: m.diplomacy.score(r, q, n) for q in m.realms if q != r}
    s.stance = {q: m.diplomacy.stance(r, q, n) for q in s.score}
    s.share = {q: (v.sold[r, q] + v.sold[q, r]) / max(1, v.exports[r] + v.imports[r]) for q in s.score}
    s.mine = [a for a in m.acts if a["realm"] == r and not a["done"]]
    s.foes = [q for q, x in s.stance.items() if x in ("rival", "hostile")]
    s.threat = threat(m, s)
    s.anger = {q: anger(m, s, q) for q in s.score}
    return s


def clip(q, low, high):
    return max(low, min(high, q))


def threat(m, s):
    """The strongest enemy within reach, against the nation's own arms. 1 is an equal."""
    import war
    near = [q for q in s.foes if q in m.network.neighbors.get(s.r, ()) or s.stance[q] == "hostile"]
    return min(2, max((war.strength(m, q) for q in near), default=0) / max(1e-9, war.strength(m, s.r)))


def insults(m, r, q, n):
    """What the other crown did to this one lately and that is still in force or fresh."""
    return [a for a in m.acts if a["realm"] == q and a["target"] == r and a["lever"] in AGAINST and (a["lever"] != "tariff" or a["size"] > 0) and (not a["done"] or n - a["began"] < 12)]


def anger(m, s, q):
    """How much this ruler wants to act against another nation."""
    done = insults(m, s.r, q, s.n)
    answered = [a for a in s.mine if a["target"] == q and a["lever"] in AGAINST]
    patience = 4 - .3 * max(0, s.temper - 7)        # the hot-headed feel a grudge sooner
    old = .10 * max(0, -s.score[q] - patience) + .08 * (s.stance[q] == "hostile")
    fresh = .40 * max(0, len(done) - len(answered))     # an insult that has been answered in kind is settled
    if incident(m, s.r, q, s.n) and not answered:
        fresh += dial(m, "INCIDENT")
    if s.score[q] > 3:      # friends talk first
        fresh *= .4
    return (old + fresh) * (.45 + .1 * s.temper)


def incident(m, r, q, n):
    return any(act[0] == "incident" and n - act[2] <= 9 for act in m.memory.get(tuple(sorted((r, q))), ()))


# ---- 2. what could be done

def options(m, s):
    """Every lever that some reason points to: (lever, target, good, size, worth, why)."""
    for part in (hunger, treasury, building, courts, selling, quarrels):
        yield from part(m, s)


def like(trait, weight=.05):
    return weight * (trait - 5.5)


def in_force(s, lever, target=None):
    return next((a for a in s.mine if a["lever"] == lever and target in (None, a["target"])), None)


def hunger(m, s):
    r, g = s.r, s.hunger
    if g > .01:
        why = "its people are short of food"
        yield "food subsidy", None, None, .10, min(2.2, .8 + 25 * g) + like(s.honor), why
        for c in ("farm", "irrigation"):
            yield "build", None, c, .5, min(1.8, .8 + 10 * g), why
        if g > .04:
            yield "ration", None, "food", .06, min(1.9, .6 + 12 * g), why
    fuel = fuel_missing(m, r)
    if fuel > .03:
        yield "ration", None, "fuel", .08, min(1.9, .7 + 8 * fuel), "it is short of fuel"
    if not in_force(s, "reserve") and s.need < .5:
        for c in ("wheat", "rice", "oil", "refined"):
            use = levers.use_of(m, r, c) * m.anchor.get(c, 0)
            foreign = s.v.bought[r, c] / max(1, 3.3 * use)
            if use and foreign > .4:
                yield "reserve", None, c, 2, .62 + .2 * min(1, foreign) + like(s.caution, .06), "it depends on others for it"


def fuel_missing(m, r):
    """Share of all fuel, by value, that was missing last month. A little gas missing in one trade is no emergency."""
    total = lambda table: sum(getattr(m, table, {}).get((r, c), 0) * m.anchor.get(c, 0) for c in levers.GROUPS["fuel"])
    return total("last_short") / max(1, total("last_need"))


def treasury(m, s):
    r, need = s.r, s.need
    taxes = in_force(s, "taxes")
    now = taxes["size"] if taxes else 0
    calm = .04 * max(0, 56 - s.people)
    if need > .3 and now < dial(m, "MOST_TAX"):
        yield "taxes", None, None, now + dial(m, "TAX_STEP"), .55 + .45 * need - calm, "the treasury is short"
    elif s.people < 54 and need < .5 and now > -.03:
        yield "taxes", None, None, now - dial(m, "TAX_STEP"), .75 + .08 * (54 - s.people), "its people are restless"
    if need > .8:
        why = "the treasury is nearly empty" if s.months < .28 else "its debts are heavy"
        yield "levy", None, None, .08, .35 + .4 * need + like(s.temper) - .02 * max(0, 60 - s.houses), why
        yield "sell lands", None, None, .5, .25 + .4 * need - like(s.ambition), why
        yield "borrow at home", None, None, 1, .5 + .35 * need, why
        if s.threat < .8:
            yield "military budget", None, None, -.15, .4 + .4 * need - like(s.ambition, .07), why
    if s.risk > 1.05 and s.honor <= 4:
        yield "refuse debts", None, None, 1, .5 + .6 * (s.risk - 1) + like(9 - s.honor, .10), "it cannot see how to pay them"
    if s.cover < .6 and not in_force(s, "interest rate"):
        yield "interest rate", None, None, .01, .7 + .7 * (.6 - s.cover) + like(s.skill), "its foreign money is running out"


def building(m, s):
    """Schools, homes and works. Works only where goods really are short and dear, so that nobody overbuilds."""
    if s.need > .5 or s.hunger > .03:
        return
    r, d = s.r, m.development.data[s.r]
    for lever, trait in (("schools", s.skill), ("health", s.honor), ("housing", s.honor)):
        level = d.get(levers.ALIKE[lever], .7)
        yield lever, None, None, .4, .72 + .5 * (.65 - level) + like(trait, .03) - .3 * s.need, "too few have them" if level < .55 else "it wants a stronger nation"
    from development import POLICY_SECTORS
    from modern_world import goods_names
    direction = m.config.get("industrial_policy", {}).get(r, "self_sufficiency")
    favored = set(goods_names(m, POLICY_SECTORS.get(direction, set())))
    best = None
    for c in {p["commodity"] for p in m.plants[r]}:
        dear = m.prices[r, c] * m.rate[r] / m.anchor[c] - 1
        gap = m.development.last.get(r, {}).get("gaps", {}).get(c, 0)
        if dear > .15 and s.v.price.get(c, 1) > .85 and s.v.building[c] < 2:      # dear here, not in glut everywhere, and not what every crown builds
            q = .55 + .5 * clip(dear, 0, .6) + min(.3, 2 * gap) + like(s.ambition) + .1 * (c in favored)
            best = max(best or (0, ""), (q, c))
    if best:
        yield "build", None, best[1], .75, best[0], "it is dear and hard to get at home"
    if s.ambition >= 6 and "naval" == direction and m.procurement.yards[r]:
        yield "build", None, "yard_expansion", 1, .55 + like(s.ambition, .07), "it wants a stronger fleet"
    if not in_force(s, "charter"):
        young = [(s.v.bought[r, c], c) for c in {p["commodity"] for p in m.plants[r]} if s.v.bought[r, c] > 2 * s.v.made[r, c] and s.v.bought[r, c] > .01 * s.v.imports[r]]
        if young:
            yield "charter", None, max(young)[1], .05, .55 + like(s.ambition, .04) - like(s.trade, .05), "it buys too much of it abroad"
    if m.realms[r].get("development_index", .5) < .5 and s.trade >= 5 and not in_force(s, "invite investors"):
        yield "invite investors", None, None, .02, .68 + like(s.trade), "it lacks money to build"
    if s.n - m.reign[r][1] < 24 or "direction" in s.lean and s.n > 24:      # the ruler of 1942 has chosen already
        wish = {"naval": like(s.ambition) + like(s.temper) if m.network.port_ids[r] else -9, "continental": like(s.temper) + .1 * min(1, s.threat), "commerce": like(s.trade, .08) if m.network.port_ids[r] else -9,
                "technology": like(s.skill, .06), "heavy_industry": like(s.ambition, .06), "agriculture": 8 * s.hunger + like(s.honor, .03) - .05}
        aim = max(sorted(wish), key=wish.get)
        if aim != direction:
            yield "direction", None, aim, 1, .55 + wish[aim] + like(s.ambition), "the ruler has plans"


def courts(m, s):
    """Friends, partners and those who might become one."""
    r, v = s.r, s.v
    treaties = Counter(q for a in m.acts if a["lever"] == "treaty" and not a["done"] for q in (a["realm"], a["target"]))
    import banks
    import dynasties
    import war
    for q, score in s.score.items():
        share, near = s.share[q], q in m.network.neighbors.get(r, ())
        if share > .05 or near or s.stance[q] == "rival":
            if s.stance[q] in ("rival", "hostile"):
                worth = .55 + like(s.trade, .04) - like(s.temper, .07) + like(s.skill, .03) - .05 * max(0, -score - 5) - s.anger[q]
                why = "it wants a calmer quarrel"
            else:
                worth = .62 + like(s.trade, .04) + min(.3, 2 * share) - .04 * max(0, score - 3)
                why = "they trade much" if share > .03 else "they are neighbors"
            yield "visit", q, None, 1, worth, why
        if score >= 3 and share > .04 and max(treaties[r], treaties[q]) < dial(m, "MOST_TREATIES") and s.stance[q] not in ("rival", "hostile", "war"):
            other = dynasties.traits(m, q)
            if like(other["trade"], .07) + .05 * score > -.05 and s.share[q] > 0:
                yield "treaty", q, None, .3, .55 + like(s.trade, .07) + min(.4, 2.5 * share) + .02 * score, "they are good customers"
        if score >= 6 and share > .05 and not in_force(s, "preferred supplier"):
            yield "preferred supplier", q, None, .06, .5 + .04 * score, "they are close friends"
        gap = m.development.last.get(q, {}).get("food_gap", 0)
        if gap > .02 and s.hunger < .005 and score > -3 and s.need < .5:
            yield "send food", q, None, .05, .35 + like(s.honor, .09) + min(.7, 8 * gap) + .05 * score, "its people are hungry"
        if score >= 3 and s.cover > 1.2 and s.need < .4 and banks.risk(m, q, s.n) > .75:
            yield "rescue loan", q, None, 1, .4 + .07 * score + like(s.honor) + like(s.trade, .03), "its friend is in trouble"
        if score >= 5 and s.need < .3:
            shared = [x for x in s.score if x != q and s.score[x] < -3 and m.diplomacy.score(q, x, s.n) < -3]
            if shared:
                yield "give arms", q, "small_arms", .10, .5 + like(s.ambition) + .03 * score, "they share an enemy"
        if score >= 4 and not m.network.port_ids[q] and m.network.port_ids[r] and near and r not in m.pacts.get(q, {}):
            yield "offer transit", q, None, 1, .6 + .05 * score, "its friend has no ports"
    if not in_force(s, "military budget"):
        if s.threat > .8:
            yield "military budget", None, None, .15, .5 + .3 * s.threat + like(s.ambition) + like(s.caution, .03) - .3 * s.need, "an enemy is strong"
        elif s.ambition >= 7 and s.need < .3:
            yield "military budget", None, None, .10, .55 + like(s.ambition, .07), "the ruler wants to be respected"


def selling(m, s):
    """Money from what others need: rare goods and narrow waters."""
    r, v = s.r, s.v
    strong = [(v.made[r, c] / v.world[c], c) for c in v.world if v.world[c] > .002 * v.all and v.made[r, c] > .25 * v.world[c] and v.made[r, c] > .04 * v.exports[r] and c not in levers.FOODS]
    for part, c in strong:
        if not in_force(s, "export tax"):
            yield "export tax", None, c, .05, .42 + .35 * s.need + .5 * (part - .25) - like(s.trade, .06), "others need it"
        for q in sorted(s.score):
            if s.score[q] >= 2 and v.made[q, c] > .20 * v.world[c]:
                yield "producers", q, c, .88, .45 + .5 * (part - .25) - like(s.trade, .06) + like(s.ambition, .04), "together they sell most of it"
    for g, near in m.shores.items():
        if r not in near:
            continue
        old = next((a for a in s.mine if a["lever"] == "toll" and a["good"] == g), None)
        if old is None:
            yield "toll", None, g, .15, .52 + .25 * s.need - like(s.trade, .07) + like(s.ambition, .03), "every ship must pass"
        elif s.n - old["began"] >= 12 and s.n - old.get("raised", old["began"]) >= 12 and not old.get("strikes") and old["size"] < 1:
            yield "toll", None, g, old["size"] + .15, .50 + .25 * s.need - like(s.trade, .07) + like(s.ambition), "the first toll did no harm"


def quarrels(m, s):
    """One step at a time: a tariff, then a ban on something, then money and passage, and last an end to all trade."""
    r = s.r
    for q, heat in s.anger.items():
        if heat < .30:
            continue
        base = .50 + min(.9, heat) - like(s.caution, .05)
        why = answer(m, s, q)
        used = {a["lever"] for a in s.mine if a["target"] == q and a["lever"] in AGAINST}
        theirs, last = insults(m, r, q, s.n), m.last_quarrel.get((r, q), -999)
        if s.n - last < (dial(m, "HOT_STEP") if s.temper >= 8 else dial(m, "QUARREL_STEP")):
            continue
        if len(used) > len(theirs) and not (s.temper >= 8 and s.stance[q] == "hostile" and len(used) == len(theirs) + 1):
            continue        # it is the other's turn
        if not theirs and not used and (s.n - last < dial(m, "REST") or any(a["lever"] in AGAINST and a["target"] and a.get("began_it") for a in s.mine)):
            continue        # one quarrel at a time is enough to start
        bold = .06 * max(0, s.temper - 7)       # hot-headed rulers skip steps now and then
        if "tariff" not in used:
            yield "tariff", q, None, .10, base + .05, why
        if used or bold:
            step = -.10 if used else -.25 + bold
            c = weapon(m, s, q)
            if c and "ban good" not in used:
                yield "ban good", q, c, 1, base + step, why
            if "refuse loans" not in used and s.stance[q] in ("rival", "hostile"):
                yield "refuse loans", q, None, 1, base + step - .05, why
        if len(used) >= 2:
            if r in getattr(m, "insurers", {}) and s.honor < 9:
                yield "refuse insurance", q, None, 1, base - .15, why
            if r in m.centers and m.deposits[q, r] > 1000:
                yield "freeze money", q, None, 1, base - .30 - like(s.honor), why
            if s.stance[q] == "hostile":
                for g, near in m.shores.items():
                    if r in near and any(x == g and q in (a, b) for (x, a, b), t in m.passing.items() if t >= 1):
                        yield "close strait", q, g, 1, base - .25, why
                if any(r in (host, *via) for host, via in m.pacts.get(q, {}).items()):
                    yield "cancel transit", q, None, 1, base - .20, why
                yield "trade ban", q, None, 1, base - .25, why
                if s.temper >= 7:
                    yield "seize works", q, None, 1, base - .30 - like(s.honor), why


def answer(m, s, q):
    done = insults(m, s.r, q, s.n)
    if not done:
        return "after an incident" if incident(m, s.r, q, s.n) else "an old quarrel"
    return {"tariff": "to answer its tariff", "trade ban": "to answer its trade ban", "ban good": "to answer its ban", "close strait": "to answer the closing of a strait",
            "refuse loans": "to answer its refusal of loans", "refuse insurance": "to answer its refusal of insurance", "freeze money": "to get back at it for frozen money"}.get(done[-1]["lever"], "to answer an insult")


def weapon(m, s, q):
    """The good whose loss would hurt the other nation most for what it costs. Arms if there is nothing better."""
    best = 0, "arms"
    for (buyer, c, seller), t in m.recent_suppliers.items():
        if buyer == q and seller == s.r and c not in levers.FOODS:
            value = t * m.anchor[c]
            hurt = value / max(1, s.v.bought[q, c]) * min(1, s.v.bought[q, c] / max(1, .03 * s.v.imports[q]))
            gain = hurt - 8 * value / max(1, s.v.exports[s.r])
            best = max(best, (gain, c))
    return best[1]


# ---- 3. the ministers

def ministers(m, s, o, misjudged=1):
    """Why the ministers refuse it, or None."""
    lever, q, c, size = o[:4]
    v, r = s.v, s.r
    if lever in AGAINST and q:
        # The rule on food and fuel has no exceptions and is never misjudged.
        if v.vital[r, q] > dial(m, "NEEDS"):
            return "food or fuel comes from there"
        goods = levers.goods_of(m, c) if lever == "ban good" else None
        if lever in ("trade ban", "close strait") or goods and goods & set(ESSENTIAL):
            if v.vital[q, r] > dial(m, "LETHAL"):
                return "it would starve them"
            if m.development.last.get(q, {}).get("food_gap", 0) > .01 and (goods is None or goods & set(levers.FOODS)):
                return "their people are already hungry"
        most = dial(m, "COST_THREATENED") if s.stance[q] == "hostile" else dial(m, "COST")
        if cost(m, s, o) * misjudged > most:
            return "it would cost too much trade"
        if lever == "trade ban" and in_force(s, "trade ban"):
            return "one trade ban is enough"
    if lever == "tariff" and not q and cost(m, s, o) * misjudged > dial(m, "COST"):
        return "it would cost too much trade"
    if lever in SPENDS:
        if s.risk * misjudged > dial(m, "SAFE"):
            return "it could lead to a default"
        if lever in ("build", "schools", "health", "housing") and works_under_way(m, r) >= 1:
            return "the treasury can pay for one work at a time"
        if lever in ("send food", "food subsidy") and s.months < .22:
            return "there is no money for it"
    if lever == "taxes" and size > 0 and s.people < 45 or lever == "ration" and s.people < 40:
        return "the people would not bear it"
    if lever == "levy" and s.houses < 40:
        return "the great houses would not bear it"
    if lever == "export tax" and v.made[r, c] > .5 * v.exports[r]:
        return "the nation lives by it"


def works_under_way(m, r):
    return sum(o["remaining"] > 0 and o.get("state") != "cancelled" and o["id"].startswith("L") for o in m.development.projects[r])


def cost(m, s, o):
    """Share of the nation's foreign earnings an act would lose it."""
    lever, q, c = o[:3]
    v, r = s.v, s.r
    whole = max(1, v.exports[r])
    if lever == "ban good":
        return dial(m, "SOLD_ELSEWHERE") * sum(m.recent_suppliers.get((q, x, r), 0) * m.anchor[x] for x in levers.goods_of(m, c)) / whole
    if lever == "trade ban":
        return dial(m, "SOLD_ELSEWHERE") * (v.sold[r, q] + .5 * v.sold[q, r]) / whole
    # Lesser quarrels risk an answer.
    return .25 * dial(m, "SOLD_ELSEWHERE") * v.sold[r, q] / whole


# ---- 4. choose

def decide(m, r, v, n):
    import living
    chance = living.luck(m, "rule-" + r, n)
    who = ruler(m, r)
    if m.reign[r][0] != who:
        m.reign[r] = who, n
    s = look(m, r, v, n)
    review(m, s)
    make_up(m, s)
    blur = dial(m, "NOISE") + dial(m, "SKILLED") * (10 - s.skill)
    nothing = dial(m, "NOTHING") + dial(m, "CARE") * (s.caution - 5.5) + s.lean_worth * ("nothing" in s.lean)
    ranked = []
    for o in sorted(options(m, s), key=lambda o: tuple(map(str, o[:4]))):
        notice, error, guess = chance.random(), chance.gauss(0, blur), 2.718281828 ** chance.gauss(0, .06 * (10 - s.skill))
        worth = o[4] + s.lean_worth * (o[0] in s.lean)
        if worth < dial(m, "URGENT") and notice > dial(m, "NOTICE").get(o[0], dial(m, "NOTICED")) or worth + error <= nothing:
            continue
        reason = ministers(m, s, o, guess)
        if reason:
            m.held_back[reason] += 1
            continue
        ranked.append((worth + error, o))
    small = 0
    for _, o in sorted(ranked, key=lambda x: (-x[0], tuple(map(str, x[1][:4])))):
        lever, q, c, size, _, why = o
        if lever in MAJOR and n - m.last_major[r] < dial(m, "MAJOR_EVERY") or lever not in MAJOR and small >= dial(m, "SMALL_ACTS"):
            continue
        if lever in SPENDS and s.need >= .8 and s.hunger < .02:
            continue
        if act_on(m, r, lever, q, c, size, why, n):
            m.choices[r, lever] += 1
            if lever in MAJOR:
                m.last_major[r] = n
                break           # a major act is enough for one season
            small += 1


def act_on(m, r, lever, target, good, size, why, n):
    old = next((a for a in m.acts if a["realm"] == r and not a["done"] and a["lever"] == lever and lever in ("taxes", "toll") and a["good"] == good), None)
    if old:
        if n - old.get("raised", old["began"]) < 6:
            return False
        levers.change(m, old, size, why)
        old["raised"] = n
        return True
    if any(a["realm"] == r and a["lever"] == lever and a["target"] == target and (a["good"] == good or lever != "build") and n - a["began"] < dial(m, "AGAIN") for a in m.acts):
        return False
    act = levers.pull(m, r, lever, target, good, size)
    if "refused" in act:
        m.lever_news.pop()
        m.held_back["not possible"] += 1
        return False
    act.update(chosen=True, why=why, usual=standing(m, act))
    if lever in AGAINST and target:
        m.last_quarrel[r, target] = n
        act["began_it"] = not insults(m, r, target, n)
    m.lever_news[-1]["why"] = why
    return True


# ---- looking back

def standing(m, act):
    """What an act is judged by later: the nation's place in world trade, or the traffic or sales it draws on."""
    r = act["realm"]
    if act["lever"] == "toll":
        return sum(levers.payers(m, act).values())
    if act["lever"] == "export tax":
        return m.usual_exports[r, act["good"]]
    return m.campaign.earnings_history[r] / max(1, sum(m.campaign.earnings_history.values()))


def review(m, s):
    """End what has lost its reason, and what has hurt the nation for two seasons."""
    for a in [a for a in s.mine if a.get("chosen")]:
        lever, q, age = a["lever"], a["target"], s.n - a["began"]
        proud = lever in AGAINST and q and (s.temper >= 8 or s.stance[q] == "hostile")
        if lever in AGAINST or lever in ("toll", "export tax", "producers"):
            line = .8 if lever in ("toll", "export tax") else dial(m, "SLIPPING")
            a["strikes"] = a.get("strikes", 0) + 1 if standing(m, a) < line * a["usual"] else 0
            if a["strikes"] >= dial(m, "PROUD" if proud else "STRIKES"):
                end(m, s, a, "it hurt the nation more than it helped")
                continue
        if lever == "taxes":
            if a["size"] > 0 and s.need < .1 and s.n - a.get("raised", a["began"]) >= dial(m, "STAY"):
                if a["size"] <= dial(m, "TAX_STEP") + 1e-9:
                    end(m, s, a, "the treasury has recovered")
                else:
                    levers.change(m, a, a["size"] - dial(m, "TAX_STEP"), "the treasury has recovered")
                    a["raised"] = s.n
        elif lever in ("food subsidy", "ration"):
            if age >= 6 and s.hunger < .003 and (lever == "food subsidy" or a["good"] == "food"):
                end(m, s, a, "the shortage is over")
        elif lever in AGAINST and q and age >= dial(m, "STAY"):
            if s.score[q] > -2.5 and not insults(m, s.r, q, s.n):
                end(m, s, a, "the quarrel has cooled")
        elif lever == "military budget" and age >= dial(m, "STAY"):
            if a["size"] < 0 and s.threat > 1 or a["size"] > 0 and s.need > .8:
                end(m, s, a, "an enemy is strong" if a["size"] < 0 else "the treasury is short")
        elif lever == "interest rate" and age >= 6 and s.cover > 1:
            end(m, s, a, "its foreign money has recovered")
        elif lever in ("support", "reserve") and s.need > 1:
            end(m, s, a, "the treasury is short")
    s.mine = [a for a in s.mine if not a["done"]]


def make_up(m, s):
    """Now and then two rulers settle a quarrel: mild ones, new ones, and those with a common enemy. Everything done to each other ends."""
    import dynasties
    import living
    r, n = s.r, s.n
    for q in sorted(s.score):
        if q in m.seat or s.stance[q] == "war" or n - m.settled.get(frozenset((r, q)), -999) < dial(m, "SETTLED"):
            continue
        acts = [a for a in m.acts if not a["done"] and a["lever"] in AGAINST and a.get("chosen") and {a["realm"], a["target"]} == {r, q}]
        if not acts and s.stance[q] not in ("rival", "hostile"):
            continue
        temper = (s.temper + dynasties.traits(m, q)["temper"]) / 2
        fresh = min(n - m.reign[r][1], n - m.reign[q][1]) < 24
        common = any(s.score[x] < -5 and m.diplomacy.score(q, x, n) < -5 for x in s.score if x != q)
        odds = dial(m, "PEACEMAKING") + dial(m, "MILDER") * (5.5 - temper) + dial(m, "NEW_HAND") * fresh + dial(m, "COMMON_FOE") * common
        if living.luck(m, f"peace-{r}-{q}", n).random() >= odds:
            continue
        news = len(m.lever_news)
        for a in acts:
            levers.stop(m, a, n)
        del m.lever_news[news:]         # told once, as a settlement
        levers.remember(m, r, q, "settlement")
        m.last_quarrel[r, q] = m.last_quarrel[q, r] = m.settled[frozenset((r, q))] = n
        m.choices[r, "settlement"] += 1
        levers.tell(m, n, "settlement", r, f"{levers.name(m, r)} and {levers.name(m, q)} settle their quarrel", target=q,
                    why="a new ruler wants a fresh start" if fresh else "they share an enemy" if common else "both are tired of it")
    s.mine = [a for a in s.mine if not a["done"]]
    s.anger = {q: anger(m, s, q) for q in s.score}


def end(m, s, a, why):
    count = len(m.lever_news)
    levers.stop(m, a, s.n)
    if len(m.lever_news) > count:
        m.lever_news[-1]["why"] = why
    m.choices[s.r, "ends an act"] += 1


def start_month(m, n):
    if not active(m) or n < dial(m, "FIRST"):
        return
    courts_now = [r for r in sorted(m.realms) if m.order_of_court[r] == n % 3 and r not in m.seat and m.level[r] == "peace"]
    v = survey(m)
    for r in courts_now:
        decide(m, r, v, n)


def yearly(m):
    out = {"choices": {f"{r}|{lever}": q for (r, lever), q in m.choices.items()}, "held_back": dict(m.held_back)}
    m.choices.clear()
    m.held_back.clear()
    return out
