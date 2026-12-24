"""New 1942, step 1: every nation has its own floating money. Switched on by the feature "currency".

Home money pays wages, shops and taxes and never leaves the country. Foreign money buys imports and repays
foreign loans; a nation keeps it in its "fx" account, which is now the national reserve. The world bank
also holds foreign money.

  rate       foreign money that one unit of home money buys; every nation opens at 1
  imports    the reserve pays the seller, and home companies pay the central bank for the foreign money
  exports    the reserve receives the payment, and the central bank pays home companies in home money
  loans      reach the borrower's reserve; the borrowing treasury receives home money for them

Foreign money can only be moved, never created, apart from newly mined gold. Home money is issued and
withdrawn by the central bank, which keeps the amount in step with national output.
"""
from collections import Counter

import levers
from warfighting_reform import on

HOME = ("households", "estates_firms", "crown", "merchants", "bank")
OPENING_SHARES = {"households": .85, "estates_firms": 1.7, "crown": .55, "merchants": .4}
# Payments for goods and services, with the home account that earns them.
TRADE = {"cargo": "estates_firms", "foreign_handling": "estates_firms", "freight": "merchants", "insurance": "merchants",
         "international_services": "merchants"}
INCOME = ("foreign_bond_interest", "stability_interest", "credit_interest", "development_interest", "war_debt_interest", "foreign_profit",
          "loan_interest", "saver_interest", "bank_margin", "insurance_claim", "insurance_profit", "ship_insurance")
LENDING = ("foreign_bond_sale", "commercial_clearing_subscription", "bank_clearing_subscription", "foreign_investment",
           "savings_abroad", "loan_abroad")

RATE_LIMIT = .01       # most a currency moves in a month
TRADE_PULL = .012      # monthly move when a nation's whole trade is one-sided
RESERVE_PULL = .003    # monthly move when reserves are empty, or double what is wanted
RATE_FLOOR, RATE_CEILING = .35, 2.5
RESERVE_MONTHS = 2     # reserve a nation wants, in months of imports
QUOTE_PASS = .40       # share of a currency's move that reaches its export prices; the rest changes sellers' profit
IMPORT_PASS = .70      # share of a currency's move that reaches the home price of imported goods
APPETITE = {"food": .15, "fuel": .25, "goods": .80, "luxury": 1.2}  # how strongly buyers respond
STEER = .25            # share of the gap in home money closed each month
FOOD = {"wheat", "rice", "fish", "livestock", "food"}
FUEL = {"coal", "oil", "refined", "gas"}


def dial(m, name):
    return m.config.get("modern_settings", {}).get(name, globals()[name])


def active(m):
    return on(m, "currency")


def open_currencies(m):
    from trade_economy import LUXURY
    m.luxury, m.rate = LUXURY, {r: 1. for r in m.realms}
    m.home_money = {r: home_total(m, r) for r in m.realms}
    m.opening_home = dict(m.home_money)
    m.foreign_money = foreign_total(m)
    m.trade_balance, m.trade_volume, m.import_share = Counter(), Counter(), Counter()
    m.output_index, m.first_output = {}, {}


def home_total(m, r):
    return sum(m.cash[r, k] for k in HOME)


def foreign_total(m):
    return sum(q for (r, k), q in m.cash.items() if r not in m.realms or k == "fx")


def reserve_target(m, r):
    history = m.campaign.import_history[r] if m.campaign else 0
    return max(.5 * m.profiles[r]["opening_fx"], dial(m, "RESERVE_MONTHS") * history, 1)


def reserve_cover(m, r):
    return m.cash[r, "fx"] / reserve_target(m, r)


def home_change(m, account, amount):
    """Issue or withdraw home money in one account. Returns what really changed."""
    before = m.cash[account]
    m.cash[account] = round(max(0, before + amount), 2)
    changed = m.cash[account] - before
    m.home_money[account[0]] += changed
    return changed


def exchange(m, month, category, origin, destination, amount):
    """Market.transfer when currencies are on. Payments that cross a border are stated in foreign money."""
    if amount <= 0 or origin == destination:
        return 0
    (a, from_account), (b, to_account) = origin, destination
    home_a, home_b = a in m.realms and from_account != "fx", b in m.realms and to_account != "fx"
    if a == b and a in m.realms:
        if home_a and not home_b:
            return 0  # home money cannot be turned into foreign money the nation has not earned
        if home_b and not home_a:
            amount = round(amount, 2)
            home_change(m, destination, amount)
        else:
            amount = round(min(amount, m.cash[origin]), 2)
            m.cash[origin] = round(m.cash[origin] - amount, 2)
            m.cash[destination] = round(m.cash[destination] + amount, 2)
        if amount > 0:
            month.finance[a, category + "_paid"] += amount
            month.finance[a, category + "_received"] += amount
        return amount
    source = (a, "fx") if home_a else origin
    room = m.cash[source]
    if home_a:
        if category in LENDING:
            room -= reserve_target(m, a)
        room = min(room, m.cash[origin] * m.rate[a])
    amount = round(min(amount, room), 2)
    if amount <= 0:
        return 0
    target = (b, "fx") if home_b else destination
    m.cash[source] = round(m.cash[source] - amount, 2)
    m.cash[target] = round(m.cash[target] + amount, 2)
    payer = TRADE.get(category, "merchants" if category.startswith("service_") else None)
    if home_a:
        home_change(m, origin, -amount / m.rate[a])
    elif payer and a in m.realms:
        # Importing companies pay for the goods and their freight; merchants pay for foreign services.
        services = category.startswith("service_") and m.cash[a, "merchants"] * m.rate[a] >= amount
        home_change(m, (a, "merchants" if services else "estates_firms"), -amount / m.rate[a])
    if home_b:
        home_change(m, destination, amount / m.rate[b])
    elif payer and b in m.realms:
        home_change(m, (b, payer), amount / m.rate[b])
    if a in m.realms:
        month.finance[a, category + "_paid"] += amount
        month.external[a, "out"] += amount
    if b in m.realms:
        month.finance[b, category + "_received"] += amount
        month.external[b, "in"] += amount
    return amount


def quote(m, r):
    """Export price of a nation's goods in foreign money, against their home price."""
    import banks
    return m.rate[r] ** banks.passed_on(m, "QUOTE_PASS", dial(m, "QUOTE_PASS"))


def import_cost(m, r, c):
    """Home price of a good against normal: imports cost more when home money has fallen."""
    return 1 + dial(m, "IMPORT_PASS") * m.import_share[r, c] * (1 / m.rate[r] - 1)


def appetite(m, r, c):
    """Change in what people want because imported goods became dearer or cheaper. Food barely moves."""
    kind = "food" if c in FOOD else "fuel" if c in FUEL else "luxury" if c in m.luxury else "goods"
    return 1 + m.import_share[r, c] * (min(1.8, m.rate[r] ** APPETITE[kind]) - 1)


def current_balance(month, r):
    """Earned abroad and spent abroad this month: goods, services and interest, but no loans or rescue payments."""
    got = paid = 0
    for (realm, k), q in month.finance.items():
        if realm != r:
            continue
        kind, _, side = k.rpartition("_")
        if kind in INCOME or kind in TRADE and kind != "international_services" or kind.startswith("service_"):
            got += q * (side == "received")
            paid += q * (side == "paid")
    return got, paid


def close_month(m, month, summaries):
    """Central banks steer the amount of home money, then every rate moves with the month's foreign earnings."""
    import banks
    import means
    import war
    for r in m.realms:
        for c in m.commodities:
            supply = month.imports[r, c] + month.production[r, c]
            if supply > 0:
                m.import_share[r, c] += .2 * (month.imports[r, c] / supply - m.import_share[r, c])
        output = summaries[r]["gdp"]
        m.first_output.setdefault(r, output)
        m.output_index[r] = .9 * m.output_index.get(r, output) + .1 * output
        gap = m.opening_home[r] * m.output_index[r] / m.first_output[r] - home_total(m, r)
        if war.active(m):
            gap += m.printed[r]   # the central bank does not take back what the crown printed for the war
        move = gap * dial(m, "STEER")
        held = home_total(m, r)
        for k in OPENING_SHARES:
            share = OPENING_SHARES[k] / 3.5 if move > 0 else m.cash[r, k] / max(1, held)
            changed = home_change(m, (r, k), move * share)
            month.finance[r, "central_bank_" + ("received" if changed > 0 else "paid")] += abs(changed)
        got, paid = current_balance(month, r)
        # A carrier serving its own importers is paid at home, so only cross-border freight is counted above.
        m.trade_balance[r] = .85 * m.trade_balance[r] + .15 * (got - paid)
        m.trade_volume[r] = .85 * m.trade_volume[r] + .15 * (got + paid) / 2
        pull = max(-1, min(1, m.trade_balance[r] / max(1, m.trade_volume[r])))
        cover = max(-1, min(1, reserve_cover(m, r) - 1))
        limit, drain = means.currency_dial(m, "RATE_LIMIT", dial(m, "RATE_LIMIT")), dial(m, "RESERVE_PULL")
        if banks.active(m) and cover < banks.dial(m, "CRISIS") - 1:
            limit, drain = 2 * limit, 4 * drain   # nobody fills an empty reserve for nothing any more
        step = max(-limit, min(limit, means.currency_dial(m, "TRADE_PULL", dial(m, "TRADE_PULL")) * pull + drain * cover))
        step += levers.interest_pull(m, r)
        if war.active(m):
            step -= war.weaker_money(m, r)
        m.rate[r] = max(RATE_FLOOR, min(RATE_CEILING, m.rate[r] * (1 + step)))
        summaries[r]["currency"] = {"rate": round(m.rate[r], 4), "home_money": round(home_total(m, r)), "balance": round(got - paid),
                                    "reserve_cover": round(reserve_cover(m, r), 3)}


def check(m):
    """Foreign money is conserved across the world and home money inside each nation."""
    slack = lambda q: max(1, abs(q) * 1e-7)
    if abs(foreign_total(m) - m.foreign_money) > slack(m.foreign_money):
        return False
    return all(abs(home_total(m, r) - m.home_money[r]) <= slack(m.home_money[r]) for r in m.realms) and min(m.cash.values()) >= -.01
