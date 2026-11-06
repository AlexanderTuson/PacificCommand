"""A flight recorder: enough detail to rebuild an action shell by shell.

The chronicle next door is deliberately lossy. It aggregates gunnery into
one row per attacker, victim and weapon, samples positions every twelve
minutes, and is carried inside the save file — all of which is right for
a record a player reads and a campaign that runs for months.

This is the other thing. When it is armed it writes down every salvo, every
torpedo from launch to resolution, every hit and what angle it arrived at,
and the full state of every ship on a fixed interval. A minute of a fleet
action is a few thousand rows. You could not ship a campaign with this
running, and you would not want to: it exists so that a question like 'why
did that cruiser lose' can be answered from the data instead of guessed at.

Three rules it keeps:

  * **It never touches the simulation.** Nothing here consumes random
    numbers, mutates a ship, or changes a decision. There is a test that
    runs the same seed with the recorder on and off and compares the
    worlds afterwards; if that test ever fails, the recorder is lying
    about the thing it is supposed to be observing.
  * **It streams.** Rows go to disk as they happen, so a run that crashes
    or is killed still leaves everything up to the crash, and memory does
    not grow with the length of the run.
  * **It is bounded.** A row cap stops a runaway script filling the disk.

The format is JSON Lines: one self-describing object per line, which can
be read back by `Replay`, by pandas, or by anything that can read a text
file. The first line is a header giving the schema version and what the
run was.
"""
import json
import math
import time as _clock

VERSION = 1

# Every channel, with what it costs and what it is for. Arm only what the
# question needs: 'state' on a long campaign is far and away the largest.
CHANNELS = {
    'salvo':     'every gun salvo: who, at what, from where, bearing, hit, damage',
    'torpedo':   'launches, legs of the run, and how each one ended',
    'damage':    'every application of damage, with the angle it arrived at',
    'shore':     'coastal batteries firing, and bombardment landing ashore',
    'state':     'position, heading, speed, hull, ammo and orders of every ship',
    'decision':  'target selection and helm choices, with the scores behind them',
    'order':     'orders issued, by the player and by either staff',
    'event':     'sinkings, captures, battles opening and closing, landings',
}
# What you get with no channels named: everything that reconstructs an
# action, and nothing that explains it. Decisions and state are the two
# expensive ones and are opt-in.
DEFAULT = ('salvo', 'torpedo', 'damage', 'shore', 'order', 'event')


class Recorder:
    """Writes rows. Armed by World.start_recording, never created by hand.

    `interval` is how often the 'state' channel samples, in simulated
    minutes; the default of a quarter-minute is the finest the simulation
    itself runs at, so nothing between two samples is ever missed.
    """

    def __init__(self, path=None, channels=DEFAULT, interval=.25,
                 limit=4_000_000, note=''):
        self.channels = frozenset(channels)
        self.interval = interval
        self.limit = limit
        self.rows = 0
        self.dropped = 0
        self.path = str(path) if path else None
        self.keep = [] if path is None else None   # in memory when no file
        self._file = open(self.path, 'w', encoding='utf-8') if self.path else None
        self._next_state = -1e9
        self._began = _clock.time()
        self.write('header', 0.0, version=VERSION, note=note,
                   channels=sorted(self.channels), interval=interval,
                   started=_clock.strftime('%Y-%m-%dT%H:%M:%S'))

    # -- the hot path ------------------------------------------------------

    def on(self, channel):
        return channel in self.channels

    def write(self, kind, when, /, **fields):
        """One row. Cheap enough to call from inside the gunnery loop.

        The two leading parameters are positional-only, because the
        payload is arbitrary keywords from a dozen call sites and one of
        them is certain to want a field called 'kind' sooner or later.
        """
        if self.rows >= self.limit:
            self.dropped += 1
            return
        fields['t'] = round(when, 3)
        fields['k'] = kind
        self.rows += 1
        if self._file is not None:
            # default=str so one odd value in a payload can never bring a
            # run down; a recorder that crashes the thing it is observing
            # is worse than useless.
            self._file.write(json.dumps(fields, separators=(',', ':'),
                                        default=str)+'\n')
        else:
            self.keep.append(fields)

    def close(self):
        if self._file is not None:
            self.write('footer', 0.0, rows=self.rows, dropped=self.dropped,
                       seconds=round(_clock.time()-self._began, 2))
            self._file.close()
            self._file = None

    # -- what the simulation hands it --------------------------------------

    @staticmethod
    def _unit(u):
        """The identity and state of one ship or harbour, compactly."""
        if u is None:
            return None
        out = {'id': getattr(u, 'id', None), 'name': getattr(u, 'name', str(u)),
               'side': getattr(u, 'side', ''), 'kind': getattr(u, 'kind', 'base'),
               'x': round(getattr(u, 'x', 0.0), 3), 'y': round(getattr(u, 'y', 0.0), 3)}
        if hasattr(u, 'heading'):
            out['hdg'] = round(math.degrees(u.heading) % 360, 1)
        if hasattr(u, 'hp'):
            out['hp'] = round(u.hp, 2)
        elif hasattr(u, 'garrison'):
            out['garrison'] = round(u.garrison, 2)
            out['battery'] = round(getattr(u, 'battery', 0.0), 2)
        return out

    def salvo(self, world, firer, target, /, **detail):
        if 'salvo' not in self.channels:
            return
        self.write('salvo', world.time, by=self._unit(firer),
                   at=self._unit(target), **detail)

    def damage(self, world, victim, amount, weapon, source, /, **detail):
        if 'damage' not in self.channels:
            return
        self.write('damage', world.time, at=self._unit(victim),
                   by=self._unit(source) if source is not None else None,
                   amount=round(amount, 3), weapon=weapon, **detail)

    def torpedo(self, world, phase, /, **detail):
        if 'torpedo' not in self.channels:
            return
        self.write('torpedo', world.time, phase=phase, **detail)

    def shore(self, world, island, target, /, **detail):
        if 'shore' not in self.channels:
            return
        self.write('shore', world.time, by=self._unit(island),
                   at=self._unit(target), **detail)

    def order(self, world, ship, order, point, target, manual, intent, /):
        if 'order' not in self.channels:
            return
        self.write('order', world.time, ship=ship.id, name=ship.name,
                   side=ship.side, order=order,
                   point=[round(p, 3) for p in point] if point else None,
                   target=target, manual=bool(manual), intent=intent)

    def event(self, world, what, /, **fields):
        if 'event' not in self.channels:
            return
        self.write('event', world.time, what=what, **fields)

    def decision(self, world, ship, what, /, **fields):
        if 'decision' not in self.channels:
            return
        self.write('decision', world.time, ship=ship.id, name=ship.name,
                   what=what, **fields)

    def state(self, world):
        """Every ship afloat, on the interval. The bulk of any recording."""
        if 'state' not in self.channels or world.time < self._next_state:
            return
        self._next_state = world.time+self.interval
        for s in world.ships:
            if not s.alive:
                continue
            self.write('state', world.time, ship=s.id, name=s.name, side=s.side,
                       kind=s.kind, x=round(s.x, 3), y=round(s.y, 3),
                       hdg=round(math.degrees(s.heading) % 360, 1),
                       hp=round(s.hp, 2), ammo=round(s.ammo, 2),
                       fish=round(s.torpedoes, 2), fire=round(s.fire, 3),
                       flood=round(s.flooding, 3), engine=round(s.engine, 3),
                       order=s.order, target=s.target,
                       station=[round(v, 2) for v in s.station] if s.station else None,
                       dest=[round(v, 2) for v in s.destination] if s.destination else None,
                       role=s.tactical_role, run=s.attack_run,
                       convoy=bool(s.convoy), group=s.group)


class Replay:
    """Reads a recording back and answers questions about it."""

    def __init__(self, rows):
        self.rows = list(rows)
        self.header = next((r for r in self.rows if r.get('k') == 'header'), {})

    @classmethod
    def load(cls, path):
        rows = []
        with open(path, encoding='utf-8') as handle:
            for line in handle:
                line = line.strip()
                if line:
                    rows.append(json.loads(line))
        return cls(rows)

    def of(self, kind):
        return [r for r in self.rows if r.get('k') == kind]

    def between(self, start, end):
        return Replay([r for r in self.rows
                       if r.get('k') in ('header',) or start <= r.get('t', 0) <= end])

    def ship(self, ident):
        """Everything involving one ship, by id or by name."""
        def mine(r):
            for key in ('ship', 'id'):
                if r.get(key) == ident:
                    return True
            for key in ('by', 'at'):
                side = r.get(key)
                if isinstance(side, dict) and ident in (side.get('id'), side.get('name')):
                    return True
            return r.get('name') == ident
        return Replay([r for r in self.rows if mine(r)])

    def track(self, ident):
        """The path a ship took: [(time, x, y, heading), ...]."""
        out = []
        for r in self.of('state'):
            if ident in (r.get('ship'), r.get('name')):
                out.append((r['t'], r['x'], r['y'], r['hdg']))
        return out

    def gunnery(self):
        """Shots, hits and damage per firer — rebuilt from the salvo rows."""
        tally = {}
        for r in self.of('salvo'):
            who = r['by']['name']
            row = tally.setdefault(who, {'side': r['by']['side'], 'shots': 0,
                                         'hits': 0, 'damage': 0.0, 'ranges': []})
            row['shots'] += 1
            row['ranges'].append(r.get('range', 0.0))
            if r.get('hit'):
                row['hits'] += 1
                row['damage'] += r.get('damage', 0.0)
        for row in tally.values():
            spans = row.pop('ranges')
            row['mean_range'] = round(sum(spans)/max(1, len(spans)), 2)
            row['damage'] = round(row['damage'], 1)
            row['hit_rate'] = round(row['hits']/max(1, row['shots']), 3)
        return tally

    def torpedoes(self):
        """Every torpedo, matched from launch to outcome."""
        runs = {}
        for r in self.of('torpedo'):
            key = r.get('fish')
            if key is None:
                continue
            runs.setdefault(key, {})[r['phase']] = r
        return runs

    def summary(self):
        kinds = {}
        for r in self.rows:
            kinds[r.get('k', '?')] = kinds.get(r.get('k', '?'), 0)+1
        span = [r['t'] for r in self.rows if r.get('t')]
        return {'rows': len(self.rows), 'kinds': kinds,
                'from': min(span) if span else 0, 'to': max(span) if span else 0}

    def losses(self):
        """Who sank, when, and to whom."""
        out = []
        for r in self.of('event'):
            if r.get('what') == 'sunk':
                out.append({'t': r['t'], 'name': r.get('name'),
                            'kind': r.get('kind'), 'side': r.get('side'),
                            'by': r.get('by'), 'cause': r.get('cause'),
                            'place': r.get('place')})
        return out


def _main(argv):
    """`python -m telemetry recording.jsonl` — look at a recording."""
    import argparse
    parser = argparse.ArgumentParser(
        description='Inspect a Pacific Command flight recording.')
    parser.add_argument('file')
    parser.add_argument('--ship', help='narrow to one ship, by name or id')
    parser.add_argument('--from', dest='start', type=float, default=None)
    parser.add_argument('--to', dest='end', type=float, default=None)
    parser.add_argument('--guns', action='store_true', help='gunnery by firer')
    parser.add_argument('--losses', action='store_true', help='what sank')
    parser.add_argument('--track', action='store_true', help='print the path')
    args = parser.parse_args(argv)

    replay = Replay.load(args.file)
    if args.start is not None or args.end is not None:
        replay = replay.between(args.start or 0, args.end or 1e18)
    if args.ship:
        ident = int(args.ship) if args.ship.isdigit() else args.ship
        replay = replay.ship(ident)
    head = replay.header
    if head:
        print(f"recorded {head.get('started','?')}  "
              f"channels {','.join(head.get('channels',[]))}"
              + (f"  — {head['note']}" if head.get('note') else ''))
    info = replay.summary()
    print(f"{info['rows']} rows, minute {info['from']:.1f} to {info['to']:.1f}")
    for kind, count in sorted(info['kinds'].items(), key=lambda kv: -kv[1]):
        print(f'  {kind:10} {count:>9,}')
    if args.guns:
        print('\nGUNNERY')
        print(f'  {"ship":22}{"side":6}{"shots":>7}{"hits":>6}{"rate":>7}'
              f'{"damage":>9}{"mean range":>12}')
        for name, row in sorted(replay.gunnery().items(),
                                key=lambda kv: -kv[1]['damage']):
            print(f"  {name[:21]:22}{row['side']:6}{row['shots']:>7}"
                  f"{row['hits']:>6}{row['hit_rate']:>7.1%}{row['damage']:>9.0f}"
                  f"{row['mean_range']:>12.1f}")
    if args.losses:
        print('\nLOSSES')
        for row in replay.losses():
            print(f"  {row['t']:>9.1f}  {row['side']:5} {row['kind']:3} "
                  f"{str(row['name'])[:20]:22} to {row['by']} ({row['cause']})")
    if args.track and args.ship:
        print('\nTRACK')
        for t, x, y, hdg in replay.track(ident):
            print(f'  {t:>9.2f}  {x:9.3f} {y:9.3f}  {hdg:5.1f}')
    return 0


if __name__ == '__main__':
    import sys
    raise SystemExit(_main(sys.argv[1:]))
