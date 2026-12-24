"""The flight recorder."""
import os
os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'
import json
import math
import tempfile
import unittest
from pathlib import Path
import geography
import telemetry
from simulation import World, DAY


def fight(seed=77, minutes=90, record=None, **kw):
    """Two cruisers alone in clear water, so the action is reproducible."""
    w = World(seed, 13, 15)
    w.ai_timer = 1e9
    a = next(s for s in w.ships if s.side == 'Blue' and s.kind == 'CA' and not s.convoy)
    b = next(s for s in w.ships if s.side == 'Red' and s.kind == 'CA' and not s.convoy)
    for degrees in range(0, 360, 10):
        angle = math.radians(degrees)
        spot = [b.x+math.cos(angle)*11, b.y+math.sin(angle)*11]
        if w.board.water(spot) and w.board.clear(spot, [b.x, b.y]):
            a.x, a.y = spot
            break
    else:
        raise AssertionError('nowhere in clear water to start the action')
    a.heading = math.atan2(b.y-a.y, b.x-a.x)
    w.ships = [a, b]
    for f in w.formations:
        f.auto = False
    for s in (a, b):
        s.auto = False
        s.order, s.destination, s.station = 'Hold', None, None
    w.detect()
    rec = w.start_recording(record, **kw) if record is not None or kw else None
    w.order_ships([a.id], 'Engage', [b.x, b.y], b.id, manual=True,
                  intent=w.ORDER_INTENT['Engage'])
    w.order_ships([b.id], 'Engage', [a.x, a.y], a.id, manual=True,
                  intent=w.ORDER_INTENT['Engage'])
    for _ in range(minutes*4):
        w.tick(.25)
    if rec is not None:
        w.stop_recording()
    return w, a, b, rec


def fingerprint(w):
    """Everything about a world that a recorder must not disturb."""
    return [round(w.time, 6), w.next_id, w.rng.getstate(),
            sorted((s.id, round(s.x, 6), round(s.y, 6), round(s.heading, 6),
                    round(s.hp, 6), round(s.ammo, 6), round(s.torpedoes, 6),
                    s.order, s.target, s.attack_run) for s in w.ships),
            sorted((i.id, round(i.battery, 6), round(i.garrison, 6), i.side)
                   for i in w.islands),
            len(w.losses), len(w.battles),
            round(w.money['Blue'], 6), round(w.money['Red'], 6),
            sorted((o.id, o.kills, round(o.damage, 6), o.rank, o.ship)
                   for o in w.officers)]


def campaign(channels=None, days=1.5, seed=29):
    """A real campaign with both staffs driving, for the fidelity check."""
    geography._LANDFORM = None
    w = World(seed, 13, 15)
    for f in w.formations:
        if f.kind == 'Task force':
            f.auto = True
    for s in w.ships:
        s.auto = True
    rec = w.start_recording(None, channels=channels) if channels else None
    w.step(days*DAY)
    if rec is not None:
        w.stop_recording()
    return w, rec


class FidelityTests(unittest.TestCase):
    """The recorder must not disturb the thing it is watching."""

    def test_the_simulation_is_deterministic_to_begin_with(self):
        """Guards the premise of the test below."""
        first, _ = campaign()
        second, _ = campaign()
        self.assertEqual(fingerprint(first), fingerprint(second))

    def test_recording_does_not_change_the_war(self):
        """The whole thing is worthless if this fails."""
        plain, _ = campaign()
        watched, rec = campaign(channels=tuple(telemetry.CHANNELS))
        self.assertGreater(rec.rows, 2000,
                           'too little was recorded for this to prove anything')
        self.assertEqual(fingerprint(plain), fingerprint(watched))

    def test_a_single_action_is_untouched_too(self):
        plain, *_ = fight()
        watched, _, _, rec = fight(channels=telemetry.CHANNELS, interval=.25)
        self.assertGreater(rec.rows, 50)
        self.assertEqual(fingerprint(plain), fingerprint(watched))

    def test_it_is_off_until_it_is_armed(self):
        w = World(77, 13, 15)
        self.assertIsNone(w.recorder)
        w.step(60)
        self.assertIsNone(w.recorder)
        self.assertIsNone(w.chronicle.mirror)

    def test_stopping_puts_everything_back(self):
        w, rec = campaign(channels=tuple(telemetry.CHANNELS), days=.2)
        self.assertIsNone(w.recorder)
        self.assertIsNone(w.chronicle.mirror, 'the chronicle was left wired up')


class ContentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.w, cls.a, cls.b, cls.rec = fight(
            minutes=120, channels=telemetry.CHANNELS, interval=.25)
        cls.replay = telemetry.Replay(cls.rec.keep)

    def test_every_salvo_is_written_down(self):
        salvos = self.replay.of('salvo')
        self.assertTrue(salvos, 'two cruisers in range fired nothing')
        row = salvos[0]
        for field in ('by', 'at', 'range', 'bearing', 'portion', 'chance',
                      'roll', 'hit', 'damage', 'impact', 'ammo', 'mounts', 'aim'):
            self.assertIn(field, row, f'a salvo row is missing {field}')
        self.assertEqual(row['hit'], row['roll'] < row['chance'],
                         'the recorded roll does not explain the recorded outcome')

    def test_the_salvos_add_up_to_the_career_record(self):
        """Cross-check against the chronicle, which counts independently."""
        for ship in (self.a, self.b):
            book = self.w.chronicle.dossiers[ship.id]
            mine = [r for r in self.replay.of('salvo') if r['by']['id'] == ship.id]
            fired = sum(r['damage'] for r in mine)
            heaviest = max((r['damage'] for r in mine), default=0.0)
            with self.subTest(ship.name):
                self.assertEqual(len(mine), book['shots_fired'])
                self.assertEqual(sum(1 for r in mine if r['hit']), book['hits_landed'])
                self.assertGreaterEqual(fired, book['damage_dealt']-.5,
                                        'a hull absorbed more than was fired at it')
                self.assertLessEqual(fired, book['damage_dealt']+heaviest+.5,
                                     'the overkill is bigger than the salvo '
                                     'that caused it')

    def test_damage_rows_account_for_the_hull_that_was_lost(self):
        """Every point of hull has to be explained by a row."""
        for ship in (self.a, self.b):
            taken = [r for r in self.replay.of('damage')
                     if r['at']['id'] == ship.id]
            lost = ship.max_hp-ship.hp
            with self.subTest(ship.name):
                self.assertAlmostEqual(sum(r['amount'] for r in taken), lost,
                                       delta=.5)
                self.assertTrue(any(r['weapon'] == 'attrition' for r in taken),
                                'fire and flooding went unrecorded')

    def test_a_ships_track_is_continuous(self):
        """No teleports: consecutive samples must be a plausible run apart."""
        for ship in (self.a, self.b):
            track = self.replay.track(ship.id)
            with self.subTest(ship.name):
                self.assertGreater(len(track), 100,
                                   'too few samples to be a track at all')
                for (t0, x0, y0, _), (t1, x1, y1, _) in zip(track, track[1:]):
                    gap = t1-t0
                    far = math.dist([x0, y0], [x1, y1])
                    self.assertLessEqual(far, (ship.speed/60)*gap+.6)

    def test_every_torpedo_can_be_followed_from_tube_to_outcome(self):
        runs = self.replay.torpedoes()
        if not runs:
            self.skipTest('no torpedoes were fired in this action')
        for tag, phases in runs.items():
            with self.subTest(tag):
                self.assertIn('launch', phases)
                self.assertTrue({'hit', 'missed'} & set(phases),
                                'a torpedo was fired and never accounted for')

    def test_the_order_of_battle_is_written_before_the_shooting(self):
        ships = self.replay.of('ship')
        self.assertEqual({r['ship'] for r in ships}, {self.a.id, self.b.id})
        self.assertTrue(self.replay.of('base'))
        for row in ships:
            for field in ('name', 'kind', 'side', 'max_hp', 'gun_range', 'salvo'):
                self.assertIn(field, row)

    def test_the_chronicle_events_are_mirrored_in(self):
        kinds = {r.get('what') for r in self.replay.of('event')}
        self.assertIn('recording_opened', kinds)
        self.assertIn('battle_opened', kinds)

    def test_decisions_record_what_was_rejected_as_well(self):
        laid = [r for r in self.replay.of('decision') if r['what'] == 'laid_on']
        self.assertTrue(laid, 'nothing recorded about what she was shooting at')
        self.assertIn('because', laid[0])
        self.assertIn(laid[0]['because'],
                      ('urgent', 'ordered', 'held', 'chosen'))
        picks = [r for r in self.replay.of('decision') if r['what'] == 'target']
        if picks:
            self.assertIn('considered', picks[0])
        helm = [r for r in self.replay.of('decision') if r['what'] == 'helm']
        self.assertTrue(helm)
        steered = [r for r in helm if not r.get('boxed_in')]
        self.assertTrue(steered, 'neither ship ever had a course to choose')
        self.assertIn('heading', steered[0])
        self.assertIn('stand', steered[0])

    def test_the_state_channel_samples_at_the_interval_asked_for(self):
        times = sorted({r['t'] for r in self.replay.of('state')})
        self.assertGreater(len(times), 100)
        gaps = [round(b-a, 4) for a, b in zip(times, times[1:])]
        self.assertLessEqual(max(gaps), .26)


class StorageTests(unittest.TestCase):
    def test_it_streams_to_disk_and_reads_back(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'action.jsonl'
            w, a, b, rec = fight(minutes=30, record=path,
                                 channels=telemetry.CHANNELS, note='a test')
            self.assertTrue(path.exists())
            replay = telemetry.Replay.load(path)
            self.assertEqual(replay.header['note'], 'a test')
            self.assertEqual(replay.header['version'], telemetry.VERSION)
            self.assertTrue(replay.of('salvo'))
            for line in path.read_text(encoding='utf-8').splitlines():
                json.loads(line)

    def test_the_row_cap_holds(self):
        w, a, b, rec = fight(minutes=60, channels=telemetry.CHANNELS, limit=200)
        self.assertLessEqual(rec.rows, 200)
        self.assertGreater(rec.dropped, 0)

    def test_naming_no_channels_gives_the_cheap_default(self):
        w, a, b, rec = fight(minutes=20, channels=telemetry.DEFAULT)
        self.assertTrue(telemetry.Replay(rec.keep).of('salvo'))
        self.assertFalse(telemetry.Replay(rec.keep).of('state'))
        self.assertFalse(telemetry.Replay(rec.keep).of('decision'))

    def test_the_summary_and_gunnery_helpers_work(self):
        w, a, b, rec = fight(minutes=40, channels=telemetry.CHANNELS)
        replay = telemetry.Replay(rec.keep)
        summary = replay.summary()
        self.assertGreater(summary['rows'], 0)
        self.assertIn('salvo', summary['kinds'])
        guns = replay.gunnery()
        self.assertTrue(guns)
        for name, row in guns.items():
            self.assertLessEqual(row['hits'], row['shots'])
            self.assertGreaterEqual(row['mean_range'], 0)

    def test_a_recording_can_be_narrowed_to_one_ship_or_one_span(self):
        w, a, b, rec = fight(minutes=40, channels=telemetry.CHANNELS)
        replay = telemetry.Replay(rec.keep)
        just = replay.ship(a.id)
        self.assertTrue(just.rows)
        self.assertTrue(all(r.get('k') != 'state' or r.get('ship') == a.id
                            for r in just.rows))
        span = replay.between(0, w.time/2)
        self.assertLess(len(span.rows), len(replay.rows))


if __name__ == '__main__':
    unittest.main()
