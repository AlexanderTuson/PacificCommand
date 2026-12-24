"""Persistent formations, patrols, local battles and operational AI."""
from dataclasses import dataclass, field
import math
from geography import within, WIDTH, HEIGHT

MATERIALS = ('Oil', 'Iron', 'Rubber', 'Copper', 'Coal', 'Rice', 'Wheat')

WARSHIPS = ('BB', 'CA', 'CL', 'DD')

PORT_TRADE = {0: 0, 1: 38, 2: 62, 3: 92, 4: 130, 5: 175}
MATERIAL_CARGO = 11.0
MATERIAL_PER_LEVEL = .556
TRADE_INTERVAL = (450, 750)
TRADE_AFLOAT = 12
COASTER_INTERVAL = (420, 900)
COASTER_AFLOAT = 8

MERCHANT_BASE = 7
MERCHANT_PER_PORT = 1.4
MERCHANT_MAX = 24
MERCHANT_REPLACEMENT = (2250.0, 3350.0)
MERCHANT_REPLACEMENT_COST = 110
HINTERLAND_SHARE = .5
OVERDRAFT_LIMIT = 1500.0

@dataclass
class Formation:
    id:int
    name:str
    side:str
    kind:str
    members:list=field(default_factory=list)
    mission:str='Hold'
    destination:list|None=None
    target:int|None=None
    polygon:list=field(default_factory=list)
    waypoints:list=field(default_factory=list)
    leg:int=0
    role:str=''
    home:int|None=None
    desired:int=12
    auto:bool=False
    last_order:float=-999
    shape:str='Screen'
    columns:int=1
    heavy:str='Centre'
    facing:str='Auto'
    flagship:int|None=None   # the ship the force's flag flies in
    campaign:int|None=None
    plan:str=''
    plan_until:float=0.0
    raid_started:float=-1.0
    raid_returning:bool=False
    raid_prizes:int=0
    raid_kills_base:int=0
    withdraw_until:float=0.0
    withdraw_point:list|None=None

@dataclass
class Campaign:
    """A thing the high command is trying to achieve, over weeks."""
    id:int
    side:str
    kind:str                 # Seize / Raid / Hunt / Escort / Rebuild
    name:str
    target:int|None=None     # an island, a sea area, or an enemy force
    forces:list=field(default_factory=list)
    opened:float=0.0
    review:float=0.0
    state:str='Forming'
    priority:float=1.0
    note:str=''
    phase:str='Assembling'
    departed:float|None=None
    staging:int|None=None
    progress_at:float=0.0
    progress:list=field(default_factory=list)
    metrics:dict=field(default_factory=dict)

@dataclass
class Battle:
    id:int
    name:str
    x:float
    y:float
    started:float
    last_action:float
    participants:list=field(default_factory=list)
    category:str='Surface action'
    ended:float|None=None
    events:list=field(default_factory=list)
    forces:dict=field(default_factory=dict)
    final_states:dict=field(default_factory=dict)
    losses:list=field(default_factory=list)
    objectives:list=field(default_factory=list)
    result:str='Ongoing'
    summary:str=''
    announced:bool=False   # whether this one has already interrupted the commander
    damage:dict=field(default_factory=dict)

CAPABILITIES={
 'BB':('Heavy surface combat / bombardment','Heavy guns and durable hull; slower and expensive.','24 knots • 210 hull • range 16 nm • salvo 18.'),
 'CA':('Heavy surface escort','Strong guns and torpedoes; balances speed and durability.','31 knots • 115 hull • range 12 nm • salvo 10 • 8 torpedoes.'),
 'CL':('Fast escort / convoy raider','Affordable cruiser; useful against destroyers and transports.','33 knots • 85 hull • range 10 nm • salvo 7 • 6 torpedoes.'),
 'DD':('Screen / torpedo attack','Fast escort; dangerous at close range but fragile.','34 knots • 55 hull • range 8 nm • salvo 4 • 8 torpedoes.'),
 'AP':('Amphibious landing','Lifts two infantry regiments and lands them to take a base; needs escorts. Takes on fresh regiments at friendly ports.','16 knots • 85 hull • two regiments.'),
 'AK':('Cargo transport','Delivers supplies. Automatic civilian convoys create raiding targets.','14 knots • 80 hull • light defensive guns.'),
}

class Operations:
    def init_operations(self):
        self.formations=[];self.battles=[];self.battle_serial={}
        self.battle_notice=None;self.operation_timer=0
        self.campaigns=[];self.staff_at={side:(0.0 if p.player else self.FIRST_CONFERENCE)
                                         for side,p in self.powers.items()}
        self.fleet_names={side:set() for side in self.powers}
        self.difficulty={}

    CARDINALS=('Northern Force','Southern Force','Eastern Force','Western Force','Centre Force',
               'Van Force','Rear Force','Detached Force')
    PURPOSES=('Expeditionary Force','Invasion Force','Covering Force','Striking Force',
              'Escort Force','Raiding Force','Support Force','Reserve Force','Screening Force',
              'Transport Group','Close Support Group','Bombardment Group')

    def fleet_name(self,side,purpose=''):
        """A name no other force on this side is using."""
        used=self.fleet_names.setdefault(side,set())
        options=[]
        if purpose:options.append(purpose)
        # Name a force for the sea it is going to work in.
        for region in sorted(self.board.regions,key=lambda r:-r['area'])[:14]:
            stem=region['name'].replace(' Sea','').replace(' Shelf','').replace(' Strait','')
            options.append(f'{stem} Fleet')
            options.append(f'{stem} Squadron')
        options+=list(self.CARDINALS)+list(self.PURPOSES)
        # Task force numbers are not consecutive; the staff never explained why.
        options+=[f'Task Force {n}' for n in (11,14,16,17,18,22,31,34,38,39,42,44,51,58,61,77)]
        options+=[f'Task Group {n}.{k}' for n in (16,38,77) for k in (1,2,3,4)]
        for name in options:
            if name not in used:
                used.add(name);return name
        n=2
        while f'Task Force {n}' in used:n+=1
        used.add(f'Task Force {n}');return f'Task Force {n}'

    def release_fleet_name(self,side,name):
        self.fleet_names.setdefault(side,set()).discard(name)

    def members(self,f,alive=True):
        from simulation import Ship
        return [u for uid in f.members if (u:=self.entity(uid)) is not None and (not alive or (u.alive if isinstance(u,Ship) else u.status!='Lost'))]

    def formation_for(self,uid):return next((f for f in self.formations if uid in f.members),None)

    # Screening order: heavies in the middle, transports behind them, escorts outside.
    STATION_RING={'BB':0,'CA':0,'AP':1,'AK':1,'CL':2,'DD':2}
    # How much a hull weighs when deciding who leads a line and who screens.
    WEIGHT={'BB':4,'CA':3,'CL':2,'DD':1,'AP':2,'AK':2}
    SHAPES=('Screen','Line ahead','Line abreast','Convoy','Vanguard','Rearguard')
    BEARINGS={'Auto':None,'North':-90,'North-east':-45,'East':0,'South-east':45,
              'South':90,'South-west':135,'West':180,'North-west':-135}

    def formation_facing(self,ships,point,f=None):
        """Which way the force is pointed: its own choice, or the way it is going."""
        named=self.BEARINGS.get(getattr(f,'facing','Auto')) if f else None
        if named is not None:return math.radians(named)
        cx=sum(s.x for s in ships)/len(ships);cy=sum(s.y for s in ships)/len(ships)
        if math.dist((cx,cy),tuple(point))<2:return 0.0
        return math.atan2(point[1]-cy,point[0]-cx)

    def shaped_stations(self,ships,point,f):
        """Lay a task force out in the shape it has been ordered to keep."""
        shape=getattr(f,'shape','Screen') if f else 'Screen'
        if shape=='Screen' or not ships:return None
        heading=self.formation_facing(ships,point,f)
        ahead=(math.cos(heading),math.sin(heading))
        beam=(-ahead[1],ahead[0])
        heavy=getattr(f,'heavy','Centre')
        order=sorted(ships,key=lambda s:-self.WEIGHT.get(s.kind,1))
        if heavy=='Rear':order.reverse()
        elif heavy=='Centre':
            middle=[];flanks=[]
            for n,s in enumerate(order):(middle if n<2 else flanks).append(s)
            half=len(flanks)//2
            order=flanks[:half]+middle+flanks[half:]
        gap=3.4
        places=[]
        if shape in ('Line ahead','Line abreast'):
            columns=max(1,min(3,getattr(f,'columns',1)))
            per=math.ceil(len(order)/columns)
            for n,s in enumerate(order):
                column,slot=divmod(n,per)
                # Slot 0 leads the column, so the first of the ordering is in front.
                along=((per-1)/2-slot)*gap
                across=(column-(columns-1)/2)*gap*2.2
                if shape=='Line abreast':along,across=across,along
                places.append((s,along,across))
        elif shape=='Convoy':
            # Cargo and troops inside a box, warships ringing them.
            core=[s for s in order if s.kind in ('AP','AK')] or order[:1]
            escort=[s for s in order if s not in core]
            for n,s in enumerate(core):
                column,slot=divmod(n,2)
                places.append((s,(slot-.5)*gap,(column-(len(core)-1)/4)*gap))
            for n,s in enumerate(escort):
                a=math.tau*n/max(1,len(escort))
                radius=7.5+1.1*len(escort)
                places.append((s,math.cos(a)*radius,math.sin(a)*radius))
        else:
            # Vanguard pushes the light ships ahead; rearguard holds them back.
            lead=1 if shape=='Vanguard' else -1
            light=[s for s in order if self.WEIGHT.get(s.kind,1)<=2]
            heavies=[s for s in order if s not in light]
            for n,s in enumerate(heavies):
                places.append((s,-lead*gap*1.4,(n-(len(heavies)-1)/2)*gap*1.6))
            for n,s in enumerate(light):
                places.append((s,lead*gap*2.6,(n-(len(light)-1)/2)*gap*1.9))
        stations={}
        for s,along,across in places:
            spot=[point[0]+ahead[0]*along+beam[0]*across,
                  point[1]+ahead[1]*along+beam[1]*across]
            stations[s.id]=self.berth(spot)
        return stations

    def berth(self,spot):
        """Round a station to open water a ship can get under way from."""
        place=list(spot) if self.board.roomy(spot) else self.board.berth_point(list(spot))
        return [round(place[0],1),round(place[1],1)]

    def gather_stations(self,ships,point,f=None):
        """Assign each ship a berth around one point, in formation if ordered."""
        if f is None:f=self.formation_for(ships[0].id) if ships else None
        shaped=self.shaped_stations(ships,point,f)
        if shaped is not None:return shaped
        stations={}
        rings={}
        for s in ships:rings.setdefault(self.STATION_RING.get(s.kind,2),[]).append(s)
        berth=self.berth
        cx=sum(s.x for s in ships)/len(ships);cy=sum(s.y for s in ships)/len(ships)
        facing=round(math.atan2(cy-point[1],cx-point[0])/(math.pi/4))*(math.pi/4)
        for ring,members in rings.items():
            if ring==0 and len(members)==1:
                stations[members[0].id]=berth(point);continue
            radius=2.5+ring*3.0+.35*len(members)
            members.sort(key=lambda s:s.id)
            for n,s in enumerate(members):
                a=facing+math.tau*n/len(members)+(ring*.5)
                stations[s.id]=berth([point[0]+math.cos(a)*radius,point[1]+math.sin(a)*radius])
        return stations

    def move_group(self,ships,point,manual=True,order='Move',target=None,f=None):
        """Move several ships so they close up on the destination together."""
        stations=self.gather_stations(ships,point,f)
        for s in ships:
            self.order_ships([s.id],order,stations.get(s.id,point),target,manual=manual)
        return len(ships)

    def assign_built_plane(self,plane,requested=None):
        """Honor reinforcement orders, otherwise fill a local squadron of this type."""
        formation=next((f for f in self.formations if f.id==requested and
                        f.side==plane.side and f.kind=='Squadron' and f.role==plane.role),None)
        if formation is None:
            candidates=[f for f in self.formations if f.side==plane.side and
                        f.kind=='Squadron' and f.role==plane.role and f.home==plane.home and
                        len(self.members(f))<f.desired]
            formation=min(candidates,key=lambda f:(len(self.members(f)),f.id),default=None)
        if formation:
            self.assign_member(formation,plane.id)
        else:
            base=self.entity(plane.home)
            formation=self.make_formation([plane.id],f'{plane.role} squadron {1+sum(f.kind=="Squadron" and f.side==plane.side for f in self.formations)}')
            if plane.role=='Fighter' and hasattr(base,'runway'):
                formation.mission='Defend base';formation.target=plane.home
            elif plane.role=='Scout':formation.mission='Reconnaissance'
        if self.mine(plane.side):self.note(f'{plane.name} assigned to {formation.name}.')
        return formation

    def make_formation(self,ids,name=None,kind=None,side=None,gather=True):
        from simulation import Ship
        units=[self.entity(i) for i in ids if self.entity(i)]
        if not units:return None
        side=side or units[0].side;kind=kind or ('Task force' if isinstance(units[0],Ship) else 'Squadron')
        units=[u for u in units if u.side==side and isinstance(u,Ship)==(kind=='Task force') and not getattr(u,'convoy',False)]
        if not units:return None
        role='' if kind=='Task force' else units[0].role
        if role:units=[u for u in units if u.role==role]
        if not name:
            name=(self.fleet_name(side) if kind=='Task force'
                  else f'{kind} {1+sum(g.kind==kind and g.side==side for g in self.formations)}')
        else:self.fleet_names.setdefault(side,set()).add(name)
        f=Formation(self.ident(),name,side,kind,role=role,home=getattr(units[0],'home',None))
        self.formations.append(f)
        for u in units:self.assign_member(f,u.id,gather)
        if kind=='Task force':self.flagship_of(f)
        return f

    def assign_member(self,f,uid,gather=True):
        from simulation import Ship
        unit=self.entity(uid)
        if not unit or getattr(unit,'convoy',False) or unit.side!=f.side or isinstance(unit,Ship)!=(f.kind=='Task force'):return False
        if f.kind=='Squadron' and unit.role!=f.role:return False
        rendezvous=self.formation_position(f) if f.members else None
        self.detach(uid)
        f.members.append(uid)
        self.roster_changed()
        if isinstance(unit,Ship):
            unit.group=f.name
            # Join the group where it is going, not where it was, and close the whole force up.
            goal=f.destination if f.mission in ('Move','Land marines','Supply','Repair') and f.destination else rendezvous
            if goal and gather:
                units=[u for u in self.members(f) if getattr(u,'order','')!='Repair']
                if units and any(math.dist([u.x,u.y],goal)>8 for u in units):self.move_group(units,goal,manual=False)
                else:self.order_ships([uid],'Move',self.board.sea_point(goal),manual=False)
        elif f.home and unit.home!=f.home and unit.status=='Ready':
            self.rebase([uid],f.home)
        return True

    def detach(self,uid):
        from simulation import Ship
        for f in self.formations:
            if uid in f.members:f.members.remove(uid);self.roster_changed()
        unit=self.entity(uid)
        if isinstance(unit,Ship):unit.group='Independent';unit.auto=False

    def formation_position(self,f):
        units=self.members(f)
        if not units:return None
        airborne=[u for u in units if getattr(u,'airborne',False)]
        units=airborne or units
        return [sum(u.x for u in units)/len(units),sum(u.y for u in units)/len(units)]

    def squadron_title(self,kind):
        """Which of the opening squadrons a class belongs to."""
        for title,kinds in self.SQUADRONS:
            if kind in kinds:
                return title
        return 'Escort Squadron'

    def post_to_squadron(self,ship):
        """Post a newly commissioned hull to a force that wants her."""
        from simulation import Ship
        if not isinstance(ship,Ship) or ship.convoy:return None
        if self.formation_for(ship.id) is not None:return None
        mine=[f for f in self.formations
              if f.side==ship.side and f.kind=='Task force']
        pick=None
        if ship.kind=='DD':
            carrying=[f for f in mine
                      if any(s.kind=='AP' for s in self.members(f))]
            short=[f for f in carrying
                   if sum(1 for s in self.members(f) if s.kind in WARSHIPS)
                   < self.LANDING_SCREEN]
            pool=short or mine
            pick=min(pool,key=lambda f:(sum(1 for s in self.members(f)
                                            if s.kind in WARSHIPS),f.id),
                     default=None)
        else:
            title=self.squadron_title(ship.kind)
            named=[f for f in mine if f.name.endswith(title)]
            pick=(min(named,key=lambda f:(len(self.members(f)),f.id))
                  if named else None)
        if pick is None:
            held=self.powers.get(ship.side)
            short=getattr(held,'short','') if held is not None else ''
            name=f'{short} {self.squadron_title(ship.kind)}'.strip()
            return self.make_formation([ship.id],name,side=ship.side,
                                       gather=False)
        self.assign_member(pick,ship.id,gather=False)
        return pick

    def create_default_formations(self):
        for side in self.powers:
            # One task force per starting squadron, in the order they were raised.
            groups=list(dict.fromkeys(s.group for s in self.ships if s.side==side and not s.convoy))
            for group in groups:
                units=[s.id for s in self.ships if s.side==side and s.group==group]
                if units:self.make_formation(units,group,side=side,gather=False)
            homes=sorted({p.home for p in self.planes if p.side==side})
            for home in homes:
                for role in sorted({p.role for p in self.planes if p.home==home}):
                    units=[p.id for p in self.planes if p.home==home and p.role==role and p.side==side]
                    if not units:continue
                    f=self.make_formation(units,f'{role} {len([f for f in self.formations if f.side==side and f.kind=="Squadron"])+1}')
                    base=self.entity(home)
                    if role=='Fighter' and hasattr(base,'runway'):f.mission='Defend base';f.target=home
                    elif role=='Scout':f.mission='Reconnaissance'

    def command_formation(self,f,mission,point=None,target=None):
        f.mission=mission;f.destination=list(point) if point else None;f.target=target;f.last_order=-999
        if mission!='Patrol':f.polygon=[];f.waypoints=[]
        units=self.members(f)
        if f.kind=='Task force':
            if mission=='Move' and point:
                for n,u in enumerate(units):
                    dest=self.board.sea_point([point[0]+(n%3)*3,point[1]+(n//3)*3])
                    self.order_ships([u.id],'Move',dest,manual=False)
            else:self.order_ships([u.id for u in units],mission,point,target,manual=False)
        elif mission in ('Rebase','Defend base'):
            if target:
                count=self.rebase([u.id for u in units],target)
                if count:f.home=target
        elif mission=='Return':
            for p in units:
                if p.airborne:p.mission='Return'
        elif mission.startswith('Strike') or mission=='CAP':
            self.launch([u.id for u in units],mission,point,target)
            for p in units:
                if p.airborne and (mission!='CAP' or p.role=='Fighter') and (not mission.startswith('Strike') or p.role!='Scout'):
                    p.mission=mission;p.destination=list(point);p.target=target

    def patrol(self,f,polygon):
        if f.kind!='Task force' or len(polygon)<3:return False,'Select a task force and draw at least three corners.'
        area=abs(sum(polygon[n][0]*polygon[(n+1)%len(polygon)][1]-polygon[(n+1)%len(polygon)][0]*polygon[n][1] for n in range(len(polygon))))/2
        if area<30:return False,'Patrol area is too small.'
        # Reject land corners rather than silently moving the assigned area.
        points=[list(p) for p in polygon]
        if not all(self.board.water(p) for p in points):return False,'Place patrol corners in navigable water.'
        if not all(self.board.route(points[n],points[(n+1)%len(points)],points) for n in range(len(points))):
            return False,'No safe patrol route fits this polygon. Expand the area or move corners away from shore.'
        f.mission='Patrol';f.polygon=points;f.waypoints=points;f.leg=0;f.last_order=-999
        self.tick_formations(force=True)
        return True,'Patrol assigned. Ships follow navigable routes between the corners.'

    def patrol_area(self,f,region):
        """Patrol a named sea area: a circuit inside it, engaging what turns up."""
        if f.kind!='Task force':return False,'Select a task force first.'
        polygon=[list(p) for p in region['polygon']]
        cx,cy=region['x'],region['y']
        # Pull a ring of waypoints in from the boundary so the circuit stays inside.
        legs=[]
        for k in range(8):
            a=math.tau*k/8
            best=None
            for pull in (.78,.62,.46,.3,.16):
                span=self.area_reach(polygon,cx,cy,a)*pull
                spot=[cx+math.cos(a)*span,cy+math.sin(a)*span]
                if self.board.open_sea(spot) and within(spot,polygon):best=spot;break
            if best:legs.append([round(best[0],1),round(best[1],1)])
        # Drop stations that sit on top of one another in a cramped area.
        route=[]
        for spot in legs:
            if all(math.dist(spot,other)>9 for other in route):route.append(spot)
        if len(route)<3:
            centre=self.board.sea_point([cx,cy])
            route=[centre]
        if not all(self.board.route(route[n],route[(n+1)%len(route)]) for n in range(len(route))):
            return False,f'No navigable circuit fits inside {region["name"]}.'
        f.mission='Patrol';f.polygon=polygon;f.waypoints=route;f.leg=0;f.last_order=-999
        f.destination=None;f.target=None
        self.tick_formations(force=True)
        return True,f'Patrolling {region["name"]}; {len(route)} stations, engaging what is met.'

    def area_reach(self,polygon,cx,cy,angle):
        """How far the area extends from its middle along one bearing."""
        far=0.0
        for p in polygon:
            d=math.hypot(p[0]-cx,p[1]-cy)
            if d<1e-6:continue
            if math.cos(math.atan2(p[1]-cy,p[0]-cx)-angle)>.82:far=max(far,d)
        return far or max((math.hypot(p[0]-cx,p[1]-cy) for p in polygon),default=20)

    def reinforce(self,f):
        if f.kind!='Squadron':return 0,'Select a squadron.'
        home=self.entity(f.home)
        if not home:return 0,'No home base.'
        live=self.members(f);needed=max(0,f.desired-len(live))
        waiting=sum(q.get('formation')==f.id for q in self.build_queue)
        needed=max(0,needed-waiting);count=0
        for p in self.planes:
            if needed<=0:break
            if p.side==f.side and p.role==f.role and p.status=='Ready' and not self.formation_for(p.id) and self.can_base(p,home):
                if p.home==home.id or self.rebase([p.id],home.id):self.assign_member(f,p.id);needed-=1;count+=1
        # Carrier squadrons procure at the nearest operational friendly airfield.
        bases=[i for i in self.islands if i.side==f.side and i.runway>=30]
        base=min(bases,key=lambda i:math.hypot(i.x-home.x,i.y-home.y),default=None)
        if base:
            for _ in range(needed):
                ok,_=self.purchase(f.side,base.id,f.role)
                if not ok:break
                self.build_queue[-1]['formation']=f.id;count+=1
        return count,f'{count} aircraft transferred or ordered; remaining vacancies can be reinforced later.'

    def strike_feasible(self,p,point,recovery=None):
        base=self.entity(recovery or p.home)
        if not base or not self.can_base(p,base):return False
        budget=p.endurance if p.airborne else 160
        minutes=(math.dist([p.x,p.y],point)+math.dist(point,[base.x,base.y]))/(p.speed/60)+20
        return minutes<=budget

    # Categories fought over ground rather than over water.
    ASHORE = ('Land action','Shore bombardment')

    def commit(self,a,b,category='Surface action'):
        if a.side==b.side:return None
        if not self.worth_recording(a,b):return None
        x,y=(a.x+b.x)/2,(a.y+b.y)/2
        nearby=[v for v in self.battles
                if (v.ended is None or self.time-v.ended<self.SAME_BATTLE_WINDOW)
                and (a.id in v.participants or b.id in v.participants
                     or math.hypot(v.x-x,v.y-y)<35)]
        battle=next((v for v in nearby if self.time-v.started<self.MAX_BATTLE_SPAN),None)
        if battle is not None and battle.ended is not None:
            # The same action, picked up again after a lull.
            battle.ended=None;battle.result='Ongoing';battle.final_states={}
            battle.events.append([self.time,'Action resumed.'])
        if battle is None:
            where=(self.board.land_place(x,y) if category in self.ASHORE
                   else self.board.battle_place(x,y))
            stem=('Raid ' if category=='Air raid' else 'Battle ')+where
            number=self.battle_serial.get(stem,0)+1;self.battle_serial[stem]=number
            name=stem if number==1 else f'{stem} — engagement {number}'
            battle=Battle(self.ident(),name,x,y,self.time,self.time,category=category)
            self.battles.append(battle)
            if nearby:battle.announced=True
            if self.mine(a.side) or self.mine(b.side):self.note(name+' has begun.')
            self.chronicle.battle_opened(self,battle)
        battle.last_action=self.time
        for u in (a,b):
            self.credit_battle(u.id,battle.name)
            if u.id not in battle.participants:
                battle.participants.append(u.id)
                kind=u.spec[0] if hasattr(u,'spec') else u.role if hasattr(u,'role') else 'Island garrison'
                # A regiment's health is her strength; a shore's is its garrison.
                health=getattr(u,'hp',None)
                if health is None:health=getattr(u,'strength',getattr(u,'garrison',0))
                battle.forces[str(u.id)]={'name':u.name,'type':kind,'side':u.side,'health':health,'joined':self.time}
        if not battle.announced and self.worth_announcing(battle):
            battle.announced=True
            self.battle_notice=battle.id;self.alert='Battle begun: '+battle.name
        if not battle.events or self.time-battle.events[-1][0]>5:
            battle.events.append([self.time,f'{a.name} engaged {b.name}.'])
        self.chronicle.battle_snapshot(self,battle)
        return battle

    def worth_recording(self,a,b):
        """Is this an engagement, or just a ship firing at scenery?"""
        from simulation import Island
        for one,other in ((a,b),(b,a)):
            if not isinstance(one,Island):continue
            contested=one.capture>0 and one.capture_side==other.side
            if one.battery<=0 and not contested:return False
        return True

    def worth_announcing(self,battle):
        """Does this stop the clock and put a card on the chart?"""
        from simulation import Island
        ships={'Blue':0,'Red':0}
        ours=False
        landing=False
        for key,entry in battle.forces.items():
            unit=self.entity(int(key))
            if self.mine(entry['side']):ours=True
            if isinstance(unit,Island):
                # A beach being fought over, by us or on ground we hold.
                if unit.capture>0 and (self.mine(unit.capture_side) or self.mine(unit.side)):
                    landing=True
            elif entry['side'] in ships:
                ships[entry['side']]+=1
        if not ours:return False
        return landing or bool(ships['Blue'] and ships['Red'])

    SAME_BATTLE_WINDOW=900
    MAX_BATTLE_SPAN=960

    def update_battles(self):
        for b in self.battles:
            if b.ended is None and self.time-b.last_action>25:
                self.finish_battle(b)

    def battle_loss(self,entry):
        unit=self.entity(entry['id'])
        eligible=[b for b in self.battles if b.ended is None and
                  (entry['id'] in b.participants or getattr(unit,'home',None) in b.participants)]
        for b in sorted(eligible,key=lambda b:b.last_action,reverse=True)[:1]:
            if b.ended is not None:continue
            if entry['id'] not in b.participants and getattr(unit,'home',None) not in b.participants:continue
            if entry['id'] not in b.participants:
                b.participants.append(entry['id'])
                b.forces[str(entry['id'])]={'name':entry['name'],'type':entry['type'],'side':entry['side'],'health':100,'joined':self.time}
            if any(v['id']==entry['id'] for v in b.losses):continue
            b.losses.append(dict(entry))
            b.events.append([self.time,f"{entry['side']} {entry['type']} {entry['name']} lost: {entry['cause']}."])

    def finish_battle(self,b):
        if b.ended is not None:return
        b.ended=self.time
        damage={'Blue':0,'Red':0}
        for key,initial in b.forces.items():
            u=self.entity(int(key))
            voyage=self.chronicle.dossiers.get(int(key),{}).get('voyage_outcome',{})
            sunk=any(v['id']==int(key) for v in self.losses)
            hp=getattr(u,'hp',getattr(u,'garrison',0)) if u else voyage.get('health',initial['health'])
            status='Lost' if sunk or hp<=0 else 'Delivered / escaped' if voyage.get('outcome')=='arrived' else 'Survived' if u else 'No longer present'
            b.final_states[key]={'health':hp,'side':u.side if u else initial['side'],'status':status}
            if initial['side'] in damage:damage[initial['side']]+=max(0,initial['health']-hp)
        if b.damage:damage={side:b.damage.get(side,0) for side in damage}
        if b.objectives:
            b.result=b.objectives[-1]['side']+' captured the objective'
        elif abs(damage['Red']-damage['Blue'])<15:b.result='Indecisive engagement'
        else:b.result=('Blue' if damage['Red']>damage['Blue'] else 'Red')+' tactical advantage'
        counts={side:sum(v['side']==side for v in b.forces.values()) for side in ('Blue','Red')}
        lost={side:sum(v['side']==side for v in b.losses) for side in ('Blue','Red')}
        b.summary=(f"{b.category} lasting {b.ended-b.started:.0f} minutes. "
                   f"{counts['Blue']} friendly and {counts['Red']} enemy units or installations participated. "
                   f"Friendly losses: {lost['Blue']}; enemy losses: {lost['Red']}. "
                   f"{b.result}. Tactical advantage reflects recorded damage, not a claim of strategic victory.")
        b.events.append([self.time,'Engagement closed after disengagement. '+b.result+'.'])
        # The signals panel carries your war, not the opponent's housekeeping.
        if any(self.mine(v['side']) for v in b.forces.values()):
            self.note(b.name+' ended: '+b.result+'.')
        self.chronicle.battle_closed(self,b)

    def battle_report(self,b):
        elapsed=max(0,(b.ended if b.ended is not None else self.time)-b.started)
        paragraphs=[b.name,f'Elapsed action time: {int(elapsed//60)} h {int(elapsed%60)} min (operational clock).','SHIPS SUNK']
        sunk=[v for v in b.losses if v.get('category','Ship')=='Ship']
        for v in sunk:
            by=v.get('by')
            paragraphs.append(f"{v['type']} {v['name']} ({v['side']}) — sunk by {by}." if by else f"{v['type']} {v['name']} ({v['side']}) — sunk ({v['cause']}).")
        if not sunk:paragraphs.append('No ships sunk.')
        return paragraphs

    def tick_formations(self,force=False):
        for f in self.formations:
            units=[u for u in self.members(f) if getattr(u,'order','')!='Repair']
            if not units:continue
            if f.kind=='Task force':
                if f.mission!='Patrol' or not f.waypoints:continue
                point=f.waypoints[f.leg%len(f.waypoints)]
                if all(math.dist([s.x,s.y],point)<12 for s in units):
                    f.leg=(f.leg+1)%len(f.waypoints);point=f.waypoints[f.leg];f.last_order=-999
                if force or self.time-f.last_order>10:
                    self.move_group(units,point,manual=False,f=f)
                    f.last_order=self.time
            else:
                for p in units:
                    if p.status=='Ready' and f.home and p.home!=f.home:self.rebase([p.id],f.home)
                if f.mission=='Defend base':
                    home=self.entity(f.target or f.home)
                    if not home or home.side!=f.side:continue
                    threats=[p for p in self.planes if p.side!=f.side and p.airborne and p.id in self.visible[f.side] and math.hypot(p.x-home.x,p.y-home.y)<65]
                    for p in units:
                        if p.status=='Ready' and p.home!=home.id:self.rebase([p.id],home.id)
                    if threats:
                        self.launch([p.id for p in units if p.home==home.id],'CAP',[home.x,home.y])
                    else:
                        for p in units:
                            if p.airborne and p.mission=='CAP':p.mission='Return'
                elif f.role=='Scout':
                    home=self.entity(f.home)
                    if not home:continue
                    for p in units:
                        if p.status=='Ready':
                            a=(self.time/100+p.id)*2.4
                            dest=[max(2,min(WIDTH-2,home.x+math.cos(a)*115)),max(2,min(HEIGHT-2,home.y+math.sin(a)*115))]
                            self.launch([p.id],'Scout',dest)
        self.update_battles()

    def delete_formation(self,f):
        if f not in self.formations:return False
        for uid in f.members[:]:self.detach(uid)
        for o in self.officers:
            if o.formation==f.id:
                o.formation=None;o.ship=None
                for entry in o.commands:
                    if entry['to'] is None:entry['to']=self.time
                o.history.append({'time':self.time,'text':f'Hauled down {o.his} flag; {f.name} dissolved.'})
        self.release_fleet_name(f.side,f.name)
        self.formations.remove(f)
        return True

    def resolve_convoy(self,ship,arrived):
        if ship.convoy_resolved:return
        ship.convoy_resolved=True
        base=self.entity(ship.convoy_destination)
        self.chronicle.convoy(self,ship,'arrived' if arrived else 'lost',base)
        for c in self.campaigns_of(ship.side):
            if ship.id in c.metrics.get('protected_voyages',[]):
                metric='deliveries' if arrived else 'convoys_lost'
                c.metrics[metric]=c.metrics.get(metric,0)+1
        if arrived:
            if base and self.trades_with(ship.side,base.side):
                base.supplies+=max(0.0,ship.cargo)
                share=ship.split if ship.consignee else 1.0
                other=ship.consignee if self.is_power(ship.consignee) else ''
                if ship.material:
                    landed=ship.material_amount
                    self.stock[ship.side][ship.material]=(
                        self.stock[ship.side].get(ship.material,0.0)+landed*share)
                    if other:
                        self.stock[other][ship.material]=(
                            self.stock[other].get(ship.material,0.0)
                            +landed*(1.0-share))
                    if self.mine(ship.side):
                        self.note(f'{ship.name} worked {base.name}: '
                                  f'{landed*share:.0f} tons of '
                                  f'{ship.material.lower()} into the stockpile '
                                  f'({self.stock[ship.side][ship.material]:.0f} in hand)'
                                  +(f'; {self.power_name(other)} takes '
                                    f'{landed*(1.0-share):.0f}.' if other else '.'))
                    elif other and self.mine(other):
                        self.note(f'{self.power_name(ship.side)} landed a cargo at '
                                  f'{base.name}: our share is '
                                  f'{landed*(1.0-share):.0f} tons of '
                                  f'{ship.material.lower()}.')
                elif ship.trade_value:
                    paid=ship.trade_value*self.tuning['trade_credits']
                    self.money[ship.side]+=paid*share
                    if other:
                        self.money[other]=self.money.get(other,0.0)+paid*(1.0-share)
                    if self.mine(ship.side):
                        self.note(f'{ship.name} brought back {ship.goods.lower()} from {base.name}: '
                                  f'{paid*share:.0f} credits'
                                  +(f', with {paid*(1.0-share):.0f} to '
                                    f'{self.power_name(other)}.' if other else '.'))
                    elif other and self.mine(other):
                        self.note(f'{self.power_name(ship.side)} lifted '
                                  f'{ship.goods.lower()} from {base.name}: our share '
                                  f'is {paid*(1.0-share):.0f} credits.')
                else:
                    self.note(f'{ship.side} convoy {ship.name} arrived at {base.name} '
                              f'({base.supplies:.0f} tons in hand).')
        else:
            loss=180+ship.trade_value*self.tuning['trade_credits']
            self.lose_merchantman(ship.side)
            self.money[ship.side]=max(-OVERDRAFT_LIMIT,
                                      self.money.get(ship.side,0.0)-loss)
            if base is not None and base.side==ship.side:
                base.convoy_wait=max(base.convoy_wait,
                                     self.time+self.rng.uniform(*TRADE_INTERVAL))
                base.supplies=max(0,base.supplies-40);base.battery=max(0,base.battery-4)
                self.note(f'{ship.side} convoy lost: {loss:.0f} credits and a bottom off the '
                          f'register; {base.name} short of stores and its battery disrupted.')
            else:
                self.note(f'{ship.side} convoy lost: {loss:.0f} credits and a bottom off '
                          'the register.')
            if self.mine(ship.side) and self.money[ship.side]<0:
                self.note(f'The treasury is overdrawn by {-self.money[ship.side]:.0f} credits. '
                          'Nothing can be ordered until it is in hand again.')

    # -- the merchant register ---------------------------------------------

    def merchant_cap(self,side):
        """How many bottoms this economy can keep on the register."""
        ports=sum(1 for i in self.islands
                  if i.side==side and i.naval and i.level>=1)
        held=self.powers.get(side)
        scale=min(1.0,held.scale) if held is not None else 1.0
        return max(1,int(min(MERCHANT_MAX,
                             (MERCHANT_BASE+ports*MERCHANT_PER_PORT)*scale)))

    def merchant_free(self,side):
        """Bottoms on the register with nothing in them."""
        afloat=sum(1 for s in self.ships
                   if s.convoy and s.alive and not s.convoy_resolved and s.side==side)
        return self.merchant_pool[side]-afloat

    def lose_merchantman(self,side):
        self.merchant_pool[side]=max(1,self.merchant_pool[side]-1)

    def tick_merchants(self):
        """Make good the hulls the enemy has taken, slowly and at a price."""
        for side in self.powers:
            cap=self.merchant_cap(side)
            self.merchant_pool.setdefault(side,cap)
            self.merchant_yard.setdefault(side,0.0)
            if self.merchant_pool[side]>=cap:
                self.merchant_yard[side]=0.0
                continue
            if not self.merchant_yard[side]:
                short=cap-self.merchant_pool[side]
                held=self.powers.get(side)
                weight=max(.25,held.scale if held is not None else 1.0)
                wait=self.rng.uniform(*MERCHANT_REPLACEMENT)/(1+.35*(short-1))/weight
                self.merchant_yard[side]=self.time+wait
                continue
            if self.time<self.merchant_yard[side]:continue
            cost=MERCHANT_REPLACEMENT_COST
            if not self.mine(side) and self.money.get(side,0.0)<cost:continue
            self.merchant_yard[side]=0.0
            self.money[side]-=cost
            self.merchant_pool[side]+=1
            if self.mine(side):
                self.note(f'A replacement merchantman joins the register for {cost} credits: '
                          f'{self.merchant_pool[side]} bottoms of {cap}.')

    # Merchant hulls are chartered, not commissioned, and carry trade names.
    MERCHANT_PREFIX=('Bintang','Cahaya','Harapan','Kencana','Mutiara','Nusantara','Permata',
                     'Samudera','Sinar','Teluk','Tunas','Wijaya','Anugerah','Bahari','Delima',
                     'Gemilang','Indah','Jaya','Karunia','Lestari','Makmur','Nirwana','Pelita',
                     'Rahayu','Sejahtera','Tanjung','Usaha','Wanita')
    MERCHANT_STEM=('Maru','Star','Trader','Carrier','Pioneer','Merchant','Venture','Prospect',
                   'Enterprise','Endeavour','Progress','Fortune','Mariner','Voyager')

    def merchant_name(self):
        used={s.name for s in self.ships}|{l['name'] for l in self.losses}
        for _ in range(60):
            name=f'{self.rng.choice(self.MERCHANT_PREFIX)} {self.rng.choice(self.MERCHANT_STEM)}'
            if name not in used:return name
        return f'Merchant {self.next_id}'

    def sail_convoy(self,side,source,dest,cargo=110,trade=0,goods='',material='',
                    amount=0,consignee='',split=1.0):
        """Charter a hull and send it."""
        if self.merchant_free(side)<=0:return None
        start=self.board.sea_point(source.anchor)
        if not self.board.route(start,dest.anchor):return None
        ship=self.add_ship(self.merchant_name(),'AK',side,'Civilian convoy',*start,airwing=False,base=source)
        ship.convoy=True;ship.convoy_destination=dest.id;ship.cargo=cargo
        ship.trade_value=trade;ship.goods=goods
        ship.material=material;ship.material_amount=amount
        ship.consignee=consignee;ship.split=max(0.0,min(1.0,split))
        self.order_ships([ship.id],'Move',dest.anchor,manual=False)
        if self.mine(side):
            if material:
                self.note(f'{ship.name} sailed for {dest.name} to work the '
                          f'{material.lower()}: {amount:.0f} tons into the stockpile '
                          'if she makes the passage.')
            elif trade:
                self.note(f'{ship.name} sailed for {dest.name} to lift '
                          f'{goods.lower()}, worth {trade} credits if she gets through.')
            else:
                self.note(f'{ship.name} sailed {source.name} for {dest.name} with {cargo:.0f} tons. '
                          'Merchant shipping moves without orders from you.')
        return ship

    def home_port(self,side):
        """Where a power's trade is landed: a headquarters, or a capital."""
        return next((i for i in self.islands
                     if i.side==side and i.capital and i.naval),
                    next((i for i in self.islands
                          if i.side==side and i.level>=3),None))

    def trade_value(self,island):
        """What one cargo from this harbour is worth when it is landed."""
        if not island.resource:return 0
        return PORT_TRADE.get(island.level,0)

    def PORT_TRADE_NEXT(self,island):
        """What a cargo would be worth with the harbour one level better."""
        return PORT_TRADE.get(min(5,island.level+1),0)

    def tick_trade(self):
        """Run the sector's trade: a sailing to every harbour that produces."""
        for side in self.powers:
            home=self.home_port(side)
            if home is None:continue
            inbound={s.convoy_destination for s in self.ships
                     if s.convoy and s.alive and not s.convoy_resolved and s.side==side}
            afloat=sum(1 for s in self.ships
                       if s.convoy and s.alive and not s.convoy_resolved
                       and s.side==side and (s.trade_value or s.material))
            if afloat>=TRADE_AFLOAT:continue
            working=sum(1 for s in self.ships
                        if s.convoy and s.alive and not s.convoy_resolved
                        and s.side==side and s.consignee)
            lanes=len(self.pacts_of(side))
            plan=self.procurement_plan.get(side,{})
            need=dict(self.material_shortfall(side,plan['item'])) if plan.get('item') and self.time<plan.get('until',0) else {}
            ports=sorted(self.islands,key=lambda i:-max((need.get(e['resource'],0) for e in i.exports),default=0)) if need else self.islands
            ports=([i for i in ports if i.side==side]
                   +[i for i in ports if i.side!=side])
            self.work_hinterland(side,home)
            for island in ports:
                if island is home or not island.resource:continue
                if island.side!=side and working>=lanes:continue
                share=1.0 if island.side==side else self.pact_share(side,island.side)
                if share is None:continue
                if self.time<max(island.trade_at,island.convoy_wait):continue
                if island.id in inbound:continue
                island.trade_at=self.time+self.rng.uniform(*TRADE_INTERVAL)
                if island.exports:
                    pick=(max(island.exports,key=lambda e:need.get(e['resource'],0))
                          if need and island.export_turn%3!=2 and any(need.get(e['resource'],0)>0 for e in island.exports)
                          else island.exports[island.export_turn%len(island.exports)])
                    island.resource=pick['resource']
                abroad=island.side if island.side!=side else ''
                if island.resource in MATERIALS:
                    sailed=self.sail_convoy(side,home,island,cargo=0,
                                     material=island.resource,
                                     amount=self.material_yield(side,island),
                                     consignee=abroad,split=share)
                else:
                    value=self.trade_value(island)
                    if value<=0:continue
                    sailed=self.sail_convoy(side,home,island,cargo=0,
                                     trade=value,goods=island.resource,
                                     consignee=abroad,split=share)
                if sailed:island.export_turn+=1
                break

    def work_hinterland(self,side,home):
        """Book the seat of government's own produce, carried overland."""
        if not home.resource or self.time<home.trade_at:return
        home.trade_at=self.time+self.rng.uniform(*TRADE_INTERVAL)
        if home.exports:
            pick=home.exports[home.export_turn%len(home.exports)]
            home.resource=pick['resource']
        home.export_turn+=1
        if home.resource in MATERIALS:
            landed=self.material_yield(side,home)*HINTERLAND_SHARE
            self.stock[side][home.resource]=(
                self.stock[side].get(home.resource,0.0)+landed)
        else:
            value=self.trade_value(home)
            if value<=0:return
            self.money[side]=self.money.get(side,0.0)+(
                value*self.tuning['trade_credits']*HINTERLAND_SHARE)

    def material_yield(self,side,island,level=None):
        """Tons of a strategic material one completed sailing brings in."""
        rating=island.level if level is None else min(5,max(0,level))
        base=MATERIAL_CARGO*(1+rating*MATERIAL_PER_LEVEL)
        return base*self.tuning['material_yield']

    def tick_convoys(self):
        for ship in self.ships[:]:
            if not ship.convoy or not ship.alive or ship.convoy_resolved:continue
            base=self.entity(ship.convoy_destination)
            if not base or not self.trades_with(ship.side,base.side):
                self.note(f'{ship.name} recalled after its destination changed ownership.')
                self.chronicle.convoy(self,ship,'recalled',base)
                ship.convoy_resolved=True;self.ships.remove(ship);continue
            if math.dist([ship.x,ship.y],base.anchor)<5:
                self.resolve_convoy(ship,True);self.ships.remove(ship)
        for side in self.powers:
            if self.time<self.convoy_at.setdefault(side,self.time):continue
            self.convoy_at[side]=self.time+self.rng.uniform(*COASTER_INTERVAL)
            afloat=sum(1 for s in self.ships
                       if s.convoy and s.alive and not s.convoy_resolved
                       and s.side==side and not (s.trade_value or s.material))
            if afloat>=COASTER_AFLOAT:continue
            bases=[i for i in self.islands if i.side==side and i.level>=1]
            if len(bases)<2:continue
            sources=[b for b in bases if b.supplies>350]
            needs=[b for b in bases if b.supplies<900]
            if not sources or not needs:continue
            source=self.rng.choice(sources)
            destinations=[b for b in needs if b is not source]
            if not destinations:continue
            dest=self.rng.choice(destinations)
            cargo=min(self.rng.choice([70,90,110,140]),source.supplies-300,900-dest.supplies)
            if cargo<40:continue
            if self.sail_convoy(side,source,dest,cargo=cargo):source.supplies-=cargo

    def tick_logistics(self):
        """Keep the bases fed without the commander having to think about it."""
        for side in self.powers:
            if self.time<self.logistics_at.setdefault(side,self.time):continue
            self.logistics_at[side]=self.time+self.rng.uniform(260,460)
            owned=[i for i in self.islands if i.side==side]
            if len(owned)<2:continue
            # A harbour already expecting a delivery is not short twice over.
            inbound={s.convoy_destination for s in self.ships
                     if s.convoy and s.alive and not s.convoy_resolved and s.side==side}
            short=sorted([i for i in owned if i.supplies<240 and i.id not in inbound
                          and i.level>=1 and self.time>=i.convoy_wait],
                         key=lambda i:i.supplies)
            # Three runs a pass at most: the staff can only charter so much.
            for need in short[:3]:
                sources=[i for i in owned if i is not need and i.supplies>280 and i.level>=2]
                if not sources:break
                source=min(sources,key=lambda i:math.dist(i.anchor,need.anchor))
                load=min(190.0,(source.supplies-220)*.6)
                if load<50:continue
                ship=self.sail_convoy(side,source,need,cargo=round(load))
                if ship is None:continue
                source.supplies-=load
                if self.mine(side):
                    self.note(f'Supply run ordered: {source.name} to {need.name} '
                              f'({need.supplies:.0f} tons in hand there).')


    TRANSPORTS=3

    NAVAL_BANDS=(
        (8,{'BB':(1,1),'CA':(1,3),'CL':(2,4),'DD':(4,7)}),
        (7,{'BB':(1,1),'CA':(1,3),'CL':(2,4),'DD':(4,6)}),
        (5,{'BB':(1,1),'CA':(1,2),'CL':(2,3),'DD':(3,6)}),
        (4,{'BB':(1,1),'CA':(1,2),'CL':(1,3),'DD':(3,5)}),
        (3,{'BB':(1,1),'CA':(0,2),'CL':(1,3),'DD':(2,5)}),
        (2,{'BB':(1,1),'CA':(0,1),'CL':(1,2),'DD':(2,4)}),
        (0,{'BB':(1,1),'CA':(0,1),'CL':(1,2),'DD':(2,4)}),
    )

    NAVAL_CHARACTER={
        'Battle fleet':  {'BB':2.6,'CA':2.0,'CL':1.0,'DD':1.2,'AP':0.8},
        'Cruiser navy':  {'BB':1.0,'CA':2.4,'CL':2.4,'DD':1.4,'AP':0.8},
        'Flotilla':      {'BB':0.7,'CA':0.9,'CL':1.6,'DD':3.0,'AP':1.0},
        'Expeditionary': {'BB':1.2,'CA':1.2,'CL':1.3,'DD':1.6,'AP':2.2},
    }

    def seats_held(self,side):
        return sum(1 for i in self.islands if i.side==side)

    def naval_band(self,side):
        """The band this country's ground puts it in."""
        seats=self.seats_held(side)
        return next(row for floor,row in self.NAVAL_BANDS if seats>=floor)

    def roll_within(self,lo,hi,weight):
        """A count inside its band, leaning the way the realm leans."""
        if hi<=lo:return lo
        lean=max(0.0,min(1.0,(weight-0.7)/2.3))
        pos=(self.rng.random()+lean)/2.0
        return lo+int(round(pos*(hi-lo)))

    def roll_fleet(self,side):
        """This realm's opening order of battle, drawn for this campaign."""
        band=self.naval_band(side)
        taste=self.naval_character(side)
        want={kind:self.roll_within(lo,hi,taste.get(kind,1.0))
              for kind,(lo,hi) in band.items()}
        want['AP']=self.TRANSPORTS
        return want

    def naval_character(self,side):
        held=self.powers.get(side)
        name=getattr(held,'navy','') if held is not None else ''
        return self.NAVAL_CHARACTER.get(name,
                                        self.NAVAL_CHARACTER['Cruiser navy'])


    def ai_purchase(self):
        """Every staff in the sector orders hulls, each to its own taste."""
        for side in self.staff_order():
            if not self.automatic(side):continue
            self.buy_hulls(side)

    SAVING_PATIENCE=6*1440.0

    def fleet_shape(self,side):
        """What this navy is trying to look like, as shares of itself."""
        taste=self.naval_character(side)
        total=sum(taste.values()) or 1.0
        return {kind:weight/total for kind,weight in taste.items()}

    def next_hull(self,side,counts):
        """The class this navy most wants laid down next."""
        shape=self.fleet_shape(side)
        afloat=sum(counts.values())+1
        return max(shape,key=lambda kind:shape[kind]*afloat-counts.get(kind,0))

    def cheaper_than(self,item,barred=None):
        """Hull classes a staff might settle for, heaviest first."""
        from simulation import CATALOG
        ceiling=CATALOG[item][0]
        return sorted((k for k in ('BB','CA','CL','DD')
                       if k not in (item,barred) and CATALOG[k][0]<ceiling),
                      key=lambda k:-CATALOG[k][0])

    def buy_hulls(self,side):
        bases=[i for i in self.islands if i.side==side and self.can_build_at(side,i)]
        if not bases:return
        ships=[s for s in self.ships if s.side==side and s.alive and not s.convoy]
        for base in sorted(bases,key=lambda b:sum(q['base']==b.id for q in self.build_queue)):
            if sum(q['base']==base.id for q in self.build_queue)>=4:continue
            queued=[q['item'] for q in self.build_queue if q['side']==side]
            counts={kind:sum(s.kind==kind for s in ships)+queued.count(kind)
                    for kind in ('AP','DD','CL','CA','BB')}
            screen=sum(1 for s in ships if s.kind!='AP')
            if counts['AP']<self.TRANSPORTS and screen>=self.LANDING_SCREEN:
                ok,_why=self.yard_purchase(side,base.id,'AP')
                if ok:continue
            plan=self.procurement_plan.get(side,{})
            if plan.get('item') and any(q['item']==plan['item'] and q['side']==side
                                        for q in self.build_queue):
                plan={};self.procurement_plan[side]=plan
            if plan.get('item') and self.time>=plan.get('until',0):
                self.chronicle.record(self.time,'procurement_reservation_expired',
                                      side=side,item=plan['item'])
                plan={'gave_up':plan['item'],
                      'retry_at':self.time+self.SAVING_PATIENCE}
                self.procurement_plan[side]=plan
            item=plan.get('item') or self.next_hull(side,counts)
            ok,reason=self.yard_purchase(side,base.id,item)
            if not ok and self.time<plan.get('retry_at',0):
                for fallback in self.cheaper_than(item,plan.get('gave_up')):
                    ok,reason=self.yard_purchase(side,base.id,fallback)
                    if ok:item=fallback;break
            if ok:
                if plan.get('item'):
                    self.chronicle.record(self.time,'procurement_fulfilled',
                                          side=side,item=item,base=base.id)
                self.procurement_plan[side]={
                    k:plan[k] for k in ('gave_up','retry_at') if k in plan}
                continue
            if not plan.get('item') and self.time>=plan.get('retry_at',0):
                self.procurement_plan[side]={'item':item,'opened':self.time,
                                             'until':self.time+self.SAVING_PATIENCE,
                                             'reason':reason}
                self.chronicle.record(self.time,'procurement_plan',side=side,
                                      item=item,
                                      shortfall=self.material_shortfall(side,item))
                continue
            if reason!=plan.get('reason'):
                plan['reason']=reason
                self.chronicle.record(self.time,'procurement_blocked',side=side,
                                      item=item,reason=reason)

    def yard_purchase(self,side,base_id,item):
        """A hull, bought out of what is left after the army's share."""
        from simulation import CATALOG
        if item!='AP':
            cost=round(CATALOG[item][0])
            if self.money.get(side,0)-cost<self.army_reserve(side):
                return False,'Held back for the army.'
        return self.purchase(side,base_id,item)

    def spare_admiral(self,side):
        """A flag officer without a force, raising one if the list is bare."""
        free=[o for o in self.officers
              if o.side==side and o.available and o.flag and o.formation is None]
        if free:return max(free,key=lambda o:o.seniority)
        return self.raise_officer(side,'Rear Admiral')

    def staff_formation(self,f,side):
        """A force the staff raised answers to the staff."""
        if f is None:return f
        if self.automatic(side) or any(o.auto for o in self.formations
                              if o.side==side and o.kind=='Task force' and o is not f):
            f.auto=True
        return f

    def ai_organise(self,side):
        """New hulls form a local reserve; old offensive missions cannot claim them."""
        reserve=[s for s in self.ships if s.side==side and s.alive and not s.convoy
                 and not self.formation_for(s.id) and s.order!='Repair']
        if not reserve:return
        for ship in reserve:
            home=self.staging_base(side,[ship.x,ship.y])
            if home is None:continue
            host=next((f for f in self.formations if f.side==side and f.kind=='Task force'
                       and f.mission=='Assemble' and f.home==home.id
                       and 0<len(self.members(f))<8),None)
            if host is None:
                host=self.staff_formation(self.make_formation([ship.id],
                     self.fleet_name(side,'Reserve Force'),gather=False),side)
                if host is None:continue
                host.mission='Assemble';host.home=home.id
                self.assign_admiral(host,self.spare_admiral(side))
            else:self.assign_member(host,ship.id,gather=False)
            self.order_ships([ship.id],'Move',home.anchor,manual=False)

    def operational_ai(self):
        """Run the opponent: staff conference on a slow clock, then orders."""
        for side in self.staff_order():
            bases=[i for i in self.islands if i.side==side and i.level>=1]
            if not bases:continue
            driven=self.automatic(side) or any(f.auto and f.kind=='Task force' and self.members(f)
                                      for f in self.formations if f.side==side)
            for f in self.formations:
                if f.side==side and f.raid_returning and (self.automatic(side) or f.auto):
                    self.return_raider(f)
            if driven:
                self.reconstitute_forces(side)
                self.ai_organise(side)
                self.defend_threatened_ports(side)
            conference=driven and self.time>=self.staff_at.get(side,0)
            if conference:
                self.staff_at[side]=self.time+self.THINK_EVERY
                self.think(side)
            if driven:
                self.run_army(side,buying=conference and side in self.army_sides)
            self.send_to_dock(side,bases)
            self.run_campaigns(side)

    def send_to_dock(self,side,bases):
        """Pull a ship out when she can no longer fight — but not mid-action."""
        for f in self.formations:
            if f.side!=side or f.kind!='Task force':continue
            if not self.automatic(side) and not f.auto:continue
            units=self.members(f)
            if not units:continue
            pos=self.formation_position(f)
            base=min(bases,key=lambda i:math.dist(pos,[i.x,i.y]))
            engaged=any(s.firing is not None for s in units)
            eye=self.command_style(f)['detach']
            for s in units:
                share=s.hp/max(1,s.max_hp)
                spent=share<.22*eye or s.ammo<6
                worn=share<.55*eye or s.ammo<14
                if spent or (worn and not engaged):
                    self.order_ships([s.id],'Repair',target=base.id,manual=False)

