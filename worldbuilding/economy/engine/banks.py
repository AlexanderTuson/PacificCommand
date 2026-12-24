"""New 1942, step 5, part 1: real lenders. A nation that spends more than it earns borrows from somebody, by name, at a price.

Two features, each with its own switch. Both need "currency"; true_prices also needs "prices".
  lenders      ends the free money nations used to hand each other and the automatic rescue loans.
               Nations with foreign money to spare lend it to friends or place it in a banking center, which lends it on.
               Risky borrowers pay more and can be refused. Rivals never lend to each other
  true_prices  goods bought abroad are not sold at home for much less than they cost to bring in

Three kinds of loan: trade credit (months) and bonds (about fifteen years), kept here lender by lender, and a small
emergency fund that lends only for food and fuel once nobody else will. A lender is a nation or "bank:" and a nation.
A nation that cannot pay owes the missed interest as well and gets no new loans. What happens then is in defaults.py.

Nothing here creates money. Every loan, deposit and payment moves through Market.transfer.
"""
from collections import Counter

import currency
import defaults
import levers
from trade_policy import cool
from warfighting_reform import on

# Opening share of foreign banking. Approved 23 December 2026.
CENTERS = {"Suravena": 21, "Oravento": 15, "Vardburg": 12, "Samarvan": 11, "Talumara": 10, "Rakhthai": 9, "Savarene": 8, "Walim": 7, "Dunseol": 7}
OPENING_CAPITAL = .65      # part of the old clearing bank's money that becomes the capital of the banking centers
EMERGENCY = 1.0            # most the emergency fund lends a nation for food and fuel, in months of its service output
SAFE_RATE, WORST_RATE = .03, .12   # yearly interest for the safest and the riskiest borrower
MARGIN = .01               # yearly interest a banking center keeps for itself
DEBT_LIMIT = 2.5           # most a nation may owe abroad, in years of what it earns abroad
COMFORT = 1.15             # reserve, against what the nation wants, above which money is spare
LEND_PACE = .35            # share of the spare money placed each month
THROUGH_BANKS = .60        # share of it that goes to banking centers; the rest is lent straight to friends
KEEP_LIQUID = .10          # share of its deposits a center keeps ready
ONE_BORROWER = .25         # most of a center's money that one nation may owe it
BOND_LIFE, CREDIT_LIFE = 180, 5    # months over which bonds and trade credit are paid back
CREDIT_SHARE = .75         # trade credit a nation can have, in months of imports
FRIENDSHIP = .0015         # yearly interest taken off for each point of friendship
LATE_LIMIT = 3             # months of missed interest after which nobody lends
SERVICE = .15              # most of its foreign earnings a nation pays its lenders
PAIN = .70                 # how much a borrower holds back when loans are at their dearest
CRISIS = .30               # reserve cover below which a currency falls faster
QUOTE_PASS, IMPORT_PASS = .70, .80   # with real lenders, more of a currency's move reaches export prices and import prices
HOLD = .90                 # share of what an import cost that its home price must at least recover


def dial(m, name):
    return m.config.get("modern_settings", {}).get("banks_" + name, globals()[name])


def active(m):
    return on(m, "lenders")


def passed_on(m, name, usual):
    """How much of a currency's move reaches prices: more once nobody covers the gap for nothing."""
    return dial(m, name) if active(m) else usual


def bank(center):
    return "bank:" + center


def vault(center):
    return bank(center), "reserves"


def open_banks(m):
    from modern_economy import WORLD_BANK
    if not currency.active(m):
        raise ValueError("Banks need the feature 'currency'")
    ids = {row["name"]: r for r, row in m.realms.items()}
    m.centers = {ids[name]: share for name, share in CENTERS.items() if name in ids}
    m.loans, m.loan_rate = Counter(), {}     # (lender, borrower, kind) -> still owed, and its yearly interest
    m.deposits = Counter()                   # (saver, center) -> money placed there
    m.arrears = Counter()                    # interest missed on each loan, still owed
    m.late = Counter()                       # months in a row of missed interest
    m.bank_year = Counter()
    capital, total = m.cash[WORLD_BANK] * dial(m, "OPENING_CAPITAL"), sum(m.centers.values())
    for center, share in m.centers.items():
        q = round(capital * share / total, 2)
        m.cash[WORLD_BANK] = round(m.cash[WORLD_BANK] - q, 2)
        m.cash[vault(center)] = q
    if defaults.active(m):
        defaults.open_defaults(m)


# ---- how risky a nation looks

def earnings(m, r):
    """What a nation earns abroad in a year."""
    c = m.campaign
    return 12 * max(c.earnings_history[r], m.profiles[r]["opening_fx"] / 6 if getattr(m, "current_month", 1) <= 12 else 0, 1)


def owed(m, r):
    import new_1942
    return sum(q + m.arrears[k] for k, q in m.loans.items() if k[1] == r) + m.debt[r] + new_1942.owed(m, r)


def enemies(m, r, n):
    return [q for q in m.realms if q != r and m.diplomacy.stance(r, q, n) == "war"]


def risk(m, r, n, debt=None):
    """0 for the safest borrower. At 1 nobody lends."""
    debt = owed(m, r) if debt is None else debt
    empty = max(0, 1 - currency.reserve_cover(m, r))
    return .85 * debt / earnings(m, r) / dial(m, "DEBT_LIMIT") + .10 * empty + .15 * bool(enemies(m, r, n)) + .05 * min(3, m.late[r]) + defaults.scar(m, r, n)


def interest(m, danger):
    low, high = dial(m, "SAFE_RATE"), dial(m, "WORST_RATE")
    return low + (high - low) * max(0, min(1, danger)) ** 1.3


def strain(m, r):
    """How hard a nation must cut optional imports because of its debts: 0 in comfort, 1 when nobody lends."""
    if defaults.in_default(m, r):
        return 1
    return max(0, min(1, 2 * risk(m, r, m.current_month) - 1))


def willing(m, lender, r, n):
    """Friends and neutrals lend. Rivals do not, nor do close friends of a nation the borrower is fighting."""
    if lender == r or levers.refuses_loans(m, lender, r) or cool(m.diplomacy, lender, r, n) or m.diplomacy.stance(lender, r, n) in ("war", "hostile", "rival"):
        return False
    return not any(m.diplomacy.score(lender, q, n) >= 5 for q in enemies(m, r, n) if q != lender)


# ---- the month

def pay(m, month, category, borrower, lender, amount, kind):
    """A borrower pays a lender. Savers and banks receive foreign money their nation can use."""
    account = (borrower, "estates_firms" if kind == "credit" else "crown")
    return m.transfer(month, category, account, (lender, "reserves") if lender.startswith("bank:") else (lender, "households"), amount)


def serve_loans(m, month, n):
    """Interest first, then interest missed earlier, then the month's share of the loan.

    Lenders never get more than a set share of what the nation earns abroad: the rest buys food and the materials its
    factories need, without which it could never pay. Missed interest is still owed, but does not grow.
    """
    income, by = Counter(), {}
    for key, q in m.loans.items():
        if q > 0 and not defaults.in_default(m, key[1]):
            by.setdefault(key[1], []).append(key)
    for r, keys in by.items():
        keys = [k for k in keys if m.diplomacy.stance(k[0].removeprefix("bank:"), r, n) != "war"]
        purse = min(dial(m, "SERVICE") * earnings(m, r) / 12, max(0, m.cash[r, "fx"] - (0 if defaults.pledged(m, r, n) else .25) * currency.reserve_target(m, r)))
        due = sum(m.loans[k] * m.loan_rate[k] / 12 for k in keys)
        share = min(1, purse / due, .6 * m.cash[r, "crown"] * m.rate[r] / due) if due > 0 else 1
        missed = 0
        for k in keys:
            want = m.loans[k] * m.loan_rate[k] / 12
            got = pay(m, month, "loan_interest", r, k[0], want * share, k[2])
            income[k[0]] += got
            purse -= got
            m.arrears[k] += max(0, want - got)
            missed += max(0, want - got)
        m.late[r] = m.late[r] + 1 if missed > .10 * due + 1 else max(0, m.late[r] - 1)
        m.bank_year[r, "missed"] += missed
        if share < 1:
            continue
        for k in keys:
            if m.arrears[k] > 0 and purse > 0:
                got = pay(m, month, "loan_interest", r, k[0], min(purse, m.arrears[k]), k[2])
                m.arrears[k] -= got
                income[k[0]] += got
                purse -= got
        left = min(purse, max(0, m.cash[r, "fx"] - .40 * currency.reserve_target(m, r)))
        for k in keys:
            part = min(left, m.loans[k] / dial(m, "CREDIT_LIFE" if k[2] == "credit" else "BOND_LIFE"))
            part = pay(m, month, "loan_repaid", r, k[0], part, k[2])
            m.loans[k] -= part
            left -= part
    return income


def pay_savers(m, month, income):
    """Centers pass interest on to savers and keep a margin. What their own capital earned goes home."""
    for center in m.centers:
        got = income[bank(center)]
        if got <= 0:
            continue
        book = {k: q for k, q in m.loans.items() if k[0] == bank(center) and q > 0}
        lent = sum(book.values())
        rate = sum(q * m.loan_rate[k] for k, q in book.items()) / lent if lent else 0
        placed = {s: q for (s, c), q in m.deposits.items() if c == center and q > 0 and not levers.frozen(m, s, center)}
        total = sum(placed.values())
        passed = got * min(1, total / lent) * max(0, 1 - dial(m, "MARGIN") / rate) if rate else 0
        if defaults.thin(m, center):
            passed = min(passed, total * defaults.dial(m, "THIN_RATE") / 12)  # the rest covers bad loans
        for saver, q in placed.items():
            paid = m.transfer(month, "saver_interest", vault(center), (saver, "households" if saver in m.realms else "funds"), passed * q / total)
            m.bank_year[saver, "saved"] += paid
            got -= paid
        if defaults.thin(m, center):
            continue  # a weak center rebuilds its capital first
        m.bank_year[center, "margin"] += m.transfer(month, "bank_margin", vault(center), (center, "merchants"), got)


def spare_money(m, r):
    return max(0, m.cash[r, "fx"] - dial(m, "COMFORT") * currency.reserve_target(m, r))


def place(m, month, category, saver, target, amount):
    """Families and companies pay in home money; the foreign money leaves the nation's reserve."""
    sent, base = 0, m.profiles[saver]["services_value_month"]
    for account, keep in (("households", .45), ("estates_firms", .80)):
        room = max(0, m.cash[saver, account] - keep * base) * m.rate[saver]
        sent += m.transfer(month, category, (saver, account), target, min(amount - sent, room))
    return sent


def savers(m, month, n):
    """Spare foreign money first clears a nation's own debts. The rest is lent. Nations running short take savings back."""
    direct = {}
    for r in m.realms:
        gap = .70 * currency.reserve_target(m, r) - m.cash[r, "fx"]
        if gap > 0:
            for (saver, center), q in m.deposits.items():
                if saver == r and q > 0 and gap > 0 and not levers.frozen(m, saver, center):
                    back = m.transfer(month, "deposit_returned", vault(center), (r, "households"), min(gap, q))
                    m.deposits[saver, center] -= back
                    gap -= back
            continue
        spare = spare_money(m, r) * dial(m, "LEND_PACE")
        mine = sorted((k for k, q in m.loans.items() if k[1] == r and q > 0 and k[0] != bank(r)), key=lambda k: -m.loan_rate[k])
        for k in mine:
            if spare > 0 and r not in levers.rule(m, "holding") and not defaults.in_default(m, r) and m.diplomacy.stance(k[0].removeprefix("bank:"), r, n) != "war":
                part = pay(m, month, "loan_repaid", r, k[0], min(spare, m.loans[k], .3 * m.cash[r, "crown"] * m.rate[r]), k[2])
                m.loans[k] -= part
                spare -= part
        if spare <= 0 or mine and sum(m.loans[k] for k in mine) > .5 * spare:
            continue
        weight = {}
        for center, share in m.centers.items():
            if (center == r or willing(m, r, center, n)) and not levers.frozen(m, r, center):
                weight[center] = share * (1 + .1 * m.diplomacy.score(r, center, n) * (center != r)) * max(.1, 1 - risk(m, center, n)) * defaults.trust(m, center, n) * levers.confidence(m, center, n)
        through = spare * dial(m, "THROUGH_BANKS") if weight else 0
        for center, w in weight.items():
            m.deposits[r, center] += place(m, month, "savings_abroad", r, vault(center), through * w / sum(weight.values()))
        direct[r] = spare - through
    return direct


def wishes(m, n):
    """What each nation wants to borrow this month and may: a refill of its reserve and the hole its trade leaves."""
    want = {}
    for r in m.realms:
        danger = risk(m, r, n)
        if danger >= 1 or m.late[r] >= dial(m, "LATE_LIMIT") or defaults.in_default(m, r):
            continue
        hole = max(0, currency.reserve_target(m, r) - m.cash[r, "fx"]) * .5
        hole += max(0, -m.trade_balance[r]) * (currency.reserve_cover(m, r) < 1)
        hold_back = 1 - dial(m, "PAIN") * (interest(m, danger) - dial(m, "SAFE_RATE")) / (dial(m, "WORST_RATE") - dial(m, "SAFE_RATE"))
        room = max(0, dial(m, "DEBT_LIMIT") * earnings(m, r) - owed(m, r)) * .25
        if min(hole * hold_back, room) > 1000:
            want[r] = min(hole * hold_back, room)
    return want


def lend(m, month, n, want, direct):
    """Friends lend first, then the banking centers. Each spreads its money and follows its own politics."""
    lenders = [(r, r, q) for r, q in sorted(direct.items())]
    for center in m.centers:
        placed = sum(q for (_, c), q in m.deposits.items() if c == center)
        lenders.append((bank(center), center, max(0, m.cash[vault(center)] - dial(m, "KEEP_LIQUID") * placed)))
    credit = Counter()
    for (_, r, kind), q in m.loans.items():
        if kind == "credit":
            credit[r] += q
    # A borrower's wish is split among all the banks that would lend to it, by the money each has, so small banks get business too.
    offered = {r: sum(pool for name, home, pool in lenders if name != home and willing(m, home, r, n)) for r in want}
    share_out = None
    for name, home, pool in lenders:
        is_bank = name != home
        if is_bank and share_out is None:
            share_out = dict(want)
        total = pool + sum(q for k, q in m.loans.items() if k[0] == name)
        weight = {r: q * (1 + .15 * m.diplomacy.score(home, r, n)) * (1 - .5 * risk(m, r, n)) for r, q in want.items()
                  if q > 1000 and willing(m, home, r, n) and (is_bank or m.diplomacy.score(home, r, n) > 0 and not defaults.shut_out(m, r, n))}
        if pool < 1000 or not weight:
            continue
        everyone = sum(weight.values())
        for r, w in weight.items():
            q = min(want[r], pool * w / everyone)
            if is_bank:
                q = min(q, share_out[r] * pool / offered[r], max(0, dial(m, "ONE_BORROWER") * total - sum(m.loans[name, r, k] for k in ("credit", "bond"))))
            rate = max(.02, interest(m, risk(m, r, n)) - dial(m, "FRIENDSHIP") * m.diplomacy.score(home, r, n))
            shut = defaults.shut_out(m, r, n)
            short = min(q, max(0, dial(m, "CREDIT_SHARE") * (defaults.dial(m, "SHUT_CREDIT") if shut else 1) * m.campaign.import_history[r] - credit[r])) if is_bank else 0
            for kind, part in (("credit", short), ("bond", 0 if shut else q - short)):
                if part < 1:
                    continue
                target = r, "estates_firms" if kind == "credit" else "crown"
                got = m.transfer(month, "bank_loan", vault(home), target, part) if is_bank else place(m, month, "loan_abroad", home, target, part)
                key = name, r, kind
                if got > 0:
                    m.loan_rate[key] = (m.loans[key] * m.loan_rate.get(key, rate) + got * rate) / (m.loans[key] + got)
                    m.loans[key] += got
                    want[r] -= got
                    m.bank_year[r, "borrowed"] += got
                    credit[r] += got * (kind == "credit")


def start_month(m, month, n):
    income = serve_loans(m, month, n)
    pay_savers(m, month, income)
    defaults.start_month(m, month, n)
    direct = savers(m, month, n)
    want = levers.loan_wishes(m, wishes(m, n), n)
    lend(m, month, n, want, direct)
    levers.loans_made(m, want)
    for k in [k for k, q in m.loans.items() if q < 1 and m.arrears[k] < 1]:
        del m.loans[k]
        m.arrears.pop(k, None)


def emergency(m, r):
    """Food and fuel credit from the small fund that remains."""
    from modern_economy import WORLD_BANK
    return max(0, min(m.cash[WORLD_BANK], dial(m, "EMERGENCY") * m.profiles[r]["services_value_month"] - m.debt[r]))


def balanced(m):
    """Every banking center owns or has lent at least what savers placed with it."""
    return all(m.cash[vault(c)] + sum(q for k, q in m.loans.items() if k[0] == bank(c)) >= sum(q for (_, b), q in m.deposits.items() if b == c) - 1
               for c in m.centers)


# ---- true prices of imports

def recover_cost(m, r, c, aim):
    """The home price a trader needs: what imports cost to bring in, weighed by how much of the good is imported."""
    if not on(m, "true_prices") or (r, c) not in m.landed:
        return aim
    return max(aim, m.anchor[c] * HOLD * m.import_share[r, c] * m.landed[r, c])


# ---- reports

def yearly(m):
    n = m.current_month
    out = {"loans": [[a, b, kind, round(q), round(m.loan_rate[a, b, kind], 4)] for (a, b, kind), q in m.loans.items() if q > 1],
           "deposits": [[a, b, round(q)] for (a, b), q in m.deposits.items() if q > 1],
           "arrears": round(sum(m.arrears.values())),
           "vaults": {c: round(m.cash[vault(c)]) for c in m.centers}, "fund": round(m.cash["clearing_bank", "reserves"]),
           "nations": {r: {"owed": round(owed(m, r)), "years_of_earnings": round(owed(m, r) / earnings(m, r), 3), "risk": round(risk(m, r, n), 3),
                           "rate": round(interest(m, risk(m, r, n)), 4), "late": m.late[r],
                           "is_owed": round(sum(q for k, q in m.loans.items() if k[0] == r) + sum(q for (a, _), q in m.deposits.items() if a == r)),
                           **{k: round(m.bank_year[r, k]) for k in ("borrowed", "missed", "saved", "margin", "lost", "rescued")}} for r in m.realms},
           "balanced": balanced(m)}
    if defaults.active(m):
        out["defaults"] = defaults.yearly(m)
    m.bank_year.clear()
    return out
