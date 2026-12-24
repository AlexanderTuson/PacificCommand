"""Real uses plan, step A: nobody overbuilds, big industries keep an edge, and full ports grow.

Three features, each with its own switch. All of them need "investors" from step 4.
  careful  investors count upkeep and the cost of the building itself, and build only where goods have been short
           for months and the present factories are full. Idle, poorly paid factories slowly wear out
  scale    large national industries make a good a little cheaper than small ones, so leaders keep their lead
  docks    companies enlarge ports and railway border crossings that stay full, by more where goods are waiting to be sent

Nothing here creates goods or money: ports and factories are paid for and use real cement, steel and machinery.
"""
from collections import Counter
from math import log2

from warfighting_reform import line_use, on

FEATURES = ("careful", "scale", "docks")
CAPITAL = .40         # upkeep and a fair return on the building, as a share of a line's normal value added
FULL = .88            # how full the world's factories must be before anyone builds for growth
HOME_FULL = .85       # how full a nation's own factories must be before it enlarges them
AHEAD = .01           # growth investors build for, as a share of a year's world use, looked at every quarter
OWN_SHORT = .05       # lasting shortage that justifies a factory at home while others stand idle
MEMORY = .12          # weight of the newest month in what investors remember
IDLE = .75            # a line used less than this, and paid too little to be renewed, is not kept up
WEAR_AFTER = 24       # months of that before machines start to go
WEAR = .003           # share of such a line lost each month
EDGE = .025           # cost change for each halving or doubling of an industry's size
EDGE_LIMIT = .06      # most that size can add to or take off the price of a good
ENTRANT = .02         # world share a newcomer is judged at
PORT_FULL = .92       # how full a port must stay before it is enlarged
PORT_STEP = .12       # size of one enlargement
PORT_COST = 60        # dollars for each extra tonne a month
PORT_SITES = 2        # port and border works a nation's companies run at once
PORT_BUDGET = .20     # most spent on one, in months of the nation's service output


def dial(m, name):
    return m.config.get("modern_settings", {}).get("careful_" + name, globals()[name])


def active(m):
    return any(on(m, f) for f in FEATURES)


def open_growth(m):
    if not on(m, "investors"):
        raise ValueError("Step A needs the feature 'investors'")
    m.lasting_short, m.lasting_need = Counter(), Counter()   # monthly averages, (realm, good)
    m.home_full, m.world_full, m.port_full, m.waiting = {}, {}, {}, Counter()
    m.idle_months = Counter()                                # (realm, plant id)
    m.edge, m.entrant_edge = {}, {}
    m.border_works = Counter()                               # (realm, realm) -> tonnes a month added
    m.port_works = []                                        # finished: realm, port, cargo, tonnes a month


def blend(store, key, value, weight):
    store[key] = value if key not in store else store[key] + weight * (value - store[key])


# ---- what investors remember

def remember(m, month, n):
    """Called at the end of a month, once needs and shortages are known."""
    w = dial(m, "MEMORY")
    for key, need in m.last_need.items():
        blend(m.lasting_need, key, need, w)
        blend(m.lasting_short, key, m.last_short[key], w)
    made, size = Counter(), Counter()
    for r, plants in m.plants.items():
        for c, use in line_use(m, month, r).items():
            blend(m.home_full, (r, c), use, w)
        for p in plants:
            if p["id"] in month.industry:
                made[p["commodity"]] += month.industry[p["id"]][0]
                size[p["commodity"]] += p["potential_output_tonnes_year"] / 12
    for c, q in size.items():
        if q > 0:
            blend(m.world_full, c, made[c] / q, w)
    for q, port in m.network.ports.items():
        for mode, cap in {"total": port["monthly_tonnes"], **port["capacity"]}.items():
            if cap > 0:
                blend(m.port_full, (q, mode), m.port_commitments[n, q, mode] / cap, w)
    for pair, moved in month.corridor.items():
        blend(m.port_full, (pair, "total"), moved / m.border_capacity(pair), w)
    m.waiting.clear()
    for (r, c), q in month.curtailed.items():
        m.waiting[r] += q * m.anchor[c]


# ---- factories

def room(m, r, c, view):
    """Tonnes a year still worth building in a nation, after what is already on its way."""
    use, _, coming = view
    short = 12 * sum(m.lasting_short[k, c] for k in m.realms)
    if m.world_full.get(c, 1) >= dial(m, "FULL"):
        return max(0, short + dial(m, "AHEAD") * use[c] - coming[c])
    own = 12 * m.lasting_short[r, c]
    if own < dial(m, "OWN_SHORT") * 12 * m.lasting_need[r, c]:
        return 0
    return max(0, min(own, short - coming[c]))


def full_enough(m, r, c):
    return m.home_full.get((r, c), 1) >= dial(m, "HOME_FULL")


def wear(m, r, p, margin, shrink):
    """Owners do not renew machines that stand idle and do not earn their keep."""
    from market_response import RUNNING
    key = r, p["id"]
    poor = m.home_full.get((r, p["commodity"]), 1) < dial(m, "IDLE") and margin < dial(m, "CAPITAL") / RUNNING
    m.idle_months[key] = m.idle_months[key] + 1 if poor else max(0, m.idle_months[key] - 3)
    if poor and m.idle_months[key] > dial(m, "WEAR_AFTER"):
        shrink(dial(m, "WEAR"))


# ---- size

def measure(m):
    """Cost edge of every national industry. Its average over the world's output is nil, so world prices stay put."""
    size = Counter()
    for r, plants in m.plants.items():
        for p in plants:
            size[r, p["commodity"]] += p["potential_output_tonnes_year"]
    world = Counter()
    for (r, c), q in size.items():
        world[c] += q
    middle = Counter()
    for (r, c), q in size.items():
        if q > 0:
            middle[c] += q / world[c] * log2(q / world[c])
    limit = dial(m, "EDGE_LIMIT")
    def edge(share, c):
        return max(-limit, min(limit, -dial(m, "EDGE") * (log2(share) - middle[c])))
    m.edge = {(r, c): edge(q / world[c], c) for (r, c), q in size.items() if q > 0}
    m.entrant_edge = {c: edge(dial(m, "ENTRANT"), c) for c in world if world[c] > 0}


def size_edge(m, r, c, newcomer=False):
    """Part of the normal price added (+) or saved (-) because of the size of the industry."""
    if not on(m, "scale"):
        return 0
    return m.edge.get((r, c), m.entrant_edge.get(c, 0) if newcomer else 0)


# ---- ports

def works(m, r):
    return [o for o in m.development.projects[r] if o.get("dock") and o["dock"] not in getattr(m, "strait_size", ()) and o["remaining"] > 0 and o.get("state") != "cancelled"]


def crossings(m, r, n):
    """Full land borders with neighbors a nation is on speaking terms with, unless one side is already building there."""
    for pair, mode in m.port_full:
        if isinstance(pair, tuple) and r in pair and m.port_full[pair, mode] >= dial(m, "PORT_FULL"):
            other = pair[1] if pair[0] == r else pair[0]
            if m.diplomacy.stance(r, other, n) not in ("war", "hostile") and all(o["dock"] != pair for o in works(m, other)):
                yield pair


def enlarge_ports(m, n):
    import crowding
    d = m.development
    for r in m.realms:
        for o in works(m, r):
            if o["stalled"] >= 9:
                o["state"] = "cancelled"
        busy, base = {o["dock"] for o in works(m, r)}, m.profiles[r]["services_value_month"]
        free = dial(m, "PORT_SITES") - len(busy)
        full = []
        for q in m.network.port_ids[r]:
            port = m.network.ports[q]
            tight = [k for k in ("total", *port["capacity"]) if m.port_full.get((q, k), 0) >= dial(m, "PORT_FULL") or crowding.costly(m, q, k)]
            if tight and q not in busy:
                full.append((-max(m.port_full[q, k] for k in tight), q, tight))
        full += [(-m.port_full[pair, "total"], pair, ["total"]) for pair in crossings(m, r, n) if pair not in busy]
        # Where goods wait on the quay the company adds a bigger piece.
        step = dial(m, "PORT_STEP") * (1.5 if m.waiting[r] > .01 * base else 1)
        for _, q, tight in sorted(full, key=lambda row: (row[0], str(row[1])))[:max(0, free)]:
            land = isinstance(q, tuple)
            size = {"total": m.border_capacity(q)} if land else {"total": m.network.ports[q]["monthly_tonnes"], **m.network.ports[q]["capacity"]}
            added = {k: step * size[k] for k in tight}
            wanted = max(added.values()) * dial(m, "PORT_COST")
            budget = min(wanted, dial(m, "PORT_BUDGET") * base)
            d.new_id += 1
            d.projects[r].append(dict(id=f"P{d.new_id:04d}", kind="rail" if land else "port", commodity=None, start=n, remaining=6, months=6, budget=budget, spent=0.,
                                      site=None, state="queued", bond_finance=False, stalled=0, private=True, dock=q,
                                      added={k: v * budget / wanted for k, v in added.items()}))


def open_dock(m, r, o):
    """The finished work handles more of the cargo that was held up."""
    if isinstance(o["dock"], tuple):
        q = round(o["added"]["total"])
        m.border_works[o["dock"]] += q
        m.port_works.append((r, "/".join(o["dock"]), "land", q))
        o["site"], o["capacity_added"] = "Border railway", q
        return
    if o["dock"] in getattr(m, "strait_size", ()):
        import crowding
        return crowding.open_strait(m, r, o)
    port = m.network.ports[o["dock"]]
    for k, q in o["added"].items():
        if k == "total":
            port["monthly_tonnes"] += round(q)
        else:
            port["capacity"][k] += round(q)
        m.port_works.append((r, o["dock"], k, round(q)))
    o["site"], o["capacity_added"] = port["name"], round(max(o["added"].values()))


# ---- the month

def start_month(m, n):
    if on(m, "scale") and (n % 3 == 1 or not m.edge):
        measure(m)
    if on(m, "docks") and n > 6 and n % 3 == 1:
        enlarge_ports(m, n)


def yearly(m):
    ports = m.network.ports
    out = {"world_full": {c: round(q, 3) for c, q in m.world_full.items()}, "port_works": [list(row) for row in m.port_works],
           "port_tonnes_month": round(sum(p["monthly_tonnes"] for p in ports.values())),
           "ports_full": [q for q in ports if m.port_full.get((q, "total"), 0) >= dial(m, "PORT_FULL")], "ports": len(ports),
           "borders_full": sum(isinstance(k, tuple) and q >= dial(m, "PORT_FULL") for (k, _), q in m.port_full.items())}
    m.port_works.clear()
    return out
