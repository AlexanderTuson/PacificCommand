"""The army half of the opponent's brain: raising troops and using them."""
import math

ARMS = ('Infantry', 'Marines', 'Artillery', 'Armour')


class ArmyCommand:
    """Land-campaign thinking, mixed into the World."""

    # -- what the staff wants under arms ----------------------------------

    ARMY_BANDS = (
        (8, {'Infantry': (5, 10), 'Marines': (2, 4),
             'Artillery': (1, 3), 'Armour': (1, 3)}),
        (7, {'Infantry': (5, 9), 'Marines': (1, 3),
             'Artillery': (1, 3), 'Armour': (1, 2)}),
        (5, {'Infantry': (4, 8), 'Marines': (1, 3),
             'Artillery': (1, 2), 'Armour': (0, 2)}),
        (4, {'Infantry': (3, 7), 'Marines': (1, 2),
             'Artillery': (1, 2), 'Armour': (0, 1)}),
        (3, {'Infantry': (3, 6), 'Marines': (1, 2),
             'Artillery': (0, 2), 'Armour': (0, 1)}),
        (2, {'Infantry': (2, 5), 'Marines': (0, 2),
             'Artillery': (0, 1), 'Armour': (0, 1)}),
        (0, {'Infantry': (2, 5), 'Marines': (0, 1),
             'Artillery': (0, 1), 'Armour': (0, 1)}),
    )

    ARMY_CHARACTER = {
        'Line':       {'Infantry': 3.0, 'Marines': 1.0,
                       'Artillery': 1.3, 'Armour': 0.9},
        'Amphibious': {'Infantry': 1.6, 'Marines': 3.0,
                       'Artillery': 1.0, 'Armour': 0.7},
        'Gunnery':    {'Infantry': 1.8, 'Marines': 0.9,
                       'Artillery': 3.0, 'Armour': 1.0},
        'Mechanised': {'Infantry': 1.6, 'Marines': 0.9,
                       'Artillery': 1.2, 'Armour': 3.0},
    }
    ARMY_PER_CYCLE = 2
    ARMY_PURSE = .33
    ARMY_RESERVE_CAP = 1200.0

    # -- how it fights ----------------------------------------------------

    CONCENTRATE = 14.0
    ARMY_MARGIN = 1.3
    ARMY_PURSUIT = 1.05
    GUN_LINE = 6.0
    ARMOUR_GROUND = .75
    # How near a settlement counts as garrisoning it.
    GARRISON_REACH = 3.0

    ORDER_SLACK = 2.5

    # -- reading the land -------------------------------------------------

    def send_troops(self, u, order, point, target=None):
        """Order a division somewhere, unless that is where it is going."""
        if (u.order == order and u.target == target and u.destination
                and math.dist(u.destination, point) <= self.ORDER_SLACK):
            return False
        return bool(self.order_troops([u.id], order, point, target))

    def land_of(self, point):
        """Which landmass a point stands on, or None for water."""
        lf = self.board.landform
        return lf.island_at(int(point[0]), int(point[1]))

    def nearest_shore(self, point, reach=14.0):
        """Dry ground near a point at sea, searched outward in rings."""
        for radius in (0.0, 2.0, 4.0, 7.0, 10.0, reach):
            for n in range(12):
                a = math.tau*n/12
                spot = self.dry_ground([point[0]+math.cos(a)*radius,
                                        point[1]+math.sin(a)*radius])
                if spot is not None:
                    return spot
        return None

    def army_of(self, side):
        return [u for u in self.infantry
                if u.side == side and u.alive and not u.embarked]

    def berths(self, side):
        """How many regiments this side's shipping could carry at once."""
        from simulation import LIFT
        return sum(LIFT.get(s.kind, 0) for s in self.ships
                   if s.side == side and s.alive and s.kind == 'AP')

    def army_counts(self, side):
        """What is under arms and on order, by arm."""
        counts = {arm: 0 for arm in ARMS}
        for u in self.infantry:
            if u.side == side and u.alive:
                counts[u.kind] = counts.get(u.kind, 0)+1
        for q in self.build_queue:
            if q['side'] == side and q['item'] in counts:
                counts[q['item']] += 1
        return counts

    def army_band(self, side):
        """The band this country's ground puts it in."""
        seats = sum(1 for i in self.islands if i.side == side)
        return next(row for floor, row in self.ARMY_BANDS if seats >= floor)

    def army_character(self, side):
        held = self.powers.get(side)
        name = getattr(held, 'army', '') if held is not None else ''
        return self.ARMY_CHARACTER.get(name, self.ARMY_CHARACTER['Line'])

    def roll_army(self, side):
        """This realm's opening army, drawn for this campaign."""
        band = self.army_band(side)
        taste = self.army_character(side)
        return {arm: self.roll_within(lo, hi, taste.get(arm, 1.0))
                for arm, (lo, hi) in band.items()}

    def army_shape(self, side):
        """What this army is trying to look like, as shares of itself."""
        taste = self.army_character(side)
        total = sum(taste.values()) or 1.0
        return {arm: weight/total for arm, weight in taste.items()}

    def next_division(self, side, counts):
        """The arm this army most wants raised next."""
        shape = self.army_shape(side)
        under = sum(counts.values())+1
        return max(shape, key=lambda arm: shape[arm]*under-counts.get(arm, 0))

    def army_reserve(self, side):
        """Credits the yards may not touch, because the army wants them."""
        if side not in self.army_sides:
            return 0.0
        if not self.recruiting_bases(side):
            return 0.0
        return min(self.ARMY_RESERVE_CAP,
                   max(0.0, self.money.get(side, 0.0))*self.ARMY_PURSE)

    def lift_reserve(self, side):
        """Credits the barracks may not touch, because the army needs ships to go anywhere in."""
        from simulation import CATALOG
        afloat = sum(1 for s in self.ships
                     if s.side == side and s.alive and not s.convoy
                     and s.kind == 'AP')
        afloat += sum(1 for q in self.build_queue
                      if q['side'] == side and q['item'] == 'AP')
        if afloat >= self.TRANSPORTS:
            return 0.0
        if not any(i.side == side and self.can_build_at(side, i)
                   for i in self.islands):
            return 0.0
        return float(CATALOG['AP'][0])

    def recruiting_bases(self, side, arm=None):
        """Where it can raise men, best first."""
        foes = [u for u in self.infantry
                if self.at_war(side, u.side) and u.alive and not u.embarked]
        out = []
        for i in self.islands:
            if not self.can_recruit_at(side, i):
                continue
            if arm == 'Marines' and not i.naval:
                continue
            near = min((math.dist([i.x, i.y], [u.x, u.y]) for u in foes),
                       default=1e9)
            if near < 6.0:
                continue
            queued = sum(1 for q in self.build_queue if q['base'] == i.id)
            if queued >= 5:
                continue
            out.append((queued, -i.level, near, i))
        out.sort(key=lambda row: (row[0], row[2], row[1]))
        return [row[3] for row in out]

    def army_purchase(self, side):
        """Raise the arm this army is furthest from the shape it wants."""
        if not self.recruiting_bases(side):
            return 0
        from simulation import CATALOG
        held = self.lift_reserve(side)
        placed = 0
        for _ in range(self.ARMY_PER_CYCLE):
            counts = self.army_counts(side)
            order = sorted(ARMS, key=lambda a: -(
                self.army_shape(side).get(a, 0.0)*(sum(counts.values())+1)
                - counts.get(a, 0)))
            for arm in order:
                if self.money.get(side, 0.0)-CATALOG[arm][0] < held:
                    continue
                base = next((b for b in self.recruiting_bases(side, arm)
                             if not self.build_error(side, b.id, arm)), None)
                if base is None:
                    continue
                ok, _why = self.purchase(side, base.id, arm)
                if ok:
                    placed += 1
                    self.chronicle.record(self.time, 'troops_ordered',
                                          side=side, item=arm, base=base.id,
                                          have=counts[arm])
                    break
            else:
                # Nothing could be raised anywhere this cycle.
                break
        return placed


    # -- putting them where they are wanted -------------------------------

    def men_near(self, units, point, reach):
        return sum(u.strength for u in units
                   if math.dist([u.x, u.y], point) <= reach)

    def rally_point(self, side, land, toward):
        """Where a force that is not yet strong enough gathers."""
        places = [i for i in self.islands
                  if i.side == side and self.land_of([i.x, i.y]) == land]
        if not places:
            return None
        pick = min(places, key=lambda i: math.dist([i.x, i.y], toward))
        return [pick.x, pick.y]

    def may_march_on(self, side, island):
        """Whether the land staff may put this place under siege."""
        return island.side != side and self.at_war(side, island.side)

    def army_orders(self, side):
        """Give every division ashore a job, landmass by landmass."""
        mine = self.army_of(side)
        if not mine:
            return
        theirs = [u for u in self.infantry
                  if self.at_war(side, u.side) and u.alive and not u.embarked]
        grounds = {}
        for u in mine:
            grounds.setdefault(self.land_of([u.x, u.y]), []).append(u)
        for land, ours in grounds.items():
            if land is None:
                continue
            enemy = [u for u in theirs if self.land_of([u.x, u.y]) == land]
            hostile = [i for i in self.islands
                       if self.may_march_on(side, i)
                       and self.land_of([i.x, i.y]) == land]
            ours_here = [i for i in self.islands if i.side == side
                         and self.land_of([i.x, i.y]) == land]
            incursion = [u for u in enemy
                         if any(math.dist([u.x, u.y], [i.x, i.y])
                                <= self.CONCENTRATE for i in ours_here)]
            if incursion:
                self.fight_for(side, land, ours, incursion)
            elif hostile:
                self.advance_on(side, land, ours, hostile)
            elif enemy:
                self.fight_for(side, land, ours, enemy)
            else:
                self.hold_the_ground(side, land, ours)

    def fight_for(self, side, land, ours, enemy):
        """There is an enemy army on this ground."""
        focus = min(enemy, key=lambda e: min(math.dist([e.x, e.y], [u.x, u.y])
                                             for u in ours))
        spot = [focus.x, focus.y]
        us = self.men_near(ours, spot, self.CONCENTRATE)
        them = self.men_near(enemy, spot, self.CONCENTRATE)
        pressing = us >= them*self.ARMY_MARGIN
        rally = self.rally_point(side, land, spot)
        for u in ours:
            if u.order == 'Retreat':
                continue
            mark = min(enemy, key=lambda e: math.dist([e.x, e.y], [u.x, u.y]))
            goal = [mark.x, mark.y]
            if u.kind == 'Artillery':
                self.post_guns(u, goal, rally)
                continue
            if u.kind == 'Armour' and not pressing:
                if rally:
                    self.send_troops(u, 'March', rally)
                continue
            if u.kind == 'Armour':
                ground = self.board.landform.armour_at(int(goal[0]),
                                                       int(goal[1]))
                if ground < self.ARMOUR_GROUND:
                    if rally:
                        self.send_troops(u, 'March', rally)
                    continue
            engaged = (math.dist([u.x, u.y], goal) <= self.CONTACT*1.5
                       and us >= them*self.ARMY_PURSUIT)
            if pressing or engaged:
                self.send_troops(u, 'March', goal)
            elif rally and math.dist([u.x, u.y], rally) > self.GARRISON_REACH:
                self.send_troops(u, 'March', rally)
            else:
                self.dig_or_hold(side, u)

    def post_guns(self, u, goal, rally):
        """Artillery stands off behind the line and shoots over it."""
        back = rally or [u.x, u.y]
        dx, dy = back[0]-goal[0], back[1]-goal[1]
        span = math.hypot(dx, dy) or 1.0
        point = [goal[0]+dx/span*self.GUN_LINE, goal[1]+dy/span*self.GUN_LINE]
        ashore = self.dry_ground(point)
        if ashore is None:
            return
        if math.dist([u.x, u.y], ashore) <= 1.5:
            if u.order != 'Hold':
                self.order_troops([u.id], 'Hold')
            return
        self.send_troops(u, 'March', ashore)

    def advance_on(self, side, land, ours, hostile):
        """No enemy army here, but ground that is not ours yet."""
        garrison = self.garrison_duty(side, land, ours)
        field = [u for u in ours if u not in garrison]
        if not field:
            return
        centre = [sum(u.x for u in field)/len(field),
                  sum(u.y for u in field)/len(field)]

        def worth(i):
            return (math.dist([i.x, i.y], centre)
                    + i.garrison*.25 + (40 if i.capital else 0))
        prize = min(hostile, key=worth)
        for u in field:
            if u.kind == 'Artillery':
                self.post_guns(u, [prize.x, prize.y],
                               self.rally_point(side, land, [prize.x, prize.y]))
                continue
            self.send_troops(u, 'Besiege', [prize.x, prize.y], prize.id)

    THREATENED = 26.0
    GARRISON_CAP = .4

    def threatened(self, side, place):
        """Is anything of the enemy's within reach of this settlement?"""
        for u in self.infantry:
            if (u.alive and not u.embarked and self.at_war(side, u.side)
                    and math.dist([u.x, u.y],
                                  [place.x, place.y]) <= self.THREATENED):
                return True
        seen = self.visible.get(side, ())
        for s in self.ships:
            if (s.alive and not s.convoy and s.id in seen
                    and self.at_war(side, s.side)
                    and math.dist([s.x, s.y],
                                  [place.x, place.y]) <= self.THREATENED):
                return True
        return False

    def garrison_duty(self, side, land, ours):
        """A division standing on each place that is actually threatened."""
        places = sorted((i for i in self.islands
                         if i.side == side
                         and self.land_of([i.x, i.y]) == land
                         and self.threatened(side, i)),
                        key=lambda i: (not i.capital, -i.level))
        kept, spoken = [], set()
        for place in places:
            if len(kept) >= max(1, int(len(ours)*self.GARRISON_CAP)):
                break
            free = [u for u in ours if u.id not in spoken
                    and u.kind in ('Infantry', 'Marines')]
            if not free:
                break
            bound = [u for u in free if self.bound_to(u, place)]
            pick = (min(bound, key=lambda u: u.id) if bound else
                    min(free, key=lambda u: math.dist([u.x, u.y],
                                                      [place.x, place.y])))
            spoken.add(pick.id)
            kept.append(pick)
            if math.dist([pick.x, pick.y],
                         [place.x, place.y]) > self.GARRISON_REACH:
                self.send_troops(pick, 'March', [place.x, place.y])
            else:
                self.dig_or_hold(side, pick)
        return kept

    def bound_to(self, u, place):
        """Is this division holding that place, or on its way to it?"""
        if math.dist([u.x, u.y],
                     [place.x, place.y]) <= self.GARRISON_REACH:
            return True
        return bool(u.order == 'March' and u.destination
                    and math.dist(u.destination,
                                  [place.x, place.y]) <= self.GARRISON_REACH)

    def embarkation_port(self, side, land):
        """The harbour on this ground that troops wait at for shipping."""
        ports = [i for i in self.islands
                 if i.side == side and i.naval and i.supplies > 0
                 and self.land_of([i.x, i.y]) == land]
        if not ports:
            return None
        hulls = [s for s in self.ships
                 if s.side == side and s.alive and s.kind == 'AP']

        def worth(i):
            near = sum(1 for s in hulls
                       if math.dist([s.x, s.y], i.anchor) <= self.QUAY_REACH)
            return (near*4, i.level, i.capital)
        return max(ports, key=worth)

    def hold_the_ground(self, side, land, ours):
        """Nothing to fight here."""
        kept = self.garrison_duty(side, land, ours)
        port = self.embarkation_port(side, land)
        berths = self.berths(side)
        staged = sum(len(u.regiments) for u in self.army_of(side)
                     if port is not None
                     and math.dist([u.x, u.y],
                                   [port.x, port.y]) <= self.EMBARK_REACH)
        for u in ours:
            if u in kept or u.order in ('Embark', 'Retreat'):
                continue
            if u.order == 'Besiege' and u.destination:
                continue
            if (port is not None and staged < berths
                    and u.kind in ('Infantry', 'Marines')
                    and math.dist([u.x, u.y],
                                  [port.x, port.y]) > self.GARRISON_REACH):
                if self.send_troops(u, 'March', [port.x, port.y]):
                    staged += len(u.regiments)
                continue
            self.dig_or_hold(side, u)

    # -- digging ----------------------------------------------------------

    # How far out from a settlement its line is dug.
    LINE_STAND = 3.2

    def dig_or_hold(self, side, u):
        """A division with nothing else to do digs, if there is a line."""
        if u.kind not in ('Infantry', 'Marines'):
            if u.order != 'Hold':
                self.order_troops([u.id], 'Hold')
            return
        work = min((f for f in self.fortifications
                    if f.side == side and not f.finished
                    and self.land_of(f.path[0]) == self.land_of([u.x, u.y])),
                   key=lambda f: self.near_line([u.x, u.y], f)[0],
                   default=None)
        if work is None:
            if u.order != 'Hold':
                self.order_troops([u.id], 'Hold')
            return
        if u.order != 'Fortify' or u.target != work.id:
            self.order_troops([u.id], 'Fortify', work.path[0], work.id)

    def army_fortify(self, side):
        """Mark out a line in front of a place worth holding."""
        unfinished = [f for f in self.fortifications
                      if f.side == side and not f.finished]
        if len(unfinished) >= 2:
            return None
        foes = [u for u in self.infantry
                if self.at_war(side, u.side) and u.alive and not u.embarked]
        for place in sorted((i for i in self.islands if i.side == side),
                            key=lambda i: (not i.capital, -i.level)):
            land = self.land_of([place.x, place.y])
            if land is None:
                continue
            threat = [u for u in foes if self.land_of([u.x, u.y]) == land]
            hostile = [i for i in self.islands
                       if self.may_march_on(side, i)
                       and self.land_of([i.x, i.y]) == land]
            if not threat and not hostile and not place.capital:
                continue
            if any(self.near_line([place.x, place.y], f)[0]
                   < self.LINE_STAND*2.5
                   for f in self.fortifications if f.side == side):
                continue
            toward = ([sum(u.x for u in threat)/len(threat),
                       sum(u.y for u in threat)/len(threat)] if threat
                      else [hostile[0].x, hostile[0].y] if hostile
                      else self.invasion_axis(side, place))
            if toward is None:
                continue
            path = self.line_across(place, toward)
            if path is None:
                continue
            work, _msg = self.lay_fortification(side, path)
            if work is not None:
                return work
        return None

    def invasion_axis(self, side, place):
        """Which way trouble will come from, with none in sight yet."""
        enemies = self.enemies_of(side)
        theirs = [i for i in self.islands if i.side in enemies]
        if not theirs:
            return None
        near = min(theirs, key=lambda i: math.dist([i.x, i.y],
                                                   [place.x, place.y]))
        return [near.x, near.y]

    def line_across(self, place, toward):
        """An arc of dry ground between a settlement and the trouble."""
        angle = math.atan2(toward[1]-place.y, toward[0]-place.x)
        points = []
        for step in (-1, 0, 1):
            swing = angle+step*.62
            spot = self.dry_ground([place.x+math.cos(swing)*self.LINE_STAND,
                                    place.y+math.sin(swing)*self.LINE_STAND])
            if spot is not None and (not points
                                     or math.dist(points[-1], spot) > .8):
                points.append(spot)
        if len(points) < 2:
            return None
        run = sum(math.dist(a, b) for a, b in zip(points, points[1:]))
        return points if run >= 1.0 else None

    # -- getting them to sea ----------------------------------------------

    def army_embark(self, side):
        """Fill the transports from the troops ashore."""
        ships = [s for s in self.ships
                 if s.side == side and s.alive and s.kind == 'AP'
                 and self.lift(s) > 0 and s.order in ('Hold', 'Move', 'Repair')]
        if not ships:
            return 0
        spare = [u for u in self.army_of(side)
                 if u.order in ('Hold', 'Fortify')
                 and u.kind in ('Marines', 'Infantry')]
        if not spare:
            return 0
        # Never strip a landmass of its last defender.
        counts = {}
        for u in self.army_of(side):
            counts[self.land_of([u.x, u.y])] = counts.get(
                self.land_of([u.x, u.y]), 0)+1
        sent = 0
        for ship in ships:
            room = self.lift(ship)
            quay = self.quay(ship)
            shore = ([quay.x, quay.y] if quay is not None
                     else self.nearest_shore([ship.x, ship.y]))
            if shore is None:
                continue
            land = self.land_of(shore)
            able = [u for u in spare
                    if self.land_of([u.x, u.y]) == land
                    and counts.get(land, 0) > 1]
            able.sort(key=lambda u: (u.kind != 'Marines',
                                     math.dist([u.x, u.y], [ship.x, ship.y])))
            for u in able:
                if len(u.regiments) > room:
                    continue
                self.send_troops(u, 'Embark', [ship.x, ship.y], ship.id)
                room -= len(u.regiments)
                spare.remove(u)
                counts[land] -= 1
                sent += 1
                if room <= 0 or counts.get(land, 0) <= 1:
                    break
        return sent

    # -- the conference ---------------------------------------------------

    def run_army(self, side, buying=False):
        """Everything the land staff does on one cycle."""
        if buying:
            self.army_purchase(side)
            self.army_fortify(side)
        self.army_embark(side)
        self.army_orders(side)
