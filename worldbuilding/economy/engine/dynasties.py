"""Living world, stage 1: royal families and great houses. Switched on by the feature "dynasties".

People are born, marry, have children and die at rates that fit wealthy families of the 1940s. Royals marry mostly into
their own nation's great houses; a match with another crown is rarer and needs friendly relations. When a ruler dies the
throne passes on, sometimes to a child with a regent and sometimes with a quarrel.

Each house has power and a feeling about its crown, and houses have feelings about each other. Marriages, disputed
successions and time change them. For now they decide marriages and quarrels only; the crown's levers come later.

Members of great houses have no names unless canon gives one. A royal child is named after an older relative.
"""
import re
from collections import Counter

from warfighting_reform import on
from world_1942 import CHARACTER, FAMILIES, HOPES, HOUSES, MATCHES, TRAITS

GROWN = 18
WEDS = {"m": ((21, .09), (24, .17), (30, .15), (36, .08), (45, .03), (60, 0)), "f": ((18, .10), (21, .20), (27, .16), (33, .08), (40, .03), (50, 0))}
FERTILE = ((17, .20), (20, .30), (25, .30), (30, .22), (35, .12), (40, .035), (45, 0))   # chance a year of a birth, by the wife's age
WANTS = (1, .95, .75, .50, .32, .20, .12)     # the same by how many children the couple has already
BARREN = .08                 # couples who cannot have children
INFANT, TODDLER, YOUNG = .035, .006, .002     # yearly chance of death under 1, under 5 and under 20
ADULT, AGEING = .0028, .088  # at 35, and how fast it grows with each year of age after that
CHILDBED = .003              # mothers who die in childbirth
FOREIGN = {True: .55, False: .22}     # weight of each point of friendship abroad, for a ruler or heir and for others
LESSER = .6                  # weight of marrying into a family of no great note
KEPT = .3                    # weight of a house the royal family already married into in the last generation
WEDDING = 2.5                # what a royal wedding adds to a house's feeling about the crown
JILTED = .4                  # what the other houses lose
SETTLE = .004                # share of the way a house's feeling returns to its usual level each month

KNOWN_AS = {"Young-Nephew": "Sekar's nephew", "Elder-Brother": "Sekar's elder brother", "Younger-Sister": "Oyang's younger sister"}   # canon gives no names


def active(m):
    return on(m, "dynasties")


def luck(m, topic, n):
    import living
    return living.luck(m, "family-" + topic, n)


# ---- setting up

def person(m, realm, house, sex, age, n=0, name=None, royal=False, parents=(), place=None):
    m.next_person += 1
    p = {"id": m.next_person, "name": name, "sex": sex, "born": n - round(age * 12), "realm": realm, "house": house, "royal": royal,
         "parents": tuple(parents), "spouse": None, "alive": True, "place": place, "children": 0, "weds": True}
    m.people[p["id"]] = p
    return p


def wed(m, a, b, chance):
    a["spouse"], b["spouse"] = b["id"], a["id"]
    barren = chance.random() < BARREN and not a["children"] and not b["children"]
    a["barren"] = b["barren"] = barren
    a["weds"] = b["weds"] = False


def open_dynasties(m):
    ids = {row["name"]: r for r, row in m.realms.items()}
    chance = luck(m, "opening", 0)
    m.people, m.next_person, m.crown, m.regent, m.law, m.dynasty, m.named_heir = {}, 0, {}, {}, {}, {}, {}
    m.family_news, m.royal_weddings = [], []        # weddings: (month, realm, house or realm of the husband or wife)
    m.houses, m.house_ties = {}, {}
    for nation, text in HOUSES.items():
        if nation in ids:
            for row in text.split(","):
                *name, trade, power, loyal = row.split()
                name = " ".join(name)
                m.houses[ids[nation], name] = {"trade": trade, "power": float(power), "crown": float(loyal), "usual": float(loyal)}
    for (r, a) in m.houses:
        for (q, b) in m.houses:
            if r == q and a < b:
                same = m.houses[r, a]["trade"] == m.houses[q, b]["trade"]
                m.house_ties[r, a, b] = round(chance.uniform(-3, 3) - 1.5 * same, 2)
    open_houses(m, chance)
    for block in re.split(r"^@", FAMILIES.strip(), flags=re.M)[1:]:
        head, *lines = block.strip().split("\n")
        nation, house, law = (x.strip() for x in head.split("|"))
        if nation in ids:
            open_family(m, ids, ids[nation], house, law, lines, chance)
    for line in MATCHES.strip().split("\n"):
        name, body, *house, nation, whom = line.split()
        if nation in ids:
            person(m, ids[nation], " ".join(house), body[0], int(body[1:]) + chance.random(), name=name)["hoped"] = whom
    named = {(m.people[k]["realm"], m.people[k]["name"]): k for k in m.people if m.people[k]["royal"]}
    m.hopes = {frozenset((named[ids[a], x], named[ids[b], y])) for a, x, b, y in HOPES if a in ids and b in ids}
    m.character = {}
    for r in m.realms:
        if r in m.crown:
            m.character[governs(m, r)["id"]] = dict(zip(TRAITS, CHARACTER[m.realms[r]["name"]]))


def open_houses(m, chance):
    """A couple at the head of each great house, and their children. The oldest are married already."""
    for (r, house) in m.houses:
        age = chance.randint(44, 62)
        man, wife = person(m, r, house, "m", age), person(m, r, "", "f", age - chance.randint(1, 8))
        wed(m, man, wife, chance)
        for _ in range(chance.choice((2, 3, 3, 4, 4, 5))):
            child = person(m, r, house, chance.choice("mf"), max(1, wife_age(m, wife) - chance.randint(20, 36)), parents=(man["id"], wife["id"]))
            man["children"] += 1
            wife["children"] += 1
            if age_of(child, 0) > 28 and chance.random() < .8:
                wed(m, child, person(m, r, "", "f" if child["sex"] == "m" else "m", age_of(child, 0)), chance)


def wife_age(m, wife):
    return int(age_of(wife, 0))


def open_family(m, ids, r, house, law, lines, chance):
    known = {}
    ruler_age = max(20, max(int(l.split()[1][1:]) for l in lines if " ruler" in l))
    m.law[r], m.dynasty[r] = law, house
    old = person(m, r, house, "m", ruler_age + 55, name=None, royal=True)
    father = person(m, r, house, "m", ruler_age + 28, name=None, royal=True, parents=(old["id"],))
    old["alive"] = father["alive"] = False
    known["~~"], known["~"], read = old, father, []
    for line in lines:
        came = re.search(r"<(.*?)>", line)
        into = re.search(r" >([^<]*)$", line)
        words = re.sub(r"<.*?>| >[^<]*$", "", line).split()
        name, body, rest = words[0], words[1], words[2:]
        outside = came and not any(w[0] == "+" for w in rest)
        p = person(m, r, came.group(1).split("@")[0] if outside else house, body[0], int(body[1:]) + chance.random(), name=name, royal=True)
        if came:
            origin = came.group(1).split("@")
            p["from"] = ids.get(origin[1], r) if len(origin) > 1 else r
        p["married_in"] = bool(outside) or name == "Samira"
        known[name] = p
        read.append((p, rest, into))
    # Parents and husbands may stand below their children and wives in the list, so ties are made once everyone is known.
    for p, rest, into in read:
        p["parents"] = tuple(known[x]["id"] for w in rest if w[0] == "+" for x in w[1:].split("+"))
        for x in p["parents"]:
            m.people[x]["children"] += 1
    for p, rest, into in read:
        for w in rest:
            if w[0] == "=":
                wed(m, p, known[w[1:]], chance)
        if into:
            other = into.group(1).strip().split("@")
            s = person(m, ids.get(other[1], r) if len(other) > 1 else r, other[0] if other[0] != "?" else "", "f" if p["sex"] == "m" else "m",
                       age_of(p, 0) + chance.uniform(-4, 2))
            wed(m, p, s, chance)
            if len(other) > 1:
                p["place"] = "away"
        if "dead" in rest:
            p["alive"] = False
        if "away" in rest or p["place"] == "away":
            p["place"], p["weds"] = "away", False
        if "ruler" in rest:
            m.crown[r] = p["id"]
        if "regent" in rest:
            m.regent[r] = p["id"]
            p["weds"] = name == "Nahla"
        if "widowed" in rest or age_of(p, 0) >= 40 and not p["spouse"]:
            p["weds"] = False
    for p in known.values():
        if p["spouse"] and not m.people[p["spouse"]]["alive"]:
            p["spouse"] = None
    m.named_heir[r] = next((known[l.split()[0]]["id"] for l in lines if " heir" in l), None)


# ---- who is who

def age_of(p, n):
    return (n - p["born"]) / 12


def curve(rows, age):
    return next((q for start, q in reversed(rows) if age >= start), 0)


def governs(m, r):
    """The person who really rules: the regent while the ruler is a child."""
    return m.people[m.regent.get(r) or m.crown[r]]


def traits(m, r):
    return m.character[governs(m, r)["id"]]


def title(m, p):
    if p["name"]:
        born = re.match(r"(\w+)s-(Eldest|Second|Third|Fourth)$", p["name"])
        return f"{born.group(1)}'s {born.group(2).lower()} child" if born else KNOWN_AS.get(p["name"]) or re.sub("-(the)-|^(Old|Little)-", lambda x: x.group(0).replace("-", " "), p["name"])
    kind = "son" if p["sex"] == "m" else "daughter"
    return f"a {kind} of House {p['house']}" if p["house"] else "a member of a lesser family"


def kids(m, p):
    return sorted((q for q in m.people.values() if p["id"] in q["parents"]), key=lambda q: q["born"])


def line_of(m, r, p, seen):
    """The heirs that come through one person, in order: each child followed by that child's own children."""
    rows = kids(m, p)
    if m.law[r] == "sons":
        rows = [q for q in rows if q["sex"] == "m"] + [q for q in rows if q["sex"] == "f"]
    out = []
    for q in rows:
        if q["id"] in seen:
            continue
        seen.add(q["id"])
        if q["alive"] and q["realm"] == r and q["place"] != "away" and q["royal"]:
            out.append(q)
        out += line_of(m, r, q, seen)
    return out


def heirs(m, r):
    """Everyone who could inherit, nearest first: the ruler's own line, then the lines of the father and grandfather."""
    ruler, seen, out = m.people[m.crown[r]], {m.crown[r]}, []
    chosen = m.people.get(m.named_heir.get(r))
    if chosen and chosen["alive"]:
        out.append(chosen)
        seen.add(chosen["id"])
        out += line_of(m, r, chosen, seen)
    at = [ruler]
    if ruler.get("married_in"):   # Samira holds the crown through her late husband
        at += [m.people[q] for k in kids(m, ruler) for q in k["parents"] if q != ruler["id"]]
    while at:
        for p in at:
            out += line_of(m, r, p, seen)
        at = [m.people[q] for p in at for q in p["parents"] if q in m.people and q != ruler["id"]]
    return out


def close_kin(m, a, b):
    """Share a parent or grandparent, or one is the other's forebear."""
    def up(p, steps):
        found = {p["id"]}
        for _ in range(steps):
            found |= {q for i in found if i in m.people for q in m.people[i]["parents"]}
        return found
    return bool(up(a, 2) & up(b, 2))


# ---- the month

def start_month(m, month, n):
    if not active(m):
        return
    chance = luck(m, "month", n)
    for p in [p for p in m.people.values() if p["alive"]]:
        if chance.random() < dies(p, n, m) / 12:
            die(m, p, n, chance)
    for p in [p for p in m.people.values() if p["alive"] and p["sex"] == "f" and p["spouse"]]:
        birth(m, p, n, chance)
    weddings(m, n, chance)
    for r, k in list(m.regent.items()):
        if age_of(m.people[m.crown[r]], n) >= GROWN:
            m.regent.pop(r)
            new_ruler(m, r, n, chance, f"{title(m, m.people[m.crown[r]])} comes of age and rules {m.realms[r]['name']}")
    for h in m.houses.values():
        h["crown"] += SETTLE * (h["usual"] - h["crown"])


def dies(p, n, m):
    import living
    age = age_of(p, n)
    q = INFANT if age < 1 else TODDLER if age < 5 else YOUNG if age < 20 else ADULT * 2.718281828 ** (AGEING * max(0, age - 35))
    if p["sex"] == "f" and age > 40:
        q *= .78
    return min(.9, q * living.sickness(m, p["realm"]))


def news(m, n, what, realm, text, **more):
    m.family_news.append({"month": n, "what": what, "nation": realm, "text": text, **more})


def die(m, p, n, chance):
    p["alive"] = False
    if p["spouse"]:
        s = m.people[p["spouse"]]
        s["spouse"] = None
        s["weds"] = s["place"] != "away" and age_of(s, n) < (45 if s["sex"] == "m" else 38) and s["id"] not in m.regent.values()
    r = p["realm"]
    if p["id"] == m.crown.get(r):
        succeed(m, r, n, chance)
    elif p["id"] == m.regent.get(r):
        name_regent(m, r, n)
        new_ruler(m, r, n, chance, f"{title(m, p)}, regent of {m.realms[r]['name']}, dies at {int(age_of(p, n))}; {title(m, governs(m, r))} takes over")
    elif p["royal"] and p["name"] and p["place"] != "away" and not p.get("married_in"):
        if p["id"] == m.named_heir.get(r):
            m.named_heir[r] = None
            news(m, n, "heir dies", r, f"{title(m, p)}, heir of {m.realms[r]['name']}, dies at {int(age_of(p, n))}")


def succeed(m, r, n, chance):
    old, name = m.people[m.crown[r]], m.realms[r]["name"]
    rows = heirs(m, r)
    text = f"{title(m, old)} of {name} dies at {int(age_of(old, n))}"
    if not rows:
        # Nobody is left: the most powerful house that stands well with the crown takes the throne.
        (_, house), _ = max(((k, h) for k, h in m.houses.items() if k[0] == r), key=lambda x: x[1]["power"] + .3 * x[1]["crown"])
        grown = [p for p in m.people.values() if p["alive"] and p["realm"] == r and p["house"] == house and 20 <= age_of(p, n) < 60]
        new = min(grown, key=lambda p: p["born"], default=None) or person(m, r, house, "m", 35, n)
        new.update(royal=True, name=new["name"] or f"the first {house}", married_in=False)
        for k in kids(m, new):
            k["royal"] = True
        m.dynasty[r] = house
        m.crown[r], m.named_heir[r] = new["id"], None
        m.regent.pop(r, None)
        text += f". The royal line has ended, and House {house} takes the throne"
        quarrel(m, r, chance, 3)
        return new_ruler(m, r, n, chance, text, what="new dynasty")
    new = rows[0]
    m.crown[r], m.named_heir[r] = new["id"], None
    m.regent.pop(r, None)
    text += f"; {title(m, new)}, {int(age_of(new, n))}, takes the throne"
    if age_of(new, n) < GROWN:
        name_regent(m, r, n)
        text += f", with {title(m, governs(m, r))} as regent"
    rival = next((p for p in rows[1:] if p["sex"] == "m" and age_of(p, n) >= 21 and not p.get("married_in")), None)
    doubt = .10 + .30 * (age_of(new, n) < GROWN) + .25 * (new["sex"] == "f" and m.law[r] == "sons")
    if rival and chance.random() < doubt:
        text += f". {title(m, rival)} disputes it, and the great houses take sides"
        quarrel(m, r, chance, 2)
        return new_ruler(m, r, n, chance, text, what="disputed succession")
    new_ruler(m, r, n, chance, text)


def name_regent(m, r, n):
    """The child's mother or father, or else the nearest grown relative."""
    child = m.people[m.crown[r]]
    near = [m.people[k] for k in child["parents"] if k in m.people and m.people[k]["alive"]] + heirs(m, r)
    near = [p for p in near if age_of(p, n) >= 20]
    p = near[0] if near else person(m, r, "", "m", 50, n, name="a council of ministers", royal=True)
    p["weds"] = False
    m.regent[r] = p["id"]


def quarrel(m, r, chance, size):
    for (q, _), h in m.houses.items():
        if q == r:
            h["crown"] = max(-10, min(10, h["crown"] + chance.uniform(-size, size * .3)))


def new_ruler(m, r, n, chance, text, what="new ruler"):
    p = governs(m, r)
    if p["id"] not in m.character:
        # Children take after a parent who ruled, but not closely.
        before = next((m.character[k] for k in p["parents"] if k in m.character), None)
        m.character[p["id"]] = {t: max(1, min(10, round(.45 * (before[t] if before else 5.5) + .55 * 5.5 + chance.gauss(0, 2)))) for t in TRAITS}
    news(m, n, what, r, text)
    if hasattr(m.diplomacy, "new_ruler"):
        m.diplomacy.new_ruler(r)


def birth(m, wife, n, chance):
    man = m.people[wife["spouse"]]
    if wife.get("barren") or not man["alive"]:
        return
    have = wife["children"]
    q = curve(FERTILE, age_of(wife, n)) * WANTS[min(have, len(WANTS) - 1)]
    if chance.random() >= q / 12 or n - wife.get("last_birth", -99) < 14:
        return
    wife["last_birth"] = n
    royal = next((p for p in (man, wife) if p["royal"] and not p.get("married_in") and p["place"] != "away"), None)
    root = royal or (man if man["house"] else wife)
    sex = "m" if chance.random() < .512 else "f"
    if royal is wife and not man["royal"] and man["house"] and m.law[wife["realm"]] == "sons" and wife["id"] not in (m.crown[wife["realm"]], m.named_heir.get(wife["realm"])):
        royal, root = None, man      # a princess who married into a great house has children of that house
    child = person(m, root["realm"], root["house"], sex, 0, n, royal=bool(royal), parents=(man["id"], wife["id"]))
    man["children"] += 1
    wife["children"] += 1
    if royal:
        r = royal["realm"]
        used = {x["name"] for q in (man, wife) for x in kids(m, q)}
        proper = [p for p in m.people.values() if p["name"] and p["royal"] and p["sex"] == sex
                  and not re.search(r"Eldest|Second|Third|Fourth|Old-|Little|Young|council|first|Sister|Brother|prince", p["name"])]
        # Family names first, then names of the same part of the world.
        names = lambda near: sorted({re.sub("-the-.*|-II$", "", p["name"]) for p in proper if near(p)} - used)
        pool = names(lambda p: p["realm"] == r) or names(lambda p: p["realm"][:2] == r[:2])
        child["name"] = chance.choice(pool) if pool else "a prince" if sex == "m" else "a princess"
        # A son of the ruler, or any child where the eldest inherits, comes before a brother or sister named as heir.
        chosen = m.people.get(m.named_heir.get(r))
        if m.crown[r] in child["parents"] and chosen and m.crown[r] not in chosen["parents"] and (sex == "m" or m.law[r] == "eldest"):
            m.named_heir[r] = None
        if {man["id"], wife["id"]} & {m.crown[r], m.named_heir.get(r)}:
            news(m, n, "birth", r, f"A {'son' if sex == 'm' else 'daughter'}, {title(m, child)}, is born to {title(m, royal)} of {m.realms[r]['name']}")
    if chance.random() < CHILDBED:
        die(m, wife, n, chance)


# ---- marriages

def seeking(m, n):
    return [p for p in m.people.values() if p["alive"] and p["weds"] and not p["spouse"] and age_of(p, n) >= (21 if p["sex"] == "m" else 18)]


def suits(m, a, b, n):
    if a["sex"] == b["sex"]:
        return False
    man, woman = (a, b) if a["sex"] == "m" else (b, a)
    gap = (woman["born"] - man["born"]) / 12
    return -6 <= gap <= 14 and not close_kin(m, a, b)


def recent(m, r, other, n, years=30):
    return any(q == r and x == other and n - when < 12 * years for when, q, x in m.royal_weddings)


def weddings(m, n, chance):
    free = seeking(m, n)
    chance.shuffle(free)
    first = lambda p: 0 if p["id"] in m.crown.values() else 1 if p["id"] in m.named_heir.values() else 2 if p["royal"] else 3
    taken = set()
    for p in sorted(free, key=first):
        if p["id"] in taken:
            continue
        need = curve(WEDS[p["sex"]], age_of(p, n)) * (1.6 if first(p) < 2 else 1)
        if chance.random() >= need / 12:
            continue
        options = []
        for q in free:
            if q["id"] in taken or q is p or not suits(m, p, q, n):
                continue
            w = weight(m, p, q, n, first(p) < 2)
            if w > 0:
                options.append((w, q))
        options.append((LESSER * (1 if p["royal"] else 2), None))
        pick = chance.choices([q for _, q in options], [w for w, _ in options])[0]
        if pick is None:
            pick = person(m, p["realm"], "", "f" if p["sex"] == "m" else "m", max(18, age_of(p, n) + chance.uniform(-5, 2) * (1 if p["sex"] == "m" else -1)), n)
        taken |= {p["id"], pick["id"]}
        marry(m, p, pick, n, chance)


def weight(m, p, q, n, great):
    if frozenset((p["id"], q["id"])) in m.hopes or any(x.get("hoped") and x["hoped"] == y["name"] for x, y in ((p, q), (q, p))):
        # Canon hopes for this match. It still needs friendly enough courts.
        return 6 if p["realm"] == q["realm"] or m.diplomacy.score(p["realm"], q["realm"], n) > 0 else 0
    if p["realm"] != q["realm"]:
        if not (p["royal"] and q["royal"]) or m.diplomacy.stance(p["realm"], q["realm"], n) in ("rival", "hostile", "war"):
            return 0
        friendly = m.diplomacy.score(p["realm"], q["realm"], n)
        return FOREIGN[great] * max(0, friendly - 1) * (KEPT if recent(m, p["realm"], q["realm"], n) else 1) / 4
    if p["royal"] and q["royal"]:
        return .1       # distant branches of one royal family
    if p["royal"] or q["royal"]:
        house = m.houses.get((p["realm"], (q if p["royal"] else p)["house"]))
        if not house or house["crown"] < -4:
            return 0
        return house["power"] / 5 * (1 + .1 * house["crown"]) * (KEPT if recent(m, p["realm"], (q if p["royal"] else p)["house"], n) else 1)
    if p["house"] == q["house"]:
        return 0
    tie = m.house_ties.get((p["realm"], *sorted((p["house"], q["house"]))), 0)
    return 0 if tie < -4 else 1 + .15 * tie


def marry(m, p, q, n, chance):
    wed(m, p, q, chance)
    if not p["royal"] and not q["royal"]:
        key = p["realm"], *sorted((p["house"], q["house"]))
        if key in m.house_ties:
            m.house_ties[key] = min(10, m.house_ties[key] + 2.5)
        return
    if p["realm"] != q["realm"]:
        order = {x["id"]: i for r in (p["realm"], q["realm"]) for i, x in enumerate(heirs(m, r))}
        rank = lambda x: -1 if x["id"] == m.crown[x["realm"]] else order.get(x["id"], 99)
        stays, goes = sorted((p, q), key=rank)
        r, other = stays["realm"], goes["realm"]
        goes.update(place="away")
        news(m, n, "royal wedding", r, f"{title(m, stays)} of {m.realms[r]['name']} marries {title(m, goes)} of {m.realms[other]['name']}", other=other)
        m.royal_weddings += [(n, r, other), (n, other, r)]
        if hasattr(m.diplomacy, "remember"):
            great = min(rank(p), rank(q)) <= 0
            m.diplomacy.remember(r, other, "wedding", n, scale=1 if great else .5)
        return
    royal, spouse = (p, q) if p["royal"] else (q, p)
    r, house = royal["realm"], spouse["house"]
    if not spouse["royal"]:
        spouse.update(royal=True, married_in=True)
    m.royal_weddings.append((n, r, house))
    if (r, house) in m.houses:
        for (x, h), row in m.houses.items():
            if x == r:
                row["crown"] = min(10, row["crown"] + WEDDING) if h == house else max(-10, row["crown"] - JILTED)
    if royal["id"] in (m.crown[r], m.named_heir.get(r)) or heirs(m, r)[:1] == [royal]:
        news(m, n, "wedding", r, f"{title(m, royal)} of {m.realms[r]['name']} marries {title(m, spouse)}", house=house)
    elif (r, house) in m.houses:
        news(m, n, "minor wedding", r, f"{title(m, royal)} of {m.realms[r]['name']} marries {title(m, spouse)}", house=house)


# ---- reports

def yearly(m):
    n = m.current_month
    out = {"events": m.family_news, "rulers": {}, "houses": {}, "ties": {f"{r}|{a}|{b}": round(q, 1) for (r, a, b), q in m.house_ties.items()}}
    for r in m.crown:
        p, rows = governs(m, r), heirs(m, r)
        out["rulers"][r] = {"name": title(m, p), "age": int(age_of(p, n)), "regent": r in m.regent, "traits": m.character[p["id"]], "dynasty": m.dynasty[r],
                            "heir": title(m, rows[0]) if rows else None, "heirs": len(rows),
                            "young": sum(age_of(q, n) < 20 for q in rows)}
        out["houses"][r] = {h: [round(row["power"], 1), round(row["crown"], 1)] for (x, h), row in m.houses.items() if x == r}
    m.family_news = []
    return out
