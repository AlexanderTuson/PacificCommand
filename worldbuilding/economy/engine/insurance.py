"""New 1942, step 5, part 3: insurance. Suravena, with Aravela as its smaller rival, insures the world's sea cargo.

Two features, each with its own switch. insurance needs "lenders"; war_risks needs "insurance" and "war".
  insurance   premiums on sea cargo go to insurers instead of the ship's owner. Storms and accidents sink a small
              share of every cargo, and the insurers pay its owner what it cost
  war_risks   war sinks more. Premiums follow the danger, for neutrals near a war as well, up to a limit. Owners of
              ships in a war insure those too. An insurer that cannot pay turns to the others, and can fail

An insurer keeps a reserve. Part is ready money and the rest is placed with a banking center, which lends it on.
Clerks and agents are paid at home, and so is any profit above the reserve.

Nothing here creates money. Premiums, claims and profits move through Market.transfer.
"""
from collections import Counter

import levers
import living
from warfighting_reform import on

# Opening share of the world's insurance. Suravena is the old home of the trade and firms gather there; Aravela lives by the sea.
INSURERS = {"Suravena": 80, "Aravela": 20}
CAPITAL = 100e6        # opening reserves of all insurers, taken from the old clearing bank's idle money
CAPITAL_LIMIT = .15    # most of that bank's money they may take
STORMS = .006          # share of a sea cargo lost in peace
COSTS = .15            # share of premiums that pays clerks and agents
RESERVE = 8            # reserve an insurer wants, in months of premiums
PAYOUT = .25           # share of the money above that reserve sent home each month
READY = 3              # ready money an insurer keeps, in months of claims
LEARN = .05            # how fast an insurer's idea of a normal month moves
FRIENDSHIP = .03       # extra business for each point of friendship between insurer and client
SHARED = .40           # share of every risk that insurers pass on to each other

WAR_LOSS = .010        # share of a cargo sunk when its buyer, seller or carrier is in heavy fighting
NEAR = .30             # danger for neutral cargo passing a nation at war, against that
NEAR_KM = 500          # how close a ship must pass to be in danger
WORRY = .20            # danger insurers see in a nation that has mobilized, against one at war
LOAD = 1.3             # war premium against the loss insurers expect
HULL_LOAD = 1.15       # the same for ships
SHIP_LEARN = .30       # how fast insurers notice that more or fewer ships are sinking
LIMIT = .10            # highest war premium, as a share of the cargo's value
HARD = .50             # most that premiums rise when insurers' reserves run low
LOW = .80              # reserves, against what insurers want, below which that starts
TRUST = 60             # months for clients to trust a failed insurer fully again

POOL = ("insurers", "premiums")   # premiums of the month before they are shared out


def dial(m, name):
    return m.config.get("modern_settings", {}).get("insurance_" + name, globals()[name])


def active(m):
    return on(m, "insurance")


def risky(m):
    return on(m, "war_risks")


def house(r):
    return "insurer:" + r


def purse(r):
    return house(r), "funds"


def open_insurance(m):
    from modern_economy import WORLD_BANK
    if not on(m, "lenders"):
        raise ValueError("Insurance needs the feature 'lenders'")
    if risky(m) and not on(m, "war"):
        raise ValueError("War risks need the feature 'war'")
    ids = {row["name"]: r for r, row in m.realms.items()}
    m.insurers = {ids[name]: share for name, share in INSURERS.items() if name in ids}
    whole = sum(m.insurers.values())
    capital = min(dial(m, "CAPITAL"), dial(m, "CAPITAL_LIMIT") * m.cash[WORLD_BANK])
    m.usual_premiums, m.usual_claims = Counter(), Counter()
    for r, share in m.insurers.items():
        q = round(capital * share / whole, 2)
        m.cash[WORLD_BANK] = round(m.cash[WORLD_BANK] - q, 2)
        m.cash[purse(r)] = q
        m.usual_premiums[r] = q / dial(m, "RESERVE")
        m.usual_claims[r] = m.usual_premiums[r] / 2
    m.cash[POOL] = 0
    m.premiums, m.claims = Counter(), Counter()        # this month: client -> money; (client, account) -> money
    m.insurer_failed, m.insurer_events = {}, []
    m.insurance_year, m.near_war, m.ship_risk = Counter(), {}, Counter()
    m.sea_news = 0, [{}, {}], 1       # month, who is fighting, and how full insurers' reserves are


# ---- danger at sea

def passes(m, route, r):
    """Whether a route comes close to a port of this nation."""
    key = route["id"], r
    if key not in m.near_war:
        from shapely.geometry import LineString, Point
        line, width = LineString(route["path"]), m.network.width
        m.near_war[key] = any(line.distance(Point(x + shift, y)) * m.network.km <= dial(m, "NEAR_KM") for p in m.network.ports.values() if p["realm"] == r
                              for x, y in [p["point"]] for shift in (-width, 0, width))
    return m.near_war[key]


def fighting(m):
    """How hard each nation fights this month, and the same with mobilized nations counted a little."""
    if m.sea_news[0] != m.current_month:
        import war
        real = {r: war.heat(m, r, m.current_month) for r in m.realms}
        feared = {r: q or dial(m, "WORRY") * (m.level[r] == "mobilized") for r, q in real.items()}
        m.sea_news = m.current_month, [{r: q for r, q in rows.items() if q > 0} for rows in (real, feared)], cover(m)
    return m.sea_news[1]


def danger(m, route, parties, worry=False):
    """Share of a sea cargo that war is expected to sink. With worry, nations about to fight count a little."""
    if not (risky(m) and m.war):
        return 0
    fight = fighting(m)[worry]
    if not fight:
        return 0
    worst = max([q for r, q in fight.items() if r in parties] + [dial(m, "NEAR") * q for r, q in fight.items() if r not in parties and passes(m, route, r)], default=0)
    return dial(m, "WAR_LOSS") * worst


def cover(m):
    """All insurers' reserves against what they want."""
    return sum(wealth(m, r) for r in m.insurers) / max(1, sum(target(m, r) for r in m.insurers))


def rate(m, route, exporter, importer, usual):
    """Premium as a share of the value of cargo and freight."""
    if not active(m) or route["mode"] == "land" or not risky(m):
        return usual
    fighting(m)
    short = max(0, 1 - m.sea_news[2] / dial(m, "LOW"))
    return usual * (1 + dial(m, "HARD") * short) * levers.dearer_cover(m, importer) + min(dial(m, "LIMIT"), dial(m, "LOAD") * danger(m, route, (exporter, importer), True))


def insured(m, route):
    return active(m) and route["mode"] != "land"


def account(m, importer, amount):
    """A premium has been paid into the pool."""
    m.premiums[importer] += amount


def arrive(m, row):
    """Tonnes of a cargo that reach port. The owner claims the rest."""
    if not active(m):
        return row["tonnes"]
    route = m.network.routes[row["route"]]
    if route["mode"] == "land":
        return row["tonnes"]
    share = min(.5, dial(m, "STORMS") * living.sea(m) + danger(m, route, (row["from"], row["to"], row["carrier"])))
    lost = int(row["tonnes"] * share * 100_000) / 100_000
    if lost <= 0:
        return row["tonnes"]
    row["lost"] = lost
    value = (row["supplier"] + row["freight_abroad"] + row["insurance"]) * lost / row["tonnes"]
    m.claims[row["to"], "estates_firms"] += value
    m.insurance_year["sunk"] += value
    return row["tonnes"] - lost


def insure_ships(m, month, n):
    """Shipowners at war insure their ships at the rate insurers have lately seen them sink. What is not paid for is not covered."""
    import war
    for r in m.realms:
        sunk = war.dial(m, "CARGO_LOST") * war.heat(m, r, n)
        guess = max(m.ship_risk[r], dial(m, "WORRY") * war.dial(m, "CARGO_LOST") * (m.level[r] != "peace"))
        m.ship_risk[r] += dial(m, "SHIP_LEARN") * (sunk - m.ship_risk[r])
        due = sum(m.profiles[r]["merchant_payload"].values()) * war.CARGO_PRICE * guess * dial(m, "HULL_LOAD")
        if due < 100:
            continue
        paid = m.transfer(month, "ship_insurance", (r, "merchants"), POOL, due)
        m.premiums[r] += paid
        if sunk:
            lost = sum(m.profiles[r]["merchant_payload"].values()) * war.CARGO_PRICE * sunk
            m.insurance_year["sunk"] += lost
            m.claims[r, "merchants"] += lost * paid / due


# ---- the insurers

def deposits(m, r):
    return sum(q for (saver, _), q in m.deposits.items() if saver == house(r))


def wealth(m, r):
    return m.cash[purse(r)] + deposits(m, r)


def target(m, r):
    return dial(m, "RESERVE") * m.usual_premiums[r]


def trust(m, r):
    if r not in m.insurer_failed:
        return 1
    return min(1, .1 + .9 * (m.current_month - m.insurer_failed[r]) / dial(m, "TRUST"))


def split(m, client, n):
    """Which insurers serve a client, as shares of its business. None serves a nation its own is fighting.
    If all of them refuse on purpose the client has no cover."""
    open_to = {r: share * trust(m, r) for r, share in m.insurers.items() if r == client or m.diplomacy.stance(r, client, n) != "war"}
    if not open_to:
        open_to = dict(m.insurers)
    open_to = {r: q for r, q in open_to.items() if not levers.refuses_cover(m, r, client)}
    if not open_to:
        return {}
    first = {r: q * max(.1, 1 + dial(m, "FRIENDSHIP") * (m.diplomacy.score(r, client, n) if r != client else 0)) for r, q in open_to.items()}
    a, b, shared = sum(first.values()), sum(open_to.values()), dial(m, "SHARED")
    return {r: (1 - shared) * first[r] / a + shared * open_to[r] / b for r in open_to}


def draw(m, month, r, amount):
    """Take money back from the banks when the ready money is not enough."""
    short = amount - m.cash[purse(r)]
    for key in [k for k, q in m.deposits.items() if k[0] == house(r) and q > 0]:
        if short > 0:
            back = m.transfer(month, "insurer_withdrawal", (("bank:" + key[1]), "reserves"), purse(r), min(short, m.deposits[key]))
            m.deposits[key] -= back
            short -= back
    return max(0, short)


def bank_of(m, r):
    return r if r in m.centers else max(m.centers, key=m.centers.get)


def close_month(m, month, n):
    """Share out the month's premiums, pay the claims, send home the profit and place the rest."""
    if not active(m):
        return
    if risky(m):
        insure_ships(m, month, n)
    shares = {client: split(m, client, n) for client in {*m.premiums, *(r for r, _ in m.claims)}}
    got, due = Counter(), {r: {} for r in m.insurers}
    for client, q in m.premiums.items():
        if not shares[client]:
            m.transfer(month, "insurance_claim", POOL, (client, "estates_firms"), q)    # nobody insures it: the money stays with the owners
        for r, share in shares[client].items():
            got[r] += q * share
    for (client, where), q in m.claims.items():
        for r, share in shares[client].items():
            due[r][client, where] = q * share
    for r in m.insurers:
        got[r] = m.transfer(month, "premium_share", POOL, purse(r), got[r])
        m.insurance_year[r, "premiums"] += got[r]
    for r in m.insurers:
        bill = sum(due[r].values())
        short = draw(m, month, r, bill)
        if short > 1:
            short = help_out(m, month, r, short)
        part = 1 - short / bill if short > 1 else 1
        for (client, where), q in due[r].items():
            paid = m.transfer(month, "insurance_claim", purse(r), (client, where), q * part)
            m.insurance_year[r, "claims"] += paid
            m.insurance_year[client, "claimed"] += paid
        if short > 1:
            m.insurance_year["unpaid"] += short
            again = n - m.insurer_failed.get(r, -99) <= 12     # still the same failure
            m.insurer_failed[r] = n
            if not again:
                m.insurer_events.append({"month": n, "what": "insurer failure", "nation": r, "unpaid": round(short)})
        learn = dial(m, "LEARN")
        m.usual_premiums[r] += learn * (got[r] - m.usual_premiums[r])
        m.usual_claims[r] += learn * (bill - m.usual_claims[r])
        home = min(m.cash[purse(r)], dial(m, "COSTS") * got[r])
        home += max(0, wealth(m, r) - home - target(m, r)) * dial(m, "PAYOUT")
        draw(m, month, r, home)
        m.insurance_year[r, "kept"] += m.transfer(month, "insurance_profit", purse(r), (r, "merchants"), home)
        spare = m.cash[purse(r)] - dial(m, "READY") * m.usual_claims[r]
        if spare > 1000:
            center = bank_of(m, r)
            m.deposits[house(r), center] += m.transfer(month, "insurer_deposit", purse(r), ("bank:" + center, "reserves"), spare)
    m.premiums.clear()
    m.claims.clear()


def help_out(m, month, r, short):
    """The other insurers cover a claim too large for one of them, from what they hold above half their reserve."""
    if not risky(m):
        return short
    spare = {q: max(0, wealth(m, q) - .5 * target(m, q)) for q in m.insurers if q != r}
    whole, need = sum(spare.values()), short
    for q, room in spare.items():
        if room > 0:
            want = min(room, need * room / whole)
            draw(m, month, q, want)
            sent = m.transfer(month, "reinsurance", purse(q), purse(r), want)
            m.insurance_year[q, "helped"] += sent
            short -= sent
    return max(0, short)


def yearly(m):
    events, m.insurer_events = m.insurer_events, []
    out = {"insurers": {r: {"reserve": round(wealth(m, r)), "wanted": round(target(m, r)), "ready": round(m.cash[purse(r)]),
                            **{k: round(m.insurance_year[r, k]) for k in ("premiums", "claims", "kept", "helped")}} for r in m.insurers},
           "claimed": {r: round(m.insurance_year[r, "claimed"]) for r in m.realms if m.insurance_year[r, "claimed"]},
           "sunk": round(m.insurance_year["sunk"]), "unpaid": round(m.insurance_year["unpaid"]), "cover": round(cover(m), 3), "events": events}
    m.insurance_year.clear()
    return out
