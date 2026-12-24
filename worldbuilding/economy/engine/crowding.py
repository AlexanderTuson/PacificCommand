"""Crowded harbors and straits: what happens when more cargo wants to pass than there is room for.

Three switches:
  dues      a harbor or strait that is full costs more per tonne each month until the cargo fits. Machines and steel
            hardly notice, but cheap coal starts to come from closer by. Whoever runs the place keeps the money.
            Food and fuel a nation will use this month still go first; filling up its stores waits in line like
            everything else
  dredging  the companies that run a full strait pay to deepen it, as they already do with harbors
  release   room held back for valuable cargo or for a landlocked partner is given to others at the end of the month
            if nobody has taken it

The usual world runs with dredging and release. Dues work but are left off: in three-year tests they moved more steel,
yet they took about 1% from taxes and added about 7% to what nations owe their banks.

Nothing here creates goods or money: dues move through Market.transfer, and dredging uses real materials.
"""
from collections import Counter

from warfighting_reform import on

FEATURES = ("dues", "dredging", "release")
CROWDED = .95      # how full a place must be before its dues rise
RISE = .4          # dollars a tonne that dues rise in a month when a place is packed
FALL = .8          # and at most fall in a month when there is room again
MOST = 2.5         # highest dues, dollars a tonne
QUEUE = True       # whether filling up stores of food and fuel waits in line with industrial goods
OWN_USE = 1.0      # months of a nation's own use of food and fuel that always go first
STRAIT_FULL = .92  # how full a strait must stay before it is deepened
STRAIT_STEP = .15  # size of one deepening
STRAIT_COST = 90   # dollars for each extra tonne a month; harbors cost 60
STRAIT_BUDGET = .15    # most spent on one, in months of the nation's service output
DEEPEST = 3.0      # most a strait can be deepened, as a multiple of its opening size
COSTLY = 2.0       # dues that tell the builders more room is needed, even if some cargo now stays away
MEMORY = .12       # weight of the newest month in how full a strait seems


def dial(m, name):
    return m.config.get("modern_settings", {}).get("crowding_" + name, globals()[name])


def active(m):
    return any(on(m, f) for f in FEATURES)


def open_crowding(m):
    if on(m, "dredging") and not on(m, "docks"):
        raise ValueError("The feature 'dredging' needs 'docks'")
    m.dues = {}                  # (harbor or strait, "total" or kind of berth) -> dollars a tonne
    m.dues_year = Counter()      # nation -> dues its harbors and straits took from others
    m.strait_full = {}           # strait -> how full it has been lately
    m.strait_size = {g: row["monthly_tonnes"] for g, row in m.network.gates.items()}
    m.strait_works = []          # finished: realm, strait, tonnes a month
    m.release = False


# ---- dues

def bill(m, route, exporter, importer, c):
    """Dues on the way: (added to the seller's price, paid by the buyer to its own harbor, [(who runs a place, dues)])."""
    dues = getattr(m, "dues", None)
    if not dues or route["mode"] == "land" or not on(m, "dues"):
        return 0, 0, ()
    import luxuries
    if luxuries.mailed(m, c):
        return 0, 0, ()
    price, landing, others = 0, 0, []
    for port, trader in ((route["from_port"], exporter), (route["to_port"], importer)):
        fee = dues.get((port, "total"), 0) + dues.get((port, route["mode"]), 0)
        if fee:
            owner = m.network.ports[port]["realm"]
            if owner != trader:             # a landlocked nation using its partner's harbor
                others.append((owner, fee))
                price += fee
            elif trader == importer:
                landing += fee
            else:
                price += fee                # its own harbor's income stays at home
    for g in route.get("passages", ()):
        fee = dues.get((g, "total"), 0)
        if fee:
            price += fee
            if m.network.gates[g].get("realm") in m.realms:
                others.append((m.network.gates[g]["realm"], fee))
    return price, landing, others


def settle(m, month, route, exporter, importer, c, quantity):
    """The seller passes on the dues it collected for places run by other nations."""
    for owner, fee in bill(m, route, exporter, importer, c)[2]:
        if owner != exporter:
            m.dues_year[owner] += m.transfer(month, "foreign_handling", (exporter, "fx"), (owner, "fx"), quantity * fee)


def waits(m, month, key, ask):
    """The part of an order for food or fuel that only fills up stores."""
    if not on(m, "dues") or not dial(m, "QUEUE"):
        return 0
    use = sum(month.goods[key]["needs"]) + m.working_inputs(key)
    return max(0, ask - dial(m, "OWN_USE") * use)


def places(m, n):
    """Every harbor, kind of berth and strait, with how full it is this month."""
    for q, port in m.network.ports.items():
        for mode, cap in {"total": port["monthly_tonnes"], **port["capacity"]}.items():
            if cap > 0:
                yield (q, mode), m.port_commitments[n, q, mode] / cap
    for g, row in m.network.gates.items():
        if row["monthly_tonnes"] > 0:
            yield (g, "total"), m.gate_commitments[n, g] / row["monthly_tonnes"]


def set_dues(m, n):
    """Dues rise where cargo does not fit and fall where it does."""
    goal, now = dial(m, "CROWDED"), {}
    for key, full in places(m, n):
        step = dial(m, "RISE") * min(1, (full - goal) / .03) if full > goal else -min(dial(m, "FALL"), 10 * (goal - full))
        fee = min(dial(m, "MOST"), m.dues.get(key, 0) + step)
        if fee > .01:
            now[key] = fee
    m.dues = now


def costly(m, place, kind="total"):
    return getattr(m, "dues", {}).get((place, kind), 0) >= dial(m, "COSTLY")


def free_now(m, n):
    """At the end of the month nothing is held back any more in that month."""
    return getattr(m, "release", False) and n == m.current_month


# ---- deeper straits

def deepen(m, n):
    for r in m.realms:
        works = [o for o in m.development.projects[r] if o.get("dock") in m.network.gates and o["remaining"] > 0 and o.get("state") != "cancelled"]
        for o in works:
            if o["stalled"] >= 9:
                o["state"] = "cancelled"
        if works:
            continue
        mine = [(-m.strait_full.get(g, 0), g) for g, row in m.network.gates.items() if row.get("realm") == r and (m.strait_full.get(g, 0) >= dial(m, "STRAIT_FULL") or costly(m, g))
                and row["monthly_tonnes"] < dial(m, "DEEPEST") * m.strait_size[g]]
        for _, g in sorted(mine)[:1]:
            added = dial(m, "STRAIT_STEP") * m.strait_size[g]
            wanted = added * dial(m, "STRAIT_COST")
            budget = min(wanted, dial(m, "STRAIT_BUDGET") * m.profiles[r]["services_value_month"])
            m.development.new_id += 1
            m.development.projects[r].append(dict(id=f"S{m.development.new_id:04d}", kind="port", commodity=None, start=n, remaining=9, months=9, budget=budget, spent=0., site=None,
                                                  state="queued", bond_finance=False, stalled=0, private=True, dock=g, added={"total": added * budget / wanted}))


def open_strait(m, r, o):
    gate, q = m.network.gates[o["dock"]], round(o["added"]["total"])
    gate["monthly_tonnes"] += q
    m.strait_works.append((r, o["dock"], q))
    o["site"], o["capacity_added"] = gate["name"], q


# ---- the month

def start_month(m, n):
    if on(m, "dredging") and n > 6 and n % 3 == 1:
        deepen(m, n)


def close_month(m, n):
    for g, row in m.network.gates.items():
        full = m.gate_commitments[n, g] / max(1, row["monthly_tonnes"])
        m.strait_full[g] = full if g not in m.strait_full else m.strait_full[g] + MEMORY * (full - m.strait_full[g])
    if on(m, "dues"):
        set_dues(m, n)


def yearly(m):
    top = sorted(m.dues.items(), key=lambda x: (-x[1], x[0]))
    out = {"dues": {"|".join(k): round(q, 2) for k, q in top}, "earned": {r: round(q) for r, q in m.dues_year.items() if q >= 1},
           "straits": {g: [row["name"], row["monthly_tonnes"], round(m.strait_full.get(g, 0), 3)] for g, row in m.network.gates.items()}, "works": [list(x) for x in m.strait_works]}
    m.dues_year.clear()
    m.strait_works.clear()
    return out
