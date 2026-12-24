"""New 1942, step 5, part 2: default. Switched on by the feature "defaults"; needs "lenders".

  late      after three months of missed interest nobody lends (banks.py)
  default   after six months payments stop, old war debts included, and luxury imports stop with them
  deal      about a year later, and never during a war, the lenders cut the debt to what the nation can carry, lower
            its interest and stretch it out. They add a restart loan, because a nation that cannot buy coal never pays
  after     five years with a little trade credit and nothing else, and dearer loans for ten. The nation pledges its
            customs income, so lenders are paid before new imports. A second restart loan is half the first, and so on

Lenders really lose what they give up. Banking centers hold back part of their interest against bad loans. When that and
their capital are gone, their home nation puts in what it can spare, and savers lose the rest. If that is a large part of
their savings the center has failed, and savers trust it less for years.

Nothing here creates money. A cut removes a claim; the restart loan moves through Market.transfer.
"""
import currency
from warfighting_reform import on

AFTER = 6            # months of missed interest that make a default
TALKS = 12           # months from default to a deal
CARRY = 1.25         # debt a nation can carry after a deal, in years of what it earns abroad
MOST_CUT = .60       # most lenders ever give up in one deal
DEAL_RATE = .05      # yearly interest on what is left
RESTART = 4          # restart loan, in months of what the nation earns abroad
RESTART_RATE = .07
SHUT = 60            # months after a deal with trade credit only
SHUT_CREDIT = .50    # share of the usual trade credit a nation gets in that time
SCAR, SCAR_LIFE = .25, 120   # extra risk lenders see after a deal, fading over this many months
AGAIN = .50          # size of each further restart loan against the one before
THIN = .12           # capital, against its savers' money, below which a banking center keeps its profit
THIN_RATE = .035     # most interest a year it pays savers until then
FAILURE = .05        # part of their money savers must lose at once for it to count as a failed bank
HOME_HELP = .30      # most of its treasury a nation puts into its own banks in one month
DISTRUST = 60        # months for savers to trust a failed center fully again


def dial(m, name):
    return m.config.get("modern_settings", {}).get("defaults_" + name, globals()[name])


def active(m):
    return on(m, "defaults")


def open_defaults(m):
    if not on(m, "lenders"):
        raise ValueError("Default needs the feature 'lenders'")
    m.default_since = {}    # nation -> month its payments stopped
    m.deal_month = {}       # nation -> month of its last deal
    m.bank_failed = {}      # center -> month it last failed
    m.deals = {}            # nation -> how many deals it has made
    m.debt_events = []


def in_default(m, r):
    return r in getattr(m, "default_since", ())


def shut_out(m, r, n):
    """Only trade credit: the years after a deal."""
    return active(m) and r in m.deal_month and n < m.deal_month[r] + dial(m, "SHUT")


def pledged(m, r, n):
    """Lenders are paid before new imports for ten years after a deal."""
    return active(m) and r in m.deal_month and n < m.deal_month[r] + dial(m, "SCAR_LIFE")


def scar(m, r, n):
    if not active(m) or r not in m.deal_month:
        return 0
    return dial(m, "SCAR") * max(0, 1 - (n - m.deal_month[r]) / dial(m, "SCAR_LIFE"))


def trust(m, center, n):
    """How readily savers use a banking center: little right after it failed."""
    if not active(m) or center not in m.bank_failed:
        return 1
    return min(1, .1 + .9 * (n - m.bank_failed[center]) / dial(m, "DISTRUST"))


def capital(m, center):
    """What a center owns beyond what it owes its savers, and what it owes them."""
    import banks
    placed = sum(q for (_, c), q in m.deposits.items() if c == center)
    return m.cash[banks.vault(center)] + sum(q for k, q in m.loans.items() if k[0] == banks.bank(center)) - placed, placed


def thin(m, center):
    if not active(m):
        return False
    own, placed = capital(m, center)
    return own < dial(m, "THIN") * placed


def record(m, n, what, r, **more):
    m.debt_events.append({"month": n, "what": what, "nation": r, **{k: round(v, 3) for k, v in more.items()}})


def start_month(m, month, n):
    """New defaults, then the deals that are ready."""
    import banks
    if not active(m):
        return
    for r in m.realms:
        if r in m.default_since:
            if n >= m.default_since[r] + dial(m, "TALKS") and not banks.enemies(m, r, n):
                deal(m, month, n, r)
        elif m.late[r] >= dial(m, "AFTER"):
            m.default_since[r] = n
            record(m, n, "default", r, owed=banks.owed(m, r), years=banks.owed(m, r) / banks.earnings(m, r))


def deal(m, month, n, r):
    import banks
    keys = [k for k, q in m.loans.items() if k[1] == r and q + m.arrears[k] > 0]
    claims = sum(m.loans[k] + m.arrears[k] for k in keys)
    other = banks.owed(m, r) - claims
    room = dial(m, "CARRY") * banks.earnings(m, r) - other
    left = max((1 - dial(m, "MOST_CUT")) * claims, min(claims, room))
    kept = left / claims if claims else 1
    for lender, _, kind in keys:
        old = lender, r, kind
        full = m.loans.pop(old) + m.arrears.pop(old, 0)
        rate = min(m.loan_rate[old], dial(m, "DEAL_RATE"))
        q = full * kept
        if q > 0:
            # Trade credit and bonds from one lender become one new bond.
            m.loan_rate[lender, r, "settled"] = rate
            m.loans[lender, r, "settled"] += q
        m.bank_year[lender.removeprefix("bank:"), "lost"] += full - q
    for k in [k for k in m.loans if k[1] == r and k[2] == "settled"]:
        new = k[0], r, "bond"
        m.loans[new] = m.loans.pop(k)
        m.loan_rate[new] = m.loan_rate.pop(k)
    m.default_since.pop(r)
    m.deal_month[r], m.late[r] = n, 0
    fresh = restart(m, month, n, r)
    m.deals[r] = m.deals.get(r, 0) + 1
    record(m, n, "deal", r, claims=claims, lost=claims - left, cut=1 - kept, restart=fresh)
    for center in m.centers:
        fail(m, month, n, center)


def restart(m, month, n, r):
    """Banks put in new money so the nation can buy fuel and materials, sell again and pay them."""
    import banks
    pools = {}
    for center in m.centers:
        placed = sum(q for (_, c), q in m.deposits.items() if c == center)
        spare = m.cash[banks.vault(center)] - banks.dial(m, "KEEP_LIQUID") * placed
        if spare > 1000 and banks.willing(m, center, r, n):
            pools[center] = spare
    want = min(dial(m, "RESTART") * dial(m, "AGAIN") ** m.deals.get(r, 0) * banks.earnings(m, r) / 12, .5 * sum(pools.values()))
    given = 0
    for center, pool in pools.items():
        key = banks.bank(center), r, "bond"
        got = m.transfer(month, "bank_loan", banks.vault(center), (r, "crown"), want * pool / sum(pools.values()))
        if got > 0:
            m.loan_rate[key] = (m.loans[key] * m.loan_rate.get(key, 0) + got * dial(m, "RESTART_RATE")) / (m.loans[key] + got)
            m.loans[key] += got
            given += got
    m.bank_year[r, "borrowed"] += given
    return given


def fail(m, month, n, center):
    """A center whose capital is gone turns to its home nation, and then to its savers."""
    import banks
    own, placed = capital(m, center)
    if own >= -1 or placed <= 0:
        return
    spare = max(0, m.cash[center, "fx"] - .70 * currency.reserve_target(m, center))
    help_ = m.transfer(month, "bank_rescue", (center, "crown"), banks.vault(center), min(-own, spare, dial(m, "HOME_HELP") * m.cash[center, "crown"] * m.rate[center]))
    own += help_
    m.bank_year[center, "rescued"] += help_
    if own >= -1:
        return
    part = max(0, 1 + own / placed)
    for key in [k for k in m.deposits if k[1] == center]:
        m.bank_year[key[0], "lost"] += m.deposits[key] * (1 - part)
        m.deposits[key] *= part
    if -own / placed >= dial(m, "FAILURE"):
        m.bank_failed[center] = n
        record(m, n, "bank failure", center, savers_lost=-own, share=-own / placed, helped=help_)


def yearly(m):
    events, m.debt_events = m.debt_events, []
    return {"events": events, "in_default": dict(m.default_since), "deals": dict(m.deal_month),
            "capital": {c: round(capital(m, c)[0]) for c in m.centers}}
