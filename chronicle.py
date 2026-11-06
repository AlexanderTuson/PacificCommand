"""The campaign chronicle: a structured record of everything that happened.

The game already keeps a human-readable log and a battle archive. Those are
written for a player reading the screen. This is written for a reader — human
or machine — reconstructing the war afterwards: who moved where, who shot whom
how many times, how long a ship was at sea, and what state the theatre was in
when each engagement opened.

Everything here is observational. The chronicle never influences the simulation.

Storage is bounded on purpose. Position tracks are sampled rather than
continuous, a sample is only kept when a ship has actually moved, and gunnery
is aggregated into one record per attacker/victim/weapon rather than one per
shell. A long campaign lands in the low megabytes.
"""
import json
import math

VERSION = 2
SAMPLE_MINUTES = 12      # how often a ship's position may be recorded
MOVED_ENOUGH = 2.0       # nautical miles before a new track point is worth keeping
MAX_TRACK_POINTS = 1600  # per ship; older points thin out rather than being dropped
SNAPSHOT_MINUTES = 10    # how often an open battle records its geometry


def _round(value, places=1):
    return round(value, places)


class Chronicle:
    def __init__(self):
        self.events = []        # [time, kind, payload]
        self.dossiers = {}      # ship id -> career record
        self.tracks = {}        # ship id -> [[time, x, y], ...]
        self.duels = {}         # "attacker|victim|weapon" -> exchange totals
        self.snapshots = {}     # battle id -> [{time, units:[...]}, ...]
        self.next_sample = 0.0
        self._observations = {}
        self._last_snapshot = {}
        self._last_order = {}
        # Set by the flight recorder while it is armed, so everything that
        # already passes through here lands in the recording too without
        # every call site having to know the recorder exists. Never saved:
        # it is a live callback, not part of the record.
        self.mirror = None

    # ---------------------------------------------------------------- events

    def record(self, time, event, **payload):
        self.events.append([_round(time, 2), event, payload])
        if self.mirror is not None:
            self.mirror(time, event, payload)

    # -------------------------------------------------------------- dossiers

    def dossier(self, ship):
        entry = self.dossiers.get(ship.id)
        if entry is None:
            entry = self.dossiers[ship.id] = {
                'id': ship.id, 'name': ship.name, 'kind': ship.kind, 'side': ship.side,
                'commissioned': None, 'commissioned_at': None, 'origin': None,
                'distance': 0.0, 'minutes_underway': 0.0, 'orders': 0,
                'shots_fired': 0, 'hits_landed': 0, 'damage_dealt': 0.0,
                'hits_taken': 0, 'damage_taken': 0.0,
                'kills': [], 'battles': [], 'fate': None,
            }
        return entry

    def commissioned(self, world, ship, base=None, starting=False):
        entry = self.dossier(ship)
        entry['commissioned'] = _round(world.time, 2)
        entry['commissioned_at'] = (('chartered at '+base.name if base else 'chartered convoy')
                                   if ship.group=='Civilian convoy' else
                                   base.name if base else 'pre-war establishment' if starting else 'reinforcement')
        entry['civilian'] = ship.group=='Civilian convoy'
        entry['origin'] = [_round(ship.x), _round(ship.y)]
        self.record(world.time, 'commissioned', ship=ship.id, name=ship.name,
                    kind=ship.kind, side=ship.side,
                    base=base.name if base else None, starting=bool(starting))

    def sunk(self, world, ship, by, cause):
        entry = self.dossier(ship)
        place = world.board.battle_place(ship.x, ship.y)
        entry['fate'] = {'time': _round(world.time, 2), 'by': by or None, 'cause': cause,
                         'position': [_round(ship.x), _round(ship.y)], 'place': place}
        owner_id=getattr(ship,'last_attacker_id',None)
        killer = self._find(world, by) if owner_id is None else world.entity(owner_id)
        killer_entry=self.dossier(killer) if killer is not None and hasattr(killer,'kind') else self.dossiers.get(owner_id)
        if killer_entry is not None:
            killer_entry['kills'].append(
                {'time': _round(world.time, 2), 'victim': ship.name, 'kind': ship.kind,
                 'side': ship.side, 'place': place})
        self.record(world.time, 'sunk', ship=ship.id, name=ship.name, kind=ship.kind,
                    side=ship.side, by=by or None, cause=cause, place=place,
                    position=[_round(ship.x), _round(ship.y)])

    def _find(self, world, name):
        if not name:
            return None
        return next((s for s in world.ships if s.name == name), None)

    # --------------------------------------------------------------- gunnery

    def exchange(self, world, attacker, victim, amount, weapon, hit):
        """One shot or salvo, aggregated into a running attacker/victim total."""
        attacker_name = getattr(attacker, 'name', attacker) or 'unknown'
        key = f'{attacker_name}|{victim.name}|{weapon}'
        record = self.duels.get(key)
        if record is None:
            record = self.duels[key] = {
                'attacker': attacker_name, 'victim': victim.name, 'weapon': weapon,
                'attacker_side': getattr(attacker, 'side', ''), 'victim_side': victim.side,
                'shots': 0, 'hits': 0, 'damage': 0.0,
                'first': _round(world.time, 2), 'last': _round(world.time, 2),
                'opened_range': None,
            }
        record['shots'] += 1
        record['last'] = _round(world.time, 2)
        if record['opened_range'] is None and hasattr(attacker, 'x'):
            record['opened_range'] = _round(math.hypot(attacker.x - victim.x, attacker.y - victim.y))
        if hit:
            record['hits'] += 1
            record['damage'] = _round(record['damage'] + amount, 1)
        if hasattr(attacker, 'id'):
            book = self.dossier(attacker)
            book['shots_fired'] += 1
            if hit:
                book['hits_landed'] += 1
                book['damage_dealt'] = _round(book['damage_dealt'] + amount, 1)
        if hit:
            book = self.dossier(victim)
            book['hits_taken'] += 1
            book['damage_taken'] = _round(book['damage_taken'] + amount, 1)
            battles=[b for b in world.battles if b.ended is None and victim.id in b.participants]
            if battles:
                battle=max(battles,key=lambda b:b.last_action)
                if not battle.damage:
                    battle.damage={'Blue':0.0,'Red':0.0}
                    for uid,initial in battle.forces.items():
                        unit=world.entity(int(uid))
                        if unit and initial['side'] in battle.damage:
                            hp=getattr(unit,'hp',getattr(unit,'garrison',initial['health']))
                            battle.damage[initial['side']]+=max(0,initial['health']-hp)
                if victim.side in battle.damage:
                    battle.damage[victim.side]+=amount

    # ----------------------------------------------------------------- orders

    def ordered(self, world, ship, order, point, target):
        """Record a change of orders, not the automatic nudges that restate one.

        Station-keeping re-issues the same order every few minutes with a
        slightly different berth; logging each one would bury the real
        decisions and bloat the file for no gain.
        """
        entry = self.dossier(ship)
        entry['orders'] += 1
        previous = self._last_order.get(ship.id)
        current = (order, target)
        if previous is not None:
            was, last_point, when = previous
            same_spot = (point is None and last_point is None) or (
                point is not None and last_point is not None
                and math.dist(point, last_point) < 12)
            if was == current and same_spot and world.time-when < 720:
                return
        self._last_order[ship.id] = (current, list(point) if point else None, world.time)
        name = None
        if target is not None:
            unit = world.entity(target)
            name = getattr(unit, 'name', None)
        self.record(world.time, 'order', ship=ship.id, name=ship.name, order=order,
                    position=[_round(ship.x), _round(ship.y)],
                    to=[_round(point[0]), _round(point[1])] if point else None,
                    target=name)

    # ----------------------------------------------------------------- tracks

    def sample(self, world):
        """Record where everyone is, sparsely, and keep the distance ledger."""
        if world.time < self.next_sample:
            return
        first = self.next_sample == 0
        self.next_sample = world.time + SAMPLE_MINUTES
        for ship in world.ships:
            if not ship.alive:
                continue
            track = self.tracks.setdefault(ship.id, [])
            entry = self.dossier(ship)
            previous=self._observations.get(ship.id)
            self._observations[ship.id]=[world.time,ship.x,ship.y]
            if previous is not None:
                moved=math.dist([ship.x,ship.y],previous[1:])
                elapsed=max(0,world.time-previous[0])
                entry['distance']=_round(entry['distance']+moved,1)
                if moved>.4:
                    entry['minutes_underway']=_round(entry['minutes_underway']+elapsed,1)
            if track and math.dist([ship.x,ship.y],track[-1][1:])<MOVED_ENOUGH and not first:
                continue
            track.append([_round(world.time, 1), _round(ship.x), _round(ship.y)])
            if len(track) > MAX_TRACK_POINTS:
                # Thin the older half rather than forgetting where a ship started.
                half = len(track) // 2
                self.tracks[ship.id] = track[:half:2] + track[half:]

    # --------------------------------------------------------------- battles

    def battle_opened(self, world, battle):
        self.record(world.time, 'battle_opened', battle=battle.id, name=battle.name,
                    category=battle.category, position=[_round(battle.x), _round(battle.y)])

    def battle_closed(self, world, battle):
        self.record(world.time, 'battle_closed', battle=battle.id, name=battle.name,
                    result=battle.result,
                    minutes=_round((battle.ended or world.time) - battle.started, 1),
                    losses=[{'name': v['name'], 'side': v['side'], 'type': v['type'],
                             'by': v.get('by')} for v in battle.losses])
        for key in battle.forces:
            unit = world.entity(int(key))
            if unit is not None and hasattr(unit, 'kind'):
                entry = self.dossier(unit)
                if battle.name not in entry['battles']:
                    entry['battles'].append(battle.name)

    def battle_snapshot(self, world, battle):
        """Freeze the geometry of an engagement: who was where, relative to the action."""
        if world.time - self._last_snapshot.get(battle.id, -999) < SNAPSHOT_MINUTES:
            return
        self._last_snapshot[battle.id] = world.time
        units = []
        for key in battle.forces:
            unit = world.entity(int(key))
            if unit is None:
                continue
            health = getattr(unit, 'hp', getattr(unit, 'garrison', 0))
            units.append({
                'name': unit.name, 'side': unit.side,
                'kind': getattr(unit, 'kind', 'base'),
                'bearing': _round(math.degrees(math.atan2(unit.y - battle.y, unit.x - battle.x)), 0),
                'range': _round(math.hypot(unit.x - battle.x, unit.y - battle.y)),
                'health': _round(health),
                'course': _round(math.degrees(getattr(unit, 'heading', 0)) % 360, 0) if hasattr(unit, 'heading') else None,
            })
        if units:
            self.snapshots.setdefault(battle.id, []).append(
                {'time': _round(world.time, 1), 'units': units})

    # ---------------------------------------------------------------- theatre

    def captured(self, world, island, side, by):
        self.record(world.time, 'base_captured', base=island.name, side=side,
                    by=getattr(by, 'name', None),
                    position=[_round(island.x), _round(island.y)])

    def built(self, world, base, item, side):
        self.record(world.time, 'construction', base=base.name, item=item, side=side)

    def convoy(self, world, ship, outcome, base):
        self.dossier(ship)['voyage_outcome']={'outcome':outcome,'time':world.time,'health':ship.hp}
        self.record(world.time, 'convoy', name=ship.name, side=ship.side, outcome=outcome,
                    base=getattr(base, 'name', None), ship=ship.id,
                    cargo=ship.cargo, goods=ship.goods, trade_value=ship.trade_value,
                    material=ship.material, material_amount=ship.material_amount,
                    position=[_round(ship.x), _round(ship.y)])

    def rumour(self, world, report):
        """Keep the whisper and what was actually true, so the history can judge it."""
        self.record(world.time, 'rumour', source=report['source'],
                    confidence=report['confidence'], text=report['text'],
                    claimed={'position': report['position'], 'strength': report['strength'],
                             'destination': report['destination']},
                    truth=report.get('truth'), stale=report.get('stale', False))

    def sighted(self, world, side, unit):
        self.record(world.time, 'first_contact', side=side, target=unit.name,
                    kind=getattr(unit, 'kind', ''),
                    position=[_round(unit.x), _round(unit.y)])

    # ----------------------------------------------------------- persistence

    def data(self):
        # The dedup and sampling clocks are part of the state: without them a
        # reloaded campaign would re-record orders it had already filed.
        return {'version': VERSION, 'events': self.events, 'dossiers': self.dossiers,
                'tracks': self.tracks, 'duels': self.duels, 'snapshots': self.snapshots,
                'next_sample': self.next_sample, 'observations': self._observations,
                'last_order': {str(k): [v[0][0], v[0][1], v[1], v[2]]
                               for k, v in self._last_order.items()},
                'last_snapshot': {str(k): v for k, v in self._last_snapshot.items()}}

    @classmethod
    def from_data(cls, data):
        c = cls()
        if not data:
            return c
        c.events = data.get('events', [])
        c.dossiers = {int(k): v for k, v in data.get('dossiers', {}).items()}
        c.tracks = {int(k): v for k, v in data.get('tracks', {}).items()}
        c.duels = data.get('duels', {})
        c.snapshots = {int(k): v for k, v in data.get('snapshots', {}).items()}
        c.next_sample = data.get('next_sample', 0.0)
        c._observations={int(k):v for k,v in data.get('observations',{}).items()}
        if data.get('version',1)<2:
            for ident,entry in c.dossiers.items():
                track=c.tracks.get(ident,[])
                entry['legacy_distance']=entry['distance']
                entry['legacy_minutes_underway']=entry['minutes_underway']
                entry['distance']=round(sum(math.dist(a[1:],b[1:]) for a,b in zip(track,track[1:])),1)
                entry['minutes_underway']=0.0
                entry['movement_note']='Distance is a sampled lower bound; underway time starts at the recovery update.'
            for time,kind,event in c.events:
                if kind=='commissioned' and time>360 and event.get('kind')=='AK' and event.get('starting'):
                    event['starting']=False
                    book=c.dossiers.get(event.get('ship'))
                    if book:book['commissioned_at']='chartered convoy';book['civilian']=True
        c._last_order = {int(k): ((v[0], v[1]), v[2], v[3])
                         for k, v in data.get('last_order', {}).items()}
        c._last_snapshot = {int(k): v for k, v in data.get('last_snapshot', {}).items()}
        return c

    # --------------------------------------------------------------- export

    def report(self, world):
        """A self-contained record of the war, ready for a reader to work from."""
        from nations import nation
        from simulation import datestamp as clock

        ships = {s.id: s for s in world.ships}
        for entry in self.dossiers.values():
            ship = ships.get(entry['id'])
            entry['status'] = ('sunk' if entry['fate'] else
                               'afloat' if ship and ship.hp > 0 else 'unaccounted')
            if ship is not None and ship.hp > 0:
                entry['health'] = _round(ship.hp)
                entry['position'] = [_round(ship.x), _round(ship.y)]
        return {
            'format': 'pacific-command-chronicle',
            'version': VERSION,
            'generated_at_minute': _round(world.time, 2),
            'generated_at_clock': clock(world.time),
            'note': ('Times are simulated minutes from campaign start, which is 1 March 1942; '
                     'clock strings are DD Mon YYYY HH:MM. A campaign runs for months, while a '
                     'single engagement runs for hours. Positions are board coordinates in '
                     'nautical miles, x east and y south, on a 960 x 640 board. Bearings are '
                     'degrees from the engagement centre, 0 = east, increasing clockwise.'),
            'sides': {side: nation(index)['name'] for side, index in world.nations.items()},
            'winner': world.winner,
            'economy': dict(world.money),
            'bases': [{'name': i.name, 'side': i.side, 'capital': i.capital,
                       'position': [_round(i.x), _round(i.y)], 'port': _round(i.port),
                       'garrison': _round(i.garrison), 'battery': _round(i.battery)}
                      for i in world.islands],
            'geography': [{'name': f['name'], 'kind': f['kind'],
                           'position': [_round(f['x']), _round(f['y'])]}
                          for f in world.board.features],
            'ships': list(self.dossiers.values()),
            'engagements': [{
                'id': b.id, 'name': b.name, 'category': b.category,
                'opened': _round(b.started, 2), 'opened_clock': clock(b.started),
                'closed': _round(b.ended, 2) if b.ended is not None else None,
                'result': b.result, 'summary': b.summary,
                'position': [_round(b.x), _round(b.y)],
                'forces': b.forces, 'final_states': b.final_states,
                'losses': b.losses, 'objectives': b.objectives,
                'timeline': b.events,
                'geometry': self.snapshots.get(b.id, []),
            } for b in world.battles],
            'exchanges': list(self.duels.values()),
            'tracks': {str(k): v for k, v in self.tracks.items()},
            'events': self.events,
            'log': world.log,
        }

    def export(self, world, path):
        with open(path, 'w', encoding='utf8') as handle:
            json.dump(self.report(world), handle, separators=(',', ':'))
        return path
