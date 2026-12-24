"""1940s economy, stage 2: keep money circulating so nations can feed themselves and pay wages.

Switches go in warfighting_features beside the warfighting ones. Each works alone; none is on by default.
  payrolls   companies release idle cash when the nation's families have run out of it
  recycle    the world bank lends its idle reserves to nations whose money has drained away
  lifeline   emergency trade credit for food and fuel after the ordinary credit line is used up
  licensing  a nation short of money rations luxury and other optional imports, never food, fuel or factory inputs
  gold       newly mined gold is minted into new money; the only rule here that adds money to the world
  brake      as foreign debt climbs, loans shrink and cost more and optional imports are cut, long before the hard limit
  currency   every nation has its own floating money; see currency.py
  war_debts  nations open 1942 owing money from earlier wars; see new_1942.py
  prices     prices follow cost and scarcity; see free_market.py
  sellers    sellers serve the best offer first; see free_market.py
  posted     crude oil has one world price; see free_market.py
  families, factories, wages, investors   people and companies react to prices; see market_response.py
  careful, scale, docks   nobody overbuilds, big industries keep an edge, full ports grow; see careful_growth.py
  rulers     computer rulers who pull the levers themselves; see rulers.py
  dues, dredging, release   full harbors and straits cost more, are deepened, and waste no room; see crowding.py
  uses       materials go to builders, power stations, mines and other real users; see real_uses.py
  pacts      landlocked nations ship through their partners' ports; see pacts.py
  fashions   changing tastes and crazes for luxuries; see luxuries.py
  lenders, true_prices   named lenders replace free money and rescue loans; imports sell for what they cost; see banks.py
  defaults   nations that cannot pay stop, make a deal and lose their credit for years; see defaults.py
  means      families, investors and currencies follow what a nation earns abroad; see means.py
  insurance, war_risks   named insurers take the premiums and pay for what sinks; danger costs more; see insurance.py
  luck       weather, accidents, finds and storms from a world number; see living.py
  dynasties  royal families and great houses are born, marry and die; see dynasties.py
  relations  relationships change with history, culture, memory and trade; see relations.py
  levers     what a crown can do in peace, and its support at home; see levers.py
  war        armies grow, fight, use up equipment and cost money; see war.py
Everything except minted gold and money printed for a war moves through Market.transfer, so it cannot create cash.
"""
import banks
import currency
import new_1942
from warfighting_reform import on

MODERN_FEATURES = ("payrolls", "recycle", "lifeline", "licensing", "gold", "brake", "currency", "war_debts", "prices", "sellers",
                   "families", "factories", "wages", "investors", "careful", "scale", "docks", "uses", "pacts", "war", "fashions",
                   "lenders", "true_prices", "defaults", "means", "posted", "insurance", "war_risks",
                   "luck", "dynasties", "relations", "levers", "rulers", "dues", "dredging", "release")

# All cash figures are in months of the nation's service output.
FAMILY_CASH = .45      # what families need in hand for the month's trade to turn over
COMPANY_FLOOR = .50    # what companies always keep for wages and stock
RELEASE = .80          # share of the families' gap released each month
NORMAL_CASH = 2.7      # total national cash below which the world bank will lend
LOAN_CEILING = 3.0     # most a nation may owe the world bank in stability loans
LOAN_PACE = .25        # share of idle reserves lent each month
LOAN_INTEREST = .002
LIFELINE_CEILING = 4.2 # total trade debt allowed when the money buys food or fuel
BARE_CASH = 1.2        # national cash at which optional imports stop; they shrink steadily below NORMAL_CASH
MINT_SHARE = .70       # share of newly mined gold taken by the mints
MINT_ROYALTY = .25     # part of the mint's payment that goes to the treasury
BRAKE_START = 5        # foreign debt, in months of service output, at which lenders grow wary
BRAKE_FULL = 10        # debt at which caution is complete; also the most a nation can owe in total
BRAKE_LOANS = .75      # share of new lending withheld at full caution
WORLD_BANK = ("clearing_bank", "reserves")


def dial(m, name):
    """A setting above, unless this run overrides it with modern_settings."""
    return m.config.get("modern_settings", {}).get(name, globals()[name])


def base(m, r):
    return m.profiles[r]["services_value_month"]


def national_cash(m, r):
    return sum(m.cash[r, k] for k in ("households", "estates_firms", "crown", "merchants", "bank", "fx"))


def release_payrolls(m, month, r):
    """Idle company cash is paid out to families. It is saved profit, already taxed, so it is not taxed again."""
    homes, firms = (r, "households"), (r, "estates_firms")
    gap = dial(m, "FAMILY_CASH") * base(m, r) - m.cash[homes]
    idle = m.cash[firms] - dial(m, "COMPANY_FLOOR") * base(m, r)
    if gap <= 0 or idle <= 0:
        return 0
    return m.transfer(month, "retained_earnings_households", firms, homes, min(gap * dial(m, "RELEASE"), idle))


def idle_reserves(m):
    """World bank cash not needed to repay depositors or to cover ordinary trade credit."""
    claims = sum(m.campaign.clearing_deposits.values())
    unused = sum(max(0, m.campaign.opening_credit[r] - m.debt[r]) for r in m.realms)
    return max(0, m.cash[WORLD_BANK] - .30 * claims - .25 * unused)


def stability_loans(m, month):
    for r in m.realms:
        owed = m.stability_loans[r]
        if owed <= 0:
            continue
        crown = r, "crown"
        m.transfer(month, "stability_interest", crown, WORLD_BANK, owed * dial(m, "LOAN_INTEREST"))
        if currency.reserve_cover(m, r) > 1.2 if currency.active(m) else national_cash(m, r) > dial(m, "NORMAL_CASH") * 1.1 * base(m, r):
            m.stability_loans[r] -= m.transfer(month, "stability_repayment", crown, WORLD_BANK, min(owed * .02, m.cash[crown] * .25))
    want = {}
    for r in m.realms:
        room = dial(m, "LOAN_CEILING") * base(m, r) - m.stability_loans[r]
        if currency.active(m):
            # Foreign loans now fill an empty reserve. A shortage of home money is the central bank's business.
            room, short = room * min(1, m.rate[r]), .75 * currency.reserve_target(m, r) - m.cash[r, "fx"]
        else:
            short = dial(m, "NORMAL_CASH") * base(m, r) - national_cash(m, r)
        want[r] = (1 - dial(m, "BRAKE_LOANS") * strain(m, r)) * max(0, min(room, short))
    total, pool = sum(want.values()), idle_reserves(m) * dial(m, "LOAN_PACE")
    for r, q in want.items():
        if q > 0:
            m.stability_loans[r] += m.transfer(month, "stability_loan", WORLD_BANK, (r, "crown"), min(q, pool * q / total))


def lifeline(m, r, credit):
    """Extra trade credit for food and fuel only. The debt is real and carries normal interest."""
    if banks.active(m):
        return banks.emergency(m, r)
    spare = m.cash[WORLD_BANK] - .10 * sum(m.campaign.clearing_deposits.values())
    return max(0, min(spare, dial(m, "LIFELINE_CEILING") * base(m, r) - m.debt[r]) - credit)


def strain(m, r):
    """0 while foreign debt is comfortable, rising to 1 at the borrowing limit."""
    if banks.active(m):
        return banks.strain(m, r)
    if not on(m, "brake"):
        return 0
    owed = m.stability_loans[r] + m.debt[r] + sum(q for (_, b), q in m.development.foreign_bonds.items() if b == r) + new_1942.owed(m, r)
    start, full = dial(m, "BRAKE_START"), dial(m, "BRAKE_FULL")
    return max(0, min(1, (owed / base(m, r) - start) / (full - start)))


def optional_imports(m, r):
    """Share of its usual luxury and other optional imports a nation may still license."""
    if currency.active(m):
        return max(0, min(1, (currency.reserve_cover(m, r) - .2) / .6)) * (1 - strain(m, r))
    bare, normal = dial(m, "BARE_CASH"), dial(m, "NORMAL_CASH")
    return max(0, min(1, (national_cash(m, r) / base(m, r) - bare) / (normal - bare))) * (1 - strain(m, r))


def mint_gold(m, month):
    """The mint buys new gold at the reference price. The gold leaves the market and the money enters it."""
    for r in m.realms:
        key = r, "gold"
        q = min(month.production[key] * dial(m, "MINT_SHARE"), max(0, m.stocks[key]))
        q = int(q * 100_000) / 100_000
        value = round(q * m.anchor.get("gold", 0), 2)
        if value <= 0:
            continue
        royalty = round(value * dial(m, "MINT_ROYALTY"), 2)
        m.stocks[key] -= q
        month.procurement_used[key] += q
        if currency.active(m):
            # The central bank buys the gold with home money and adds it to the nation's foreign reserve.
            m.cash[r, "fx"] = round(m.cash[r, "fx"] + value, 2)
            m.foreign_money += value
            m.home_money[r] += value
        for actor, amount in (("crown", royalty), ("estates_firms", round(value - royalty, 2))):
            m.cash[r, actor] = round(m.cash[r, actor] + amount, 2)
        month.finance[r, "gold_minted_received"] += value
        m.opening_money += value
        m.minted += value


def start_month(m, month):
    if on(m, "recycle") and not banks.active(m):
        stability_loans(m, month)
