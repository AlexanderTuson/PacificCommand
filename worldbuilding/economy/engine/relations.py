"""Living world, stage 2: relationships that change. Switched on by the feature "relations".

The score of two nations is still -10 to 10. Four things make it up:
  root      the old feeling between them: history, rivalry and culture. It moves only over decades
  memory    what they did to each other lately. Every act fades at its own slow pace
  trade     nations that live by each other's trade grow closer
  company   shared enemies bring nations together; a friend's enemy is liked less
A nation that did not pay its debts is trusted less by everyone for years.

In 1942 most pairs had a score of exactly 0. They now start from their cultures and old ties (world_1942.py). Pairs
with an authored score keep it: that score already contains culture, trade and company as they were in 1942.

Status follows the score, and the line for going back is different, so nations do not flip every month. Alliances are
made and broken by rulers, not by this file. Everything else in the engine reads stance() and score(), as before.
"""
import numpy as np

import levers
from trade_policy import Diplomacy
from warfighting_reform import on
from world_1942 import CULTURE, OLD_TIES, ROOTS

# Points, and months until half of the feeling is gone.
ACTS = {"wedding": (2, 180), "war": (-8, 300), "same side": (4, 240), "incident": (-1, 60), "goodwill": (1, 60), "default": (-2, 120), "new ruler": (1, 60),
        # acts of a crown, from levers.py
        "treaty": (1, 60), "broken treaty": (-4, 240), "tariff": (-1, 60), "good ban": (-2, 72), "trade ban": (-4, 120), "refusal": (-2, 72), "freeze": (-3, 96),
        "seizure": (-5, 180), "rescue loan": (2, 120), "food aid": (2, 120), "arms gift": (1.5, 84), "toll": (-.5, 60), "closed strait": (-3, 96),
        "settlement": (3, 120), "transit": (2, 120), "transit ended": (-3, 96), "arms build-up": (-.5, 36)}
PETTY = {"tariff", "good ban", "refusal", "toll", "arms build-up"}     # everyday quarrels: together they never weigh more than MOST_PETTY
GRAVE = {"trade ban", "freeze", "closed strait", "transit ended"}       # doing the same again does not make it worse; only the freshest counts
MOST_PETTY = 2.5
MOST_KIN, MOST_CULTURE = 3, 3
OPEN, STRANGERS, MARTIAL, BORDER = .35, -.6, -.15, -.8   # openness of both, no shared roots, unlike in arms, and two martial neighbors
DEEP, DEEPEST = .0012, 5     # share of recent feeling that sinks into the root each month, and most a root can move
TRADE, MOST_TRADE = 5, 2     # points for each share of a nation's trade, and the most trade can add
COMPANY, MOST_COMPANY = .5, 1.5
MISTRUST, FORGIVEN = 1, 120  # points everyone takes off a defaulter, and months until half is forgiven
OPENING = .4                 # usual difference between worlds at the start
INCIDENTS = {"hostile": .18, "rival": .12}    # yearly chance of a border or naval incident
COLD_INCIDENT, ANY_INCIDENT = .04, .004       # the same for pairs that dislike each other, and for the rest
FRIENDLY_ACT, ANY_FRIENDLY = .04, .005        # yearly chance of a friendly gesture between friends, and between the rest
FALLS = {"neutral": (-4, "rival"), "trade": (1.5, "neutral"), "rival": (-8, "hostile"), "allied": (4, "trade")}   # status when the score falls this low
RISES = {"neutral": (3.5, "trade"), "rival": (-2.5, "neutral"), "hostile": (-6.5, "rival")}                       # and when it rises this high
SETTLED = 1.5                # a status canon gives a pair holds until its score has moved at least this far from where it began


def active(m):
    return on(m, "relations")


class LiveDiplomacy(Diplomacy):
    COOL = -2        # below this banks do not lend and investors stay away

    def __init__(self, m):
        self.__dict__.update(m.diplomacy.__dict__)
        self.m, self.points, self.standing = m, {}, {}

    def stance(self, a, b, month):
        return "domestic" if a == b else self.standing.get((a, b), "neutral")

    def score(self, a, b, month):
        return self.points.get((a, b), 0)

    def felt(self, a, b, month):
        """Traders hardly mind a slightly cool relationship; a bad one counts in full."""
        q = self.score(a, b, month)
        return q if q >= 0 else q / 3 if q >= self.COOL else self.COOL / 3 + (q - self.COOL) * (10 + self.COOL / 3) / (10 + self.COOL)

    def terms(self, exporter, importer, commodity, month, profiles):
        return levers.terms(self.m, super().terms(exporter, importer, commodity, month, profiles), exporter, importer, commodity)

    def remember(self, a, b, what, n, scale=1):
        points, half = ACTS[what]
        self.m.memory.setdefault(tuple(sorted((a, b))), []).append([what, points * scale, n, half])

    def new_ruler(self, r):
        """A new ruler likes some courts better, and some worse, than the last one did."""
        import living
        n = self.m.current_month
        chance = living.luck(self.m, "ruler-" + r, n)
        for q in sorted(self.m.realms):
            if q != r:
                self.remember(r, q, "new ruler", n, max(-1.5, min(1.5, chance.gauss(0, .6))))


# ---- setting up

def culture(a, b, neighbors=False):
    """How easily two peoples get on, from -3 to 3."""
    (open_a, arms_a, roots_a), (open_b, arms_b, roots_b) = CULTURE[a], CULTURE[b]
    kin = min(MOST_KIN, sum(ROOTS[x] for x in set(roots_a.split()) & set(roots_b.split())))
    q = kin + OPEN * (open_a + open_b - 6) + MARTIAL * abs(arms_a - arms_b)
    if not kin:
        q += STRANGERS
    if neighbors and arms_a >= 4 and arms_b >= 4:
        q += BORDER
    return max(-MOST_CULTURE, min(MOST_CULTURE, q))


def open_relations(m):
    import living
    m.memory, m.relation_news = {}, []
    m.order = sorted(m.realms)
    at = {r: i for i, r in enumerate(m.order)}
    name = {r: m.realms[r]["name"] for r in m.order}
    old, size = m.diplomacy, len(m.order)
    root = np.zeros((size, size))
    m.authored = np.zeros((size, size), bool)
    chance = living.luck(m, "relations", 0)
    vary = OPENING * living.size(m) if living.active(m) else 0
    ties = {frozenset(k): q for k, q in OLD_TIES.items()}
    live = LiveDiplomacy(m)
    known = {tuple(sorted((x["a"], x["b"]))): x for x in old.relations if x["stance"] != "war" and old.applies(x, 1)}
    for i, a in enumerate(m.order):
        for j in range(i + 1, size):
            b = m.order[j]
            row = known.get((a, b))
            written = row is not None and (row.get("score", 0) or row["stance"] != "neutral")
            q = row.get("score", 0) if written else culture(name[a], name[b], b in m.network.neighbors.get(a, ())) + ties.get(frozenset((name[a], name[b])), 0)
            root[i, j] = root[j, i] = q + max(-1, min(1, chance.gauss(0, 1) * vary))
            m.authored[i, j] = m.authored[j, i] = bool(written)
            if written and row["stance"] != "neutral":
                live.standing[a, b] = live.standing[b, a] = row["stance"]
    m.root, m.first_root = root, root.copy()
    m.trade_tie, m.first_tie = np.zeros((size, size)), np.zeros((size, size))
    m.trade_flow = np.zeros((size, size))
    m.company = np.zeros((size, size))
    m.stain = np.zeros(size)
    m.at_war, m.before_war, m.place = {}, {}, at
    m.feeling = np.clip(root, -10, 10)
    m.first_company = company(m.feeling)
    m.diplomacy, m.canon = live, dict(live.standing)
    publish(m)
    settle(m, 1, quiet=True)


# ---- the month

def start_month(m, n):
    if not active(m):
        return
    wars(m, n)
    debts(m, n)
    incidents(m, n)
    traded(m, n)
    past = remembered(m, n)
    m.stain *= .5 ** (1 / FORGIVEN)
    m.company += .15 * (company(m.feeling) - m.first_company - m.company)
    tie = m.trade_tie - m.first_tie
    m.root = np.clip(m.root + DEEP * (past + .5 * tie), m.first_root - DEEPEST, m.first_root + DEEPEST)
    m.feeling = np.clip(m.root + past + tie + m.company - np.minimum(2, m.stain[:, None] + m.stain[None, :]), -10, 10)
    np.fill_diagonal(m.feeling, 0)
    for a, b in m.at_war:
        m.feeling[m.place[a], m.place[b]] = m.feeling[m.place[b], m.place[a]] = -10
    publish(m)
    settle(m, n)


def publish(m):
    rows = np.round(m.feeling, 2).tolist()
    m.diplomacy.points = {(a, b): rows[i][j] for i, a in enumerate(m.order) for j, b in enumerate(m.order) if i != j}


def remembered(m, n):
    past = np.zeros_like(m.root)
    for (a, b), acts in m.memory.items():
        total, petty, grave, kept = 0, 0, {}, []
        for act in acts:
            q = act[1] * .5 ** ((n - act[2]) / act[3])
            if abs(q) > .05:
                kept.append(act)
                if act[0] in PETTY:
                    petty += q
                elif act[0] in GRAVE:
                    grave[act[0]] = min(q, grave.get(act[0], 0))
                else:
                    total += q
        m.memory[a, b] = kept
        total += max(-MOST_PETTY, petty) + sum(grave.values())
        i, j = m.place[a], m.place[b]
        past[i, j] = past[j, i] = max(-9, min(9, total))
    return past


def traded(m, n):
    """How much of each nation's trade is with each other nation, looking back about a year."""
    flow = np.zeros_like(m.root)
    for (buyer, c, seller), q in m.recent_suppliers.items():
        if buyer in m.place and seller in m.place:
            flow[m.place[buyer], m.place[seller]] += q * m.anchor[c]
    flow += flow.T
    np.fill_diagonal(flow, 0)
    m.trade_flow = .92 * m.trade_flow + .08 * flow
    share = m.trade_flow / np.maximum(1, m.trade_flow.sum(1, keepdims=True))
    m.trade_tie = np.minimum(MOST_TRADE, TRADE * (share + share.T)) * min(1, n / 12)
    if n <= 12:
        # Authored scores already contain the trade of 1942.
        m.first_tie = np.where(m.authored, m.trade_tie, 0)


def company(feeling):
    foes, friends = np.clip((-feeling - 4) / 2, 0, 1), np.clip((feeling - 5) / 2, 0, 1)
    against = friends @ foes
    q = np.minimum(MOST_COMPANY, COMPANY * foes @ foes) - np.minimum(MOST_COMPANY, COMPANY * (against + against.T))
    np.fill_diagonal(q, 0)
    return q


def wars(m, n):
    """Wars come from the scenario or, later, from rulers. The bitterness is remembered from the day the fighting stops."""
    now = {tuple(sorted((w["a"], w["b"]))) for w in m.config.get("wars", ()) if w["first_month"] <= n <= w["last_month"]}
    for pair in now - m.at_war.keys():
        m.at_war[pair] = n
        m.before_war[pair] = m.diplomacy.stance(*pair, n)
        tell(m, n, "war", *pair, "are at war")
    for pair in sorted(m.at_war.keys() - now):
        began = m.at_war.pop(pair)
        m.diplomacy.remember(*pair, "war", n)
        tell(m, n, "peace", *pair, "make peace")
        for side in (0, 1):
            # Nations that fought the same enemy remember each other well.
            foe, mine = pair[side], pair[1 - side]
            for friend in {a if b == foe else b for a, b in [*m.at_war, *now] if foe in (a, b)} - {mine}:
                m.diplomacy.remember(mine, friend, "same side", n, scale=min(1, (n - began) / 24))


def debts(m, n):
    """A default is resented by the lenders and noticed by everyone."""
    for r, since in getattr(m, "default_since", {}).items():
        if since == n - 1:
            m.stain[m.place[r]] += MISTRUST
            owed = {}
            for (lender, borrower, _), q in m.loans.items():
                if borrower == r:
                    lender = lender.removeprefix("bank:")
                    owed[lender] = owed.get(lender, 0) + q
            for lender, q in owed.items():
                if lender != r and q > .03 * sum(owed.values()):
                    m.diplomacy.remember(lender, r, "default", n, scale=min(1, 3 * q / sum(owed.values())))


def incidents(m, n):
    import living
    if not living.active(m):
        return
    chance, k = living.luck(m, "incidents", n), living.size(m)
    for i, a in enumerate(m.order):
        for b in m.order[i + 1:]:
            bad, good = chance.random(), chance.random()
            stance, score = m.diplomacy.stance(a, b, n), m.diplomacy.score(a, b, n)
            if stance == "war":
                continue
            quarrel = INCIDENTS.get(stance, COLD_INCIDENT if score < -1 else ANY_INCIDENT)
            # Where quarrels are common so are efforts to calm them: the score of 1942 already reflects the usual run of incidents.
            friendly = quarrel if quarrel > ANY_INCIDENT else FRIENDLY_ACT if score > 2 else ANY_FRIENDLY
            if bad < k / 12 * quarrel:
                m.diplomacy.remember(a, b, "incident", n)
                tell(m, n, "incident", a, b, "quarrel over " + ("a border incident" if b in m.network.neighbors.get(a, ()) else "an incident at sea"))
            if good < k / 12 * friendly:
                m.diplomacy.remember(a, b, "goodwill", n)
                tell(m, n, "goodwill", a, b, "exchange a friendly visit")


def tell(m, n, what, a, b, text):
    m.relation_news.append({"month": n, "what": what, "nation": a, "other": b, "text": f"{m.realms[a]['name']} and {m.realms[b]['name']} {text}"})


WORDS = {"trade": "become trading partners", "neutral": "drift apart", "rival": "become rivals", "hostile": "become open enemies"}


def settle(m, n, quiet=False):
    """Move each pair's status when its score has crossed the line."""
    d = m.diplomacy
    for i, a in enumerate(m.order):
        for j, b in enumerate(m.order[i + 1:], i + 1):
            now, q = d.standing.get((a, b), "neutral"), d.points[a, b]
            if (a, b) in m.at_war:
                new = "war"
            elif now == "war":
                new = "hostile"
            else:
                began = m.first_root[i, j]
                low, worse = FALLS.get(now, (-99, now))
                high, better = RISES.get(now, (99, now))
                if now == m.canon.get((a, b)):
                    low, high = min(low, began - SETTLED) if now != "rival" else low, max(high, began + SETTLED)
                new = worse if q <= low else better if q >= high else now
            if new == now:
                continue
            if new == "neutral":
                d.standing.pop((a, b), None)
                d.standing.pop((b, a), None)
            else:
                d.standing[a, b] = d.standing[b, a] = new
            if not quiet and "war" not in (new, now):
                text = "calm their open hostility" if now == "hostile" else "end their rivalry" if now == "rival" and new == "neutral" else "end their alliance" if now == "allied" else WORDS[new]
                tell(m, n, "status", a, b, text)


def yearly(m):
    news, m.relation_news = m.relation_news, []
    d, count = m.diplomacy, {}
    pairs = [(a, b) for i, a in enumerate(m.order) for b in m.order[i + 1:]]
    for pair in pairs:
        s = d.standing.get(pair, "neutral")
        count[s] = count.get(s, 0) + 1
    return {"events": news, "scores": {f"{a}|{b}": round(d.points[a, b], 1) for a, b in pairs}, "status": {f"{a}|{b}": s for (a, b), s in d.standing.items() if a < b},
            "count": count, "average": round(sum(d.points[p] for p in pairs) / len(pairs), 3),
            "roots": {f"{a}|{b}": round(float(m.root[m.place[a], m.place[b]]), 1) for a, b in pairs}}
