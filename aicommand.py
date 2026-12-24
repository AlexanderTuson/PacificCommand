"""The thinking part of the opponent: campaigns, plans and doctrine."""
import math

from operations import Campaign

WARSHIPS = ('BB', 'CA', 'CL', 'DD')
RAIDER_WORTH = {'BB': 0, 'CA': 3.0, 'CL': 2.0, 'DD': .7, 'AP': 0, 'AK': 0}


class HighCommand:
    """Campaign-level thinking, mixed into the World."""

    THINK_EVERY = 240.0
    FIRST_CONFERENCE = 600.0
    PLAN_HOLD = 24.0          # minutes a battle plan is held before review

    FORCE_MARGIN = 1.5
    MAX_CAMPAIGNS = 3
    REGRET = 4320.0
    HUNT_TERM = 7200.0

    # -- reading the war -------------------------------------------------

    def belongs_to_enemy(self,side,uid):
        """Is the hull on this contact flown by somebody we are fighting?"""
        ship=self.entity(uid)
        return ship is not None and self.at_war(side,getattr(ship,'side',''))

    def remembered_enemy_power(self,side):
        memory={uid:c for uid,c in
                getattr(self,'enemy_memory',{}).get(side,{}).items()
                if self.belongs_to_enemy(side,uid)}
        total=0.0
        for c in memory.values():
            age=max(0,self.time-c[2]);observed=c[4];maximum=c[5] if len(c)>5 else observed
            possible=min(maximum,observed+age*.005)
            confidence=max(.35,1-age/20000)
            total+=possible*confidence
        return total

    def war_picture(self, side):
        """What the staff believes, as of now."""
        enemies = self.enemies_of(side)
        own = [s for s in self.ships if s.side == side and s.alive and not s.convoy]
        warships = [s for s in own if s.kind in WARSHIPS]
        seen = [c for uid, c in self.contacts[side].items()
                if self.time-c[2] < 240]
        hostile = [c for uid, c in self.contacts[side].items()
                   if self.time-c[2] < 240 and self.belongs_to_enemy(side, uid)]
        enemy_power = sum(c[4] for c in hostile if c[3] in WARSHIPS)
        raiders = [c for c in hostile if c[3] in WARSHIPS]
        mine = [i for i in self.islands if i.side == side]
        theirs = [i for i in self.islands if i.side in enemies]
        loose = [i for i in self.islands if i.naval
                 and i.side != side and i.side not in enemies]
        traders = [s for s in self.ships if s.side == side and s.alive and s.convoy]
        # Our shipping that an enemy warship has been seen within reach of.
        exposed = [t for t in traders
                   if any(math.dist([t.x, t.y], [c[0], c[1]]) < 70 for c in raiders)]
        return {
            'power': sum(s.hp for s in warships),
            'enemy': max(200.0, enemy_power, self.remembered_enemy_power(side)),
            'warships': warships,
            'transports': [s for s in own if s.kind == 'AP' and s.hold],
            'mine': mine, 'theirs': theirs, 'loose': loose,
            'enemies': enemies,
            'traders': traders, 'exposed': exposed,
            'contacts': seen, 'raiders': raiders,
            'enemy_trade': [c for c in self.contacts[side].values()
                            if self.time-c[2] < 240 and c[3] == 'AK'],
        }

    # -- campaigns -------------------------------------------------------

    def campaigns_of(self, side):
        return [c for c in self.campaigns if c.side == side and c.state
                not in ('Won', 'Abandoned', 'Completed')]

    def open_campaign(self, side, kind, target, priority, note=''):
        campaign = Campaign(id=self.ident(), side=side, kind=kind,
                            name=self.campaign_name(side, kind), target=target,
                            opened=self.time, review=self.time+self.THINK_EVERY*4,
                            priority=priority, note=note)
        self.campaigns.append(campaign)
        return campaign

    DOCTRINE = {
        'Great':      ('Rebuild', 'Raid', 'Escort', 'Seize', 'Hunt', 'Defend'),
        'Middle':     ('Rebuild', 'Raid', 'Escort', 'Seize', 'Defend'),
        'Small':      ('Rebuild', 'Escort', 'Seize', 'Defend'),
        'City state': ('Rebuild', 'Escort', 'Seize', 'Defend'),
    }
    # Tiers whose landings go no further than their own landmass.
    HOME_GROUND = ('Small', 'City state')

    def doctrine(self, side):
        """The campaigns this country's staff is willing to open."""
        held = self.powers.get(side)
        tier = held.tier if held is not None else 'Great'
        return self.DOCTRINE.get(tier, self.DOCTRINE['Great'])

    def may_open(self, side, kind):
        return kind in self.doctrine(side)

    def home_ground_only(self, side):
        """Whether this staff's landings stay on its own island."""
        held = self.powers.get(side)
        return held is not None and held.tier in self.HOME_GROUND

    def regretted(self, side, kind, target):
        """True if this exact objective was given up recently."""
        for c in self.campaigns:
            if (c.side == side and c.kind == kind and c.target == target
                    and c.state == 'Abandoned'
                    and self.time-c.opened < self.REGRET):
                return True
        return False

    def committed(self, side):
        """Campaigns that are actually consuming the fleet's attention."""
        return [c for c in self.campaigns_of(side) if c.kind != 'Rebuild']

    CAMPAIGN_WORDS = {
        'Seize': ('Landfall', 'Anvil', 'Keystone', 'Beachhead', 'Foothold', 'Harrow'),
        'Raid': ('Seawolf', 'Longshore', 'Driftnet', 'Cormorant', 'Reaper', 'Shearwater'),
        'Hunt': ('Deadlight', 'Bloodhound', 'Fetterlock', 'Thunderhead', 'Gauntlet'),
        'Escort': ('Watchman', 'Lanyard', 'Shepherd', 'Bulwark', 'Safe Passage'),
        'Rebuild': ('Husbandry', 'Reprieve', 'Forge'),
    }

    def campaign_name(self, side, kind):
        used = {c.name for c in self.campaigns
                if c.state not in ('Won', 'Abandoned', 'Completed')}
        for word in self.CAMPAIGN_WORDS.get(kind, ('Endeavour',)):
            if f'Operation {word}' not in used:
                return f'Operation {word}'
        n = 2
        while f'Operation {kind} {n}' in used:
            n += 1
        return f'Operation {kind} {n}'

    def think(self, side):
        """A staff conference: what are we trying to do?"""
        picture = self.war_picture(side)
        self.campaigns = [c for c in self.campaigns
                          if c.state not in ('Won', 'Abandoned', 'Completed')
                          or self.time-c.opened < 20000]
        live = self.campaigns_of(side)
        for campaign in live:
            self.review_campaign(campaign, picture)
        live = self.campaigns_of(side)
        kinds = {c.kind for c in live}
        ratio = picture['power']/picture['enemy']

        if ratio < .45 and len(picture['warships'])<4 and 'Rebuild' not in kinds:
            self.open_campaign(side, 'Rebuild', None, 3.0,
                               'Concentrate at the fleet base and refuse action.')
            kinds.add('Rebuild')
        elif ratio>.75 or (len(picture['warships'])>=4 and any(
                f.side==side and self.force_ready(f) for f in self.formations)):
            for campaign in live:
                if campaign.kind == 'Rebuild':
                    campaign.state = 'Won'

        raiding = [c for c in live if c.kind == 'Raid']
        want_raids = 1 if ratio > .9 else 2
        room = len(self.committed(side)) < self.MAX_CAMPAIGNS
        landing_wanted = (not any(c.kind == 'Seize' for c in live)
                          and bool(picture['transports'])
                          and self.may_open(side, 'Seize')
                          and self.landing_party(side))
        raid_room = (len(self.committed(side))
                     < self.MAX_CAMPAIGNS-(1 if landing_wanted else 0))
        if (len(raiding) < want_raids and picture['warships']
                and 'Rebuild' not in kinds and raid_room
                and self.may_open(side, 'Raid')):
            lane = self.richest_lane(side)
            if lane is not None:
                campaign = self.open_campaign(
                    side, 'Raid', lane, 2.2 if ratio < .9 else 1.4,
                    'Work his trade routes and decline action with anything heavier.')
                raiding.append(campaign)
        for campaign in raiding:
            if not campaign.forces and 'Rebuild' not in kinds:
                self.form_raider(side, campaign)

        # Our own shipping, if he is hunting it.
        if (picture['exposed'] and not any(c.kind == 'Escort' for c in live)
                and self.may_open(side, 'Escort')):
            self.open_campaign(side, 'Escort', None, 2.6,
                               'Cover the convoy routes and run his raiders down.')

        seizing = [c for c in live if c.kind == 'Seize']
        room = len(self.committed(side)) < self.MAX_CAMPAIGNS
        if (ratio > .6*self.FORCE_MARGIN and picture['transports']
                and not seizing and room and self.landing_party(side)
                and self.may_open(side, 'Seize')):
            prize = self.best_objective(side, picture, {c.target for c in seizing})
            if prize is not None and not self.regretted(side, 'Seize', prize.id):
                self.open_campaign(side, 'Seize', prize.id, 2.8,
                                   f'Take and hold {prize.name}.')

        if (ratio > 1.25 and not any(c.kind == 'Hunt' for c in live)
                and room and self.may_open(side, 'Hunt')):
            quarry = self.fattest_contact(side, picture)
            if quarry is not None:
                self.open_campaign(side, 'Hunt', None, 2.0,
                                   'Bring his main body to action while we have '
                                   'the advantage.')
        self.allocate(side)

    def landing_party(self, side):
        """A force that could be told off to a landing right now."""
        mine = [f for f in self.formations
                if f.side == side and f.kind == 'Task force'
                and self.members(f) and (self.automatic(side) or f.auto)]
        carrying = [f for f in mine
                    if any(self.regiments_aboard(s) for s in self.members(f)
                           if s.kind == 'AP')]
        if not carrying:
            return False
        escorts = sum(1 for f in mine for s in self.members(f)
                      if s.kind in WARSHIPS)
        return escorts >= self.LANDING_SCREEN

    def form_raider(self, side, campaign):
        """Detach a raiding squadron and send it to sea."""
        spare = []
        for f in self.formations:
            if f.side != side or f.kind != 'Task force' or f.raid_returning:
                continue
            if not self.automatic(side) and not f.auto:
                continue
            units = self.members(f)
            guns = [u for u in units if u.kind in WARSHIPS and u.order!='Repair']
            keep = 3 if any(u.kind == 'AP' for u in units) else 2
            if f.campaign is None and f.mission in ('Assemble','Hold') and not any(u.kind=='AP' for u in units):
                keep=0
            if len(guns) <= keep:
                continue
            for u in sorted(guns, key=lambda u: -RAIDER_WORTH.get(u.kind, 0)):
                if len(guns)-sum(1 for x in spare if x in guns) <= keep:
                    break
                if u.hp/max(1, u.max_hp) < .75 or u.ammo < 45:
                    continue
                if RAIDER_WORTH.get(u.kind, 0) < 1:
                    continue
                spare.append(u)
        if not spare:
            return None
        spare.sort(key=lambda u: -RAIDER_WORTH.get(u.kind, 0)*u.hp)
        chosen = spare[:3 if len(spare) >= 3 else len(spare)]
        if sum(RAIDER_WORTH.get(u.kind, 0) for u in chosen) < 1.8:
            return None
        squadron = self.make_formation([u.id for u in chosen],
                                       self.fleet_name(side, 'Raiding Squadron'))
        if squadron is None:
            return None
        self.assign_admiral(squadron, self.spare_admiral(side))
        squadron.auto = True
        squadron.campaign = campaign.id
        squadron.mission = 'Raid trade'
        campaign.forces.append(squadron.id)
        campaign.state = 'Under way'
        if self.mine(side):
            self.note(f'{squadron.name} detached to work the trade routes.')
        return squadron

    def review_campaign(self, campaign, picture):
        """Is this still worth doing?"""
        previous=campaign.state
        self.track_operation_results(campaign,[f for f in self.formations if f.id in campaign.forces])
        if campaign.kind == 'Seize':
            island = self.entity(campaign.target)
            if island is None or island.side == campaign.side:
                campaign.state = 'Won'
            elif self.time > campaign.review and not campaign.forces:
                # Given a day and still nobody to do it with: let it go.
                campaign.state = 'Abandoned'
            elif self.time > campaign.opened+20000:
                campaign.state = 'Abandoned'   # a fortnight is long enough
        elif campaign.kind == 'Escort':
            if campaign.metrics.get('deliveries',0)>0 and not picture['exposed']:
                campaign.state = 'Won'
        elif campaign.kind=='Defend':
            base=self.entity(campaign.target)
            if base is None or base.side!=campaign.side:campaign.state='Abandoned'
            elif not any(math.dist(base.anchor,c[:2])<90 for c in picture['contacts']):
                campaign.state='Completed'
        elif campaign.kind == 'Hunt':
            if picture['power'] < picture['enemy']*.9:
                campaign.state = 'Abandoned'
            elif self.time-campaign.opened > self.HUNT_TERM:
                campaign.state = 'Completed'
                campaign.note = 'Sweep concluded: his main body was not found.'
        elif campaign.kind == 'Raid':
            if self.time > campaign.opened+6000:
                campaign.state = 'Won' if campaign.metrics.get('merchant_kills',0)>0 else 'Completed'
                campaign.note='Raid concluded: '+('cargo denied.' if campaign.metrics.get('merchant_kills',0)>0 else 'no confirmed cargo denial.')
        campaign.forces = [f for f in campaign.forces
                           if any(x.id == f and self.members(x) for x in self.formations)]
        if previous!=campaign.state:
            self.chronicle.record(self.time,'campaign_outcome',campaign=campaign.id,side=campaign.side,
                                  state=campaign.state,metrics=dict(campaign.metrics),reason=campaign.note)

    NEW_WAR = 42.0

    def best_objective(self, side, picture, taken):
        """The harbour most worth taking: near, weak, and worth having."""
        home = self.home_port(side)
        anchor = [home.x, home.y] if home else [480, 320]
        lift = self.berths(side)
        held = self.powers.get(side)
        ground = (held.home_land if held is not None
                  and self.home_ground_only(side) else None)
        best, pick = None, None
        for island in picture['loose']+picture['theirs']:
            if island.id in taken or not island.naval:
                continue
            if self.truce(side, island.side):
                continue
            if ground is not None and (
                    island.geo_id != ground
                    or island.side not in picture.get('enemies', ())):
                continue
            if self.troops_wanted(side, island) > max(2, lift):
                continue
            defence = self.estimated_port_defence(side,island)+(300 if island.capital else 0)
            reach = min((math.dist([island.x, island.y], [i.x, i.y])
                         for i in picture['mine']), default=400)
            worth = 30+island.level*20+len(island.exports)*25
            bill=self.material_bill(side,'CL')
            for resource in {e['resource'] for e in island.exports}:
                need=bill.get(resource,0)*2
                if need and self.stock[side].get(resource,0)<need:
                    worth+=80*(1-self.stock[side].get(resource,0)/need)
            score = worth-defence*.35-reach*.7
            if island.side not in picture.get('enemies', ()):
                score -= self.NEW_WAR*(1+len(picture.get('enemies', ())))
            if best is None or score > best:
                best, pick = score, island
        return pick

    def richest_lane(self, side):
        """The sea area his shipping has most often been seen in."""
        foe = self.principal_foe(side)
        sightings = [c for c in self.contacts[side].values() if c[3] == 'AK']
        if sightings:
            region = self.board.region_at(sightings[-1][0], sightings[-1][1])
            if region:
                return region['id']
        theirs = self.home_port(foe)
        if theirs is None:
            return None
        outports = [i for i in self.islands
                    if i.side == foe and i.naval and not i.capital and i.resource]
        if outports:
            far = max(outports, key=lambda i: math.dist(i.anchor, theirs.anchor))
            region = self.board.region_at(*far.anchor)
            if region:
                return region['id']
        region = self.board.region_at(*theirs.anchor)
        return region['id'] if region else None

    def fattest_contact(self, side, picture):
        groups = [c for c in picture['contacts'] if c[3] in ('BB', 'CA')]
        return max(groups, key=lambda c: c[4], default=None)

    # -- telling off forces ----------------------------------------------

    def force_fitness(self, f, kind):
        """How suited a task force is to a kind of campaign."""
        units = self.members(f)
        if not units:
            return -1
        guns = sum(u.hp for u in units if u.kind in WARSHIPS)
        lift = sum(self.regiments_aboard(u) for u in units if u.kind == 'AP')
        marines = lift*90
        speed = min((u.speed for u in units), default=0)
        if kind == 'Seize':
            escorts = sum(1 for u in units if u.kind in WARSHIPS)
            if lift > 0:
                return guns*.5+marines*3
            return guns*.5 if escorts >= 2 else -1
        if kind == 'Raid':
            if not any(u.kind in WARSHIPS for u in units) or any(u.kind in ('AP','AK') for u in units):return -1
            # Reach, a heavy gun and no transports to slow her down.
            if lift > 0:
                return -1
            return sum(RAIDER_WORTH.get(u.kind, 0)*u.hp for u in units)*.01+speed*2
        if kind == 'Hunt':
            return guns-marines
        if kind == 'Escort':
            return sum(u.hp for u in units if u.kind in ('DD', 'CL'))+speed
        if kind=='Defend':return guns if lift<=0 else -1
        return guns

    FORCES_WANTED = {'Seize': 3, 'Hunt': 3, 'Escort': 2, 'Raid': 1, 'Rebuild': 1,'Defend':1}

    def requisition(self, side, campaign, assigned, pool, live):
        """Take a task force off a lesser campaign for this one."""
        for lesser in sorted(live, key=lambda c: c.priority):
            if lesser is campaign or lesser.priority >= campaign.priority:
                continue
            if lesser.departed is not None:
                continue
            held = [f for f in pool if f.campaign == lesser.id]
            for f in list(held):
                if len(held) <= 1:
                    break
                if self.force_fitness(f, campaign.kind) <= 0:
                    continue
                held.remove(f)
                if f.id in lesser.forces:
                    lesser.forces.remove(f.id)
                f.campaign = campaign.id
                campaign.forces.append(f.id)
                assigned.append(f)
                self.chronicle.record(self.time, 'campaign_requisition',
                                      campaign=campaign.id, formation=f.id,
                                      side=side, taken_from=lesser.id,
                                      reason='Higher-priority operation short of force')
                if self.operation_ready(campaign, assigned):
                    return True
        return False

    def allocate(self, side):
        """Hand the task forces out to the campaigns that need them most."""
        live = sorted(self.campaigns_of(side), key=lambda c: -c.priority)
        pool = [f for f in self.formations
                if f.side == side and f.kind == 'Task force' and self.members(f)
                and (self.automatic(side) or f.auto)
                and not f.raid_returning]
        for f in pool:
            if f.campaign is not None and not any(c.id == f.campaign for c in live):
                f.campaign = None
        emergency=next((c for c in live if c.kind=='Rebuild'),None)
        if emergency:
            for f in pool:f.campaign=emergency.id
            for c in live:
                if c is not emergency:
                    c.forces=[];c.state='Abandoned'
            live=[emergency]
        # Everything else wants a force that can actually do the job.
        free = [f for f in pool if emergency or self.force_fit(f)]
        for campaign in live:
            campaign.forces = [f.id for f in pool if f.campaign == campaign.id]
            want = self.FORCES_WANTED.get(campaign.kind, 1)
            assigned=[f for f in pool if f.id in campaign.forces]
            if len(campaign.forces) >= want or (assigned and self.operation_ready(campaign,assigned)):
                continue
            spare = [f for f in free if f.campaign is None]
            spare = [f for f in spare if self.force_fitness(f, campaign.kind) > 0]
            spare.sort(key=lambda f: -self.force_fitness(f, campaign.kind))
            for f in spare[:want-len(campaign.forces)]:
                f.campaign = campaign.id
                campaign.forces.append(f.id)
                self.chronicle.record(self.time,'campaign_allocation',campaign=campaign.id,
                                      formation=f.id,side=side,reason='Assigned suitable force')
                assigned.append(f)
                if self.operation_ready(campaign,assigned):break
            if not self.operation_ready(campaign,assigned):
                self.requisition(side,campaign,assigned,pool,live)
            if campaign.departed is not None:
                continue
            if self.operation_ready(campaign,assigned):
                campaign.state = 'Under way'
            else:
                campaign.state = 'Forming'
                for fid in campaign.forces:
                    force = next((x for x in self.formations if x.id == fid), None)
                    if force is not None and not self.force_ready(force):
                        self.assemble(force)
        # Reinforce incomplete packages; keep the remainder assembled in reserve.
        if live:
            for f in free:
                if f.campaign is None:
                    suitable=next((c for c in live if self.force_fitness(f,c.kind)>0
                                   and not self.operation_ready(c,[g for g in pool if g.id in c.forces])),None)
                    if suitable:
                        f.campaign=suitable.id;suitable.forces.append(f.id)
                    else:self.assemble(f)
