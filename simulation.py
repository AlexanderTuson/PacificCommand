"""Pacific Command: deterministic, display-independent prototype simulation."""
from dataclasses import dataclass, field, asdict, fields
import math
import random
import json
from types import SimpleNamespace
from nations import NATIONS, nation, pick_name
from chronicle import Chronicle
from rumours import Rumours
from geography import Board, WIDTH, HEIGHT, within, MAP_SEED
from operations import (
    Operations, Formation, Battle, Campaign, PORT_TRADE, MERCHANT_BASE,
    MATERIALS as _SHIPPED_AS_TONNAGE,
)
from officers import OfficerCorps, Officer
from aicommand import HighCommand
from aitactics import FleetTactics
from armycommand import ArmyCommand
import telemetry
from combathelm import CombatHelm, COMBAT_ORDERS
from navalhonours import NavalHonours
from campaigncontrol import CampaignControl
from chancellery import Chancellery
from diplomacy import Diplomacy, Power, found_powers, WAR, UNCLAIMED, scale_of, tier_of

LEGACY_RED_BUILD_TIME = .7
INCOME = 0.07  # ~100 credits a day

CAMPAIGN_START = (1942, 3, 1)
_MONTHS = ('Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec')
_MONTH_DAYS = (31,28,31,30,31,30,31,31,30,31,30,31)


CALENDAR_SCALE = 30


def span_days(minutes):
    """A span of simulated minutes, in days on the campaign calendar."""
    return minutes/1440.0*CALENDAR_SCALE


def calendar(minutes):
    """Simulated minutes since campaign start -> (year, month, day, hour, minute)."""
    year, month, day = CAMPAIGN_START
    total = int(minutes)
    day += (total//1440)*CALENDAR_SCALE
    hour = total//60 % 24
    minute = total % 60
    while True:
        length = _MONTH_DAYS[month-1]+(1 if month == 2 and year % 4 == 0 else 0)
        if day <= length:
            break
        day -= length
        month += 1
        if month > 12:
            month = 1; year += 1
    return year, month, day, hour, minute


def datestamp(minutes, clock=True):
    year, month, day, hour, minute = calendar(minutes)
    text = f'{day:02} {_MONTHS[month-1]} {year}'
    return f'{text}  {hour:02}:{minute:02}' if clock else text
ROLES = ('Fighter', 'Dive bomber', 'Torpedo bomber', 'Scout', 'Land bomber')
# cost, build minutes, category; accelerated procurement for this game scenario.
DAY = 1440
CATALOG = {
    'BB': (1400,5*DAY,'Ships'), 'CA': (750,2.85*DAY,'Ships'), 'CL': (550,1.9*DAY,'Ships'),
    'DD': (400,1.2*DAY,'Ships'), 'AP': (350,.95*DAY,'Ships'),
    'Port works': (180,2.4*DAY,'Facilities'), 'Coastal battery': (200,2.1*DAY,'Facilities'),
    'Garrison': (140,1.7*DAY,'Facilities'),
    'Infantry':  (150,1.0*DAY,'Troops'),
    'Marines':   (210,1.4*DAY,'Troops'),
    'Artillery': (260,1.6*DAY,'Troops'),
    'Armour':    (340,2.1*DAY,'Troops'),
}

def item_name(key):
    return SPECS[key][0] if key in SPECS else key

PORT_LEVELS = ['No harbour', 'Jetty', 'Small port', 'Port', 'Naval base', 'Fleet base']
PORT_MIN_REPAIR = 1      # a ship can lie alongside and be worked on
PORT_MIN_BUILD = 3       # a slipway big enough to lay down a warship

MATERIALS = {
    'Oil':     'Fuel oil, and the lubricants a turbine will not run without.',
    'Iron':    'Steel plate, frames and structural members. Nothing is built without it.',
    'Rubber':  'Seals, gaskets, insulation and tyres.',
    'Copper':  'Wiring, shell driving bands, condenser tube.',
    'Coal':    'Yard furnaces, shore power and older boilers.',
    'Rice':    'Rations. An army eats before it does anything else.',
    'Wheat':   'Rations, and flour for the bakeries ashore.',
}
assert set(MATERIALS) == set(_SHIPPED_AS_TONNAGE), 'material lists have drifted'
# The two that feed men rather than yards. Troops will draw on these.
FOOD = ('Rice', 'Wheat')
MATERIAL_ORDER = ('Iron', 'Oil', 'Rubber', 'Copper', 'Coal', 'Rice', 'Wheat')

# Mercantile produce. Sold rather than stockpiled: it comes back as credits.
TRADE_GOODS = ('Copra', 'Rice', 'Timber', 'Spices', 'Quinine', 'Hemp', 'Pearl shell',
               'Sugar', 'Coffee', 'Tobacco', 'Sago', 'Rattan', 'Camphor', 'Gutta-percha')


MATERIAL_COST = {
    'BB': {'Iron': 150, 'Oil': 140, 'Copper': 18, 'Coal': 30},
    'CA': {'Iron': 80,  'Oil': 78,  'Copper': 11, 'Rubber': 10},
    'CL': {'Iron': 55,  'Oil': 54,  'Copper': 7,  'Rubber': 8},
    'DD': {'Iron': 32,  'Oil': 34,  'Copper': 4,  'Rubber': 8},
    'AP': {'Iron': 26,  'Oil': 30,  'Rubber': 14, 'Rice': 20},
    'AK': {'Iron': 20,  'Oil': 24,  'Copper': 3},
    'Port works':     {'Iron': 40, 'Coal': 25, 'Copper': 6},
    'Coastal battery': {'Iron': 45, 'Oil': 10, 'Copper': 5},
    'Garrison':        {'Iron': 12, 'Rubber': 8, 'Rice': 10},
    'Infantry':  {'Rubber': 6},
    'Marines':   {'Rubber': 10},
    'Artillery': {'Rubber': 12, 'Iron': 30},
    'Armour':    {'Rubber': 18, 'Iron': 45, 'Oil': 30},
}

FOOD_COST = {'Infantry': 30, 'Marines': 32, 'Artillery': 24, 'Armour': 26}

STARTING_STOCK = {'Iron': 320, 'Oil': 330, 'Rubber': 90, 'Copper': 55,
                  'Coal': 120, 'Rice': 200, 'Wheat': 140}

HOME_OUTPUT = {'Iron': 2.2, 'Oil': 1.8, 'Coal': .6, 'Rice': .6,
               'Copper': .5, 'Rubber': .5, 'Wheat': .3}

BROAD = 150   # a turret covers everything except a cone behind its own ship
BEAM = 68     # torpedo tubes train out to the beam

MOUNTS = {
 'BB': [{'name':'A turret','weapon':'gun','station':.46,'centre':0,'arc':BROAD,'share':.28},
        {'name':'B turret','weapon':'gun','station':.26,'centre':0,'arc':BROAD,'share':.28},
        {'name':'X turret','weapon':'gun','station':-.30,'centre':180,'arc':BROAD,'share':.22},
        {'name':'Y turret','weapon':'gun','station':-.48,'centre':180,'arc':BROAD,'share':.22}],
 'CA': [{'name':'A turret','weapon':'gun','station':.44,'centre':0,'arc':BROAD,'share':.30},
        {'name':'B turret','weapon':'gun','station':.24,'centre':0,'arc':BROAD,'share':.28},
        {'name':'X turret','weapon':'gun','station':-.40,'centre':180,'arc':BROAD,'share':.42},
        {'name':'Starboard tubes','weapon':'torpedo','station':-.04,'centre':90,'arc':BEAM,'share':0},
        {'name':'Port tubes','weapon':'torpedo','station':-.04,'centre':270,'arc':BEAM,'share':0}],
 'CL': [{'name':'A turret','weapon':'gun','station':.42,'centre':0,'arc':BROAD,'share':.36},
        {'name':'X turret','weapon':'gun','station':-.40,'centre':180,'arc':BROAD,'share':.34},
        {'name':'Starboard wing','weapon':'gun','station':.04,'centre':90,'arc':80,'share':.15},
        {'name':'Port wing','weapon':'gun','station':.04,'centre':270,'arc':80,'share':.15},
        {'name':'Starboard tubes','weapon':'torpedo','station':-.14,'centre':90,'arc':BEAM,'share':0},
        {'name':'Port tubes','weapon':'torpedo','station':-.14,'centre':270,'arc':BEAM,'share':0}],
 'DD': [{'name':'A gun','weapon':'gun','station':.44,'centre':0,'arc':BROAD,'share':.5},
        {'name':'X gun','weapon':'gun','station':-.42,'centre':180,'arc':BROAD,'share':.5},
        {'name':'Starboard tubes','weapon':'torpedo','station':0,'centre':90,'arc':74,'share':0},
        {'name':'Port tubes','weapon':'torpedo','station':0,'centre':270,'arc':74,'share':0}],
 'AP': [{'name':'Stern gun','weapon':'gun','station':-.42,'centre':180,'arc':170,'share':1.0}],
 'AK': [{'name':'Stern gun','weapon':'gun','station':-.42,'centre':180,'arc':170,'share':1.0}],
}


def relative_bearing(ship, x, y):
    """Bearing of a point from the ship's bow, in degrees, 0 ahead and 90 to starboard."""
    return math.degrees(math.atan2(y-ship.y, x-ship.x)-ship.heading) % 360


def _ordinal(n):
    """1st, 2nd, 3rd — for numbering regiments."""
    if 10 <= n % 100 <= 20:
        suffix = 'th'
    else:
        suffix = {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')
    return f'{n}{suffix}'


def bears(mount, bearing):
    offset = abs((bearing-mount['centre']+180) % 360-180)
    return offset <= mount['arc']


def gun_fraction(kind, bearing):
    """How much of a class's broadside bears on that relative bearing."""
    return sum(m['share'] for m in MOUNTS.get(kind,()) if m['weapon']=='gun' and bears(m,bearing))


def torpedoes_bear(kind, bearing):
    return any(m['weapon']=='torpedo' and bears(m,bearing) for m in MOUNTS.get(kind,()))


def aspect(target, from_x, from_y):
    """How square-on a target lies to a shot arriving from that point."""
    incoming = math.atan2(target.y-from_y, target.x-from_x)
    return abs(math.sin(incoming-getattr(target,'heading',0.0)))


def impact(target, from_x, from_y, weapon='gunfire'):
    """Damage multiplier for the angle a hit arrives at."""
    if not isinstance(target, Ship):
        return 1.0
    square = aspect(target, from_x, from_y)
    if weapon == 'torpedo':
        return .40+1.15*square
    return .55+.80*square


def distance(a, b):
    return math.hypot(a.x-b.x, a.y-b.y)

def alongside(ship, island, radius):
    """Is this ship working the island's anchorage, or the shore beside it?"""
    limit = radius*radius
    ax = island.ax or island.x
    ay = island.ay or island.y
    dx = ship.x-ax; dy = ship.y-ay
    if dx*dx+dy*dy < limit:
        return True
    dx = ship.x-island.x; dy = ship.y-island.y
    return dx*dx+dy*dy < limit

SPECS = {
    'BB': ('Battleship', 24, 210, 16, 18, 0, 9),
    'CA': ('Heavy cruiser', 31, 115, 12, 10, 8, 7),
    'CL': ('Light cruiser', 33, 85, 10, 7, 6, 0),
    'DD': ('Destroyer', 34, 55, 8, 4, 8, 4),
    'AP': ('Marine transport', 16, 85, 3, 1, 0, 2),
    'AK': ('Cargo transport', 14, 80, 2, 1, 0, 1),
}

@dataclass
class Ship:
    id: int
    name: str
    kind: str
    side: str
    group: str
    x: float
    y: float
    hp: float
    ammo: float = 100
    torpedoes: int = 0
    fire: float = 0
    flooding: float = 0
    engine: float = 1
    heading: float = 0
    order: str = 'Hold'
    destination: list | None = None
    target: int | None = None
    weapons: str = 'All weapons'
    cooldown: float = 0
    torpedo_cooldown: float = 0
    hold: list = field(default_factory=list)
    cargo: float = 0
    auto: bool = False
    route: list = field(default_factory=list)
    nav_goal: list | None = None
    nav_block: float = -1e9
    convoy: bool = False
    convoy_destination: int | None = None
    convoy_resolved: bool = False
    trade_value: float = 0      # credits this cargo earns if it is landed
    goods: str = ''             # what she is carrying, if it is trade
    material: str = ''          # strategic material this sailing lifts
    material_amount: float = 0  # tons of it, if she completes the passage
    consignee: str = ''
    split: float = 1.0
    last_attacker: str = ''
    last_attacker_id: int = None
    firing: int | None = None
    station: list | None = None  # explicit Engage station, separate from firing target
    attack_run: str = ''
    attack_origin: list | None = None
    attack_ready_at: float = 0.0
    tactical_role: str = ''
    tactical_range: float = 0.0
    velocity: list = field(default_factory=lambda: [0.0,0.0])  # nm per minute
    hull_quality: float = 1.0
    engine_quality: float = 1.0
    gunnery_quality: float = 1.0

    @property
    def alive(self): return self.hp > 0
    @property
    def spec(self): return SPECS[self.kind]
    @property
    def max_hp(self): return round(self.spec[2]*self.hull_quality)
    @property
    def salvo(self): return self.spec[4]*self.gunnery_quality
    @property
    def gun_range(self): return self.spec[3]*(.96+.08*self.gunnery_quality)
    @property
    def speed(self): return self.spec[1]*self.engine_quality * max(.2, self.engine) * max(.3, self.hp/self.max_hp)

    def quality_note(self):
        """Short human description of how this hull differs from her sisters."""
        marks=[]
        for label,value,good,bad in (('hull',self.hull_quality,'sturdy','lightly built'),
                                     ('engines',self.engine_quality,'fast','sluggish'),
                                     ('gunnery',self.gunnery_quality,'fine shooting','poor shooting')):
            if value>=1.035:marks.append(good)
            elif value<=.965:marks.append(bad)
        return ', '.join(marks) if marks else 'standard for her class'

@dataclass
class Plane:
    id: int
    name: str
    role: str
    side: str
    home: int
    x: float
    y: float
    status: str = 'Ready'
    mission: str = ''
    destination: list | None = None
    target: int | None = None
    endurance: float = 160
    load: int = 1
    ready_at: float = 0
    hp: float = 100
    heading: float = 0

    @property
    def airborne(self): return self.status == 'Airborne'
    @property
    def speed(self): return {'Fighter': 240, 'Dive bomber': 190, 'Torpedo bomber': 160, 'Scout': 145, 'Land bomber':210}[self.role]

TROOPS = {'Infantry':  ('Infantry',  1000.0, 4.0, 3),
          'Marines':   ('Marines',    900.0, 4.2, 3),
          'Armour':    ('Armour',     700.0, 7.0, 3),
          'Artillery': ('Artillery',  600.0, 3.2, 3)}
MARCH = 4.0
LIFT = {'AP': 3}
EXPOSURE = .045

SHORE_TOLL = .9
SHORE_FALLOFF = 1.4
SHORE_SPREAD = .55


@dataclass
class Division:
    """A body of troops: the thing you move, and what it is made of."""
    id: int
    name: str
    kind: str
    side: str
    x: float
    y: float
    # [{'name': '7th Regiment', 'men': 1000.0, 'max': 1000.0}, ...]
    regiments: list = field(default_factory=list)
    order: str = 'Hold'
    destination: list | None = None
    target: int | None = None
    route: list = field(default_factory=list)
    nav_goal: list | None = None
    nav_block: float = -1e9
    group: str = ''
    aboard: int | None = None
    heading: float = 0.0
    # How far she has marched, so a campaign can be reported sensibly.
    marched: float = 0.0

    @property
    def strength(self): return sum(r['men'] for r in self.regiments)
    @property
    def max_strength(self): return sum(r['max'] for r in self.regiments) or 1.0
    @property
    def alive(self):
        """Whether anything is left of her."""
        for r in self.regiments:
            if r['men'] > 0:
                return True
        return False
    @property
    def spec(self): return TROOPS[self.kind]
    @property
    def pace(self): return TROOPS[self.kind][2]
    @property
    def embarked(self): return self.aboard is not None
    @property
    def formed(self):
        """'Division' while she has more than one regiment, else 'Regiment'."""
        return 'Division' if len(self.regiments) > 1 else 'Regiment'


DIGGING = 1.0/4320.0        # a division — three thousand men — makes a mile a day
FORT_COVER = 2.2            # what holding your own line is worth
FORT_TOLL = 2.5             # men a crossing costs, per thousand, per minute
FORT_DRAG = 5.0             # how much slower the ground is to cross
FORT_DEPTH = 2.0            # how far short of the line the wire starts
FORT_REACH = 2.0            # how near the line you have to be to hold it
DIGGERS = ('Infantry','Marines')   # the arms that dig; guns and tanks do not


@dataclass
class Fortification:
    """A line somebody dug."""
    id: int
    side: str
    land: int | None
    path: list = field(default_factory=list)
    length: float = 0.0
    progress: float = 0.0        # 0 to 100
    finished_at: float | None = None

    @property
    def finished(self): return self.progress >= 100


@dataclass
class Island:
    id: int
    name: str
    x: float
    y: float
    side: str
    main: bool = False
    runway: float = 60
    port: float = 60
    battery: float = 40
    garrison: float = 60
    supplies: float = 150
    # The base stands on land at (x, y); ships lie at the anchorage offshore.
    ax: float = 0.0
    ay: float = 0.0
    capture: float = 0
    capture_side: str = ''
    capture_at: float = -1e9   # when marines were last ashore and fighting
    cooldown: float = 0
    geo_id: int | None = None
    place: str = 'Anchorage'   # City, Town, Village or Anchorage
    resource: str = ''         # what the hinterland ships out, if anything
    hinterland: str = ''       # the province the resource comes out of
    deposit: str = ''          # 'Oil Field', 'Iron Range' and so on
    exports: list = field(default_factory=list)  # everything this harbour ships
    export_turn: int = 0
    trade_at: float = 0.0      # when the next cargo is ready to sail
    convoy_wait: float = 0.0
    landlocked: bool = False
    territory: int = 0         # provinces that answer to this settlement
    acreage: int = 0           # square miles of them
    outgrown: bool = False     # bigger than its hinterland, the way Jakarta is
    district: str = ''
    people: int = 0            # residents of the administrative centre
    district_people: int = 0   # everyone in the district, the centre included
    port_census_level: int = 0  # baseline rating; later port works sit above it
    port_census_bonus: float = 0  # retain paid works when a new baseline reaches 5
    home_rank: int = -1
    capital: bool = False

    @property
    def anchor(self):
        """Where ships actually berth: the water off the base."""
        return [self.ax or self.x, self.ay or self.y]

    @property
    def naval(self):
        """True if the sea can reach it at all."""
        return not self.landlocked

    @property
    def level(self):
        """Port level, 0 to 5. Not a percentage: a rating of the works."""
        return int(max(0, min(5, round(self.port))))

    @property
    def port_name(self):
        return PORT_LEVELS[self.level]

@dataclass
class Torpedo:
    side: str
    x: float
    y: float
    dx: float
    dy: float
    remaining: float = 9
    owner: str = ''
    pace: float = 1.0
    punch: float = 1.0
    owner_id: int | None = None
    owner_kind: str = 'DD'
    officer_ids: list | None = None
    tag: str = ''

class World(Operations, Rumours, OfficerCorps, HighCommand, FleetTactics,
            ArmyCommand, CombatHelm, NavalHonours, CampaignControl,
            Chancellery, Diplomacy):
    firing_fraction = staticmethod(gun_fraction)

    BELLIGERENTS = (('Blue', (30, 86, 196), True), ('Red', (206, 50, 44), False))

    def found_belligerents(self):
        """Put the player and the opponent on the register, at war."""
        self.init_diplomacy()
        self.init_chancellery()
        for key, colour, player in self.BELLIGERENTS:
            palette = self.nations[key]
            self.add_power(Power(key=key, name=nation(palette)['name'],
                                 short=key, tier='Great', palette=palette,
                                 colour=list(colour), player=player))
        self.set_stance('Blue', 'Red', WAR, 'The sector opens at war.')

    def found_realms(self):
        """Put the sector's other countries on the register and in the ground."""
        powers, holdings = found_powers(self, set(self.nations.values()))
        for power in powers:
            self.add_power(power)
            self.nations[power.key] = power.palette
        for island in self.islands:
            held = holdings.get(island.id)
            if held is None:
                continue
            island.side = held
            island.capital = island.id == self.powers[held].capital
            if not island.landlocked:
                island.runway = max(island.runway, 60)
        self.weigh_belligerents()
        self.enrol_powers()
        self.grade_settlements()
        self.refresh_enemies()
        for power in powers:
            self.chronicle.record(self.time, 'realm_founded', side=power.key,
                                  name=power.name, tier=power.tier,
                                  capital=power.capital,
                                  holdings=sum(1 for v in holdings.values()
                                               if v == power.key))

    def weigh_belligerents(self):
        """Put Blue and Red on the same scale as everybody else."""
        for side, power in self.powers.items():
            if power.capital >= 0:
                continue
            seats = [i for i in self.islands if i.side == side]
            power.scale = scale_of(len(seats))
            power.tier = tier_of(len(seats))
            seat = self.seat_of_government(side)
            if seat is not None:
                power.capital = seat.id
                seat.capital = True

    def enrol_powers(self):
        """Give every power on the register a row in the side-keyed books."""
        self.enrol_tempers()
        self.enrol_services()
        for n, side in enumerate(self.powers):
            scale = self.powers[side].scale
            self.money.setdefault(side, round(1200.0*scale))
            self.stock.setdefault(side, dict(STARTING_STOCK))
            self.contacts.setdefault(side, {})
            self.enemy_memory.setdefault(side, {})
            self.visible.setdefault(side, set())
            self.port_intel.setdefault(side, {})
            self.merchant_pool.setdefault(side, self.merchant_cap(side))
            self.merchant_yard.setdefault(side, 0.0)
            self.reconstitute_at.setdefault(side, 0.0)
            self.fleet_names.setdefault(side, set())
            # Staggered, so thirteen clocks do not all come due together.
            self.convoy_at.setdefault(side, self.time+180.0+37.0*n)
            self.logistics_at.setdefault(side, self.time+60.0+23.0*n)
            self.staff_at.setdefault(side, self.FIRST_CONFERENCE+29.0*n)

    def enrol_services(self):
        """Roll what kind of navy and army each realm goes in for."""
        navies=sorted(self.NAVAL_CHARACTER)
        armies=sorted(self.ARMY_CHARACTER)
        for power in self.powers.values():
            if not power.navy:
                power.navy=self.rng.choice(navies)
            if not power.army:
                power.army=self.rng.choice(armies)
        return self.powers

    @property
    def belligerents(self):
        """The two with home islands, an opening establishment and a yard."""
        return tuple(key for key, _c, _p in self.BELLIGERENTS)

    @property
    def army_sides(self):
        """Whose land staff may spend the treasury on troops."""
        if self._army_sides is not None:
            return self._army_sides
        return tuple(s for s in self.staff_order() if self.automatic(s))

    @army_sides.setter
    def army_sides(self, value):
        self._army_sides = None if value is None else tuple(value)

    def __init__(self, seed=1942, player_nation=0, enemy_nation=None):
        self.rng = random.Random(seed)
        self.nations={'Blue':player_nation,'Red':enemy_nation if enemy_nation is not None else self.rng.choice([i for i in range(len(NATIONS)) if i!=player_nation])}
        self.found_belligerents()
        self.init_operations()
        self.board=Board(MAP_SEED,player_nation)
        self.money=dict.fromkeys(self.powers,1200.0)
        self.build_queue=[]
        self.losses=[]
        self.recorded_losses=set()
        self.ai_purchase_at=1800
        # Whose land staff may spend the treasury: see the property below.
        self._army_sides=None
        self.time = 360.0
        self.ships = []
        self.planes = []
        self.islands = []
        self.torpedoes = []
        self.infantry = []
        self.fortifications = []
        self.contacts = {side: {} for side in self.powers}
        self.enemy_memory = {side: {} for side in self.powers}
        self.visible = {side: set() for side in self.powers}
        self.reported = {}   # enemy ship id -> when it was last announced to you
        self.log = []
        self.effects = []
        self.recorder = None
        self.winner = None
        self.next_id = 1
        self.ai_timer = 0
        self._aimed = {}
        self.convoy_at=self.by_side(2200.0,400.0)
        self.merchant_pool=dict.fromkeys(self.powers,MERCHANT_BASE)
        self.merchant_yard=dict.fromkeys(self.powers,0.0)
        self.alert = ''
        self.chronicle=Chronicle()
        self.journal=[]          # the commander's own notes, in his own words
        self.naval_honours=[]    # earned names already assigned to completed hulls
        self.reconstitute_at=dict.fromkeys(self.powers,0.0)
        self.procurement_plan={}
        self.port_intel={side:{} for side in self.powers}
        self.init_rumours()
        self.init_officers()
        self.logistics_at=self.by_side(120.0,60.0)
        self.stock={side:dict(STARTING_STOCK) for side in self.powers}
        self.tuning={'income':1.0,'material_yield':1.0,
                     'trade_credits':1.0,'home_output':1.0}
        self._tension=999.0;self._tension_at=-1.0;self._detect_at=-1.0
        self.setup()

    def ident(self):
        n = self.next_id
        self.next_id += 1
        return n

    def next_ship_name(self,side,kind):
        """Names are per class, and a name is never reused while its ship lives."""
        used={s.name for s in self.ships if s.side==side}|{l['name'] for l in self.losses if l['side']==side}
        return pick_name(self.nations[side],kind,used)

    def add_ship(self, name, kind, side, group, x, y, airwing=True, base=None, starting=False):
        s = Ship(self.ident(), name, kind, side, group, x, y, SPECS[kind][2], torpedoes=SPECS[kind][5],
                 hull_quality=round(self.rng.uniform(.94,1.06),3),
                 engine_quality=round(self.rng.uniform(.95,1.05),3),
                 gunnery_quality=round(self.rng.uniform(.92,1.08),3))
        s.hp = s.max_hp
        if kind == 'AK': s.cargo = 300
        self.ships.append(s)
        if kind == 'AP' and not starting:
            for _ in range(2):
                self.add_infantry(side,x,y,aboard=s,regiments=1)
        self.chronicle.commissioned(self,s,base,starting=starting)
        # Every warship goes to sea under somebody. Civilian charters do not.
        if group!='Civilian convoy':self.staff_ship(s)
        if group!='Civilian convoy' and not starting:self.post_to_squadron(s)
        return s

    # -- troops ------------------------------------------------------------

    # Regiments are numbered rather than named, the way regiments are.
    def regiment_names(self,side,count):
        """`count` unused regiment numbers for this side."""
        used={r['name'] for u in self.infantry if u.side==side
              for r in u.regiments}
        out=[];n=1
        while len(out)<count:
            name=f'{_ordinal(n)} Regiment'
            if name not in used:
                out.append(name);used.add(name)
            n+=1
        return out

    def next_division_name(self,side):
        used={u.name for u in self.infantry if u.side==side}
        n=1
        while True:
            name=f'{_ordinal(n)} Division'
            if name not in used:return name
            n+=1

    # -- the roster --------------------------------------------------------

    def hurt_division(self,u,men):
        """Take casualties, on the regiment already carrying them."""
        men=min(men,u.strength)
        if men<=0:return 0.0
        left=men
        for r in sorted(u.regiments,key=lambda r:r['men']):
            if left<=0:break
            take=min(left,r['men'])
            r['men']-=take;left-=take
        gone=[r for r in u.regiments if r['men']<=.5]
        if gone:
            u.regiments=[r for r in u.regiments if r['men']>.5]
            for r in gone:
                self.chronicle.record(self.time,'regiment_destroyed',
                                      unit=u.id,name=r['name'],side=u.side,
                                      formation=u.name)
                if self.mine(u.side):
                    self.note(f'{r["name"]} of {u.name} has been destroyed.')
        return men

    def reinforce_division(self,u,men):
        """Make good losses, filling the weakest regiments first."""
        for _ in range(len(u.regiments)):
            room=[r for r in u.regiments if r['men']<r['max']]
            if not room or men<=0:break
            share=men/len(room)
            for r in room:
                take=min(share,r['max']-r['men'])
                r['men']+=take;men-=take
        return men

    def split_division(self,u):
        """Break a division into one unit per regiment."""
        if u.embarked or len(u.regiments)<2:return []
        made=[]
        for r in u.regiments[1:]:
            part=Division(self.ident(),r['name'],u.kind,u.side,u.x,u.y,
                          regiments=[dict(r)],order='Hold',group=u.group)
            self.infantry.append(part);made.append(part)
        u.regiments=u.regiments[:1]
        u.name=u.regiments[0]['name']
        u.route=[];u.nav_goal=None
        self._entity_count=-1
        self.chronicle.record(self.time,'division_split',unit=u.id,
                              side=u.side,into=[p.id for p in made]+[u.id])
        if self.mine(u.side):
            self.note(f'{u.name} and {len(made)} other regiment'
                      f'{"s" if len(made)>1 else ""} now manoeuvre separately.')
        return [u]+made

    # How near two bodies have to be to be folded into one.
    MERGE_REACH = 4.0

    def merge_divisions(self,units):
        """Fold several bodies of the same arm into one division."""
        units=[u for u in units if u.alive and not u.embarked]
        if len(units)<2:return None,'Pick two or more bodies to combine.'
        if len({u.side for u in units})>1:return None,'They are not all ours.'
        if len({u.kind for u in units})>1:
            return None,'A division is one arm: combine like with like.'
        lead=max(units,key=lambda u:u.strength)
        for u in units:
            if math.dist([u.x,u.y],[lead.x,lead.y])>self.MERGE_REACH:
                return None,f'{u.name} is too far off to join them.'
        for u in units:
            if u is lead:continue
            lead.regiments.extend(u.regiments)
            u.regiments=[]
        self.infantry=[u for u in self.infantry if u.alive or u is lead]
        lead.name=self.next_division_name(lead.side)
        lead.route=[];lead.nav_goal=None
        self._entity_count=-1
        self.chronicle.record(self.time,'division_formed',unit=lead.id,
                              side=lead.side,name=lead.name,
                              regiments=[r['name'] for r in lead.regiments])
        if self.mine(lead.side):
            self.note(f'{lead.name} formed of {len(lead.regiments)} regiments.')
        return lead,f'{lead.name} formed.'

    def dry_ground(self,point):
        """The nearest cell a column could stand on."""
        if not self.board._solid:
            return [float(point[0]),float(point[1])]
        spot=self.board.land_step(point)
        return None if spot is None else [float(spot[0]),float(spot[1])]

    def add_infantry(self,side,x,y,kind='Infantry',base=None,aboard=None,
                     regiments=None):
        """Raise a body of troops."""
        if aboard is None:
            spot=self.dry_ground([x,y])
            if spot is None:return None
            x,y=spot
        label,men,_pace,full=TROOPS[kind]
        count=full if regiments is None else max(1,int(regiments))
        roster=[{'name':n,'men':float(men),'max':float(men)}
                for n in self.regiment_names(side,count)]
        name=(roster[0]['name'] if count==1 else self.next_division_name(side))
        unit=Division(self.ident(),name,kind,side,float(x),float(y),
                      regiments=roster)
        if aboard is not None:
            unit.aboard=aboard.id
            aboard.hold.append(unit.id)
        self.infantry.append(unit)
        self.chronicle.record(self.time,'troops_raised',unit=unit.id,
                              name=unit.name,side=side,kind=kind,
                              regiments=[r['name'] for r in roster],
                              base=base.name if base is not None else None,
                              position=[unit.x,unit.y])
        if self.mine(side):
            self.note(f'{unit.name} ({label.lower()}) raised'
                      +(f' at {base.name}.' if base is not None else '.'))
        return unit

    def can_recruit_at(self,side,base):
        """Anywhere you hold can raise men — a harbour is not required."""
        return base is not None and base.side==side


    def embarked(self,ship):
        """The regiments riding in a transport."""
        out=[]
        for uid in ship.hold:
            u=self.entity(uid)
            if isinstance(u,Division) and u.alive and u.aboard==ship.id:
                out.append(u)
        return out

    def regiments_aboard(self,ship):
        """Regiments in a hull's hold, which is what her berths count."""
        return sum(len(u.regiments) for u in self.embarked(ship))

    def lift(self,ship):
        """How many more regiments this hull could take."""
        return max(0,LIFT.get(ship.kind,0)-self.regiments_aboard(ship))

    QUAY_REACH = 20.0

    def quay(self,ship):
        """The harbour of ours this hull is working, if she is at one."""
        near=[i for i in self.islands
              if i.side==ship.side and i.naval
              and alongside(ship,i,self.QUAY_REACH)]
        if not near:return None
        return min(near,key=lambda i:math.dist(i.anchor,[ship.x,ship.y]))

    def embark(self,unit,ship,at=None):
        """Put a formation aboard a transport lying off the same ground."""
        if unit.embarked or not unit.alive:return False,'She is already aboard.'
        if self.lift(ship)<=0:return False,f'{ship.name} has no room.'
        if self.lift(ship)<len(unit.regiments):
            return False,(f'{ship.name} has no room for a whole division: '
                          f'{self.lift(ship)} berth'
                          f'{"s" if self.lift(ship)!=1 else ""} left.')
        if ship.side!=unit.side:return False,'Not our transport.'
        quay=at if at is not None else self.quay(ship)
        over_the_quay=(quay is not None
                       and math.dist([unit.x,unit.y],
                                     [quay.x,quay.y])<=self.EMBARK_REACH)
        if (not over_the_quay
                and math.dist([unit.x,unit.y],[ship.x,ship.y])>self.EMBARK_REACH):
            return False,f'{unit.name} is not within reach of {ship.name}.'
        unit.aboard=ship.id
        unit.order='Hold';unit.destination=None;unit.target=None
        unit.route=[];unit.nav_goal=None
        if unit.id not in ship.hold:ship.hold.append(unit.id)
        self.chronicle.record(self.time,'embarked',unit=unit.id,name=unit.name,
                              side=unit.side,ship=ship.id,vessel=ship.name)
        if self.mine(unit.side):self.note(f'{unit.name} embarked in {ship.name}.')
        return True,f'{unit.name} aboard {ship.name}.'

    def waiting_to_embark(self,ship,island):
        """Troops standing at this harbour that this hull could lift."""
        here=[u for u in self.infantry
              if u.alive and not u.embarked and u.side==ship.side
              and u.order in ('Hold','Embark','Fortify')
              and len(u.regiments)<=self.lift(ship)
              and math.dist([u.x,u.y],[island.x,island.y])<=self.EMBARK_REACH]
        here.sort(key=lambda u:(u.kind!='Marines',u.kind!='Infantry',
                                -u.strength))
        return here

    def go_aboard(self,u):
        """A division under orders to embark, walking down to the ship."""
        ship=self.entity(u.target)
        if not isinstance(ship,Ship) or not ship.alive or ship.side!=u.side:
            u.order='Hold';u.target=None;u.destination=None;return True
        quay=self.quay(ship)
        within=(math.dist([u.x,u.y],[ship.x,ship.y])<=self.EMBARK_REACH
                or (quay is not None
                    and math.dist([u.x,u.y],
                                  [quay.x,quay.y])<=self.EMBARK_REACH))
        if within:
            done,_why=self.embark(u,ship,at=quay)
            if done:return True
            u.order='Hold';u.target=None;u.destination=None;return True
        shore=self.shore_for(u,ship)
        if shore is None:
            u.order='Hold';u.target=None;u.destination=None;return True
        if u.destination is None or math.dist(u.destination,shore)>2.0:
            u.destination=list(shore);u.route=[];u.nav_goal=None
        return False

    def shore_for(self,u,ship):
        """Where a division walks to in order to meet a ship."""
        quay=self.quay(ship)
        if quay is None:
            ports=[i for i in self.islands
                   if i.side==ship.side and i.naval]
            if ports:
                quay=min(ports,key=lambda i:math.dist(i.anchor,
                                                      [ship.x,ship.y]))
        if quay is not None:return [quay.x,quay.y]
        for n in range(10,0,-1):
            spot=self.dry_ground([u.x+(ship.x-u.x)*n/10.0,
                                  u.y+(ship.y-u.y)*n/10.0])
            if spot is not None:return spot
        return None

    def disembark(self,ship,point):
        """Put everything in a hull ashore at the nearest dry ground."""
        spot=self.dry_ground(point)
        if spot is None:return []
        landed=[]
        for unit in self.embarked(ship):
            unit.aboard=None
            unit.x,unit.y=float(spot[0]),float(spot[1])
            unit.order='Hold';unit.destination=None;unit.route=[];unit.nav_goal=None
            landed.append(unit)
            self.chronicle.record(self.time,'disembarked',unit=unit.id,
                                  name=unit.name,side=unit.side,ship=ship.id,
                                  position=[unit.x,unit.y])
        ship.hold=[]
        if landed and self.mine(ship.side):
            self.note(f'{ship.name} put {len(landed)} regiment'
                      f'{"s" if len(landed)>1 else ""} ashore.')
        return landed

    # How near a transport a regiment has to be to go aboard.
    EMBARK_REACH = 9.0

    # How many harbours each side holds on its own island at the opening.
    HOME_PORTS=4
    SPACING=34
    # Settlements per thousand square miles of actual ground.
    DENSITY=.29
    HABITABLE=1200
    LONELY=72

    def island_acres(self,land):
        """Square miles of real ground on an island."""
        lf=getattr(self.board,'landform',None)
        if lf is None:return math.pi*land['r']**2*.3
        return lf.land_area(land['id'])

    def settlement_cap(self,land):
        """How many places an island can carry before it looks crowded."""
        acres=self.island_acres(land)
        if acres<self.HABITABLE and not self.lonely(land):return 0
        return max(1,int(round(acres/1000.0*self.DENSITY)))

    def inland_cap(self,land):
        """How many of an island's places stand away from the water."""
        acres=self.island_acres(land)
        if acres>=30000:return 3
        if acres>=9000:return 1
        return 0

    def lonely(self,land):
        """True for an islet that is the only land for a long way around."""
        gap=min((math.hypot(land['x']-o['x'],land['y']-o['y'])-o['r']
                 for o in self.board.land if o['id']!=land['id']),default=999)
        return gap>=self.LONELY and self.island_acres(land)>=100

    def choose_base_sites(self,wanted=46):
        """Lay out the settlements: four harbours on each home island, the rest neutral."""
        home=self.board.home_land
        lands={l['id']:l for l in self.board.land}
        caps={land_id:self.settlement_cap(l) for land_id,l in lands.items()}
        inland_caps={land_id:self.inland_cap(l) for land_id,l in lands.items()}
        count={};inland_count={};coastal_count={}
        result=[];taken=[]

        def place(site,side,main=False):
            result.append((site,side,main))
            taken.append(site['point'])
            count[site['land']]=count.get(site['land'],0)+1
            tally=inland_count if site.get('inland') else coastal_count
            tally[site['land']]=tally.get(site['land'],0)+1

        def room(site,spacing=None,inland=False):
            land_id=site['land']
            if count.get(land_id,0)>=caps.get(land_id,0):return False
            if inland:
                if inland_count.get(land_id,0)>=inland_caps.get(land_id,0):return False
            elif coastal_count.get(land_id,0)>=max(
                    1,caps.get(land_id,0)-inland_caps.get(land_id,0)):
                return False
            gap=self.SPACING if spacing is None else spacing
            return all(math.dist(site['point'],p)>=gap for p in taken)

        for side in self.belligerents:
            land_id=home.get(side)
            caps[land_id]=max(caps.get(land_id,0),
                              self.HOME_PORTS+inland_caps.get(land_id,0))
        for side in self.belligerents:
            land_id=home.get(side)
            options=[s for s in self.board.sites if s['land']==land_id]
            got=0
            for spacing in (78,62,50,42,self.SPACING,26,20):
                for site in options:
                    if got>=self.HOME_PORTS:break
                    if not room(site,spacing):continue
                    place(site,side,got==0);got+=1
                if got>=self.HOME_PORTS:break
        for land_id in sorted({s['land'] for s in self.board.sites}):
            if land_id in home.values():continue
            if caps.get(land_id,0)<1:continue
            best=max((s for s in self.board.sites if s['land']==land_id),
                     key=lambda s:s['score'],default=None)
            if best is not None and room(best):place(best,UNCLAIMED)
        for kind in ('Town','Village'):
            for site in getattr(self.board,'inland_sites',()):
                if site.get('settlement')!=kind:continue
                if not room(site,inland=True):continue
                side=next((s for s,l in home.items() if l==site['land']),UNCLAIMED)
                place(site,side)
        # Then the rest of the coast, the best harbours first and well apart.
        for spacing in (80,64,52,44,self.SPACING):
            for site in self.board.sites:
                if len(result)>=wanted:break
                if site['land'] in home.values():continue
                if not room(site,spacing):continue
                place(site,UNCLAIMED)
            if len(result)>=wanted:break
        return result

    SETTLEMENT_SCALE={'City':(3,34,70),'Town':(2,22,48),'Village':(1,12,30),'Anchorage':(1,6,18)}
    # Tons a place produces for itself each minute, at its full port rating.
    LOCAL_SUPPLY={'City':.030,'Town':.018,'Village':.010,'Anchorage':.005}
    # Only a settlement of some size has a hinterland worth shipping out.
    TRADING={'City','Town','Village'}

    def setup(self):
        lands={l['id']:l for l in self.board.land}
        for site,side,main in self.choose_base_sites():
            land=lands[site['land']]
            inland=bool(site.get('inland'))
            point=site['point'] if inland else self.board.inland(site['point'],land)
            anchor=site['anchor']
            place=site.get('settlement','Anchorage')
            name=site.get('place') or (land['name'].replace(' Island','')+' Anchorage')
            label=nation(self.nations[side])['port'] if main else name
            port,battery,garrison=self.SETTLEMENT_SCALE.get(place,self.SETTLEMENT_SCALE['Anchorage'])
            if side!=UNCLAIMED:port,battery,garrison=max(port,3),max(battery,30),max(garrison,50)
            if inland:
                port,battery=0,0
            lf=getattr(self.board,'landform',None)
            geo=lf.island_at(point[0],point[1]) if lf else None
            base=Island(self.ident(),label,point[0],point[1],side,main,
                        60 if side!=UNCLAIMED else 20,
                        port,battery,garrison,
                        geo_id=land['id'] if geo is None else geo)
            if not inland:base.ax,base.ay=anchor
            base.place=place
            base.landlocked=inland
            base.supplies=600 if side!=UNCLAIMED else round(60+port*40)
            base.trade_at=self.time+self.rng.uniform(200,1400)
            self.islands.append(base)
        self.assign_deposits()
        self.found_realms()
        self.rank_home_ports()
        for side in self.powers:
            self.merchant_pool[side]=self.merchant_cap(side)
        self.found_realm_navies()
        self.found_realm_armies()
        self.create_default_formations()
        # Each fleet puts to sea under a flag officer, berthed in its flagship.
        for f in self.formations:
            if f.kind!='Task force':continue
            self.fleet_names.setdefault(f.side,set()).add(f.name)
            self.assign_admiral(f,self.raise_officer(f.side,'Rear Admiral'))
        self.note(f'{len(self.powers)} powers hold the Inner Passages. '
                  f'You command {self.power_name(self.me)}.')
        self.detect()

    SQUADRONS=(('Battle Squadron',  ('BB','CA')),
               ('Cruiser Squadron', ('CL',)),
               ('Landing Squadron', ('AP',)))

    def order_of_battle(self,side):
        """Deal this realm's rolled hulls into squadrons."""
        want=self.roll_fleet(side)
        dealt={title:[] for title,_kinds in self.SQUADRONS}
        dealt['Escort Squadron']=[]
        for title,kinds in self.SQUADRONS:
            for kind in kinds:
                dealt[title].extend([kind]*want.get(kind,0))
        bodies=[title for title,_k in self.SQUADRONS if dealt[title]]
        screen=want.get('DD',0)
        if 'Landing Squadron' in bodies:
            first=min(screen,self.LANDING_SCREEN)
            dealt['Landing Squadron'].extend(['DD']*first)
            screen-=first
        for n in range(screen):
            dealt[bodies[n%len(bodies)] if bodies
                  else 'Escort Squadron'].append('DD')
        return [(title,tuple(roster)) for title,roster in dealt.items() if roster]

    LANDING_SCREEN=2

    def found_realm_navies(self):
        """Put every realm's opening squadrons to sea, all thirteen alike."""
        for side,power in self.powers.items():
            home=self.home_port(side)
            if home is None:continue
            self.fleet_names.setdefault(side,set())
            berths=[i for i in self.islands if i.side==side and i.naval] or [home]
            placed=[]
            for n,(title,roster) in enumerate(self.order_of_battle(side)):
                port=berths[min(n,len(berths)-1)]
                bx,by=port.anchor
                group=f'{power.short} {title}'
                for m,kind in enumerate(roster):
                    angle=math.tau*m/max(1,len(roster))+n*.37
                    spot=None
                    out=17+9*(len(placed)//8)
                    for reach in (out,out+5,out+11,out+18,out+26,out+35):
                        trial=self.board.berth_point([bx+math.cos(angle)*reach,
                                                      by+math.sin(angle)*reach])
                        if all(math.dist(trial,p)>7 for p in placed):spot=trial;break
                        spot=spot or trial
                    placed.append(spot)
                    ship=self.add_ship(self.next_ship_name(side,kind),kind,side,
                                       group,*spot,starting=True)
                    ship.heading=angle

    def found_realm_armies(self):
        """Raise every realm's opening army, standing on its own ground."""
        for side in self.powers:
            places=[i for i in self.islands if i.side==side]
            if not places:continue
            seat=self.entity(self.powers[side].capital) or places[0]
            ranked=sorted(places,key=lambda i:(i is not seat,-i.level,i.id))
            roll=self.roll_army(side)
            raised=0
            for arm in ('Infantry','Marines','Artillery','Armour'):
                for _ in range(roll.get(arm,0)):
                    if arm=='Marines':
                        place=next((i for i in ranked if i.naval),seat)
                    elif arm in ('Artillery','Armour'):
                        place=seat
                    else:
                        place=ranked[raised%len(ranked)]
                        raised+=1
                    self.add_infantry(side,place.x,place.y,arm,base=place)

    def assign_deposits(self,grade=True):
        """Put the sector's resources in the ground and name the outlets."""
        landform=getattr(self.board,'landform',None)
        if landform is None:return
        landform.attach_provinces([(i.id,i.geo_id,i.x,i.y) for i in self.islands])
        for base,district in landform.name_districts(self.islands).items():
            place=self.entity(base)
            if place is not None:place.district=district['name']
        ports=[i for i in self.islands if i.naval]
        landform.place_deposits(ports,MATERIAL_ORDER,TRADE_GOODS)
        # Crops and the visible road/river network must exist before the census.
        landform.settle_provinces(self.islands)
        by_port={}
        for province in landform.provinces:
            if province['resource'] and province['port'] is not None:
                by_port.setdefault(province['port'],[]).append(province)
        for base in self.islands:
            held=by_port.get(base.id)
            if not held:
                base.exports=[];base.resource='';base.hinterland='';base.deposit=''
                continue
            held.sort(key=lambda p:-p['area'])
            base.exports=[{'resource':p['resource'],'province':p['name'],
                           'feature':p['feature']} for p in held]
            best=held[0]
            base.resource=best['resource']
            base.hinterland=best['name']
            base.deposit=best['feature']
        self.grade_ports(reset=grade)
        if grade:self.grade_settlements()

    HOME_PORT_LADDER = (3, 2, 2, 1)

    def rank_home_ports(self):
        """Number each side's opening harbours so both can be rated alike."""
        for side in self.belligerents:
            mine=[i for i in self.islands if i.side==side and not i.landlocked]
            mine.sort(key=lambda i:(not i.capital,-i.port_census_level,i.id))
            for rank,base in enumerate(mine[:len(self.HOME_PORT_LADDER)]):
                base.home_rank=rank
        self.grade_ports()

    def grade_ports(self, reset=False):
        """Rate every harbour globally, retaining purchased improvements."""
        from demographics import port_levels
        landform=getattr(self.board,'landform',None)
        if landform is None:return
        levels=port_levels(self.islands,landform)
        for base in self.islands:
            if base.landlocked:
                base.port=base.port_census_level=0
                continue
            old=base.port_census_level
            if not old:
                fields=sum(bool(p['resource']) for p in landform.provinces_of(base.id))
                old=5 if base.capital else max(3 if base.side!=UNCLAIMED else 1,
                                               min(5,fields+1))
            improvements=0 if reset else max(base.port_census_bonus,base.port-old,0)
            base.port_census_bonus=improvements
            if 0<=base.home_rank<len(self.HOME_PORT_LADDER):
                base.port_census_level=self.HOME_PORT_LADDER[base.home_rank]
            else:
                base.port_census_level=levels[base.id]
            if base.capital:
                base.port_census_level=max(base.port_census_level,
                                           PORT_MIN_BUILD)
            base.port=min(5,base.port_census_level+improvements)

    SURVEY_NAME=('Anchorage','Roads','Point','Beach','Reach','Landing','Cove',
                 'Bay','Bar','Shoals','Head','Haven','Bight','Sound')

    def rename_if_surveyed(self, base):
        """Give a grown-up place a proper name instead of a survey one."""
        words=base.name.replace('-',' ').split()
        if not words:return
        tail=words[-1]
        if tail.isdigit():
            if len(words)<2:return
            tail=words[-2]
        if tail not in self.SURVEY_NAME:return
        taken={i.name for i in self.islands}
        taken|={s.get('place') for s in getattr(self.board,'inland_sites',())}
        fresh=self.board.fresh_place_name(taken,fallback=False)
        if fresh:base.name=fresh

    CAPITAL_BATTERY, CAPITAL_GARRISON = 65, 130

    def grade_settlements(self):
        """Equip new settlements after the census assigns their actual size."""
        landform=getattr(self.board,'landform',None)
        if landform is None:return
        for base in self.islands:
            if not base.main and (base.place in ('City','Town','Village')
                                  or base.name.split()[-1].isdigit()):
                self.rename_if_surveyed(base)
            port,battery,garrison=self.SETTLEMENT_SCALE[base.place]
            if base.landlocked:
                base.port,base.battery=0,0
                base.garrison=max(base.garrison,
                                  self.CAPITAL_GARRISON if base.capital else garrison)
                continue
            base.battery,base.garrison=battery,garrison
            if base.capital:
                base.battery,base.garrison=self.CAPITAL_BATTERY,self.CAPITAL_GARRISON
            elif base.side!=UNCLAIMED:
                base.battery=max(base.battery,30)
                base.garrison=max(base.garrison,50)
            base.supplies=600 if base.side!=UNCLAIMED else round(60+base.port*40)

    def add_plane(self,role,side,home):
        p=Plane(self.ident(),f"{nation(self.nations[side])['ships'][0]} {self.next_id:03}",role,side,home.id,home.x,home.y)
        self.planes.append(p)
        return p

    def record_loss(self,unit,cause,credit_killer=True):
        if unit.id in self.recorded_losses:return
        self.recorded_losses.add(unit.id)
        if isinstance(unit,Division):
            # Troops are destroyed, not sunk, and have no hull to zero.
            unit.regiments=[]
            self.losses.append({'time':self.time,'side':unit.side,'name':unit.name,
                                'type':unit.spec[0],'category':'Troops','cause':cause,
                                'id':unit.id,'event_id':f'loss:{unit.id}','by':''})
            self.battle_loss(self.losses[-1])
            self.chronicle.record(self.time,'regiment_destroyed',unit=unit.id,
                                  name=unit.name,side=unit.side,cause=cause)
            self.note(f"{nation(self.nations[unit.side])['name']}: "
                      f"{unit.name} destroyed ({cause}).")
            return
        unit.hp=0
        if isinstance(unit,Plane):unit.status='Lost'
        kind=unit.spec[0] if isinstance(unit,Ship) else unit.role
        self.losses.append({'time':self.time,'side':unit.side,'name':unit.name,'type':kind,
                            'category':'Ship' if isinstance(unit,Ship) else 'Aircraft','cause':cause,'id':unit.id,
                            'event_id':f'loss:{unit.id}',
                            'by':getattr(unit,'last_attacker','')})
        self.battle_loss(self.losses[-1])
        if isinstance(unit,Ship):
            self.chronicle.sunk(self,unit,getattr(unit,'last_attacker',''),cause)
            self.officers_down_with_ship(unit)
            killer=next((s for s in self.ships if s.name==getattr(unit,'last_attacker','') and s.side!=unit.side),None)
            if killer is not None and credit_killer:self.credit_kill(killer.id)
            if killer is not None:
                self.conduct(killer.side,unit.side,'ship_sunk')
        self.note(f"{nation(self.nations[unit.side])['name']}: {kind} {unit.name} {'sunk' if isinstance(unit,Ship) else 'lost'} ({cause}).")
        if isinstance(unit,Ship):
            if unit.convoy and not unit.convoy_resolved:self.resolve_convoy(unit,False)
            for p in self.planes:
                if p.home==unit.id and not p.airborne and p.status!='Lost':self.record_loss(p,'lost aboard ship')

    def loss_counts(self,side):
        result={}
        for loss in self.losses:
            if loss['side']==side:result[loss['type']]=result.get(loss['type'],0)+1
        return result

    def can_base(self,p,home):
        if not self.home_operational(home,p.side):return False
        if isinstance(home,Island):return True
        if p.role=='Land bomber':return False
        return home.kind=='CV' or home.kind=='AV' and p.role=='Scout'

    def rebase(self,ids,home_id):
        home=self.entity(home_id)
        accepted=0
        for p in self.planes:
            if p.id not in ids or p.status not in ('Ready','Airborne') or not self.can_base(p,home):continue
            if p.status=='Ready' and p.home==home_id:
                accepted+=1;continue
            endurance=p.endurance if p.airborne else 160
            if distance(p,home)/(p.speed/60)+10>endurance:continue
            if p.status=='Ready' and not self.can_base(p,self.entity(p.home)):continue
            if p.status=='Ready':p.endurance=160;p.status='Airborne'
            p.home=home.id;p.mission='Return';p.destination=[home.x,home.y];p.target=None
            accepted+=1
        return accepted

    def build_error(self,side,base_id,item):
        base=self.entity(base_id)
        if item not in CATALOG:return 'Unknown construction item.'
        if not isinstance(base,Island) or base.side!=side:return 'Choose a friendly island.'
        cost,minutes,category=CATALOG[item]
        cost=round(cost)
        if self.money[side]<cost:return 'Insufficient credits.'
        short=self.material_shortfall(side,item)
        if short:
            return 'Short of '+', '.join(f'{name} ({need:.0f} needed)'
                                         for name,need in short)
        hungry=self.food_shortfall(side,item)
        if hungry:
            return f'Short of food ({hungry:.0f} tons of grain needed).'
        if item=='Port works' and base.level>=5:return 'This harbour is already a fleet base.'
        if category=='Ships' and not self.can_build_at(side,base):
            return f'Ship construction needs a port of level {PORT_MIN_BUILD} or better.'
        if category=='Aircraft' and base.runway<30:return 'Aircraft production needs a runway of at least 30%.'
        if category=='Troops' and not self.can_recruit_at(side,base):
            return 'Troops can only be raised at a settlement you hold.'
        if len([q for q in self.build_queue if q['base']==base_id])>=6:return 'This base already has six queued projects.'
        return ''

    def can_build_at(self,side,base):
        """A slipway big enough to lay down a warship, and nothing else."""
        return base.naval and base.level>=PORT_MIN_BUILD

    def next_build_slot(self,side,base,item,queue=None):
        queue=self.build_queue if queue is None else queue
        kind=CATALOG[item][2]
        lanes=(range(2 if base.level>=5 else 1) if kind=='Ships'
               else (-2,) if kind=='Troops' else (-1,))
        choices=[]
        for lane in lanes:
            end=max([self.time]+[q['finish'] for q in queue
                    if q['base']==base.id and q.get('lane',0)==lane])
            choices.append((end,lane))
        end,lane=min(choices)
        return lane,end

    def reschedule_builds(self,base_id=None,legacy=False):
        scheduled=[q for q in self.build_queue if base_id is not None and q['base']!=base_id]
        pending=sorted((q for q in self.build_queue if base_id is None or q['base']==base_id),
                       key=lambda q:(q['start'],q['id']))
        for q in pending:
            remaining=max(0,q['finish']-max(self.time,q['start']))
            if legacy and q['side']=='Red' and CATALOG[q['item']][2]=='Ships':
                remaining*=LEGACY_RED_BUILD_TIME
            base=self.entity(q['base'])
            lane,start=self.next_build_slot(q['side'],base,q['item'],scheduled)
            q.update(lane=lane,start=start,finish=start+remaining)
            scheduled.append(q)
        self.build_queue=scheduled

    def material_bill(self,side,item):
        """What this item draws from the stockpiles."""
        return dict(MATERIAL_COST.get(item,{}))

    def material_shortfall(self,side,item):
        """[(material, amount still needed)] for anything we cannot cover."""
        have=self.stock.get(side,{})
        return [(name,amount-have.get(name,0.0))
                for name,amount in self.material_bill(side,item).items()
                if have.get(name,0.0)<amount]

    # -- feeding them ------------------------------------------------------

    def food_bill(self,side,item):
        """Tons of grain raising this costs. Nothing but troops eat."""
        amount=FOOD_COST.get(item,0)
        if not amount:return 0.0
        return amount

    def food_in_hand(self,side):
        return sum(self.stock.get(side,{}).get(grain,0.0) for grain in FOOD)

    def food_shortfall(self,side,item):
        """How much grain is wanted that the side has not got, in total."""
        return max(0.0,self.food_bill(side,item)-self.food_in_hand(side))

    def draw_food(self,side,amount):
        """Take grain, from whichever store is the deeper."""
        left=amount
        for grain in sorted(FOOD,key=lambda g:-self.stock[side].get(g,0.0)):
            if left<=0:break
            take=min(left,self.stock[side].get(grain,0.0))
            self.stock[side][grain]=self.stock[side].get(grain,0.0)-take
            left-=take
        return amount-left

    def return_food(self,side,amount):
        """Put grain back, into whichever store is the shallower."""
        if amount<=0:return
        grain=min(FOOD,key=lambda g:self.stock[side].get(g,0.0))
        self.stock[side][grain]=self.stock[side].get(grain,0.0)+amount

    def purchase(self,side,base_id,item):
        error=self.build_error(side,base_id,item)
        if error:return False,error
        base=self.entity(base_id)
        cost,minutes,category=CATALOG[item]
        cost=round(cost)
        self.money[side]-=cost
        bill=self.material_bill(side,item)
        for name,amount in bill.items():
            self.stock[side][name]=max(0.0,self.stock[side].get(name,0.0)-amount)
        self.draw_food(side,self.food_bill(side,item))
        lane,start=self.next_build_slot(side,base,item)
        self.build_queue.append({'id':self.ident(),'side':side,'base':base_id,'item':item,'cost':cost,'lane':lane,'start':start,'finish':start+minutes})
        if self.mine(side):self.note(f'{item_name(item)} ordered at {self.entity(base_id).name}.')
        return True,'Construction queued.'

    def cancel_build(self,project_id,side):
        project=next((q for q in self.build_queue if q['id']==project_id and q['side']==side),None)
        if not project:return False
        self.money[side]+=project['cost']
        for name,amount in self.material_bill(side,project['item']).items():
            self.stock[side][name]=self.stock[side].get(name,0.0)+amount
        self.return_food(side,self.food_bill(side,project['item']))
        self.build_queue.remove(project)
        self.reschedule_builds(project['base'])
        return True

    def economy(self,dt):
        """Every exchequer in the sector, on the same terms."""
        for side,power in self.powers.items():
            self.money[side]=(self.money.get(side,0.0)
                              +INCOME*dt*power.scale*self.tuning['income'])
        home_rate=dt/DAY*self.tuning['home_output']
        for side,power in self.powers.items():
            if self.home_port(side) is None:continue
            for material in MATERIAL_ORDER:
                self.stock[side][material]=(self.stock[side].get(material,0.0)
                                            +HOME_OUTPUT.get(material,0.0)
                                            *home_rate*power.scale)
        for q in self.build_queue[:]:
            base=self.entity(q['base'])
            if base.side!=q['side']:
                self.money[q['side']]+=q['cost']*.5;self.build_queue.remove(q)
                self.note(f"Project canceled after capture of {base.name}; half refunded.")
                continue
            if self.time<q['finish']:continue
            item=q['item'];side=q['side']
            # Damage can delay delivery until the relevant facilities are restored.
            if CATALOG[item][2]=='Ships' and not self.can_build_at(side,base):continue
            if CATALOG[item][2]=='Aircraft' and base.runway<30:continue
            if item in SPECS:
                point=self.board.sea_point([base.anchor[0]+4,base.anchor[1]])
                self.commission_built_ship(side,item,base,point)
            elif item in ROLES:
                plane=self.add_plane(item,side,base)
                self.assign_built_plane(plane,q.get('formation'))
            elif item in TROOPS:
                # The men form up in the town itself, not at the anchorage.
                self.add_infantry(side,base.x,base.y,item,base=base)
            else:
                field,amount={'Runway works':('runway',35),'Port works':('port',1),'Coastal battery':('battery',35),'Garrison':('garrison',60)}[item]
                value=getattr(base,field)+amount
                if field=='port':value=min(5,value)
                elif field in ('runway','battery'):value=min(100,value)
                setattr(base,field,value)
                if field=='port' and self.mine(side):
                    self.note(f'{base.name} raised to a {base.port_name.lower()} '
                              f'(level {base.level}); trade from here is now worth '
                              f'{PORT_TRADE[base.level]} credits a voyage.')
            self.build_queue.remove(q)
            self.chronicle.built(self,base,item_name(item),side)
            if self.mine(side):self.note(f'{item_name(item)} completed at {base.name}.')
        if self.time>=self.ai_purchase_at:
            self.ai_purchase_at=self.time+240
            self.ai_purchase()

    def entity(self, ident):
        count=len(self.ships)+len(self.islands)+len(self.planes)+len(self.infantry)
        if getattr(self,'_entity_count',-1)!=count:
            self._entities={e.id:e for e in
                            self.ships+self.islands+self.planes+self.infantry}
            self._entity_count=count
        return self._entities.get(ident)

    def note(self, message):
        self.log.insert(0, [self.time, message])

    def write_journal(self, text, subject=''):
        """Record the commander's own account of what he meant and what he thinks."""
        text=' '.join(text.split())
        if not text:return None
        entry={'time':round(self.time,1),'text':text[:1200],'subject':subject[:80]}
        self.journal.append(entry)
        self.chronicle.record(self.time,'journal',text=entry['text'],subject=entry['subject'])
        return entry

    def detect(self):
        for side in self.powers:
            watching=self.powers[side].player
            memory=self.enemy_memory.setdefault(side,{})
            self.contacts.setdefault(side,{})
            self.visible.setdefault(side,set())
            self.port_intel.setdefault(side,{})
            for ship in self.ships:
                if not ship.alive and ship.id in self.visible[side]:
                    memory.pop(ship.id,None)
            observers = [(s.x, s.y, self.ship_sight(s)) for s in self.ships
                         if s.side == side and s.alive]
            observers += [(p.x, p.y, 26 if p.role == 'Scout' else 14) for p in self.planes if p.side == side and p.airborne]
            observers += [(i.x, i.y, 15) for i in self.islands if i.side == side]
            for island in self.islands:
                if island.naval and (island.side==side or any(math.hypot(island.anchor[0]-x,island.anchor[1]-y)<=r for x,y,r in observers)):
                    self.port_intel[side][island.id]={'time':self.time,'battery':island.battery,'garrison':island.garrison}
            current = set()
            for e in self.ships+self.planes:
                if e.side == side or isinstance(e, Ship) and not e.alive or isinstance(e, Plane) and not e.airborne: continue
                if any(math.hypot(e.x-x, e.y-y) <= r for x, y, r in observers):
                    current.add(e.id)
                    if e.id not in self.contacts[side] and isinstance(e, Ship) and watching:
                        where=self.board.battle_place(e.x,e.y)
                        self.note(f'Contact: {e.spec[0]} sighted {where}.')
                        self.chronicle.sighted(self,side,e)
                        if not e.convoy and self.time-self.reported.get(e.id,-1e9)>720:
                            self.reported[e.id] = self.time
                            self.alert = 'New surface contact'
                    self.contacts[side][e.id] = [e.x, e.y, self.time, e.kind if isinstance(e, Ship) else e.role, e.hp, e.max_hp if isinstance(e,Ship) else 100]
            for ident in current:
                contact=self.contacts[side][ident]
                if contact[3] in ('BB','CA','CL','DD'):
                    memory[ident]=list(contact)
            self.visible[side] = current
            self.contacts[side] = {k:v for k,v in self.contacts[side].items() if self.time-v[2] < 90}

    ORDER_SLACK = 6.0

    # The tactical intent each fighting order means on its own.
    ORDER_INTENT = {'Engage':'gunline', 'Torpedo attack':'torpedo',
                    'Bombard':'bombard'}

    def intent_range(self, s, intent):
        """How far off a ship holds for each kind of fighting order."""
        if intent=='torpedo':return self.TORPEDO_RUN
        if intent in ('gunline','bombard'):
            return self.ship_gun_range(s)*self.ENGAGE_STAND
        return 0.0

    def order_ships(self, ids, order, point=None, target=None, manual=True, intent=None):
        if order in ('Land marines', 'Supply', 'Repair'):
            place = self.entity(target)
            if isinstance(place, Island) and place.landlocked:
                self.note(f'{place.name} is inland; no ship can reach it.')
                return
        for s in self.ships:
            if s.id not in ids or not s.alive or s.convoy and manual: continue
            if not manual and order=='Engage' and s.attack_run in ('out','regroup'):
                continue
            if not manual and order!='Repair' and s.order=='Repair':
                dock=self.entity(s.target)
                if isinstance(dock,Island) and dock.side==s.side and dock.supplies>0:
                    continue
            spot=point
            if intent is not None and point is not None:
                hold=self.intent_range(s,intent)
                gap=math.dist([s.x,s.y],point)
                if hold>0 and gap>.5:
                    back=hold/gap
                    spot=self.board.sea_point([point[0]+(s.x-point[0])*back,
                                               point[1]+(s.y-point[1])*back])
            station=list(spot) if spot is not None and order in COMBAT_ORDERS else None
            previous=s.station if order in COMBAT_ORDERS else s.destination
            if not manual and s.order==order and s.target==target:
                if spot is None:
                    if s.destination is None:
                        continue
                elif previous is not None and math.dist(previous,spot)<(1.0 if order in COMBAT_ORDERS else self.ORDER_SLACK):
                    continue
            s.station=station
            if intent is not None:
                s.tactical_role=intent
                s.tactical_range=self.intent_range(s,intent)
                if intent=='torpedo':
                    s.attack_run='';s.attack_origin=None
            elif order not in COMBAT_ORDERS:
                s.tactical_role='';s.tactical_range=0.0
            changed=(s.order!=order or s.destination!=(list(spot) if spot else None) or s.target!=target)
            s.order, s.destination, s.target = order, list(spot) if spot else None, target
            if changed:
                s.route=[];s.nav_goal=None
                self.chronicle.ordered(self,s,order,spot,target)
                if self.recorder is not None:
                    self.recorder.order(self,s,order,spot,target,manual,intent)
            if manual:
                s.auto=False
                f=self.formation_for(s.id)
                if f:f.auto=False
                if f and f.mission=='Patrol':f.mission='Hold';f.polygon=[];f.waypoints=[]

    def launch(self, ids, mission, point, target=None):
        count = 0
        for p in self.planes:
            if p.id not in ids or p.status != 'Ready': continue
            home = self.entity(p.home)
            if not self.can_base(p, home): continue
            if mission=='CAP' and p.role!='Fighter':continue
            if mission.startswith('Strike') and p.role=='Scout':continue
            p.x, p.y = home.x, home.y
            p.status, p.mission = 'Airborne', mission
            p.destination, p.target = list(point), target
            p.endurance, p.load = 160, 1
            count += 1
        if count and any(self.mine(p.side) and p.id in ids for p in self.planes):
            self.note(f'{count} aircraft launched: {mission.lower()}.')
        return count

    def home_operational(self, home, side):
        if isinstance(home, Ship): return home.side == side and home.alive and home.hp > home.max_hp*.25 and home.fire < 15
        return isinstance(home, Island) and home.side == side and home.runway > 25 and home.supplies > 0

    TURN_RADIUS={'BB':.85,'CA':.65,'CL':.55,'DD':.40,'AP':.70,'AK':.75}

    def turn_rate(self,e):
        """Radians a minute this ship can swing, from her turning circle."""
        radius=self.TURN_RADIUS.get(getattr(e,'kind',''),.6)
        pace=self.ship_speed(e) if isinstance(e,Ship) else e.speed
        swing=self.ship_traits(e).get('turn_rate',1.0) if isinstance(e,Ship) else 1.0
        return max(.05,pace/60.0)/radius*swing

    def steer(self,e,desired,dt):
        """Swing the bow toward a heading, as far as the rudder allows."""
        delta=(desired-e.heading+math.pi)%math.tau-math.pi
        limit=self.turn_rate(e)*dt
        e.heading+=max(-limit,min(limit,delta))
        return abs(delta)

    def move(self, e, point, speed, dt):
        dx, dy = point[0]-e.x, point[1]-e.y
        d = math.hypot(dx, dy)
        step = speed/60*dt
        if isinstance(e,Ship):
            goal=self.board.sea_point(point)
            formation=self.formation_for(e.id)
            guarded=(e.order=='Repair' or self.automatic(e.side) or e.auto or (formation and formation.auto)) and (
                e.order in ('Move','Repair') or (formation and formation.mission=='Raid trade'))
            avoid=self.battery_zones(e.side) if guarded else ()
            if guarded and e.order in ('Move','Repair'):
                ranges={'BB':19.0,'CA':13.0,'CL':11.0,'DD':9.0}
                avoid+=tuple((c[0],c[1],ranges[c[3]])
                             for c in self.contacts[e.side].values()
                             if self.time-c[2]<30 and c[3] in ranges)
            def navigable(a,b):
                return self.board.clear(a,b) and self.board.safe_leg(a,b,avoid)
            if avoid and e.route and not self.board.safe_leg([e.x,e.y],e.route[0],avoid):
                e.route=[];e.nav_goal=None
            if e.nav_goal is None or math.dist(e.nav_goal,goal)>4 or not e.route:
                # A goal with no path must not re-run the search every tick.
                stale=(e.nav_goal is not None and math.dist(e.nav_goal,goal)<=4
                       and self.time-e.nav_block<45)
                if not stale:
                    formation=self.formation_for(e.id)
                    area=formation.polygon if formation and formation.mission=='Patrol' and formation.polygon and within([e.x,e.y],formation.polygon) else None
                    e.route=self.board.route([e.x,e.y],goal,area,avoid=avoid);e.nav_goal=goal
                    if not e.route:e.nav_block=self.time
            if not e.route:
                if avoid:return False  # Never fall back to steaming through a battery.
                # No path to follow: steer straight for it, still on the rudder.
                if d<=step and d<1.0:
                    e.x,e.y=point;return True
                if d>1e-9:
                    self.steer(e,math.atan2(dy,dx),dt)
                    trial=[e.x+math.cos(e.heading)*step,e.y+math.sin(e.heading)*step]
                    if navigable([e.x,e.y],trial):e.x,e.y=trial
                return math.dist([e.x,e.y],goal)<1
            radius=self.TURN_RADIUS.get(e.kind,.6)
            reach=max(.5,radius*1.5)
            while len(e.route)>1 and math.dist([e.x,e.y],e.route[0])<reach:
                e.route.pop(0)
            waypoint=e.route[0];d=math.dist([e.x,e.y],waypoint)
            last=len(e.route)==1
            if d<(min(reach,.8) if last else reach):
                e.route.pop(0)
                if not e.route:return math.dist([e.x,e.y],goal)<max(1.0,reach)
                waypoint=e.route[0];d=math.dist([e.x,e.y],waypoint)
            desired=math.atan2(waypoint[1]-e.y,waypoint[0]-e.x)
            error=self.steer(e,desired,dt)
            if error>2.1 and d<reach*2.5 and len(e.route)>1:
                e.route.pop(0)
            step=min(step,max(d,step))
            nxt=[e.x+math.cos(e.heading)*step,e.y+math.sin(e.heading)*step]
            if not navigable([e.x,e.y],nxt):
                nxt=None
                swing=self.turn_rate(e)*dt
                for turn in (.4,-.4,.8,-.8,1.2,-1.2,1.6,-1.6,2.1,-2.1):
                    a=e.heading+turn
                    trial=[e.x+math.cos(a)*step,e.y+math.sin(a)*step]
                    if navigable([e.x,e.y],trial):
                        # Come round toward the clear heading at rudder rate.
                        e.heading+=max(-swing,min(swing,turn))
                        nxt=[e.x+math.cos(e.heading)*step,e.y+math.sin(e.heading)*step]
                        if not navigable([e.x,e.y],nxt):nxt=trial;e.heading=a
                        break
                if nxt is None:
                    # Boxed in. Drop the route so a fresh one is searched for.
                    e.route=[];e.nav_goal=None;return False
                e.x,e.y=nxt
                return False
            e.x,e.y=nxt
            return not e.route and math.dist([e.x,e.y],goal)<max(1.0,reach)
        if d <= step:
            e.x, e.y = point
            return True
        e.x += dx/d*step
        e.y += dy/d*step
        return False

    def damage(self, target, amount, source='', weapon='gunfire', attacker=None, officer_ids=None):
        if attacker is not None:
            self.provoke(getattr(attacker,'side',''),
                         getattr(target,'side',''),
                         f'Fired on by {source}.' if source else 'Fired upon.')
        if isinstance(target, Ship):
            if not target.alive: return
            if source:
                target.last_attacker = source
                target.last_attacker_id = getattr(attacker,'id',None)
            if weapon in ('gunfire','shore battery'):
                amount *= self.ship_traits(target).get('gun_armour', 1.0)
            applied=min(target.hp,amount)
            if self.recorder is not None:
                self.recorder.damage(self,target,applied,weapon,
                                     attacker if attacker is not None else None,
                                     source=source or None,
                                     hp_before=round(target.hp,2),
                                     hp_after=round(max(0,target.hp-amount),2),
                                     aspect=round(aspect(target,
                                                         getattr(attacker,'x',target.x),
                                                         getattr(attacker,'y',target.y)),3),
                                     fatal=amount>=target.hp)
            if source or attacker is not None:
                self.chronicle.exchange(self,attacker if attacker is not None else source,target,applied,weapon,True)
                if isinstance(attacker,Ship) and attacker.side!=target.side and officer_ids is None:
                    self.credit_damage(attacker.id,applied)
                if officer_ids is not None:
                    for o in self.officers:
                        if o.id in officer_ids:o.damage+=applied
            target.hp = max(0, target.hp-amount)
            target.fire += amount*.09
            target.flooding += amount*.055
            target.engine = max(.3, target.engine-amount/900)
            self.officer_casualty(target, amount, weapon)
            if not target.alive:
                self.record_loss(target,'combat damage',credit_killer=officer_ids is None)
                if officer_ids is not None:
                    for o in self.officers:
                        if o.id in officer_ids:o.kills+=1
        elif isinstance(target, Island):
            if self.recorder is not None:
                self.recorder.damage(self,target,amount,weapon,
                                     attacker if attacker is not None else None,
                                     source=source or None,
                                     battery_before=round(target.battery,2),
                                     garrison_before=round(target.garrison,2))
            standing = target.battery
            target.battery = max(0, target.battery-amount*1.1)
            target.garrison = max(0, target.garrison-amount*.4)
            if standing > 0 and target.battery <= 0:
                self.note(f'{target.name}: coastal battery silenced; the guns are out of action.')
                self.chronicle.record(self.time,'battery_silenced',place=target.name,
                                      side=target.side,by=source)

    def substep(self):
        """How finely to simulate right now."""
        if self.torpedoes or any(b.ended is None for b in self.battles):
            return .25
        if self.time >= self._tension_at:
            self._tension_at = self.time+20
            afloat=[s for s in self.ships if s.alive]
            nearest=min((math.hypot(a.x-b.x,a.y-b.y)
                         for n,a in enumerate(afloat) for b in afloat[n+1:]
                         if self.at_war(a.side,b.side)),default=999)
            shore=min((math.hypot(s.x-i.x,s.y-i.y) for s in afloat
                       for i in self.islands if self.at_war(s.side,i.side)),default=999)
            self._tension=min(nearest,shore)
        return .25 if self._tension<45 else 1.0 if self._tension<140 else 5.0

    def step(self, dt):
        if self.winner: return
        remaining = dt
        while remaining > 1e-8 and not self.winner:
            h = min(self.substep(), remaining)
            self.tick(h)
            remaining -= h

    def tick(self, dt):
        self.time += dt
        self.chronicle.sample(self)
        if self.recorder is not None:
            self.recorder.state(self)
        self.economy(dt)
        self.tick_merchants()
        self.tick_convoys()
        self.tick_logistics()
        self.tick_trade()
        self.tick_officers(dt)
        self.tick_rumours()
        self.effects = [e for e in self.effects if self.time-e[4] < 2]
        if self.time>=self._detect_at:
            self._detect_at=self.time+2
            self.detect()
        self.operation_timer-=dt
        if self.operation_timer<=0:
            self.tick_formations();self.operation_timer=2
        self.ai_timer -= dt
        if self.ai_timer <= 0:
            self.plan_ai()
            self.ai_timer = 5
        live=[s for s in self.ships if s.hp>0]
        afloat={}
        for e in live:
            afloat.setdefault(e.side,[]).append(e)
        berths={}
        for i in self.islands:
            if i.level>=PORT_MIN_REPAIR and i.supplies>0:
                berths.setdefault(i.side,[]).append(i)
        foes={side:[e for other in self.enemy_order(side) for e in afloat.get(other,())
                    if e.id in self.visible[side]] for side in self.powers}
        # Only harbours that can service a ship are worth testing proximity to.
        docks={side:berths.get(side,[]) for side in self.powers}
        self._aimed={}
        for s in live:
            if s.firing is not None:
                self._aimed[s.firing]=self._aimed.get(s.firing,0)+1
        for s in live:
            if not s.alive: continue
            s.cooldown -= dt
            s.torpedo_cooldown -= dt
            attrition = (s.fire*.003+s.flooding*.002)*dt
            if attrition > 0 and self.recorder is not None:
                self.recorder.damage(self, s, min(attrition, s.hp), 'attrition', None,
                                     fire=round(s.fire, 3),
                                     flooding=round(s.flooding, 3),
                                     hp_before=round(s.hp, 2),
                                     hp_after=round(max(0, s.hp-attrition), 2),
                                     fatal=attrition >= s.hp)
            s.hp = max(0, s.hp-attrition)
            drill = self.ship_traits(s)
            s.fire = max(0, s.fire-.035*dt*drill.get('fire_control',1.0))
            s.flooding = max(0, s.flooding-.018*dt*drill.get('flood_control',1.0))
            if not s.alive:
                self.record_loss(s,'fire and flooding')
                continue
            target = self.entity(s.target)
            dest = s.destination
            if s.order in COMBAT_ORDERS and target and s.station is None:
                if isinstance(target, Island): dest = target.anchor
                elif s.target in self.contacts[s.side]: dest = self.contacts[s.side][s.target][:2]
                else: dest = None
                hold = (self.TORPEDO_RUN if s.order=='Torpedo attack'
                        else self.ship_gun_range(s)*self.ENGAGE_STAND)
                if dest and math.hypot(s.x-dest[0], s.y-dest[1]) < max(3, hold): dest = None
            if s.order in ('Land marines', 'Supply', 'Repair') and isinstance(target, Island):
                dest = self.board.sea_point(target.anchor)
            before=[s.x,s.y]
            maneuvered = self.tactical_move(s,dt,foes.get(s.side,()),dest)
            if not maneuvered and dest and self.move(s, dest, self.group_speed(s), dt):
                if s.order == 'Move': s.order, s.destination = 'Hold', None
                elif s.order in COMBAT_ORDERS: s.destination=None;s.route=[]
            s.velocity=[(s.x-before[0])/max(dt,1e-9),(s.y-before[1])/max(dt,1e-9)]
            if s.order == 'Land marines' and isinstance(target, Island) and alongside(s, target, 8):
                self.landing(s, target, dt)
            if s.order == 'Supply' and isinstance(target, Island) and target.side == s.side and alongside(s, target, 8):
                amount = min(s.cargo, .8*dt)
                target.supplies += amount
                s.cargo -= amount
            for i in docks.get(s.side,()):
                if alongside(s,i,9) and i.supplies>0:
                    use = min(i.supplies, dt*.02)
                    i.supplies -= use
                    repairing=s.order=='Repair' and s.target==i.id
                    yard=self.ship_traits(s)
                    s.hp = min(s.max_hp, s.hp+use*(1 if repairing else .05)
                               *yard.get('repair',1.0))
                    if repairing:
                        s.fire=max(0,s.fire-dt*.5);s.flooding=max(0,s.flooding-dt*.5)
                        s.engine=min(1,s.engine+dt*.0005)
                        if s.hp>=s.max_hp and s.engine>=1 and not s.fire and not s.flooding:
                            s.torpedoes=s.spec[5];s.order='Hold';s.destination=None
                            self.chronicle.record(self.time,'refit_completed',ship=s.id,side=s.side,base=i.id)
                            if self.mine(s.side):self.note(f'{s.name}: repairs complete at {i.name}.')
                    if s.kind=='AP':
                        for unit in self.embarked(s):
                            self.reinforce_division(unit,use*11)
                        if self.lift(s)>0 and i.supplies>80:
                            for unit in self.waiting_to_embark(s,i):
                                if self.lift(s)<=0:break
                                self.embark(unit,s,at=i)
                    s.ammo = min(100, s.ammo+use*2*yard.get('ammo_fill',1.0))
                    if s.torpedoes<s.spec[5]:
                        s.torpedoes=min(s.spec[5],
                                        s.torpedoes+use*.22*yard.get('torpedo_fill',1.0))
                    if s.attack_run=='out' and s.torpedoes>=s.spec[5]*.75:
                        s.attack_run=''
            self.ship_combat(s,dt,foes.get(s.side,()),maneuver=False,
                             shore_turn=not maneuvered and dest is None)
            self.check_bombardment(s)
        self.shore_bombardment(dt)
        self.tick_troops(dt)
        self.update_torpedoes(dt)
        for i in self.islands:
            i.cooldown -= dt
            if i.battery>0 and i.cooldown<=0 and self.at_war_at_all(i.side):
                enemies=[s for s in live if self.at_war(i.side,s.side) and alongside(s,i,12)
                         and self.board.clear(i.anchor,[s.x,s.y])]
                if enemies:
                    t = min(enemies,key=lambda s:distance(s,i))
                    self.commit(i,t,'Coastal defense')
                    weight=self.rng.uniform(.5,2)*i.battery/50*impact(t,i.x,i.y)
                    if self.recorder is not None:
                        self.recorder.shore(self,i,t,damage=round(weight,3),
                                            range=round(distance(t,i),3),
                                            battery=round(i.battery,2))
                    self.damage(t, weight, i.name+' coastal battery', 'shore battery')
                    self.effects.append([i.x,i.y,t.x,t.y,self.time,'shore'])
                    i.cooldown = 3
            if i.capture>0 and self.time-i.capture_at>60:
                i.capture=max(0.0,i.capture-dt*1.6)
                if i.capture<=0:
                    side=i.capture_side;i.capture_side=''
                    if self.mine(side):self.note(f'{i.name}: the landing has been thrown off the beach.')
            if i.side!=UNCLAIMED and i.supplies<420:
                rate=self.LOCAL_SUPPLY.get(i.place,.005)*(.4+.14*i.level)
                i.supplies=min(420.0,i.supplies+rate*dt)


    def ship_speed(self, s):
        """Her speed now: base, less damage, plus what her people add."""
        base = s.spec[1]*s.engine_quality
        guard = self.ship_traits(s).get('engine_guard', 1.0)
        engine = 1.0-(1.0-max(.2, s.engine))*guard
        hull = max(.3, s.hp/s.max_hp)
        return base*engine*hull*self.ship_traits(s).get('speed', 1.0)

    def ship_gun_range(self, s):
        return s.gun_range*self.ship_traits(s).get('gun_range', 1.0)

    def ship_turn_rate(self, s):
        return math.degrees(self.turn_rate(s))

    def ship_sight(self, s, base=23.0):
        return base*self.ship_traits(s).get('lookout', 1.0)

    def aim_point(self, target):
        """Where a ship lays her guns on this target."""
        return target.anchor if isinstance(target, Island) else [target.x, target.y]

    FIGHTING_BEARING = 30.0
    ANGLE_WEIGHT = .85
    STATION_SLACK = 2.0
    ENGAGE_STAND = .90
    TORPEDO_RUN = 5.5
    BOMBARD_DONE = 45.0

    TARGET_WORTH = {'BB': 3.0, 'CA': 2.2, 'CL': 1.6, 'DD': 1.2, 'AP': 1.7, 'AK': .8}
    # How many ships can usefully shoot at one before the rest are wasted.
    TARGET_SOAK = {'BB': 4, 'CA': 3, 'CL': 2, 'DD': 1.5, 'AP': 1.5, 'AK': 1}

    def choose_target(self, s, enemies):
        """Which enemy a ship lays her guns on."""
        best, pick = 0.0, None
        taste = self.ship_style(s)
        scored = [] if (self.recorder is not None
                        and self.recorder.on('decision')) else None
        for e in enemies:
            score = self._target_score(s, e, taste)
            if scored is not None:
                scored.append([e.id, e.name, e.kind, round(score, 4),
                               round(distance(s, e), 2),
                               round(e.hp/max(1, e.max_hp), 3)])
            if score > best:
                best, pick = score, e
        if scored:
            self.recorder.decision(self, s, 'target',
                                   chose=pick.id if pick else None,
                                   score=round(best, 4),
                                   firing_at=s.firing, ordered_at=s.target,
                                   considered=sorted(scored, key=lambda r: -r[3])[:8])
        return pick

    def _target_score(self, s, e, taste=None):
        """What this enemy is worth to this ship, right now. Zero if out of reach."""
        d = distance(s, e)
        if d > s.gun_range*1.4:
            return 0.0
        worth = self.TARGET_WORTH.get(e.kind, 1.0)
        if e.convoy:
            force = self.formation_for(s.id)
            worth = 3.4 if force is not None and force.mission == 'Raid trade' else .55
        share = e.hp/max(1, e.max_hp)
        if share < .35:
            worth *= 2.1              # finish her: a cripple sinks cheaply
        elif share < .7:
            worth *= 1.3
        if e.name and e.name == s.last_attacker:
            worth *= 1.4              # answer the ship that is hitting us
        if e.kind == 'DD' and d < 9 and e.torpedoes > 0:
            worth *= 1.6              # a destroyer inside torpedo water
        # What the commander tells his gunnery officers to look for first.
        if taste is None:
            taste = self.ship_style(s)
        if taste is not None:
            if e.kind in ('DD', 'CL') and taste['screen_first'] > .5:
                worth *= 1+.55*taste['screen_first']
            if e.kind in ('BB', 'CA') and taste['capital'] > .5:
                worth *= 1+.5*taste['capital']
            if taste['objective'] > .5 and s.target is not None and e.id != s.target:
                worth *= 1-.3*taste['objective']
            if taste['opportunism'] > .4 and share < .5:
                worth *= 1+.35*taste['opportunism']
        crowd = self._aimed.get(e.id, 0)
        soak = self.TARGET_SOAK.get(e.kind, 2)
        if crowd > soak:
            worth /= 1+(crowd-soak)*.6
        return worth/(1.0+d*.22)

    def ship_combat(self, s, dt=.25, enemies=None, maneuver=True, shore_turn=True):
        if s.weapons == 'Hold fire': return
        if enemies is None:
            enemies = [e for e in self.ships if e.alive and self.at_war(s.side,e.side) and e.id in self.visible[s.side]]
        if maneuver:
            self.tactical_move(s,dt,enemies,s.destination)
        # Pursuit targets may be beyond range; immediate fire targets may not.
        enemies=[e for e in enemies if distance(s,e)<max(self.ship_gun_range(s),
                 7 if s.torpedoes>0 else 0) and self.board.clear([s.x,s.y],[e.x,e.y])]
        preferred = self.entity(s.target)
        urgent = [e for e in enemies if e.kind=='DD' and e.torpedoes>0 and distance(s,e)<8]
        if urgent and (not isinstance(preferred,Ship) or preferred not in urgent):
            target = self.choose_target(s,urgent)
        elif isinstance(preferred, Ship) and preferred in enemies:
            target = preferred
        else:
            held = self.entity(s.firing)
            target = self.choose_target(s, enemies)
            if (isinstance(held, Ship) and held in enemies
                    and distance(s, held) < s.gun_range*1.4
                    and (target is None or self._target_score(s, target)
                         < self._target_score(s, held)*1.45)):
                target = held
        s.firing = target.id if isinstance(target, Ship) else None
        if self.recorder is not None and self.recorder.on('decision'):
            self.recorder.decision(
                self, s, 'laid_on',
                chose=getattr(target, 'id', None),
                on=getattr(target, 'name', None),
                because=('urgent' if urgent and target in urgent else
                         'ordered' if target is preferred else
                         'held' if target is not None and target.id == s.firing
                         and isinstance(preferred, Ship) is False else 'chosen'),
                in_reach=[e.id for e in enemies][:12])
        if (s.order in ('Engage','Bombard') and isinstance(preferred, Island)
                and preferred.side!=s.side
                and not any(e.kind in ('BB','CA','CL','DD') for e in enemies)):
            target=preferred
        if target is None and s.order in ('Engage','Bombard','Land marines'):
            shore=[i for i in self.islands
                   if self.at_war(s.side,i.side) and i.battery>0
                   and math.dist([s.x,s.y],i.anchor)<s.gun_range]
            if s.kind not in ('AP','AK'):
                shore+=[i for i in self.islands
                        if i.capture>0 and i.capture_side==s.side and i.side!=s.side
                        and (i.battery>0 or i.garrison>0)
                        and math.dist([s.x,s.y],i.anchor)<s.gun_range]
            target=min(shore,key=lambda i:math.dist([s.x,s.y],i.anchor),default=None)
        if not target: return
        aim=self.aim_point(target)
        # Check the cheap range test before tracing line of sight.
        reach=self.ship_gun_range(s)
        d = math.hypot(s.x-aim[0], s.y-aim[1])
        if d>max(reach,7 if isinstance(target,Ship) else 0): return
        if not self.board.clear([s.x,s.y],aim): return
        # Only the mounts that can train on the target contribute.
        bearing=relative_bearing(s,aim[0],aim[1])
        if shore_turn and isinstance(target,Island) and not s.destination and not s.route:
            self.lay_guns(s,target,bearing,d,dt)
        aim=self.aim_point(target)
        d=math.hypot(s.x-aim[0],s.y-aim[1])
        bearing=relative_bearing(s,aim[0],aim[1])
        portion=gun_fraction(s.kind,bearing)
        if s.weapons in ('All weapons','Guns only') and portion>0 and d<reach and s.cooldown<=0 and s.ammo>=1:
            self.commit(s,target,'Bombardment' if isinstance(target,Island) else 'Surface action')
            bonus=self.ship_traits(s)
            s.ammo-=1*bonus.get('ammo_use',1.0)
            s.cooldown=2.5*bonus.get('gun_cycle',1.0)
            firing=[m for m in MOUNTS.get(s.kind,()) if m['weapon']=='gun' and bears(m,bearing)]
            for m in firing:
                self.effects.append([s.x,s.y,aim[0],aim[1],self.time,'gun',
                                     [m['station'],m['centre'],round(s.heading,3),s.kind]])
            if not firing:
                self.effects.append([s.x,s.y,aim[0],aim[1],self.time,'gun'])
            chance=min(.98,(.70-.32*d/max(1,reach))*bonus.get('gun_hit',1.0))
            roll=self.rng.random()
            struck=roll<chance
            weight=0.0
            angle=impact(target,s.x,s.y) if struck else 0.0
            if struck:
                weight=(s.salvo*bonus.get('gun_damage',1.0)*portion
                        *self.rng.uniform(.6,1.3)*angle)
                if isinstance(target,Island):
                    weight*=bonus.get('shore_damage',1.0)
            if self.recorder is not None:
                self.recorder.salvo(self,s,target,
                                    range=round(d,3),bearing=round(bearing,1),
                                    portion=round(portion,3),reach=round(reach,2),
                                    chance=round(chance,4),roll=round(roll,4),
                                    hit=struck,damage=round(weight,3),
                                    impact=round(angle,3),ammo=round(s.ammo,2),
                                    mounts=[[m['station'],m['centre']] for m in firing],
                                    aim=[round(aim[0],3),round(aim[1],3)])
            if struck:
                self.damage(target, weight, s.name, 'gunfire', s)
            elif isinstance(target,Ship):
                self.chronicle.exchange(self,s,target,0,'gunfire',False)
        outfit=s.spec[5] or 1
        spend=(s.attack_run not in ('out','regroup')
               and not (isinstance(target,Ship) and target.convoy
                        and s.torpedoes<=outfit*.5))
        if (isinstance(target, Ship) and spend
                and s.weapons in ('All weapons','Torpedoes only') and d<7
                and s.torpedoes>0 and s.torpedo_cooldown<=0 and torpedoes_bear(s.kind,bearing)):
            # Snapshot lead; torpedoes cannot home on a moving target.
            self.commit(s,target)
            fish=self.ship_traits(s)
            pace=fish.get('torpedo_speed',1.0)
            travel=d/(42*pace/60)
            tx=target.x+target.velocity[0]*travel
            ty=target.y+target.velocity[1]*travel
            a=math.atan2(ty-s.y,tx-s.x)
            officers=list(self.officers_aboard(s.id))
            admiral=self.force_admiral(s.id)
            if admiral and admiral not in officers:officers.append(admiral)
            self.torpedoes.append(Torpedo(s.side,s.x,s.y,math.cos(a),math.sin(a),owner=s.name,
                                          pace=pace,punch=fish.get('torpedo_damage',1.0),
                                          owner_id=s.id,owner_kind=s.kind,officer_ids=[o.id for o in officers]))
            self.chronicle.record(self.time,'torpedo_launched',ship=s.id,side=s.side,
                                  target=target.id,position=[s.x,s.y],heading=a)
            if self.recorder is not None:
                fish=self.torpedoes[-1]
                fish.tag=f'{s.id}-{self.next_id}-{round(self.time,2)}'
                self.recorder.torpedo(self,'launch',fish=fish.tag,by=s.id,
                                      name=s.name,side=s.side,target=target.id,
                                      at=[round(s.x,3),round(s.y,3)],
                                      heading=round(math.degrees(a)%360,1),
                                      range=round(d,3),travel=round(travel,2),
                                      lead=[round(tx,3),round(ty,3)],
                                      pace=round(pace,3),left=s.torpedoes-1)
            s.torpedoes-=1; s.torpedo_cooldown=8
            if s.torpedoes<=outfit*.5:
                s.attack_run='out'
                s.attack_origin=[target.x,target.y]

    # -- marching ----------------------------------------------------------

    def order_troops(self,ids,order,point=None,target=None):
        """Give a regiment its orders."""
        moved=0
        for u in self.infantry:
            if u.id not in ids or not u.alive or u.embarked:continue
            spot=list(point) if point else None
            if spot is not None:
                ashore=self.dry_ground(spot)
                if ashore is None and order=='Embark':
                    ship=self.entity(target)
                    ashore=(self.shore_for(u,ship)
                            if isinstance(ship,Ship) else None)
                if ashore is None:
                    self.note(f'{u.name}: there is no dry land there.')
                    continue
                spot=ashore
            changed=(u.order!=order or u.destination!=spot or u.target!=target)
            u.order,u.destination,u.target=order,spot,target
            if changed:
                u.route=[];u.nav_goal=None;u.nav_block=-1e9
                self.chronicle.record(self.time,'march_order',unit=u.id,
                                      name=u.name,side=u.side,order=order,
                                      point=spot,target=target)
                if self.recorder is not None:
                    self.recorder.write('march',self.time,unit=u.id,name=u.name,
                                        side=u.side,order=order,point=spot,
                                        target=target)
            moved+=1
        return moved

    def march(self,u,dt):
        """Move a regiment one tick along its route."""
        goal=u.destination
        if not goal:return False
        lf=self.board.landform
        if math.dist([u.x,u.y],goal)<1.2:
            u.destination=None;u.route=[];u.nav_goal=None
            if u.order in ('March','Retreat'):u.order='Hold'
            return True
        if (u.nav_goal is None or math.dist(u.nav_goal,goal)>2
                or (not u.route and math.dist([u.x,u.y],goal)>1.2)):
            if self.time-u.nav_block>45:
                u.route=self.board.land_route([u.x,u.y],goal)
                u.nav_goal=list(goal)
                if not u.route:
                    u.nav_block=self.time
                    # Nothing to be done: she cannot get there on foot.
                    u.order='Hold';u.destination=None;u.route=[]
                    if self.mine(u.side):
                        self.note(f'{u.name}: no way overland to that ground.')
                    return False
        mark=u.route[0] if u.route else goal
        gap=math.dist([u.x,u.y],mark)
        if gap<.6:
            if u.route:u.route.pop(0)
            if not u.route and math.dist([u.x,u.y],goal)<1.2:
                u.order='Hold' if u.order=='March' else u.order
                u.destination=None
                return True
            return False
        # Speed comes from the ground she is standing on.
        cost=lf.going_at(int(u.x),int(u.y))
        if cost==float('inf') or cost<=0:cost=1.0
        speed=u.pace/cost
        step=min(gap,speed/60.0*dt)
        u.heading=math.atan2(mark[1]-u.y,mark[0]-u.x)
        nx=u.x+math.cos(u.heading)*step
        ny=u.y+math.sin(u.heading)*step
        if self.board.land_step([nx,ny]) is None:
            u.route=[];u.nav_goal=None
            return False
        work=self.crossing(u.side,[u.x,u.y],
                           [u.x+math.cos(u.heading)*FORT_DEPTH,
                            u.y+math.sin(u.heading)*FORT_DEPTH])
        if work is not None:
            step/=FORT_DRAG
            nx=u.x+math.cos(u.heading)*step
            ny=u.y+math.sin(u.heading)*step
            self.hurt_division(u,FORT_TOLL*(u.strength/1000.0)*dt)
            if not u.alive:
                self.record_loss(u,'destroyed on the wire')
                return False
            if self.mine(u.side) and self.time-getattr(u,'_wire_at',-999)>60:
                u._wire_at=self.time
                self.note(f'{u.name} is fighting through entrenchments.')
        u.x,u.y=nx,ny
        u.marched+=step
        return False

    def tick_troops(self,dt):
        """Every regiment: march, suffer the high ground, press a siege."""
        lf=self.board.landform
        for u in self.infantry[:]:
            if not u.alive:continue
            if u.embarked:
                ship=self.entity(u.aboard)
                if isinstance(ship,Ship) and ship.alive:
                    u.x,u.y=ship.x,ship.y
                    continue
                # Her transport has gone down under her.
                self.record_loss(u,'lost with her transport')
                continue
            if u.order=='Embark' and self.go_aboard(u):continue
            if u.order in ('March','Besiege','Retreat','Fortify','Embark'):
                arrived=self.march(u,dt)
                if arrived and u.order=='Retreat':
                    # Far enough. She stands again where she stopped.
                    u.order='Hold';u.destination=None
            # The tall mountains take their toll on anybody up there.
            if lf.punishing(int(u.x),int(u.y)):
                self.hurt_division(u,EXPOSURE*dt)
                if not u.alive:
                    self.record_loss(u,'lost in the mountains')
                    continue
            if u.order=='Besiege':
                self.press_siege(u,dt)
            elif u.order=='Fortify':
                self.dig_in(u,dt)
        self.infantry=[u for u in self.infantry if u.alive]
        self.field_combat(dt)

    def check_bombardment(self,s):
        """A bombardment is finished when the place it was aimed at is beaten."""
        if s.order!='Bombard':return
        place=self.entity(s.target)
        if not isinstance(place,Island):
            s.order='Hold';s.destination=None;s.station=None
            s.tactical_role='';s.tactical_range=0.0
            return
        beaten=place.battery<=0 and place.garrison<=self.BOMBARD_DONE
        if not beaten and place.side!=s.side:return
        s.order='Hold';s.destination=None;s.station=None;s.route=[]
        s.tactical_role='';s.tactical_range=0.0
        if self.mine(s.side):
            self.note(f'{s.name}: {place.name} beaten down — battery out, '
                      f'garrison {place.garrison:.0f}. Ceasing fire.'
                      if beaten else f'{s.name}: {place.name} is ours; ceasing fire.')

    def lay_guns(self,s,target,bearing,d,dt):
        """Train a stationary bombardment hull with the common rudder model."""
        if not isinstance(target,Island):return
        absolute=math.atan2(target.anchor[1]-s.y,target.anchor[0]-s.x)
        options=[absolute-math.radians(a) for a in range(0,360,15)]
        heading=max(options,key=lambda h:gun_fraction(s.kind,math.degrees(absolute-h)%360)
                    -.05*abs((h-s.heading+math.pi)%math.tau-math.pi))
        self.steer(s,heading,dt)

    def update_torpedoes(self, dt):
        watching=self.recorder is not None and self.recorder.on('torpedo')
        for t in self.torpedoes[:]:
            travel=42*t.pace/60*dt
            t.x+=t.dx*travel; t.y+=t.dy*travel; t.remaining-=travel
            if not self.board.water([t.x,t.y]):t.remaining=0
            if watching:
                # Every leg of the run, so the track can be drawn back.
                self.recorder.torpedo(self,'run',fish=t.tag,
                                      at=[round(t.x,3),round(t.y,3)],
                                      left=round(t.remaining,2))
            target=next((s for s in self.ships if s.alive and self.at_war(t.side,s.side) and distance(s,t)<.65),None)
            if target:
                weight=self.rng.uniform(20,40)*t.punch*impact(target,t.x-t.dx,t.y-t.dy,'torpedo')
                owner=self.entity(t.owner_id) if t.owner_id is not None else next(
                    (s for s in self.ships if s.name==t.owner and s.side==t.side),None)
                if owner is None and t.owner_id is not None:
                    owner=SimpleNamespace(id=t.owner_id,name=t.owner,side=t.side,kind=t.owner_kind)
                self.damage(target,weight,t.owner,'torpedo',owner,t.officer_ids); t.remaining=0
                self.chronicle.record(self.time,'torpedo_resolved',ship=t.owner_id,side=t.side,
                                      outcome='hit',target=target.id)
                if watching:
                    self.recorder.torpedo(self,'hit',fish=t.tag,target=target.id,
                                          victim=target.name,
                                          at=[round(t.x,3),round(t.y,3)],
                                          damage=round(weight,3))
                self.effects.append([t.x,t.y,t.x,t.y,self.time,'hit'])
            if t.remaining<=0:
                if not target:
                    self.chronicle.record(self.time,'torpedo_resolved',ship=t.owner_id,
                                          side=t.side,outcome='expired_or_grounded')
                    if watching:
                        self.recorder.torpedo(self,'missed',fish=t.tag,
                                              at=[round(t.x,3),round(t.y,3)])
                self.torpedoes.remove(t)

    def landing(self, s, i, dt):
        """Put the regiments in this hull onto the beach."""
        if i.side==s.side:return
        if self.truce(s.side,i.side):
            s.order='Hold';return
        self.provoke(s.side,i.side,f'Troops landed at {i.name}.')
        aboard=self.embarked(s)
        if not aboard:
            s.order='Hold'
            return
        if i.side!=UNCLAIMED and i.garrison>0:self.commit(s,i,'Landing')
        # Going in under live guns costs men on the way to the beach.
        resistance=(i.garrison+i.battery*.8)/180
        toll=resistance*7.0/max(1,len(aboard))
        # Landing Coordinator is read off the ship putting them ashore.
        toll/=max(.2,self.ship_traits(s).get('landing',1.0))
        beach=self.dry_ground([i.x,i.y])
        if beach is None:
            s.order='Hold';return
        landed=self.disembark(s,[i.x,i.y])
        s.order='Hold'
        for unit in landed:
            if unit.kind!='Marines':
                self.hurt_division(unit,toll)
            if not unit.alive:
                self.record_loss(unit,f'destroyed in the surf at {i.name}')
                continue
            # Ashore and straight into the attack on the place they came for.
            unit.order='Besiege';unit.target=i.id
            unit.destination=[float(beach[0]),float(beach[1])]
        if i.capture_side!=s.side:
            i.capture=0.0;i.capture_side=s.side
        i.capture_at=self.time

    def take_settlement(self,i,side,by,garrison=40.0,ceded=False):
        """A settlement changes hands."""
        held=i.side
        i.side=side; i.capture=0; i.capture_side=''
        i.garrison=max(0.0,garrison)
        for p in self.planes:
            if p.home==i.id and not p.airborne:self.record_loss(p,'airbase captured')
        self.note(f'{i.name} captured by {side}.')
        self.chronicle.captured(self,i,side,by)
        if self.recorder is not None:
            self.recorder.event(self,'settlement_taken',place=i.name,side=side,
                                was=held,by=getattr(by,'name',None),
                                landlocked=bool(i.landlocked))
        related=[b for b in self.battles if i.id in b.participants]
        if related:
            b=max(related,key=lambda b:b.last_action)
            b.objectives.append({'time':self.time,'name':i.name,'side':side})
            b.events.append([self.time,f'{side} captured {i.name}.'])
            if b.ended is not None:
                b.result=side+' captured the objective'
                b.summary+=f' Subsequent objective secured: {i.name} by {side}.'
        if self.mine(side) or self.mine(held):
            self.alert='Island captured'
        self.reweigh(side);self.reweigh(held)
        self.settlement_lost(held,i,side,ceded=ceded)

    # -- fighting ----------------------------------------------------------

    CONTACT = 3.2
    EXCHANGE = 4.2
    FLANK = .85
    CAUGHT = .7
    BREAKING = .28
    ROUT_REACH = 60.0
    GUN_REACH = 8.0
    SHELLING = 1.6
    ARTILLERY_CLOSE = .45

    TOUGHNESS = {'Infantry': 1.0, 'Marines': 1.1, 'Armour': 1.8,
                 'Artillery': .8}

    def delivery(self,u):
        """What this body can actually bring to bear from where it is."""
        if u.kind!='Armour':return 1.0
        return self.board.landform.armour_at(int(u.x),int(u.y))

    def spread_of(self,u,foes):
        """The widest angle between two of the enemies on a regiment."""
        if len(foes)<2:return 0.0
        angles=[math.atan2(e.y-u.y,e.x-u.x) for e in foes]
        worst=0.0
        for i in range(len(angles)):
            for j in range(i+1,len(angles)):
                gap=abs((angles[i]-angles[j]+math.pi)%math.tau-math.pi)
                worst=max(worst,gap)
        return math.degrees(worst)

    def holding_value(self,u,foes):
        """What the ground and her posture are worth to this regiment."""
        lf=self.board.landform
        cover=lf.cover_at(int(u.x),int(u.y))
        if u.order in ('March','Besiege') and u.destination:
            cover*=self.CAUGHT
        cover/=1.0+self.FLANK*(self.spread_of(u,foes)/180.0)
        cover*=self.TOUGHNESS.get(u.kind,1.0)
        if self.behind_a_line(u) is not None:
            cover*=FORT_COVER
        if u.kind=='Artillery' and foes:
            cover*=self.ARTILLERY_CLOSE
        return max(.2,cover)

    def shore_toll(self,s,u,dt):
        """What one ship's guns take off one division in `dt` minutes."""
        reach=max(1.0,self.ship_gun_range(s))
        gap=math.dist([s.x,s.y],[u.x,u.y])
        if gap>reach:return 0.0
        accuracy=max(.2,1.0-SHORE_SPREAD*gap/reach)
        share=max(0.0,min(1.0,u.strength/max(1.0,u.max_strength)))
        bonus=self.ship_traits(s).get('shore_damage',1.0)
        return (SHORE_TOLL*s.salvo*bonus*accuracy*dt
                *share**SHORE_FALLOFF/self.holding_value(u,[]))

    def shore_bombardment(self,dt):
        """Warships with a fighting order shell enemy troops within reach."""
        ashore=[u for u in self.infantry if u.alive and not u.embarked]
        if not ashore:return
        watching=self.recorder is not None and self.recorder.on('damage')
        broken=[]
        for s in self.ships:
            if not s.alive or s.convoy or s.kind in ('AP','AK'):continue
            if s.order not in ('Engage','Bombard'):continue
            if s.weapons not in ('All weapons','Guns only') or s.ammo<1:continue
            # Something afloat comes first, always.
            if s.firing is not None:continue
            reach=self.ship_gun_range(s)
            marks=[u for u in ashore if self.at_war(s.side,u.side) and u.alive
                   and math.dist([s.x,s.y],[u.x,u.y])<=reach]
            if not marks:continue
            mark=min(marks,key=lambda u:math.dist([s.x,s.y],[u.x,u.y]))
            toll=min(mark.strength,self.shore_toll(s,mark,dt))
            if toll<=0:continue
            self.commit(s,mark,'Shore bombardment')
            s.ammo=max(0.0,s.ammo-dt*.2)
            if watching:
                self.recorder.write('land',self.time,unit=mark.id,
                                    name=mark.name,side=mark.side,
                                    men=round(toll,3),
                                    before=round(mark.strength,1),
                                    at=[round(mark.x,2),round(mark.y,2)],
                                    cover=round(self.holding_value(mark,[]),3),
                                    against=[s.id],weapon='naval gunfire',
                                    order=mark.order)
            self.hurt_division(mark,toll)
            if self.time-getattr(mark,'_shelled_at',-1e9)>=60:
                mark._shelled_at=self.time
                self.chronicle.record(self.time,'shore_bombardment',
                                      unit=mark.id,name=mark.name,
                                      side=mark.side,ship=s.id,
                                      vessel=s.name,
                                      strength=round(mark.strength,1))
                if self.mine(mark.side):
                    self.note(f'{mark.name} is under naval gunfire from seaward.')
            if not mark.alive or (mark.strength<mark.max_strength*self.BREAKING
                                  and mark.order!='Retreat'):
                broken.append(mark)
        for u in broken:
            if not u.alive:
                self.record_loss(u,'shelled off the beach')
            elif u.order!='Retreat':
                self.break_regiment(u,())
        self.infantry=[u for u in self.infantry if u.alive]

    def field_combat(self,dt):
        """Regiments in contact fight, and the fight settles itself."""
        ashore=[u for u in self.infantry if u.alive and not u.embarked]
        if len(ashore)<2:return
        touching={}
        for n,a in enumerate(ashore):
            for b in ashore[n+1:]:
                if not self.at_war(a.side,b.side):continue
                if math.dist([a.x,a.y],[b.x,b.y])>self.CONTACT:continue
                touching.setdefault(a.id,[]).append(b)
                touching.setdefault(b.id,[]).append(a)
        hurt={}
        for u in ashore:
            foes=touching.get(u.id)
            if not foes:continue
            against=sum(e.strength*self.delivery(e) for e in foes)/1000.0
            hurt[u.id]=self.EXCHANGE*against*dt/self.holding_value(u,foes)
        for gun in ashore:
            if gun.kind!='Artillery':continue
            marks=[e for e in ashore if self.at_war(gun.side,e.side)
                   and math.dist([gun.x,gun.y],[e.x,e.y])<=self.GUN_REACH]
            if not marks:continue
            mark=min(marks,key=lambda e:math.dist([gun.x,gun.y],[e.x,e.y]))
            shells=self.SHELLING*(gun.strength/1000.0)*dt
            shells/=max(.3,self.board.landform.cover_at(int(mark.x),int(mark.y)))
            hurt[mark.id]=hurt.get(mark.id,0.0)+shells
            touching.setdefault(mark.id,[]).append(gun)
            if self.recorder is not None:
                self.recorder.event(self,'shelled',by=gun.id,at=mark.id,
                                    men=round(shells,2),
                                    range=round(math.dist([gun.x,gun.y],
                                                          [mark.x,mark.y]),2))
        if not hurt:return
        watching=self.recorder is not None and self.recorder.on('damage')
        for u in ashore:
            if u.id not in hurt:continue
            foes=touching[u.id]
            self.commit(u,foes[0],'Land action')
            toll=min(u.strength,hurt[u.id])
            if watching:
                self.recorder.write('land',self.time,unit=u.id,name=u.name,
                                    side=u.side,men=round(toll,3),
                                    before=round(u.strength,1),
                                    at=[round(u.x,2),round(u.y,2)],
                                    cover=round(self.holding_value(u,foes),3),
                                    spread=round(self.spread_of(u,foes),1),
                                    against=[e.id for e in foes],
                                    order=u.order)
            self.hurt_division(u,toll)
        for u in list(self.infantry):
            if u.embarked or u.id not in hurt:continue
            if not u.alive:
                self.record_loss(u,'destroyed in action')
            elif (u.strength<u.max_strength*self.BREAKING
                  and u.order!='Retreat'):
                self.break_regiment(u,touching.get(u.id,()))
        self.infantry=[u for u in self.infantry if u.alive]

    def break_regiment(self,u,foes):
        """A regiment that has had enough gives way."""
        home=min((i for i in self.islands if i.side==u.side),
                 key=lambda i:math.dist([u.x,u.y],[i.x,i.y]),default=None)
        goal=None
        if home is not None and math.dist([u.x,u.y],[home.x,home.y])<self.ROUT_REACH*3:
            goal=[home.x,home.y]
        if goal is None and foes:
            # Nowhere of ours to run to: get away from them instead.
            cx=sum(e.x for e in foes)/len(foes);cy=sum(e.y for e in foes)/len(foes)
            angle=math.atan2(u.y-cy,u.x-cx)
            away=self.dry_ground([u.x+math.cos(angle)*self.ROUT_REACH,
                                  u.y+math.sin(angle)*self.ROUT_REACH])
            goal=away
        u.order='Retreat';u.target=None;u.route=[];u.nav_goal=None
        u.destination=list(goal) if goal else None
        self.chronicle.record(self.time,'regiment_broken',unit=u.id,name=u.name,
                              side=u.side,strength=round(u.strength,1),
                              position=[round(u.x,2),round(u.y,2)])
        if self.recorder is not None:
            self.recorder.event(self,'regiment_broken',unit=u.id,name=u.name,
                                side=u.side,strength=round(u.strength,1))
        if self.mine(u.side):
            self.note(f'{u.name} has given way and is falling back.')

    # -- digging in --------------------------------------------------------

    def lay_fortification(self,side,path):
        """Mark out a line for the troops to dig."""
        points=[list(p) for p in path if self.dry_ground(p)]
        points=[self.dry_ground(p) for p in points]
        points=[p for p in points if p is not None]
        if len(points)<2:return None,'A line wants two points on dry land.'
        run=sum(math.dist(a,b) for a,b in zip(points,points[1:]))
        if run<1.0:return None,'That is too short to be worth digging.'
        lf=self.board.landform
        work=Fortification(self.ident(),side,
                           lf.island_at(int(points[0][0]),int(points[0][1])),
                           path=points,length=run)
        self.fortifications.append(work)
        self.chronicle.record(self.time,'line_marked',line=work.id,side=side,
                              length=round(run,1),points=len(points))
        if self.mine(side):
            self.note(f'{run:.0f} miles of line marked out. '
                      'Order troops to Fortify it.')
        return work,f'{run:.0f} miles of line marked out.'

    def fortification(self,ident):
        return next((f for f in self.fortifications if f.id==ident),None)

    def near_line(self,point,work,reach=None):
        """How far a point is from a line, and whether it is within reach."""
        from snapping import project
        reach=FORT_REACH if reach is None else reach
        best=1e18
        for a,b in zip(work.path,work.path[1:]):
            best=min(best,project(point,a,b)[0])
        return best,best<=reach

    def dig_in(self,u,dt):
        """A body working on a line, and what it is worth to dig there."""
        work=self.fortification(u.target)
        if work is None or work.side!=u.side or u.kind not in DIGGERS:
            u.order='Hold';u.target=None;return
        gap,close=self.near_line([u.x,u.y],work,reach=FORT_REACH*1.5)
        if not close:return
        if work.finished:
            u.order='Hold'
            return
        work.progress=min(100.0,work.progress
                          +100.0*DIGGING*dt*(u.strength/1000.0)/max(1.0,work.length))
        if work.finished:
            work.finished_at=self.time
            u.order='Hold'
            self.chronicle.record(self.time,'line_finished',line=work.id,
                                  side=work.side,length=round(work.length,1))
            if self.mine(work.side):
                self.note(f'The line is finished: {work.length:.0f} miles of it.')

    def lines_against(self,side):
        """Finished enemy lines, which are the ones that cost you."""
        return [f for f in self.fortifications
                if f.finished and f.side!=side]

    def crossing(self,side,a,b):
        """The enemy line this step crosses, if any."""
        from snapping import segment_crossing
        for work in self.lines_against(side):
            for c,d in zip(work.path,work.path[1:]):
                if segment_crossing(a,b,c,d) is not None:
                    return work
        return None

    def behind_a_line(self,u):
        """A finished line of our own, close enough to be holding it."""
        for work in self.fortifications:
            if not work.finished or work.side!=u.side:continue
            if self.near_line([u.x,u.y],work)[1]:return work
        return None

    # How near a regiment has to be to invest a place.
    SIEGE_REACH = 2.5

    def press_siege(self,u,dt):
        """A regiment standing on a hostile settlement reduces it."""
        place=self.entity(u.target)
        if not isinstance(place,Island) or place.side==u.side:
            u.order='Hold';u.target=None;return
        if math.dist([u.x,u.y],[place.x,place.y])>self.SIEGE_REACH:return
        if self.truce(u.side,place.side):
            u.order='Hold';u.target=None;return
        self.provoke(u.side,place.side,f'{place.name} is under siege.')
        if place.side!=UNCLAIMED and place.garrison>0:
            self.commit(u,place,'Land action')
        resistance=(place.garrison+place.battery*.4)/180
        self.hurt_division(u,resistance*.09*dt)
        if not u.alive:
            self.record_loss(u,f'destroyed before {place.name}')
            return
        place.garrison=max(0.0,place.garrison-u.strength*.00035*dt)
        if place.capture_side!=u.side:
            place.capture=0.0;place.capture_side=u.side
        place.capture_at=self.time
        if place.garrison>.5:
            return          # the defenders are still in possession
        rate=max(.004,(u.strength/900.0)/(1+resistance*3)/9)
        place.capture=min(100,place.capture+rate*dt)
        if place.capture>=100:
            self.take_settlement(place,u.side,u,garrison=min(40,u.strength*.05))
            u.order='Hold';u.target=None


    def group_speed(self,s):
        f=self.formation_for(s.id)
        own=self.ship_speed(s)
        if (not f or f.kind!='Task force' or s.order not in ('Move','Land marines')
                or s.attack_run in ('out','regroup')):return own
        units=[u for u in self.members(f) if u.order==s.order
               and distance(s,u)<=12 and u.attack_run not in ('out','regroup')
               and (u is s or (s.target is not None and u.target==s.target)
                    or (s.destination is not None and u.destination is not None
                        and math.dist(s.destination,u.destination)<=12)
                    or (s.destination is None and u.destination is None))]
        return min([own]+[self.ship_speed(u) for u in units])

    def plan_ai(self):
        self.operational_ai()
        self.run_chancellery()

    # ------------------------------------------------------------ recording

    def start_recording(self, path=None, channels=telemetry.DEFAULT,
                        interval=.25, limit=4_000_000, note=''):
        """Arm the flight recorder."""
        self.stop_recording()
        rec = self.recorder = telemetry.Recorder(path, channels, interval,
                                                 limit, note)
        if rec.on('event'):
            self.chronicle.mirror = lambda t, e, p: rec.write('event', t, what=e, **p)
        rec.event(self, 'recording_opened', at=self.time,
                  ships=len(self.ships), nations=dict(self.nations),
                  seed=getattr(self, 'seed', None))
        self.snapshot_order_of_battle()
        return rec

    def snapshot_order_of_battle(self):
        """Who was where when the recording opened."""
        rec = self.recorder
        if rec is None:
            return
        for s in self.ships:
            if not s.alive:
                continue
            rec.write('ship', self.time, ship=s.id, name=s.name, kind=s.kind,
                      side=s.side, group=s.group, convoy=bool(s.convoy),
                      hp=round(s.hp, 2), max_hp=s.max_hp,
                      speed=round(s.speed, 2), salvo=round(s.salvo, 2),
                      gun_range=round(s.gun_range, 2), torpedoes=s.torpedoes,
                      x=round(s.x, 3), y=round(s.y, 3))
        for i in self.islands:
            rec.write('base', self.time, base=i.id, name=i.name, side=i.side,
                      capital=bool(i.capital), level=i.level, battery=round(i.battery, 2),
                      garrison=round(i.garrison, 2), x=round(i.x, 3), y=round(i.y, 3))

    def stop_recording(self):
        if self.recorder is not None:
            self.recorder.event(self, 'recording_closed', at=self.time)
            self.recorder.close()
        self.chronicle.mirror = None
        done, self.recorder = self.recorder, None
        return done

    def save(self, path):
        data={k:getattr(self,k) for k in ('time','next_id','log','winner','ai_timer','contacts','nations','money','build_queue','losses','ai_purchase_at')}
        for k in ('ships','planes','islands','torpedoes','infantry',
                  'fortifications'): data[k]=[asdict(v) for v in getattr(self,k)]
        data['random_state']=self.rng.getstate()
        data['version']=10
        data['diplomacy']=self.diplomacy_data()
        data['chancellery']=self.chancellery_data()
        data['enemy_memory']=self.enemy_memory
        data['officers']=[asdict(o) for o in self.officers]
        data['name_pool']=self.name_pool
        data['naval_honours']=self.naval_honours
        data['reconstitute_at']=self.reconstitute_at
        data['procurement_plan']=self.procurement_plan
        data['port_intel']=self.port_intel
        data['reported']=self.reported
        data['stock']=self.stock
        data['tuning']=self.tuning
        data['promotion_at']=self.promotion_at
        data['fleet_names']={side:sorted(v) for side,v in self.fleet_names.items()}
        data['logistics_at']=self.logistics_at
        data['chronicle']=self.chronicle.data()
        data['pacing']={'tension':self._tension,'tension_at':self._tension_at,
                        'detect_at':self._detect_at}
        data['rumours']={'reports':self.rumours,'next':self.rumour_at,'notice':self.rumour_notice}
        data['journal']=self.journal
        data['convoy_at']=self.convoy_at
        data['merchants']={'pool':self.merchant_pool,'yard':self.merchant_yard}
        data['board']=self.board.data()
        data['formations']=[asdict(f) for f in self.formations]
        data['battles']=[asdict(b) for b in self.battles]
        data['campaigns']=[asdict(c) for c in self.campaigns]
        data['staff_at']=self.staff_at
        for k in ('battle_serial','difficulty','operation_timer'):data[k]=getattr(self,k)
        with open(path,'w',encoding='utf8') as f: json.dump(data,f,indent=2)

    @classmethod
    def load(cls,path):
        with open(path,encoding='utf8') as f:data=json.load(f)
        if data.get('version') not in (1,2,3,4,5,6,7,8,9,10):raise ValueError('Unsupported save version')
        w=cls()
        for k in ('time','next_id','log','winner','ai_timer'):setattr(w,k,data[k])
        # Older saves carry fields this version has dropped, such as fuel.
        def build(typ,record):
            allowed={f.name for f in fields(typ)}
            return typ(**{k:v for k,v in record.items() if k in allowed})
        for k,typ in [('ships',Ship),('planes',Plane),('islands',Island),('torpedoes',Torpedo)]:
            setattr(w,k,[build(typ,v) for v in data[k]])
        w.infantry=[]
        for v in data.get('infantry',[]):
            if 'regiments' not in v:
                men=float(v.get('strength',0.0))
                v=dict(v,regiments=[{'name':v.get('name','Regiment'),
                                     'men':men,'max':max(men,1.0)}])
            w.infantry.append(build(Division,v))
        # Entrenchments arrived at version 9.
        w.fortifications=[build(Fortification,v)
                          for v in data.get('fortifications',[])]
        if data.get('version',1)<8:
            for ship in w.ships:
                if ship.kind!='AP' or ship.convoy or not ship.alive:continue
                ship.hold=[]
                for _ in range(LIFT['AP']):
                    w.add_infantry(ship.side,ship.x,ship.y,aboard=ship)
        for ship in w.ships:
            if ship.order=='Engage' and ship.destination is not None and ship.station is None:
                ship.station=list(ship.destination)
            if ship.kind in ('CV','AV','PT'):
                ship.kind={'CV':'BB','AV':'CL','PT':'DD'}[ship.kind]
                ship.hp=min(ship.hp,ship.max_hp);ship.torpedoes=min(ship.torpedoes,ship.spec[5])
        w.planes=[]
        w._entity_count=-1
        if data.get('version')>=2:
            for k in ('nations','money','build_queue','losses','ai_purchase_at'):setattr(w,k,data[k])
            w.recorded_losses={entry['id'] for entry in w.losses}
        else:
            w.note('Legacy save loaded: original map and names retained. Start a new campaign for balanced territory.')
        if not w.load_diplomacy(data.get('diplomacy')):
            w.found_belligerents()
        w.load_chancellery(data.get('chancellery'))
        if data.get('version')>=3:
            w.board=Board(data=data['board'])
            w.formations=[Formation(**v) for v in data['formations']]
            w.battles=[Battle(**v) for v in data['battles']]
            w.campaigns=[Campaign(**v) for v in data.get('campaigns',())]
            w.staff_at={**w.staff_at,**(data.get('staff_at') or {})}
            for k in ('battle_serial','difficulty','operation_timer'):setattr(w,k,data[k])
        else:
            w.board=Board(data={'seed':0,'land':[],'regions':[],'features':[]})
            w.formations=[];w.battles=[];w.create_default_formations()
            w.difficulty={}
            w.note('Legacy campaign retained. New campaign required for Far Reaches terrain and the sector\'s powers.')
        w.formations=[f for f in w.formations if f.kind=='Task force']
        ship_ids={s.id for s in w.ships}
        for f in w.formations:f.members=[uid for uid in f.members if uid in ship_ids]
        for q in w.build_queue[:]:
            if q['item'] not in CATALOG:
                w.money[q['side']]+=q['cost'];w.build_queue.remove(q)
        if data.get('version',1)<7:w.reschedule_builds(legacy=True)
        w.enemy_memory={side:{int(k):v for k,v in entries.items()}
                        for side,entries in data.get('enemy_memory',{'Blue':{},'Red':{}}).items()}
        w.chronicle=Chronicle.from_data(data.get('chronicle'))
        w.journal=data.get('journal',[])
        whispers=data.get('rumours') or {}
        w.rumours=whispers.get('reports',[])
        w.rumour_at=whispers.get('next',w.time+900)
        w.rumour_notice=whispers.get('notice')
        pacing=data.get('pacing') or {}
        w._tension=pacing.get('tension',999.0)
        w._tension_at=pacing.get('tension_at',-1.0)
        w._detect_at=pacing.get('detect_at',-1.0)
        w.convoy_at=data.get('convoy_at') or w.by_side(w.time+180,45.0)
        w.logistics_at=data.get('logistics_at') or w.by_side(w.time+60,30.0)
        merchants=data.get('merchants') or {}
        w.merchant_pool={side:int(merchants.get('pool',{}).get(side,w.merchant_cap(side)))
                         for side in w.powers}
        w.merchant_yard={side:float(merchants.get('yard',{}).get(side,0.0))
                         for side in w.powers}
        w.fleet_names={side:set(v) for side,v in (data.get('fleet_names') or {}).items()}
        for side in w.powers:w.fleet_names.setdefault(side,set())
        for f in w.formations:w.fleet_names.setdefault(f.side,set()).add(f.name)
        w.officers=[build(Officer,v) for v in data.get('officers',[])]
        w.name_pool=data.get('name_pool') or {}
        w.naval_honours=data.get('naval_honours',[])
        w.reconstitute_at=data.get('reconstitute_at',{'Blue':0.0,'Red':0.0})
        w.procurement_plan=data.get('procurement_plan',{})
        w.port_intel={side:{int(k):v for k,v in data.get('port_intel',{}).get(side,{}).items()} for side in w.powers}
        w.reported={int(k):v for k,v in (data.get('reported') or {}).items()}
        saved=data.get('stock') or {}
        w.stock={side:dict(STARTING_STOCK,**saved.get(side,{})) for side in w.powers}
        w.tuning={**w.tuning,**(data.get('tuning') or {})}
        # Whatever the save was written by, never re-issue a name already worn.
        taken={o.surname for o in w.officers}
        for key,pool in w.name_pool.items():
            w.name_pool[key]=[n for n in pool if n not in taken]
        w.promotion_at=data.get('promotion_at',w.time+1440)
        if not w.officers:
            for side in w.staff_order():w.fill_vacancies(side)
            for f in w.formations:
                if f.kind=='Task force' and w.members(f):
                    w.assign_admiral(f,w.raise_officer(f.side,'Rear Admiral'))
        for o in w.officers:
            if o.formation is None:continue
            if any(e['to'] is None and e.get('kind')=='Flag' for e in o.commands):continue
            f=next((v for v in w.formations if v.id==o.formation),None)
            if f is None:continue
            for e in o.commands:
                if e['to'] is None:e['to']=w.time
            hoisted=next((h['time'] for h in reversed(o.history)
                          if 'flag' in h['text'].lower() and 'Hoisted' in h['text']),w.time)
            o.commands.append({'ship':o.ship,'name':f.name,'kind':'Flag',
                               'force':f.id,'from':hoisted,'to':None})
        w.contacts={side:{int(k):v for k,v in entries.items()} for side,entries in data['contacts'].items()}
        def tuples(v):return tuple(tuples(x) for x in v) if isinstance(v,list) else v
        w.rng.setstate(tuples(data['random_state']))
        w.assign_deposits(grade=False)
        w.roster_changed()
        w.detect()
        return w

