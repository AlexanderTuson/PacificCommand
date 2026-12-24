"""Living world, stage 3: the peacetime levers of a crown, and its support at home. Switched on by the feature "levers".

A lever is pulled by a script, later by a computer ruler or a player. All of them use the same function:

  pull(m, realm, lever, target, good, size, months)   does it, or says why not
  stop(m, act)                                        ends a lasting act early

A script is a list in the scenario under "levers":
  {"month": 13, "nation": "Ner", "lever": "ban good", "target": "Zhaoren", "good": "coal", "months": 24}
  {"month": 20, "nation": "Ner", "stop": "ban good", "target": "Zhaoren"}
Nations are given by name or id. "good" is a good, a group (food, fuel, arms), a strait, a building or a national
direction, whichever the lever needs. Size and months may be left out.

Support is what a crown can afford to spend: the people, 0 to 100, and the great houses, 0 to 100. Hunger, taxes, poor pay and
war cost the people's support. The houses follow what each of them feels about the crown. A crown with little support
collects less tax, faces strikes and cannot do unpopular things. If that lasts two years it has to give way.

Without a script nothing here changes the economy, unless a nation's support falls very low by itself.
Nothing here creates goods or money.
"""
from collections import Counter

FEATURES = ("levers",)
GROUPS = {"food": ("wheat", "rice", "fish", "livestock", "food"), "fuel": ("coal", "oil", "refined", "gas"), "arms": ("tanks", "artillery", "ammunition", "small_arms")}
FOODS = GROUPS["food"]

# Lever: what it needs, smallest, largest and usual size, usual months (0: done at once), and what it does to the support of
# the people and of the great houses while it lasts, or once if it is done at once.
LEVERS = {
    # trade
    "tariff": ("target? good?", -.10, .30, .10, 24, -1, 1),                 # points added to the import tariff
    "export tax": ("good target?", .02, .35, .10, 24, 1, -2),               # points added to the export tax
    "ban good": ("target good", 1, 1, 1, 24, 0, -2),
    "trade ban": ("target", 1, 1, 1, 24, -1, -5),
    "export limit": ("good", .10, .90, .50, 24, 0, -2),                     # share of usual exports still allowed
    "treaty": ("target", .20, 1, .50, 60, 1, 1),                            # share of tariffs dropped, both ways
    "preferred supplier": ("target good?", .03, .25, .12, 36, 0, 0),        # how much dearer the friend may be
    "producers": ("target good", .50, .95, .80, 36, 0, 1),                  # share of usual exports members still sell
    "reserve": ("good", 1, 12, 4, 60, 0, 0),                                # months of the nation's use to keep
    # treasury
    "taxes": ("", -.05, .06, .02, 60, 0, 0),                                # points added to the tax rate
    "levy": ("", .03, .25, .10, 0, 2, -12),                                 # share of the great houses' ready money
    "sell lands": ("", .25, 3, 1, 0, -1, 4),                                # months of the nation's service output
    "borrow at home": ("", .5, 6, 2, 0, 0, 0),                              # months of tax income
    "borrow abroad": ("", .5, 6, 2, 36, 0, 0),                              # months of foreign earnings
    "refuse debts": ("", 1, 1, 1, 0, 3, -6),
    # industry
    "build": ("good", .25, 6, 1, 0, 1, 1),                                  # months of tax income
    "support": ("good", .02, .25, .08, 36, 0, 1),                           # share of the price the crown adds
    "charter": ("good", .03, .15, .08, 120, -1, 3),                         # tariff that protects it
    "direction": ("good", 1, 1, 1, 0, 0, 0),
    "invite investors": ("", .01, .06, .03, 60, 0, -2),                     # profit foreigners do without
    "seize works": ("target?", 1, 1, 1, 0, 4, -2),
    # food and people
    "food subsidy": ("", .05, .40, .15, 12, 8, 0),                          # share of the food price the crown pays
    "ration": ("good", .03, .20, .08, 6, -7, 0),                            # cut in what families may buy
    "schools": ("", .25, 6, 1, 0, 2, 0),
    "health": ("", .25, 6, 1, 0, 3, 0),
    "housing": ("", .25, 6, 1, 0, 3, 0),
    "send food": ("target", .02, .30, .10, 6, -1, 0),                       # share of the other nation's need
    # banking, insurance and money
    "refuse insurance": ("target", 1, 1, 1, 24, 0, -1),
    "refuse loans": ("target", 1, 1, 1, 24, 0, -1),
    "rescue loan": ("target", .5, 6, 2, 0, -1, -1),                         # months of the other nation's foreign earnings
    "freeze money": ("target", 1, 1, 1, 24, 0, -2),
    "interest rate": ("", -.02, .04, .01, 18, 0, 0),                        # points
    # straits and transit
    "toll": ("good target?", .05, 4, .40, 60, 1, 1),                        # dollars a tonne
    "close strait": ("target good", 1, 1, 1, 12, 0, -1),
    "offer transit": ("target", 1, 1, 1, 120, 0, 0),
    "cancel transit": ("target", 1, 1, 1, 24, 0, -1),
    # armed forces and courts
    "military budget": ("", -.40, .60, .25, 36, 0, 0),                      # share added to spending on ships and arms
    "give arms": ("target good", .05, 1, .25, 0, -1, 0),                    # share of what the other nation uses in a year
    "visit": ("target", 1, 1, 1, 0, 0, 0),
}
ALIKE = {"schools": "education", "health": "health", "housing": "housing"}   # levers that are one kind of building
KINDS = {"education": 4, "health": 4, "sanitation": 4, "housing": 4, "research": 4, "power": 6, "rail": 6, "port": 6, "storage": 4, "merchant": 4, "farm": 4,
         "irrigation": 4, "extraction": 4, "bulk_terminal": 4, "oil_terminal": 4, "yard_expansion": 8, "heavy_slip": 12, "repair_yard": 8}   # months to build
FIRMS_PAY = ("factory", "merchant", "extraction")    # works whose builders the crown pays back
WAIT = {"levy": 24, "sell lands": 60, "direction": 48, "visit": 24, "rescue loan": 12, "borrow at home": 12, "refuse debts": 60, "give arms": 6}   # months before the same again

FAVOR = .04             # how much cheaper a treaty partner's goods look, besides the lower tariff
WARM = 2                # friendliness a treaty needs
PASSED_ON = .70         # part of an export tax that sellers add to their price
RENTS = .006            # monthly income lost on crown lands that were sold, as a share of what they brought
RENT_YEARS = 15
CHARTERED = .04         # extra yearly profit that investors see in a chartered business
CHARTER_FEE = .15       # what the charter brings the crown, in months of service output
RATE_PULL = .12         # monthly rise of a currency for each point of interest
NERVES, NERVE_LIFE = .50, 48     # savers' mistrust of a center that freezes money, and months until it is gone
SHUNNED = 120           # months foreign investors stay away from a nation that seized works
UNCOVERED = .50         # how much dearer insurance gets when half the world's insurers refuse a nation, times two
SHORE_KM = 450          # how near a nation's towns must be to share a strait
CUSTODIANS = {"Vinh Talo approach": "Varmeya"}   # the settlement of 1913 made Varmeya guard free passage here
SPARE_FOOD = 1.25       # months of its own use a nation keeps before giving food away
HURT_FRIEND = .20       # share of an insult that the victim's close friends feel too
CARRY = 3               # months of unused export quota that sellers may save up, because cargoes leave in lumps
YOUNG = .10             # share of what it can make that a nation must already be selling before its exports can be limited in the first year
SHORT = .04             # shortage beyond the usual one at which the crown opens its reserve

CONTENT = 60            # the people's support in ordinary times
PACE = .08              # share of the gap that support closes each month
HUNGRY, TAXED, PAID, KILLED = 400, 250, 40, 2500   # points lost or won for a share of food missing, tax, pay and lives
TIRED = {"peace": 0, "mobilized": 3, "war": 6, "total": 9}
BLOCKED = 25            # support below which unpopular acts are impossible
UNPAID, UNPAID_MOST = 35, .25    # support below which people dodge taxes, and the share lost with no support at all
STRIKES, STRIKES_MOST = 30, .20  # the same for strikes and factory output
GIVES_WAY, PATIENCE = 20, 24     # support, and months of it, after which the crown must yield

SAYS = {
    "tariff": "{a} {raises} tariffs{on b}{on good}", "export tax": "{a} taxes its exports of {good}{to b}", "ban good": "{a} bans the sale of {good} to {b}",
    "trade ban": "{a} ends all trade with {b}", "export limit": "{a} limits its exports of {good}", "treaty": "{a} and {b} sign a trade treaty",
    "preferred supplier": "{a} favors {b} as its supplier{of good}", "producers": "{a} and {b} agree to sell less {good}",
    "reserve": "{a} builds up a crown reserve of {good}", "taxes": "{a} {raises} taxes", "levy": "{a} puts a special levy on its great houses",
    "sell lands": "{a} sells crown lands", "borrow at home": "{a} borrows from its own people", "borrow abroad": "{a} seeks a loan abroad",
    "refuse debts": "{a} refuses to pay its foreign debts", "build": "{a} pays for {works}", "support": "{a} supports its makers of {good}",
    "charter": "{a} grants a royal charter for {good}", "direction": "{a} sets a new national direction: {good}", "invite investors": "{a} invites foreign investors",
    "seize works": "{a} seizes foreign-owned works", "food subsidy": "{a} makes food cheaper for its people", "ration": "{a} rations {good}",
    "schools": "{a} builds schools", "health": "{a} builds hospitals", "housing": "{a} builds homes", "send food": "{a} sends food to {b}",
    "refuse insurance": "{a} refuses to insure {b}", "refuse loans": "{a} refuses loans to {b}", "rescue loan": "{a} lends {b} money in its trouble",
    "freeze money": "{a} freezes the money {b} keeps in its banks", "interest rate": "{a} {raises} interest rates", "toll": "{a} charges a toll at {good}{on ships}",
    "close strait": "{a} closes {good} to {b}", "offer transit": "{a} opens its railways and ports to {b}", "cancel transit": "{a} ends transit for {b}",
    "military budget": "{a} {raises} military spending", "give arms": "{a} gives {good} to {b}", "visit": "The ruler of {a} visits {b}",
}


def dial(m, name):
    return m.config.get("modern_settings", {}).get("levers_" + name, globals()[name])


def active(m):
    return "levers" in m.config.get("warfighting_features", ())


def blank():
    """What the acts in force mean for the rest of the engine. Rebuilt whenever an act starts or ends."""
    return {"quiet": True, "tariff": {}, "duty": {}, "treaty": {}, "favor": {}, "ban": {}, "shut": set(), "limit": {}, "toll": {}, "closed": {}, "no_loans": set(),
            "no_insurance": set(), "frozen": set(), "support": {}, "charter": {}, "rate": Counter(), "welcome": Counter(), "food": {}, "ration": {}, "forces": {},
            "tax": Counter(), "holding": set()}


EMPTY = blank()


def rule(m, name):
    return getattr(m, "rules", EMPTY)[name]


# ---- setting up

def open_levers(m):
    features = m.config.get("warfighting_features", ())
    for need in ("relations", "war", "prices", "lenders", "factories"):
        if need not in features:
            raise ValueError(f"The levers need the feature '{need}'")
    m.rules, m.acts, m.lever_news, m.lever_money = blank(), [], [], Counter()
    m.lever_ids = {row["name"]: r for r, row in m.realms.items()}
    m.last_pull = {}                        # (realm, lever, target) -> month
    m.usual_exports, m.crown_stock, m.usual_short = Counter(), Counter(), {}     # tonnes a month; (realm, good) -> tonnes held for the crown, and share usually missing
    m.usual_surplus = Counter()             # what a nation makes beyond its own use, tonnes a month; a guide while trade is still young
    m.quota_left = {}                       # (realm, good) -> tonnes a limited seller may still ship
    m.passing = Counter()                   # (strait, seller, buyer) -> tonnes a month lately
    m.seized = {}                           # nation -> month it last seized foreign works
    m.nervous = {}                          # center -> month it last froze somebody's money
    m.sold_lands = []                       # [realm, income lost each month, last month]
    m.support = {r: {"people": float(CONTENT), "houses": houses(m, r)} for r in m.realms}
    m.unloved, m.usual_pay, m.first_tax = Counter(), {}, {r: p["tax_rate"] for r, p in m.profiles.items()}
    m.striking = set()
    m.shores = shores(m)
    m.script = {}
    for row in m.config.get("levers", ()):
        row = dict(row)
        for key in ("nation", "target"):
            if row.get(key) is not None:
                row[key] = [nation(m, x) for x in row[key]] if isinstance(row[key], (list, tuple)) else nation(m, row[key])
        if row.get("lever", row.get("stop")) not in LEVERS:
            raise ValueError(f"Unknown lever: {row}")
        m.script.setdefault(row["month"], []).append(row)


def nation(m, x):
    r = m.lever_ids.get(x, x)
    if r not in m.realms:
        raise ValueError(f"Unknown nation for a lever: {x}")
    return r


def shores(m):
    """Strait -> the nations that can close it or charge for it: its owner and any other with a town beside it."""
    net, out = m.network, {}
    for g, row in getattr(net, "gates", {}).items():
        near = {row["realm"]} if row.get("realm") in m.realms else set()
        for r, towns in net.cities.items():
            for _, point in towns:
                x, y = net.unwrap(row["point"], point)
                if ((x - row["point"][0]) ** 2 + (y - row["point"][1]) ** 2) ** .5 * net.km <= SHORE_KM:
                    near.add(r)
        out[g] = near
    return out


# ---- support at home

def houses(m, r):
    """The great houses' support: what each feels about the crown, weighed by its power."""
    rows = [h for (q, _), h in getattr(m, "houses", {}).items() if q == r]
    power = sum(h["power"] for h in rows)
    return max(0., min(100., 50 + 5 * sum(h["power"] * h["crown"] for h in rows) / power)) if power else 50.


def please(m, r, points):
    """Please or anger every great house. Five points of support are one point of feeling."""
    for (q, _), h in getattr(m, "houses", {}).items():
        if q == r:
            h["crown"] = max(-10, min(10, h["crown"] + points / 5))


def lasting(m, r, side):
    return sum(LEVERS[a["lever"]][5 + side] for a in m.acts if a["realm"] == r and not a["done"])


def clip(q, low, high):
    return max(low, min(high, q))


def people_aim(m, r):
    last, p = m.development.last.get(r, {}), m.profiles[r]
    q = CONTENT + lasting(m, r, 0)
    q -= min(45, HUNGRY * max(0, last.get("food_gap", 0) - .01))
    q -= clip(TAXED * (p["tax_rate"] - m.first_tax[r]), -8, 18)
    pay = getattr(m, "pay", {}).get(r)
    if pay:
        usual = m.usual_pay[r] = m.usual_pay.get(r, pay) + .03 * (pay - m.usual_pay.get(r, pay))
        q += clip(PAID * (pay / usual - 1), -10, 10)
    return q - TIRED[m.level[r]] - min(30, KILLED * m.killed[r] / max(1, p["population"]))


def judge(m, n):
    """Move support, and make a crown that has lost it for two years give way."""
    for r, s in m.support.items():
        s["people"] = clip(s["people"] + PACE * (people_aim(m, r) - s["people"]), 0, 100)
        s["houses"] = clip(s["houses"] + PACE * (houses(m, r) + lasting(m, r, 1) - s["houses"]), 0, 100)
        low = min(s.values())
        if (s["people"] < STRIKES) != (r in m.striking):
            m.striking ^= {r}
            tell(m, n, "strikes", r, f"Strikes break out in {name(m, r)}" if r in m.striking else f"The strikes in {name(m, r)} end")
        m.unloved[r] = m.unloved[r] + 1 if low < GIVES_WAY else 0
        if m.unloved[r] < PATIENCE:
            continue
        side = 0 if s["people"] <= s["houses"] else 1
        ended = [a for a in m.acts if a["realm"] == r and not a["done"] and (LEVERS[a["lever"]][5 + side] < 0 or a["lever"] == "taxes" and a["size"] > 0)]
        for a in ended:
            stop(m, a, n, forced=True)
        s["people" if side == 0 else "houses"] = 40.
        if side:
            please(m, r, 15)
        m.unloved[r] = 0
        tell(m, n, "gives way", r, f"The crown of {name(m, r)} gives way to " + ("its people" if side == 0 else "its great houses") + (" and takes back what they hated" if ended else ""))


def obeyed(m, r):
    """Share of taxes really paid."""
    if not hasattr(m, "support"):
        return 1
    low = min(m.support[r].values())
    return 1 if low >= UNPAID else 1 - UNPAID_MOST * (UNPAID - low) / UNPAID


def at_work(m, r):
    """Factory output left by strikes."""
    if not hasattr(m, "support") or m.support[r]["people"] >= STRIKES:
        return 1
    return 1 - STRIKES_MOST * (STRIKES - m.support[r]["people"]) / STRIKES


# ---- names and news

def name(m, r):
    return m.realms[r]["name"]


def good_name(m, act):
    c = act["good"]
    if c in GROUPS:
        return c
    if c in getattr(m.network, "gates", {}):
        return m.network.gates[c]["name"].replace(" approach", "") + " strait"
    if c in m.anchor:
        return m.catalog[c].get("name", c).lower()
    return str(c).replace("_", " ")


def sentence(m, act):
    b, c, q = act["target"], act["good"], act["size"]
    who = ", ".join(name(m, x) for x in ([b] if isinstance(b, str) else b or ()))
    what = good_name(m, act) if c else ""
    text = SAYS[act["lever"]]
    works = {"port": "larger ports", "merchant": "merchant ships", "rail": "railways", "power": "power stations", "yard_expansion": "larger shipyards", "heavy_slip": "a slip for battleships",
             "repair_yard": "repair yards", "farm": "new farmland", "extraction": "larger mines"}.get(c, "works for " + what if c in m.anchor else what)
    for key, new in {"{a}": name(m, act["realm"]), "{b}": who, "{good}": what, "{raises}": "raises" if q > 0 else "cuts", "{on b}": f" on goods from {who}" if b else "",
                     "{on good}": f" on {what}" if c and not b else f" ({what})" if c else "", "{to b}": f" to {who}" if b else "", "{of good}": f" of {what}" if c else "",
                     "{on ships}": f" on ships trading with {who}" if b else "", "{works}": works}.items():
        text = text.replace(key, new)
    return text


def tell(m, n, what, r, text, **more):
    m.lever_news.append({"month": n, "what": what, "nation": r, "text": text, **more})


# ---- pulling a lever

def goods_of(m, good):
    """The goods a trade rule is about, or None for all."""
    if good is None:
        return None
    return frozenset(c for c in GROUPS.get(good, (good,)) if c in m.anchor)


def pull(m, realm, lever, target=None, good=None, size=None, months=None):
    """Do it, or return {"refused": reason}."""
    needs, low, high, usual, lasts, people, great = LEVERS[lever]
    n, needs = m.current_month, needs.split()
    several = list(target) if isinstance(target, (list, tuple)) else None
    act = {"realm": realm, "lever": lever, "target": several or target, "good": good, "size": clip(usual if size is None else size, low, high), "began": n,
           "ends": n + (lasts if months is None else months) if lasts else n, "done": not lasts}

    def no(reason):
        m.lever_news.append({"month": n, "what": "refused", "nation": realm, "lever": lever, "text": f"{name(m, realm)} cannot use '{lever}': {reason}"})
        return {"refused": reason}

    if "target" in needs and not target or "good" in needs and not good:
        return no("it needs " + ("another nation" if "target" in needs and not target else "a good or place"))
    if target and realm in (several or [target]):
        return no("a crown cannot aim it at itself")
    s = m.support[realm]
    if s["people"] < BLOCKED and (people < 0 or lever == "taxes" and act["size"] > 0):
        return no("the people would not stand for it")
    if s["houses"] < BLOCKED and great < 0:
        return no("the great houses would not stand for it")
    key = realm, lever, str(act["target"])
    if n - m.last_pull.get(key, -999) < WAIT.get(lever, 0):
        return no("it is too soon to do it again")
    if not act["done"] and any(same(a, act) for a in m.acts if not a["done"]):
        return no("it is already in force")
    if target and not several and lever != "visit" and m.diplomacy.stance(realm, target, n) == "war" and lever in ("treaty", "preferred supplier", "producers", "rescue loan", "send food", "give arms", "offer transit"):
        return no("the two nations are at war")
    reason = CHECKS.get(lever, lambda m, a: None)(m, act)
    if reason:
        return no(reason)
    DOES.get(lever, lambda m, a: None)(m, act)
    m.acts.append(act)
    m.last_pull[key] = n
    if act["done"]:
        s["people"] = clip(s["people"] + people, 0, 100)
        please(m, realm, great)
    tell(m, n, "lever", realm, sentence(m, act), lever=lever, target=act["target"], good=good, size=round(act["size"], 3))
    compile_rules(m)
    return act


def change(m, act, size, why=None):
    """Move a lasting act up or down without ending it. Only a rise is an insult to others."""
    low, high = LEVERS[act["lever"]][1:3]
    size, before = clip(size, low, high), act["size"]
    if act["done"] or abs(size - before) < 1e-9:
        return
    if size > before and act["lever"] in ("tariff", "toll", "export tax"):
        DOES[act["lever"]](m, {**act, "size": size - before})
    act["size"] = size
    raised = size > before
    text = {"toll": f"{name(m, act['realm'])} {'raises' if raised else 'lowers'} its toll at {good_name(m, act)}"}.get(act["lever"]) or sentence(m, {**act, "size": 1 if raised else -1})
    tell(m, m.current_month, "lever", act["realm"], text, lever=act["lever"], target=act["target"], good=act["good"], size=round(size, 3), **({"why": why} if why else {}))
    compile_rules(m)


def same(a, b):
    return all(a[k] == b[k] for k in ("realm", "lever", "target", "good"))


def stop(m, act, n=None, forced=False):
    """End a lasting act. Ending a treaty early breaks a promise, and everyone sees it."""
    n = n or m.current_month
    if act["done"]:
        return
    early = n < act["ends"]
    act.update(done=True, ends=n)
    if act["lever"] == "treaty" and early:
        remember(m, act["realm"], act["target"], "broken treaty")
        m.stain[m.place[act["realm"]]] += .5
        tell(m, n, "lever ends", act["realm"], f"{name(m, act['realm'])} breaks its treaty with {name(m, act['target'])}", lever=act["lever"])
    elif early:
        tell(m, n, "lever ends", act["realm"], f"{name(m, act['realm'])} ends '{act['lever']}'" + (f" against {name(m, act['target'])}" if isinstance(act["target"], str) else ""), lever=act["lever"])
        if act["lever"] in HOSTILE:
            remember(m, act["realm"], act["target"], "goodwill", .5)
    ENDS.get(act["lever"], lambda m, a: None)(m, act)
    compile_rules(m)


HOSTILE = ("ban good", "trade ban", "refuse insurance", "refuse loans", "freeze money", "close strait", "cancel transit")


def remember(m, a, b, what, scale=1):
    """The other nation remembers it, and so do its close friends if it was an insult."""
    from relations import ACTS
    n = m.current_month
    m.diplomacy.remember(a, b, what, n, scale)
    if ACTS[what][0] * scale < 0:
        for q in m.realms:
            if q not in (a, b) and m.diplomacy.score(q, b, n) >= 5:
                m.diplomacy.remember(a, q, what, n, scale * HURT_FRIEND)


# ---- can it be done?

def checks_good(m, act):
    if not goods_of(m, act["good"]):
        return "nobody trades in that"


def is_maker(m, act):
    c = act["good"]
    if c not in m.anchor or not m.catalog[c].get("inputs_tonnes_per_output_tonne"):
        return "that is not something factories make"


def check_treaty(m, act):
    a, b, n = act["realm"], act["target"], m.current_month
    if any(x["lever"] == "treaty" and not x["done"] and {x["realm"], x["target"]} == {a, b} for x in m.acts):
        return "they already have a treaty"
    if m.diplomacy.score(a, b, n) < WARM or m.diplomacy.stance(a, b, n) in ("rival", "hostile", "war"):
        return "the other nation does not trust it enough"


def check_producers(m, act):
    everyone = [act["realm"], *([act["target"]] if isinstance(act["target"], str) else act["target"])]
    goods = goods_of(m, act["good"])
    if not goods:
        return "nobody trades in that"
    world = sum(q for (_, c), q in m.usual_exports.items() if c in goods)
    for r in everyone:
        if sum(m.usual_exports[r, c] for c in goods) < .03 * world or not world or starting_up(m, r, goods):
            return f"{name(m, r)} hardly sells any"
    for i, a in enumerate(everyone):
        for b in everyone[i + 1:]:
            if m.diplomacy.score(a, b, m.current_month) < -1:
                return f"{name(m, a)} and {name(m, b)} do not trust each other"


def starting_up(m, r, goods):
    """In the first year of a world some lines have hardly begun to sell. A limit on nearly nothing would stop them for good."""
    if m.current_month > 12:
        return False
    makes = sum(sum(row[0] for row in m.raw.get((r, c), ())) + sum(p["potential_output_tonnes_year"] / 12 for p in m.plants[r] if p["commodity"] == c) for c in goods)
    return sum(normal_exports(m, r, c) for c in goods) < YOUNG * makes


def check_limit(m, act):
    goods = goods_of(m, act["good"])
    if not goods or not any(m.usual_exports[act["realm"], c] > 0 for c in goods):
        return "it does not export any"
    if starting_up(m, act["realm"], goods):
        return "it has only just begun to sell it, so there is no usual amount to cut"


def check_reserve(m, act):
    if act["good"] not in m.anchor:
        return "a reserve holds one good"


def check_bonds(m, act):
    if m.war_bonds[act["realm"]] > 1.5 * m.profiles[act["realm"]]["services_value_month"]:
        return "the public already holds too many of its bonds"


def check_abroad(m, act):
    import banks
    import defaults
    r, n = act["realm"], m.current_month
    if defaults.in_default(m, r) or banks.risk(m, r, n) >= 1:
        return "nobody will lend to it"


def check_refuse(m, act):
    import banks
    import defaults
    if defaults.in_default(m, act["realm"]):
        return "it has already stopped paying"
    if banks.owed(m, act["realm"]) < 1000:
        return "it owes nothing"


def check_build(m, act):
    r, c = act["realm"], ALIKE.get(act["lever"], act["good"])
    if c in KINDS:
        if c in ("port", "bulk_terminal", "oil_terminal", "merchant") and not m.network.port_ids[r]:
            return "it has no ports"
        if c in ("yard_expansion", "heavy_slip", "repair_yard") and not m.procurement.yards[r]:
            return "it has no shipyards"
        if c == "heavy_slip" and max(y[0] for y in m.procurement.yards[r]) < 3:
            return "its shipyards are too small for a heavy slip"
        d = m.development.data[r]
        if c == "farm" and d["potential_hectares"] - d["cultivated_hectares"] < 1:
            return "it has no unused farmland"
        if c == "irrigation" and not d["cultivated_hectares"]:
            return "it has no farmland"
    else:
        reason = is_maker(m, act)
        if reason:
            return reason
    if sum(o["remaining"] > 0 and o.get("state") != "cancelled" and o["id"].startswith("L") for o in m.development.projects[r]) >= 3:
        return "the crown already has three works under way"
    from warfighting_reform import YARD_MINIMUM
    if budget(m, act) < YARD_MINIMUM.get(c, 0):
        return "it cannot afford works of that size"
    if m.development.revenue[r] <= 0:
        return "the treasury has no income yet"


def check_direction(m, act):
    from development import POLICY_SECTORS
    if act["good"] not in POLICY_SECTORS:
        return "there is no such direction"
    if m.config.get("industrial_policy", {}).get(act["realm"]) == act["good"]:
        return "that is already its direction"
    if any(a["realm"] == act["realm"] and a["lever"] == "direction" and act["began"] - a["began"] < WAIT["direction"] for a in m.acts):
        return "it changed direction too recently"


def foreign_works(m, act):
    r, who = act["realm"], act["target"]
    return [k for k, q in m.owners.items() if k[1] == r and q > 0 and (who is None or k[0] == who)]


def check_seize(m, act):
    if not foreign_works(m, act):
        return "there are no such foreign-owned works"


def check_ration(m, act):
    if act["good"] not in ("food", "fuel"):
        return "only food or fuel can be rationed"


def check_food(m, act):
    if m.development.last.get(act["realm"], {}).get("food_gap", 0) > .02:
        return "its own people are short of food"


def check_insurance(m, act):
    if act["realm"] not in getattr(m, "insurers", {}):
        return "it insures nobody"


def check_center(m, act):
    if act["realm"] not in m.centers:
        return "it has no foreign banking"
    if m.deposits[act["target"], act["realm"]] < 1000:
        return "the other nation keeps no money there"


def check_rescue(m, act):
    import banks
    import defaults
    if defaults.in_default(m, act["target"]):
        return "the other nation must first settle with its lenders"
    if banks.spare_money(m, act["realm"]) < 10_000:
        return "it has no foreign money to spare"


def find_strait(m, act):
    for g, row in m.network.gates.items():
        if act["good"] in (g, row["name"], row["name"].replace(" approach", "")):
            act["good"] = g
            return None if act["realm"] in m.shores[g] else "it does not hold that strait"
    return "there is no such strait"


def check_toll(m, act):
    reason = find_strait(m, act)
    if reason:
        return reason
    if m.passing and not payers(m, act):
        return "no foreign trade would pay it: the ships there carry its own trade"


def check_offer(m, act):
    host, home = act["realm"], act["target"]
    if m.network.port_ids[home] or not m.network.port_ids[host]:
        return "only a nation with ports can offer it, to one without"
    if host in m.pacts.get(home, {}):
        return "it already has transit rights"
    if home not in m.network.neighbors.get(host, ()):
        return "they do not share a border"


def roads_across(m, act):
    """The landlocked nation's ways to the sea that end in this nation or run through it."""
    return {host: via for host, via in m.pacts.get(act["target"], {}).items() if act["realm"] in (host, *via)}


def check_cancel(m, act):
    if not roads_across(m, act):
        return "there are no transit rights to cancel"


def check_arms(m, act):
    if act["good"] not in GROUPS["arms"]:
        return "that is not a weapon"
    if m.arsenal[act["realm"], act["good"]] < 1 and m.stocks[act["realm"], act["good"]] < 1:
        return "it has none to give"


def check_visit(m, act):
    if m.diplomacy.score(act["realm"], act["target"], m.current_month) < -7:
        return "the other court would not receive it"


CHECKS = {"tariff": lambda m, a: checks_good(m, a) if a["good"] else None, "export tax": checks_good, "ban good": checks_good, "treaty": check_treaty, "producers": check_producers,
          "export limit": check_limit, "preferred supplier": lambda m, a: checks_good(m, a) if a["good"] else None, "reserve": check_reserve, "borrow at home": check_bonds,
          "borrow abroad": check_abroad, "refuse debts": check_refuse, "build": check_build, "schools": check_build, "health": check_build, "housing": check_build,
          "support": checks_good, "charter": is_maker, "direction": check_direction, "seize works": check_seize, "ration": check_ration, "send food": check_food,
          "refuse insurance": check_insurance, "rescue loan": check_rescue, "freeze money": check_center, "toll": check_toll, "close strait": find_strait,
          "offer transit": check_offer, "cancel transit": check_cancel, "give arms": check_arms, "visit": check_visit}


# ---- what happens at once

def income(m, r):
    return m.development.revenue[r]


def paid(m, act, amount):
    m.lever_money[act["realm"], act["lever"]] += amount
    act["money"] = act.get("money", 0) + amount
    return amount


def suppliers_of(m, buyer, least=.10):
    """Nations that sell it a large part of what it imports, by value."""
    got = Counter()
    for (r, c, seller), q in m.recent_suppliers.items():
        if r == buyer:
            got[seller] += q * m.anchor[c]
    return [s for s, q in got.items() if q >= least * sum(got.values()) > 0]


def buyers_of(m, seller, goods, least=.10):
    """Nations that depend on it for these goods."""
    mine, all_ = Counter(), Counter()
    for (r, c, s), q in m.recent_suppliers.items():
        if goods is None or c in goods:
            all_[r] += q * m.anchor[c]
            mine[r] += q * m.anchor[c] * (s == seller)
    return [r for r, q in mine.items() if q > 0 and q >= least * all_[r] and r != seller]


def do_tariff(m, act):
    r, q = act["realm"], act["size"] / .10
    if act["target"]:
        remember(m, r, act["target"], "tariff" if q > 0 else "goodwill", min(2, abs(q)))
    elif q > 0:
        for seller in suppliers_of(m, r):
            m.diplomacy.remember(r, seller, "tariff", m.current_month, .3 * min(2, q))


def do_export_tax(m, act):
    for buyer in [act["target"]] if act["target"] else buyers_of(m, act["realm"], goods_of(m, act["good"]), .25):
        m.diplomacy.remember(act["realm"], buyer, "tariff", m.current_month, min(2, act["size"] / .10) * (1 if act["target"] else .4))


def do_ban(m, act):
    """A ban hurts more where the buyer has relied on the seller."""
    relied = act["target"] in buyers_of(m, act["realm"], goods_of(m, act["good"]), .20)
    remember(m, act["realm"], act["target"], "good ban", 1 if relied else .5)


def normal_exports(m, r, c):
    """Tonnes a month it normally sells. In the first year trade is still starting up, so what it has to spare counts as well."""
    return max(m.usual_exports[r, c], m.usual_surplus[r, c] if m.current_month <= 13 else 0)


def do_limit(m, act):
    act["base"] = {c: normal_exports(m, act["realm"], c) for c in goods_of(m, act["good"])}
    for buyer in buyers_of(m, act["realm"], goods_of(m, act["good"]), .30):
        m.diplomacy.remember(act["realm"], buyer, "tariff", m.current_month, .5 * (1 - act["size"]))


def do_producers(m, act):
    if isinstance(act["target"], str):
        act["target"] = [act["target"]]
    goods = goods_of(m, act["good"])
    act["base"] = {(r, c): normal_exports(m, r, c) for r in [act["realm"], *act["target"]] for c in goods}
    for r in [act["realm"], *act["target"]]:
        for buyer in buyers_of(m, r, goods, .25):
            if buyer != act["realm"] and buyer not in act["target"]:
                m.diplomacy.remember(r, buyer, "tariff", m.current_month, .5)


def do_levy(m, act):
    r = act["realm"]
    q = m.transfer(m.lever_month, "special_levy", (r, "estates_firms"), (r, "crown"), act["size"] * m.cash[r, "estates_firms"])
    q += m.transfer(m.lever_month, "special_levy", (r, "merchants"), (r, "crown"), act["size"] * m.cash[r, "merchants"])
    paid(m, act, q)


def do_sell(m, act):
    r, base = act["realm"], m.profiles[act["realm"]]["services_value_month"]
    want, got = act["size"] * base, 0
    for who, keep in (("estates_firms", .75), ("households", .55)):
        got += m.transfer(m.lever_month, "crown_lands", (r, who), (r, "crown"), min(want - got, max(0, m.cash[r, who] - keep * base)))
    m.sold_lands.append([r, got * RENTS, m.current_month + 12 * RENT_YEARS])
    paid(m, act, got)


def do_bonds(m, act):
    r, base = act["realm"], m.profiles[act["realm"]]["services_value_month"]
    want, got = act["size"] * income(m, r), 0
    for who, keep in (("households", .45), ("estates_firms", .70)):
        got += m.transfer(m.lever_month, "war_bond_sale", (r, who), (r, "crown"), min(want - got, .5 * max(0, m.cash[r, who] - keep * base)))
    m.war_bonds[r] += got
    paid(m, act, got)


def do_abroad(m, act):
    import banks
    act["want"] = act["size"] * banks.earnings(m, act["realm"]) / 12
    act["asks_until"] = m.current_month + 6


def do_refuse(m, act):
    """The same as running out of money, only sooner: lenders remember, everyone notices, and a deal follows after a year."""
    import banks
    import defaults
    r, n = act["realm"], m.current_month
    m.default_since[r] = n
    defaults.record(m, n, "default", r, owed=banks.owed(m, r), years=banks.owed(m, r) / banks.earnings(m, r))


def budget(m, act):
    r, c = act["realm"], ALIKE.get(act["lever"], act["good"])
    q = act["size"] * income(m, r)
    if c not in KINDS:
        # No more than one project can really add.
        have = max((p["potential_output_tonnes_year"] for p in m.plants[r] if p["commodity"] == c), default=0)
        world = sum(p["potential_output_tonnes_year"] for plants in m.plants.values() for p in plants if p["commodity"] == c)
        q = min(q, max(.35 * have, .02 * world) * m.anchor[c] / .6)
    return q


def do_build(m, act):
    r, c, d = act["realm"], ALIKE.get(act["lever"], act["good"]), m.development
    kind = c if c in KINDS else "factory"
    months = KINDS.get(kind, 6)
    d.new_id += 1
    act["project"] = f"L{d.new_id:04d}"
    d.projects[r].append(dict(id=act["project"], kind=kind, commodity=None if c in KINDS else c, start=m.current_month, remaining=months, months=months, budget=budget(m, act),
                              spent=0., site=None, state="queued", bond_finance=True, stalled=0))
    act["granted"] = 0.


def do_charter(m, act):
    r = act["realm"]
    paid(m, act, m.transfer(m.lever_month, "charter_fee", (r, "estates_firms"), (r, "crown"), CHARTER_FEE * m.profiles[r]["services_value_month"]))


def do_direction(m, act):
    m.config["industrial_policy"] = {**m.config.get("industrial_policy", {}), act["realm"]: act["good"]}


def do_seize(m, act):
    r, n = act["realm"], m.current_month
    lost, plants = Counter(), {p["id"]: p for p in m.plants[r]}
    for k in foreign_works(m, act):
        lost[k[0]] += m.owners.pop(k) * m.anchor[plants[k[2]]["commodity"]] if k[2] in plants else 0
    for o in m.development.projects[r]:
        if o.get("owner") and (act["target"] in (None, o["owner"])):
            o["owner"] = None
    for owner in lost:
        remember(m, r, owner, "seizure", 1 if lost[owner] > .1 * sum(lost.values()) else .6)
    m.stain[m.place[r]] += .5
    m.seized[r] = n
    act["taken"] = dict(lost)


def do_send_food(m, act):
    hungry = m.development.last.get(act["target"], {}).get("food_gap", 0)
    remember(m, act["realm"], act["target"], "food aid", min(1, .4 + 20 * hungry) * min(1.25, act["size"] / .08))


def do_rescue(m, act):
    import banks
    r, b = act["realm"], act["target"]
    want = min(act["size"] * banks.earnings(m, b) / 12, .6 * banks.spare_money(m, r), .5 * m.cash[r, "crown"] * m.rate[r] + .2 * m.cash[r, "households"] * m.rate[r])
    got = 0
    for who in ("crown", "households"):
        got += m.transfer(m.lever_month, "loan_abroad", (r, who), (b, "crown"), min(want - got, .5 * m.cash[r, who] * m.rate[r]))
    key = r, b, "bond"
    if got > 0:
        m.loan_rate[key] = (m.loans[key] * m.loan_rate.get(key, .03) + got * .03) / (m.loans[key] + got)
        m.loans[key] += got
        m.bank_year[b, "borrowed"] += got
        m.late[b] = max(0, m.late[b] - 3)
    remember(m, r, b, "rescue loan", min(1, got / max(1, .5 * banks.earnings(m, b) / 12)))
    paid(m, act, got)


def do_freeze(m, act):
    m.nervous[act["realm"]] = m.current_month
    remember(m, act["realm"], act["target"], "freeze")


def payers(m, act):
    """Nation -> tonnes a month of its trade that a toll would fall on."""
    out, row = Counter(), (act["realm"], act["target"], 0)
    for (g, a, b), q in m.passing.items():
        if g == act["good"] and q >= 1 and charged(row, a, b):
            out[a] += q
            out[b] += q
    return out


def do_strait(m, act):
    r, g, n = act["realm"], act["good"], m.current_month
    guard = m.lever_ids.get(CUSTODIANS.get(m.network.gates[g]["name"]))
    hard = act["lever"] == "close strait"
    if hard:
        remember(m, r, act["target"], "closed strait")
    else:
        traffic = payers(m, act)
        for q in [act["target"]] if act["target"] else [q for q, t in traffic.items() if t >= .04 * sum(traffic.values())]:
            m.diplomacy.remember(r, q, "toll", n, min(4, act["size"] / .4))
    if guard and guard != r:
        m.diplomacy.remember(r, guard, "toll", n, 6 if hard else 3 * min(2, .5 + act["size"] / .8))


def do_offer(m, act):
    host, home = act["realm"], act["target"]
    m.pacts.setdefault(home, {})[host] = ()
    m.lanes.add(tuple(sorted((home, host))))
    m.quays |= set(m.network.port_ids[host])
    m.options.cache_clear()
    remember(m, host, home, "transit")


def do_cancel(m, act):
    act["roads"] = roads_across(m, act)
    for host in act["roads"]:
        del m.pacts[act["target"]][host]
    m.options.cache_clear()
    remember(m, act["realm"], act["target"], "transit ended")


def do_budget(m, act):
    """Nervous neighbors: only those that already have reason to worry."""
    r, n = act["realm"], m.current_month
    if act["size"] > 0:
        for q in m.realms:
            if q != r and (q in m.network.neighbors.get(r, ()) and m.diplomacy.score(r, q, n) < 1 or m.diplomacy.score(r, q, n) < -4):
                m.diplomacy.remember(r, q, "arms build-up", n, act["size"] / .25)


def do_arms(m, act):
    r, b, c, n = act["realm"], act["target"], act["good"], m.current_month
    want = act["size"] * 12 * m.demand.get((b, c), 0)
    held = min(want, .5 * m.arsenal[r, c])
    m.arsenal[r, c] -= held
    act["to_send"] = want - held
    hand_over(m, act, held)
    remember(m, r, b, "arms gift", min(1.5, .5 + act["size"]))
    for q in m.realms:
        if q not in (r, b) and m.diplomacy.score(q, b, n) <= -4:
            m.diplomacy.remember(r, q, "tariff", n, .8)


def hand_over(m, act, q):
    b, c = act["target"], act["good"]
    m.arsenal[b, c] += q
    act["sent"] = act.get("sent", 0) + q
    if c != "ammunition" and hasattr(m, "equipment"):
        m.equipment[b, act["realm"]] += q * m.anchor[c]


def do_visit(m, act):
    r = act["realm"]
    paid(m, act, m.transfer(m.lever_month, "state_visit", (r, "crown"), (r, "merchants"), .01 * m.profiles[r]["services_value_month"]))
    remember(m, r, act["target"], "goodwill")


def also(what, scale=1):
    return lambda m, a: remember(m, a["realm"], a["target"], what, scale)


DOES = {"tariff": do_tariff, "export tax": do_export_tax, "ban good": do_ban, "trade ban": also("trade ban"), "export limit": do_limit, "treaty": also("treaty"),
        "preferred supplier": also("goodwill", .5), "producers": do_producers, "levy": do_levy, "sell lands": do_sell, "borrow at home": do_bonds, "borrow abroad": do_abroad,
        "refuse debts": do_refuse, "build": do_build, "schools": do_build, "health": do_build, "housing": do_build, "charter": do_charter, "direction": do_direction,
        "seize works": do_seize, "send food": do_send_food, "refuse insurance": also("refusal"), "refuse loans": also("refusal"), "rescue loan": do_rescue, "freeze money": do_freeze,
        "toll": do_strait, "close strait": do_strait, "offer transit": do_offer, "cancel transit": do_cancel, "military budget": do_budget, "give arms": do_arms, "visit": do_visit}


def end_offer(m, act):
    m.pacts[act["target"]].pop(act["realm"], None)
    m.options.cache_clear()


def end_cancel(m, act):
    m.pacts[act["target"]].update(act["roads"])
    m.options.cache_clear()


ENDS = {"offer transit": end_offer, "cancel transit": end_cancel}


# ---- rules for the rest of the engine

def compile_rules(m):
    x = m.rules = blank()
    for a in m.acts:
        if a["done"]:
            continue
        r, b, q, goods, what = a["realm"], a["target"], a["size"], goods_of(m, a["good"]) if a["good"] in m.anchor or a["good"] in GROUPS else None, a["lever"]
        if what in ("tariff", "charter"):
            x["tariff"].setdefault(r, []).append((b, goods, q))
            if what == "charter":
                x["charter"][r, a["good"]] = CHARTERED
        elif what == "export tax":
            x["duty"].setdefault(r, []).append((b, goods, q))
        elif what == "treaty":
            x["treaty"][r, b] = x["treaty"][b, r] = max(q, x["treaty"].get((r, b), 0))
        elif what == "preferred supplier":
            x["favor"].setdefault((r, b), []).append((goods, q))
        elif what == "ban good":
            x["ban"][r, b] = x["ban"].get((r, b), frozenset()) | goods
        elif what == "trade ban":
            x["shut"] |= {(r, b), (b, r)}
        elif what == "export limit":
            for c, base in a["base"].items():
                x["limit"][r, c] = min(q * base, x["limit"].get((r, c), 1e18))
        elif what == "producers":
            for key, base in a["base"].items():
                x["limit"][key] = min(q * base, x["limit"].get(key, 1e18))
        elif what == "taxes":
            x["tax"][r] += q
        elif what == "borrow abroad":
            x["holding"].add(r)
        elif what == "support":
            for c in goods:
                x["support"][r, c] = q
        elif what == "invite investors":
            x["welcome"][r] = q
        elif what == "food subsidy":
            x["food"][r] = q
        elif what == "ration":
            for c in goods:
                x["ration"][r, c] = q
        elif what in ("refuse insurance", "refuse loans"):
            x["no_insurance" if what == "refuse insurance" else "no_loans"].add((r, b))
        elif what == "freeze money":
            x["frozen"].add((b, r))
        elif what == "interest rate":
            x["rate"][r] = q
        elif what == "toll":
            x["toll"].setdefault(a["good"], []).append((r, b, q))
        elif what == "close strait":
            x["closed"].setdefault(a["good"], set()).add(b)
        elif what == "military budget":
            x["forces"][r] = 1 + q
    x["quiet"] = not any(x[k] for k in ("tariff", "duty", "treaty", "favor", "ban", "shut"))


def terms(m, row, exporter, importer, c):
    """What the levers change in the terms between a seller and a buyer."""
    x = rule(m, "tariff"), rule(m, "duty"), rule(m, "favor"), rule(m, "ban")
    if rule(m, "quiet") or row["blocked"]:
        return row
    if (exporter, importer) in rule(m, "shut"):
        row.update(blocked=True, label="Trade ban", reason="Trade ban")
        return row
    if c in x[3].get((exporter, importer), ()):
        row.update(blocked=True, label="Sale banned", reason="Sale banned by the seller's crown")
        return row
    for who, goods, q in x[0].get(importer, ()):
        if who in (None, exporter) and (goods is None or c in goods):
            row["tariff"] = clip(row["tariff"] + q, 0, .5)
    extra = 0
    for who, goods, q in x[1].get(exporter, ()):
        if who in (None, importer) and c in goods:
            extra += q
    if extra:
        row["export_duty"] = min(.5, row["export_duty"] + extra)
        row["surcharge"] = 1 / (1 - PASSED_ON * min(.5, extra))
    share = rule(m, "treaty").get((exporter, importer))
    if share:
        row["tariff"] *= 1 - share
        row["bias"] -= FAVOR
    for goods, q in x[2].get((importer, exporter), ()):
        if goods is None or c in goods:
            row["bias"] -= q
    return row


def trim(m, offer):
    """Export limits and producers' agreements hold goods back from the market."""
    for key, most in rule(m, "limit").items():
        if key in offer:
            offer[key] = min(offer[key], int(max(0, m.quota_left.get(key, most)) * 1000) / 1000)


def count_quotas(m, month):
    """Take this month's exports from the quotas and add the next month's share. A quota that is not used can be saved up for a while."""
    limits = rule(m, "limit")
    m.quota_left = {key: min(CARRY * most, m.quota_left.get(key, most) - month.exports[key] + most) for key, most in limits.items()}


# ---- straits

def routes(m, exporter, importer, c, closed_ports, closed_passages):
    """Routes between two nations. Where a strait is closed to them or costs a toll, ways around it are looked for as well."""
    usual = m.options(exporter, importer, c, closed_ports, closed_passages)
    closed, tolls = rule(m, "closed"), rule(m, "toll")
    if not closed and not tolls:
        return usual
    shut = {g for g, who in closed.items() if exporter in who or importer in who}
    avoid = shut | {g for g, rows in tolls.items() if any(charged(row, exporter, importer) for row in rows)}
    if not any(g in avoid for route, _, _ in usual for g in route.get("passages", ())):
        return usual
    more = m.options(exporter, importer, c, closed_ports, tuple(sorted({*closed_passages, *avoid})))
    out, seen = [], set()
    for option in (*usual, *more):
        if option[0]["id"] not in seen and not shut & set(option[0].get("passages", ())):
            seen.add(option[0]["id"])
            out.append(option)
    return out


def charged(row, exporter, importer):
    owner, who, _ = row
    return owner not in (exporter, importer) and (who is None or who in (exporter, importer))


def toll(m, route, exporter, importer):
    """Dollars a tonne for the straits on the way. It is part of the seller's price, and the seller pays it on."""
    tolls = rule(m, "toll")
    if not tolls:
        return 0
    return sum(row[2] for g in route.get("passages", ()) for row in tolls.get(g, ()) if charged(row, exporter, importer))


def pass_straits(m, month, route, exporter, importer, quantity):
    """Pay the tolls, and count who uses each strait."""
    if not hasattr(m, "passing"):
        return
    for g in route.get("passages", ()):
        m.passing[g, exporter, importer] += .1 * quantity
        for row in rule(m, "toll").get(g, ()):
            if charged(row, exporter, importer):
                owner = row[0]
                got = m.transfer(month, "foreign_handling", (exporter, "fx"), (owner, "fx"), quantity * row[2])
                m.transfer(month, "strait_toll", (owner, "estates_firms"), (owner, "crown"), got / m.rate[owner])
                m.lever_money[owner, "toll"] += got


# ---- small questions from the rest of the engine

def tax(m, r):
    return rule(m, "tax")[r]


def forces(m, r):
    return rule(m, "forces").get(r, 1)


def refuses_loans(m, lender, borrower):
    return (lender, borrower) in rule(m, "no_loans") or (lender, borrower) in rule(m, "shut")


def shut(m, a, b):
    return (a, b) in rule(m, "shut")


def frozen(m, saver, center):
    return (saver, center) in rule(m, "frozen")


def refuses_cover(m, insurer, client):
    return (insurer, client) in rule(m, "no_insurance")


def dearer_cover(m, client):
    """Insurers who still serve a nation ask more when others refuse it."""
    if not rule(m, "no_insurance"):
        return 1
    return 1 + 2 * UNCOVERED * sum(q for r, q in m.insurers.items() if refuses_cover(m, r, client)) / sum(m.insurers.values())


def confidence(m, center, n):
    """How readily foreigners save with a center that has frozen somebody's money."""
    since = getattr(m, "nervous", {}).get(center)
    return 1 if since is None else 1 - NERVES * max(0, 1 - (n - since) / NERVE_LIFE)


def shuns(m, investor, host, n):
    """Investors stay out of nations their own is quarrelling with, and out of those that seized foreign works."""
    return refuses_loans(m, investor, host) or n - getattr(m, "seized", {}).get(host, -SHUNNED) < SHUNNED


def eager(m, r, c):
    """What charters and interest rates add to the yearly profit investors expect."""
    return rule(m, "charter").get((r, c), 0) - rule(m, "rate")[r]


def welcome(m, r):
    return rule(m, "welcome")[r]


def subsidy(m, r, c):
    """Dollars the crown adds to a tonne, if it really paid last month."""
    share = rule(m, "support").get((r, c), 0)
    return share * m.anchor[c] * getattr(m, "kept_promise", {}).get((r, "support"), 1) if share else 0


def shop_price(m, r, c):
    """Part of a food's price that families pay themselves."""
    share = rule(m, "food").get(r, 0)
    return 1 - share * m.kept_promise.get((r, "food"), 1) if share and c in FOODS else 1


def allowed(m, r, c):
    """What rationing leaves of a family's purchases."""
    return 1 - rule(m, "ration").get((r, c), 0)


def interest_pull(m, r):
    return RATE_PULL * rule(m, "rate")[r]


def loan_wishes(m, want, n):
    """Loans crowns have asked for, on top of what their nations need."""
    import banks
    for a in getattr(m, "acts", ()):
        if a["lever"] == "borrow abroad" and not a["done"] and a["want"] > 1000 and n <= a["asks_until"]:
            r = a["realm"]
            room = max(0, banks.dial(m, "DEBT_LIMIT") * banks.earnings(m, r) - banks.owed(m, r)) * .5
            if banks.risk(m, r, n) < 1:
                a["asked"], a["before"] = min(a["want"], room), want.get(r, 0)
                want[r] = want.get(r, 0) + a["asked"]
    return want


def loans_made(m, want):
    for a in getattr(m, "acts", ()):
        if a.pop("asked", None) and a["lever"] == "borrow abroad":
            got = max(0, min(a["want"], a["before"] + a["want"] - want.get(a["realm"], 0)))
            got = min(got, a["want"])
            a["want"] -= got
            paid(m, a, got)


# ---- the month

def start_month(m, month, n):
    """Scripted pulls, acts whose time is up, and payments that need no goods."""
    if not active(m):
        return
    m.lever_month = month
    m.kept_promise = getattr(m, "kept_promise", {})
    for a in [a for a in m.acts if not a["done"] and n >= a["ends"]]:
        stop(m, a, n)
    for row in m.script.get(n, ()):
        if "stop" in row:
            for a in [a for a in m.acts if not a["done"] and a["realm"] == row["nation"] and a["lever"] == row["stop"] and row.get("target") in (None, a["target"])]:
                stop(m, a, n)
        else:
            pull(m, row["nation"], row["lever"], row.get("target"), row.get("good"), row.get("size"), row.get("months"))
    for r, loss, last in m.sold_lands:
        if n <= last:
            m.transfer(month, "lost_crown_rents", (r, "crown"), (r, "estates_firms"), loss)
    for key in m.passing:
        m.passing[key] *= .9
    for a in m.acts:
        if "project" in a:
            grant(m, month, a)
    judge(m, n)


def grant(m, month, a):
    """The crown pays back what companies spent on works it ordered."""
    o = next((o for o in m.development.projects[a["realm"]] if o["id"] == a["project"]), None)
    if o is None or o["kind"] not in FIRMS_PAY:
        return
    owed = o["spent"] - a["granted"]
    if owed > 1:
        a["granted"] += paid(m, a, m.transfer(month, "crown_works", (a["realm"], "crown"), (a["realm"], "estates_firms"), owed))
    if o["remaining"] > 0 and o.get("stalled", 0) >= 12:
        o["state"] = "cancelled"


def ship(m, month, n):
    """Gifts and crown reserves, once the month's opening stocks are known."""
    if not active(m):
        return
    for a in m.acts:
        if a["lever"] == "send food" and not a["done"]:
            send_food(m, month, n, a)
        elif a["lever"] == "give arms" and a.get("to_send", 0) > .01:
            send_arms(m, month, n, a)
    open_reserves(m, month, n)


def take(m, month, r, c, q, category):
    """The crown buys goods at home and takes them out of the market. Returns the tonnes."""
    price = m.prices[r, c]
    q = int(max(0, min(q, m.stocks[r, c], .5 * m.cash[r, "crown"] / price)) * 1000) / 1000
    if q <= 0:
        return 0
    m.transfer(month, category, (r, "crown"), (r, "estates_firms"), q * price)
    m.stocks[r, c] -= q
    month.procurement_used[r, c] += q
    return q


def put(m, month, r, c, q):
    m.stocks[r, c] += q
    month.arsenal_release[r, c] += q


def send_food(m, month, n, a):
    r, b = a["realm"], a["target"]
    need = {c: m.needs(b, c, n)[0] for c in FOODS}
    spare = {c: max(0, m.stocks[r, c] - SPARE_FOOD * (sum(m.needs(r, c, n)) + m.working_inputs((r, c)))) for c in FOODS}
    want = a["size"] * sum(need.values())
    # Mostly what the other nation eats, from what the giver has to spare.
    weight = {c: min(need[c], spare[c]) for c in FOODS}
    for c, w in weight.items():
        if w > 0:
            q = take(m, month, r, c, min(spare[c], want * w / sum(weight.values())), "food_aid")
            put(m, month, b, c, q)
            a["sent"] = a.get("sent", 0) + q
            paid(m, a, q * m.prices[r, c])


def send_arms(m, month, n, a):
    r, c = a["realm"], a["good"]
    q = take(m, month, r, c, min(a["to_send"] / 6 + .01, .5 * m.stocks[r, c]), "arms_aid")
    a["to_send"] -= q
    paid(m, a, q * m.prices[r, c])
    hand_over(m, a, q)
    if n - a["began"] >= 12:
        a["to_send"] = 0


def reserves_wanted(m):
    return {(a["realm"], a["good"]): a for a in m.acts if a["lever"] == "reserve" and not a["done"]}


def use_of(m, r, c):
    return m.demand.get((r, c), 0) + m.recent_inputs[r, c]


def shortage_now(m, r, c):
    """Share of last month's need that was missing."""
    need, short = (getattr(m, table, {}).get((r, c), 0) for table in ("last_need", "last_short"))
    return short / need if need else 0


def shortage(m, r, c):
    """What was missing last month, and how much worse that is than usual. Factories that always lack a little are no emergency."""
    short, share = getattr(m, "last_short", {}).get((r, c), 0), shortage_now(m, r, c)
    usual = m.usual_short.setdefault((r, c), share)
    m.usual_short[r, c] += .03 * (share - usual)
    return short, share - usual


def open_reserves(m, month, n):
    """In a shortage the crown sells from its reserve. A reserve nobody wants any more is sold off slowly."""
    wanted = reserves_wanted(m)
    for (r, c), held in list(m.crown_stock.items()):
        if held <= .001:
            continue
        short, worse = shortage(m, r, c)
        q = min(held, 1.5 * short) if worse > SHORT else 0 if (r, c) in wanted else min(held, .1 * use_of(m, r, c) + .02 * held)
        if q > 0:
            m.crown_stock[r, c] -= q
            put(m, month, r, c, q)
            m.lever_money[r, "reserve"] -= m.transfer(month, "reserve_sale", (r, "estates_firms"), (r, "crown"), q * m.prices[r, c])
    for (r, c), a in wanted.items():
        gap = a["size"] * use_of(m, r, c) - m.crown_stock[r, c]
        if gap > 0:
            month.procurement_orders[r, c] += min(gap, .15 * use_of(m, r, c))


def fill_reserves(m, month, n):
    """Buy a little each month, after families and factories have taken what they need."""
    if not active(m):
        return
    for (r, c), a in reserves_wanted(m).items():
        use = use_of(m, r, c)
        gap = min(a["size"] * use - m.crown_stock[r, c], .15 * use, m.stocks[r, c] - .6 * use)
        if shortage(m, r, c)[1] > .5 * SHORT:
            continue
        q = take(m, month, r, c, gap, "crown_reserve")
        m.crown_stock[r, c] += q
        month.procurement_orders[r, c] = max(0, month.procurement_orders[r, c] - q)
        paid(m, a, q * m.prices[r, c])


def close_month(m, month, n):
    """Subsidies on what was made and eaten this month."""
    if not active(m):
        return
    for r in m.realms:
        bills = {"support": {c: share * m.anchor[c] * month.production[r, c] for (q, c), share in rule(m, "support").items() if q == r},
                 "food": {c: rule(m, "food")[r] * m.prices[r, c] * month.goods[r, c]["use"][0] for c in FOODS} if r in rule(m, "food") else {}}
        for what, bill in bills.items():
            due = sum(bill.values())
            if due <= 0:
                continue
            got = m.transfer(month, "crown_subsidy", (r, "crown"), (r, "estates_firms" if what == "support" else "households"), min(due, .5 * m.cash[r, "crown"]))
            m.kept_promise[r, what] = got / due
            m.lever_money[r, "support" if what == "support" else "food subsidy"] += got
    count_quotas(m, month)
    limited = rule(m, "limit")
    for key in set(m.usual_exports) | set(month.exports):
        if key not in limited:      # what it sells under a limit says nothing about what it would sell
            m.usual_exports[key] += (.08 if n > 12 else 1 / n) * (month.exports[key] - m.usual_exports[key])
    if n <= 13 and hasattr(m, "last_need"):
        for key in set(m.usual_surplus) | set(month.production):
            m.usual_surplus[key] += (max(0, month.production[key] - m.last_need[key]) - m.usual_surplus[key]) * max(.25, 1 / n)
        # A limit set while trade is still starting up grows with what the nation turns out to have for sale.
        early = [a for a in m.acts if "base" in a and not a["done"]]
        for a in early:
            for key in a["base"]:
                r, c = key if isinstance(key, tuple) else (a["realm"], key)
                a["base"][key] = max(a["base"][key], normal_exports(m, r, c))
        if early:
            compile_rules(m)


# ---- reports

def yearly(m):
    news, m.lever_news = m.lever_news, []
    out = {"events": news, "acts": [{k: v for k, v in a.items() if k in ("realm", "lever", "target", "good", "size", "began", "ends", "money", "sent", "granted")} for a in m.acts if not a["done"]],
           "support": {r: [round(s["people"], 1), round(s["houses"], 1)] for r, s in m.support.items()}, "money": {f"{r}|{what}": round(q) for (r, what), q in m.lever_money.items()},
           "reserves": {f"{r}|{c}": round(q) for (r, c), q in m.crown_stock.items() if q > .5}, "straits": {}}
    straits = Counter()
    for (g, a, b), q in m.passing.items():
        straits[g, a] += q
        straits[g, b] += q
    for (g, r), q in straits.items():
        if q >= 1:
            out["straits"].setdefault(g, {})[r] = round(q)
    m.lever_money.clear()
    m.acts = [a for a in m.acts if not a["done"] or m.current_month - a["began"] < 60 or "project" in a and m.current_month - a["began"] < 36]
    return out
