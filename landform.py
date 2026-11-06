"""The shape of the land: height, rainfall, biomes, rivers, provinces, roads.

Everything here is derived, in order, from the coastlines the board already
has. Nothing is scattered at random:

  height    rises away from the coast and along a spine of ridges down each
            island's long axis, so mountains sit inland where mountains sit.
  rainfall  falls with height and rises near water, and an island's lee side
            is drier than its weather side, which is what puts savanna in the
            rain shadow and jungle on the windward slope.
  biome     follows from the two together — mangrove on the wet flats, jungle
            on the warm lowlands, teak forest and highland above it, bare rock
            on the tops.
  rivers    are computed, not drawn: water runs downhill from every cell, the
            flow is accumulated, and wherever enough of it gathers there is a
            watercourse. Big rivers are where many slopes meet, so they come
            out in the valleys on their own, and the small ones come free.
  provinces partition the land the same way the sea areas partition the water,
            each named for its ground and holding whatever is under it.
  roads     join the settlements over the cheapest ground, and where a road
            must cross a river there is a bridge.

The whole thing is deterministic from the map seed, so it is rebuilt on load
rather than stored: the chart is the same chart in every campaign.
"""
import heapq
import math
import random
from array import array

WIDTH, HEIGHT = 960, 640
PROVINCE_CELL = 5          # nautical miles to a province cell
SEA = 0

# Biomes, in the order their codes are stored.
BIOMES = ('Sea', 'Mangrove', 'Marsh', 'Jungle', 'Forest', 'Plains',
          'Savanna', 'Highland', 'Mountain', 'Peak')
(B_SEA, B_MANGROVE, B_MARSH, B_JUNGLE, B_FOREST, B_PLAINS,
 B_SAVANNA, B_HIGHLAND, B_MOUNTAIN, B_PEAK) = range(10)

# What it costs a column of troops to cross a mile of it, as a multiple of
# open going. Roads are laid later and cut straight through this.
GOING = {B_MANGROVE: 4.0, B_MARSH: 3.2, B_JUNGLE: 2.6, B_FOREST: 1.9,
         B_PLAINS: 1.0, B_SAVANNA: 1.1, B_HIGHLAND: 2.2,
         B_MOUNTAIN: 3.6, B_PEAK: 6.0, B_SEA: 99.0}
# What the ground is worth to the man standing on it when somebody is
# shooting at him. Deliberately not the same table as GOING: the two
# usually agree — broken country is slow to cross and good to hold — but
# not always. A marsh is miserable to walk through and no use at all to
# defend, because there is nothing to get behind and nowhere to move to,
# while a road is quick and offers nothing. Cover divides the losses a
# regiment takes, so 2.0 means she dies half as fast as she would in the
# open.
COVER = {B_MANGROVE: 1.15, B_MARSH: .85, B_JUNGLE: 1.7, B_FOREST: 1.5,
         B_PLAINS: 1.0, B_SAVANNA: 1.05, B_HIGHLAND: 1.6,
         B_MOUNTAIN: 2.0, B_PEAK: 2.1, B_SEA: 1.0}

# What the ground does to armour's fire. Not a defensive value like
# COVER — this is what a tank can bring to bear from where it is
# standing. Open country is what armour is for; in jungle, marsh and
# mountain it is a slow vehicle that cannot see, and worth less than the
# infantry it displaced.
ARMOUR_GROUND = {B_PLAINS: 1.9, B_SAVANNA: 1.8, B_FOREST: .85,
                 B_HIGHLAND: .8, B_JUNGLE: .45, B_MARSH: .4,
                 B_MANGROVE: .4, B_MOUNTAIN: .45, B_PEAK: .35,
                 B_SEA: 1.0}

# A made road, whatever it is laid across. Half the cost of open country
# and a third of the forest the sector is mostly covered in, which is what
# makes a road worth holding: only 4.6% of this land is plains.
ROAD_GOING = .5
# A watercourse away from a bridge. The river index is dilated three cells
# wide, so an unbridged crossing costs about twenty-four cost-miles — a
# thing to do in extremity, never casually.
RIVER_GOING = 8.0
# How near a bridge a cell has to be to cross dry-shod.
BRIDGE_REACH = 1.5
# How much the slope between two cells adds. Climbing is what makes a
# mountain expensive over and above the ground being rough.
CLIMB_WEIGHT = 5.0
# Above this height a column takes harm simply for being up there.
PUNISHING = B_PEAK

# District names for the ground itself. One root names one district group
# and is never used anywhere else on the map, so there have to be more of
# these than there are groups — otherwise half the uplands end up as
# 'Marsden 23'. Uplands take mountain names, the lowlands river names and
# the coast island and shoal names, which is where such names come from.
UPLAND_NAMES = ('Barisan Meratus Schwaner Iran Kapuas Muller Latimojong Mekongga '
                'Quarles Tineba Verbeek Tokala Balease Gandangdewata Rantemario '
                'Bulusaraung Lompobattang Sanggabuana Kelam Niut Poteng Raya '
                'Sambung Tilung Ulumasuai Wawo Yapen Bawakaraeng Tambora Rinjani '
                'Agung Batur Semeru Merbabu Lawu Wilis Arjuno Raung Ijen '
                'Dempo Kerinci Leuser Sibayak Sinabung Talang Marapi Singgalang '
                'Tandikat Masurai Sumbing Sundoro Slamet Ciremai Galunggung '
                'Papandayan Halimun Argopuro Baluran Klabat Soputan Lokon Mahawu '
                'Ambang Ranakah Inerie Ebulobo Kelimutu Lewotobi Iliboleng').split()
LOWLAND_NAMES = ('Kampar Rokan Siak Musi Batanghari Indragiri Kahayan Barito Katingan '
                 'Mentaya Pembuang Seruyan Mahakam Kayan Sesayap Sembakung Rajang '
                 'Baram Limbang Padas Kinabatangan Segama Labuk Sugut Paitan Tempasuk '
                 'Bengawan Brantas Serayu Citanduy Cimanuk Progo Opak Lukulo Bodri '
                 'Tuntang Juana Lasem Madiun Konto Welang '
                 'Tulangbawang Komering Ogan Lematang Enim Rawas Batanghan Singkil '
                 'Simpang Tamiang Peusangan Krueng Wampu Belawan Deli Serdang '
                 'Bilah Panai Barumun Sibolga Angkola Batangtoru Rokanhilir '
                 'Mandau Kampung Terusan Jelai Arut Lamandau Belantikan').split()
COAST_NAMES = ('Bonerate Takabonerate Kalaotoa Madu Kalao Bahuluang Pasitallu Jampea '
               'Tanahjampea Komodo Padar Rinca Motang Gililawa Sebayur Kanawa Bidadari '
               'Seraya Longos Boleng Sangeang Satonda Moyo Medang Panjang Kramat Bedil '
               'Temudong Gili Nanggu Sudak Kedis Layar Asahan Pandan Sepatang '
               'Lembata Pantar Adonara Solor Ndao Semau Raijua Dana Lirang '
               'Peleng Labobo Bangkurung Togian Una Walea Batudaka Masalembu '
               'Kabaena Wowoni Runduma Binongko Tomia Kaledupa Hoga Tolandono').split()

# The terrain word a district may take, when it takes one at all.
#
# Only words that are true of the ground. 'Rokan Tangle' and 'Deep of
# Pembuang' were neither names nor descriptions; a range is called a range
# and a marsh a marsh, and most districts are called nothing but their own
# name. Delta, Foothills and Valley are not in here: those depend on a river
# mouth or on standing below mountains, so they are only given out where
# that is actually the case.
# Relative settlement history, island by island. These former density
# figures are now weights in the ten-million-person census, not quotas.
#
# Area alone does not decide how many people live somewhere. Two islands of
# the same size differ by an order of magnitude depending on how long they
# have been settled, how much of them will take a plough and whether
# anybody ever had a reason to come. So this is a judgement about each
# island's settlement history rather than a calculation:
#
#   Calayan is the old intensively cultivated heart of the archipelago —
#   volcanic soil, terraced for centuries, far and away the densest ground
#   in the sector, though too small to be the most populous.
#   Natuna and Siargao are the two great islands and carry the most people
#   between them, but at moderate densities: both have big remote
#   interiors that nobody has ever farmed.
#   Negros and Belitung are the colonial capitals, developed around their
#   harbours and well settled for their size.
#   Wakatobi and Tongatapu are long-settled but unremarkable.
#   The rest fall away to the outer islets, which are fishing stations.
#
# Keyed by island name because the map is fixed and these are decisions
# about particular islands; anything not listed is outlying country.
ISLAND_DENSITY = {
    'Calayan': 386,        # terraced, volcanic, worked for centuries
    'Natuna': 191,         # the great island: populous, not crowded
    'Siargao': 179,        # likewise, and emptier in the middle
    'Negros': 167,         # a colonial capital and its hinterland
    'Belitung': 163,       # the other capital, smaller and tighter
    'Wakatobi': 140,       # long settled, nothing remarkable
    'Tongatapu': 104,
    'Camiguin': 86,
    'Sumbawa': 80,
    'Malaita': 67,         # remote, forested, thinly held
    'Karimun': 58,
}
OUTLYING_DENSITY = 32      # the islets: a village and a boat or two

# What a district is like to be in, and what that means to anybody who has
# to cross it. Written as fact and consequence rather than scenery, because
# once there are troops on the map these are movement notes as much as
# flavour, and they should not need rewriting then.
#
# How closely the ground is lived on, by people to the square mile.
SETTLED_WORDS = (
    (40, ('all but empty', 'empty but for a few families',
          'with hardly anybody on it', 'left to itself')),
    (120, ('thinly settled', 'settled here and there',
           'a scattering of people and not much else', 'sparsely worked')),
    (300, ('worked in patches', 'settled where the ground allows',
           'cleared in places and left in others', 'worked where it is worth working')),
    (1e9, ('closely worked', 'settled end to end',
           'worked for every acre of it', 'as closely held as country gets here')),
)
# How the first line opens, so the chart is not two hundred sentences of
# the same shape.
OPENINGS = (
    '{area:,} square miles of {ground}, {settled}.',
    '{Ground}, {area:,} square miles of it, {settled}.',
    '{Ground} the whole way across — {area:,} square miles, {settled}.',
    '{area:,} square miles, {ground} for most of it, {settled}.',
)
WATER_NOTES = {
    'mouth': ('A boat can get a few miles up the river on a good tide.',
              'The river comes out over a bar that shifts after every wet season.',
              'Prahus lie up inside the river mouth out of the swell.',
              'The mouth silts badly, and the channel is wherever it was last marked.'),
    'river': ('The river is the road here for most of the year.',
              'Fresh water the year round, which is why anybody is here at all.',
              'Every track in the district ends up at the ford.',
              'The river runs hard in the wet and the crossings go with it.'),
    'beach': ('Open beach the length of it — a boat can land almost anywhere.',
              'Shelving sand, with a surf that gets up by the afternoon.',
              'Reef offshore, and only two gaps in it worth taking a boat through.',
              'The whole shore is landable, which cuts both ways.'),
    'inland': ('No coast of its own; everything comes in overland.',
               'Landlocked, and the only ways in are the tracks over the ridge.',
               'Four days from salt water by the usual route.'),
}
# None of these repeats the words the opening line already used for the
# ground, or the description reads as the same thing said twice.
GOING_NOTES = {
    B_MANGROVE: ('Creeks shift with every season and no two charts agree on them.',
                 'Nothing crosses it on foot: it is boats or it is nothing.',
                 'No firm ground anywhere to stand a gun on.',
                 'The tide takes four hours to come in and covers everything when it does.',
                 'Sandflies at dusk, and a stink off the flats at low water.',
                 'A landing craft can get in; nothing with wheels can get out.'),
    B_MARSH: ('Shallow enough to wade and deep enough to drown in.',
              'Hard going dry and impossible in the wet.',
              'The paths through are known or they are not found.',
              'Duckboard where anybody has bothered, and nothing where they have not.',
              'Mosquitoes enough to take a battalion off its feet in a fortnight.',
              'The water moves, which means the fords move with it.'),
    B_JUNGLE: ('The tracks are cut by hand and close over in a season.',
               'Fifty yards of visibility, and less where the bamboo is.',
               'A column makes four miles a day through it and arrives worn out.',
               'Leeches, fever, and no clear line of sight anywhere.',
               'Everything rots: leather in a week, webbing in a month.',
               'You hear a man before you see him, and not from far.',
               'Canopy right over, so an aircraft sees nothing at all.'),
    B_FOREST: ('Well spaced, dry underfoot, and a cart can get through.',
               'Shade the whole way, which is worth more than it sounds.',
               'Good cover and good going, a rare pairing in this sector.',
               'Logging tracks run through it, graded and still sound.',
               'Open enough to form up in and closed enough to hide in.',
               'The undergrowth is thin, so the ground is quiet to move over.'),
    B_PLAINS: ('Good going for anything on wheels, and no cover at all.',
               'You can see a column coming for an hour before it arrives.',
               'Paddy bund and ditch, which is harder on vehicles than it looks.',
               'Dry season it is a parade ground; wet season it is a lake.',
               'Every village sits on the one road, which is the only road.',
               'Nowhere to put a gun that cannot be seen from three miles off.'),
    B_SAVANNA: ('Burnt off every year before the rains, and black for a month after.',
                'Open, waterless and hot by nine in the morning.',
                'Thorn in the gullies and nothing taller anywhere else.',
                'Hard ground, good for wheels and cruel on feet.',
                'Water only at the wells, and the wells are all known.',
                'Dust hangs over anything that moves and gives it away.'),
    B_HIGHLAND: ('Cold at night, and the mist comes up the valley by four.',
                 'Open going, but everything on it is uphill.',
                 'The tracks are old and the bridges on them older.',
                 'Thin soil, short grass, and stone walls where anyone has farmed.',
                 'Clear air and long views, both ways.',
                 'A pony can go where a truck cannot, which is most of it.'),
    B_MOUNTAIN: ('Two passes cross it, and both of them close after rain.',
                 'What moves up here moves by porter or it does not move.',
                 'Ridge after ridge, and no two valleys connected.',
                 'A platoon can hold a track against a battalion.',
                 'Rockfall after every storm, and nobody clears it.',
                 'Nothing heavier than a mule has ever been over the top.'),
    B_PEAK: ('Cloud sits on it until the middle of the morning.',
             'Nothing grows up here and almost nobody comes.',
             'The wind does not stop, and there is no shelter from it.',
             'Scree that moves under you on every slope.',
             'Surveyed once, from a distance, and never properly since.',
             'You can see half the sector from the top on a clear day.'),
}
RESOURCE_NOTES = {
    'Oil': ('The derricks run day and night and the smell carries for miles.',
            'Tank farm by the jetty, and a pipeline nobody has repaired since 1938.'),
    'Iron': ('Ore comes down from the workings on a tramway built before the war.',
             'Open cut, worked in terraces, red dust over everything downwind.'),
    'Copper': ('Worked since the Dutch had it, and the spoil heaps show it.',
               'The smelter runs when there is coal for it and stands idle when there is not.'),
    'Coal': ('Poor coal, but near enough the water to be worth lifting.',
             'Adits into the hillside and a tipple over the beach.'),
    'Rubber': ('Tapping starts before light; the latex is in the smokehouse by noon.',
               'Estate rubber in long ruled rows, and a manager who has not been paid since March.'),
    'Rice': ('Terraces step the whole valley, and the harvest is the year\'s one certainty.',
             'Two crops where the water holds, one where it does not.'),
    'Wheat': ('Dry-farmed, thin, and taken off in a fortnight.',
              'Poor yields, but it keeps a garrison fed without a ship.'),
    'Copra': ('Copra dries on racks the length of the beach road.',
              'Coconut to the high-water mark, and smoke from the drying kilns all day.'),
    'Timber': ('Logs are floated down to the boom and rafted out from there.',
               'Sawn timber stacked at the landing, waiting on a ship that is late.'),
    'Spices': ('Nutmeg and clove, and the drying floors scent the whole village.',
               'Spice gardens behind stone walls, worked by the same families for generations.'),
    'Quinine': ('Cinchona bark, stripped and dried — worth more by weight than anything else here.',
                'Every army in the hemisphere wants what comes off these slopes.'),
    'Hemp': ('Abaca stripped by hand and hung in long hanks to dry.',
             'Cordage fibre, and the only cash the district sees.'),
    'Pearl shell': ('The pearling boats work the creeks on the springs and nobody else goes in.',
                    'Shell, not pearls, and the divers come up from the south for the season.'),
    'Sugar': ('Cane to the horizon, and the mill chimney smoking right through the season.',
              'A light railway runs the cane down to the crushing house.'),
    'Coffee': ('Coffee comes down by pony to the coast road.',
               'Grown above three thousand feet, and picked by hand over six weeks.'),
    'Tobacco': ('Leaf hangs in open-sided barns from one end of the district to the other.',
                'Graded and baled at the store, and sold before it is cut.'),
    'Sago': ('Sago palm, felled and washed for starch: a poor living but a sure one.',
             'The swamp feeds the district and will go on doing so whoever holds it.'),
    'Rattan': ('Rattan is cut in the hills and dragged out in bundles.',
               'Cane for furniture, gathered wild, and nobody plants any.'),
    'Camphor': ('Camphor wood, felled selectively and carried out on men\'s shoulders.',
                'The stills work in clearings and move on when the trees run out.'),
    'Gutta-percha': ('Gutta is tapped when the price is worth the walk.',
                     'Latex for cable insulation, which is why anyone still comes for it.'),
}
# One note for the district that dominates its island, so the places that
# matter read as though somebody wrote them.
FOREMOST_NOTES = (
    'The best country on the island, and everybody who has held it has known so.',
    'More people live here than anywhere else on the island.',
    'Whatever else changes hands, this is the ground that decides who holds the island.',
    'The island\'s one piece of country worth a campaign of its own.',
)

# Districts — the country one settlement administers — carry names of their
# own, and never the administrative centre's. A place and the country it is
# run from are two different things, and a chart that calls them the same
# thing is a chart that has given up.
#
# The archipelago has been administered by three successive hands and the
# names show it. An island keeps one tradition throughout, so its districts
# read as divisions of one country; different islands keep different ones,
# so a report says where in the sector it is from before it says anything
# else. Within a tradition every district has its own name.
#
#   Malay sultanate   Negeri Sialang, Negeri Pamanukan
#   Javan principality Kadipaten Sialang, Sialang Wetan
#   Dutch residency   Sialang Residency, Afdeeling Sialang
#   Iberian province  Partido de Sialang, Alcaldía de Sialang
#   Older native      Sialang Luak, the Sialang Marches
#
# The name pool is its own: nothing here is a province root, a settlement
# name or an island, so 'Negeri Sialang' is never confused with the town of
# Sialang, because there is no town of Sialang.
DISTRICT_ROOTS = {
    # Names from the old sultanates and the river country of the west.
    'malay': ('Sialang Pamanukan Semendo Belalau Sekampung Tanjungpura Mempawah '
              'Matan Pagaruyung Inderagiri Jambeh Palalawan Kuntu Kampai Rantau '
              'Mandailing Siantan Jemaja Serasan Subi Tambelan Bunguran Midai '
              'Soppeng Sidenreng Luwu Mandar Konawe Moronene Tidung Berau Paser '
              'Kutai Ngaju Melawi Sintang Sanggau Sekadau Kendawangan').split(),
    # The inland principalities, which kept their own words for a division.
    'javan': ('Mataram Pajang Demak Kediri Singhasari Jenggala Tumapel Wengker '
              'Daha Panjalu Kalinyamat Pakuan Galuh Sunda Talaga Sumedanglarang '
              'Cirebon Banten Karangasem Klungkung').split(),
    # The island country of the east and the uplands behind it.
    'island': ('Maguindanao Kalinga Ifugao Bontoc Tinguian Zambal Pampanga '
               'Pangasinan Camarines Albay Sorsogon Caraga Butuan Dapitan Lanao '
               'Tausug Yakan Iranun Maranao Subanen Bukidnon Higaonon Bagobo '
               'Mandaya Mansaka Tagakaulo Blaan Tboli Teduray Manobo Ilongot '
               'Gaddang Isneg Itawis Ivatan').split(),
}
# The shape a district's name takes, by the hand that last administered it,
# and the country its name is drawn from — the two go together, so an
# Iberian form never lands on a Malay root or the relationship stops
# reading as a relationship.
DISTRICT_FORMS = {
    'sultanate': ('Negeri {name}', 'Mukim {name}', 'Daerah {name}'),
    'principality': ('Kadipaten {name}', '{name} Wetan', '{name} Kulon'),
    'residency': ('{name} Residency', 'Afdeeling {name}', '{name} Onderafdeeling'),
    'province': ('Partido de {name}', 'Alcaldía de {name}', '{name} Comarca'),
    'native': ('{name} Luak', 'the {name} Marches', '{name} Reach'),
}
TRADITION_ROOTS = {'sultanate': 'malay', 'residency': 'malay',
                   'principality': 'javan', 'province': 'island',
                   'native': 'island'}
# Which tradition an island keeps. The two great islands and the two
# colonial capitals are set deliberately so that the places a campaign
# spends most of its time in read differently from one another; the rest
# are dealt round in a fixed order.
ISLAND_TRADITION = {
    'Natuna': 'sultanate',
    'Siargao': 'province',
    'Calayan': 'principality',
    'Belitung': 'residency',
    'Negros': 'province',
    'Wakatobi': 'native',
    'Tongatapu': 'sultanate',
}
TRADITION_ORDER = ('residency', 'sultanate', 'native', 'principality', 'province')

PROVINCE_STYLES = {
    B_PEAK:     ('Range', 'Massif', 'Heights', 'Peaks'),
    B_MOUNTAIN: ('Range', 'Massif', 'Heights', 'Ridge'),
    B_HIGHLAND: ('Highlands', 'Uplands', 'Plateau', 'Tableland'),
    B_MANGROVE: ('Mangroves', 'Flats', 'Lagoons', 'Shallows'),
    B_MARSH:    ('Marshes', 'Fens', 'Swamps', 'Wetlands'),
    B_JUNGLE:   ('Jungle', 'Wilds', 'Forest'),
    B_FOREST:   ('Forest', 'Woods', 'Timberlands'),
    B_SAVANNA:  ('Downs', 'Grasslands', 'Scrub'),
    B_PLAINS:   ('Plain', 'Lowlands', 'Meadows', 'Basin'),
}

# Natural features worth naming and drawing. The deposit a province holds is
# described by the ground it sits in, so oil comes out of a field on a coastal
# plain and copper out of a range in the hills.
DEPOSIT_FEATURE = {
    # Jungle belongs on this list. The fields this sector is modelled on —
    # Miri, Tarakan, Balikpapan — were cut out of coastal rainforest, not
    # drilled on open plains, and restricting oil to the flat left the whole
    # map with four possible outlets, of which one was on a home island.
    'Oil':     ('Oil Field', (B_PLAINS, B_SAVANNA, B_MARSH, B_MANGROVE, B_JUNGLE)),
    # Forest belongs here for the same reason jungle belongs on the oil line.
    # The ore this sector actually shipped was lateritic — Surigao, Larap —
    # weathered out of tropical hill forest, not quarried off alpine rock.
    # Only nine ported provinces in the whole sector are highland or above,
    # and iron, copper and coal were all competing for them, so iron could
    # not be widened at all without taking an outlet off one of the others.
    'Iron':    ('Iron Range', (B_HIGHLAND, B_MOUNTAIN, B_PEAK, B_FOREST)),
    'Coal':    ('Coal Measures', (B_HIGHLAND, B_FOREST, B_PLAINS)),
    'Rubber':  ('Rubber Estates', (B_JUNGLE, B_FOREST)),
    'Copper':  ('Copper Mines', (B_HIGHLAND, B_MOUNTAIN, B_PEAK)),
    'Rice':    ('Paddy Fields', (B_PLAINS, B_MARSH, B_JUNGLE)),
    'Wheat':   ('Wheat Country', (B_PLAINS, B_SAVANNA, B_FOREST, B_HIGHLAND)),
}
# The fewest separate harbours that may ship each of the materials a shipyard
# cannot work without, before the commercial fields get what is left. Iron and
# oil are in every hull's bill and in the largest quantities, so they have the
# widest floor: enough that losing one outlet hurts without ending the war, and
# enough that there is more than one direction worth expanding in. Rice and
# wheat are left out — they feed garrisons, and the map grows plenty.
# The order is the order they are filled in, so the scarcest goes first.
#
# These count contestable outlets only: a deposit on a side's own island is
# endowed below and does not pay towards the floor, or the two sides' home
# ground would be quietly subtracted from what there is to fight over.
#
# Iron carries 460 tons of the 1,017 in one of each hull — half again what
# oil does — so it is the one material whose outlet count should be the
# widest, not the narrowest. Copper reaches four only because moving iron
# onto forest releases a highland port it can take; narrow iron again and
# copper falls back to three.
SCARCE_OUTLETS = {'Iron': 7, 'Oil': 6, 'Coal': 4, 'Rubber': 5, 'Copper': 4}
# What a side's own island is guaranteed to work, whatever the deal gave it.
# Oil only: every province on both home islands is jungle or marsh, so an
# iron range on either would be a lie about the ground. Iron has to be taken
# from somebody, which is the point of it.
HOME_DEPOSITS = ('Oil',)
# Nothing on this list is driven below this many outlets to feed something
# higher up it. Rice and wheat are not scarce and are not listed above, so a
# paddy on a coastal plain is fair game for an oil field once there are three
# left feeding the garrisons.
OUTLET_FLOOR = 3
# Produce grows where it grows: cane and paddy on the flat, coffee and
# cinchona up in the cool, sago in the swamp, pearl on the shore.
PRODUCE_FEATURE = {
    'Copra': ('Coconut Groves', (B_PLAINS, B_MANGROVE, B_SAVANNA)),
    'Rice': ('Paddy Country', (B_PLAINS, B_MARSH)),
    'Timber': ('Timber Reserve', (B_FOREST, B_JUNGLE)),
    'Spices': ('Spice Gardens', (B_JUNGLE, B_FOREST, B_HIGHLAND)),
    'Quinine': ('Cinchona Plantations', (B_HIGHLAND, B_MOUNTAIN)),
    'Hemp': ('Hemp Estates', (B_PLAINS, B_FOREST, B_JUNGLE)),
    'Pearl shell': ('Pearl Beds', (B_MANGROVE, B_MARSH)),
    'Sugar': ('Cane Fields', (B_PLAINS, B_SAVANNA, B_JUNGLE)),
    'Coffee': ('Coffee Terraces', (B_HIGHLAND, B_MOUNTAIN)),
    'Tobacco': ('Tobacco Fields', (B_PLAINS, B_SAVANNA, B_FOREST)),
    'Sago': ('Sago Swamps', (B_MARSH, B_MANGROVE)),
    'Rattan': ('Rattan Forest', (B_JUNGLE, B_FOREST)),
    'Camphor': ('Camphor Forest', (B_FOREST, B_JUNGLE)),
    'Gutta-percha': ('Gutta Plantations', (B_JUNGLE,)),
}


def _blank(fill=0):
    return bytearray([fill])*(WIDTH*HEIGHT)


class Landform:
    """Height, rainfall, biome, rivers and provinces for one board."""

    def __init__(self, board, seed):
        self.board = board
        self.seed = seed
        self.rng = random.Random(seed ^ 0x1A4D)
        self.height = _blank()
        self.rain = _blank()
        self.biome = _blank()
        self.flow = array('i', [0])*(WIDTH*HEIGHT)
        self.rivers = []          # [{'path':[(x,y)..], 'flow':n, 'land':id}]
        self.river_cells = set()
        self.provinces = []
        self.roads = []
        self.features = []
        # Land movement. Built once the roads and bridges are known, and
        # rebuilt whenever the player draws over them.
        self.going = None
        self.road_cells = set()
        self.bridge_cells = set()        # named natural features, for the chart
        self.build()

    # -- helpers ---------------------------------------------------------

    def solid(self, x, y):
        return (x, y) in self.board._solid

    def build(self):
        land = self.board._solid
        if not land:
            return
        self.cells = sorted(land)
        self.owner = self._island_of_cell()
        self.shape_height()
        self.shape_rain()
        self.shape_biomes()
        self.carve_rivers()
        self.cut_provinces()

    def _island_of_cell(self):
        """Which landmass each land cell belongs to.

        Nearest island centre is not good enough on its own. The coastlines
        are drawn as overlapping blobs, so one physical island is often made
        of several of them, and a cell out on a long arm can easily be
        nearer the middle of the island across the strait. That had whole
        provinces — and the settlements that hold them — belonging to an
        island they were not standing on.

        So the nearest centre is only a first guess. The land is then broken
        into the pieces you could actually walk between, and every cell in a
        piece is given whichever island most of the piece guessed. A cell
        therefore always belongs to the island it is physically part of.
        """
        BUCKET = 32
        shelves = {}
        for land in self.board.land:
            x0, y0, x1, y1 = land['bounds']
            for gx in range(int(x0//BUCKET), int(x1//BUCKET)+1):
                for gy in range(int(y0//BUCKET), int(y1//BUCKET)+1):
                    shelves.setdefault((gx, gy), []).append(land)
        guess = {}
        for (x, y) in self.cells:
            near = shelves.get((x//BUCKET, y//BUCKET)) or self.board.land
            best, pick = 1e18, 0
            for land in near:
                d = (x-land['x'])**2+(y-land['y'])**2
                if d < best:
                    best, pick = d, land['id']
            guess[(x, y)] = pick
        solid = self.board._solid
        owner = {}
        seen = set()
        for start in self.cells:
            if start in seen:
                continue
            stack = [start]
            seen.add(start)
            piece = []
            votes = {}
            while stack:
                x, y = stack.pop()
                piece.append((x, y))
                who = guess[(x, y)]
                votes[who] = votes.get(who, 0)+1
                for n in ((x+1, y), (x-1, y), (x, y+1), (x, y-1)):
                    if n in solid and n not in seen:
                        seen.add(n)
                        stack.append(n)
            held = max(votes.items(), key=lambda kv: kv[1])[0]
            for cell in piece:
                owner[cell] = held
        return owner

    def island_at(self, x, y):
        """The landmass a point stands on, or None if it is in the water."""
        return self.owner.get((int(x), int(y)))

    def land_area(self, land_id):
        """Square miles of actual ground on an island.

        Not the area of a circle drawn round it. An island's `r` is the
        distance to its furthest headland, so a long thin one or a crescent
        measures several times the land it really has — Belitung's disc is
        97,000 square miles against 11,000 of ground. Anything sized off
        that number gives sprawling islands far too much and compact ones
        far too little.
        """
        if not hasattr(self, '_acres'):
            self._acres = {}
            for who in self.owner.values():
                self._acres[who] = self._acres.get(who, 0)+1
        return self._acres.get(land_id, 0)

    # -- height ----------------------------------------------------------

    def shape_height(self):
        """Distance from the sea, lifted along each island's ridge spine."""
        land = self.board._solid
        # Breadth-first from the coast inwards: how far inland each cell lies.
        inland = {}
        edge = []
        for (x, y) in self.cells:
            if ((x+1, y) not in land or (x-1, y) not in land
                    or (x, y+1) not in land or (x, y-1) not in land):
                inland[(x, y)] = 0
                edge.append((x, y))
        head = 0
        while head < len(edge):
            x, y = edge[head]; head += 1
            d = inland[(x, y)]+1
            for nx, ny in ((x+1, y), (x-1, y), (x, y+1), (x, y-1)):
                if (nx, ny) in land and (nx, ny) not in inland:
                    inland[(nx, ny)] = d
                    edge.append((nx, ny))
        self.inland = inland
        deepest = max(inland.values()) or 1

        ridges = self._orogeny()
        self.ridges = ridges

        # Bucket the ridge points so each cell is measured against the few
        # that could reach it. Testing all of them against every land cell
        # was sixty million distance calculations and most of the build time.
        REACH = 24
        buckets = {}
        for rx, ry, span, lift in ridges:
            buckets.setdefault((int(rx)//REACH, int(ry)//REACH), []).append((rx, ry, span, lift))
        near_cache = {}

        def around(gx, gy):
            got = near_cache.get((gx, gy))
            if got is None:
                got = []
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        got.extend(buckets.get((gx+dx, gy+dy), ()))
                near_cache[(gx, gy)] = got
            return got

        height = self.height
        for (x, y) in self.cells:
            # Rising away from the sea, on a curve so the coastal plain is flat.
            base = min(1.0, (inland[(x, y)]/max(16.0, deepest*.85))**.95)
            lift = 0.0
            for rx, ry, span, strength in around(x//REACH, y//REACH):
                dx = x-rx; dy = y-ry
                d2 = dx*dx+dy*dy
                if d2 < span*span:
                    # A gentle exponent keeps the inside of a massif high
                    # instead of spiking only where a seed happens to sit.
                    reach = strength*(1-math.sqrt(d2)/span)**.80
                    if reach > lift:
                        lift = reach
            value = .32*base+.92*lift
            height[y*WIDTH+x] = 255 if value >= 1 else int(value*255)

    def _orogeny(self):
        """Where the high ground is, and what shape it takes.

        Between the two things that looked wrong. A single file of summits
        reads as a fence; a round blob of them reads as a stain. Real
        uplands are a chain that wanders, and the chain is two peaks deep in
        one place and six in another, with a shoulder running off it here
        and there. So each core is a spine walked across the island, and the
        peaks are scattered either side of it to a width that swells and
        narrows along its length.

        Returns (x, y, span, lift) seeds; height takes the strongest of them.
        """
        rng = self.rng
        seeds = []
        for land_mass in self.board.land:
            r = land_mass['r']
            if r < 9:
                continue
            axis, centre = self._axis(land_mass['polygon'])
            cores = 1 if r < 24 else 2 if r < 55 else rng.randint(2, 3)
            for n in range(cores):
                slide = rng.uniform(-.42, .42) if cores > 1 else rng.uniform(-.18, .18)
                cx = centre[0]+math.cos(axis)*r*slide+rng.uniform(-r*.10, r*.10)
                cy = centre[1]+math.sin(axis)*r*slide+rng.uniform(-r*.10, r*.10)
                length = max(14.0, r*rng.uniform(.34, .62))
                lean = axis+rng.uniform(-.55, .55)
                spine = self._spine(cx, cy, lean, length, rng)
                self._dress_spine(seeds, spine, r, rng, rng.uniform(.88, 1.10))
                # A shoulder or two running off the main chain, lower and
                # shorter, which is what stops it reading as one wall.
                for _ in range(rng.randint(0, 2)):
                    k = rng.randrange(len(spine))
                    px, py, head = spine[k]
                    side = rng.choice((-1, 1))
                    off = self._spine(px, py, head+side*rng.uniform(1.0, 1.7),
                                      length*rng.uniform(.25, .45), rng)
                    self._dress_spine(seeds, off, r*.6, rng, rng.uniform(.62, .84))
        return [(x, y, span, lift) for (x, y, span, lift) in seeds
                if self.solid(int(x), int(y))]

    @staticmethod
    def _spine(cx, cy, heading, length, rng):
        """A ridgeline that wanders, given as (x, y, heading) stations."""
        steps = max(4, int(length/4.0))
        x = cx-math.cos(heading)*length*.5
        y = cy-math.sin(heading)*length*.5
        drift = rng.uniform(-.16, .16)
        out = []
        for n in range(steps+1):
            out.append((x, y, heading))
            heading += drift+rng.uniform(-.14, .14)
            x += math.cos(heading)*(length/steps)
            y += math.sin(heading)*(length/steps)
        return out

    @staticmethod
    def _dress_spine(seeds, spine, r, rng, strength):
        """Scatter summits along a ridgeline, broad here and narrow there."""
        if len(spine) < 2:
            return
        broad = max(3.5, r*rng.uniform(.07, .13))
        phase = rng.uniform(0, math.tau)
        waves = rng.uniform(1.2, 2.6)
        for n, (px, py, head) in enumerate(spine):
            t = n/(len(spine)-1)
            # How many peaks deep the chain is here.
            swell = .28+.72*(.5+.5*math.sin(phase+t*math.tau*waves))
            width = broad*swell
            for _ in range(max(1, int(1+swell*3))):
                across = rng.gauss(0, width*.6)
                along = rng.gauss(0, 2.2)
                qx = px+math.cos(head)*along-math.sin(head)*across
                qy = py+math.sin(head)*along+math.cos(head)*across
                # Taper to nothing at the ends, so a chain fades into the
                # lowland instead of stopping dead.
                taper = 1-.55*abs(t*2-1)**1.6
                seeds.append((qx, qy, rng.uniform(7.0, 13.0),
                              strength*taper*rng.uniform(.84, 1.06)))

    @staticmethod
    def _axis(polygon):
        cx = sum(p[0] for p in polygon)/len(polygon)
        cy = sum(p[1] for p in polygon)/len(polygon)
        sxx = sum((p[0]-cx)**2 for p in polygon)
        syy = sum((p[1]-cy)**2 for p in polygon)
        sxy = sum((p[0]-cx)*(p[1]-cy) for p in polygon)
        return .5*math.atan2(2*sxy, sxx-syy), (cx, cy)

    # -- rainfall --------------------------------------------------------

    def shape_rain(self):
        """Wet on the windward slopes, dry in the lee of the high ground.

        The monsoon in these latitudes comes from the west, so west-facing
        ground is soaked and the country behind a ridge is in its shadow.
        """
        for (x, y) in self.cells:
            i = y*WIDTH+x
            h = self.height[i]/255.0
            # How much higher ground stands immediately to windward.
            shadow = 0.0
            for back in (4, 9, 15, 22, 30):
                bx = x-back
                if bx < 0:
                    break
                if self.solid(bx, y):
                    rise = self.height[y*WIDTH+bx]/255.0-h
                    if rise > 0:
                        shadow = max(shadow, rise)
            coastal = max(0.0, 1-self.inland.get((x, y), 0)/26.0)
            wet = .62+.34*coastal-.78*shadow-.26*h
            wet += self.rng.uniform(-.05, .05)
            self.rain[i] = max(0, min(255, int(max(0.0, min(1.0, wet))*255)))

    # -- biomes ----------------------------------------------------------

    def shape_biomes(self):
        for (x, y) in self.cells:
            i = y*WIDTH+x
            h = self.height[i]/255.0
            w = self.rain[i]/255.0
            near = self.inland.get((x, y), 0)
            if h > .84:
                b = B_PEAK
            elif h > .68:
                b = B_MOUNTAIN
            elif h > .52:
                b = B_HIGHLAND
            elif near <= 2 and w > .66:
                b = B_MANGROVE
            elif near <= 6 and w > .74:
                b = B_MARSH
            elif w > .60:
                b = B_JUNGLE
            elif w > .44:
                b = B_FOREST
            elif w > .30:
                b = B_PLAINS
            else:
                b = B_SAVANNA
            self.biome[i] = b

    # -- rivers ----------------------------------------------------------

    def carve_rivers(self):
        """A couple of watercourses per island, interior out to the sea.

        Earlier versions followed the fall of the land, which on a generated
        height field means parallel streams combing down a ridge: wrong in
        every way that matters on a chart. This does the obvious thing
        instead. Pick a source inland, find which way the nearest coast lies,
        and walk that way with a lazy meander laid across the course. One or
        two per island, so the land is not a web of blue.
        """
        rng = self.rng
        for land_mass in self.board.land:
            r = land_mass['r']
            if r < 13:
                continue
            count = max(1, min(5, int(r/42)+1))
            laid = []
            for _n in range(count*2):
                if len(laid) >= count:
                    break
                source = self._headwater(land_mass, rng, laid)
                if source is None:
                    continue
                path = self._run_to_sea(source, rng)
                if len(path) < 8:
                    continue
                laid.append(source)
                # Smoothing can throw the last bend across a bay, so the
                # course is cut back to the water's edge afterwards: a river
                # ends at the coast, it does not carry on out to sea.
                path = self._ashore(self._smooth(path, rounds=3))
                if len(path) < 4:
                    continue
                climb = self.height[int(source[1])*WIDTH+int(source[0])]
                volume = int(len(path)*5+climb*2.2)
                self.rivers.append({'path': [[int(p[0]), int(p[1])] for p in path],
                                    'flow': volume, 'land': land_mass['id']})
        # Kept aside so hand-drawn work can be laid over the generated map
        # without the whole landform having to be computed again.
        self._gen_rivers = list(self.rivers)
        self._index_rivers()

    def _index_rivers(self):
        """Which cells count as watercourse, for crossings and for bridges."""
        self.river_cells = set()
        for river in self.rivers:
            for px, py in river['path']:
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        self.river_cells.add((int(px)+dx, int(py)+dy))

    # -- what it costs to walk --------------------------------------------

    def _index_roads(self):
        """Which cells a column can march down at road speed.

        A raster rather than a graph of nodes and edges. The roads are laid
        as sixteen-odd separate polylines with no junctions recorded, and
        reconstructing a graph from them would be real work for no gain:
        a weighted search over cells follows a road because the cells are
        cheap, and two roads that merely touch are through-connected
        without anybody having to notice that they do.
        """
        self.road_cells = set()
        for road in self.roads:
            path = road.get('path') or []
            for a, b in zip(path, path[1:]):
                steps = max(1, int(math.dist(a, b)))
                for n in range(steps+1):
                    t = n/steps
                    x = int(a[0]+(b[0]-a[0])*t)
                    y = int(a[1]+(b[1]-a[1])*t)
                    for dx in (-1, 0, 1):
                        for dy in (-1, 0, 1):
                            self.road_cells.add((x+dx, y+dy))

    def road_components(self):
        """The separate road networks on each landmass.

        Returns {land_id: [set_of_cells, ...]}. A landmass with more than
        one entry has roads that do not join up.
        """
        seen = set()
        out = {}
        for cell in self.road_cells:
            if cell in seen or not self.solid(*cell):
                continue
            land = self.island_at(*cell)
            piece = set()
            stack = [cell]
            seen.add(cell)
            while stack:
                cx, cy = stack.pop()
                piece.add((cx, cy))
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        nb = (cx+dx, cy+dy)
                        if nb in self.road_cells and nb not in seen:
                            seen.add(nb)
                            stack.append(nb)
            out.setdefault(land, []).append(piece)
        return out

    def link_roads(self):
        """Join the separate road networks on an island into one.

        The generator lays a ring road round each coast and a saddle or two
        inland, and leaves them disjoint: the ring is cut wherever a strait
        interrupts it, and the saddles are capped at two. The result reads
        as a road system on the chart but is not one to march down, because
        a column can find itself on a stretch that goes nowhere.

        So the pieces are counted and the nearest pair joined, over and
        over, until each island's roads are one network. The new stretches
        are laid by the same overland router that laid the originals, so
        they climb round the mountains like a surveyed road rather than
        running straight over them.
        """
        self._index_roads()
        made = 0
        for land, pieces in self.road_components().items():
            if land is None or len(pieces) < 2:
                continue
            # Repeatedly weld the two nearest pieces together.
            guard = 0
            while len(pieces) > 1 and guard < 12:
                guard += 1
                best = None
                for i in range(len(pieces)):
                    for j in range(i+1, len(pieces)):
                        # Sampling keeps this cheap on a long coast road.
                        a_s = sorted(pieces[i])[::max(1, len(pieces[i])//40)]
                        b_s = sorted(pieces[j])[::max(1, len(pieces[j])//40)]
                        for a in a_s:
                            for b in b_s:
                                gap = math.dist(a, b)
                                if best is None or gap < best[0]:
                                    best = (gap, i, j, a, b)
                if best is None:
                    break
                _gap, i, j, a, b = best
                path = self._route_overland({'point': a}, {'point': b})
                if len(path) >= 2:
                    self.roads.append({'land': land, 'kind': 'link',
                                       'path': [[int(p[0]), int(p[1])] for p in path],
                                       'from': 'Link', 'to': 'Link',
                                       'bridge': None})
                    made += 1
                merged = pieces[i] | pieces[j]
                pieces = [p for n, p in enumerate(pieces) if n not in (i, j)]
                pieces.append(merged)
        if made:
            self._index_roads()
        return made

    def build_going(self):
        """What a mile of every cell costs a marching column.

        One flat array, built once, so the search that uses it does a
        lookup rather than re-deriving biome, slope, river and road at
        every step. Sea is infinite: this is the only thing stopping a
        column walking to another island.
        """
        self.going = array('f', [float('inf')])*(WIDTH*HEIGHT)
        near_bridge = set()
        reach = int(math.ceil(BRIDGE_REACH))
        for bridge in getattr(self, 'bridges', ()):
            bx, by = int(bridge['x']), int(bridge['y'])
            for dx in range(-reach, reach+1):
                for dy in range(-reach, reach+1):
                    if math.hypot(dx, dy) <= BRIDGE_REACH:
                        near_bridge.add((bx+dx, by+dy))
        self.bridge_cells = near_bridge
        height = self.height
        for (x, y) in self.cells:
            i = y*WIDTH+x
            if (x, y) in self.road_cells:
                # A watercourse is only an obstacle where there is no road.
                # The river index is dilated three cells wide, so a road
                # that merely runs along a bank falls inside it; charging
                # that as a ford made a made road the slowest going on the
                # map, which is exactly backwards. A road crossing a river
                # has a bridge, and a road beside one has a bank.
                cost = ROAD_GOING
            else:
                cost = GOING.get(self.biome[i], 2.0)
                # The slope out of this cell, as the worst step to a
                # neighbour. Rough ground is one thing; climbing is another.
                here = height[i]
                climb = 0
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x+dx, y+dy
                    if 0 <= nx < WIDTH and 0 <= ny < HEIGHT:
                        climb = max(climb, abs(height[ny*WIDTH+nx]-here))
                cost *= 1.0+(climb/255.0)*CLIMB_WEIGHT
                if (x, y) in self.river_cells and (x, y) not in near_bridge:
                    cost = max(cost, RIVER_GOING)
            self.going[i] = cost
        return self.going

    def going_at(self, x, y):
        """Cost of a mile at this spot; infinite where a column cannot go."""
        if not (0 <= x < WIDTH and 0 <= y < HEIGHT):
            return float('inf')
        field = getattr(self, 'going', None)
        if field is None:
            field = self.build_going()
        return field[int(y)*WIDTH+int(x)]

    def punishing(self, x, y):
        """True on ground high enough to wear a column down by itself."""
        if not (0 <= x < WIDTH and 0 <= y < HEIGHT):
            return False
        return self.biome[int(y)*WIDTH+int(x)] >= PUNISHING

    def cover_at(self, x, y):
        """How much the ground here is worth to a regiment defending it."""
        if not (0 <= x < WIDTH and 0 <= y < HEIGHT):
            return 1.0
        return COVER.get(self.biome[int(y)*WIDTH+int(x)], 1.0)

    def armour_at(self, x, y):
        """What armour can bring to bear from this ground."""
        if not (0 <= x < WIDTH and 0 <= y < HEIGHT):
            return 1.0
        return ARMOUR_GROUND.get(self.biome[int(y)*WIDTH+int(x)], 1.0)

    def _ashore(self, path):
        """Cut a course back to the last point still on dry land."""
        kept = []
        for p in path:
            if not self.solid(int(p[0]), int(p[1])):
                break
            kept.append(p)
        return kept

    def _headwater(self, land_mass, rng, laid):
        """A source: well inland, high, and clear of the other rivers."""
        best = None
        for _ in range(200):
            a = rng.uniform(0, math.tau)
            d = land_mass['r']*rng.uniform(.05, .40)
            x = int(land_mass['x']+math.cos(a)*d)
            y = int(land_mass['y']+math.sin(a)*d)
            if not (0 <= x < WIDTH and 0 <= y < HEIGHT) or not self.solid(x, y):
                continue
            far = self.inland.get((x, y), 0)
            if far < 6:
                continue
            apart = min((math.hypot(x-p[0], y-p[1]) for p in laid), default=1e9)
            if apart < max(11, land_mass['r']*.24):
                continue
            score = far+self.height[y*WIDTH+x]/22.0+rng.uniform(0, 3)
            if best is None or score > best[0]:
                best = (score, (float(x), float(y)))
        return best[1] if best else None

    def _seaward(self, x, y):
        """The bearing of the nearest open water, judged by casting about."""
        best = None
        for k in range(24):
            a = math.tau*k/24
            reach = None
            for d in range(4, 300, 4):
                px, py = int(x+math.cos(a)*d), int(y+math.sin(a)*d)
                if not (0 <= px < WIDTH and 0 <= py < HEIGHT) or not self.solid(px, py):
                    reach = d
                    break
            if reach is None:
                continue
            if best is None or reach < best[0]:
                best = (reach, a)
        return best[1] if best else None

    def _run_to_sea(self, source, rng, limit=400):
        """Walk from a source to the coast, bending as it goes."""
        x, y = source
        heading = self._seaward(x, y)
        if heading is None:
            return []
        phase = rng.uniform(0, math.tau)
        swing = rng.uniform(.22, .40)
        period = rng.uniform(16.0, 30.0)
        path = [(x, y)]
        for step in range(limit):
            # Keep aiming for open water, but turn towards it slowly so the
            # course holds its own line between corrections.
            aim = self._seaward(x, y) if step % 8 == 0 else None
            if aim is not None:
                delta = (aim-heading+math.pi) % math.tau-math.pi
                heading += max(-.20, min(.20, delta))
            a = heading+math.sin(phase+step/period)*swing
            nx, ny = x+math.cos(a)*1.5, y+math.sin(a)*1.5
            if not (0 <= nx < WIDTH and 0 <= ny < HEIGHT):
                break
            if not self.solid(int(nx), int(ny)):
                break                       # the mouth; the sea is not drawn
            x, y = nx, ny
            path.append((x, y))
        return path

    def is_river(self, x, y):
        return (int(x), int(y)) in self.river_cells

    # -- provinces -------------------------------------------------------

    def cut_provinces(self):
        """Partition the land the way the sea is partitioned into areas.

        Seeds are scattered over each island at a spacing that gives the land
        about as many named divisions as the water has, then every land cell
        goes to its nearest seed and the resulting blocks are outlined.
        """
        cell = PROVINCE_CELL
        blocks = {}
        for (x, y) in self.cells:
            blocks.setdefault((x//cell, y//cell), []).append((x, y))
        seeds = []
        for land_mass in self.board.land:
            own = [b for b, members in blocks.items()
                   if self.owner.get(members[0], -1) == land_mass['id']]
            if not own:
                continue
            # One province per ~900 square miles. Finer than this and a big
            # island was carved into dozens of slivers that cluttered the
            # chart without telling you anything.
            want = max(1, int(len(own)*cell*cell/900))
            pool = sorted(own)
            self.rng.shuffle(pool)
            chosen = []
            spacing = max(2, int(math.sqrt(len(own)/max(1, want))*.95))
            for b in pool:
                if all(abs(b[0]-c[0])+abs(b[1]-c[1]) >= spacing for c in chosen):
                    chosen.append(b)
                if len(chosen) >= want:
                    break
            for b in chosen or pool[:1]:
                seeds.append((b, land_mass['id']))
        if not seeds:
            return
        owner = {}
        for b in blocks:
            home = self.owner.get(blocks[b][0], -1)
            best, pick = 1e18, None
            for n, (seed, land_id) in enumerate(seeds):
                if land_id != home:
                    continue
                d = (b[0]-seed[0])**2+(b[1]-seed[1])**2
                if d < best:
                    best, pick = d, n
            if pick is not None:
                owner[b] = pick
        groups = {}
        for b, n in owner.items():
            groups.setdefault(n, []).append(b)
        # Trace every province first, then soften all the borders together:
        # a border belongs to both sides of it, so it has to be smoothed
        # once rather than twice.
        rings = {}
        for n, members in sorted(groups.items()):
            ring = self._ring_corners(members, cell)
            if len(ring) >= 4:
                rings[n] = ring
        corner = self._smooth_borders(rings)

        for n, members in sorted(groups.items()):
            cells = [c for b in members for c in blocks[b]]
            if not cells:
                continue
            cx = sum(c[0] for c in cells)/len(cells)
            cy = sum(c[1] for c in cells)/len(cells)
            counts = {}
            for c in cells:
                b = self.biome[c[1]*WIDTH+c[0]]
                counts[b] = counts.get(b, 0)+1
            # A province with a range running through it is a range, even if
            # more of its acreage is the forest on either side. The commanding
            # ground is what the place is known for and what matters to move
            # through, so high country outvotes a simple majority.
            total = len(cells)
            high_share = (counts.get(B_PEAK, 0)+counts.get(B_MOUNTAIN, 0))/total
            upland_share = high_share+counts.get(B_HIGHLAND, 0)/total
            if high_share >= .22:
                biome = B_PEAK if counts.get(B_PEAK, 0) > counts.get(B_MOUNTAIN, 0) else B_MOUNTAIN
            elif upland_share >= .30:
                biome = B_HIGHLAND
            else:
                biome = max(counts, key=counts.get)
            height = sum(self.height[c[1]*WIDTH+c[0]] for c in cells)/len(cells)/255.0
            outline = [corner[c] for c in rings.get(n, ())]
            # How far from salt water the province sits, which is what makes
            # it a coast district or an interior one.
            shore = min(self.inland.get(c, 0) for c in cells)
            deep = max(self.inland.get(c, 0) for c in cells)
            self.provinces.append({
                'id': len(self.provinces), 'name': '', 'root': '',
                'land': seeds[n][1], 'biome': int(biome), 'terrain': BIOMES[biome],
                'x': round(cx, 1), 'y': round(cy, 1), 'area': len(cells),
                'height': round(height, 3), 'polygon': outline,
                'cells': [[b[0], b[1]] for b in members],
                'shore': shore, 'deep': deep,
                'river': False, 'mouth': False,
                'people': 0, 'output': 0, 'note': '', 'foremost': False,
                'resource': '', 'feature': '', 'port': None, 'base': None,
            })
        self.index_provinces()
        self.name_provinces()
        self.settle_provinces()

    # -- naming the land -------------------------------------------------

    def name_provinces(self):
        """Give the land district names that hang together.

        A province is a district before it is a landscape, so most of them
        are simply called something — Rokan, Pembuang, Niut — and only take
        a terrain word when the ground is worth remarking on. 'Rokan
        Tangle' and 'Deep of Pembuang' were neither names nor descriptions.

        Districts that touch are grouped, and a group shares a root, so
        Upper Rokan lies above Rokan and the Rokan Delta is at the river
        mouth rather than three islands away. A root is used in one place
        on the map and nowhere else.

        Every qualifier is true of the ground it is on. Upper really is the
        higher end of its group and Lower the end nearer the sea; a Delta
        has a river mouth in it; Foothills stand below a range they
        actually touch; a Range is mountains.
        """
        if not self.provinces:
            return
        self._mark_water()
        touching = self._province_neighbours()
        used = set()
        pools = {'upland': list(UPLAND_NAMES), 'lowland': list(LOWLAND_NAMES),
                 'coast': list(COAST_NAMES)}
        for pool in pools.values():
            self.rng.shuffle(pool)
        spent = set()

        def take_root(flavour):
            for key in (flavour, 'lowland', 'upland', 'coast'):
                for root in pools[key]:
                    if root not in spent:
                        spent.add(root)
                        return root
            n = 2
            while f'Marsden {n}' in spent:
                n += 1
            spent.add(f'Marsden {n}')
            return f'Marsden {n}'

        for group in self._province_groups(touching):
            flavour = self._group_flavour(group)
            root = take_root(flavour)
            for province, name in self._group_names(group, root, touching):
                province['root'] = root
                province['name'] = self._unique(name, root, used)
        self.name_rivers()

    def settle_provinces(self, bases=()):
        """Count residents using the visible routes, farms and district seats."""
        from demographics import take_census
        take_census(self, bases)
        self.work_provinces()
        return self.provinces

    def archipelago_people(self):
        return sum(p['people'] for p in self.provinces)

    def work_provinces(self):
        """Tons a worked province turns out, from its people and its ground.

        A field is worked by hand, so what comes out of it follows the
        number of hands: the same mine in an empty province and a settled
        one is not the same mine.

        Measured against the archipelago's own average rather than against
        a fixed head count, so changing the sector's total population changes
        who lives where without multiplying every cargo in the game.
        The tonnage stays in the band a convoy actually lands.
        """
        worked = [p for p in self.provinces if p['resource']]
        if not worked:
            for province in self.provinces:
                province['output'] = 0
            return self.provinces
        mean = sum(p['people'] for p in worked)/len(worked) or 1.0
        for province in self.provinces:
            if not province['resource']:
                province['output'] = 0
                continue
            rng = random.Random(self.seed ^ (province['id']*40503))
            tons = 14+14*min(3.0, province['people']/mean)
            province['output'] = int(max(8, round(tons*rng.uniform(.8, 1.25))))
        # The one province that dominates its island is worth saying so
        # about — judged on people rather than acreage, since that is what
        # the note actually claims.
        biggest = {}
        for province in self.provinces:
            province['foremost'] = False
            best = biggest.get(province['land'])
            if best is None or province['people'] > best['people']:
                biggest[province['land']] = province
        for province in biggest.values():
            rest = [p['people'] for p in self.provinces
                    if p['land'] == province['land'] and p is not province]
            if rest and province['people'] > sum(rest)/len(rest)*1.6:
                province['foremost'] = True
        self.describe_provinces()
        return self.provinces

    def _mark_water(self):
        """Note which provinces a river runs through, and which hold a mouth."""
        for river in self.rivers:
            path = river['path']
            for n, (px, py) in enumerate(path):
                province = self.province_at(px, py)
                if province is None:
                    continue
                province['river'] = True
                if n >= len(path)-2:
                    province['mouth'] = True

    def _province_neighbours(self):
        """province id -> the ids of the provinces it shares a border with."""
        home = {}
        for province in self.provinces:
            for b in province['cells']:
                home[(b[0], b[1])] = province['id']
        touching = {p['id']: set() for p in self.provinces}
        for (bx, by), who in home.items():
            for n in ((bx+1, by), (bx-1, by), (bx, by+1), (bx, by-1)):
                other = home.get(n)
                if other is not None and other != who:
                    touching[who].add(other)
                    touching[other].add(who)
        return touching

    def _province_groups(self, touching):
        """Gather touching provinces into the districts that share a name.

        A group is grown from one province outwards, preferring neighbours
        of the same character — one range rather than half a range and the
        plain beside it, one river basin rather than two. Most groups are
        one or two provinces; a long range or a big basin can be four.
        """
        by_id = {p['id']: p for p in self.provinces}
        left = {p['id'] for p in self.provinces}
        groups = []
        # Biggest first, so the notable country founds the groups and the
        # odd corners get folded into it rather than the other way round.
        for province in sorted(self.provinces, key=lambda p: (-p['area'], p['id'])):
            if province['id'] not in left:
                continue
            upland = province['biome'] in (B_PEAK, B_MOUNTAIN, B_HIGHLAND)
            want = self.rng.choices((1, 2, 3, 4),
                                    weights=(34, 34, 20, 12) if upland
                                    else (46, 32, 15, 7))[0]
            group = [province]
            left.discard(province['id'])
            while len(group) < want:
                options = []
                for member in group:
                    for other in touching.get(member['id'], ()):
                        if other not in left:
                            continue
                        mate = by_id[other]
                        if mate['land'] != province['land']:
                            continue
                        kin = 0
                        if (mate['biome'] in (B_PEAK, B_MOUNTAIN, B_HIGHLAND)) == upland:
                            kin += 2
                        if mate['river'] and province['river']:
                            kin += 2
                        options.append((-kin, abs(mate['area']-province['area']), other))
                if not options:
                    break
                options.sort()
                pick = by_id[options[0][2]]
                group.append(pick)
                left.discard(pick['id'])
            groups.append(group)
        return groups

    @staticmethod
    def _group_flavour(group):
        high = sum(1 for p in group if p['biome'] in (B_PEAK, B_MOUNTAIN, B_HIGHLAND))
        wet = sum(1 for p in group if p['biome'] in (B_MANGROVE, B_MARSH))
        if high*2 >= len(group):
            return 'upland'
        if wet*2 >= len(group):
            return 'coast'
        return 'lowland'

    def _group_names(self, group, root, touching):
        """Hand out the names within one district group.

        The bare root goes to the heart of the group; the rest are told
        apart by something true about them — the high end, the seaward end,
        the river mouth, the shoulder below the mountains.
        """
        if len(group) == 1:
            return [(group[0], self._solo_name(group[0], root, touching))]
        order = sorted(group, key=lambda p: (-p['area'], p['id']))
        core = order[0]
        out = [(core, root)]
        heights = {p['id']: p['height'] for p in group}
        top = max(heights.values())
        base = min(heights.values())
        seaward = min(group, key=lambda p: (p['shore'], p['id']))
        highest = max(group, key=lambda p: (p['height'], p['id']))
        spoken = {root}
        for province in order[1:]:
            # Everything true of this district, best description first.
            tries = []
            if province['mouth'] and province['biome'] in (B_MANGROVE, B_MARSH, B_PLAINS):
                tries.append(f'{root} Delta')
            if province is highest and top-base > .08:
                tries.append(f'Upper {root}')
            if province is seaward and province['shore'] <= 2:
                tries.append(f'Lower {root}')
            if self._below_a_range(province, touching):
                tries.append(f'{root} Foothills')
            if province['river'] and province['height'] > .25:
                tries.append(f'{root} Valley')
            if province['deep'] >= 18:
                tries.append(f'{root} Interior')
            tries.append(f'{self._quarter(province, core)} {root}')
            for quarter in ('North', 'South', 'East', 'West'):
                tries.append(f'{quarter} {root}')
            # Two districts of one group never get the same description, so
            # the uniqueness fallback never has to stack two qualifiers and
            # produce an Outer Konto Interior.
            name = next((t for t in tries if t not in spoken), tries[0])
            spoken.add(name)
            out.append((province, name))
        return out

    def _solo_name(self, province, root, touching):
        """One province on its own: a plain district name, usually."""
        if province['mouth'] and province['biome'] in (B_MANGROVE, B_MARSH, B_PLAINS):
            return f'{root} Delta'
        if self._below_a_range(province, touching) and self.rng.random() < .7:
            return f'{root} Foothills'
        words = PROVINCE_STYLES.get(province['biome'])
        # Most country is known by its name alone. A terrain word is for
        # ground that is worth remarking on — a range, a marsh, a plateau —
        # and even then not always.
        notable = province['biome'] in (B_PEAK, B_MOUNTAIN, B_HIGHLAND,
                                        B_MANGROVE, B_MARSH)
        if words and self.rng.random() < (.62 if notable else .22):
            return f'{root} {self.rng.choice(words)}'
        return root

    def _below_a_range(self, province, touching):
        """True for lower ground that actually touches mountains."""
        if province['biome'] not in (B_HIGHLAND, B_FOREST, B_JUNGLE, B_PLAINS):
            return False
        by_id = {p['id']: p for p in self.provinces}
        for other in touching.get(province['id'], ()):
            mate = by_id.get(other)
            if mate and mate['biome'] in (B_PEAK, B_MOUNTAIN) and \
                    mate['height'] > province['height']+.06:
                return True
        return False

    @staticmethod
    def _quarter(province, core):
        dx, dy = province['x']-core['x'], province['y']-core['y']
        if abs(dy) >= abs(dx):
            return 'North' if dy < 0 else 'South'
        return 'West' if dx < 0 else 'East'

    @staticmethod
    def _unique(name, root, used):
        """Keep every district name distinct, and keep it reading like one.

        The qualifier goes in front, where English puts it: Outer Konto,
        not Konto Outer.
        """
        if name not in used:
            used.add(name)
            return name
        for word in ('Outer', 'Inner', 'Little', 'Old', 'New'):
            trial = f'{word} {name}'
            if trial not in used:
                used.add(trial)
                return trial
        n = 2
        while f'{name} {n}' in used:
            n += 1
        used.add(f'{name} {n}')
        return f'{name} {n}'

    def name_rivers(self):
        """Name each river for the district its mouth comes out in.

        A river is known by where it reaches the sea, which is also where
        anybody fighting over it would be, so the Rokan comes out in Rokan
        and the Rokan Delta is the ground on either side of it.
        """
        taken = set()
        for river in self.rivers:
            province = None
            for px, py in reversed(river['path']):
                province = self.province_at(px, py)
                if province is not None:
                    break
            root = (province or {}).get('root') or 'Nameless'
            name = f'{root} River'
            # Two rivers reaching the sea in the same district are the
            # great one and the little one, not number one and number two.
            for word in ('Little', 'Old', 'Upper', 'Lower'):
                if name not in taken:
                    break
                name = f'{word} {root} River'
            n = 2
            while name in taken:
                name = f'{root} River {n}'
                n += 1
            taken.add(name)
            river['name'] = name
        return self.rivers

    def _ring_corners(self, members, cell):
        """Trace a set of grid blocks as one closed ring of lattice corners.

        The corners are returned as whole-mile integer keys and are not
        simplified or rounded, because two provinces that share a border
        have to come out holding the *same* keys for it. Smoothing happens
        afterwards, once, across the whole map.
        """
        R = cell
        inside = set(members)
        edges = {}
        for gx, gy in inside:
            corners = ((gx*R, gy*R), ((gx+1)*R, gy*R), ((gx+1)*R, (gy+1)*R), (gx*R, (gy+1)*R))
            for step, corner in (((0, -1), 0), ((1, 0), 1), ((0, 1), 2), ((-1, 0), 3)):
                if (gx+step[0], gy+step[1]) in inside:
                    continue
                edges.setdefault(corners[corner], []).append(corners[(corner+1) % 4])
        if not edges:
            return []
        best = []
        seen = set()
        for start in list(edges):
            if start in seen:
                continue
            ring = []
            point = start
            while point in edges and edges[point]:
                seen.add(point)
                ring.append(point)
                point = edges[point].pop()
                if point == start:
                    break
            if len(ring) > len(best):
                best = ring
        return best

    def _smooth_borders(self, rings, rounds=4):
        """Soften every province border once, for the whole map at a time.

        The sea areas are smoothed the same way by the same routine; all
        that differs is that a land boundary settles onto land and a sea
        boundary settles onto water.
        """
        from geography import shared_rings
        return shared_rings(rings, rounds, self._to_land)

    def _to_land(self, point, reach=16):
        """The nearest dry ground to a point, rounded as it will be drawn.

        A province is outlined on five-mile blocks and a block on the edge
        of an island is mostly sea, so the boundary stood off the coast and
        the provinces looked like they were floating. The search depends on
        nothing but the point, so two provinces sharing a stretch of coast
        still agree about where it is.
        """
        x, y = point
        if self.solid(int(round(x, 1)), int(round(y, 1))):
            return [round(x, 1), round(y, 1)]
        for d in range(1, reach+1):
            for k in range(16):
                a = math.tau*k/16
                # Rounded before it is tested, not after: the stored value
                # is what gets drawn, and rounding a point after approving
                # it can tip it back over the waterline.
                qx = round(x+math.cos(a)*d, 1)
                qy = round(y+math.sin(a)*d, 1)
                if self.solid(int(qx), int(qy)):
                    return [qx, qy]
        return [round(x, 1), round(y, 1)]

    def attach_provinces(self, bases, colony=150.0):
        """Put every province under a settlement.

        Given (base id, island id, x, y), a province goes to the nearest
        settlement standing on the same island, always. Country does not
        belong to a town across a strait just because the strait is narrow,
        and seeing a village on one island outlined as holding half of
        another is nonsense.

        The one exception is an island with nobody living on it at all. An
        empty islet is a dependency of whoever is nearest within reach —
        which is how an outlying rock is actually administered — and it
        gets the whole island rather than a piece of one.
        """
        by_land = {}
        for base_id, land_id, x, y in bases:
            by_land.setdefault(land_id, []).append((base_id, x, y))
        for province in self.provinces:
            here = by_land.get(province['land'])
            if here:
                province['base'] = min(
                    here, key=lambda b: (b[1]-province['x'])**2+(b[2]-province['y'])**2)[0]
                province['colony'] = False
                continue
            # Nobody lives on this island. The nearest settlement within
            # reach administers it; beyond that it answers to no one.
            best = min(bases, key=lambda b: (b[2]-province['x'])**2+(b[3]-province['y'])**2,
                       default=None)
            if best is None or math.dist((best[2], best[3]),
                                         (province['x'], province['y'])) > colony:
                province['base'] = None
                province['colony'] = False
            else:
                province['base'] = best[0]
                province['colony'] = True
        return self.provinces

    def provinces_of(self, base_id):
        return [p for p in self.provinces if p.get('base') == base_id]

    def name_districts(self, bases):
        """Name the country each settlement administers.

        One tradition to an island, so its districts read as divisions of
        a single country and a report names the sector before it names
        anything else; one name each within that, drawn from a pool that
        shares nothing with the provinces, the settlements or the islands.
        The largest district on an island takes the plainest form of its
        tradition, which is how a capital district usually reads.
        """
        if not bases:
            return {}
        names = {l['id']: l['name'] for l in self.board.land}
        shuffler = random.Random(self.seed ^ 0x0D15)
        pools = {}
        for key, roots in DISTRICT_ROOTS.items():
            pools[key] = list(roots)
            shuffler.shuffle(pools[key])
        spent = set()
        by_land = {}
        for base in bases:
            by_land.setdefault(base.geo_id, []).append(base)
        districts = {}
        for n, land_id in enumerate(sorted(by_land)):
            plain = names.get(land_id, '').replace(' Island', '').replace(' Islet', '')
            tradition = ISLAND_TRADITION.get(
                plain, TRADITION_ORDER[n % len(TRADITION_ORDER)])
            forms = DISTRICT_FORMS[tradition]
            pool = pools[TRADITION_ROOTS[tradition]]
            here = sorted(by_land[land_id],
                          key=lambda b: (-len(self.provinces_of(b.id)), b.id))
            for k, base in enumerate(here):
                root = next((r for r in pool if r not in spent), None)
                if root is None:
                    root = f'{plain or "Outer"} {k+1}'
                spent.add(root)
                # The island's principal district takes the plain form.
                shape = forms[0] if k == 0 else forms[min(len(forms)-1, 1+(k-1) % (len(forms)-1))]
                districts[base.id] = {'name': shape.format(name=root),
                                      'tradition': tradition, 'root': root}
        return districts

    # How the ground reads to somebody who has to cross it.
    GROUND_WORDS = {
        B_PEAK: 'bare rock and scree above the treeline',
        B_MOUNTAIN: 'steep broken mountain country',
        B_HIGHLAND: 'cool open upland',
        B_JUNGLE: 'heavy jungle',
        B_FOREST: 'close timber',
        B_PLAINS: 'flat open country',
        B_SAVANNA: 'dry grass and scrub',
        B_MARSH: 'reed marsh and standing water',
        B_MANGROVE: 'mangrove and tidal mud',
    }

    def describe_provinces(self):
        """Write a short piece on every district, once, at build time.

        Each is an opening line about the ground and who lives on it, then
        a note or two drawn from what is actually true of the place — the
        river mouth, the going, the field being worked. The notes say what
        the ground means to somebody crossing it rather than merely what
        it looks like, so they will still be worth reading once there are
        troops to move over it.

        A note is never repeated anywhere near itself: within two districts
        of where it has already been used it is passed over. Barring it
        from the whole island instead left big islands with nothing to say
        about half their country, and a phrase used twenty districts apart
        is one nobody will ever see twice.

        Deterministic, and settled here rather than at draw time, because
        knowing what the neighbours already said is the whole point.
        """
        touching = self._province_neighbours()
        by_id = {p['id']: p for p in self.provinces}
        spoken = {p['id']: set() for p in self.provinces}

        def nearby(province):
            seen = set(touching.get(province['id'], ()))
            for other in list(seen):
                seen |= touching.get(other, set())
            seen.add(province['id'])
            used = set()
            for other in seen:
                used |= spoken.get(other, set())
            return used

        for province in sorted(self.provinces,
                               key=lambda p: (p['land'], -p['area'], p['id'])):
            rng = random.Random(self.seed ^ (province['id']*97 + 11))
            used = nearby(province)
            parts = [self._opening(province, rng)]
            for bank in self._province_notes(province):
                note = self._one_of(bank, used, rng)
                if note:
                    parts.append(note)
                    spoken[province['id']].add(note)
            province['note'] = ' '.join(parts)
        return self.provinces

    def _opening(self, province, rng):
        ground = self.GROUND_WORDS.get(province['biome'], 'mixed country')
        density = province.get('rural_people', province['people'])/max(1, province['area'])
        words = next(w for ceiling, w in SETTLED_WORDS if density < ceiling)
        shape = rng.choice(OPENINGS)
        opening = shape.format(area=province['area'], ground=ground,
                               Ground=ground[0].upper()+ground[1:],
                               settled=rng.choice(words))
        if province.get('road'):
            opening = opening.rstrip('.') + ', with access by road.'
        if province.get('centre_people'):
            opening += (f" The administrative centre holds {province['centre_people']:,}"
                        " residents, included in the province's population.")
        return opening

    def _province_notes(self, province):
        """The banks this district can draw a note from, best first."""
        banks = []
        if province.get('foremost'):
            banks.append(FOREMOST_NOTES)
        # One note about water, not two: a river mouth and an open beach
        # both produce a sentence beginning 'a boat can', and the pair of
        # them together reads like a stammer.
        if province['mouth']:
            banks.append(WATER_NOTES['mouth'])
        elif (province['deep'] >= 22 and province['shore'] > 3
              and not province.get('road') and not province['river']):
            banks.append(WATER_NOTES['inland'])
        elif province['river']:
            banks.append(WATER_NOTES['river'])
        elif province['shore'] <= 1:
            banks.append(WATER_NOTES['beach'])
        banks.append(GOING_NOTES.get(province['biome'], ()))
        if province['resource']:
            banks.append(RESOURCE_NOTES.get(province['resource'], ()))
        # Three sentences after the opening is as much as anybody reads.
        return banks[:3]

    @staticmethod
    def _one_of(bank, used, rng):
        """A note from this bank that the island has not used already."""
        spare = [n for n in bank if n not in used]
        if not spare:
            return None
        note = rng.choice(spare)
        used.add(note)
        return note

    def province_blurb(self, province, base=None):
        """The written description of a district."""
        return province.get('note') or ''

    def index_provinces(self):
        """Block -> province, so a lookup is a dict hit and not a search.

        This is called on every hover and every label pass; walking the
        province list would put the chart's frame rate on the floor.
        """
        self.province_index = {}
        for province in self.provinces:
            for b in province['cells']:
                self.province_index[(b[0], b[1])] = province

    def province_at(self, x, y):
        return self.province_index.get((int(x)//PROVINCE_CELL, int(y)//PROVINCE_CELL))

    # -- what is under the ground ----------------------------------------

    def place_deposits(self, ports, materials, produce):
        """Put each resource in the province whose ground suits it.

        A deposit belongs to the country it is in, and that country belongs
        to a settlement, so the harbour that ships a field out is simply the
        settlement the field's province answers to — never some other port
        that happens to be nearer. What a place exports is therefore exactly
        what lies in the provinces it holds, and taking the settlement takes
        all of it. The chart can say so: 'Meratus Iron Range, worked out of
        Tarakan', with Tarakan's own outline round it.

        Inland towns hold country like anywhere else, but nothing is worked
        there yet: there is no way to move it and no army to take it with.
        That comes with the land war.
        """
        if not self.provinces or not ports:
            return
        self.index_provinces()
        self.features = []
        for province in self.provinces:
            province['resource'] = ''
            province['feature'] = ''
            province['port'] = None
        # Most provinces of any size produce something, so the map is worth
        # owning all over rather than in a handful of jackpot squares. Every
        # resource is dealt out in turn, so no single one is scarce and no
        # port ends up with all of them.
        fields = [p for p in self.provinces if p['area'] >= 60]
        fields.sort(key=lambda p: (p['x'], p['y']))
        wheel = list(materials)+list(produce)
        # Its own generator, so laying out the fields gives the same answer
        # every time it is asked — including when a save is reopened and
        # the country has to be matched back up with the harbours.
        random.Random(self.seed ^ 0x5D09).shuffle(wheel)
        # Deal out whichever resource is currently rarest among those the
        # ground will carry. Cycling a wheel instead let anything without a
        # terrain preference win every toss: wheat and copper ended up with
        # thirteen fields apiece while iron, oil and rubber had three.
        laid = {r: 0 for r in wheel}
        at_port = {}

        def allowance(port_id):
            """How many different things one harbour may ship.

            A wider hinterland supports a busier port. Capping every one at
            three made almost all of them identical, and the port rating
            follows the produce, so they all came out the same size too.
            """
            return max(1, min(4, 1+len(mine.get(port_id, ()))//4))

        def work(province, port):
            """Give a province a resource that suits it, shipped by `port`."""
            here = at_port.setdefault(port.id, set())
            if len(here) >= allowance(port.id):
                return False
            suited = []
            for resource in wheel:
                if resource in here:
                    continue        # one harbour should not ship the same thing twice
                label, wants = (DEPOSIT_FEATURE.get(resource)
                                or PRODUCE_FEATURE.get(resource, ('Estates', ())))
                if not wants or province['biome'] in wants:
                    suited.append((laid[resource], resource, label))
            if not suited:
                return False
            suited.sort()
            _count, resource, label = suited[0]
            laid[resource] += 1
            here.add(resource)
            province['resource'] = resource
            province['feature'] = label
            province['port'] = port.id
            # The district's own root, never the first word of its name:
            # 'Interior of Indragiri' used to come out as 'Interior Copper
            # Mines', which named the mine after a direction.
            stem = province.get('root') or province['name'].split()[0]
            self.features.append({'name': f'{stem} {label}', 'resource': resource,
                                  'x': province['x'], 'y': province['y'],
                                  'province': province['id'], 'port': port.id,
                                  'region': province['name']})
            return True

        # Every harbour gets a first pick before any gets a second. Dealing
        # purely by which port happens to be nearest left a third of them
        # shipping nothing at all, which made those places pointless to take.
        shipping = {p.id: p for p in ports}
        mine = {}
        for province in fields:
            if province.get('base') in shipping:
                mine.setdefault(province['base'], []).append(province)
        for held in mine.values():
            held.sort(key=lambda p: -p['area'])
        # Biggest province first, and every harbour gets one before any gets
        # a second, so no trading port is left with nothing worth taking.
        for _turn in range(4):
            for port_id in sorted(mine):
                port = shipping[port_id]
                for province in mine[port_id]:
                    if province['resource']:
                        continue
                    if work(province, port):
                        break
        # Dealing the whole wheel out by rarity is fair but blind: it counts
        # a field of hemp against a field of iron, and iron is in the bill of
        # every hull afloat while hemp is in none. Twice the sector came out
        # with two iron ranges on it and the war was decided by which side
        # happened to hold them. So the materials a yard cannot do without
        # get a floor on the number of separate harbours that can ship them,
        # and the floor is filled afterwards out of the commercial fields.
        #
        # Choices are deterministic and, apart from the endowment below,
        # well away from the opening home islands: what a side is given at
        # home is decided here on purpose and limited to HOME_DEPOSITS, and
        # the floor is filled from ground neither side starts holding.
        # Ownership changes never relocate a deposit.
        home_islands={p.geo_id for p in ports if p.main}

        def lay(province,resource,label):
            """Move a province onto a material, replacing whatever it held."""
            province['resource']=resource;province['feature']=label
            self.features=[f for f in self.features if f.get('province')!=province['id']]
            stem=province.get('root') or province['name'].split()[0]
            self.features.append({'name':f'{stem} {label}','resource':resource,
                 'x':province['x'],'y':province['y'],'province':province['id'],
                 'port':province['port'],'region':province['name']})

        # Each side's own island works at least one field of everything on
        # HOME_DEPOSITS. Without it a side can open the war with no domestic
        # source of a material in every hull's bill, and the first week is
        # then not a choice of expansions but a forced march on the nearest
        # one. The field goes to a harbour that is not the headquarters, so
        # it still has to be shipped home down a lane a raider can sit on.
        for home in sorted((p for p in ports if p.main),key=lambda p:p.id):
            theirs={p.id for p in ports if p.geo_id==home.geo_id and p is not home}
            for resource in HOME_DEPOSITS:
                label,wants=DEPOSIT_FEATURE[resource]
                if any(p['resource']==resource for p in fields
                       if p.get('port') in theirs):
                    continue
                spare=[p for p in fields if p.get('port') in theirs
                       and p['biome'] in wants and p['resource'] not in materials]
                if not spare:continue
                lay(max(spare,key=lambda p:(p['area'],-p['id'])),resource,label)

        def outlets_for(resource):
            # Home ground is endowed, not contested, so it is not counted
            # against the floor below.
            return {p['port'] for p in fields if p['resource']==resource
                    and p['port'] in shipping
                    and shipping[p['port']].geo_id not in home_islands}

        def can_spare(resource):
            """True if taking one of this material's fields leaves enough."""
            if resource not in materials:
                return True          # commercial produce; always fair game
            floor=max(OUTLET_FLOOR,SCARCE_OUTLETS.get(resource,0))
            return len(outlets_for(resource))>floor

        for resource,want in SCARCE_OUTLETS.items():
            label,wants=DEPOSIT_FEATURE[resource]
            outlets=outlets_for(resource)
            while len(outlets)<want:
                suited=[p for p in fields if p.get('port') in shipping
                        and p['port'] not in outlets
                        and shipping[p['port']].geo_id not in home_islands
                        and p['resource']!=resource
                        and p['biome'] in wants]
                # Commercial ground first. Only when the right country has
                # run out is a field taken off another material, and then
                # only one that still has enough outlets of its own.
                candidates=([p for p in suited if p['resource'] not in materials]
                            or [p for p in suited if can_spare(p['resource'])])
                if not candidates:break
                def separation(p,held=outlets):
                    here=shipping[p['port']]
                    return min((math.hypot(here.x-shipping[q].x,here.y-shipping[q].y)
                                for q in held if q in shipping),default=999)
                # Furthest from what this material already has, then biggest,
                # so the outlets end up spread over the sector rather than
                # clustered on one island somebody can take in an afternoon.
                province=max(candidates,key=lambda p:(separation(p),p['area'],-p['id']))
                lay(province,resource,label)
                outlets.add(province['port'])
        # What each field actually turns out, now that it is known which
        # districts have one.
        self.work_provinces()

    # -- inland settlements ----------------------------------------------

    def place_inland(self, coastal, names):
        """Towns and villages away from the water.

        People live where the living is possible: on flat ground, by fresh
        water, off the mountain. A big island gets a town or two in its
        interior and a few villages around them, which is what gives an
        army somewhere to march to.

        Hamlets used to be scattered among them as decoration. They were
        never places anything happened at, they cluttered the chart, and
        they are gone.
        """
        self.inland_sites = []
        if not self.provinces:
            return self.inland_sites
        pool = list(names)
        taken = {c.get('place') for c in coastal if c.get('place')}
        occupied = [(c['point'][0], c['point'][1]) for c in coastal]
        by_land = {}
        for province in self.provinces:
            by_land.setdefault(province['land'], []).append(province)
        for land_mass in self.board.land:
            provinces = by_land.get(land_mass['id'], [])
            if land_mass['r'] < 14 or not provinces:
                continue
            # How many places the island can carry.
            if land_mass['r'] >= 35:
                wanted = [('Town', 2), ('Village', 3)]
            elif land_mass['r'] >= 22:
                wanted = [('Town', 1), ('Village', 2)]
            else:
                wanted = [('Village', 1)]
            spots = self._habitable(provinces)
            for kind, count in wanted:
                for _ in range(count):
                    spot = self._pick_spot(spots, occupied, 13 if kind == 'Town' else 9)
                    if spot is None:
                        break
                    occupied.append(spot)
                    province = self.province_at(*spot)
                    name = self._take_name(pool, taken, province)
                    self.inland_sites.append({
                        'point': [float(spot[0]), float(spot[1])],
                        'land': land_mass['id'], 'settlement': kind, 'place': name,
                        'province': province['id'] if province else None,
                        'anchor': None, 'inland': True,
                        'score': 0.0, 'river': self.is_river(*spot), 'strait': 999,
                    })
        return self.inland_sites

    def _habitable(self, provinces):
        """Flat, watered, workable ground, best first."""
        spots = []
        for province in provinces:
            if province['biome'] in (B_PEAK, B_MOUNTAIN):
                continue
            for b in province['cells'][::2]:
                x = b[0]*PROVINCE_CELL+PROVINCE_CELL//2
                y = b[1]*PROVINCE_CELL+PROVINCE_CELL//2
                if not self.solid(x, y):
                    continue
                i = y*WIDTH+x
                h = self.height[i]/255.0
                near = self.inland.get((x, y), 0)
                if near < 4:
                    continue              # that is a coastal site, not an inland one
                score = 10-abs(h-.22)*14+min(6, near*.25)
                if self._near_river(x, y, 4):
                    score += 7
                if self.biome[i] in (B_PLAINS, B_FOREST):
                    score += 4
                elif self.biome[i] == B_JUNGLE:
                    score += 1
                elif self.biome[i] in (B_MANGROVE, B_MARSH):
                    score -= 5
                spots.append((score, x, y))
        spots.sort(reverse=True)
        return spots

    def _near_river(self, x, y, reach):
        for dx in range(-reach, reach+1):
            for dy in range(-reach, reach+1):
                if (x+dx, y+dy) in self.river_cells:
                    return True
        return False

    @staticmethod
    def _pick_spot(spots, occupied, spacing):
        for n, (_score, x, y) in enumerate(spots):
            if all((x-ox)**2+(y-oy)**2 >= spacing*spacing for ox, oy in occupied):
                spots.pop(n)
                return (x, y)
        return None

    @staticmethod
    def _take_name(pool, taken, province):
        while pool:
            name = pool.pop()
            if name not in taken:
                taken.add(name)
                return name
        stem = (province.get('root') or province['name'].split()[0]) if province else 'Inland'
        n = 2
        while f'{stem} {n}' in taken:
            n += 1
        taken.add(f'{stem} {n}')
        return f'{stem} {n}'

    # -- roads -----------------------------------------------------------

    def lay_roads(self, places):
        """One road round the coast of each island, and a saddle or two.

        A nearest-neighbour network looked like a cat's cradle: knots of
        short roads round every cluster of harbours and nothing that read as
        a route. Real island roads are simpler than that. There is a coast
        road that goes the whole way round, touching every port on the way,
        and where there is country in the middle worth reaching, a road
        climbs over the saddle to it. That is all this lays down.

        Where a road meets a watercourse there is a bridge; they are not
        sought out or avoided, only recorded where the two happen to cross.
        """
        self.roads = []
        self.bridges = []
        by_land = {}
        for place in places:
            by_land.setdefault(place['land'], []).append(place)
        for land_mass in self.board.land:
            group = by_land.get(land_mass['id'], [])
            if not group:
                continue
            coastal = [p for p in group if not p.get('inland')]
            interior = [p for p in group if p.get('inland')]
            self._coast_road(land_mass, coastal)
            self._saddle_roads(land_mass, coastal, interior)
        self.bridges = self.span_rivers(self.roads)
        self._gen_roads = list(self.roads)
        self._roaded_places = list(places)
        return self.roads

    def span_rivers(self, roads):
        """Bridge true road/watercourse intersections, including sparse strokes."""
        from snapping import segment_crossing
        # A small spatial index keeps this local, even on a detailed drawing.
        grid = {}
        cell = 8.0
        def buckets(a,b):
            for x in range(math.floor(min(a[0],b[0])/cell),math.floor(max(a[0],b[0])/cell)+1):
                for y in range(math.floor(min(a[1],b[1])/cell),math.floor(max(a[1],b[1])/cell)+1):
                    yield x,y
        segments = []
        for river in self.rivers:
            for a,b in zip(river['path'],river['path'][1:]):
                n=len(segments);segments.append((river.get('land'),a,b))
                for key in buckets(a,b):grid.setdefault(key,[]).append(n)
        bridges = {}
        for road in roads:
            crossings = []
            for a,b in zip(road['path'],road['path'][1:]):
                nearby = {n for key in buckets(a,b) for n in grid.get(key,())}
                for n in sorted(nearby):
                    island,c,d=segments[n]
                    if island!=road.get('land'):continue
                    point=segment_crossing(a,b,c,d)
                    if point is not None and self.solid(int(point[0]),int(point[1])):
                        if all(math.dist(point,p)>.25 for p in crossings):crossings.append(point)
            road['bridge'] = crossings[0] if crossings else None
            for point in crossings:
                key=(road.get('land'),round(point[0],1),round(point[1],1))
                label=road.get('from') or road.get('to') or 'Coast'
                bridges[key]={'x':point[0],'y':point[1],'land':road.get('land'),
                              'name':f'{label} Bridge'}
        return list(bridges.values())

    def _coast_road(self, land_mass, coastal):
        """The ring: round the island, through every port on the way."""
        if land_mass['r'] < 9:
            return
        nodes = self._ring_nodes(land_mass, coastal)
        if len(nodes) < 3:
            return
        run = []
        first = None
        for n in range(len(nodes)):
            a, b = nodes[n], nodes[(n+1) % len(nodes)]
            leg = self._route_overland(a, b, hug=True)
            if len(leg) < 2:
                # A strait or a lagoon has broken the ring. Close off what
                # has been laid so far and start again on the far side.
                self._record_road(land_mass['id'], run, first, a['place'], 'coast')
                run, first = [], None
                continue
            if first is None:
                first = a['place']
            run.extend(leg if not run else leg[1:])
        self._record_road(land_mass['id'], run, first, nodes[0]['place'], 'coast')

    def _ring_nodes(self, land_mass, coastal):
        """Ports, plus filler points round the coast, in order of bearing.

        Without the filler a ring of three harbours all on one shore would
        be routed straight across the island. The filler points sit a little
        way in from the water on bearings the ports leave uncovered.
        """
        cx, cy, r = land_mass['x'], land_mass['y'], land_mass['r']
        nodes = [{'place': p['place'], 'point': p['point'],
                  'angle': math.atan2(p['point'][1]-cy, p['point'][0]-cx)}
                 for p in coastal]
        spokes = max(8, min(20, int(r/3)))
        inset = max(2, int(r*.07))
        for k in range(spokes):
            a = math.tau*k/spokes
            if any(abs((a-node['angle']+math.pi) % math.tau-math.pi) < math.tau/(spokes*1.6)
                   for node in nodes):
                continue                    # a port already covers this bearing
            spot = self._coast_point(cx, cy, a, r, inset)
            if spot is None:
                continue
            nodes.append({'place': None, 'point': spot, 'angle': a})
        nodes.sort(key=lambda n: n['angle'])
        return nodes

    def _coast_point(self, cx, cy, bearing, r, inset):
        """Cast a ray out from the middle; stand just inside where it leaves."""
        last = None
        for d in range(1, int(r*1.8)):
            x, y = int(cx+math.cos(bearing)*d), int(cy+math.sin(bearing)*d)
            if not (0 <= x < WIDTH and 0 <= y < HEIGHT):
                break
            if not self.solid(x, y):
                break
            last = d
        if last is None or last < inset+2:
            return None
        d = last-inset
        return [float(cx+math.cos(bearing)*d), float(cy+math.sin(bearing)*d)]

    def _saddle_roads(self, land_mass, coastal, interior):
        """Over the middle: the interior strung together, tied to the coast.

        At most two roads leave the ring for the interior, so an island
        reads as a coast road with a crossing or two rather than a mesh.
        """
        if not interior or not coastal:
            return
        chain = self._nearest_chain(interior)
        for a, b in chain:
            self._lay_link(land_mass['id'], a, b, 'saddle')
        ends = [interior[0]] if len(interior) == 1 else [chain[0][0], chain[-1][1]]
        used = set()
        for end in ends[:2]:
            port = min(coastal, key=lambda p: (p['point'][0]-end['point'][0])**2
                       + (p['point'][1]-end['point'][1])**2)
            if port['place'] in used:
                continue
            used.add(port['place'])
            self._lay_link(land_mass['id'], end, port, 'saddle')

    @staticmethod
    def _nearest_chain(group):
        """Thread the interior places together, each to the next nearest."""
        if len(group) < 2:
            return []
        left = list(group[1:])
        here = group[0]
        links = []
        while left:
            nxt = min(left, key=lambda p: (p['point'][0]-here['point'][0])**2
                      + (p['point'][1]-here['point'][1])**2)
            links.append((here, nxt))
            left.remove(nxt)
            here = nxt
        return links

    def _lay_link(self, land_id, a, b, kind):
        path = self._route_overland(a, b)
        if len(path) < 2:
            return
        self._record_road(land_id, path, a['place'], b['place'], kind)

    def _record_road(self, land_id, path, start, end, kind):
        """Smooth a run of cells into a road and note its river crossings."""
        if len(path) < 3:
            return
        # The coast road runs in long legs, so a corner on it is a hard right
        # angle unless it gets an extra pass of rounding.
        path = self._onshore(self._smooth(path, rounds=3 if kind == 'coast' else 2,
                                          relax=4))
        if len(path) < 3:
            return
        # Bridges are worked out from the finished network, in span_rivers.
        self.roads.append({'land': land_id, 'kind': kind,
                           'path': [[round(p[0], 1), round(p[1], 1)] for p in path],
                           'from': start or 'the coast', 'to': end or 'the coast',
                           'bridge': None})

    # -- hand-drawn work -------------------------------------------------

    def apply_ink(self, ink):
        """Lay the player's drawings over the generated rivers and roads.

        Cheap on purpose. The height field, the biomes, the provinces and the
        settlements are untouched, so this can run every time a stroke is
        finished in the editor without the five seconds a full rebuild costs.
        An island named in ``ink.hand`` keeps nothing the generator gave it;
        every other island is left exactly as it was.
        """
        held = set(ink.hand) if ink else set()
        self.hand_drawn = held
        self.rivers = [r for r in getattr(self, '_gen_rivers', self.rivers)
                       if r['land'] not in held]
        if ink:
            for n, stroke in enumerate(ink.rivers):
                drawn = self._ink_river(stroke, n)
                if drawn:
                    self.rivers.append(drawn)
        self._index_rivers()
        self.roads = [r for r in getattr(self, '_gen_roads', self.roads)
                      if r['land'] not in held]
        if ink:
            for n, stroke in enumerate(ink.roads):
                drawn = self._ink_road(stroke, n)
                if drawn:
                    self.roads.append(drawn)
        # Close the small gaps a mouse leaves: roads onto the towns they
        # were drawn towards and onto each other, tributaries onto their
        # trunk, river mouths out to the water. Endpoints only — nothing
        # is re-routed and the drawing on disk is untouched.
        from snapping import snap_drawn
        self.snapped = snap_drawn(self)
        # Hamlets are gone from the game. Anything still in an old ink
        # file is read and ignored rather than drawn.
        self.ink_hamlets = []
        self._index_rivers()
        from demographics import mark_routes
        mark_routes(self)
        # Weld the disjoint stretches into one network before the bridges
        # are worked out, so a linking road gets its crossings too.
        self.link_roads()
        self.bridges = self.span_rivers(self.roads)
        self._index_roads()
        self.build_going()
        return self

    def _ink_river(self, stroke, n):
        """A clicked-out course turned into a watercourse."""
        smoothed = self._smooth(stroke['path'], rounds=3, relax=2)
        path = self._trim_to_land(smoothed)
        if len(path) < 2:
            return None
        # Remember coast crossings actually present in the user's smoothed
        # drawing before trimming. Restoring those is not guessing a new bay.
        coast = {}
        for end in (0,-1):
            if self.solid(int(smoothed[end][0]),int(smoothed[end][1])):continue
            k = smoothed.index(path[end]);j=k+(-1 if end==0 else 1)
            if not 0<=j<len(smoothed):continue
            a,b=path[end],smoothed[j]
            steps=max(1,math.ceil(math.dist(a,b)*20))
            for n in range(1,steps+1):
                point=[a[z]+(b[z]-a[z])*n/steps for z in (0,1)]
                if not self.solid(int(point[0]),int(point[1])):
                    coast[end]=point;break
        run = sum(math.dist(path[k], path[k+1]) for k in range(len(path)-1))
        # Drawn rivers take their weight from their length alone: there is no
        # catchment to measure, and a long river is a big one.
        return {'path': [[int(p[0]), int(p[1])] for p in path],
                'flow': int(180+run*11), 'land': stroke.get('land'),
                'drawn': True, 'stroke_id': n, 'coast_hints': coast}

    def _ink_road(self, stroke, n):
        """A clicked-out line turned into a road."""
        path = self._onshore(self._smooth(stroke['path'], rounds=3, relax=3),
                             drop=False, reach=4)
        if len(path) < 2:
            return None
        return {'land': stroke.get('land'), 'kind': 'drawn',
                'path': [[round(p[0], 1), round(p[1], 1)] for p in path],
                'from': 'the coast', 'to': 'the interior',
                'bridge': None, 'drawn': True, 'stroke_id': n}

    def _trim_to_land(self, path):
        """The longest stretch of a drawn course that is actually on land.

        A river clicked out by hand starts and ends wherever the mouse was,
        which may be a little off the beach at either end. Rather than refuse
        the stroke, the wet ends are trimmed off it.
        """
        best = (0, 0)
        run = None
        for n, p in enumerate(path):
            if self.solid(int(p[0]), int(p[1])):
                if run is None:
                    run = n
                if n-run+1 > best[1]-best[0]:
                    best = (run, n+1)
            else:
                run = None
        return path[best[0]:best[1]]

    @staticmethod
    def _separate(points, spacing):
        """Thin a run of points down to ones a decent distance apart."""
        kept = []
        for p in points:
            if all((p[0]-q[0])**2+(p[1]-q[1])**2 >= spacing*spacing for q in kept):
                kept.append(p)
        return kept

    @staticmethod
    def _smooth(path, rounds=2, relax=0):
        """Round the corners off a grid path.

        A route found on a lattice is all right angles and diagonals, which
        reads as a row of polygons rather than a road. Chaikin's corner
        cutting turns it into something that looks like it was surveyed.
        Corner cutting alone still leaves the staircase as a row of little
        scallops, so a few passes of plain averaging follow it: that is what
        turns the steps into one line with a bend in it.
        """
        points = [(float(x), float(y)) for x, y in path]
        for _ in range(rounds):
            if len(points) < 3:
                break
            out = [points[0]]
            for n in range(len(points)-1):
                ax, ay = points[n]
                bx, by = points[n+1]
                out.append((ax*.75+bx*.25, ay*.75+by*.25))
                out.append((ax*.25+bx*.75, ay*.25+by*.75))
            out.append(points[-1])
            points = out
        for _ in range(relax):
            if len(points) < 3:
                break
            eased = [points[0]]
            for n in range(1, len(points)-1):
                ax, ay = points[n-1]
                bx, by = points[n]
                cx, cy = points[n+1]
                eased.append(((ax+2*bx+cx)/4.0, (ay+2*by+cy)/4.0))
            eased.append(points[-1])
            points = eased
        # Thin it again: the curve needs far fewer points than the lattice.
        thinned = [points[0]]
        for p in points[1:-1]:
            if (p[0]-thinned[-1][0])**2+(p[1]-thinned[-1][1])**2 >= 1.6:
                thinned.append(p)
        thinned.append(points[-1])
        return thinned

    def _onshore(self, path, drop=True, reach=6):
        """Nudge a smoothed road back onto land wherever it has wandered off.

        Cutting the corners of a route that follows a crinkled coast will
        put some of the curve in the water. Each stray point is pulled to
        the nearest dry cell, and one more easing pass takes the resulting
        kink out again.

        ``drop`` says what to do with a point too far out to rescue. For a
        generated road that is a mistake and goes; for a road somebody drew
        by hand it is what they asked for, and it stays.
        """
        fixed = []
        moved = False
        for x, y in path:
            if self.solid(int(x), int(y)):
                fixed.append((x, y))
                continue
            best = None
            for d in range(1, reach+1):
                for k in range(12):
                    a = math.tau*k/12
                    qx, qy = x+math.cos(a)*d, y+math.sin(a)*d
                    if self.solid(int(qx), int(qy)):
                        best = (qx, qy)
                        break
                if best:
                    break
            if best:
                moved = True
                fixed.append(best)
            elif not drop:
                fixed.append((x, y))
        if len(fixed) < 3 or not moved:
            return fixed
        eased = self._smooth(fixed, rounds=0, relax=3)
        # Easing the kink out can put the point back where it came from, so
        # anything still wet after that is dropped — unless it is the
        # player's own line, which is left exactly where they put it.
        return [p for p in eased if self.solid(int(p[0]), int(p[1]))] if drop else eased

    def _route_overland(self, a, b, limit=26000, hug=False):
        """A way between two places: over land, round the mountains.

        Deliberately plain. It needs to find a sensible line and nothing
        more; the curves come from smoothing afterwards and the bridges from
        wherever the line happens to meet water. With `hug` set the route
        also pays for every mile it strays from the water, which is what
        keeps the coast road on the coast instead of cutting the corner.
        """
        start = (int(a['point'][0]), int(a['point'][1]))
        goal = (int(b['point'][0]), int(b['point'][1]))
        if not self.solid(*start) or not self.solid(*goal):
            return []
        STEP = 2
        start = (start[0]//STEP, start[1]//STEP)
        goal = (goal[0]//STEP, goal[1]//STEP)
        open_set = [(0.0, start)]
        came = {start: None}
        cost = {start: 0.0}
        visited = 0
        while open_set and visited < limit:
            _f, cell = heapq.heappop(open_set)
            visited += 1
            if cell == goal:
                break
            cx, cy = cell[0]*STEP, cell[1]*STEP
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
                nb = (cell[0]+dx, cell[1]+dy)
                nx, ny = nb[0]*STEP, nb[1]*STEP
                if not (0 <= nx < WIDTH and 0 <= ny < HEIGHT) or not self.solid(nx, ny):
                    continue
                i = ny*WIDTH+nx
                # Only two things matter: stay out of the sea, which is
                # already handled, and keep off the mountains.
                relief = self.height[i]/255.0
                climb = abs(self.height[i]-self.height[cy*WIDTH+cx])/255.0
                step = (1.4 if dx and dy else 1.0)*(1.0+relief*3.0+climb*7.0)
                if hug:
                    # Not the waterline itself: a road sits a little back
                    # from the beach, and one laid on the very edge gets
                    # thrown into the sea by the first corner that is cut.
                    step += abs(min(self.inland.get((nx, ny), 0), 28)-4)*.50
                fresh = cost[cell]+step
                if fresh < cost.get(nb, 1e18):
                    cost[nb] = fresh
                    came[nb] = cell
                    guess = math.hypot(nb[0]-goal[0], nb[1]-goal[1])
                    heapq.heappush(open_set, (fresh+guess, nb))
        if goal not in came:
            return []
        path = []
        cell = goal
        while cell is not None:
            path.append((cell[0]*STEP, cell[1]*STEP))
            cell = came[cell]
        return path[::-1]
