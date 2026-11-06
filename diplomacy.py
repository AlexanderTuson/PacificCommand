"""Who the powers are, and who is at war with whom.

Before this, hostility was written inline about seventy times, almost
always as a bare `x.side != y.side`. That reads correctly only while
there are exactly two sides: the moment a third holds a hull, every pair
on the board is at war with every other pair, in targeting, torpedoes,
coastal batteries, shore bombardment, field combat and the staff's choice
of objective, with nobody having declared anything.

So hostility gets one definition. `at_war` is the only question the
simulation asks, and it is answered out of a cache rather than by walking
the treaty list, because it is asked inside the per-ship loop of every
tick. The cache is rebuilt in `set_stance` and nowhere else.

Nothing here decides policy. It records what has been agreed and answers
questions about it; what the powers do about each other is the staffs'
business.
"""
import math
from dataclasses import dataclass, field

WAR = 'War'
PEACE = 'Peace'
TRADE = 'Trade'
ALLIANCE = 'Alliance'
STANCES = (WAR, PEACE, TRADE, ALLIANCE)

# Ground nobody holds. It is a side string like any other so that the
# existing comparisons keep working, but it is never a power: nothing can
# be at war with it, and it has no treasury, no shipping and no opinion.
UNCLAIMED = 'Neutral'

_NOBODY = frozenset()

# -- founding the sector's powers -----------------------------------------

# A realm is never named for an island, a settlement, a province or a
# district. A country and the places inside it are different things, and
# a sector where the Sultanate of Natuna rules Natuna out of Natuna Town
# reads as though nobody had thought about it. So realms get a fifth name
# pool of their own, sharing no root with any of the other four — the
# same discipline `landform.name_districts` already keeps for districts.
#
# What a realm is called follows its island's tradition, which is already
# set by `landform.ISLAND_TRADITION`, so a country and the districts
# inside it read as one culture. Where an island carries two realms the
# larger takes the grander form and its rival the lesser one, which is
# most of what tells you which is which at a glance.
# Three forms to a tradition: the realm that leads its island, a rival
# carved off the end of somebody else's, and a country that is a single
# harbour. Mostly adjective and noun rather than "the X of Y" — a sector
# where every country is named to the same pattern reads as a list.
REALM_FORMS = {
    # Four standings, not three. 'sole' is a realm that holds a whole
    # island with nobody to argue: it styles itself more grandly than a
    # 'principal', which may be the larger half of a divided island but
    # has a rival on its own ground and is named plainly for it.
    #
    # A sultanate's rival is not a second sultanate. It is the far end
    # of the island that never answered to the capital, and it calls
    # itself Greater — which is a claim rather than a description, and
    # tells you most of what you need to know about the border.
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

# One city-state is big enough to be spoken of as a city rather than a
# country: the most populous that is not already a league of villages.
CITY_FORM = '{name} City'

# The one tradition whose realms are named for their land rather than
# for a people or a house. A sultanate speaks for the Malays and a
# confederacy for the Kelabit, but a principality is a court that rules
# an island and is called after it — so where a principality holds a
# whole island to itself, it takes that island's name. This is the only
# place in the sector a country is named after a piece of geography,
# and it is deliberate rather than an oversight.
ISLAND_NAMED = ('principality',)

REALM_ROOTS = {
    # 'Malay' leads the pool so the sector's first sultanate speaks for
    # the whole people rather than for one district of them, and its
    # rival on the same island reads as the lesser house by contrast.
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

# Which of the forty fleet palettes suits each tradition, so a sultanate's
# ships carry Malay names and a captaincy's Iberian ones. Indices into
# `nations.NATIONS`; whichever the two belligerents have taken is skipped.
TRADITION_NAVIES = {
    'sultanate':    (22, 23, 24, 25, 26, 27, 28, 29),
    'principality': (20, 32, 33, 34, 21),
    'residency':    (6, 21, 34, 25),
    'province':     (5, 12, 11, 0),
    'native':       (18, 17, 15, 30, 31),
}

# Thirteen map colours that are neither the belligerents' blue and red
# nor the green of the land. Ordered so that consecutive entries are
# cousins: the two realms sharing an island take a pair, and the chart
# reads as one island divided rather than two unrelated countries that
# happen to touch.
#
# Thirteen, not eleven: the sector has eleven realms today because the
# two home islands are still held outside the register, and Phase 3
# founds those as realms too. With eleven the allocator wrapped and
# two pairs of countries shared a colour — invisible until somebody
# looked closely at the chart, which is the worst kind of bug to ship.
#
# The last two were picked by measured separation rather than by eye
# (scratchpad palette.py): every colour here stands at least 66 apart
# from every other under a green-weighted RGB metric, which is the gap
# between violet and indigo — a pair deliberately close because they
# share Siargao.
REALM_COLOURS = (
    (196, 132, 38), (160, 160, 70),     # amber and ochre
    (138, 84, 176), (92, 88, 172),      # violet and indigo
    (34, 150, 142), (214, 96, 42), (176, 62, 128), (120, 124, 44),
    (86, 164, 206), (150, 96, 64), (198, 106, 118),
    (124, 60, 92), (58, 128, 112),      # plum and jade
)

# An island this big carries two realms rather than one. On this board it
# picks out Natuna and Siargao, which hold 24 of the sector's 46
# settlements between them and would otherwise be two enormous powers.
GREAT_ISLAND = 30_000.0
# How much of a divided island lies behind the dominant realm's border.
# An even split is the least interesting thing a frontier can be, and it
# left Natuna carrying two great powers rather than a great power and a
# rival that resents it.
#
# Measured across three campaigns, .66 is also the steadiest value there
# is: it is the only one of .62 to .78 that deals Natuna eight-to-five
# and Siargao seven-to-four in all of them. Lower and Natuna comes out
# even in some wars; higher and it tips to nine-to-four in others. The
# settlement sites themselves shift a little from campaign to campaign,
# so a share near a tier boundary makes the whole political map wobble.
PRINCIPAL_SHARE = .66

# What makes one settlement the seat of government rather than another.
# Standing first, then people: a realm is run from its principal city,
# which is not necessarily the place that administers the most country
# and not necessarily on the coast. Several of this board's capitals
# stand inland, which means taking one needs an army marching up from a
# beachhead rather than a battleship standing off it.
PLACE_STANDING = {'City': 3, 'Town': 2, 'Village': 1, 'Anchorage': 0}
# The one case where a realm takes the name of a place: a city-state in
# the Brunei and Singapore sense, where the city *is* the country. It
# has to be a city alone on its island — a town carved off the end of a
# larger island is a rival principality, not a city-state, and a jetty
# with three thousand people behind it is neither. On this board nothing
# clears the bar, so every realm is named for itself; raise ENTREPOT and
# lower the standing required to let a harbour speak for its country.
ENTREPOT = 50_000
CITY_STATE_PLACES = ('City',)


# Settlements to one unit of `scale`. A country's weight is the ground
# it holds: the trickle into its treasury, what its mines turn out, and
# how large an establishment its staff will try to keep. Four is chosen
# so that the two belligerents, with five settlements each, come out a
# little above parity and the one-harbour city-states at a quarter.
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
    """Draw the frontier across a great island, and deal out the ground.

    The border is a line across the *island*, not a division of the
    settlements: it runs square across the long axis at the point where
    the dominant realm has `PRINCIPAL_SHARE` of the country behind it,
    and every settlement answers to whichever side of it they stand on.

    Measuring from the settlements instead looked simpler and was wrong
    twice over. Taking the place that administers the most country as
    one seat and the furthest place from it as the other put Natuna's
    capital in the middle of the island and divided it twelve to one.
    Taking the two furthest-apart settlements fixed that but left the
    frontier moving from campaign to campaign, because eight of the
    board's forty-six settlement names are rolled per campaign rather
    than with the map — so the ends moved, and the border moved with
    them. Provinces and coastlines do not move, so the border drawn
    from them is the same in every war, and which half of Natuna the
    Sultanate holds is worth knowing before you sail.
    """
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
    # Orient the axis so the principal realm is the half with more
    # country behind it, then move the line until it holds its share.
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
    """Draw the sector's political map.

    Every settlement that is not on a home island comes under one of the
    realms founded here. Deterministic throughout — the division is made
    from settlement positions and province counts, and the names are
    dealt from fixed pools in a fixed order, so the politics of the
    sector are as learnable from one campaign to the next as the chart
    is. Returns the powers and a map of island id to the key holding it.
    """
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

    # Work out the divisions first, then take the split islands in hand
    # before the rest, so each of them draws a neighbouring pair of
    # colours and reads on the chart as one island in two hands.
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
            # The seat of government: the realm's principal city, not
            # the end-of-island anchor the division was measured from.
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
    # One city-state is a city before it is a country. The largest of
    # them says so in its name — but not one that is already a league of
    # villages, where the point is that there is no single city in it.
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
    """A country: the thing a `side` string names.

    `key` is that string. It is what sits on an island, a ship, a
    division, a formation and a campaign, which is why it is short and
    why it never changes once a campaign has begun.
    """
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
    # Overrun: holds no ground, has no government, keeps no staff. The
    # record stays so that the chronicle, the loss list and the ships
    # still afloat can go on naming it.
    extinct: bool = False
    # How it bargains and when it fights. Read by the staffs, not here.
    temper: dict = field(default_factory=dict)
    # The kind of navy and the kind of army this realm has a taste
    # for, rolled once at the founding and kept for the campaign.
    # They lean the opening order of battle and then go on deciding
    # what the yards lay down and the depots raise, so a realm that
    # opened as a flotilla is still a flotilla at the end — which is
    # what gives a save a character rather than a size.
    navy: str = ''
    army: str = ''


@dataclass
class Relation:
    """What two powers have agreed, and how they feel about it.

    `a` and `b` are stored in sorted order so that the pair is the same
    whichever way round it is asked for.
    """
    a: str
    b: str
    stance: str = PEACE
    opinion: float = 0.0      # -100 to 100, each toward the other
    since: float = 0.0
    # A trade pact's terms: the split of a cargo's proceeds, and when it
    # lapses. Empty until something has been signed.
    pact: dict = field(default_factory=dict)
    # When the guns may be taken up again. A capitulation that can be
    # undone on the next tick is not a capitulation.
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
        """The power the player commands.

        Everything the interface calls *mine* — this treasury, these
        ships, this contact plot — belongs to whoever this is. It was
        the literal `'Blue'` in two hundred places, which was true only
        while there was one playable country.
        """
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
        """Whose forces the staff moves without being handed them.

        Everybody's but the player's. He keeps his fleet unless he gives
        a formation over, which is what `Formation.auto` marks — so the
        test at a call site is nearly always `automatic(side) or f.auto`.
        """
        held = self.powers.get(side)
        return held is not None and not held.player and not held.extinct

    def staff_order(self):
        """Sides in the order their staffs sit, the player's last.

        His is last because his campaigns are only ever reactions to
        forces he has handed over, and because it is the order the
        opponent's staff has always run in.

        A country that has been struck off keeps no staff: there is no
        treasury to spend, no ground to garrison and no government to
        decide anything.
        """
        return sorted((s for s, p in self.powers.items() if not p.extinct),
                      key=lambda s: self.powers[s].player)

    def by_side(self, first, step=0.0):
        """One entry per power, staggered so their timers do not collide.

        Thirteen staffs all sitting down on the same tick, or thirteen
        convoy clocks all expiring together, is a spike in the frame the
        player sees rather than work spread over the day it belongs to.
        """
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
        """Change the standing between two powers and rebuild the cache.

        The one place a war starts or ends. Everything that asks `at_war`
        is reading what this wrote.
        """
        standing = self.relation(a, b)
        if standing is None or standing.stance == stance:
            return standing
        was = standing.stance
        standing.stance = stance
        standing.since = getattr(self, 'time', 0.0)
        # Going to war and coming out of it are the two things that move
        # a standing furthest, and both pass through here whoever began
        # them. The cascade to the neighbours is suppressed and left to
        # `provoke`, the only caller that knows who struck first — a
        # stance set any other way has no aggressor to blame.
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
        """The first shot is the declaration.

        Nobody in the sector hands over a harbour because a fleet asked
        for it, and until there is a foreign office to ask through there
        has to be some way for a war to begin — so an unanswered act of
        war begins one. Landing on a country's beach, shelling its
        harbour, firing on its shipping or marching on its towns puts
        you at war with it from that moment, whoever you are.

        This outlives the negotiating table rather than standing in for
        it. What a foreign office adds later is not the ability to start
        a war; it is the chance to get what you wanted without one.
        """
        if (aggressor == victim or not self.is_power(aggressor)
                or not self.is_power(victim) or self.at_war(aggressor, victim)
                or self.truce(aggressor, victim)):
            return False
        self.set_stance(aggressor, victim, WAR, reason or 'An act of war.')
        # Who struck first is known here and nowhere else, so this is
        # where the victim's neighbours get to have an opinion about it.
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

    # How long a beaten country is left alone. A capitulation that the
    # winner's own besieging divisions undo on the next tick is not a
    # capitulation, and the first shot being the declaration means the
    # war restarts by itself unless something says it may not.
    #
    # Seven days, because that is long enough to be a settlement rather
    # than a pause in the shooting and short enough that a campaign ten
    # days long still has something to do afterwards. It is a stopgap
    # with a date on it: Phase 4's foreign office replaces it with
    # terms somebody actually agreed to.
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
        """Rebuild the O(1) lookup `at_war` reads.

        Walking the treaty list per question would put a dictionary scan
        inside the targeting loop of every ship on every tick. This is
        rebuilt only when a stance changes, which happens a handful of
        times in a campaign.
        """
        found = {side: set() for side in self.powers}
        for standing in self.relations.values():
            if standing.stance != WAR:
                continue
            if standing.a in found and standing.b in found:
                found[standing.a].add(standing.b)
                found[standing.b].add(standing.a)
        self._enemies = {side: frozenset(v) for side, v in found.items()}
        # The same thing in a fixed order, for the places that *iterate*
        # the enemies rather than ask about one. Python randomises string
        # hashing per process, so walking the set itself would deal a
        # ship's targets in a different order from one run of the same
        # seed to the next — and a campaign that cannot be replayed
        # cannot be benchmarked or debugged.
        self._enemy_list = {side: tuple(sorted(v)) for side, v in found.items()}

    # -- the questions the simulation asks ---------------------------------

    def at_war(self, a, b):
        """The only hostility test in the game.

        A side is never at war with itself, and never with unclaimed
        ground: a settlement nobody holds has no quarrel with anyone,
        though its garrison will still fight a landing.
        """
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
        """What share of a cargo lifted from `other`'s ground `side` keeps.

        None where there is no pact to lift it under. The terms are
        stored once, naming the signatory they belong to, because the
        relation itself keeps its pair in sorted order and a bare
        number would not say which end of it was which.
        """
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
        """The enemy that matters most: the one holding the most ground.

        Wanted where a single opposing capital or home port is needed
        rather than a list — which force to measure yourself against,
        whose harbour a raider should work back from. None when a power
        is at war with nobody.
        """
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

    # One number for the pair, not two, one each way. A grievance is a
    # state of the relationship rather than a sentiment somebody holds:
    # a country whose shipping you have sunk is not on cordial terms
    # with you however warmly you regard it, and what a negotiation has
    # to price is the standing between the two governments. Two numbers
    # would have had to be kept in step at every site that writes one,
    # and nothing in the game would ever have read them apart.
    OPINION_FLOOR, OPINION_CEILING = -100.0, 100.0

    # What conduct is worth. The scale is set from the top down: a war
    # declared and a settlement taken together put a pair at -60, which
    # is far enough below `COLD` that nothing will be signed between
    # them until it has cooled for the better part of a fortnight. A
    # hull is worth a twentieth of that, so a raiding campaign poisons
    # a relationship by degrees rather than at a stroke.
    CONDUCT = {
        'war_declared':     -35.0,
        'settlement_taken': -25.0,
        'ship_sunk':         -3.0,
        'peace_made':         12.0,
    }

    # Which acts the rest of the sector takes personally, and which are
    # a matter between the two governments concerned. Landing on
    # somebody's beach is public; a hull going down a hundred miles out
    # to sea is not, and having every neighbour mind would make a
    # raiding campaign cost more standing than a conquest.
    #
    # A property of the act rather than of the call site, because the
    # first cut passed a flag at each of the four and the one place
    # that forgot it was not the simulation but a test — which is the
    # same mistake waiting for the fifth caller.
    PUBLIC = ('war_declared', 'settlement_taken')

    # Below this nobody signs anything, whatever it is worth: there is
    # a point at which a government will not be seen at the same table.
    COLD = -40.0

    # How fast a grievance fades, in points a day toward zero. Three is
    # chosen against the campaign rather than against the calendar: a
    # single sunk hull is forgotten in a day, a war declared takes
    # twelve, and a country that took a settlement off you is still not
    # speaking to you at the end of a twenty-day campaign. A grudge
    # that outlives the war it came from is the point of having one.
    OPINION_COOLING = 3.0

    # How far apart two capitals can be and still take an interest in
    # each other's quarrels, in the chart's own units.
    NEIGHBOURHOOD = 260.0
    # What a bystander takes personally. Sharing an island is most of
    # it — the next war is visibly coming up the same road — and being
    # merely within reach is a good deal less.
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
        """Who is close enough to care, worked out once from the ground.

        Built from the seats of government as they stood at the
        founding and never rebuilt. Who holds what changes all through
        a campaign; which countries are each other's neighbours does
        not, and a realm driven back to one village is still the
        neighbour it always was.
        """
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
        """Somebody has done something, and the sector has noticed.

        The four acts that move opinion are chokepoints already — a war
        declared, a settlement taken, a hull sunk, a peace made — so
        this is called from four places in the whole simulation and from
        none of them inside a per-tick loop.

        A public act of war is also noticed by the victim's
        neighbours, at a share of what the victim thinks of it. That
        is most of what makes a conquering power friendless: taking
        the ground is one relationship spent, and being seen to take
        it is four more. `PUBLIC` says which acts those are; `spreads`
        is there to override it and is otherwise left alone.
        """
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
        """Time passing, and the sector forgetting at its own rate.

        A war in progress does not cool. Nothing is being forgotten
        while it is still happening, and letting a grievance decay
        under fire would have two countries drifting back toward
        indifference in the middle of fighting each other.
        """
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
        """Re-read a country's weight off the ground it now holds.

        `scale` was struck once at the founding and never moved again,
        which meant a realm reduced to its last village went on drawing
        the income, the output and the establishment of the country it
        had been. Conquest is supposed to be worth something and defeat
        is supposed to cost something; this is where both happen.
        """
        held = self.powers.get(side)
        if held is None:
            return None
        seats = sum(1 for i in self.islands if i.side == side)
        held.scale = scale_of(seats)
        held.tier = tier_of(seats)
        return held

    def seat_of_government(self, side):
        """The place a realm would be run from, of the ground it holds.

        The same test `found_powers` makes when it founds one: standing
        first, then people. A realm driven out of its capital is run
        from its next city, which is often inland and sometimes a
        village — but it is a seat, and a seat has a slipway.
        """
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
        # The capital floor lives in the port rating, so a new seat does
        # not get its slipway until the harbours are graded again.
        self.grade_ports()
        # Its defences are raised here rather than by `grade_settlements`,
        # which re-reads every settlement off the census and would undo
        # the damage the rest of the sector has taken this campaign.
        # Raised, never lowered: a government moving to a village does
        # not conjure a fortress, it just stops being undefended.
        seat.battery = max(seat.battery, self.CAPITAL_BATTERY)
        seat.garrison = max(seat.garrison, self.CAPITAL_GARRISON)
        return seat

    def sue_for_peace(self, side, reason=''):
        """End every war this power is in, on whatever terms are going.

        There are no terms, because there is no foreign office yet to
        negotiate any. What a beaten country does here is stop fighting;
        what the winner gets for it is the ground he has already taken.
        """
        ended = []
        for other in self.enemy_order(side):
            self.set_stance(side, other, PEACE,
                            reason or 'Capitulation.')
            self.set_truce(side, other)
            ended.append(other)
        return ended

    def capitulate(self, side, to=None):
        """The seat of government has fallen, so the war is over.

        A country goes on existing without its capital — it moves the
        government to whatever city it has left and keeps its ships, its
        army and its trade. What it stops doing is fighting, because the
        thing that was being fought over is gone.
        """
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
        """A power that holds no ground at all is no longer a power.

        Its treaties go with it: a country nobody can make war on or
        peace with has no business in the register of standings, and
        leaving it there would have thirteen staffs going on consulting
        a relation with a government that does not exist.

        What it does *not* do is sink anything. A squadron whose country
        has been overrun is still afloat, still crewed and still where
        it was; it simply has nowhere to refuel, which settles the
        matter soon enough and settles it in the open where the player
        can watch it happen.
        """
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
            # As close to an ending as this game has, and it is the
            # player's: there is no realm left to command.
            self.alert = 'Your realm has fallen'
            if to is not None:
                self.winner = to
        return True

    def settlement_lost(self, side, place, to=None, ceded=False):
        """What losing one place does to the country that held it.

        Called from `take_settlement`, which is the only writer of
        `island.side` and therefore the only place that can know.

        `ceded` is ground handed over at a negotiating table. The
        bookkeeping is identical — a capital lost by treaty is a
        capital lost — but the standing between the two does not fall,
        because nothing was done to anybody.
        """
        if not self.is_power(side):
            return
        if to is not None and not ceded:
            self.conduct(to, side, 'settlement_taken')
        # A captured capital is not the captor's capital. He has one of
        # his own, and a realm with two seats of government draws two
        # slipways out of the port rating.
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
        """Rebuild from a save, or found the powers afresh for an older one.

        Saves written before the powers existed carry none, so they are
        given the two the campaign was fought between and put back at war
        with each other, which is where they left off.
        """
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
