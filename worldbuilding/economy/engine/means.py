"""Nations live within what they earn. Switched on by the feature "means"; needs "families" and "lenders".

  basics    every person in every nation gets the same basic basket of food, cloth and household goods. Never cut here
  comforts  anything above it, and all luxuries. Families slowly buy more while the nation earns more abroad than it
            spends, and slowly less while it spends more than it earns. Debt makes a nation aim for a small surplus
  customers what debtors give up, nations with a surplus buy instead, so cutting back does not shrink world trade
  building  a nation deep in debt puts less money into new factories; money from abroad is not affected
  currency  money moves four times as fast with the trade balance, up to 2% a month and 4% in a crisis
  war       a nation at war or mobilized is let off: nobody cuts its comforts or its factories for it

The extra purchases in new_1942.BUYING were set by hand for each nation. Only their world total is still used, which is what
farms and factories can make; it is shared by one formula and every nation then follows the same rule.
"""
from collections import Counter
from statistics import median

from warfighting_reform import on

STAPLES = ("wheat", "rice", "pharmaceuticals")
# Everyday goods that can be a comfort, and how strongly each follows the comfort level.
COMFORTS = {"food": .7, "fish": 1., "livestock": 1.2, "fruit": 1.2, "sugar": 1., "canned_food": 1., "textiles": 1., "consumer": 1.2}
LUXURY_PULL = 1.5       # the same for luxuries
BASIC = .75             # the basic basket, against what a person in the middle nation bought in 1942
PLENTY = 2.5            # most a person buys of everyday goods, in basic baskets
LOW, HIGH = .20, 4.     # limits of the comfort level; 1 is what a nation's people bought in 1942
PACE = .06              # share of the trade gap that families answer each month
STEP = .015             # most the comfort level moves in a month
SETTLING, SETTLING_STEP = 12, .05   # in the first year it may move faster, to find each nation's level
MEMORY = .20            # weight of the newest month in what a nation thinks it earns
REPAY = .04             # surplus a nation aims for, as a share of its earnings, for each year of earnings it owes
EASY_DEBT = .50         # years of earnings a nation can owe without aiming for a surplus
HEAVY, FULL = 1.0, 2.0  # debt, in years of earnings, at which building slows and at which it is slowest
BUILD_LEFT = .20        # share of normal building left then
TRADE_PULL, RATE_LIMIT = .048, .02  # currency dials when this feature is on


def dial(m, name):
    return m.config.get("modern_settings", {}).get("means_" + name, globals()[name])


def active(m):
    return on(m, "means")


def buying(config, table, world):
    """What the world's families buy on top of the old figures. The world total stays what farms and factories can make,
    but instead of a list set by hand every nation's usual purchases of a good rise by the same percentage."""
    if "means" not in config.get("warfighting_features", ()):
        return table
    from trade_economy import DEMAND_FACTORS
    names = {n["id"]: n["name"] for n in world["economy"]["nations"]}
    extra, usual = Counter(), {}
    for goods in table.values():
        extra.update(goods)
    for row in world["economy"]["balances"]:
        if row["commodity"] in extra:
            usual.setdefault(row["commodity"], {})[names[row["realm_id"]]] = row["civilian_and_public_demand_tonnes_year"] * DEMAND_FACTORS.get(row["commodity"], 1)
    shared = {}
    for c, total in extra.items():
        world_use = sum(usual[c].values())
        for name, q in usual[c].items():
            shared.setdefault(name, {})[c] = total * q / world_use
    return shared


def currency_dial(m, name, usual):
    return dial(m, name) if active(m) else usual


def open_means(m):
    if not (on(m, "families") and on(m, "lenders")):
        raise ValueError("Living within means needs the features 'families' and 'lenders'")
    m.comfort = {r: 1. for r in m.realms}
    m.earned = {r: 0. for r in m.realms}
    left = getattr(m, "home_left", {})
    people = {r: m.profiles[r]["population"] for r in m.realms}
    buys = lambda r, c: m.needs(r, c, 1)[0] * left.get(c, 1) * m.anchor[c]
    known = [c for c in m.commodities if c in m.anchor]
    fixed = {r: sum(buys(r, c) for c in known if c in STAPLES) / people[r] for r in m.realms}
    pull = {r: sum(buys(r, c) * COMFORTS[c] for c in known if c in COMFORTS) / people[r] for r in m.realms}
    everyday = {r: fixed[r] + sum(buys(r, c) for c in known if c in COMFORTS) / people[r] for r in m.realms}
    luxury = {r: sum(buys(r, c) for c in known if c in m.luxury and c not in COMFORTS) / people[r] for r in m.realms}
    m.basic = dial(m, "BASIC") * median(everyday.values())
    m.everyday = everyday
    # Comfort level at which a nation is down to the basic basket, or up to plenty. A nation that opened below the basics
    # has a lowest level above 1, so its people are brought up to them.
    m.least = {r: 1 - (everyday[r] - m.basic) / pull[r] for r in m.realms}
    m.most = {r: 1 + max(0, dial(m, "PLENTY") * m.basic - everyday[r]) / pull[r] for r in m.realms}
    m.swing = {r: pull[r] + dial(m, "LUXURY_PULL") * luxury[r] for r in m.realms}   # dollars a person a month, for one whole step
    m.pull = pull


def level(m, r):
    """Comfort level of everyday goods, between the basic basket and plenty."""
    return max(m.least[r], min(m.most[r], m.comfort[r]))


def wanted(m, r, c):
    """What families buy of a good against the ordinary amount."""
    if not active(m):
        return 1
    if c in COMFORTS:
        return max(0, 1 + (level(m, r) - 1) * COMFORTS[c])
    if c in m.luxury:
        return max(.05, 1 + (min(m.most[r], m.comfort[r]) - 1) * dial(m, "LUXURY_PULL"))
    return 1


def at_war(m, r, n):
    import banks
    return bool(m.war and m.level[r] != "peace") or bool(banks.enemies(m, r, n))


def spending(m, r, comfort):
    """Dollars a month, at normal prices, that a nation's comforts cost at a given level, apart from a fixed part."""
    everyday = max(m.least[r], min(m.most[r], comfort))
    return (m.pull[r] * everyday + (m.swing[r] - m.pull[r]) * min(m.most[r], comfort)) * m.profiles[r]["population"]


def start_month(m, n):
    """Move every nation's comforts toward what it earns."""
    import banks
    first = n <= dial(m, "SETTLING")
    step = dial(m, "SETTLING_STEP") if first else dial(m, "STEP")
    before, gap = dict(m.comfort), {}

    def settle(r, comfort):
        m.comfort[r] = max(dial(m, "LOW"), min(dial(m, "HIGH"), m.most[r], comfort))

    for r in m.realms:
        m.earned[r] += dial(m, "MEMORY") * (m.trade_balance[r] - m.earned[r])
        if n <= 2:
            continue
        earn = banks.earnings(m, r)
        aim = dial(m, "REPAY") * max(0, banks.owed(m, r) / earn - dial(m, "EASY_DEBT")) * earn / 12
        gap[r] = m.earned[r] - aim
        move = dial(m, "PACE") * (3 if first else 1) * gap[r] / max(1, m.swing[r] * m.profiles[r]["population"])
        if move > 0 or not at_war(m, r, n):
            settle(r, m.comfort[r] + max(-step, min(step, move)))
    # What some nations give up, the nations that earn more than they spend buy instead, so the world keeps its customers.
    for _ in range(4):
        slack = -sum(spending(m, r, m.comfort[r]) - spending(m, r, before[r]) for r in gap)
        able = {r: m.swing[r] * m.profiles[r]["population"] for r in gap
                if gap[r] > 0 and m.comfort[r] < min(before[r] + step, m.most[r], dial(m, "HIGH")) - 1e-9}
        if slack <= 1 or not able:
            break
        for r in able:
            settle(r, min(before[r] + step, m.comfort[r] + slack / sum(able.values())))


def building(m, r, n):
    """Share of its usual money a nation puts into new factories."""
    import banks
    if not active(m) or at_war(m, r, n):
        return 1
    years = banks.owed(m, r) / banks.earnings(m, r)
    heavy = max(0, min(1, (years - dial(m, "HEAVY")) / (dial(m, "FULL") - dial(m, "HEAVY"))))
    return 1 - (1 - dial(m, "BUILD_LEFT")) * heavy


def yearly(m):
    n = m.current_month
    return {"comfort": {r: round(q, 3) for r, q in m.comfort.items()}, "least": {r: round(q, 3) for r, q in m.least.items()},
            "baskets": {r: round((m.everyday[r] + (level(m, r) - 1) * m.pull[r]) / m.basic, 3) for r in m.realms},
            "building": {r: round(building(m, r, n), 3) for r in m.realms}}
