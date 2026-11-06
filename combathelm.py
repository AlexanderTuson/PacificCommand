"""Local surface maneuvering. Strategic orders survive temporary evasive legs."""
import math

WARSHIPS = ('BB', 'CA', 'CL', 'DD')

# The three fighting orders. They share the station machinery — a point to
# hold and something to hold it against — and differ in how a ship wants
# to stand in relation to what she is fighting. Defined here rather than
# in simulation because the helm is the lower of the two modules.
COMBAT_ORDERS = ('Engage', 'Torpedo attack', 'Bombard')


class CombatHelm:
    def fighting_range(self, ship, enemy, style=1.0):
        """Keep our own useful range; a screen does not set a BB's range."""
        reach = self.ship_gun_range(ship)
        stand = reach * min(.92, max(.72, .86 * style))
        if enemy.kind in ('DD', 'CL') and reach > 9:
            stand = max(stand, min(reach * .94, 8.5))
        return max(3.0, stand)

    def escape_point(self, ship, threats, length=24.0):
        """Choose a clear first escape leg using known positions only."""
        start = [ship.x, ship.y]
        zones = self.battery_zones(ship.side)
        best, score = start, -float('inf')
        for degrees in range(0, 360, 15):
            angle = math.radians(degrees)
            point = [ship.x + math.cos(angle)*length,
                     ship.y + math.sin(angle)*length]
            if not self.board.clear(start, point):
                continue
            if not self.board.safe_leg(start, point, zones):
                continue
            # Penalize crossing a threat, even if the far endpoint is safe.
            samples = [[ship.x+(point[0]-ship.x)*t/4,
                        ship.y+(point[1]-ship.y)*t/4] for t in (1, 2, 3, 4)]
            gain = min((math.dist(point, p)-math.dist(start, p) for p in threats),
                       default=0)
            exposure = sum(max(0, 16-math.dist(q, p)) for q in samples for p in threats)
            turn = abs((angle-ship.heading+math.pi) % math.tau-math.pi)
            value = gain-exposure*.8-turn*.3
            if value > score:
                best, score = point, value
        return best

    def tactical_move(self, ship, dt, enemies, destination=None):
        """Own this tick's helm when fighting or escaping; return ownership.

        Only supplied sightings and nearby visible wakes are used. A temporary
        combat leg never replaces the player's or staff's strategic destination.
        """
        if ship.kind not in WARSHIPS:
            return False
        enemies = [e for e in enemies if e.alive and self.at_war(ship.side, e.side)
                   and math.dist([ship.x, ship.y], [e.x, e.y]) < 28
                   and self.board.clear([ship.x, ship.y], [e.x, e.y])]
        armed = [e for e in enemies if e.kind in WARSHIPS]
        # Wakes become actionable only at visual distance with a clear sightline.
        wakes = []
        for t in self.torpedoes:
            if not self.at_war(ship.side, t.side) or math.dist([ship.x, ship.y], [t.x, t.y]) > 2.5:
                continue
            if not self.board.clear([ship.x, ship.y], [t.x, t.y]):
                continue
            rx, ry = ship.x-t.x, ship.y-t.y
            along = rx*t.dx+ry*t.dy
            if along > 0 and abs(rx*t.dy-ry*t.dx) < 1.5:
                wakes.append(t)

        phase = ship.attack_run
        if phase == 'out':
            if ship.attack_origin is None:
                nearest = min(armed or enemies,
                              key=lambda e: math.hypot(e.x-ship.x, e.y-ship.y), default=None)
                if nearest:
                    ship.attack_origin = [nearest.x, nearest.y]
                else:
                    ship.attack_origin = [ship.x-math.cos(ship.heading)*6,
                                          ship.y-math.sin(ship.heading)*6]
            clear = math.dist([ship.x, ship.y], ship.attack_origin) > 13
            clear = clear and all(math.hypot(e.x-ship.x, e.y-ship.y) > 12 for e in armed)
            if clear:
                ship.attack_run = 'regroup'
                ship.attack_ready_at = self.time+8
        elif phase == 'regroup' and self.time >= ship.attack_ready_at:
            ship.attack_run = ''
            ship.attack_origin = None
        escaping = ship.attack_run in ('out', 'regroup')
        enemy = min(armed or enemies, key=lambda e: math.hypot(e.x-ship.x, e.y-ship.y),
                    default=None)
        preferred = next((e for e in enemies if e.id == ship.target), None)
        if preferred and not (enemy and enemy.kind == 'DD' and
                              math.hypot(enemy.x-ship.x, enemy.y-ship.y) < 9):
            enemy = preferred
        formation = self.formation_for(ship.id)
        automatic = self.automatic(ship.side) or ship.auto or bool(formation and formation.auto)
        repair_danger = (ship.order == 'Repair' or (automatic and ship.order == 'Move')) and any(
            math.hypot(e.x-ship.x, e.y-ship.y) < e.gun_range+3 for e in armed)
        withdrawing = bool(formation and formation.mission == 'Withdraw')
        engage = ship.order in COMBAT_ORDERS or (not destination and ship.order == 'Hold')
        if not escaping and not wakes and not repair_danger and not (enemy and (engage or withdrawing)):
            return False
        # Hold-fire orders still permit escape/evasion, but never start an attack.
        if ship.weapons == 'Hold fire' and not (escaping or wakes or repair_danger or withdrawing):
            return False
        if not enemy and not escaping and not wakes:
            return False

        retreat = escaping or repair_danger or withdrawing
        origin = ship.attack_origin
        point = [enemy.x, enemy.y] if enemy else origin
        if point is None:
            point = [ship.x+math.cos(ship.heading)*10, ship.y+math.sin(ship.heading)*10]
        d = math.dist([ship.x, ship.y], point)
        # A torpedo run is something a ship is *told* to make. It used to
        # begin on its own whenever a light ship found a heavy one with no
        # other role set — which is why a cruiser ordered to engage would
        # charge to five miles and be shot to pieces. The player asked for
        # a gun action and got a torpedo attack. 'Engage' now sets the
        # gunline role, so that fallback cannot fire behind the order; it
        # survives only for a ship with no role at all.
        attack = (not retreat and ship.weapons in ('All weapons', 'Torpedoes only')
                  and ship.torpedoes > 0 and enemy is not None
                  and (ship.tactical_role == 'torpedo' or ship.attack_run == 'in'
                       or (not ship.tactical_role and ship.kind in ('DD', 'CL')
                           and enemy.kind in ('BB', 'CA'))))
        if attack:
            ship.attack_run = 'in'
        stand = (self.TORPEDO_RUN if attack else ship.tactical_range or
                 (self.fighting_range(ship, enemy) if enemy else 12))
        # Range control starts outside gun range, before unanswered fire costs speed.
        if enemy and not retreat and not attack and d > max(stand+4, self.ship_gun_range(ship)+2) and not wakes:
            return False
        speed = self.ship_speed(ship) * (1.0 if retreat or wakes or attack else .75)
        zones = self.battery_zones(ship.side)
        start = [ship.x, ship.y]
        rudder = self.turn_rate(ship)
        candidates = [ship.heading] + [math.radians(a) for a in range(0, 360, 15)]
        best, best_score = ship.heading, -float('inf')
        for heading in candidates:
            # Predict a short curved path using the same rudder limit as execution.
            x, y, h = ship.x, ship.y, ship.heading
            valid = True
            danger = 0.0
            for step in range(1, 5):
                delta = (heading-h+math.pi) % math.tau-math.pi
                limit = rudder*.75
                h += max(-limit, min(limit, delta))
                q = [x+math.cos(h)*speed/60*.75, y+math.sin(h)*speed/60*.75]
                if not self.board.clear([x,y], q) or not self.board.safe_leg([x,y], q, zones):
                    valid = False
                    break
                x,y = q
                for t in wakes:
                    tx,ty = t.x+t.dx*42*t.pace/60*step*.75, t.y+t.dy*42*t.pace/60*step*.75
                    danger += max(0, 1.5-math.hypot(x-tx,y-ty))*30
            if not valid:
                continue
            distance_after = math.dist([x,y], point)
            bearing = math.degrees(math.atan2(point[1]-y,point[0]-x)-h) % 360
            # Hook supplied by World, avoiding a circular import of ship models.
            guns = self.firing_fraction(ship.kind, bearing)
            if retreat:
                threats = [[e.x,e.y] for e in armed] or [point]
                value = min(math.dist([x,y],p)-math.dist(start,p) for p in threats)*12
            else:
                # Station is a band, not a line. Holding one exact range
                # is only possible by steaming in a circle around the
                # enemy, which means lying beam-on to him for the whole
                # action — and that is precisely what we are trying not to
                # do. Given a mile or so of slack she weaves instead:
                # closing on an angled bearing until she is inside the
                # band, opening on the opposite one until she is outside
                # it. Both legs keep the full broadside bearing, and the
                # average aspect she shows is about half what circling
                # would show. This is the zig-zag of a real gun action.
                drift = max(0.0, abs(distance_after-stand)-self.STATION_SLACK)
                value = -drift*5 + guns*1.5
                if not attack:
                    # What we offer them in return, which the helm used to
                    # ignore entirely: it counted our guns bearing and
                    # nothing else, so every ship settled flat broadside.
                    # That brings no more guns to bear than thirty degrees
                    # does — the arcs are already open — and hands the
                    # enemy the whole length of the ship to aim at, every
                    # shell arriving square instead of glancing off. The
                    # exposure goes with the sine of the bearing, so this
                    # one term is what makes a ship fight at an angle.
                    value -= abs(math.sin(math.radians(bearing)))*self.ANGLE_WEIGHT
                    value -= sum(max(0,8-math.dist([x,y],[e.x,e.y]))*2
                                 for e in armed if e.kind in ('DD','CL'))
                if ship.tactical_role in ('rally','flank','reserve') and ship.station:
                    value -= math.dist([x,y],ship.station)*2
            turn = abs((heading-ship.heading+math.pi) % math.tau-math.pi)
            value -= danger + turn*.12
            if value > best_score:
                best, best_score = heading, value
        if best_score == -float('inf'):
            # Do not fall back to an unsafe strategic route when locally boxed in.
            if self.recorder is not None:
                self.recorder.decision(self, ship, 'helm', boxed_in=True)
            return True
        if self.recorder is not None and self.recorder.on('decision'):
            self.recorder.decision(
                self, ship, 'helm',
                heading=round(math.degrees(best) % 360, 1),
                was=round(math.degrees(ship.heading) % 360, 1),
                score=round(best_score, 3), stand=round(stand, 2),
                range=round(d, 2), retreat=bool(retreat), attack=bool(attack),
                role=ship.tactical_role, run=ship.attack_run,
                enemy=enemy.id if enemy else None,
                wakes=len(wakes), speed=round(speed, 2))
        self.steer(ship, best, dt)
        q = [ship.x+math.cos(ship.heading)*speed/60*dt,
             ship.y+math.sin(ship.heading)*speed/60*dt]
        if self.board.clear(start,q) and self.board.safe_leg(start,q,zones):
            ship.x,ship.y = q
        return True
