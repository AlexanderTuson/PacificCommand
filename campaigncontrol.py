"""Operation execution gates and progress, shared by both automated navies."""
import math

WARSHIPS=('BB','CA','CL','DD')


class CampaignControl:
    def track_operation_results(self,c,forces):
        participants=c.metrics.setdefault('participants',[])
        for f in forces:
            for uid in f.members:
                if uid not in participants:participants.append(uid)
        c.metrics['own_losses']=sum(l.get('id') in participants and l['time']>=c.opened
                                   for l in self.losses)
        if c.kind=='Raid':
            credited=c.metrics.setdefault('raid_losses_credited',[])
            for uid in participants:
                for kill in self.chronicle.dossiers.get(uid,{}).get('kills',[]):
                    key=f'{kill.get("time",0)}:{kill.get("victim","")}'
                    if kill.get('kind')=='AK' and kill.get('time',0)>=c.opened and key not in credited:
                        credited.append(key)
            c.metrics['merchant_kills']=len(credited)

    def estimated_port_defence(self,side,island):
        prior=25+island.level*5+(80+island.level*20)*.7
        seen=self.port_intel.get(side,{}).get(island.id)
        if seen is None:return prior
        confidence=max(.2,1-max(0,self.time-seen['time'])/4320)
        return confidence*(seen['battery']+seen['garrison']*.7)+(1-confidence)*prior

    def campaign_phase(self,c,phase,reason):
        if c.phase!=phase or c.note!=reason:
            self.chronicle.record(self.time,'campaign_phase',campaign=c.id,side=c.side,
                                  previous=c.phase,phase=phase,reason=reason)
            c.phase=phase;c.note=reason

    def operation_units(self,forces):
        return [s for f in forces for s in self.members(f) if s.order!='Repair']

    def troops_wanted(self,side,island):
        """Regiments the staff thinks it takes to seize this place.

        Two is the floor — one regiment ashore is a raid, not a landing,
        and it was what the old pipeline sailed with because nothing ever
        asked the question. Beyond that it goes with what is there: the
        garrison, the guns, and above all whether the enemy has an army
        on the ground, because a defended island is not taken by the
        force that takes an empty one.
        """
        want=2.0
        want+=island.garrison/60.0
        want+=island.battery/90.0
        if island.capital:want+=1
        here=[u for u in self.infantry
              if u.alive and not u.embarked and self.at_war(side,u.side)
              and math.dist([u.x,u.y],[island.x,island.y])<=12]
        want+=sum(u.strength for u in here)/1200.0
        # And how much island there is behind the beach. A harbour on a
        # big landmass with four other settlements on it is not taken by
        # the force that takes a one-village atoll: everything ashore
        # there can walk to the lodgement, and will.
        land=self.board.landform.island_at(int(island.x),int(island.y))
        if land is not None:
            neighbours=sum(1 for i in self.islands
                           if i is not island and i.side!=side
                           and self.board.landform.island_at(int(i.x),int(i.y))==land)
            want+=min(2.0,neighbours*.5)
        return int(min(6,max(2,round(want))))

    def landing_strength(self,c,forces,target):
        """What this package would put ashore, and what it ought to."""
        units=self.operation_units(forces)
        aboard=sum(self.regiments_aboard(s) for s in units
                   if s.kind=='AP' and s.hp>s.max_hp*.4)
        ashore=sum(len(u.regiments)
                   for u in self.troops_committed(c.side,target)) if target else 0
        return aboard+ashore,self.troops_wanted(c.side,target) if target else 2

    def operation_ready(self,c,forces):
        units=self.operation_units(forces)
        guns=[s for s in units if s.kind in WARSHIPS and s.hp>=s.max_hp*.55 and s.ammo>=20]
        if c.kind=='Rebuild':return True
        required={'Seize':2,'Hunt':3,'Escort':2,'Raid':1,'Defend':2}.get(c.kind,2)
        if len(guns)<required:return False
        anchor=min(guns,key=lambda s:sum(math.dist([s.x,s.y],[u.x,u.y]) for u in guns))
        local=[s for s in guns if math.dist([s.x,s.y],[anchor.x,anchor.y])<=25]
        if len(local)<required:return False
        if c.kind=='Seize':
            transports=[s for s in units if s.kind=='AP' and s.hold and s.hp>s.max_hp*.4]
            if not any(sum(math.dist([s.x,s.y],[t.x,t.y])<=25 for s in local)>=2
                       for t in transports):
                return False
            # And enough men in them to be worth landing. Sailing with
            # whatever happened to be in the hold is how an operation
            # puts one regiment on a defended beach and loses it.
            #
            # The bar is what the place wants or what the ships it has
            # brought will hold, whichever is less — fill the shipping
            # you came with. It is deliberately *not* measured against
            # the troops standing about somewhere else: a first attempt
            # at this asked for men who were three days' march away,
            # and the operation sat Forming for thirteen days of a
            # twenty-day war with six regiments already aboard.
            island=self.entity(c.target)
            if island is None:return False
            have=sum(self.regiments_aboard(s) for s in transports)
            berths=have+sum(self.lift(s) for s in transports)
            if have>=max(2,min(self.troops_wanted(c.side,island),berths)):
                return True
            # Waiting for a fuller ship is time the objective spends
            # getting stronger, and waiting for men who do not exist is
            # waiting for ever. It goes short-handed when there is
            # nobody ashore left to load, or after two days either way.
            spare=any(u.alive and not u.embarked and u.side==c.side
                      for u in self.infantry)
            return have>=2 and (not spare
                                or self.time-c.opened>self.LOADING_PATIENCE)
        return True

    # How long an operation will wait at its moorings for the rest of
    # its landing force before sailing with what it has.
    LOADING_PATIENCE = 2880.0

    def stage_operation(self,c,forces):
        units=self.operation_units(forces)
        if not units:return
        base=self.entity(c.staging)
        if base is None or base.side!=c.side:
            near=self.tactical_position(forces[0])
            base=self.staging_base(c.side,near)
            if base is None:return
            c.staging=base.id
        c.state='Forming'
        self.campaign_phase(c,'Assembling',f'Assembling usable ships and landing capacity at {base.name}.')
        for f in forces:
            f.mission='Assemble';f.home=base.id
            ships=[s for s in self.members(f) if s.order!='Repair']
            if ships:self.move_group(ships,base.anchor,manual=False,f=f)

    def start_operation(self,c,forces):
        if c.departed is not None:return True
        if not self.operation_ready(c,forces):
            self.stage_operation(c,forces)
            return False
        c.departed=self.time;c.progress_at=self.time;c.state='Under way'
        self.campaign_phase(c,'Transit','Departure authorized: required ships are assembled and fit.')
        return True

    def troops_committed(self,side,target):
        """Our regiments on the ground at an objective."""
        return [u for u in self.infantry
                if u.alive and not u.embarked and u.side==side
                and math.dist([u.x,u.y],[target.x,target.y])<=self.SIEGE_REACH]

    def check_operation_progress(self,c,forces,target):
        ships=self.operation_units(forces)
        transports=[s for s in ships if s.kind=='AP' and s.hold]
        # An empty hold used to mean the landing force was spent and the
        # operation had failed. It now means the opposite: the regiments
        # are off the ship and fighting for the place. So men ashore on
        # the objective count as the operation continuing, and only
        # having neither troops aboard nor troops ashore calls it off.
        ashore=self.troops_committed(c.side,target)
        if not transports and not ashore:
            c.state='Abandoned'
            self.campaign_phase(c,'Aborted','Landing stopped: no usable transport or insufficient landing strength.')
            return False
        distance=(min(math.dist([s.x,s.y],target.anchor) for s in transports)
                  if transports else 0.0)
        current=[distance,target.battery,target.capture if target.capture_side==c.side else 0]
        old=c.progress
        if not old or current[0]<old[0]-5 or current[1]<old[1]-2 or current[2]>old[2]+2:
            c.progress=current;c.progress_at=self.time
        if self.time-c.progress_at>1440:
            reason=('Landing stalled: escorts need ammunition.' if not any(
                s.kind in WARSHIPS and s.ammo>=10 for s in ships) else
                'Landing stalled: no approach or capture progress; regrouping to repair the operation.')
            c.departed=None;c.progress=[];c.metrics['regroups']=c.metrics.get('regroups',0)+1
            self.chronicle.record(self.time,'campaign_stalled',campaign=c.id,reason=reason)
            if c.metrics['regroups']>=3:
                c.state='Abandoned';self.campaign_phase(c,'Aborted',reason)
            else:
                self.stage_operation(c,forces)
            return False
        return True

    def reconstitute_forces(self,side):
        """Release healthy orphans from depleted staff-controlled formations."""
        if self.time<getattr(self,'reconstitute_at',{}).get(side,0):return
        self.reconstitute_at[side]=self.time+240
        for f in list(self.formations):
            if f.side!=side or (not self.automatic(side) and not f.auto) or f.raid_returning:continue
            guns=[s for s in self.members(f) if s.kind in WARSHIPS and s.order!='Repair']
            if len(guns)>=2:continue
            campaign=next((c for c in self.campaigns_of(side) if c.id==f.campaign),None)
            if campaign and campaign.kind=='Raid':continue  # A lone cruiser is a valid raider.
            if campaign and campaign.departed is not None:
                package=[g for g in self.formations if g.id in campaign.forces]
                if self.operation_ready(campaign,package):continue
            for s in list(self.members(f)):
                if s.order=='Repair' or s.firing is not None:continue
                if s.kind not in WARSHIPS+('AP',):continue
                base=self.staging_base(side,[s.x,s.y])
                if base is None:continue
                self.detach(s.id)
                self.order_ships([s.id],'Move',base.anchor,manual=False)
                self.chronicle.record(self.time,'formation_reconstituted',ship=s.id,side=side,
                                      previous=f.id,staging=base.id,reason='Depleted formation')
            if not self.members(f):self.delete_formation(f)

    def defend_threatened_ports(self,side):
        """React to recent sightings near headquarters and critical import ports.

        The principal harbour counts as critical whether or not the
        government sits in it. Three of the thirteen seats of
        government are inland — Red's moved to Bulukumba when the
        headquarters flag went — and a realm whose capital is landlocked
        and whose ports export no iron had nothing on this list at all,
        so it watched its only slipway be raided without opening a
        Defend.
        """
        yard=self.home_port(side)
        critical=[i for i in self.islands if i.side==side and i.naval and
                  (i.capital or i is yard
                   or any(e['resource']=='Iron' for e in i.exports))]
        for base in critical:
            contacts=[c for c in self.contacts[side].values() if self.time-c[2]<60
                      and c[3] in WARSHIPS+('AP',) and math.dist(base.anchor,c[:2])<75]
            if not contacts:continue
            campaign=next((c for c in self.campaigns_of(side) if c.kind=='Defend' and c.target==base.id),None)
            if campaign is None:
                campaign=self.open_campaign(side,'Defend',base.id,4.0,f'Defend threatened port {base.name}.')
            available=[f for f in self.formations if f.side==side and (self.automatic(side) or f.auto)
                       and not f.raid_returning and len(self.combat_members(f))>=2
                       and not any(s.kind=='AP' for s in self.members(f))]
            assigned=[f for f in available if f.id in campaign.forces]
            have=sum(s.hp for f in assigned for s in self.combat_members(f))
            need=sum(c[4] for c in contacts)*1.1
            for f in sorted(available,key=lambda f:math.dist(self.tactical_position(f),base.anchor)):
                if have>=need:break
                if f in assigned or math.dist(self.tactical_position(f),base.anchor)>150:continue
                if any(c.kind=='Defend' and c.id==f.campaign and c.id!=campaign.id
                       for c in self.campaigns_of(side)):continue
                for other in self.campaigns:
                    if f.id in other.forces:other.forces.remove(f.id)
                f.campaign=campaign.id;campaign.forces.append(f.id)
                have+=sum(s.hp for s in self.combat_members(f))
                self.chronicle.record(self.time,'defense_response',campaign=campaign.id,
                                      formation=f.id,port=base.id,side=side)

    def step_defend(self,c,forces):
        base=self.entity(c.target)
        if base is None or base.side!=c.side:
            c.state='Abandoned';return
        for f in forces:
            f.mission='Defend port';f.target=base.id
            units=self.operation_units([f])
            self.screen(units,base.anchor,self.threat_axis(f,base.anchor))
