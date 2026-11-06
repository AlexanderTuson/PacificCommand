"""Seeded Inner Passages board inspired by the supplied reference layout.

Polygons are both visible coastlines and navigation obstacles. Names are
alternate-history geographical labels, not a reconstruction of real borders.
"""
import heapq
import math
import random
from nations import nation

WIDTH, HEIGHT, CELL = 960, 640, 4

# The sector itself never changes. Campaigns differ in who is fighting over
# it, not in where the water is: a commander who has learned that the Surigao
# narrows are the only way north should keep that knowledge from one war to
# the next.
MAP_SEED = 19420301

# The computed landform, shared by every Board in the process (see
# Board.build_landform).
_LANDFORM = None
# The player's drawn rivers, roads and hamlets, read once a session.
_INK = None


def load_ink():
    """The hand-drawn map overlay, loaded on first use and kept."""
    global _INK
    if _INK is None:
        from mapink import MapInk
        _INK = MapInk.load(MAP_SEED)
    return _INK

# Harbours are places, with names of their own. A city on a large island can
# support a fleet; a village on a small one supports a picket boat; an islet
# has nothing but a sheltered patch of water. The list is long enough that no
# two harbours on the board ever share a name.
SETTLEMENTS = {
 'City': ('Palembang,Makassar,Surabaya,Semarang,Cebu,Iloilo,Zamboanga,Kupang,Manado,Banjarmasin,'
          'Pontianak,Balikpapan,Ambon,Ternate,Bandjar,Pekalongan,Tanjungpandan,Dumai,Tarakan,'
          'Samarinda,Bitung,Parepare,Kendari,Palu,Gorontalo,Sorong,Merauke,Jayapura,Bacolod,'
          'Dumaguete,Tacloban,Ormoc,Butuan,Cotabato,Jolo,Puerto Princesa,Sandakan,Tawau,Miri,'
          'Bintulu,Sibu,Kuching,Labuan,Muara,Lahad Datu').split(','),
 'Town': ('Bontang Sangatta Luwuk Poso Masamba Majene Bulukumba Sinjai Watampone Pangkep Barru '
          'Maros Takalar Jeneponto Bantaeng Selayar Kolaka Raha Baubau Wanci Namlea Masohi '
          'Saparua Tual Dobo Saumlaki Larantuka Maumere Ende Bajawa Ruteng Bima '
          'Dompu Sumbawa Taliwang Praya Selong Negara Singaraja Amlapura Bangli Tabanan '
          'Cilacap Kebumen Pati Rembang Tuban Lamongan Situbondo Banyuwangi Jember Blitar '
          'Pacitan Wonosari Purworejo Brebes Indramayu Pandeglang Serang Krui Bengkulu Painan '
          'Sibolga Meulaboh Lhokseumawe Langsa Bireuen Sigli Tapaktuan Singkil Bagansiapiapi '
          'Bengkalis Selatpanjang Tembilahan Muntok Toboali Manggar Ketapang Sukadana Sintang '
          'Putussibau Sambas Singkawang Mempawah Sampit Pangkalanbun Muarateweh Amuntai '
          'Kotabaru Batulicin Grogot Penajam Sangkulirang Berau Nunukan Malinau').split(),
 'Village': ('Tanjung Lubuk Telok Kuala Muara Pasir Batu Karang Ujung Tandjoeng Pulau Teluk '
             'Sungai Bukit Padang Rantau Simpang Kampung Labuhan Sabang Tapa Lambu Wairiang '
             'Oelua Namrole Werinama Kaimana Fakfak Babo Teminabuan Ayamaru Inanwatan Wasior '
             'Serui Biak Korido Ransiki Bintuni Aranday Kokas Patipi Weda Maba Gebe Payahe '
             'Gane Sanana Falabisahaya Mangoli Taliabu Dofa Bobong Kabau Buli Subaim Wasile '
             'Galela Tobelo Kao Jailolo Sidangoli Soasio Rum Mare Moti Makian Kayoa').split(),
}
# Qualifiers used when a village name needs distinguishing on the same island.
HAMLET_SUFFIX = ('Landing','Point','Roads','Reach','Beach','Head','Bar','Shoals')

REGIONAL_ROOTS = {
    'island': 'Banda Seram Flores Timor Sumba Sumbawa Lombok Bali Java Sulawesi Halmahera Buru Ambon Tanimbar Aru Kei Alor Wetar Savu Rote Ternate Tidore Obi Bacan Morotai Selayar Banggai Buton Muna Wakatobi Sangihe Talaud Natuna Anambas Belitung Bangka Karimata Mentawai Nias Simeulue Enggano Lingga Bintan Batam Karimun Bintuni Cenderawasih RajaAmpat Waigeo Misool Salawati Batanta Biak Yapen Numfor Manus Kavieng Bougainville Choiseul Isabel Malaita Guadalcanal Rennell Bellona Makira Nendo Tikopia Rotuma Taveuni Kadavu Vavau Haapai Tongatapu Savaii Upolu Raiatea Huahine Moorea Mangareva Rarotonga Aitutaki Niue Tokelau Funafuti Tarawa Abaiang Butaritari Majuro Jaluit Wotje Maloelap Ailinglaplap Enewetak Kwajalein Bikini Kosrae Pohnpei Chuuk Yap Palau Angaur Peleliu Saipan Tinian Rota Guam Samar Leyte Luzon Mindoro Palawan Panay Negros Cebu Bohol Siargao Surigao Dinagat Camiguin Batanes Babuyan Calayan Basilan Sulu Balabac Coron Culion Masbate Marinduque Romblon Sibuyan'.split(),
    # At least as many roots as there are regions, so no two regions share a name.
    'sea': ('Makassar Java Banda Celebes Sulu Arafura Molucca Seram Flores Savu Timor Bismarck Solomon Coral '
            'Philippine Visayan Sibuyan Bohol Camotes Halmahera Natuna Tomini Tolo Boni Ceram Alor Sunda Mindanao '
            'Sangihe Leyte Samar Cotabato').split(),
    'passage': 'Boni Madura Sunda Lombok Alas Sape Ombai Wetar Bali Karimata Gaspar Bangka Balabac Mindoro SanBernardino Surigao Verde Guimaras Ticao Basilan Sibutu Vitiaz Dampier StGeorge Bougainville NewGeorgia Slot Kula Vella Blanche Ironbottom Jomard China Astrolabe'.split(),
    # Surnames and words used for headlands, bays, shoals and channels so every
    # corner of the board carries a name a battle can be reported against.
    'coast': ('Ashmore Barrow Calvert Dampier Everard Fitzroy Grafton Harlow Ingram Jervis Kendall Lorne Maitland '
              'Northcote Ormsby Pellew Quilty Radford Stanmore Thurston Ulverton Vansittart Wexford Yarrow Ziegler '
              'Aldren Belmont Carrick Dunmore Elgin Fairlie Glenmore Hawkesbury Inverness Jardine Kinloch Lambton '
              'Mowbray Netherby Oakhurst Penrith Quarry Rosslyn Selwyn Tremayne Uppingham Verity Wyndham Ardmore '
              'Blackwood Cranmore Dunstan Ellesmere Foxhall Gillingham Haverford Irongate Jarrow Kelsey Langford '
              'Marchmont Norbury Oldcastle Pembroke Ravenscar Sandridge Trelawney Underwood Vallance Westmere '
              'Yelverton Alderney Brackenridge Copeland Darnley Eastgate Fernhurst Garrow Holloway Inchcape '
              'Kirkwall Larkspur Mersey Nithsdale Orwell Portland Redbourne Stormont Tarrant Ullswater Vexton '
              'Whitbourne Alcott Braemar Chaldon Deverell Eskdale Farleigh Greystone Hartland Ivybridge Jedburgh').split(),
    'water': ('Tamarind Lanternfish Cormorant Albatross Barracuda Frigatebird Grouper Marlin Nautilus Octave '
              'Pelican Quartermaster Rockfish Stingray Trident Urchin Volute Whalebone Yellowfin Zephyr '
              'Driftwood Coralhead Saltpan Mangrove Monsoon Typhoon Doldrum Trade Lagoon Breakwater '
              'Tideway Kelp Seagrass Anchorhold Fathom Leadline Compass Sextant Chronometer Meridian').split(),
}

# A stretch of water named after an island has to be beside that island, and
# the only way to be sure of that is to name it from the land once the land
# exists (see Board.link_names). So the pools a water draws on when it is
# *not* named after its coast must contain no island names at all — otherwise
# the chart ends up with a Java Sea four hundred miles from Java.
_ISLAND_ROOTS = frozenset(REGIONAL_ROOTS['island'])
REGIONAL_ROOTS['sea'] = [r for r in REGIONAL_ROOTS['sea'] if r not in _ISLAND_ROOTS]
REGIONAL_ROOTS['sea'] += 'Riau Malacca Berhala Palembang Sarawak Brunei Jambi Lampung'.split()
REGIONAL_ROOTS['passage'] = [r for r in REGIONAL_ROOTS['passage'] if r not in _ISLAND_ROOTS]

HEADLAND_KINDS=['Cape','Point','Head','Bluff','Promontory','Spit']
BAY_KINDS=['Bay','Bight','Cove','Inlet','Gulf','Sound']
OPEN_KINDS=['Bank','Shoal','Reef','Deep','Grounds','Rise']

# How near a battle must be for a feature to name it, and how the name reads in a sentence.
FEATURE_STYLE={
 'Sea':(999,'of the'),'Shelf':(999,'of the'),'Strait':(34,'in the'),'Passage':(38,'in the'),
 'Channel':(40,'in the'),'Narrows':(26,'in the'),'Island':(0,'off'),'Islet':(0,'off'),
 'Cape':(26,'off'),'Point':(24,'off'),'Head':(24,'off'),'Bluff':(24,'off'),'Promontory':(26,'off'),'Spit':(22,'off'),
 'Bay':(26,'in'),'Bight':(28,'in'),'Cove':(20,'in'),'Inlet':(20,'in'),'Gulf':(34,'in the'),'Sound':(32,'in the'),
 'Bank':(34,'over the'),'Shoal':(30,'over the'),'Reef':(26,'over the'),'Deep':(34,'over the'),
 'Grounds':(34,'over the'),'Rise':(32,'over the'),
}

# How far each sort of water reaches when the sea is divided up. A sea spreads
# across open water; a narrows claims little more than the gap it runs through.
REGION_CELL = 6
REGION_WEIGHT = {
 'Sea':1.0,'Shelf':1.0,'Gulf':.55,'Sound':.5,
 'Channel':.46,'Passage':.42,'Strait':.38,'Narrows':.3,
 'Bight':.33,'Bay':.3,'Inlet':.24,'Cove':.2,
 'Bank':.45,'Deep':.45,'Grounds':.45,'Rise':.42,'Shoal':.35,'Reef':.33,
}


def tidy(root):
    return root.replace('SanBernardino','San Bernardino').replace('StGeorge','St George').replace('NewGeorgia','New Georgia')

def shared_rings(rings, rounds=4, settle=None):
    """Smooth a whole set of grid-traced outlines at once.

    Each region used to round off its own ring. Two neighbours smoothing
    the same staircase from opposite directions do not arrive at the same
    curve, so the chart ended up with a sliver of nothing between every
    pair of them. Doing it here instead — over one graph of lattice
    corners, shared by whoever touches them — means a boundary is a single
    line and both sides draw exactly that line.

    Corners where three regions meet, and the ends of a run, stay where
    they are: those are real junctions and must not drift apart. ``settle``
    gets the last word on each point, which is how land boundaries are
    kept out of the water and sea boundaries out of the hills.
    """
    pos, adj = {}, {}
    for ring in rings.values():
        for n, c in enumerate(ring):
            nxt = ring[(n+1) % len(ring)]
            pos.setdefault(c, (float(c[0]), float(c[1])))
            pos.setdefault(nxt, (float(nxt[0]), float(nxt[1])))
            adj.setdefault(c, set()).add(nxt)
            adj.setdefault(nxt, set()).add(c)
    for _ in range(rounds):
        moved = {}
        for c, p in pos.items():
            near = adj.get(c)
            if not near or len(near) != 2:
                moved[c] = p
                continue
            ax = sum(pos[n][0] for n in near)/2.0
            ay = sum(pos[n][1] for n in near)/2.0
            moved[c] = (p[0]*.40+ax*.60, p[1]*.40+ay*.60)
        pos = moved
    if settle is not None:
        return {c: settle(p) for c, p in pos.items()}
    return {c: [round(p[0], 1), round(p[1], 1)] for c, p in pos.items()}


def round_ring(points, rounds=2, keep=2.0):
    """Take the corners off a closed ring traced from grid cells.

    A region outlined by whole cells is all right angles, which reads as a
    staircase however small the cells are. Chaikin's corner cutting, applied
    cyclically, turns the staircase into a boundary that looks surveyed
    rather than pixelated, and costs nothing at draw time because it is done
    once when the region is built.
    """
    ring = [(float(x), float(y)) for x, y in points]
    if len(ring) < 4:
        return [[x, y] for x, y in ring]
    for _ in range(rounds):
        out = []
        for n in range(len(ring)):
            ax, ay = ring[n]
            bx, by = ring[(n+1) % len(ring)]
            out.append((ax*.75+bx*.25, ay*.75+by*.25))
            out.append((ax*.25+bx*.75, ay*.25+by*.75))
        ring = out
    # Drop points that add nothing, so the polygon stays cheap to draw.
    thinned = []
    for p in ring:
        if not thinned or (p[0]-thinned[-1][0])**2+(p[1]-thinned[-1][1])**2 >= keep*keep:
            thinned.append(p)
    if len(thinned) < 4:
        thinned = ring
    return [[round(x, 1), round(y, 1)] for x, y in thinned]


def inside(point, polygon):
    x,y=point;result=False;j=len(polygon)-1
    for k,(xi,yi) in enumerate(polygon):
        xj,yj=polygon[j]
        if (yi>y)!=(yj>y) and x<(xj-xi)*(y-yi)/(yj-yi)+xi:result=not result
        j=k
    return result

def within(point,polygon):
    if inside(point,polygon):return True
    for n,a in enumerate(polygon):
        b=polygon[(n+1)%len(polygon)];dx,dy=b[0]-a[0],b[1]-a[1]
        length=dx*dx+dy*dy
        t=max(0,min(1,((point[0]-a[0])*dx+(point[1]-a[1])*dy)/length)) if length else 0
        if math.dist(point,[a[0]+dx*t,a[1]+dy*t])<1e-6:return True
    return False

def coastline(outline,rng,amount=1.0):
    """Fractal-ragged, then smoothed coast: headlands, coves and inlets."""
    points=[list(p) for p in outline]
    jitter=5*amount
    for _ in range(2 if amount>=1 else 1):
        refined=[]
        for k,p in enumerate(points):
            q=points[(k+1)%len(points)];refined.append(p)
            length=math.dist(p,q)
            if length<2.2:continue
            nx,ny=-(q[1]-p[1])/length,(q[0]-p[0])/length;off=rng.uniform(-1,1)*min(jitter,length*.28)
            refined.append([(p[0]+q[0])/2+nx*off,(p[1]+q[1])/2+ny*off])
        points=refined;jitter*=.6
    smooth=[]
    for k,p in enumerate(points):
        q=points[(k+1)%len(points)]
        smooth.append([.75*p[0]+.25*q[0],.75*p[1]+.25*q[1]]);smooth.append([.25*p[0]+.75*q[0],.25*p[1]+.75*q[1]])
    return smooth

class Board:
    def __init__(self,seed=1942,theme=0,data=None):
        self.seed=seed;self.land=[];self.features=[];self.regions=[];self.sites=[]
        self.home_land={}
        self._blocked=set();self._buckets={};self._solid=set();self._routes={}
        # The A* cells, and the smoothed waypoints taken off them. Two
        # caches rather than one because the search is shared between
        # every column that walks the same pair of cells and the
        # smoothing used to be redone for each of them.
        self._land_routes={};self._land_paths={}
        if data is not None:
            self.seed=data['seed'];self.land=data['land'];self.features=data['features'];self.regions=data['regions']
            for land in self.land:land.setdefault('rivers',[]);land.setdefault('mouths',[])
            self.index()
            self.sites=data.get('sites') or []
            self.home_land=data.get('home_land') or {}
            if not self.sites and self.land:self.survey_sites()
            if self.sites and not self.sites[0].get('place'):self.name_settlements()
            # The landform is a pure function of the map, which never changes,
            # so it is rebuilt rather than carried in the save file.
            self.build_landform()
        else:self.generate(seed,theme)

    def data(self):return {'seed':self.seed,'land':self.land,'features':self.features,
                           'regions':self.regions,'sites':self.sites,'home_land':self.home_land}

    def generate(self,seed,theme):
        # Geography does not depend on who is fighting over it, nor on the
        # campaign seed: the same islands, straits and harbours every time.
        rng=random.Random(MAP_SEED)
        roots=list(dict.fromkeys(REGIONAL_ROOTS['island']))
        rng.shuffle(roots)
        # Hand-shaped major coastlines inspired by the Inner Passages reference.
        # Bays are open indentations, leaving connected channels between islands.
        outlines=[
          [(115,188),(143,151),(185,137),(198,99),(250,111),(267,65),(300,32),(342,38),(370,72),(417,54),(461,86),(486,122),(452,142),(414,118),(382,146),(401,174),(443,190),(423,217),(380,242),(339,255),(317,224),(291,203),(254,198),(222,218),(235,245),(274,263),(246,283),(198,266),(159,240)],
          [(28,224),(58,250),(88,295),(111,354),(149,401),(167,456),(197,491),(181,516),(148,473),(118,446),(97,396),(64,353),(46,306)],
          [(240,329),(272,304),(323,291),(362,269),(397,271),(383,298),(336,318),(295,338),(264,354)],
          [(324,371),(349,340),(388,323),(411,350),(448,368),(478,383),(493,414),(460,431),(419,415),(391,439),(352,417)],
          [(441,284),(461,253),(500,239),(534,260),(556,283),(600,289),(607,320),(574,346),(558,376),(529,360),(508,325),(485,303),(462,321),(439,310)],
          [(644,126),(669,107),(701,130),(708,171),(746,194),(782,211),(768,246),(793,279),(787,323),(807,352),(783,366),(753,326),(743,290),(721,273),(707,231),(678,212),(683,177),(650,159)],
          [(382,486),(417,457),(458,464),(490,440),(524,450),(540,478),(576,488),(626,473),(666,443),(697,440),(726,468),(762,479),(790,507),(848,519),(872,548),(862,578),(828,567),(802,546),(774,557),(787,585),(747,611),(703,601),(678,572),(637,588),(603,571),(575,539),(538,556),(503,537),(467,523),(429,509)],
          [(643,263),(669,281),(680,319),(705,347),(691,369),(658,355),(634,329),(637,298)],
          [(487,158),(521,166),(549,186),(574,184),(588,213),(573,234),(544,214),(520,211),(505,183)],
          [(544,108),(566,113),(587,139),(614,153),(629,180),(617,193),(593,170),(568,157),(555,134)],
          [(663,66),(678,43),(701,40),(715,58),(697,78),(677,80)],
        ]
        # The two home islands are fixed points of the scenario: the westernmost
        # and easternmost of the large landmasses, always named the same, so a
        # campaign always opens as Belitung against Negros however the seed falls.
        def extent(outline):
            cx=sum(p[0] for p in outline)/len(outline);cy=sum(p[1] for p in outline)/len(outline)
            return cx,max(math.dist((cx,cy),p) for p in outline)
        sizeable=[(n,)+extent(o) for n,o in enumerate(outlines) if extent(o)[1]>=45]
        west=min(sizeable,key=lambda v:v[1])[0]
        east=max(sizeable,key=lambda v:v[1])[0]
        roots=[r for r in roots if r not in ('Belitung','Negros')]
        roots[west]='Belitung';roots[east]='Negros'
        self.home_land={'Blue':west,'Red':east}
        for n,outline in enumerate(outlines):
            # Subdivide edges with modest seeded coastal variation.
            self.add_land(n,roots[n],coastline(outline,rng))
        # Satellite islands frame the passages without closing them.
        satellites=[(99,110),(127,94),(216,65),(347,18),(449,29),(508,90),(610,111),
                    (763,139),(838,290),(861,336),(887,360),(888,407),(729,402),
                    (617,398),(552,416),(331,476),(286,440),(242,413),(211,535),
                    (203,563),(140,518),(111,461),(43,200),(86,374),(596,258),
                    (415,286),(431,338),(402,453),(587,456),(638,415),(826,453)]
        for n,(x,y) in enumerate(satellites,len(outlines)):
            r=rng.uniform(4,9);rough=[]
            for k in range(10):
                a=k*math.tau/10;rr=r*rng.uniform(.7,1.2)
                rough.append((x+math.cos(a)*rr,y+math.sin(a)*rr*.8))
            self.add_land(n,roots[n],coastline(rough,rng,.5))
        self.index()
        self.carve_rivers(rng)
        self.name_coast(rng);self.name_waters(rng)
        self.name_seas(rng)
        self.survey_sites()
        self.name_settlements()
        self.map_sea_regions()
        self.build_landform()
        self.link_names(random.Random(MAP_SEED^0x51EA))

    def name_seas(self,rng):
        """Name the open sea, seating each one in the water it actually covers.

        Laying the seas out on a regular lattice would give the chart a grid of
        straight boundaries. Moving each to the middle of the open water near
        its block makes the divisions follow the islands instead.
        """
        roots=REGIONAL_ROOTS['sea'][:];rng.shuffle(roots)
        for row in range(4):
            for col in range(6):
                n=row*6+col
                found=[]
                for _ in range(90):
                    p=(rng.uniform(col*160,(col+1)*160),rng.uniform(row*160,(row+1)*160))
                    if self.open_sea(p):found.append(p)
                if len(found)<6:continue
                x=sum(p[0] for p in found)/len(found);y=sum(p[1] for p in found)/len(found)
                if not self.open_sea((x,y)):
                    x,y=min(found,key=lambda p:math.hypot(p[0]-x,p[1]-y))
                kind='Sea' if n%3 else 'Shelf'
                self.feature(tidy(roots[n])+' '+kind,round(x,1),round(y,1),kind,0)

    def map_sea_regions(self):
        """Work out how far each named body of water actually extends.

        Every patch of open sea is awarded to the nearest named water, but
        'nearest' is weighted by what sort of water it is: a sea reaches a long
        way, a strait claims only the gap it runs through, a cove barely leaves
        its own bay. The result is a partition of the sea with real boundaries,
        so you can see where one body of water gives way to the next.
        """
        self.regions=[]
        seeds=[f for f in self.features if f['kind'] in REGION_WEIGHT]
        if not seeds:return
        cols,rows=WIDTH//REGION_CELL,HEIGHT//REGION_CELL
        owner={};score={}
        for index,f in enumerate(seeds):
            weight=REGION_WEIGHT[f['kind']]
            reach=weight*240
            cx,cy=f['x'],f['y']
            for gy in range(max(0,int((cy-reach)//REGION_CELL)),min(rows,int((cy+reach)//REGION_CELL)+1)):
                for gx in range(max(0,int((cx-reach)//REGION_CELL)),min(cols,int((cx+reach)//REGION_CELL)+1)):
                    px=gx*REGION_CELL+REGION_CELL/2;py=gy*REGION_CELL+REGION_CELL/2
                    gap=math.hypot(px-cx,py-cy)
                    if gap>reach:continue
                    value=gap/weight
                    if (gx,gy) not in score or value<score[(gx,gy)]:
                        if not self.open_sea((px,py)):continue
                        score[(gx,gy)]=value;owner[(gx,gy)]=index
        # Every patch of water belongs somewhere. A cell out of reach of all
        # the named waters used to belong to none of them, which left blank
        # pockets between the areas and a bare margin round the board; each
        # one now joins whichever area it can first be reached from.
        edge=[c for c in owner]
        head=0
        while head<len(edge):
            gx,gy=edge[head];head+=1
            for nx,ny in ((gx+1,gy),(gx-1,gy),(gx,gy+1),(gx,gy-1)):
                if not (0<=nx<cols and 0<=ny<rows) or (nx,ny) in owner:continue
                px=nx*REGION_CELL+REGION_CELL/2;py=ny*REGION_CELL+REGION_CELL/2
                if not self.open_sea((px,py)):continue
                owner[(nx,ny)]=owner[(gx,gy)];edge.append((nx,ny))
        groups={}
        for cell,index in owner.items():groups.setdefault(index,[]).append(cell)
        # Trace every area first, then soften all the boundaries together: a
        # boundary belongs to the water on both sides of it, so it has to be
        # smoothed once rather than once per area.
        rings={}
        for index,cells in sorted(groups.items()):
            ring=self.trace_cells(cells)
            if len(ring)>=4:rings[index]=ring
        corner=shared_rings(rings,4,self.to_water)
        for index,cells in sorted(groups.items()):
            f=seeds[index]
            outline=[corner[c] for c in rings.get(index,())]
            if len(outline)<4:continue
            cx=sum(c[0] for c in cells)/len(cells)*REGION_CELL+REGION_CELL/2
            cy=sum(c[1] for c in cells)/len(cells)*REGION_CELL+REGION_CELL/2
            if not self.open_sea((cx,cy)):
                cx,cy=f['x'],f['y']
            self.regions.append({'id':len(self.regions),'name':f['name'],'kind':f['kind'],
                                 'x':round(cx,1),'y':round(cy,1),'tier':f.get('tier',1),
                                 'area':len(cells)*REGION_CELL*REGION_CELL,
                                 'seed':self.features.index(f),
                                 'polygon':outline})

    # How often a stretch of water is named after the land beside it rather
    # than out of the independent pool. Water is mostly named for the coast
    # it washes — but not always, or every name on the chart would be an
    # echo of an island, and a sector with no Quartermaster Strait in it
    # would be the poorer.
    LINKED_SHARE={'Sea':.62,'Shelf':.62,'Gulf':.6,'Sound':.6,
                  'Strait':.7,'Passage':.6,'Channel':.65,'Narrows':.6,
                  'Bay':.55,'Bight':.55,'Cove':.45,'Inlet':.45,
                  'Cape':.5,'Point':.45,'Head':.45,'Bluff':.4,
                  'Promontory':.45,'Spit':.4}

    def link_names(self,rng):
        """Name the water after the land it touches, where that makes sense.

        A chart on which the Java Sea is nowhere near Java reads as a list
        of words rather than a place. So once the land is known, each
        stretch of water is offered the name of whatever it actually
        borders — an island for the open sea, the district on the shore for
        a strait or a headland. Some keep their own names: a sector where
        every name echoes an island is just as wrong the other way.

        Run after the landform, and it only ever changes a name. Every id,
        boundary, seed position and weight stays exactly as it was.
        """
        landform=getattr(self,'landform',None)
        if landform is None:return
        taken={f['name'] for f in self.features}
        for region in self.regions:
            seed=region.get('seed')
            if seed is None or not 0<=seed<len(self.features):continue
            f=self.features[seed]
            share=self.LINKED_SHARE.get(f['kind'])
            if share is None or rng.random()>share:continue
            root=self.shore_root(region,f,landform)
            if not root:continue
            fresh=f'Cape {root}' if f['kind']=='Cape' else f"{root} {f['kind']}"
            if fresh in taken:continue
            taken.discard(f['name']);taken.add(fresh)
            f['name']=fresh;region['name']=fresh
        # Headlands and bays are not sea areas, so they are done separately
        # against whichever district they stand on.
        for f in self.features:
            share=self.LINKED_SHARE.get(f['kind'])
            if share is None or f['kind'] in REGION_WEIGHT and any(
                    r.get('seed') is not None and self.features[r['seed']] is f
                    for r in self.regions):
                continue
            if rng.random()>share:continue
            root=self.nearest_root(f['x'],f['y'],landform)
            if not root:continue
            fresh=f'Cape {root}' if f['kind']=='Cape' else f"{root} {f['kind']}"
            if fresh in taken:continue
            taken.discard(f['name']);taken.add(fresh)
            f['name']=fresh

    def shore_root(self,region,feature,landform):
        """What the land around a stretch of water is called.

        Open sea takes the name of the island that gives it most of its
        coast; a strait or a bay takes the district on its shore, which is
        the thing a sailor in it can actually see.
        """
        if feature['kind'] in ('Sea','Shelf'):
            tally={}
            for v in region['polygon'][::2]:
                land=self.island_near(v[0],v[1],90)
                if land is not None:tally[land]=tally.get(land,0)+1
            if not tally:return None
            best,count=max(tally.items(),key=lambda kv:kv[1])
            total=sum(tally.values())
            if count<total*.45:return None       # no island dominates it
            island=next((l for l in self.land if l['id']==best),None)
            if island is None or island['r']<24:return None
            return island['name'].replace(' Island','').replace(' Islet','')
        return self.nearest_root(feature['x'],feature['y'],landform)

    def nearest_root(self,x,y,landform,reach=46):
        """The district name of the nearest land to a point of water."""
        best=None
        for province in landform.provinces:
            d=(province['x']-x)**2+(province['y']-y)**2
            if best is None or d<best[0]:best=(d,province)
        if best is None or best[0]>reach*reach:return None
        return best[1].get('root') or None

    def island_near(self,x,y,reach):
        best=None
        for land in self.land:
            gap=math.hypot(land['x']-x,land['y']-y)-land['r']
            if best is None or gap<best[0]:best=(gap,land['id'])
        if best is None or best[0]>reach:return None
        return best[1]

    def to_water(self,point,reach=22):
        """The nearest open water to a point, rounded as it will be drawn.

        A sea area is marked out on twelve-mile cells, so its boundary can
        end up well inland of the coast it is supposed to follow. Pulling
        each corner back onto water puts the boundary in the sea, where a
        sea boundary belongs. The search depends on nothing but the point,
        so two areas meeting along a shore still agree about where it is.
        """
        x,y=point
        px,py=round(x,1),round(y,1)
        if (int(px),int(py)) not in self._solid:return [px,py]
        for d in range(1,reach+1):
            for k in range(16):
                a=math.tau*k/16
                qx,qy=round(x+math.cos(a)*d,1),round(y+math.sin(a)*d,1)
                if (int(qx),int(qy)) not in self._solid:return [qx,qy]
        return [px,py]

    def trace_cells(self,cells):
        """Outline a set of grid cells as a single closed ring of lattice corners.

        The corners come back as whole-mile integer keys, not simplified and
        not rounded: two areas that share a boundary have to come out
        holding the *same* keys for it. Smoothing happens afterwards, once,
        across the whole chart.
        """
        R=REGION_CELL;members=set(cells)
        edges={}
        for gx,gy in members:
            corners=((gx*R,gy*R),((gx+1)*R,gy*R),((gx+1)*R,(gy+1)*R),(gx*R,(gy+1)*R))
            # Walk each cell clockwise; keep only the sides facing outwards, so
            # the surviving edges already run the right way round the region.
            for side,(step,corner) in enumerate((((0,-1),0),((1,0),1),((0,1),2),((-1,0),3))):
                if (gx+step[0],gy+step[1]) in members:continue
                edges.setdefault(corners[corner],[]).append(corners[(corner+1)%4])
        if not edges:return []
        best=[]
        seen=set()
        for start in list(edges):
            if start in seen:continue
            ring=[];point=start
            while point in edges and edges[point]:
                seen.add(point)
                ring.append(point)
                point=edges[point].pop()
                if point==start:break
            if len(ring)>len(best):best=ring
        return best

    def add_land(self,n,root,points):
        x=sum(p[0] for p in points)/len(points);y=sum(p[1] for p in points)/len(points)
        r=max(math.dist([x,y],p) for p in points)
        name=root+(' Island' if r>=10 else ' Islet')
        # Anchorages sit just beyond an actual coastal vertex, never at the center of land.
        east=max(points,key=lambda p:p[0]);port=[east[0]+7,east[1]]
        self.land.append({'id':n,'name':name,'x':x,'y':y,'r':r,'polygon':points,'large':r>=35,'port':port})
        self.feature(name,x,y,'Island' if r>=10 else 'Islet',1 if r>=35 else 2,reach=r+22)

    def feature(self,name,x,y,kind,tier,reach=None):
        default,preposition=FEATURE_STYLE.get(kind,(28,'off'))
        self.features.append({'name':name,'x':x,'y':y,'tier':tier,'kind':kind,
                              'reach':default if reach is None else reach,'preposition':preposition})

    def name_coast(self,rng):
        """Name the headlands and bays that the generated coastlines actually have."""
        names=REGIONAL_ROOTS['coast'][:];rng.shuffle(names);cursor=0
        for land in self.land:
            points=land['polygon'];count=len(points)
            if count<12 or land['r']<9:continue
            cx,cy=land['x'],land['y']
            window=max(3,count//18)
            # A vertex that juts out past the chord behind it is a headland; one set back is a bay.
            prominence=[]
            for k,p in enumerate(points):
                a=points[(k-window)%count];b=points[(k+window)%count]
                mid=((a[0]+b[0])/2,(a[1]+b[1])/2)
                prominence.append(math.dist(p,(cx,cy))-math.dist(mid,(cx,cy)))
            limit=max(2,min(9,int(land['r']/7)))
            for kinds,sign in ((HEADLAND_KINDS,1),(BAY_KINDS,-1)):
                order=sorted(range(count),key=lambda k:-sign*prominence[k])
                chosen=[]
                for k in order:
                    if sign*prominence[k]<land['r']*.045:break
                    if len(chosen)>=limit:break
                    if any(min(abs(k-j),count-abs(k-j))<count//(limit+2) for j in chosen):continue
                    chosen.append(k)
                for k in chosen:
                    p=points[k];dx,dy=p[0]-cx,p[1]-cy;norm=math.hypot(dx,dy) or 1
                    # Headland labels sit just offshore; bay labels sit inside the indentation.
                    off=7 if sign>0 else -4
                    kind=kinds[cursor%len(kinds)];root=names[cursor%len(names)];cursor+=1
                    label=f'Cape {root}' if kind=='Cape' else f'{root} {kind}'
                    self.feature(label,p[0]+dx/norm*off,p[1]+dy/norm*off,kind,3)

    def name_waters(self,rng):
        """Name the straits between neighbouring islands and the open-water banks between them."""
        names=[tidy(v) for v in REGIONAL_ROOTS['passage']+REGIONAL_ROOTS['water']];rng.shuffle(names);cursor=0
        placed=[]
        pairs=[]
        for n,a in enumerate(self.land):
            for b in self.land[n+1:]:
                if a['r']<8 and b['r']<8:continue
                if math.hypot(a['x']-b['x'],a['y']-b['y'])>a['r']+b['r']+90:continue
                pa=a['polygon'][::3];pb=b['polygon'][::3]
                gap,best=min(((math.dist(u,v),(u,v)) for u in pa for v in pb),key=lambda t:t[0])
                if gap>70 or gap<3:continue
                point=((best[0][0]+best[1][0])/2,(best[0][1]+best[1][1])/2)
                if not self.water(point):continue
                pairs.append((gap,point,min(a['r'],b['r'])))
        for gap,point,size in sorted(pairs,key=lambda t:-t[2]):
            if any(math.dist(point,q)<26 for q in placed):continue
            kind='Narrows' if gap<13 else 'Strait' if gap<28 else 'Passage' if gap<45 else 'Channel'
            placed.append(point)
            self.feature(f'{names[cursor%len(names)]} {kind}',point[0],point[1],kind,1 if size>=35 and gap>=13 else 2)
            cursor+=1
        # Open water far from any coast still deserves a name for battle reports.
        for _ in range(600):
            if cursor>=len(names):break
            p=(rng.uniform(30,WIDTH-30),rng.uniform(30,HEIGHT-30))
            if not self.water(p):continue
            if min((math.hypot(l['x']-p[0],l['y']-p[1])-l['r'] for l in self.land),default=99)<32:continue
            if any(math.dist(p,q)<78 for q in placed):continue
            placed.append(p)
            kind=OPEN_KINDS[cursor%len(OPEN_KINDS)]
            self.feature(f'{names[cursor%len(names)]} {kind}',p[0],p[1],kind,2)
            cursor+=1

    def carve_rivers(self,rng):
        """Run rivers from the high interior to the sea and remember their mouths.

        Rivers are real map data, not decoration: the chart draws these exact
        courses, and harbours are sited at the deltas they create.
        """
        for land in self.land:
            land['rivers']=[];land['mouths']=[]
            if land['r']<13:continue
            polygon=land['polygon']
            x0,y0,x1,y1=land['bounds']
            sources=[]
            target=max(2,int(land['r']/9))
            for _ in range(400):
                if len(sources)>=target:break
                p=(rng.uniform(x0,x1),rng.uniform(y0,y1))
                if not inside(p,polygon):continue
                # A source needs real catchment behind it, so keep it inland.
                if min(math.dist(p,v) for v in polygon)<min(9,land['r']*.3):continue
                if any(math.dist(p,q)<max(10,land['r']*.22) for q in sources):continue
                sources.append(p)
            for src in sources:
                mouth=min(polygon,key=lambda v:math.dist(v,src))
                span=math.dist(src,mouth)
                if span<6:continue
                steps=max(5,int(span/3))
                course=[]
                nx,ny=-(mouth[1]-src[1])/span,(mouth[0]-src[0])/span
                wander=rng.uniform(2.5,5.5);phase=rng.uniform(0,math.tau)
                for k in range(steps+1):
                    t=k/steps
                    bend=math.sin(phase+t*math.pi*2.2)*wander*math.sin(t*math.pi)
                    course.append([src[0]+(mouth[0]-src[0])*t+nx*bend,
                                   src[1]+(mouth[1]-src[1])*t+ny*bend])
                land['rivers'].append(course)
                land['mouths'].append(list(mouth))

    def survey_sites(self):
        """Score every stretch of coast for how good a naval base it would make."""
        straits=[f for f in self.features if f['kind'] in ('Strait','Narrows','Passage','Channel')]
        shelter=[f for f in self.features if f['kind'] in ('Bay','Bight','Cove','Inlet','Sound','Gulf')]
        self.sites=[]
        for land in self.land:
            # Even a small island can shelter a few boats; only the bare rocks
            # are left off the chart entirely.
            if land['r']<5:continue
            polygon=land['polygon']
            step=max(1,len(polygon)//48)
            for index in range(0,len(polygon),step):
                vertex=polygon[index]
                # Flat, workable ground: roughly half the surrounding disc is land.
                ratio=self.land_fraction(vertex,min(14,max(7,land['r']*.2)))
                if not .3<=ratio<=.72:continue
                score=10-abs(ratio-.5)*14
                river=min((math.dist(vertex,m) for m in land['mouths']),default=999)
                if river<9:score+=14-river          # a delta: flat, watered, easy to build on
                bay=min((math.hypot(f['x']-vertex[0],f['y']-vertex[1]) for f in shelter),default=999)
                if bay<22:score+=9-bay*.25          # sheltered water to lie in
                strait=min((math.hypot(f['x']-vertex[0],f['y']-vertex[1]) for f in straits),default=999)
                if strait<70:score+=12-strait*.12   # commands a channel
                score+=min(6,land['r']*.05)         # a big island can support a base
                anchor=self.offshore(vertex,land)
                if anchor is None:continue
                self.sites.append({'land':land['id'],'point':[vertex[0],vertex[1]],
                                   'anchor':anchor,'score':round(score,2),
                                   'river':river<9,'strait':round(strait,1),'flat':round(ratio,2),
                                   'place':'','settlement':'Anchorage'})
        self.sites.sort(key=lambda s:-s['score'])

    def build_landform(self):
        """Height, rainfall, biomes, rivers, provinces, inland places, roads.

        Derived from the coastlines and deterministic from the map seed, so
        it is the same ground in every campaign and need not be saved.
        """
        from landform import Landform
        # The ground is the same in every campaign and in every board object,
        # so it is computed once a session and shared. Loading a save built a
        # second one from scratch and cost eight seconds for an identical
        # answer.
        global _LANDFORM
        if _LANDFORM is None:
            _LANDFORM=Landform(self,MAP_SEED)
        _LANDFORM.board=self
        self.landform=_LANDFORM
        self.provinces=self.landform.provinces
        self.landform.index_provinces()
        # The surveyed watercourses are replaced by the computed drainage, so
        # the chart, the sites and any later land movement agree on one map.
        for land in self.land:land['rivers']=[]
        by_land={}
        for river in self.landform.rivers:
            by_land.setdefault(river['land'],[]).append(river)
        for land in self.land:
            land['rivers']=[r['path'] for r in by_land.get(land['id'],[])]
        # Inland settlements, then roads over everything that is inhabited.
        names=[s for s in SETTLEMENTS['Town']+SETTLEMENTS['Village']
               if s not in {site.get('place') for site in self.sites}]
        random.Random(MAP_SEED^0x5115).shuffle(names)
        coastal=[s for s in self.sites if s.get('place')]
        self.inland_sites=self.landform.place_inland(coastal,names)
        # Hamlets are flavour, not places anyone surveys a road to; leaving
        # them out is what keeps the interior to one route instead of a mesh.
        placed=[{'place':s['place'],'point':s['point'],'land':s['land'],
                 'inland':bool(s.get('inland'))}
                for s in self.chartered_places()
                if s.get('settlement') in self.ROADED]
        self.landform.lay_roads(placed)
        self.apply_ink(load_ink())

    def apply_ink(self,ink):
        """Put the player's drawn rivers and roads on the chart.

        Called once when the board is built and again after every stroke in
        the map editor, so it has to be quick: nothing here recomputes the
        ground, only what is drawn on top of it. ``ink_stamp`` goes up each
        time, which is what tells the chart its picture is out of date.
        """
        self.ink=ink
        self.landform.apply_ink(ink)
        by_land={}
        for river in self.landform.rivers:
            by_land.setdefault(river['land'],[]).append(river)
        for land in self.land:
            land['rivers']=[r['path'] for r in by_land.get(land['id'],[])]
        self.roads=self.landform.roads
        self.bridges=self.landform.bridges
        # The inland towns stand whatever is drawn over the island. Only
        # the roads and rivers answer to the pen: blanking an island is
        # for redrawing them, not for depopulating the interior.
        self.inland_sites=[s for s in self.landform.inland_sites
                           if s.get('settlement')!='Hamlet']
        self.ink_stamp=getattr(self,'ink_stamp',0)+1
        return self

    def fresh_place_name(self,also=(),fallback=True):
        """An unused settlement name, for a harbour that has grown.

        With ``fallback`` off it gives nothing rather than a numbered
        placeholder: a harbour called 'Siargao Bar' is a worse name than a
        real one but a better one than 'Settlement 6', so when the pool is
        spent the survey name stands.
        """
        taken={s.get('place') for s in self.sites}
        taken |= {s.get('place') for s in getattr(self,'inland_sites',())}
        taken |= set(also)
        for name in SETTLEMENTS['Village']+SETTLEMENTS['Town']+SETTLEMENTS['City']:
            if name not in taken:
                return name
        if not fallback:
            return None
        stem='Settlement'
        n=2
        while f'{stem} {n}' in taken:
            n+=1
        return f'{stem} {n}'

    # Every surveyed stretch of coast gets a name, but most are bare
    # anchorages that nobody would build a road to. Only places of some size
    # are on the road map.
    ROADED={'City','Town','Village'}

    def chartered_places(self):
        """The settlements proper, coastal and inland, that roads connect."""
        here=[]
        seen=set()
        for site in self.sites:
            key=site.get('place')
            if key and key not in seen and site.get('settlement') in self.ROADED:
                seen.add(key);here.append(site)
        for site in getattr(self,'inland_sites',()):
            if site['place'] not in seen:
                seen.add(site['place']);here.append(site)
        return here

    def all_places(self):
        """Everything with a name on it, including hamlets and anchorages."""
        return list(self.sites)+list(getattr(self,'inland_sites',()))

    def settlement_class(self,land,rank):
        """What sort of place stands here.

        Size follows the island that feeds it, and the best harbour on an
        island outranks the others on it. A big island carries a city and
        towns; a small one a village or two; an islet only an anchorage.
        """
        # Beyond the first handful, a stretch of coast is a bare anchorage.
        # Without a ceiling every surveyed inlet on a large island counted as
        # a village and the road map tried to join all six hundred of them.
        if land['r']>=35:
            return ('City' if rank==0 else 'Town' if rank<3
                    else 'Village' if rank<7 else 'Anchorage')
        if land['r']>=18:
            return 'Town' if rank==0 else 'Village' if rank<3 else 'Anchorage'
        if land['r']>=9:return 'Village' if rank==0 else 'Anchorage'
        return 'Anchorage'

    def name_settlements(self):
        """Give every surveyed harbour a name of its own, fixed with the map.

        Names are assigned once, at generation, so they travel in the save and
        a place you fought over is the same place in the next campaign.
        """
        rng=random.Random(MAP_SEED^0x5EA)
        pools={k:v[:] for k,v in SETTLEMENTS.items()}
        for v in pools.values():rng.shuffle(v)
        cursor={k:0 for k in pools}
        taken=set()
        lands={l['id']:l for l in self.land}
        ranking={}
        for site in sorted(self.sites,key=lambda s:(s['land'],-s['score'])):
            land=lands[site['land']]
            rank=ranking.get(land['id'],0);ranking[land['id']]=rank+1
            kind=self.settlement_class(land,rank)
            site['settlement']=kind
            if kind=='Anchorage':
                stem=land['name'].replace(' Island','').replace(' Islet','')
                name=f'{stem} Anchorage'
                if name in taken:
                    name=f'{stem} {HAMLET_SUFFIX[rank%len(HAMLET_SUFFIX)]}'
            else:
                pool=pools[kind];name=''
                while cursor[kind]<len(pool):
                    candidate=pool[cursor[kind]];cursor[kind]+=1
                    if candidate not in taken:name=candidate;break
                if not name:
                    stem=land['name'].replace(' Island','').replace(' Islet','')
                    name=f'{stem} {HAMLET_SUFFIX[rank%len(HAMLET_SUFFIX)]}'
            suffix=1
            base=name
            while name in taken:
                suffix+=1;name=f'{base} {suffix}'
            taken.add(name)
            site['place']=name

    def land_fraction(self,point,radius):
        hits=0;total=0
        for k in range(16):
            a=k*math.tau/16
            for scale in (.5,1.0):
                total+=1
                p=(point[0]+math.cos(a)*radius*scale,point[1]+math.sin(a)*radius*scale)
                if not self.water(p):hits+=1
        return hits/total

    def offshore(self,vertex,land):
        """The water berth that serves a shore position, or None if it is landlocked."""
        dx,dy=vertex[0]-land['x'],vertex[1]-land['y'];norm=math.hypot(dx,dy) or 1
        for reach in (6,9,13,18):
            p=[vertex[0]+dx/norm*reach,vertex[1]+dy/norm*reach]
            if self.open_sea(p):
                return [round(p[0],1),round(p[1],1)]
        return None

    def inland(self,vertex,land,reach=3.0):
        """A point just behind the shoreline, where the base buildings stand."""
        dx,dy=land['x']-vertex[0],land['y']-vertex[1];norm=math.hypot(dx,dy) or 1
        p=[vertex[0]+dx/norm*reach,vertex[1]+dy/norm*reach]
        return p if inside(p,land['polygon']) else list(vertex)

    def index(self):
        """Raster the coastlines once so every later water test is a set lookup.

        Point-in-polygon was the simulation's hottest path by a wide margin:
        line-of-sight, gunnery and routing all sample the sea thousands of times
        a minute. Rasterising the land to a one-mile grid at load time turns all
        of that into a hash lookup, at a resolution far finer than anything the
        rules care about.
        """
        self._buckets={};self._blocked=set();self._solid=set();self._routes={}
        self._land_routes={};self._land_paths={}
        for land in self.land:
            p=land['polygon'];xs=[v[0] for v in p];ys=[v[1] for v in p]
            land['bounds']=[min(xs),min(ys),max(xs),max(ys)]
            for gx in range(max(0,int(min(xs)//CELL)-1),min(WIDTH//CELL,int(max(xs)//CELL)+2)):
                for gy in range(max(0,int(min(ys)//CELL)-1),min(HEIGHT//CELL,int(max(ys)//CELL)+2)):
                    self._buckets.setdefault((gx,gy),[]).append(land)
            # Scanline fill at one mile, sampling twice per row so thin capes land.
            for iy in range(max(0,int(min(ys))-1),min(HEIGHT,int(max(ys))+2)):
                for sub in (.25,.75):
                    y=iy+sub;crossings=[]
                    for k,a in enumerate(p):
                        b=p[(k+1)%len(p)]
                        if (a[1]>y)!=(b[1]>y):crossings.append((b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0])
                    crossings.sort()
                    for n in range(0,len(crossings)-1,2):
                        for ix in range(max(0,int(crossings[n])),min(WIDTH,int(crossings[n+1])+1)):
                            self._solid.add((ix,iy))
            # Stamp the coastline itself so no spit slips between scanlines.
            for n,a in enumerate(p):
                b=p[(n+1)%len(p)];steps=max(1,math.ceil(math.dist(a,b)*3))
                for k in range(steps+1):
                    self._solid.add((int(a[0]+(b[0]-a[0])*k/steps),int(a[1]+(b[1]-a[1])*k/steps)))
        # Flood-fill the open sea at one mile, the same resolution ships sail at.
        # Doing this on the coarse grid used to mark landlocked pools as navigable,
        # and anything placed in one could never get out again.
        self._ocean_fine=bytearray(WIDTH*HEIGHT)
        solid=self._solid
        start=next(((x,y) for x in range(WIDTH) for y in range(HEIGHT) if (x,y) not in solid),None)
        if start:
            stack=[start];self._ocean_fine[start[1]*WIDTH+start[0]]=1
            while stack:
                x,y=stack.pop()
                for nx,ny in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
                    if not 0<=nx<WIDTH or not 0<=ny<HEIGHT:continue
                    index=ny*WIDTH+nx
                    if self._ocean_fine[index] or (nx,ny) in solid:continue
                    self._ocean_fine[index]=1;stack.append((nx,ny))
        # The grid A* walks on. A cell is navigable when the water around its
        # centre is open sea, because the centre is where the waypoint goes.
        # Requiring the whole cell would close the board's narrow channels;
        # the legs between waypoints are checked mile by mile anyway.
        cols,rows=WIDTH//CELL,HEIGHT//CELL
        fine=self._ocean_fine;half=CELL//2
        self._ocean=set()
        for cy in range(rows):
            row=cy*CELL
            for cx in range(cols):
                base=cx*CELL
                if all(fine[(row+half-1+j)*WIDTH+base+half-1+i] for j in (0,1) for i in (0,1)):
                    self._ocean.add((cx,cy))
        self._blocked={(cx,cy) for cx in range(cols) for cy in range(rows)}-self._ocean

    def water(self,point):
        x,y=point
        if not 1<=x<=WIDTH-1 or not 1<=y<=HEIGHT-1:return False
        return (int(x),int(y)) not in self._solid

    def open_sea(self,point):
        """Water that actually connects to the ocean, rather than an inland pool."""
        x,y=point
        if not 1<=x<=WIDTH-1 or not 1<=y<=HEIGHT-1:return False
        return bool(self._ocean_fine[int(y)*WIDTH+int(x)])

    def clear(self,a,b):
        steps=max(1,math.ceil(math.dist(a,b)/1.2))
        return all(self.water((a[0]+(b[0]-a[0])*k/steps,a[1]+(b[1]-a[1])*k/steps)) for k in range(steps+1))

    def sea_point(self,point):
        """Nearest berth on the open sea; never a pool a ship could not leave."""
        x=max(2,min(WIDTH-2,point[0]));y=max(2,min(HEIGHT-2,point[1]))
        if self.open_sea((x,y)):return [x,y]
        for radius in range(2,400,2):
            for k in range(32):
                a=k*math.tau/32;p=[x+math.cos(a)*radius,y+math.sin(a)*radius]
                if self.open_sea(p):return p
        raise ValueError('No navigable anchorage near location')

    def roomy(self,point,margin=2.5):
        """Open sea with room to manoeuvre, not a berth hard against a cliff."""
        if not self.open_sea(point):return False
        return all(self.open_sea((point[0]+math.cos(k*math.tau/8)*margin,
                                  point[1]+math.sin(k*math.tau/8)*margin)) for k in range(8))

    def berth_point(self,point):
        """Nearest station a ship can sit at and still get under way."""
        x=max(3,min(WIDTH-3,point[0]));y=max(3,min(HEIGHT-3,point[1]))
        if self.roomy((x,y)):return [x,y]
        for radius in range(2,60,2):
            for k in range(16):
                a=k*math.tau/16;p=[x+math.cos(a)*radius,y+math.sin(a)*radius]
                if self.roomy(p):return p
        return self.sea_point(point)

    def nav_cell(self,point):
        """The grid cell to search from, snapped outward if the exact one is tight.

        A berth tucked against a headland can sit in a cell the pathfinder will
        not stand on, even though the berth itself is perfectly good water.
        """
        cell=(int(point[0]//CELL),int(point[1]//CELL))
        if cell in self._ocean:return cell
        for radius in range(1,7):
            best=None;near=None
            for dx in range(-radius,radius+1):
                for dy in range(-radius,radius+1):
                    if max(abs(dx),abs(dy))!=radius:continue
                    option=(cell[0]+dx,cell[1]+dy)
                    if option not in self._ocean:continue
                    centre=(option[0]*CELL+CELL/2,option[1]*CELL+CELL/2)
                    gap=math.dist(point,centre)
                    if near is None or gap<near:near=gap;best=option
            if best is not None:return best
        return None

    @staticmethod
    def safe_leg(a, b, avoid):
        """Clear every battery circle; from inside one, only open the range."""
        dx,dy=b[0]-a[0],b[1]-a[1]
        length=dx*dx+dy*dy
        for x,y,radius in avoid:
            start=math.hypot(a[0]-x,a[1]-y)
            t=max(0,min(1,((x-a[0])*dx+(y-a[1])*dy)/length)) if length else 0
            nearest=math.hypot(a[0]+t*dx-x,a[1]+t*dy-y)
            if nearest < min(radius,start)-1e-6:return False
            if start<radius and math.hypot(b[0]-x,b[1]-y)<start-1e-6:return False
        return True

    def search(self,a,b,area=None,avoid=()):
        """Weighted A* between two grid cells; returns the cells from b back to a."""
        frontier=[(0,a)];cost={a:0};parent={};found=False
        blocked=self._blocked;cols,rows=WIDTH//CELL,HEIGHT//CELL
        while frontier:
            _,u=heapq.heappop(frontier)
            if u==b:found=True;break
            base=cost[u]
            near=[zone for zone in avoid if math.hypot(u[0]*CELL+2-zone[0],
                                                       u[1]*CELL+2-zone[1])<zone[2]+CELL*2]
            for dx,dy in ((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)):
                v=(u[0]+dx,u[1]+dy)
                if not 0<=v[0]<cols or not 0<=v[1]<rows or v in blocked:continue
                if area and v!=b and not within([v[0]*CELL+2,v[1]*CELL+2],area):continue
                if dx and dy and ((u[0]+dx,u[1]) in blocked or (u[0],u[1]+dy) in blocked):continue
                if near and not self.safe_leg([u[0]*CELL+2,u[1]*CELL+2],
                                              [v[0]*CELL+2,v[1]*CELL+2],near):continue
                c=base+(1.41421356 if dx and dy else 1)
                if c<cost.get(v,1e18):
                    cost[v]=c;parent[v]=u
                    heapq.heappush(frontier,(c+1.35*math.dist(v,b),v))
        if not found:return []
        chain=[];u=b
        while u!=a:
            chain.append(u);u=parent[u]
        return chain

    def route(self,start,end,area=None,avoid=()):
        """A sea route from start to end, or [] if there is none.

        Pathfinding dominates the simulation's cost, so the grid search is
        weighted — trading a little optimality for a far smaller frontier —
        and its result is cached. Only the raw grid path is cached, never the
        smoothed route: the smoothing depends on exactly where the ship sits,
        so caching it would make the answer depend on who asked first. The
        cache therefore changes nothing but speed, which is what lets a saved
        campaign resume on precisely the course it was on.
        """
        end=self.sea_point(end)
        if any(math.dist(end,(x,y))<min(radius,math.dist(start,(x,y)))-1e-6
               for x,y,radius in avoid):return []
        def clear(a,b):
            if not self.clear(a,b) or not self.safe_leg(a,b,avoid):return False
            if area:
                steps=max(1,math.ceil(math.dist(a,b)/2))
                return all(within([a[0]+(b[0]-a[0])*n/steps,a[1]+(b[1]-a[1])*n/steps],area) for n in range(steps+1))
            return True
        if clear(start,end):return [end]
        a=self.nav_cell(start);b=self.nav_cell(end)
        if a is None or b is None:return []
        key=(a,b,tuple(avoid)) if area is None else None
        cells=self._routes.get(key) if key is not None else None
        if cells is None:
            cells=self.search(a,b,area,avoid)
            if key is not None:self._remember(key,cells)
        if not cells:return []
        points=[end]+[[c[0]*CELL+2,c[1]*CELL+2] for c in cells]
        # Smooth the grid path by skipping to the furthest waypoint still in
        # sight. A ship tucked against a headland may not be able to see any of
        # them; give it one hop to the middle of its own cell, which is open sea
        # by construction, so it can always get out into the channel.
        points.reverse();result=[];current=list(start)
        if points and not clear(current,points[0]):
            escape=[a[0]*CELL+CELL/2,a[1]*CELL+CELL/2]
            if math.dist(current,escape)>.01 and clear(current,escape):
                result.append(escape);current=escape
        while points:
            best=0
            for n in range(len(points)-1,-1,-1):
                if clear(current,points[n]):best=n;break
            if not clear(current,points[best]):return []
            current=points[best];result.append(current);points=points[best+1:]
        return result

    def _remember(self,key,cells):
        if len(self._routes)>8000:self._routes.clear()
        self._routes[key]=list(cells)

    # -- marching ----------------------------------------------------------

    # How many cells a land search may open before it gives up. Natuna is
    # 46,751 square miles, so an unbounded search across the worst case is
    # worth avoiding; in practice a route is found in a fraction of this.
    LAND_LIMIT = 40000
    # How far ahead the smoother may look for a shortcut, and how much
    # dearer a shortcut may be than the ground it replaces before it stops
    # being a shortcut and starts being a worse road.
    SMOOTH_REACH = 32
    SMOOTH_SLACK = 1.06

    def land_step(self,point):
        """The nearest cell a column could actually stand on."""
        x,y=int(point[0]),int(point[1])
        if (x,y) in self._solid:return (x,y)
        for ring in range(1,9):
            for dx in range(-ring,ring+1):
                for dy in (-ring,ring):
                    for cell in ((x+dx,y+dy),(x+dy,y+dx)):
                        if cell in self._solid:return cell
        return None

    def land_route(self,start,end):
        """A way overland from one point to another, or [] if there is none.

        The sea twin of this is `route`, and the shape is the same: a
        weighted A* over a grid, cached, then smoothed by skipping to the
        furthest waypoint still reachable. The differences are all in what
        a step costs.

        Cost comes from the landform's `going` field — biome, slope, river
        and road baked into one number per square mile — so the search
        naturally runs down a road, rounds a mountain, and crosses a river
        at a bridge, without any of those being special-cased here.

        A column cannot swim. Every cell must be on the same landmass as
        the one it started on, which is what makes the sea impassable
        rather than merely expensive, and it is why a unit can never walk
        to another island however close it looks on the chart.
        """
        lf=getattr(self,'landform',None)
        if lf is None:return []
        a=self.land_step(start);b=self.land_step(end)
        if a is None or b is None or a==b:return []
        home=lf.island_at(*a)
        if home is None or lf.island_at(*b)!=home:return []
        key=(a,b)
        smoothed=self._land_paths.get(key)
        if smoothed is not None:
            return [list(p) for p in smoothed]
        cells=self._land_routes.get(key)
        if cells is None:
            cells=self.land_search(a,b,home)
            if len(self._land_routes)>8000:self._land_routes.clear()
            self._land_routes[key]=list(cells)
        if not cells:
            self._land_paths[key]=[]
            return []
        # Smoothing has to respect cost, not merely passability. The sea
        # version skips to the furthest waypoint still in sight, which is
        # right when every mile of water costs the same. Ashore it is
        # exactly wrong: the search finds a road round a mountain and a
        # sight-line smoother then throws it away and walks over the
        # mountain, because the straight line is passable. So a shortcut
        # is only taken when it costs no more than the stretch it
        # replaces.
        # Smoothed from the starting *cell*, not from the exact point the
        # column happens to be standing on, so the answer depends only on
        # the two cells and can be cached beside the search itself.
        #
        # The A* was already cached and the smoothing was not, which made
        # a cache hit nearly as dear as a miss: the pass walks the path
        # with a bounded lookahead, and `walkable` and `land_cost`
        # together came to 276,000 calls in half a simulated day — 27% of
        # the whole tick once the realms had armies ashore to march.
        #
        # What it costs is sub-cell: the column walks to the first
        # waypoint from wherever it is standing, and `a` is the cell it is
        # standing in.
        pts=[list(a)]+[list(c) for c in cells]
        acc=[0.0]
        for p,q in zip(pts,pts[1:]):
            acc.append(acc[-1]+lf.going_at(int(q[0]),int(q[1]))*math.dist(p,q))
        result=[];i=0
        while i<len(pts)-1:
            best=i+1
            # Bounded lookahead: without it this is cubic in the length of
            # the path, and a march across Natuna is three hundred cells.
            for n in range(min(len(pts)-1,i+self.SMOOTH_REACH),i,-1):
                if not self.walkable(pts[i],pts[n],home):continue
                if self.land_cost([pts[i],pts[n]])<=(acc[n]-acc[i])*self.SMOOTH_SLACK:
                    best=n;break
            result.append(pts[best]);i=best
        if len(self._land_paths)>8000:self._land_paths.clear()
        self._land_paths[key]=[list(p) for p in result]
        return result

    def walkable(self,a,b,home):
        """True if a column can march the straight line between two points."""
        lf=self.landform
        steps=max(1,int(math.dist(a,b)))
        for n in range(steps+1):
            t=n/steps
            x=int(a[0]+(b[0]-a[0])*t);y=int(a[1]+(b[1]-a[1])*t)
            if (x,y) not in self._solid or lf.island_at(x,y)!=home:return False
        return True

    def land_search(self,a,b,home):
        """Weighted A* over the going field; returns the cells from a to b."""
        lf=self.landform
        going=lf.going
        if going is None:going=lf.build_going()
        solid=self._solid
        frontier=[(0.0,a)];cost={a:0.0};parent={};found=False;opened=0
        while frontier and opened<self.LAND_LIMIT:
            _f,u=heapq.heappop(frontier)
            opened+=1
            if u==b:found=True;break
            base=cost[u]
            for dx,dy in ((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)):
                v=(u[0]+dx,u[1]+dy)
                if v not in solid:continue
                # No cutting a corner round a headland.
                if dx and dy and ((u[0]+dx,u[1]) not in solid or (u[0],u[1]+dy) not in solid):continue
                if lf.island_at(*v)!=home:continue
                price=going[v[1]*WIDTH+v[0]]
                if price==float('inf'):continue
                c=base+price*(1.41421356 if dx and dy else 1.0)
                if c<cost.get(v,1e18):
                    cost[v]=c;parent[v]=u
                    # The heuristic is the cheapest a mile can possibly be,
                    # so it never over-estimates and the answer stays sound.
                    heapq.heappush(frontier,(c+math.dist(v,b)*0.5,v))
        if not found:return []
        chain=[];u=b
        while u!=a:
            chain.append([u[0],u[1]]);u=parent[u]
        chain.reverse()
        return chain

    def land_cost(self,path):
        """What a finished route costs in cost-miles, for comparing two."""
        lf=self.landform
        total=0.0
        for a,b in zip(path,path[1:]):
            steps=max(1,int(math.dist(a,b)))
            for n in range(1,steps+1):
                t=n/steps
                x=int(a[0]+(b[0]-a[0])*t);y=int(a[1]+(b[1]-a[1])*t)
                total+=lf.going_at(x,y)*math.dist(a,b)/steps
        return total

    def region_at(self,x,y):
        return next((r for r in self.regions if inside((x,y),r['polygon'])),min(self.regions,key=lambda r:math.hypot(r['x']-x,r['y']-y),default=None))

    def land_place(self,x,y):
        """Name a land action after the country it was fought over.

        The sea version names an engagement after the nearest cape,
        strait or shelf, which is right for a fleet action and wrong for
        a column: an infantry fight two miles inland was coming out as
        'Battle off Ziegler Point', named for a headland nobody involved
        could see. The provinces are the names of the ground itself, so
        a land action takes the one it was fought in — and 'of' rather
        than 'off', which is a word for things that happen at sea.
        """
        lf=getattr(self,'landform',None)
        province=lf.province_at(x,y) if lf is not None else None
        if province and province.get('name'):
            return 'of '+province['name']
        # Failing a province — a sandbar, or a board with no landform —
        # fall back on the settlement whose ground this is.
        near=min((s for s in self.sites if s.get('place')),
                 key=lambda s:math.hypot(s['point'][0]-x,s['point'][1]-y),
                 default=None)
        if near is not None and math.hypot(near['point'][0]-x,near['point'][1]-y)<40:
            return 'of '+near['place']
        return self.battle_place(x,y)

    def battle_place(self,x,y):
        """Name an engagement after the closest feature that actually reaches it."""
        best=None;score=None
        for f in self.features:
            reach=f.get('reach',28)
            if not reach:continue
            d=math.hypot(f['x']-x,f['y']-y)/reach
            if d>1:continue
            # Prefer the most specific feature in range; a sea only wins when nothing else is near.
            rank=(f.get('tier',3),-d)
            if score is None or rank>score:score=rank;best=f
        if best:return best.get('preposition','off')+' '+best['name']
        region=self.region_at(x,y)
        return 'of the '+region['name'] if region else f'at {x:.0f} East, {y:.0f} South'
