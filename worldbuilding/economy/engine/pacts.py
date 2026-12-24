"""Transit pacts for landlocked nations, and the resource boosts approved with them.

Two switches:
  feature "pacts"         a landlocked nation ships through its partners' ports and pays them a rail toll.
                          They keep some trains and port space free for what it buys. In return they get its
                          minerals duty-free and first
  world step "resources"  more timber, hardwood and marble, and richer Isandlan mines

Without a pact a landlocked nation can trade only with its direct neighbors, whatever it could afford.
A pact stops working if any nation on the way is at war with another one on it.
Nothing here creates money: tolls move through Market.transfer.
"""
import copy
from collections import Counter

import crowding
import modern_world as world
from new_industries import held
from warfighting_reform import on

FEATURES = ("pacts",)
# Landlocked nation -> partner with ports -> other nations its trains must cross to get there.
PACTS = {"Isandlmarke": {"Mazheran": (), "Ner": ("Mazheran",)}}
MINERALS = ("gold", "copper", "gems", "diamonds", "colored_gems", "iron", "coal")
MINERAL_PREFERENCE = -.12   # partners treat these minerals as this much cheaper than a rival's
RAIL = .0042                # normal cost of moving a tonne one kilometer inland; the same as in trade_economy
TOLL = .70                  # share of the normal rail cost charged under a pact
# Share of the partner border and of each partner port kept for the landlocked nation's own purchases.
TRAINS = {"goods": .23, "fuel": .27, "food": .10}     # the rest is open to everyone, mostly for its exports
QUAY = {"goods": .05}
UNUSED = .25                # part of that room still kept when the landlocked nation has not been using it
GUESTS = .40                # most of a partner's port that landlocked nations may fill; its own trade comes first
PORTS = 2                   # nearest partner ports that are compared for each cargo

# Yearly output added, in thousand tonnes: nation -> province or None for all its sites -> good.
FORESTS = {"Mazheran": ("Kalven", {"timber": 2200, "hardwood": 450}), "Farvik": ("Skarand", {"timber": 1600})}
QUARRIES = {"Suravena": 180, "Taluyr": 120}
MINES = {"Isandlmarke": 1.25}   # mines produce this many times as much


def active(m):
    return on(m, "pacts")


# ---- transit

def open_pacts(m):
    ids = {row["name"]: r for r, row in m.realms.items()}
    m.pacts = {ids[n]: {ids[h]: tuple(ids[x] for x in via) for h, via in row.items()} for n, row in PACTS.items() if n in ids}
    m.tolls = {}                     # partner -> tolls earned this year
    m.lane_used = Counter()          # (month, border or port, lane) -> tonnes of kept room already taken
    m.lanes = {tuple(sorted((n, (*via, h)[0]))) for n, row in m.pacts.items() for h, via in row.items()}
    m.quays = {q for row in m.pacts.values() for h in row for q in m.network.port_ids[h]}
    goods = [c for c in MINERALS if c in m.anchor]
    for n, partners in m.pacts.items():
        for h in partners:
            row = {"seller": n, "buyer": h, "commodities": goods, "tariff": 0, "export_duty": 0, "preference": MINERAL_PREFERENCE, "name": "Transit pact"}
            for terms in m.diplomacy.monthly_terms.values():
                terms.append(row)


def railway(m, home, partner, via, c, inbound):
    """The cheapest rail legs between a landlocked nation's own towns or mines and its partner's ports."""
    net = m.network
    points = (net.destinations if inbound else net.origins)[home, c]
    if not points and inbound:
        points = [(1, city["name"], p) for city, p in net.cities[home]]
    legs = []
    for port in net.port_ids[partner]:
        best = None
        for _, name, point in sorted(points, key=lambda e: -e[0])[:6]:
            found = net._ground((home, partner, *via), tuple(point), tuple(net.ports[port]["city"]))
            if found and (best is None or found[1] < best["cost_km"]):
                km, cost, path = found
                best = {"place": name, "km": round(km, 1), "cost_km": round(cost, 1), "path": path[::-1] if inbound else path}
        if best:
            legs.append((best["cost_km"], port, best))
    return sorted(legs, key=lambda x: x[:2])[:PORTS]


def options(m, exporter, importer, c, mode, closed_passages):
    """Extra routes through a partner's ports, in the same form as Market.options."""
    out = []
    for home, other, inbound in ((importer, exporter, True), (exporter, importer, False)):
        for partner, via in m.pacts.get(home, {}).items():
            if other == partner or other in m.pacts:
                continue
            crossing = (home, *via, partner)
            for cost, port, leg in railway(m, home, partner, via, c, inbound):
                pairs = m._port_pairs(other, partner, mode) if inbound else m._port_pairs(partner, other, mode)
                for _, src, dst in [p for p in pairs if p[2 if inbound else 1] == port][:2]:
                    far = m.network.feeder(src if inbound else dst, c, inbound)
                    sea = m.network.sea(src, dst, mode, closed_passages) if closed_passages else m.network.sea(src, dst, mode)
                    if not far or not sea:
                        continue
                    toll = TOLL * RAIL * cost
                    hosts = [(partner, .5), *((x, .5 / len(via)) for x in via)] if via else [(partner, 1.)]
                    route = {**sea, "id": f"{sea['id']}/pact/{home}/{c}", "pact": {
                        "home": home, "inbound": inbound, "nations": (home, other, partner, *via), "hosts": hosts, "toll": toll, "rail": RAIL * cost,
                        "pairs": [tuple(sorted(p)) for p in zip(crossing, crossing[1:])]}}
                    out.append((route, far, leg) if inbound else (route, leg, far))
    return out


def price(route, asked, freight):
    """The toll replaces the ordinary rail charge. Goods going out carry it in their price, goods coming in in their freight."""
    pact = route.get("pact")
    if not pact:
        return asked, freight
    freight -= pact["rail"]
    return (asked, freight + pact["toll"]) if pact["inbound"] else (asked + pact["toll"], freight)


def guest_port(route):
    return route["to_port" if route["pact"]["inbound"] else "from_port"]


def limits(m, month, route, importer, c):
    """Room on every border the train crosses, and none at all once two nations on the way are at war."""
    pact = route.get("pact")
    if not pact:
        return []
    nations = pact["nations"]
    if any(m.diplomacy.stance(a, b, m.current_month) == "war" for i, a in enumerate(nations) for b in nations[i + 1:]):
        return [(0, "Transit pact suspended by war")]
    port = guest_port(route)
    room = [(GUESTS * m.network.ports[port]["monthly_tonnes"] - m.lane_used[m.current_month, port, "guests"], "Port handling capacity")]
    return room + [(m.border_capacity(p) - month.corridor[p] - kept(m, p, m.border_capacity(p), m.current_month, importer, c), "Land corridor capacity") for p in pact["pairs"]]


def lane(m, importer, c):
    """The kept room a cargo may use, or None if it is not a landlocked nation's own purchase."""
    return None if importer not in m.pacts else m.kind[c] if m.kind[c] in ("food", "fuel") else "goods"


def kept(m, place, size, n, importer, c):
    """Room on a border or in a port that this cargo may not take."""
    if not active(m) or crowding.free_now(m, n):
        return 0
    shares, own = TRAINS if place in m.lanes else QUAY if place in m.quays else {}, lane(m, importer, c)
    return sum(max(0, held(m.lane_used, m.current_month, place, k, share * size, UNUSED) - m.lane_used[n, place, k]) for k, share in shares.items() if k != own)


def book(m, importer, c, places, quantity):
    own = lane(m, importer, c) if active(m) else None
    if own:
        for n, place in places:
            m.lane_used[n, place, own] += quantity


def freight_toll(route):
    """Part of the quoted freight that belongs to the railways rather than to the ship."""
    pact = route.get("pact")
    return pact["toll"] if pact and pact["inbound"] else 0


def settle(m, month, route, quantity):
    """Pay the partners and take up room on the borders. Returns the foreign money paid."""
    pact = route.get("pact")
    if not pact:
        return 0
    for p in pact["pairs"]:
        month.corridor[p] += quantity
    m.lane_used[m.current_month, guest_port(route), "guests"] += quantity
    paid = 0
    for host, share in pact["hosts"]:
        q = m.transfer(month, "foreign_handling", (pact["home"], "fx"), (host, "fx"), quantity * pact["toll"] * share)
        m.tolls[host] = m.tolls.get(host, 0) + q
        paid += q
    return paid


def yearly(m):
    out = {r: round(q) for r, q in m.tolls.items()}
    m.tolls.clear()
    return out


# ---- resources

def resources(world_map):
    e = world_map["economy"]
    ids = {n["name"]: n["id"] for n in e["nations"]}
    working = [s for s in e["sites"] if s["status"] == "operating"]
    for name, (province, goods) in FORESTS.items():
        s = next(s for s in working if s["realm_id"] == ids[name] and s.get("province") == province and s["products_tonnes_year"].get("timber"))
        have, more = s["products_tonnes_year"], {c: q * 1000 for c, q in goods.items()}
        worked, possible = world.land(s)
        needed = worked * (1 + sum(more.values()) / sum(have.values()))
        if needed > possible:
            raise ValueError(f"{province} has no room for that much forestry")
        s["production_basis"]["worked_hectares"], s["development"] = needed, needed / possible
        for c, q in more.items():
            have[c] = have.get(c, 0) + q
        s["production_tonnes_year"] = have["timber"]
    for name, kilotonnes in QUARRIES.items():
        host = max((s for s in working if s["realm_id"] == ids[name] and s.get("region_class") == "geological"), key=lambda s: s.get("development", 0))
        new = copy.deepcopy(host)
        new.update(id=f"QUARRY-{ids[name]}", source_site_id=None, commodity="marble", products_tonnes_year={"marble": kilotonnes * 1000},
                   production_tonnes_year=kilotonnes * 1000, site_name=f"{host['province']} \u00b7 Marble quarries", profile="Marble site",
                   placement_reason="Approved quarries, 22 December 2026.")
        e["sites"].append(new)
    for name, factor in MINES.items():
        for s in working:
            if s["realm_id"] == ids[name] and s.get("region_class") == "geological":
                for c in s["products_tonnes_year"]:
                    s["products_tonnes_year"][c] *= factor
                s["production_tonnes_year"] *= factor
