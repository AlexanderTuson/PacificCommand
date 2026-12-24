"""Living world, stage 1: luck. Switched on by the feature "luck".

  world_number   the same number always gives the same history. A new number gives a new one (default 1942)
  luck_level     "off", "calm", "normal" or "wild"

Harvests swing with the weather. Crops fail or do unusually well, works have accidents and strikes or unusually good
runs, ores are found and mines give out, seas are rough or quiet, and now and then an epidemic keeps people at home.
Good and bad events come equally often and are about equally large, so luck does not push the world up or down.
No event may take more than a small part of what a nation lives on.

The number of draws never depends on the state of the world, so two runs with one number meet the same weather.
"""
from random import Random

from warfighting_reform import on

LEVEL = {"off": 0, "calm": .5, "normal": 1, "wild": 1.7}
OPENING = .02                # usual difference in a nation's output of one good at the start
REGION, NATION, CROP = .05, .04, .05     # usual swing of a harvest shared by a region, by a nation, and for one crop alone
MILD = {"fish": .5, "livestock": .4, "rubber": .5}
WORST_WEATHER = .22          # most that weather alone adds or takes
FADE = .88                   # how much of this month's weather lasts into the next
YEARLY = {"crop": 5, "country": 2, "works": 8, "ore": .7, "epidemic": .35, "court": 3}   # events a year in the world: for all but epidemics half are good and half bad
CROP_SIZE, CROP_MONTHS = (.20, .40), (8, 12)
COUNTRY_SIZE, COUNTRY_MONTHS = (.10, .25), (6, 9)
WORKS_SIZE, WORKS_MONTHS = (.20, .50), (2, 6)
ORE_SIZE, ORE_MONTHS = (.20, .45), (24, 60)
NEW_ORE = .50                # share of finds made in a nation that did not have the ore
NEW_SHARE, NEW_WORTH = .05, .05   # size of a new field: most of world output, and most against the nation's monthly services
ILL_SIZE, ILL_MONTHS = (.04, .10), (2, 4)
RISK = .06                   # most that one event may take, as a share of everything the nation makes and mines
STORMS = .45                 # how much storm seasons differ
CROPS = {"wheat", "rice", "fruit", "cotton", "sugar", "tea", "coffee", "cocoa", "olives", "wine", "tobacco", "silk", "wool", "rubber", "fish", "livestock",
         "cardamom", "chili", "cinnamon", "cloves", "pepper", "saffron", "spices", "star_anise", "truffles", "vanilla"}
NOT_ORES = CROPS | {"timber", "hardwood", "gas", "food"}


def size(m):
    return LEVEL[m.config.get("luck_level", "normal")]


def active(m):
    return on(m, "luck") and size(m) > 0


def number(m):
    return m.config.get("world_number", 1942)


def luck(m, topic, n):
    return Random(f"{number(m)}-{topic}-{n}")


def open_luck(m):
    if m.config.get("luck_level", "normal") not in LEVEL:
        raise ValueError(f"Unknown luck level: {m.config['luck_level']}")
    m.config.setdefault("fashion_seed", number(m))
    chance = luck(m, "opening", 0)
    m.weather, m.lasting, m.luck_raw, m.luck_works, m.hands = {}, {}, {}, {}, {}
    m.happening, m.luck_news, m.storms = [], [], 1.
    m.opening_luck = {(r, c): 1 + max(-.05, min(.05, chance.gauss(0, OPENING * size(m)))) for r in sorted(m.realms) for c in m.commodities}


# ---- what the rest of the engine asks for

def raw(m, r, c):
    return m.luck_raw.get((r, c), 1) if hasattr(m, "luck_raw") else 1


def works(m, r, c):
    return m.luck_works.get((r, c), 1) if hasattr(m, "luck_works") else 1


def sea(m):
    """Losses at sea this year against a normal year."""
    return getattr(m, "storms", 1)


def sickness(m, r):
    return 1 + 8 * (1 - m.hands.get(r, 1)) if hasattr(m, "hands") else 1


# ---- the month

def region(r):
    return r[:2]


def output(m, r):
    """What a nation makes and mines in a month, by good, at 1942 prices."""
    rows = {}
    for (q, c), sites in m.development.base_raw.items():
        if q == r:
            rows["raw", c] = sum(x for x, _ in sites) * m.anchor[c] * m.lasting.get((r, c), 1)
    for p in m.plants[r]:
        key = "works", p["commodity"]
        rows[key] = rows.get(key, 0) + p["potential_output_tonnes_year"] / 12 * m.anchor[p["commodity"]]
    return rows


def start_month(m, n):
    if not active(m):
        return
    k = size(m)
    weather(m, n, k)
    if n % 12 == 1:
        chance = luck(m, "storms", n)
        m.storms = min(3, 2.718281828 ** chance.gauss(-(STORMS * k) ** 2 / 2, STORMS * k))
        if m.storms > 1.6:
            tell(m, n, "storms", None, f"A year of violent storms: {m.storms:.1f} times the usual losses at sea")
    for kind, yearly_ in YEARLY.items():
        chance = luck(m, kind, n)
        for _ in range(3):
            if chance.random() < yearly_ * k / 36:
                happen(m, kind, n, k, Random(chance.random()))
    m.happening = [e for e in m.happening if e["last"] >= n or e["kind"] == "ore"]
    apply(m, n)


def weather(m, n, k):
    chance, keep = luck(m, "weather", n), (1 - FADE ** 2) ** .5
    realms = sorted(m.realms)
    crops = sorted(c for c in CROPS if c in m.anchor)
    rows = [((g,), REGION) for g in sorted({region(r) for r in realms})] + [((r, None), NATION) for r in realms] + [((r, c), CROP) for r in realms for c in crops]
    for key, spread in rows:
        draw = chance.gauss(0, spread * k)
        m.weather[key] = m.weather[key] * FADE + keep * draw if key in m.weather else draw


def tell(m, n, what, r, text, **more):
    m.luck_news.append({"month": n, "what": what, "nation": r, "text": text, **more})


def pick(chance, weights):
    keys = sorted(k for k, w in weights.items() if w > 0)
    return chance.choices(keys, [weights[k] for k in keys])[0] if keys else None


def happen(m, kind, n, k, chance):
    good = chance.random() < .5
    name = lambda r: m.realms[r]["name"]
    words = lambda c: c.replace("_", " ")
    if kind == "epidemic":
        g = chance.choice(sorted({region(r) for r in m.realms}))
        hit = [r for r in sorted(m.realms) if region(r) == g]
        q, last = min(.15, chance.uniform(*ILL_SIZE) * k), n + chance.randint(*ILL_MONTHS) - 1
        m.happening += [{"kind": kind, "nation": r, "good": None, "size": -q, "first": n, "last": last} for r in hit]
        return tell(m, n, kind, hit[0], f"An epidemic keeps people from work in {', '.join(name(r) for r in hit)}")
    r = chance.choice(sorted(m.realms))
    if kind == "court":
        if hasattr(m, "houses"):
            q = chance.uniform(.5, 2) * k * (1 if good else -1)
            for (x, _), h in m.houses.items():
                if x == r:
                    h["crown"] = max(-10, min(10, h["crown"] + q))
            tell(m, n, kind, r, f"The great houses of {name(r)} " + ("applaud a wise act of the crown" if good else "are angered by a scandal at court"))
        return
    made = output(m, r)
    whole = sum(made.values())
    limit = lambda share: RISK / share if share > 0 else 1      # the most this event may take
    if kind == "ore":
        return ore(m, n, k, chance, r, good, made, whole)
    if kind == "country":
        share = sum(q for (where, c), q in made.items() if c in CROPS) / whole
        q = min(.45, chance.uniform(*COUNTRY_SIZE) * k, limit(share))
        months = chance.randint(*COUNTRY_MONTHS)
        text = f"A fine season for every farm in {name(r)}" if good else f"{chance.choice(('Drought', 'Floods', 'A late frost'))} in {name(r)}"
        c = None
    else:
        where = "raw" if kind == "crop" else "works"
        rows = {key: q ** .5 for key, q in made.items() if (key[1] in CROPS and key[0] == "raw" if kind == "crop" else key[1] not in CROPS)}
        key = pick(chance, rows)
        if not key:
            return
        where, c = key
        low, high = CROP_SIZE if kind == "crop" else WORKS_SIZE
        q = min(.7, chance.uniform(low, high) * k, limit(made[key] / whole))
        months = chance.randint(*(CROP_MONTHS if kind == "crop" else WORKS_MONTHS))
        if kind == "crop":
            text = f"{name(r)} has a splendid year for {words(c)}" if good else f"{'Disease strikes' if c in ('fish', 'livestock') else 'Blight strikes'} the {words(c)} of {name(r)}"
        elif good:
            text = f"The {words(c)} {'mines' if where == 'raw' else 'works'} of {name(r)} have a record run"
        else:
            text = f"{chance.choice(('A strike', 'An accident', 'A fire'))} slows the {words(c)} {'mines' if where == 'raw' else 'works'} of {name(r)}"
    m.happening.append({"kind": kind, "nation": r, "good": c, "where": "raw" if c is None else where, "size": q if good else -q, "first": n, "last": n + months - 1})
    tell(m, n, kind, r, text, good=c, size=round(q if good else -q, 3))


def ore(m, n, k, chance, r, good, made, whole):
    name = m.realms[r]["name"]
    here = {c: q for (where, c), q in made.items() if where == "raw" and c not in NOT_ORES and q > 0}
    world = {}
    for (_, c), rows in m.development.base_raw.items():
        if c not in NOT_ORES:
            world[c] = world.get(c, 0) + sum(q for q, _ in rows)
    months = chance.randint(*ORE_MONTHS)
    share = min(.6, chance.uniform(*ORE_SIZE) * k)
    if good and (chance.random() < NEW_ORE or not here):
        new = {c: (q * m.anchor[c]) ** .5 for c, q in world.items() if c not in here and q > 0}
        c = pick(chance, new)
        if not c:
            return
        from luxuries import harvest_begins
        tonnes = min(NEW_SHARE * world[c], NEW_WORTH * m.profiles[r]["services_value_month"] / m.anchor[c]) * (.5 + share)
        harvest_begins(m, r, c, tonnes)
        m.lasting[r, c] = .05
        m.happening.append({"kind": "ore", "nation": r, "good": c, "from": .05, "to": 1, "first": n, "last": n + months})
        return tell(m, n, "find", r, f"{c.replace('_', ' ').capitalize()} is found in {name}, which had none", good=c)
    # A nation never loses the thing it lives on.
    rows = {c: q ** .5 for c, q in here.items() if good or q < .3 * whole}
    c = pick(chance, rows)
    if not c:
        return
    now = m.lasting.get((r, c), 1)
    share = min(share, RISK * whole / here[c])
    m.happening = [e for e in m.happening if not (e["kind"] == "ore" and (e["nation"], e["good"]) == (r, c))]
    m.happening.append({"kind": "ore", "nation": r, "good": c, "from": now, "to": min(2.5, now * (1 + share)) if good else max(.35, now * (1 - share)), "first": n, "last": n + months})
    words = c.replace("_", " ")
    tell(m, n, "find" if good else "running out", r, f"New {words} deposits are found in {name}" if good else f"Deposits of {words} in {name} begin to run out", good=c)


def apply(m, n):
    """Put the weather and everything that is going on into one number for each nation and good."""
    m.hands, one, all_farms = {}, {}, {}
    for e in list(m.happening):
        r, c = e["nation"], e["good"]
        if e["kind"] == "ore":
            done = min(1, (n - e["first"]) / max(1, e["last"] - e["first"]))
            m.lasting[r, c] = e["from"] + (e["to"] - e["from"]) * done
            if done == 1:
                m.happening.remove(e)
        elif e["kind"] == "epidemic":
            m.hands[r] = m.hands.get(r, 1) * (1 + e["size"])
        elif c is None:
            all_farms[r] = all_farms.get(r, 1) * (1 + e["size"])
        else:
            one[e["where"], r, c] = one.get((e["where"], r, c), 1) * (1 + e["size"])
    m.luck_raw = {}
    for r, c in m.development.base_raw:
        q = m.opening_luck.get((r, c), 1) * m.lasting.get((r, c), 1) * m.hands.get(r, 1) * one.get(("raw", r, c), 1)
        if c in CROPS:
            swing = m.weather[(region(r),)] + m.weather[r, None] + m.weather.get((r, c), 0)
            q *= (1 + max(-WORST_WEATHER, min(WORST_WEATHER, swing)) * MILD.get(c, 1)) * all_farms.get(r, 1)
        m.luck_raw[r, c] = q
    m.luck_works = {}
    for r, plants in m.plants.items():
        for c in {p["commodity"] for p in plants}:
            m.luck_works[r, c] = m.opening_luck.get((r, c), 1) * m.hands.get(r, 1) * one.get(("works", r, c), 1)


def yearly(m):
    news, m.luck_news = m.luck_news, []
    return {"world_number": number(m), "level": m.config.get("luck_level", "normal"), "storms": round(m.storms, 2), "events": news,
            "lasting": {f"{r}|{c}": round(q, 3) for (r, c), q in m.lasting.items()}}
