"""Opt-in fiscal and strategic capital reforms for the game economy.

warfighting_reform_stage: 0 original rules, 1 military pay first, 2 also installed electricity.
warfighting_features: independent switches, each testable alone on top of stage 1 or 2.
  circulation  merchants pay out realized monthly profit instead of hoarding it; owners pay income tax on it
  foreign_bonds  savers in surplus nations lend to friendly or neutral treasuries short of cash
  contracts    recurring ship, recruit and arsenal orders sized by tax income and national strategy
  industry     investment follows lines running full; small strategic lines grow by what was paid for
  exports      a small public order no longer cancels a nation's exports; arms inputs ship before bulk cement
  yards        several berths in large yards, and heavy slips that always add a real slip
All money moves through Market.transfer, so nothing here can create cash. Goods come out of stock.
"""
from collections import Counter
from math import floor

import arms
import levers
from modern_world import shares
from trade_policy import cool

FEATURES = ("circulation", "foreign_bonds", "contracts", "industry", "yards", "exports")
# Share of tax income each strategy commits to new ships, recruits and arsenals.
PROGRAM_SHARE = {"naval": .20, "continental": .18, "heavy_industry": .13, "technology": .13}
OTHER_SHARE = .09
# How that commitment is divided: ships, recruits, arsenal.
PROGRAM_MIX = {"naval": (.72, .06, .22), "continental": (.30, .30, .40)}
OTHER_MIX = (.50, .15, .35)
ARSENAL = {"military": .60, "explosives": .15, "refined": .15, "marine_engines": .10}
STRATEGIC = ("machine_tools", "marine_engines", "fabricated_steel", "military", "explosives", "electrical_equipment",
             "precision_instruments", "refined_copper", "motor_vehicles", "rail_equipment", *arms.GOODS)
YARD_MINIMUM = {"heavy_slip": 20_000_000, "yard_expansion": 8_000_000, "repair_yard": 4_000_000}
YARD_MONTHS = {"heavy_slip": 12, "yard_expansion": 8, "repair_yard": 8}
BERTH_INDEX = 5  # capacity index worked by one building berth


def stage(m):
    return int(m.config.get("warfighting_reform_stage", 0))


def on(m, feature):
    return feature in m.config.get("warfighting_features", ())


def policy(m, r):
    return m.config.get("industrial_policy", {}).get(r)


def monthly_revenue(m, r):
    """Smoothed tax income actually collected. Zero until the first month has closed."""
    return m.development.revenue[r]


def close_month(m, month):
    d = m.development
    for r in m.realms:
        got = sum(month.finance[r, k] for k in ("direct_tax_received", "enterprise_tax_received", "export_duty_received",
                                               "import_tariff_received", "commercial_business_tax_received"))
        d.revenue[r] = got if not d.revenue[r] else .85 * d.revenue[r] + .15 * got
        month.military_finance.setdefault(r, {}).update(
            foreign_bonds=sum(q for (_, b), q in d.foreign_bonds.items() if b == r), arsenal={c: round(q, 2) for (k, c), q in m.arsenal.items() if k == r and q > 0})


def foreign_bonds(m, month, number):
    """Recycle trade surpluses: idle household savings buy the bonds of treasuries that lack cash.

    A treasury may owe foreigners at most seven months of its national service output (under half of GDP). Every loan is recorded lender by lender, pays interest and is repaid from spare treasury cash.
    """
    import modern_economy as modern
    d = m.development
    wary = {r: modern.strain(m, r) for r in m.realms}
    for (lender, borrower), owed in list(d.foreign_bonds.items()):
        crown, homes = (borrower, "crown"), (lender, "households")
        if owed <= 0 or m.diplomacy.stance(lender, borrower, number) == "war":
            continue
        m.transfer(month, "foreign_bond_interest", crown, homes, owed * .003 * (1 + .5 * wary[borrower]))
        spare = max(0, m.cash[crown] - outlay_reserve(m, borrower) - appropriation(m, borrower))
        d.foreign_bonds[lender, borrower] -= m.transfer(month, "foreign_bond_repayment", crown, homes, min(owed * .012, spare * .25))
    owed = {r: sum(q for (_, b), q in d.foreign_bonds.items() if b == r) for r in m.realms}
    base = {r: p["services_value_month"] for r, p in m.profiles.items()}
    room = {}
    for r in m.realms:
        thin = max(0, 1 - m.cash[r, "households"] / (.35 * base[r]))
        if modern.currency.active(m):
            # Borrow abroad when the foreign reserve runs low, and less as falling money makes the debt heavier.
            thin = max(0, 1 - modern.currency.reserve_cover(m, r))
            base[r] *= min(1, m.rate[r])
        # Lenders look at the size of the economy, not at this month's taxes; otherwise one bad year
        # would close the market exactly when a nation needs it.
        room[r] = min(max(0, 7 * base[r] - owed[r]), thin * .12 * base[r]) * (1 - modern.dial(m, "BRAKE_LOANS") * wary[r])
    for lender in m.realms:
        idle = max(0, m.cash[lender, "households"] - .6 * base[lender]) * .12
        if idle < 1000:
            continue
        weight = {}
        for r, q in room.items():
            score = m.diplomacy.score(lender, r, number)
            if q > 1 and r != lender and not cool(m.diplomacy, lender, r, number) and m.diplomacy.stance(lender, r, number) not in ("war", "hostile", "rival"):
                weight[r] = q * (1 + .15 * score)
        total = sum(weight.values())
        for r, w in weight.items():
            q = m.transfer(month, "foreign_bond_sale", (lender, "households"), (r, "crown"), min(room[r], idle * w / total))
            d.foreign_bonds[lender, r] += q
            room[r] -= q


def berths(m, r):
    """Every building berth, best first. Only one berth of a tier-5 yard can take a capital ship."""
    if not on(m, "yards"):
        return [(tier, city, q) for tier, city, q in m.procurement.yards[r]]
    index = {p["id"]: p["capacity_index"] for p in m.economy["industries"] if p["commodity"] == "shipyard" and p["realm_id"] == r}
    rows = []
    for tier, city, q in m.procurement.yards[r]:
        rows.append((tier, city, q))
        rows += [(min(tier, 4), city, f"{q}#{i}") for i in range(2, int(index[q] / BERTH_INDEX + .5) + 1)]
    return sorted(rows, reverse=True)


def hull_cost(m, r, spec):
    goods, other = arms.hull(m, spec)
    return other + sum(q * m.prices[r, c] for c, q in goods.items())


def plan_programs(m, number, naval):
    """Keep affordable ship and recruit orders running. No order is started that tax income cannot carry."""
    if number == 1 or (number - 1) % 3:
        return
    for r, p in m.profiles.items():
        income, strategy = monthly_revenue(m, r), policy(m, r)
        budget = income * PROGRAM_SHARE.get(strategy, OTHER_SHARE) * levers.forces(m, r)
        ships, recruits, _ = PROGRAM_MIX.get(strategy, OTHER_MIX)
        orders = m.procurement.orders[r]
        active = [o for o in orders if o["completed"] < o["quantity"]]
        # Standing pay for a larger force must stay below 40% of tax income.
        payable = income * .40 - payroll(m, r) - 42_000 * sum(o["kind"] in naval for o in active)
        yards = berths(m, r)
        room = budget * ships - sum(hull_cost(m, r, naval[o["kind"]]) for o in active if o["kind"] in naval)
        def start(kind, quantity, cost):
            m.new_program += 1
            orders.append(dict(id=f"AUTO-{r}-{number}-{m.new_program}", name="Rolling national program", realm=r, kind=kind,
                               quantity=quantity, first_month=number, monthly_budget=cost, completed=0, funded=0,
                               work_months=0, spent=0., training=[], yard=None))
        for kind in ("capital", "escort"):
            spec = naval[kind]
            cost = hull_cost(m, r, spec)
            using = sum(o["kind"] in (("capital",) if kind == "capital" else naval) for o in active)
            limit = sum(y[0] >= spec["tier"] for y in yards)
            if kind == "capital":
                # One capital ship at a time per nation and at least half the ship money left for lighter hulls.
                limit = min(limit, 1)
                if room < cost * 2:
                    continue
            while using < limit and room >= cost * 1.1 and payable >= 42_000:
                start(kind, 1, cost * 1.35)
                active.append(orders[-1])
                using, room, payable = using + 1, room - cost, payable - 42_000
        if not any(o["kind"] == "army" for o in active):
            people = floor(min(p["army"] * .01, budget * recruits * 3 / 220, max(0, payable) / 2.4) / 100) * 100
            if people >= 200:
                start("army", people, budget * recruits)


def arsenal_wants(m, r):
    """Tonnes ordered this month for the national war reserve; stops at a year of peacetime use."""
    import war
    if war.first(m, r):
        return {}   # everything goes to the troops
    strategy = policy(m, r)
    budget = monthly_revenue(m, r) * PROGRAM_SHARE.get(strategy, OTHER_SHARE) * levers.forces(m, r) * PROGRAM_MIX.get(strategy, OTHER_MIX)[2]
    wants = {}
    for c, share in shares(m, arms.swap(m, ARSENAL, arms.ARSENAL)).items():
        if c not in m.anchor:
            continue
        need = m.demand.get((r, c), 0) * (1 if c in arms.goods(m) else .5)
        wants[c] = max(0, min(budget * share / m.prices[r, c], arms.reserve_order(m, c, 12 * need - m.arsenal[r, c])))
    return wants


def buy_arsenal(m, month, number):
    for r in m.realms:
        crown = r, "crown"
        for c, want in arsenal_wants(m, r).items():
            spare = m.stocks[r, c] - .35 * m.demand.get((r, c), 0)
            cash = max(0, m.cash[crown] - outlay_reserve(m, r, number, month))
            q = floor(max(0, min(want, spare, cash / m.prices[r, c])) * 1000) / 1000
            if q <= 0:
                continue
            m.transfer(month, "arsenal_procurement", crown, (r, "estates_firms"), q * m.prices[r, c])
            m.stocks[r, c] -= q
            month.procurement_used[r, c] += q
            m.arsenal[r, c] += q
            # The rest of the order stays open so this month's imports can fill it.
            month.procurement_orders[r, c] = max(0, month.procurement_orders[r, c] - q)


def release_arsenal(m, month, number):
    """A mobilized nation draws its war reserve before relying on factories and convoys."""
    import war
    for (r, c), held in list(m.arsenal.items()):
        p = m.profiles[r]
        mobilized = p["mobilization"] and p.get("mobilization_month", 1) <= number <= p.get("mobilization_end", m.periods)
        if held <= 0 or not (mobilized or war.first(m, r)):
            continue
        q = min(held, max(0, 1.5 * m.needs(r, c, number)[2] - m.stocks[r, c]))
        m.arsenal[r, c] -= q
        m.stocks[r, c] += q
        month.arsenal_release[r, c] += q


def slip_wanted(m, r):
    """Which nations pour concrete for capital ships, and how many slip projects each may finish."""
    strategy = policy(m, r)
    best = max((y[0] for y in m.procurement.yards[r]), default=0)
    limit = 2 if strategy == "naval" else 1 if best >= 4 or (strategy == "heavy_industry" and best >= 3) else 0
    done = sum(o["kind"] == "heavy_slip" for o in m.development.completed[r])
    return best >= 3 and done < limit


def plan_yards(m, number):
    """Each spring a nation with yards may start one yard project that its tax income can carry."""
    d = m.development
    if number < 4 or (number - 4) % 12:
        return
    year = (number - 1) // 12
    for r in m.realms:
        if not m.procurement.yards[r]:
            continue
        works = d.projects[r]
        if any(o["kind"] in YARD_MINIMUM and o["remaining"] > 0 and o.get("state") != "cancelled" for o in works):
            continue
        begun = Counter(o["kind"] for o in works if o["kind"] in YARD_MINIMUM and o.get("state") != "cancelled")
        naval = policy(m, r) == "naval"
        choices = []
        if slip_wanted(m, r):
            choices.append("heavy_slip")
        if begun["yard_expansion"] <= year / (3 if naval else 5):
            choices.append("yard_expansion")
        if begun["repair_yard"] <= year / (4 if naval else 8):
            choices.append("repair_yard")
        for kind in choices:
            cost, months = YARD_MINIMUM[kind], YARD_MONTHS[kind]
            if cost / months > .07 * monthly_revenue(m, r):
                continue
            d.new_id += 1
            works.append(dict(id=f"G{d.new_id:04d}", kind=kind, commodity=None, start=number, remaining=months, months=months,
                              budget=cost, spent=0., site=None, state="queued", bond_finance=True, stalled=0))
            break


def line_use(m, month, r):
    """Share of installed capacity each industry used this month."""
    made, room = Counter(), Counter()
    for p in m.plants[r]:
        if p["id"] in month.industry:
            made[p["commodity"]] += month.industry[p["id"]][0]
            room[p["commodity"]] += p["potential_output_tonnes_year"] / 12
    return {c: made[c] / q for c, q in room.items() if q > 0}


def investment_case(m, r, commodity, score):
    """Favour bottlenecks: scarce goods whose plants are full. Idle plants do not need enlarging."""
    if not on(m, "industry"):
        return score
    use = m.development.last.get(r, {}).get("use", {}).get(commodity)
    if use is not None and use < .75:
        return score * max(.10, use)
    if use is not None and commodity in STRATEGIC + ("refined", "steel", "machinery", "chemicals", "explosives"):
        score += 1.5 * m.global_pressure[commodity]
    return score


def factory_growth(m, r, commodity, existing, paid_for):
    """Tonnes a year added by a finished factory project."""
    if on(m, "investors"):
        from market_response import growth
        return growth(m, commodity, existing, paid_for)
    if on(m, "industry") and commodity == "refined":
        return min(existing * .30, paid_for)
    if not on(m, "industry") or commodity not in STRATEGIC:
        return min(existing * .12, paid_for)
    parent = max((p["potential_output_tonnes_year"] for p in m.plants[r] if p["commodity"] in ("machinery", "steel")), default=0)
    return min(max(existing * .12, min(existing * .60, parent * .03)), paid_for)

def payroll(m, r):
    p = m.profiles[r]
    return (p["army"] + m.procurement.recruited[r])*2.4 + (p["warships"] + m.procurement.commissioned[r])*42000

def war_pay(m, r):
    import war
    return war.pay(m, r)

def reserve(m, r, n=None, month=None):
    base = m.profiles[r]["services_value_month"]*.035
    if not stage(m):
        return base
    n = n or m.current_month
    # Estimate the bill using current prices and quantities, never mint money.
    if month is None:
        bill = sum(m.needs(r,c,n)[2]*m.prices[r,c] for c in m.commodities)
    else:
        bill = sum((month.goods[r,c]["use"][2]+month.substitution_source[r,c,2])*m.prices[r,c] for c in m.commodities)
    # Expanded payroll is already settled by procurement; only reserve outstanding payroll.
    p=m.profiles[r]
    pay = p["army"]*2.4+p["warships"]*42000
    if month is None or not month.military_finance.get(r,{}).get("expanded_payroll_settled"):
        pay = payroll(m,r)
    return base + bill + pay + war_pay(m,r)

def appropriation(m, r):
    """Cash the treasury carries into next month for ships, arsenals and public works already under way."""
    if not on(m, "contracts"):
        return 0
    income = monthly_revenue(m, r)
    works = sum(o["budget"] / o["months"] for o in m.development.projects[r]
                if o["remaining"] > 0 and o.get("state") != "cancelled"
                and o["kind"] not in ("factory", "service_cap", "merchant", "extraction"))
    return income * PROGRAM_SHARE.get(policy(m, r), OTHER_SHARE) * levers.forces(m, r) + min(works * 1.1, income * .12)


def outlay_reserve(m, r, n=None, month=None):
    """Treasury cash that programs and public works must leave untouched.

    Pay and forces goods are settled at month end, after most of the month's taxes arrive, so only the
    part those taxes will not cover has to be held back beforehand.
    """
    full = reserve(m, r, n, month)
    return max(m.profiles[r]["services_value_month"] * .005, full - .85 * monthly_revenue(m, r)) if on(m, "contracts") else full


def cargo_urgency(m, commodity):
    """Extra call on scarce berths for goods that arm and build fleets."""
    return .6 if on(m, "exports") and commodity in STRATEGIC + ("steel", "machinery") else 0


def net_position(m, month, key, ask, offer, minimum):
    """A nation holding a real surplus sets its own public order aside and still sells the rest."""
    order = month.procurement_orders[key]
    if order and offer >= order + minimum:
        return 0, offer - order
    return ask, 0


def fund(m, month, r, n):
    d=m.development; base=m.profiles[r]["services_value_month"]; bank=(r,"bank"); crown=(r,"crown")
    # Public working-capital borrowing is capped; banks retain depositor liquidity.
    room=max(0, min(m.cash[bank]-max(.35*d.deposits[r],.12*base), .8*base-d.public_loans[r]))
    gap=max(0,outlay_reserve(m,r,n)-m.cash[crown])
    amount=m.transfer(month,"sovereign_bond_issue",bank,crown,min(room,gap))
    d.public_loans[r]+=amount
    month.military_finance.setdefault(r,{})["working_bond_draw"]=amount

def settle(m, month, r, va, services, obligations):
    """Pay military obligations first, tax only realized income, keep arrears visible."""
    p=m.profiles[r]; hh=(r,"households"); crown=(r,"crown"); mer=(r,"merchants"); firm=(r,"estates_firms")
    priority={"standing_force_payroll":0,"war_payroll":0,"forces_procurement":1}
    obligations.sort(key=lambda o:priority.get(o[0],2))
    paid={o[0]:0. for o in obligations}; wage=rents=levy=goods_tax=service_tax=0.
    keep=appropriation(m,r)
    circulating=on(m,"circulation");distributed=0.
    for k in range(12 if circulating else 8):
        earned=0.
        for o in obligations:
            label,src,dst,total,remaining=o
            fraction=1 if label in priority else min(1,(k+1)/4)
            due=min(remaining,max(0,total*fraction-paid[label]))
            # Other spending may not consume cash reserved for unpaid military obligations.
            if src==crown and label not in priority:
                due=min(due,max(0,m.cash[crown]-keep-sum(q[4] for q in obligations if q[0] in priority)))
            amount=m.transfer(month,label,src,dst,due);o[4]=max(0,remaining-amount);paid[label]+=amount
            if label in ("production_wages","commercial_wages"):
                wage+=amount;earned+=amount
            elif label=="estate_and_private_income":
                rents+=amount;earned+=amount
        tax=m.transfer(month,"direct_tax",hh,crown,earned*p["tax_rate"]);levy+=tax
        m.transfer(month,"household_transfers",crown,hh,min(tax*.34,max(0,m.cash[crown]-sum(q[4] for q in obligations if q[0] in priority))))
        if circulating:
            # Realized service profit, after wages and a 12% working allowance, reaches its owners
            # within the month. The shares are those the original monthly surplus rule already used.
            receipts=paid["household_services"]+paid["public_services"]
            profit=max(0,receipts*.88-paid["commercial_wages"]-distributed)
            profit=min(profit,max(0,m.cash[mer]-.30*services))
            for actor,share in (("households",.60),("crown",.22),("estates_firms",.18)):
                amount=m.transfer(month,"commercial_income_"+actor,mer,(r,actor),profit*share);distributed+=amount
                if actor=="households":
                    levy+=m.transfer(month,"direct_tax",hh,crown,amount*p["tax_rate"])
        # Only goods-sector wages are deducted from goods-sector profits.
        # Tax commercial cash receipts separately, after paid wages and operating allowance.
        if k==(11 if circulating else 7):
            goods_profit=max(0,va-paid["production_wages"]-paid["estate_and_private_income"])
            goods_tax=m.transfer(month,"enterprise_tax",firm,crown,goods_profit*p["tax_rate"]*.38)
            commercial_profit=max(0,paid["household_services"]+paid["public_services"]-paid["commercial_wages"]-.15*services-distributed)
            service_tax=m.transfer(month,"commercial_business_tax",mer,crown,commercial_profit*p["tax_rate"]*.38)
            # Newly collected taxes can clear priority arrears immediately.
            for o in obligations:
                if o[0] in priority:
                    amount=m.transfer(month,o[0],o[1],o[2],o[4]);o[4]-=amount;paid[o[0]]+=amount
    row=month.military_finance.setdefault(r,{})
    for o in obligations:
        if o[0] in priority:
            row[o[0]+"_due"]=o[3];row[o[0]+"_paid"]=paid[o[0]]
    row["commercial_business_tax"]=service_tax
    return wage,rents,levy
