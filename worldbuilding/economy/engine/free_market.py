"""New 1942, step 3: prices that follow cost and scarcity, and sellers who choose their buyers.

Three features, each with its own switch:
  prices    a good's home price moves with local shortage, stocks, world scarcity, input costs and import costs,
            between 0.3 and 4 times normal
  sellers   every bid for a good is compared; the best offer after shipping, risk and politics is served first.
            Rivals can still buy but pay extra, and scarce goods sell above the asking price.
            Basic food and fuel are shared by need before the bidding starts
  posted    crude oil has one world price in foreign money, as on real oil markets. It is what all exporters together
            ask. A seller can go only a little above or below it, so buyers mostly choose by shipping cost, and a
            strong or weak currency changes what the oil is worth at home but not what buyers pay

Nothing here creates goods or money. Families do not yet react to prices; that is step 4.
"""
from collections import Counter, defaultdict
from math import exp

import banks
import careful_growth
import crowding
import currency
import insurance
import levers
import war
from warfighting_reform import on

FEATURES = ("prices", "sellers", "posted")
FLOOR, CEILING = .30, 4.0      # limits on a price, as multiples of the normal one
SHORTAGE = {"food": 2.5, "fuel": 2.0, "goods": 1.5, "luxury": 1.1}  # how sharply a local shortage raises prices
THIN_STOCK = .30               # rise when the warehouse is empty but nobody is short yet
GLUT = .90                     # fall when stocks are far above what the nation uses and sells
WORLD = .60                    # rise everywhere when the whole world is short
MATERIALS = .50                # share of a factory price that follows its input prices
IMPORT_PASS = .50              # share of dearer or cheaper imports that reaches home prices
WORLD_PULL = .50               # how far a pure exporter's price follows what the world pays
ADJUST = .30                   # share of the gap to the new price closed each month
CONTEST = .50                  # most of a buyer's spare willingness to pay that a seller of scarce goods captures
RIVAL_PREMIUM = .50            # share of political reluctance a rival can buy off with a higher price
BASIC = .75                    # share of a month's food and fuel needs that buyers can order before the bidding
URGENT = 1.0                   # weight of a real shortage against the best price when sellers rank bids
POSTED = ("oil",)              # goods with one world price
PREMIUM, DISCOUNT = .05, .10    # how far a seller can go above it, or below it to clear full tanks
POST_PACE = .30                # share of the gap to the new world price closed each month


def dial(m, name):
    return m.config.get("modern_settings", {}).get("free_" + name, globals()[name])


def active(m):
    return on(m, "prices") or on(m, "sellers")


def open_market(m):
    from trade_economy import FOOD, FUEL, LUXURY
    m.kind = {c: "food" if c in FOOD else "fuel" if c in FUEL else "luxury" if c in LUXURY else "goods" for c in m.commodities}
    m.landed = {}          # smoothed cost of imports delivered to a nation, in its own money, against normal
    m.landings = defaultdict(lambda: [0., 0.])
    m.world_price = {}     # what buyers pay on average, in foreign money
    m.price_year = Counter()
    m.posted = {}          # world price of the goods that have one, in foreign money


def own_ask(m, r, c):
    """What a seller would ask abroad by its own costs, stocks and currency."""
    return m.prices[r, c] * (currency.quote(m, r) if m.floating else 1)


def ask(m, r, c):
    """What it does ask: close to the world price when the good has one."""
    own, world = own_ask(m, r, c), getattr(m, "posted", {}).get(c)
    return own if world is None else max((1 - dial(m, "DISCOUNT")) * world, min((1 + dial(m, "PREMIUM")) * world, own))


def post(m):
    """The world price follows what all exporters together would ask, weighed by what they sell."""
    if not on(m, "posted"):
        return
    for c in dial(m, "POSTED"):
        sales = {r: m.prior_exports[r, c] for r in m.realms if m.prior_exports[r, c] > 0}
        if sales:
            now = sum(q * own_ask(m, r, c) for r, q in sales.items()) / sum(sales.values())
            m.posted[c] = now if c not in m.posted else m.posted[c] + dial(m, "POST_PACE") * (now - m.posted[c])


def note_import(m, importer, c, quantity, option):
    row = m.landings[importer, c]
    row[0] += quantity
    row[1] += quantity * sum(option[6:11])


def close_month(m):
    """Remember what imports cost, and keep the year's average prices for the reports."""
    for (r, c), (q, paid) in m.landings.items():
        ratio = min(6, paid / q / m.anchor[c] / (m.rate[r] if m.floating else 1))
        m.landed[r, c] = ratio if (r, c) not in m.landed else .7 * m.landed[r, c] + .3 * ratio
    m.landings.clear()
    for c in m.commodities:
        weight = {r: m.demand.get((r, c), 0) + m.recent_inputs[r, c] for r in m.realms}
        if sum(weight.values()) > 0:
            m.world_price[c] = sum(q * bid(m, r, c) for r, q in weight.items()) / sum(weight.values())
    post(m)
    for key, price in m.prices.items():
        m.price_year[key] += price / 12


def yearly_prices(m):
    """Average price of each good in each nation this year, as a multiple of normal."""
    out = {c: {r: round(m.price_year[r, c] / m.anchor[c], 3) for r in m.realms} for c in m.commodities}
    m.price_year.clear()
    return out


def materials(m, r, c):
    """Input prices of a nation's factories for one good, against normal."""
    now = normal = 0
    for p in m.plants[r]:
        if p["commodity"] == c:
            for x, q in p["potential_inputs_tonnes_year"].items():
                now += q * m.prices[r, x]
                normal += q * m.anchor[x]
    return now / normal if normal else 1


def cost(m, r, c):
    """What a good costs at home against normal: input prices for home makers, delivered prices for imports."""
    share = m.import_share[r, c] if m.floating else .5 * ((r, c) in m.landed)
    home = 1 + dial(m, "MATERIALS") * (materials(m, r, c) - 1)
    if on(m, "wages"):
        home += .3 * (m.wage[r] - 1)
    home += careful_growth.size_edge(m, r, c)
    return max(.3, (1 - share) * home + share * (1 + banks.passed_on(m, "IMPORT_PASS", dial(m, "IMPORT_PASS")) * (m.landed.get((r, c), 1) - 1)))


def scarcity(m, month, r, c, wants, final_gap, target):
    """Above 1 when a good is short, below 1 when it piles up."""
    key = r, c
    inputs = m.working_inputs(key)
    use = sum(wants) + inputs
    if use <= 0 and m.stocks[key] <= 0:
        return 1
    starved = max(0, inputs - month.intermediate[key] - m.stocks[key])
    short = min(1, (final_gap + .5 * starved) / max(use, 1e-9))
    wanted = target + 2 * m.prior_exports[key]
    held = m.stocks[key] + m.expected[key]
    thin = max(0, 1 - held / wanted) if wanted > 0 else 0
    glut = max(0, m.stocks[key] - wanted) / m.stocks[key] if m.stocks[key] > 0 else 0
    return exp(dial(m, "SHORTAGE")[m.kind[c]] * short + dial(m, "THIN_STOCK") * thin - dial(m, "GLUT") * glut
               + dial(m, "WORLD") * m.global_pressure[c])


def new_price(m, month, r, c, wants, final_gap, target):
    normal = m.anchor[c]
    aim = normal * cost(m, r, c) * scarcity(m, month, r, c, wants, final_gap, target)
    sold = m.prior_exports[r, c]
    if sold and c in m.world_price:
        share = dial(m, "WORLD_PULL") * sold / (sold + sum(wants) + month.intermediate[r, c])
        aim += share * (m.world_price[c] / (m.rate[r] if m.floating else 1) - aim)
    aim = banks.recover_cost(m, r, c, aim)
    level = war.price_level(m, r)
    aim = max(normal * FLOOR, min(normal * CEILING, aim)) * level
    return round(m.prices[r, c] + (aim - m.prices[r, c]) * dial(m, "ADJUST"), 3)


def bid(m, r, c):
    """The most a nation's buyers will pay for a delivered tonne, in foreign money."""
    return m.prices[r, c] * (m.rate[r] if m.floating else 1)


def agreed(m, option, offer_price, contested, normal, importer):
    """The option at the price really paid: the asking price, a rival's premium and a share of a scarce good's value."""
    option = list(option)
    reluctance, ask, terms = max(0, option[12]["bias"]), option[6], option[12]
    delivered = sum(option[6:11])
    price = ask + dial(m, "RIVAL_PREMIUM") * reluctance * delivered + dial(m, "CONTEST") * contested * max(0, offer_price - option[0])
    price = max(ask, min(price, normal * CEILING))
    option[6] = price
    option[9] = (price + option[7]) * insurance.rate(m, option[3], option[2], importer, terms["risk"])
    option[10] = price * terms["tariff"] + terms.get("landing", 0)
    return tuple(option)


def close_orders(month, left):
    """Keep one reason for each order that could not be filled."""
    from trade_economy import lot, units
    for key, q in left.items():
        why = month.reasons[key]
        cause = why.most_common(1)[0][0] if why else "Offers committed to other buyers"
        why.clear()
        if q >= lot(key[1]):
            why[cause] = units(q)


def sell(m, month, number, orders, offer, closed_ports, closed_passages, days):
    """Clear the month's orders class by class. Food and fuel come first; within a class the best offer wins."""
    from trade_economy import BANK, LUXURY, cargo, lot, units
    levers.trim(m, offer)
    stage = m.config.get("military_industrial_stage", 0)
    classes = defaultdict(list)
    for priority, urgency, _, importer, c, ask in sorted(orders):
        classes[priority].append((-urgency, importer, c, ask))

    def serve(rounds, left, basic, wanted, supply):
        """Deal after deal, until the goods, the room or the money run out."""
        for bidding, (_, importer, c, _, exporter, option) in rounds:
            key, minimum = (importer, c), lot(c)
            open_order = left[key] if bidding else min(left[key], basic[key])
            if open_order < minimum or offer[exporter, c] < minimum:
                continue
            why = month.reasons[importer, c]
            contested = max(0, min(1, (wanted[c] / max(supply[c], 1e-9) - .7) / .6))
            option = agreed(m, option, bid(m, importer, c), contested, m.anchor[c], importer)
            price, freight, handling, premium, duty = option[6:11]
            landed = price + freight + handling + premium + duty
            if c in LUXURY:
                p = m.profiles[importer]
                settled = m.cash[importer, "households"] / max(p["services_value_month"], 1)
                willing = max(m.anchor[c], m.prices[importer, c]) * (1.05 + .45 * p["development"] + .34 * min(1, settled))
                if landed > willing * (m.rate[importer] if m.floating else 1):
                    why["Luxury bid below delivered price"] += left[importer, c]
                    continue
            capacity, reason, carrier = m._capacity(month, importer, c, option, days)
            if capacity < minimum:
                why[reason] += left[importer, c]
                continue
            external = price + handling / 2 + (0 if carrier == importer else freight) + (0 if carrier == importer and not insurance.insured(m, option[3]) else premium)
            if stage >= 2:
                m.campaign.fund_order(month, importer, c, min(open_order, offer[exporter, c], capacity), BANK, unit_cost=landed)
            credit = m.campaign.trade_credit_available(importer, BANK)
            budget, budget_reason = m.campaign.cap(month, importer, c, credit)
            quantity, constraint = min((open_order, "Order filled"), (offer[exporter, c], "Supplier stock"), (capacity, reason),
                                       (max(0, budget - .15) / external, budget_reason))
            quantity = units(quantity)
            if quantity >= minimum:
                paid = m._dispatch(month, importer, c, number, quantity, option, carrier, days)
                m.campaign.pay_import(month, importer, c, paid)
                left[key] -= quantity
                if key in basic:
                    basic[key] -= quantity
                offer[exporter, c] -= quantity
            if bidding and left[key] >= minimum:
                why[constraint] += left[importer, c]

    queue, again = {}, []       # orders that only fill up stores; and every class once more, if room is given back
    if on(m, "dues"):
        classes.setdefault(2, [])
    for priority in sorted(classes):
        wanted, supply, left, first, deals = Counter(), Counter(), {}, [], []
        for _, _, c, ask in classes[priority]:
            wanted[c] += ask
        for c in wanted:
            supply[c] = sum(offer.get((r, c), 0) for r in m.realms)
        for urgency, importer, c, ask in classes[priority]:
            why = month.reasons[importer, c]
            available = [r for r in m.realms if r != importer and offer[r, c] >= lot(c)]
            if not available:
                why["No uncommitted export surplus"] += ask
                continue
            quotes, refusals = [], Counter()
            for exporter in available:
                terms = m.diplomacy.terms(exporter, importer, c, number, m.profiles)
                if terms["blocked"]:
                    refusals[terms["reason"]] += 1
                else:
                    quotes.extend(m._quotations(exporter, importer, c, number, terms, closed_ports, closed_passages))
            quotes.sort(key=lambda q: q[:3])
            lowest = {}
            for q in quotes:
                if q[2] not in lowest and len(lowest) < 4:
                    lowest[q[2]] = {"realm": q[2], "landed": round(sum(q[6:11]), 3), "days": q[11]}
            month.competition[importer, c] = {"offers": list(lowest.values()), "refusals": dict(refusals), "possible_sellers": len(available)}
            if not quotes:
                reason = "No compatible connected transport" if cargo(c) != "land" else "No licensed gas corridor"
                if sum(refusals.values()) == len(available):
                    reason = refusals.most_common(1)[0][0]
                why[reason] += ask
                continue
            left[importer, c] = ask
            top = bid(m, importer, c)
            for q in quotes:
                worth = (top - q[0]) / m.anchor[c]
                if m.kind[c] in ("food", "fuel"):
                    # First round: everyone's basic needs, the emptiest nation first and its best offer first.
                    first.append((-10 * urgency - worth, importer, c, q[1], q[2], q))
                deals.append((-dial(m, "URGENT") * urgency - worth, importer, c, q[1], q[2], q))
        waiting = {key: q for key, q in ((key, crowding.waits(m, month, key, ask)) for key, ask in left.items()) if q > 0} if priority < 2 else {}
        for key, q in waiting.items():
            left[key] -= q
            queue[key] = q, [d for d in deals if (d[1], d[2]) == key], wanted[key[1]], supply[key[1]]
        if priority == 2:
            for key, (q, late, asked, stock) in queue.items():      # stores are filled in competition with industrial goods
                left[key] = q
                deals += late
                wanted.setdefault(key[1], asked)
                supply.setdefault(key[1], stock)
        basic = {(r, c): min(q, dial(m, "BASIC") * sum(month.goods[r, c]["needs"])) for (r, c), q in left.items() if m.kind[c] in ("food", "fuel")}
        rounds = [(0, d) for d in sorted(first, key=lambda d: d[:5])] + [(1, d) for d in sorted(deals, key=lambda d: d[:5])]
        serve(rounds, left, basic, wanted, supply)
        again.append(([d for d in rounds if d[0]], left, wanted, supply))
    if on(m, "release"):
        m.release = True
        for rounds, left, wanted, supply in again:
            serve([d for d in rounds if left[d[1][1], d[1][2]] >= lot(d[1][2])], left, {}, wanted, supply)
        m.release = False
    unfilled = {}
    for _, left, _, _ in again:
        for key, q in left.items():
            unfilled[key] = unfilled.get(key, 0) + q
    close_orders(month, unfilled)
