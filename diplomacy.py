"""Who the powers are, and who is at war with whom."""
import math
from dataclasses import dataclass, field

WAR = 'War'
PEACE = 'Peace'
TRADE = 'Trade'
ALLIANCE = 'Alliance'

UNCLAIMED = 'Neutral'

_NOBODY = frozenset()

# -- founding the sector's powers -----------------------------------------

REALM_FORMS = {
    'sultanate':    {'sole':      'the {name} Sultanate',
                     'principal': 'the {name} Sultanate',
                     'rival':     'Greater {name}',
                     'city':      '{name}'},
    'principality': {'sole':      'the Principality of {name}',
                     'principal': 'the Principality of {name}',
                     'rival':     'the {name} Keraton',
                     'city':      '{name}'},
    'residency':    {'sole':      'the {name} Republic',
                     'principal': 'the {name} Protectorate',
                     'rival':     'the {name} Free State',
                     'city':      '{name}'},
    'province':     {'sole':      'the {adj} Empire',
                     'principal': '{name}',
                     'rival':     'the Kingdom of {name}',
                     'city':      '{name}'},
    'native':       {'sole':      'the {name} Confederacy',
                     'principal': 'the {name} Confederacy',
                     'rival':     'the {name} League',
                     'city':      'the {name} League'},
}


def adjective(root):
    """Trengganu -> Trengganuan, Abra -> Abran. Enough for a realm name."""
    return root+('n' if root[-1].lower() in 'aeiou' else 'an')

CITY_FORM = '{name} City'

ISLAND_NAMED = ('principality',)

REALM_ROOTS = {
    'sultanate': ('Malay', 'Marudu', 'Kelantan', 'Rembau', 'Tirun', 'Johol',
                  'Tayan', 'Selangor', 'Naning', 'Kuantan', 'Segamat',
                  'Jelebu', 'Petani', 'Landak', 'Trengganu', 'Meliau'),
    'principality': ('Ponorogo', 'Blambangan', 'Jipang', 'Wirasaba', 'Sumenep',
                     'Arosbaya', 'Pamekasan', 'Surapati', 'Balega', 'Bantarangin'),
    'residency': ('Banyumas', 'Besuki', 'Kedu', 'Bagelen', 'Grobogan',
                  'Probolinggo', 'Wonosobo', 'Blora', 'Ngawi', 'Magetan'),
    'province': ('Tayabas', 'Benguet', 'Abra', 'Apayao', 'Calamba',
                 'Binalonan', 'Tanauan', 'Morong', 'Silang', 'Baliwag'),
    'native': ('Kelabit', 'Kenyah', 'Melanau', 'Bidayuh', 'Lundayeh',
               'Berawan', 'Rungus', 'Idahan', 'Tambunan', 'Keningau'),
}

TRADITION_NAVIES = {
    'sultanate':    (22, 23, 24, 25, 26, 27, 28, 29),
    'principality': (20, 32, 33, 34, 21),
    'residency':    (6, 21, 34, 25),
    'province':     (5, 12, 11, 0),
    'native':       (18, 17, 15, 30, 31),
}

REALM_COLOURS = (
    (196, 132, 38), (160, 160, 70),     # amber and ochre
    (138, 84, 176), (92, 88, 172),      # violet and indigo
    (34, 150, 142), (214, 96, 42), (176, 62, 128), (120, 124, 44),
    (86, 164, 206), (150, 96, 64), (198, 106, 118),
    (124, 60, 92), (58, 128, 112),      # plum and jade
)

GREAT_ISLAND = 30_000.0
PRINCIPAL_SHARE = .66

PLACE_STANDING = {'City': 3, 'Town': 2, 'Village': 1, 'Anchorage': 0}
ENTREPOT = 50_000
CITY_STATE_PLACES = ('City',)


SEATS_PER_SCALE = 4.0


def scale_of(holdings):
    """What weight a country carries, from the number of seats it holds."""
    return round(holdings/SEATS_PER_SCALE, 3)


def tier_of(holdings):
    """What weight a realm carries, from the ground it holds."""
    if holdings >= 6:
        return 'Great'
    if holdings >= 3:
        return 'Middle'
    return 'Small' if holdings == 2 else 'City state'


def island_axis(outline):
    """The long axis of a landmass: its two furthest-apart headlands."""
    return max(((a, b) for n, a in enumerate(outline) for b in outline[n+1:]),
               key=lambda ab: math.dist(ab[0], ab[1]))


def _along(point, head, tail):
    """How far along the axis a point lies, 0 at the head and 1 at the tail."""
    dx, dy = tail[0]-head[0], tail[1]-head[1]
    span = dx*dx+dy*dy
    if span <= 0:
        return 0.0
    return ((point[0]-head[0])*dx+(point[1]-head[1])*dy)/span


def divide_island(here, land, board):
    """Draw the frontier across a great island, and deal out the ground."""
    outline = next((l['polygon'] for l in board.land if l['id'] == land), None)
    lf = board.landform
    if len(here) < 4 or lf.land_area(land) < GREAT_ISLAND or not outline:
        return [here]
    head, tail = island_axis(outline)
    country = [p for p in lf.provinces if p['land'] == land]
    if not country:
        return [here]
    spread = sorted(((_along((p['x'], p['y']), head, tail), p.get('area', 1))
                     for p in country), key=lambda row: row[0])
    whole = sum(area for _t, area in spread) or 1.0
    first_half = sum(a for t, a in spread if t <= .5)
    if first_half < whole-first_half:
        spread = [(1.0-t, a) for t, a in reversed(spread)]
        head, tail = tail, head
    running, cut = 0.0, 1.0
    for t, area in spread:
        running += area
        if running >= PRINCIPAL_SHARE*whole:
            cut = t
            break
    greater, lesser = [], []
    for i in here:
        (greater if _along((i.x, i.y), head, tail) <= cut else lesser).append(i)
    # A frontier that leaves one side with nothing is not a frontier.
    return [greater, lesser] if greater and lesser else [here]


def found_powers(world, taken_palettes=()):
    """Draw the sector's political map."""
    from nations import NATIONS
    board = world.board
    lf = board.landform
    homes = set(board.home_land.values())
    districts = lf.name_districts(world.islands)

    by_land = {}
    for i in world.islands:
        if i.geo_id in homes or i.geo_id is None:
            continue
        by_land.setdefault(i.geo_id, []).append(i)

    divisions = {}
    for land, here in by_land.items():
        here.sort(key=lambda i: (-len(lf.provinces_of(i.id)), i.id))
        divisions[land] = divide_island(here, land, board)
    order = sorted(by_land, key=lambda land: (len(divisions[land]) < 2, land))

    spent_roots, spent_palettes = set(), set(taken_palettes)
    powers, holdings = [], {}
    colours = list(REALM_COLOURS)
    ground = {l['id']: l['name'].replace(' Island', '').replace(' Islet', '')
              for l in board.land}
    for land in order:
        here = by_land[land]
        tradition = next((districts[i.id]['tradition']
                          for i in here if i.id in districts), 'native')
        alone = len(divisions[land]) == 1
        for rank, seats in enumerate(divisions[land]):
            tier = tier_of(len(seats))
            shape = ('city' if tier == 'City state'
                     else 'sole' if alone
                     else 'principal' if rank == 0 else 'rival')
            form = REALM_FORMS[tradition][shape]
            seat = max(seats, key=lambda i: (PLACE_STANDING.get(i.place, 0),
                                             i.people, -i.id))
            if (alone and len(seats) == 1 and seat.people >= ENTREPOT
                    and seat.place in CITY_STATE_PLACES):
                root = seat.name            # Brunei-fashion: the city is the country
            elif (alone and tradition in ISLAND_NAMED
                  and tier != 'City state' and ground.get(land)):
                root = ground[land]         # a principality is named for its island
            else:
                root = next(r for r in REALM_ROOTS[tradition]
                            if r not in spent_roots)
            spent_roots.add(root)
            pool = TRADITION_NAVIES.get(tradition, ())
            palette = next((p for p in pool if p not in spent_palettes),
                           next(p for p in range(len(NATIONS))
                                if p not in spent_palettes))
            spent_palettes.add(palette)
            powers.append(Power(
                key=root, name=form.format(name=root, adj=adjective(root)),
                short=root,
                tradition=tradition, tier=tier,
                home_land=land, capital=seat.id, palette=palette,
                colour=list(colours[len(powers) % len(colours)]),
                scale=scale_of(len(seats))))
            for i in seats:
                holdings[i.id] = root
    people = {}
    for i in world.islands:
        if i.id in holdings:
            people[holdings[i.id]] = people.get(holdings[i.id], 0)+i.district_people
    townsmen = [p for p in powers
                if p.tier == 'City state' and p.tradition != 'native']
    if townsmen:
        first = max(townsmen, key=lambda p: (people.get(p.key, 0), p.key))
        first.name = CITY_FORM.format(name=first.short)
    return powers, holdings


@dataclass
class Power:
    """A country: the thing a `side` string names."""
    key: str
    name: str = ''            # 'the Sultanate of Sekampung'
    short: str = ''
    tradition: str = ''       # sultanate, principality, residency, province, native
    tier: str = 'Great'       # Great, Middle, Small, City state
    home_land: int = -1       # the landmass it comes from
    capital: int = -1         # island id of its administrative seat
    palette: int = 0          # index into nations.NATIONS: ship names and officers
    colour: list = field(default_factory=lambda: [150, 156, 150])
    scale: float = 1.0        # economy and establishment, 1.0 being a home island
    player: bool = False
    extinct: bool = False
    # How it bargains and when it fights. Read by the staffs, not here.
    temper: dict = field(default_factory=dict)
    navy: str = ''
    army: str = ''


@dataclass
class Relation:
    """What two powers have agreed, and how they feel about it."""
    a: str
    b: str
    stance: str = PEACE
    opinion: float = 0.0      # -100 to 100, each toward the other
    since: float = 0.0
    pact: dict = field(default_factory=dict)
    truce_until: float = 0.0


class Diplomacy:
    """Mixed into World. Owns `powers`, `relations` and the enemy cache."""

    def init_diplomacy(self, powers=()):
        self.powers = {p.key: p for p in powers}
        self.relations = {}
        self._enemies = {}
        self._enemy_list = {}
        self._me = next((p.key for p in self.powers.values() if p.player), None)

    # -- whose war it is ---------------------------------------------------

    @property
    def me(self):
        """The power the player commands."""
        return self._me

    def set_commander(self, key):
        """Hand the sector's command to one power, and take it from the rest."""
        if key is not None and key not in self.powers:
            raise KeyError(f'no such power: {key}')
        for side, power in self.powers.items():
            power.player = side == key
        self._me = key
        return key

    def mine(self, side):
        """True for the player's own side. The commonest question there is."""
        return side == self._me

    # -- the register ------------------------------------------------------

    def add_power(self, power):
        self.powers[power.key] = power
        self._enemies.setdefault(power.key, _NOBODY)
        if power.player:
            self._me = power.key
        return power

    def power(self, side):
        return self.powers.get(side)

    def power_name(self, side):
        held = self.powers.get(side)
        return held.name if held is not None and held.name else side

    def is_power(self, side):
        """False for unclaimed ground, which is a side string but not a country."""
        return side in self.powers

    def automatic(self, side):
        """Whose forces the staff moves without being handed them."""
        held = self.powers.get(side)
        return held is not None and not held.player and not held.extinct

    def staff_order(self):
        """Sides in the order their staffs sit, the player's last."""
        return sorted((s for s, p in self.powers.items() if not p.extinct),
                      key=lambda s: self.powers[s].player)

    def by_side(self, first, step=0.0):
        """One entry per power, staggered so their timers do not collide."""
        return {side: first+step*n for n, side in enumerate(self.powers)}

    # -- stance ------------------------------------------------------------

    @staticmethod
    def pair(a, b):
        return (a, b) if a <= b else (b, a)

    def relation(self, a, b):
        """The standing between two powers, opened at peace if it is new."""
        if a == b or not (self.is_power(a) and self.is_power(b)):
            return None
        key = self.pair(a, b)
        found = self.relations.get(key)
        if found is None:
            found = Relation(a=key[0], b=key[1], since=getattr(self, 'time', 0.0))
            self.relations[key] = found
        return found

    def stance(self, a, b):
        """War, Peace, Trade or Alliance. Unclaimed ground is always at peace."""
        if a == b:
            return ALLIANCE
        found = self.relations.get(self.pair(a, b))
        return found.stance if found is not None else PEACE

    def set_stance(self, a, b, stance, note=''):
        """Change the standing between two powers and rebuild the cache."""
        standing = self.relation(a, b)
        if standing is None or standing.stance == stance:
            return standing
        was = standing.stance
        standing.stance = stance
        standing.since = getattr(self, 'time', 0.0)
        if stance == WAR:
            self.conduct(a, b, 'war_declared', spreads=False)
        elif was == WAR:
            self.conduct(a, b, 'peace_made')
        self.refresh_enemies()
        if hasattr(self, 'chronicle'):
            self.chronicle.record(getattr(self, 'time', 0.0), 'stance_changed',
                                  a=standing.a, b=standing.b, previous=was,
                                  stance=stance, reason=note)
        return standing

    def provoke(self, aggressor, victim, reason=''):
        """The first shot is the declaration."""
        if (aggressor == victim or not self.is_power(aggressor)
                or not self.is_power(victim) or self.at_war(aggressor, victim)
                or self.truce(aggressor, victim)):
            return False
        self.set_stance(aggressor, victim, WAR, reason or 'An act of war.')
        for other, share in self.neighbours_of(victim):
            if other != aggressor and not self.powers[other].extinct:
                self.adjust_opinion(aggressor, other,
                                    self.CONDUCT['war_declared']*share,
                                    'war_declared')
        self.note(f'{self.power_name(victim)} is at war with '
                  f'{self.power_name(aggressor)}.')
        if getattr(self, 'powers', {}).get(victim) and (
                self.powers[aggressor].player or self.powers[victim].player):
            self.alert = 'War declared'
        return True

    TRUCE = 7*1440.0

    def truce(self, a, b):
        """Whether these two are forbidden to take the guns up again."""
        standing = self.relations.get(self.pair(a, b))
        return (standing is not None
                and standing.truce_until > getattr(self, 'time', 0.0))

    def set_truce(self, a, b, span=None):
        standing = self.relation(a, b)
        if standing is None:
            return None
        standing.truce_until = (getattr(self, 'time', 0.0)
                                + (self.TRUCE if span is None else span))
        return standing

    def refresh_enemies(self):
        """Rebuild the O(1) lookup `at_war` reads."""
        found = {side: set() for side in self.powers}
        for standing in self.relations.values():
            if standing.stance != WAR:
                continue
            if standing.a in found and standing.b in found:
                found[standing.a].add(standing.b)
                found[standing.b].add(standing.a)
        self._enemies = {side: frozenset(v) for side, v in found.items()}
        self._enemy_list = {side: tuple(sorted(v)) for side, v in found.items()}

    # -- the questions the simulation asks ---------------------------------

    def at_war(self, a, b):
        """The only hostility test in the game."""
        return b in self._enemies.get(a, _NOBODY)

    def enemies_of(self, side):
        """Membership only. To iterate them, use `enemy_order`."""
        return self._enemies.get(side, _NOBODY)

    def enemy_order(self, side):
        """Every power this one is at war with, in a reproducible order."""
        return self._enemy_list.get(side, ())

    def at_war_at_all(self, side):
        return bool(self._enemies.get(side))

    def friendly(self, a, b):
        """Same flag, or bound to it by treaty."""
        return a == b or self.stance(a, b) in (TRADE, ALLIANCE)

    def trades_with(self, a, b):
        """Whether a cargo of one may be landed at a harbour of the other."""
        return a == b or self.stance(a, b) in (TRADE, ALLIANCE)

    def pact_share(self, side, other):
        """What share of a cargo lifted from `other`'s ground `side` keeps."""
        if side == other or not self.trades_with(side, other):
            return None
        standing = self.relations.get(self.pair(side, other))
        terms = standing.pact if standing is not None else None
        if not terms:
            return None
        if terms.get('until', 0.0) and self.time > terms['until']:
            return None
        split = float(terms.get('split', .5))
        return split if terms.get('for') == side else 1.0-split

    def principal_foe(self, side):
        """The enemy that matters most: the one holding the most ground."""
        enemies = self._enemies.get(side)
        if not enemies:
            return None
        if len(enemies) == 1:
            return next(iter(enemies))
        held = {}
        for i in self.islands:
            if i.side in enemies:
                held[i.side] = held.get(i.side, 0)+1
        return max(sorted(enemies), key=lambda s: held.get(s, 0))

    # -- opinion -----------------------------------------------------------

    OPINION_FLOOR, OPINION_CEILING = -100.0, 100.0

    CONDUCT = {
        'war_declared':     -35.0,
        'settlement_taken': -25.0,
        'ship_sunk':         -3.0,
        'peace_made':         12.0,
    }

    PUBLIC = ('war_declared', 'settlement_taken')

    COLD = -40.0

    OPINION_COOLING = 3.0

    NEIGHBOURHOOD = 260.0
    ISLAND_SHARE = .6
    WITNESS_SHARE = .35

    def regard(self, a, b):
        """How two governments stand, -100 to 100. Strangers are at zero."""
        if a == b:
            return self.OPINION_CEILING
        standing = self.relations.get(self.pair(a, b))
        return standing.opinion if standing is not None else 0.0

    def adjust_opinion(self, a, b, amount, reason=''):
        """Move the standing between two powers, within the bounds."""
        if not amount:
            return None
        standing = self.relation(a, b)
        if standing is None:
            return None
        standing.opinion = max(self.OPINION_FLOOR,
                               min(self.OPINION_CEILING,
                                   standing.opinion+amount))
        return standing

    def _map_neighbours(self):
        """Who is close enough to care, worked out once from the ground."""
        seats = {}
        for side, power in self.powers.items():
            seat = next((i for i in self.islands if i.id == power.capital), None)
            if seat is not None:
                seats[side] = (seat.x, seat.y, power.home_land)
        found = {}
        for side in self.powers:
            here = seats.get(side)
            near = []
            if here is not None:
                for other, there in seats.items():
                    if other == side:
                        continue
                    if here[2] >= 0 and here[2] == there[2]:
                        near.append((other, self.ISLAND_SHARE))
                    elif math.dist(here[:2], there[:2]) <= self.NEIGHBOURHOOD:
                        near.append((other, self.WITNESS_SHARE))
            found[side] = tuple(sorted(near))
        self._neighbours = found
        return found

    def neighbours_of(self, side):
        """The powers near enough to take an interest, with their share."""
        found = getattr(self, '_neighbours', None)
        if found is None or side not in found:
            found = self._map_neighbours()
        return found.get(side, ())

    def conduct(self, actor, against, kind, scale=1.0, spreads=None):
        """Somebody has done something, and the sector has noticed."""
        worth = self.CONDUCT.get(kind, 0.0)*scale
        if not worth or not (self.is_power(actor) and self.is_power(against)):
            return 0.0
        if spreads is None:
            spreads = kind in self.PUBLIC
        self.adjust_opinion(actor, against, worth, kind)
        if spreads and worth < 0:
            for other, share in self.neighbours_of(against):
                if other == actor or self.powers[other].extinct:
                    continue
                self.adjust_opinion(actor, other, worth*share, kind)
        return worth

    def cool_opinions(self, days):
        """Time passing, and the sector forgetting at its own rate."""
        step = self.OPINION_COOLING*days
        if step <= 0:
            return
        for standing in self.relations.values():
            if standing.stance == WAR or not standing.opinion:
                continue
            if standing.opinion > 0:
                standing.opinion = max(0.0, standing.opinion-step)
            else:
                standing.opinion = min(0.0, standing.opinion+step)

    # -- losing ------------------------------------------------------------

    def reweigh(self, side):
        """Re-read a country's weight off the ground it now holds."""
        held = self.powers.get(side)
        if held is None:
            return None
        seats = sum(1 for i in self.islands if i.side == side)
        held.scale = scale_of(seats)
        held.tier = tier_of(seats)
        return held

    def seat_of_government(self, side):
        """The place a realm would be run from, of the ground it holds."""
        seats = [i for i in self.islands if i.side == side]
        if not seats:
            return None
        return max(seats, key=lambda i: (PLACE_STANDING.get(i.place, 0),
                                         i.people, -i.id))

    def move_capital(self, side):
        """Shift the seat of government to whatever is left."""
        held = self.powers.get(side)
        seat = self.seat_of_government(side)
        if held is None or seat is None:
            return None
        for i in self.islands:
            if i.capital and i.side == side and i.id != seat.id:
                i.capital = False
        seat.capital = True
        held.capital = seat.id
        self.grade_ports()
        seat.battery = max(seat.battery, self.CAPITAL_BATTERY)
        seat.garrison = max(seat.garrison, self.CAPITAL_GARRISON)
        return seat

    def sue_for_peace(self, side, reason=''):
        """End every war this power is in, on whatever terms are going."""
        ended = []
        for other in self.enemy_order(side):
            self.set_stance(side, other, PEACE,
                            reason or 'Capitulation.')
            self.set_truce(side, other)
            ended.append(other)
        return ended

    def capitulate(self, side, to=None):
        """The seat of government has fallen, so the war is over."""
        held = self.powers.get(side)
        if held is None or not self.at_war_at_all(side):
            return []
        ended = self.sue_for_peace(side, 'The capital has fallen.')
        if not ended:
            return []
        self.note(f'{self.power_name(side)} sues for peace.')
        if self.mine(side) or any(self.mine(e) for e in ended):
            self.alert = 'Peace'
        self.chronicle.record(self.time, 'capitulation', side=side,
                              to=to, made_peace_with=list(ended))
        return ended

    def strike_off(self, side, to=None):
        """A power that holds no ground at all is no longer a power."""
        held = self.powers.get(side)
        if held is None or held.extinct:
            return False
        if any(i.side == side for i in self.islands):
            return False
        self.sue_for_peace(side, 'There is nothing left to fight for.')
        for key in [k for k in self.relations if side in k]:
            del self.relations[key]
        held.extinct = True
        held.capital = -1
        self.refresh_enemies()
        self.note(f'{self.power_name(side)} has ceased to exist.')
        self.chronicle.record(self.time, 'struck_off', side=side, to=to)
        if self.mine(side):
            self.alert = 'Your realm has fallen'
            if to is not None:
                self.winner = to
        return True

    def settlement_lost(self, side, place, to=None, ceded=False):
        """What losing one place does to the country that held it."""
        if not self.is_power(side):
            return
        if to is not None and not ceded:
            self.conduct(to, side, 'settlement_taken')
        fell = bool(place.capital)
        place.capital = False
        if not any(i.side == side for i in self.islands):
            self.strike_off(side, to)
            if fell:
                self.grade_ports()
        elif fell:
            self.move_capital(side)
            self.capitulate(side, to)

    # -- persistence -------------------------------------------------------

    def diplomacy_data(self):
        from dataclasses import asdict
        return {'powers': [asdict(p) for p in self.powers.values()],
                'relations': [asdict(r) for r in self.relations.values()]}

    def load_diplomacy(self, data, fallback=()):
        """Rebuild from a save, or found the powers afresh for an older one."""
        from dataclasses import fields as dc_fields
        records = (data or {}).get('powers') or []
        if not records:
            self.init_diplomacy(fallback)
            return False
        allowed = {f.name for f in dc_fields(Power)}
        self.init_diplomacy([Power(**{k: v for k, v in r.items() if k in allowed})
                             for r in records])
        allowed = {f.name for f in dc_fields(Relation)}
        for r in (data.get('relations') or []):
            standing = Relation(**{k: v for k, v in r.items() if k in allowed})
            self.relations[self.pair(standing.a, standing.b)] = standing
        self.refresh_enemies()
        return True
