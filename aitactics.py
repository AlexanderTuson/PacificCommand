"""What a task force actually does: campaign steps and battle plans.

The campaign says what the force is for. This says what it does about it
this afternoon, and — when there is an enemy in sight — under what plan it
fights. A plan is held for a while rather than reconsidered every cycle,
because a force that changes its mind every five minutes never carries
anything out.
"""
import math

WARSHIPS = ('BB', 'CA', 'CL', 'DD')


class FleetTactics:
    """Campaign execution and battle doctrine, mixed into the World."""

    # How much stronger the enemy has to look before a force breaks off.
    BREAK_OFF = 1.55
    # And how much weaker before it will press an action.
    PRESS_HOME = .85

    # -- running the campaigns -------------------------------------------

    # How near an enemy has to be before the campaign waits and the force
    # fights. Beyond this the staff's intent still governs.
    ACTION_RANGE = 34.0

    def combat_members(self,f):
        return [s for s in self.members(f) if s.kind in WARSHIPS and s.order!='Repair']

    def tactical_position(self,f):
        units=self.combat_members(f) or self.members(f)
        if not units:return None
        # A medoid is robust to distant support ships and a detached straggler.
        anchor=min(units,key=lambda s:sum(math.dist([s.x,s.y],[u.x,u.y]) for u in units))
        local=[u for u in units if math.dist([u.x,u.y],[anchor.x,anchor.y])<=35]
        return [sum(u.x for u in local)/len(local),sum(u.y for u in local)/len(local)]

    def force_ready(self,f):
        """Assembled and fit to begin an operation: the strict test."""
        guns=self.combat_members(f)
        if len(guns)<(3 if f.mission=='Assemble' else 2):return False
        pos=self.tactical_position(f)
        return all(s.hp>=s.max_hp*.7 and s.ammo>=30
                   and math.dist([s.x,s.y],pos)<=25 for s in guns)

    def force_fit(self,f):
        """Worth telling off to a campaign at all: the loose test.

        These are two different questions and one gate was answering both.
        Allocation demanded that every ship be above seventy per cent and
        closed up within twenty-five miles, which a force with one tired
        destroyer in it can never be — and nothing was sending that
        destroyer home, so the whole fleet was permanently ineligible and
        every landing the staff proposed starved for want of anybody to
        do it. Fitness to be *given* a job is judged on the force as a
        whole; fitness to *start* it is force_ready, tested later.
        """
        guns=self.combat_members(f)
        if len(guns)<2:return False
        health=sum(s.hp for s in guns)/sum(s.max_hp for s in guns)
        return health>=.55 and sum(s.ammo for s in guns)/len(guns)>=25

    def landing_ready(self,f):
        guns=[s for s in self.combat_members(f) if s.hp>=s.max_hp*.55 and s.ammo>=20]
        transports=[s for s in self.members(f) if s.kind=='AP' and s.hold]
        return bool(transports) and all(sum(math.dist([s.x,s.y],[t.x,t.y])<=25
                                      for s in guns)>=2 for t in transports)

    def assemble(self,f):
        """Send the force to a rendezvous and then leave it alone.

        A rendezvous is a standing order. Working it out afresh every five
        minutes moved the whole station a little each time — the group's
        centre shifts as the ships close on it, which shifts the station
        they were steering for — so they chased a point that kept walking
        away and the formation never came together. Half of all the orders
        the staff issued in a campaign came out of this one call.
        """
        units=[s for s in self.members(f) if s.order!='Repair']
        if not units:return
        base=self.staging_base(f.side,self.tactical_position(f))
        if base is None:return
        settled=(f.mission=='Assemble' and f.home==base.id
                 and all(s.order in ('Move','Hold') for s in units))
        f.mission='Assemble';f.home=base.id
        if not settled:
            self.move_group(units,base.anchor,manual=False,f=f)

    def run_campaigns(self, side):
        for campaign in self.campaigns_of(side):
            forces = [f for f in self.formations if f.id in campaign.forces
                      and self.members(f)]
            self.track_operation_results(campaign,forces)
            if not forces:
                continue
            step = getattr(self, 'step_'+campaign.kind.lower(), None)
            # An enemy in sight settles the matter for now. Whatever the
            # force was sent out to do, it fights the action in front of
            # it under a proper plan first — except a raider, whose whole
            # business is not fighting, and a beaten fleet told to rebuild.
            fighting = campaign.kind not in ('Raid', 'Rebuild')
            if not self.start_operation(campaign,forces):
                continue
            available=[]
            for f in forces:
                units = [s for s in self.members(f) if s.order!='Repair']
                if not units:
                    continue
                if campaign.kind=='Raid' and f.raid_returning:
                    self.return_raider(f)
                    continue
                if self.break_off(f,units):continue
                quarry = fighting and self.nearest_warship(f)
                if quarry and any(math.dist([s.x,s.y],[quarry.x,quarry.y])<self.ACTION_RANGE
                                  for s in self.combat_members(f)):
                    if not self.break_off(f, units):
                        self.fight(f, units, quarry)
                    continue
                available.append(f)
            if step and available:
                step(campaign,available)

    def staging_base(self, side, near):
        bases = [i for i in self.islands if i.side == side and i.naval and i.level >= 1]
        if not bases:
            return None
        contacts=[c for c in self.contacts[side].values() if c[3] in WARSHIPS]
        safe=[i for i in bases if i.supplies>80
              and not any(math.dist(i.anchor,c[:2])<40 for c in contacts)]
        return min(safe or bases,key=lambda i:math.dist(near,i.anchor)-i.level*4)

    def step_rebuild(self, campaign, forces):
        """Concentrate at the fleet base and decline action."""
        for f in forces:
            units = self.members(f)
            pos = self.tactical_position(f)
            base = self.staging_base(f.side, pos)
            if base is None:
                continue
            f.mission = 'Rebuild'
            self.move_group(units, base.anchor, manual=False, f=f)

    def step_seize(self, campaign, forces):
        """Take a harbour: reduce the battery, land, then hold the ground.

        The phases matter. Sending the transport in before the guns are
        down is how a landing force gets shot off the beach, and the old
        brain did exactly that every time.
        """
        island = self.entity(campaign.target)
        if island is None:
            campaign.state = 'Abandoned'
            return
        marines = [s for f in forces for s in self.members(f)
                   if s.kind == 'AP' and s.hold]
        guns = [s for f in forces for s in self.members(f) if s.kind in WARSHIPS]
        if campaign.departed is None and not self.start_operation(campaign,forces):return
        if island.side==campaign.side:
            campaign.state='Won';self.campaign_phase(campaign,'Secured',f'{island.name} secured.');return
        assigned=[f for f in self.formations if f.id in campaign.forces]
        if not self.check_operation_progress(campaign,assigned or forces,island):return
        reduced = island.battery <= 0
        near=any(math.dist([s.x,s.y],island.anchor)<s.gun_range+2 for s in guns)
        phase='Landing' if reduced else 'Bombardment' if near else 'Transit'
        have,want=self.landing_strength(campaign,assigned or forces,island)
        self.campaign_phase(campaign,phase,
                            f'Landing at {island.name}: {have} of {want} '
                            f'regiments committed.' if reduced else
                            f'Reducing {island.name} before landing.' if near else f'Approaching {island.name}.')
        for f in forces:
            units = [s for s in self.members(f) if s.order!='Repair']
            if self.break_off(f, units):
                continue
            escorts = [s for s in units if s.kind in WARSHIPS]
            transports = [s for s in units if s.kind == 'AP']
            if not reduced:
                # Stand off and work the battery over.
                f.mission = 'Reduce the defences'
                f.target = island.id
                if escorts:self.bombard(escorts, island)
                for s in transports:
                    # The transport waits out of range until the guns stop.
                    self.order_ships([s.id], 'Move',
                                     self.waiting_room(island, s), manual=False)
                continue
            f.mission = 'Land marines'
            f.target = island.id
            for s in transports:
                if s.hold:
                    self.order_ships([s.id], 'Land marines', target=island.id,
                                     manual=False)
                elif have < want:
                    # Empty, the place is not taken and there are not
                    # enough men ashore to take it: she is the second
                    # wave. Home, load, and come back — which is the
                    # difference between a landing and a raid, and the
                    # thing the old pipeline never did. Her troops are
                    # ashore fighting for the island she is leaving.
                    self.fetch_reinforcements(campaign, s)
            if escorts:
                self.screen(escorts, island.anchor, self.threat_axis(f, island.anchor))
        if island.side == campaign.side:
            campaign.state = 'Won'
        elif marines or self.troops_committed(campaign.side, island):
            # Either still to be put ashore, or ashore and investing the place.
            campaign.state = 'Pressing'

    def fetch_reinforcements(self,campaign,ship):
        """Send an emptied transport back for the next wave.

        She goes to the nearest harbour of ours with troops standing at
        it, failing that to the staging base, and takes on whatever is
        waiting on the quay when she gets there. The land staff is
        meanwhile walking divisions down to the water for exactly this.
        """
        waiting=[u for u in self.infantry
                 if u.alive and not u.embarked and u.side==ship.side
                 and u.order in ('Hold','Fortify','Embark')]
        ports=[i for i in self.islands
               if i.side==ship.side and i.naval and i.supplies>0]
        if not ports:return
        def worth(i):
            near=sum(1 for u in waiting
                     if math.dist([u.x,u.y],[i.x,i.y])<=self.EMBARK_REACH)
            return math.dist([ship.x,ship.y],i.anchor)-near*120
        home=min(ports,key=worth)
        if ship.order=='Repair' and ship.target==home.id:return
        self.order_ships([ship.id],'Repair',target=home.id,manual=False)
        self.chronicle.record(self.time,'second_wave',campaign=campaign.id,
                              ship=ship.id,side=ship.side,port=home.id)

    def raid_kills(self,f):
        return sum(sum(k.get('kind')=='AK' for k in self.chronicle.dossiers.get(ship.id,{}).get('kills',[]))
                   for ship in self.members(f))

    def return_raider(self,f):
        """A completed sortie stays completed until the whole force has refitted."""
        units=self.members(f)
        base=self.entity(f.home) if f.home else None
        if base is None or base.side!=f.side or base.supplies<=0:
            base=self.staging_base(f.side,self.tactical_position(f))
        if base is None:return
        f.home=base.id;f.mission='Raider refit'
        ready=all(math.dist([ship.x,ship.y],base.anchor)<9 and ship.hp>=ship.max_hp
                  and ship.order!='Repair' and ship.ammo>=75 and ship.engine>=1
                  and ship.torpedoes>=ship.spec[5]*.75 for ship in units)
        if ready:
            f.raid_returning=False;f.raid_started=-1;f.raid_prizes=0
            f.raid_kills_base=self.raid_kills(f)
            return
        for ship in units:
            # Already going there. Re-ordering her every cycle for the days
            # a refit takes is six thousand orders a campaign that change
            # nothing.
            if ship.order=='Repair' and ship.target==base.id:continue
            self.order_ships([ship.id],'Repair',target=base.id,manual=False)

    def step_raid(self, campaign, forces):
        """Commerce warfare: find his shipping, sink it, avoid his fleet.

        A raider is not a battle squadron. She goes where the trade is,
        takes what she can and runs from anything that can hurt her —
        which is what makes a single heavy ship loose in the sea lanes
        worth more than her tonnage.
        """
        region = next((r for r in self.board.regions if r['id'] == campaign.target), None)
        for f in forces:
            units = self.members(f)
            if f.raid_returning:
                self.return_raider(f)
                continue
            if f.raid_started<0:
                f.raid_started=self.time;f.raid_kills_base=self.raid_kills(f)
            f.raid_prizes=max(f.raid_prizes,self.raid_kills(f)-f.raid_kills_base)
            credited=campaign.metrics.setdefault('raid_losses_credited',[])
            for ship in units:
                for kill in self.chronicle.dossiers.get(ship.id,{}).get('kills',[]):
                    key=f'{kill.get("time",0)}:{kill.get("victim","")}'
                    if kill.get('kind')=='AK' and kill.get('time',self.time)>=campaign.opened and key not in credited:
                        credited.append(key)
            campaign.metrics['merchant_kills']=len(credited)
            elapsed=self.time-f.raid_started
            # Take a prize and go. A sinking tells him exactly where she is
            # and he will send something to deal with her, so the sortie
            # that pays is the short one: the squadron that stayed to find
            # a second ship is the squadron that met the hunting group.
            success=f.raid_prizes>=1
            if success or elapsed>=2160:
                f.raid_returning=True
                self.return_raider(f)
                continue
            f.mission = 'Raid trade'
            base=self.staging_base(f.side,self.tactical_position(f))
            batteries=[i for i in self.islands if self.at_war(f.side,i.side) and i.battery>0]
            # A raider's worth is in going out again. She comes home when
            # she is hurt, when her magazines are low, or when her tubes are
            # empty — not when she is sunk. One squadron that makes four
            # sorties is worth four that each make one.
            worn=any(s.kind in WARSHIPS
                     and (s.hp<s.max_hp*.75 or s.ammo<35
                          or (s.spec[5] and s.torpedoes<=s.spec[5]*.25))
                     for s in units)
            if worn and base:
                f.raid_returning=True
                self.return_raider(f)
                continue
            prey = self.nearest_merchant(f)
            danger = self.heavier_force_near(f)
            if danger is not None:
                # Decline action and open the range. A raider that trades
                # broadsides with a cruiser squadron is a raider wasted.
                f.plan = 'Evade'
                f.plan_until = self.time+self.PLAN_HOLD
                away = self.away_from(f, danger)
                self.move_group(units, away, manual=False, f=f)
                continue
            if prey is not None and any(math.dist([prey.x,prey.y],i.anchor)<16 for i in batteries):
                prey=None
            if prey is not None:
                for s in units:
                    self.order_ships([s.id], 'Engage', target=prey.id, manual=False)
                continue
            if region:
                # Nothing in sight: sweep the area the trade has to cross.
                self.sweep(f, region)

    def scout_ahead(self, f, toward):
        """Push the fastest light ship out in front of the force.

        A squadron steaming in one lump sees exactly as far as one ship.
        Putting a destroyer twenty miles ahead on the line of advance is
        the cheapest way there is to stop walking into something.
        """
        units = self.members(f)
        light = [s for s in units if s.kind in ('DD', 'CL') and s.hp/max(1, s.max_hp) > .6]
        if len(units) < 4 or not light:
            return None
        scout = max(light, key=lambda s: s.speed)
        pos = self.tactical_position(f)
        dx, dy = toward[0]-pos[0], toward[1]-pos[1]
        span = math.hypot(dx, dy) or 1
        ahead = [pos[0]+dx/span*26, pos[1]+dy/span*26]
        ahead=self.board.sea_point(ahead)
        if not self.battery_clear(ahead,f.side):return None
        self.order_ships([scout.id], 'Move', ahead, manual=False)
        return scout

    def step_hunt(self, campaign, forces):
        """Bring his main body to action."""
        for f in forces:
            units = self.members(f)
            quarry = self.nearest_warship(f)
            if quarry is None:
                home = self.home_port(self.principal_foe(f.side))
                if home is not None:
                    f.mission = 'Sweep for his fleet'
                    toward = self.waiting_room(home,units[0])
                    scout = self.scout_ahead(f, toward)
                    body = [s for s in units if s is not scout]
                    self.move_group(body or units, toward, manual=False, f=f)
                continue
            if self.break_off(f, units):
                continue
            f.mission = 'Seek out and destroy'
            f.target = quarry.id
            self.fight(f, units, quarry)

    def step_escort(self, campaign, forces):
        """Cover our own shipping, and hunt down whatever is after it."""
        for f in forces:
            units = self.members(f)
            charge = self.most_exposed_trader(f.side, f)
            if charge is None:
                home = self.home_port(f.side)
                if home is not None:
                    f.mission = 'Convoy escort'
                    self.move_group(units, self.board.sea_point(home.anchor),
                                    manual=False, f=f)
                continue
            protected=campaign.metrics.setdefault('protected_voyages',[])
            if charge.id not in protected and any(math.dist([s.x,s.y],[charge.x,charge.y])<25 for s in units):
                protected.append(charge.id)
            hunter = self.raider_near(charge, f.side)
            f.mission = 'Convoy escort'
            if hunter is not None and math.dist([hunter[0], hunter[1]],
                                                [charge.x, charge.y]) < 50:
                # Put the squadron between the raider and the convoy.
                guard = [(charge.x*2+hunter[0])/3, (charge.y*2+hunter[1])/3]
                self.move_group(units, self.board.sea_point(guard),
                                manual=False, order='Engage', f=f)
            else:
                self.screen(units, [charge.x, charge.y],
                            self.threat_axis(f, [charge.x, charge.y]))

    # -- the pieces campaigns are built from ------------------------------

    def waiting_room(self, island, ship):
        """Where a transport loiters while the escorts silence the guns.

        On the friendly side of the objective, out of reach of its battery,
        and out of reach of any other harbour's guns if there is water to be
        had: a transport full of marines has nothing to answer them with.
        """
        anchor = island.anchor
        home = self.home_port(ship.side)
        away = list(home.anchor) if home else [anchor[0]+1,anchor[1]]
        span = math.dist(anchor, away) or 1
        step = [(away[0]-anchor[0])/span, (away[1]-anchor[1])/span]
        fallback = None
        for out in (18.0, 24.0, 30.0, 38.0):
            point = self.board.sea_point([anchor[0]+step[0]*out, anchor[1]+step[1]*out])
            if fallback is None:
                fallback = point
            if (math.dist(point, anchor) >= self.BATTERY_REACH
                    and self.battery_clear(point, ship.side)):
                return point
        return fallback

    def bombard(self, ships, island):
        """Stand off a harbour at gun range and work the battery over."""
        anchor = island.anchor
        for n, s in enumerate(ships):
            reach = max(4.0, s.gun_range*.78)
            a = math.tau*n/max(1, len(ships))
            point = [anchor[0]+math.cos(a)*reach, anchor[1]+math.sin(a)*reach]
            self.order_ships([s.id], 'Engage', self.board.sea_point(point),
                             island.id, manual=False)

    def threat_axis(self, f, point):
        """Which way trouble is expected from."""
        seen = [c for c in self.contacts[f.side].values()
                if self.time-c[2] < 240 and c[3] in WARSHIPS]
        if not seen:
            home = self.home_port(self.principal_foe(f.side))
            return [home.x, home.y] if home else [point[0]+60, point[1]]
        near = min(seen, key=lambda c: math.dist(point, [c[0], c[1]]))
        return [near[0], near[1]]

    def screen(self, ships, point, threat):
        """Station a force between what it is guarding and where trouble is.

        Screening is the thing the old brain never did: it piled every ship
        onto one spot, so a force covering a landing had its destroyers
        astern of its battleships and nobody looking the right way.
        """
        dx, dy = threat[0]-point[0], threat[1]-point[1]
        span = math.hypot(dx, dy) or 1
        dx, dy = dx/span, dy/span
        heavy = [s for s in ships if s.kind in ('BB', 'CA')]
        light = [s for s in ships if s.kind in ('CL', 'DD')]
        other = [s for s in ships if s not in heavy and s not in light]
        for n, s in enumerate(light):
            # The screen stands out towards the threat, spread across it.
            out, across = 11.0, (n-(len(light)-1)/2)*7.0
            self.order_ships([s.id], 'Engage',
                             self.board.sea_point([point[0]+dx*out-dy*across,
                                                   point[1]+dy*out+dx*across]),
                             manual=False)
        for n, s in enumerate(heavy+other):
            out, across = 4.0, (n-(len(heavy+other)-1)/2)*5.0
            self.order_ships([s.id], 'Engage' if s.kind in WARSHIPS else 'Move',
                             self.board.sea_point([point[0]+dx*out-dy*across,
                                                   point[1]+dy*out+dx*across]),
                             manual=False)

    def sweep(self, f, region):
        """Quarter a sea area looking for trade, rather than sitting in it."""
        units = self.members(f)
        pos = self.tactical_position(f)
        polygon = region.get('polygon') or []
        if len(polygon) < 3:
            return
        f.leg = (f.leg+1) % len(polygon) if math.dist(
            pos, polygon[f.leg % len(polygon)]) < 25 else f.leg
        mark = polygon[f.leg % len(polygon)]
        for offset in range(len(polygon)):
            candidate=polygon[(f.leg+offset)%len(polygon)]
            if self.battery_clear(self.board.sea_point(list(candidate)),f.side):
                f.leg=(f.leg+offset)%len(polygon);mark=candidate;break
        else:return
        # Scouts spread out: a line abreast sees far more than a huddle.
        self.scout_line(units, self.board.sea_point(list(mark)), pos)

    def scout_line(self, ships, point, origin):
        """Spread a force abreast of its course so it actually sees things."""
        dx, dy = point[0]-origin[0], point[1]-origin[1]
        span = math.hypot(dx, dy) or 1
        dx, dy = dx/span, dy/span
        for n, s in enumerate(ships):
            across = (n-(len(ships)-1)/2)*12.0
            self.order_ships([s.id], 'Move',
                             self.board.sea_point([point[0]-dy*across,
                                                   point[1]+dx*across]),
                             manual=False)

    # How close an escape route may pass to a harbour that still has guns.
    BATTERY_REACH = 15.0

    def battery_zones(self,side):
        return tuple((i.anchor[0],i.anchor[1],self.BATTERY_REACH) for i in self.islands
                     if self.at_war(side,i.side) and i.battery>0)

    def battery_clear(self, point, side):
        """True if nothing hostile ashore can reach this water."""
        return not any(math.dist(point, i.anchor) < self.BATTERY_REACH
                       for i in self.islands
                       if self.at_war(side, i.side) and i.battery > 0)

    def away_from(self, f, threat):
        """Open the range — and not across the front of somebody's batteries.

        The last campaign's raiders took most of the damage that killed them
        from harbour defences they ran past while escaping something at sea,
        so a bearing that clears the guns is worth a few miles of detour.
        """
        pos = self.tactical_position(f)
        dx, dy = pos[0]-threat[0], pos[1]-threat[1]
        span = math.hypot(dx, dy) or 1
        straight = [pos[0]+dx/span*70, pos[1]+dy/span*70]
        base = math.atan2(dy, dx)
        for swing in (0, .45, -.45, .9, -.9, 1.35, -1.35):
            a = base+swing
            trial = self.board.sea_point([pos[0]+math.cos(a)*70, pos[1]+math.sin(a)*70])
            if (self.battery_clear(trial, f.side)
                    and self.board.safe_leg(pos,trial,self.battery_zones(f.side))):
                return trial
        return self.board.sea_point(straight)

    # -- who is out there --------------------------------------------------

    # A laden cargo against an empty coaster. Sinking the one that is
    # carrying something is what makes a sortie pay.
    PRIZE_WORTH = 22.0

    def nearest_merchant(self, f):
        """The merchantman worth going for: near, and carrying something.

        Taking whatever happened to be nearest sent raiders past loaded
        material cargoes to sink empty coasters.
        """
        pos = self.tactical_position(f)
        prey = [s for s in self.ships if s.alive and s.convoy and self.at_war(f.side, s.side)
                and s.id in self.visible[f.side]
                and self.battery_clear([s.x,s.y],f.side)]
        # Do not chase a rich cargo into a known stronger escort. Only current
        # sightings count; the raider does not know unseen fleet positions.
        mine=sum(u.hp for u in self.combat_members(f))
        prey=[s for s in prey if sum(c[4] for c in self.contacts[f.side].values()
              if c[3] in WARSHIPS and self.time-c[2]<120
              and math.dist(c[:2],[s.x,s.y])<24)<=mine*1.2]

        def cost(s):
            value=max(min(1,s.material_amount/30) if s.material else 0,
                      min(1,s.trade_value/100),min(.3,s.cargo/300))
            return math.dist(pos, [s.x, s.y])-self.PRIZE_WORTH*value
        return min(prey, key=cost, default=None)

    def nearest_warship(self, f):
        pos = self.tactical_position(f)
        seen = [s for s in self.ships if s.alive and not s.convoy and self.at_war(f.side, s.side)
                and s.id in self.visible[f.side] and s.kind in WARSHIPS]
        return min(seen, key=lambda s: math.dist(pos, [s.x, s.y]), default=None)

    def heavier_force_near(self, f, reach=48):
        """A sighted enemy strong enough that this force should not fight it.

        Where the threshold sits is the commander's own judgement. A Bold
        officer takes on odds a Preserving one would turn away from, and
        both are carrying out the same order.
        """
        pos = self.tactical_position(f)
        combat=self.combat_members(f)
        if pos is None or not combat:
            return None
        # Count support that can contribute within twenty minutes, including
        # nearby friends from other formations, rather than remote roster hulls.
        def contribution(s):
            gap=max(0,math.dist([s.x,s.y],pos)-s.gun_range)
            arrival=gap/max(.05,self.ship_speed(s)/60)
            return s.hp*max(.15,min(1,s.ammo/30))*max(0,1-arrival/20)
        mine=sum(contribution(s) for s in self.ships if s.alive and s.side==f.side
                 and s.kind in WARSHIPS and s.order!='Repair')
        theirs, where, strongest = 0.0, None, 0.0
        for c in self.contacts[f.side].values():
            if self.time-c[2] > 120 or c[3] not in WARSHIPS:
                continue
            if not any(math.dist([s.x,s.y],c[:2])<=reach for s in combat):
                continue
            # Contacts supply known class and last observed health, not hidden state.
            reach_by_class={'BB':18,'CA':12,'CL':10,'DD':8}
            speed_by_class={'BB':25,'CA':30,'CL':33,'DD':34}
            gap=max(0,math.dist(pos,c[:2])-reach_by_class[c[3]])
            arrival=gap/(speed_by_class[c[3]]/60)
            weight=max(0,1-arrival/20)
            theirs += c[4]*weight
            if c[4]*weight > strongest:
                where = [c[0], c[1]]
                strongest=c[4]*weight
        knobs = self.command_style(f)
        # A low margin means he needs little superiority to accept action,
        # so it *raises* the odds he will stand and fight. Multiplying by
        # it instead of dividing made every bold officer timid.
        bar = self.BREAK_OFF*knobs['break_off']/max(.4, knobs['margin'])
        # A force that can still run has the luxury of choosing to fight; one
        # whose speed has already gone cannot leave later, so it has to decide
        # now. Speed falls hard with damage — a destroyer that has taken one
        # substantial hit no longer outruns a battleship — and waiting for the
        # hull percentage to drop meant the decision to withdraw arrived after
        # withdrawing had become impossible. The odds this force will accept
        # therefore fall with the knots it has left.
        if combat:
            legs = min(self.ship_speed(s)/max(1.0, s.spec[1]) for s in combat)
            bar *= .55+.45*max(0.0, min(1.0, legs))
        # The margin deliberately does *not* apply here. It governs what the
        # staff brings to a fight, not whether it will have one: putting it
        # in this test as well produced an opponent that concentrated three
        # task forces and then declined every action they found, and twelve
        # days of a campaign passed without a shot. Weight is the point of
        # the margin; timidity is not.
        #
        # However bold, nobody fights at three to one, and however careful,
        # nobody runs from an even match.
        bar = max(1.05, min(2.40, bar))
        return where if theirs > mine*bar else None

    def most_exposed_trader(self, side, f):
        pos = self.tactical_position(f)
        traders = [s for s in self.ships if s.side == side and s.alive and s.convoy]
        if not traders:
            return None
        return min(traders, key=lambda s: math.dist(pos, [s.x, s.y]))

    def raider_near(self, trader, side):
        seen = [c for c in self.contacts[side].values()
                if self.time-c[2] < 180 and c[3] in WARSHIPS]
        if not seen:
            return None
        near = min(seen, key=lambda c: math.dist([trader.x, trader.y], [c[0], c[1]]))
        return near if math.dist([trader.x, trader.y], [near[0], near[1]]) < 90 else None

    # -- battle plans ------------------------------------------------------

    def break_off(self, f, units):
        """Should this force disengage, and if so, do it properly.

        Not a rout. The cripples go first and the strongest ship covers
        them, which is the difference between losing a battle and losing a
        squadron.
        """
        danger = self.heavier_force_near(f)
        committed=self.time<f.withdraw_until and f.withdraw_point is not None
        if danger is None and not committed:
            return False
        if not committed:
            f.withdraw_point=self.away_from(f,danger)
            f.withdraw_until=self.time+90
        f.mission='Withdraw';f.plan='Fighting withdrawal';f.plan_until=f.withdraw_until
        # Everyone makes way. Guns still answer while moving; no stationary
        # rearguard is left behind to be destroyed after the others escape.
        for s in units:
            threats=[c[:2] for c in self.contacts[f.side].values()
                     if self.time-c[2]<30 and c[3] in WARSHIPS
                     and math.dist([s.x,s.y],c[:2])<35]
            point=self.escape_point(s,threats) if threats else f.withdraw_point
            self.order_ships([s.id],'Move',point,manual=False)
        return True

    def fight(self, f, units, quarry):
        """Pick a battle plan and carry it out."""
        if self.time < f.plan_until and f.plan and f.plan not in ('Fighting withdrawal','Evade'):
            plan = f.plan
        else:
            plan = self.choose_plan(f, units, quarry)
            f.plan = plan
            f.plan_until = self.time+self.PLAN_HOLD
        getattr(self, 'plan_'+plan.lower().replace(' ', '_'),
                self.plan_line_of_battle)(f, units, quarry)

    def choose_plan(self, f, units, quarry):
        """How this commander means to fight this action.

        The ships available and the odds decide what is possible; the
        officer's style decides which of the possibilities he reaches for
        first. Given the same squadron and the same enemy, a Close-action
        man goes in with torpedoes where a Stand-off man forms line and
        holds the range, and a Flanking man sends a division round.
        """
        knobs = self.command_style(f)
        heavy = [s for s in units if s.kind in ('BB', 'CA')]
        tubes = [s for s in units if s.kind in ('DD', 'CL') and s.torpedoes > 0]
        mine = sum(s.hp for s in units if s.kind in WARSHIPS)
        theirs = sum(c[4] for c in self.contacts[f.side].values()
                     if self.time-c[2] < 120 and c[3] in WARSHIPS
                     and math.dist([quarry.x, quarry.y], [c[0], c[1]]) < 30) or quarry.hp
        self.chronicle.record(self.time,'battle_plan_assessment',formation=f.id,side=f.side,
                              own_health=mine,observed_enemy_health=theirs,target=quarry.id)
        outgunned = mine < theirs*self.PRESS_HOME*knobs['margin']
        # A commander's own preference, where the ships allow it.
        if tubes and knobs['stand_off'] < .85:
            return 'Torpedo strike'
        if len(units) >= 4 and knobs['flank'] > .5:
            return 'Pincer'
        if len(units) >= 4 and knobs['reserve'] > .5:
            return 'Reserve and counterattack'
        if knobs['stand_off'] > 1.1 and heavy:
            return 'Line of battle'
        if outgunned and tubes:
            # Outgunned but with tubes: a torpedo attack is the equaliser.
            return 'Torpedo strike'
        if heavy and tubes and len(units) >= 5 and knobs['mutual'] <= .3:
            return 'Pincer'
        if tubes and not heavy:
            return 'Torpedo strike'
        return 'Line of battle'

    def plan_reserve_and_counterattack(self, f, units, quarry):
        """Hold a division back and send it in once the enemy is committed.

        The leading division fights at normal range; the reserve stands
        off until the enemy has closed with it, then comes in on the
        quarter.
        """
        pos = self.tactical_position(f)
        bearing = math.atan2(quarry.y-pos[1], quarry.x-pos[0])
        line = sorted([s for s in units if s.kind in WARSHIPS
                       and s.order!='Repair' and s.attack_run not in ('out','regroup')],
                      key=lambda s: -self.ship_speed(s))
        keep = max(1, len(line)//3)
        reserve, leading = line[:keep], line[keep:]
        # Commit the fast wing when the enemy is engaged with the fixing group,
        # rather than measuring from a centre that includes the reserve itself.
        committed = any(math.dist([quarry.x,quarry.y],[s.x,s.y]) < min(12,s.gun_range)
                        for s in leading)
        for s in leading or line:
            stand = self.fighting_range(s,quarry)
            s.tactical_role='gunline';s.tactical_range=stand
            point = [quarry.x-math.cos(bearing)*stand, quarry.y-math.sin(bearing)*stand]
            self.order_ships([s.id], 'Engage', self.board.sea_point(point),
                             quarry.id, manual=False)
        for s in reserve:
            if committed:
                a = bearing+math.radians(55)
                stand = self.fighting_range(s,quarry)
                s.tactical_role='flank';s.tactical_range=stand
                point = [quarry.x-math.cos(a)*stand, quarry.y-math.sin(a)*stand]
                self.order_ships([s.id], 'Engage', self.board.sea_point(point),
                                 quarry.id, manual=False)
            else:
                point = [pos[0]-math.cos(bearing)*16, pos[1]-math.sin(bearing)*16]
                self.order_ships([s.id], 'Move', self.board.sea_point(point),
                                 manual=False)

    def plan_line_of_battle(self, f, units, quarry):
        """Heavies in line on a bearing across his course, light ships astern."""
        pos = self.tactical_position(f)
        bearing = math.atan2(quarry.y-pos[1], quarry.x-pos[0])
        # Lie across his track rather than running straight at him, so the
        # whole broadside bears instead of the forward turrets only.
        across = bearing+math.pi/2
        line = sorted([s for s in units if s.kind in WARSHIPS],
                      key=lambda s: -self.TARGET_WORTH.get(s.kind, 1))
        # Where the line chooses to lie is the commander's taste: a
        # Stand-off officer fights at the top of his range, a Close-action
        # one brings the squadron in.
        hold = self.command_style(f)['stand_off']
        stand = max((self.fighting_range(s,quarry,hold) for s in line),default=10)
        centre = [quarry.x-math.cos(bearing)*stand, quarry.y-math.sin(bearing)*stand]
        for n, s in enumerate(line):
            s.tactical_role='gunline'
            s.tactical_range=self.fighting_range(s,quarry,hold)
            offset = (n-(len(line)-1)/2)*2.4
            point = [quarry.x-math.cos(bearing)*s.tactical_range+math.cos(across)*offset,
                     quarry.y-math.sin(bearing)*s.tactical_range+math.sin(across)*offset]
            self.order_ships([s.id], 'Engage', self.board.sea_point(point),
                             quarry.id, manual=False)
        for s in units:
            if s not in line:
                self.order_ships([s.id], 'Move', self.board.sea_point(
                    [centre[0]-math.cos(bearing)*8, centre[1]-math.sin(bearing)*8]),
                    manual=False)

    def plan_torpedo_strike(self, f, units, quarry):
        """Light ships run in; the heavies hold off and shoot."""
        pos = self.tactical_position(f)
        bearing = math.atan2(quarry.y-pos[1], quarry.x-pos[0])
        escaping=[s for s in units if s.attack_run in ('out','regroup')]
        runners = [s for s in units if s.kind in ('DD', 'CL') and s.torpedoes > 0
                   and s not in escaping and s.order!='Repair']
        rest = [s for s in units if s not in runners and s not in escaping and s.kind in WARSHIPS]
        local=[s for s in runners if math.dist([s.x,s.y],[quarry.x,quarry.y])<24]
        arrival={s.id:max(0,math.dist([s.x,s.y],[quarry.x,quarry.y])-6)
                 /max(.05,self.ship_speed(s)/60) for s in local}
        latest=max(arrival.values(),default=0)
        for s in units:
            if s.kind not in WARSHIPS:
                self.order_ships([s.id],'Move',self.away_from(f,[quarry.x,quarry.y]),manual=False)
        for n, s in enumerate(runners):
            # Stage the faster wing until nearby attackers can arrive together.
            # A run already committed is never cancelled by a late straggler.
            wait=(s.attack_run!='in' and len(local)>1 and s.id in arrival
                  and latest-arrival[s.id]>6
                  and math.dist([s.x,s.y],[quarry.x,quarry.y])>9)
            s.tactical_role='rally' if wait else 'torpedo'
            s.tactical_range=max(10,quarry.gun_range+1) if wait else 5.5
            # Come in on the bow rather than straight down the throat, so
            # the tubes bear when she gets there.
            side = 1 if n % 2 else -1
            a = bearing+side*math.radians(32)
            stand=s.tactical_range
            point = [quarry.x-math.cos(a)*stand, quarry.y-math.sin(a)*stand]
            self.order_ships([s.id], 'Engage', self.board.sea_point(point),
                             quarry.id, manual=False)
        for s in rest:
            s.tactical_role='gunline'
            stand = self.fighting_range(s,quarry)
            s.tactical_range=stand
            point = [quarry.x-math.cos(bearing)*stand, quarry.y-math.sin(bearing)*stand]
            self.order_ships([s.id], 'Engage', self.board.sea_point(point),
                             quarry.id, manual=False)

    def plan_pincer(self, f, units, quarry):
        """Two divisions on diverging bearings: he cannot angle against both."""
        pos = self.tactical_position(f)
        bearing = math.atan2(quarry.y-pos[1], quarry.x-pos[0])
        line = [s for s in units if s.kind in WARSHIPS]
        for n, s in enumerate(line):
            if s.attack_run in ('out','regroup'):continue
            s.tactical_role='flank';s.tactical_range=self.fighting_range(s,quarry)
            wing = -1 if n % 2 else 1
            a = bearing+wing*math.radians(42)
            stand = s.tactical_range
            point = [quarry.x-math.cos(a)*stand, quarry.y-math.sin(a)*stand]
            self.order_ships([s.id], 'Engage', self.board.sea_point(point),
                             quarry.id, manual=False)
        for s in units:
            if s not in line:
                self.order_ships([s.id], 'Move', self.board.sea_point(
                    [pos[0]-math.cos(bearing)*12, pos[1]-math.sin(bearing)*12]),
                    manual=False)

    def plan_evade(self, f, units, quarry):
        self.move_group(units, self.away_from(f, [quarry.x, quarry.y]),
                        manual=False, f=f)

    def plan_fighting_withdrawal(self, f, units, quarry):
        self.break_off(f, units)
