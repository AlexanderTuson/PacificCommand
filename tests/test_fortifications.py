"""Entrenchments: marking them out, digging them, and what they buy.

A line is not a wall. It is a price: slower to cross, costly in men, and
worth a great deal to the side standing behind it. These tests pin the
three halves of that — the digging, the crossing and the holding — and
the save round trip, because a fortification is per-campaign state and
has to survive being written down.
"""
import os
os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'
import math
import tempfile
import unittest
from pathlib import Path
import simulation
from simulation import World, Fortification


def quiet(seed=77):
    w = World(seed, 13, 15)
    w.ai_timer = 1e9
    w.ai_purchase_at = 1e9
    return w


def open_ground(w, want=3, gap=4.0):
    """A handful of well-inland points on Blue's home island.

    Inland, because a line wants dry land under every corner of it, and
    spaced out, so the line has a length worth measuring.
    """
    lf = w.board.landform
    home = next(i for i in w.islands if i.side == 'Blue' and i.main)
    land = lf.island_at(int(home.x), int(home.y))
    pts = []
    for (x, y) in sorted(lf.cells):
        if lf.island_at(x, y) != land:
            continue
        if any(lf.island_at(x+dx, y+dy) != land
               for dx in (-2, 2) for dy in (-2, 2)):
            continue
        if not pts or math.dist(pts[-1], [x, y]) > gap:
            pts.append([float(x), float(y)])
        if len(pts) >= want:
            break
    return pts


def hours(w, stop, limit=24*20):
    """Run the clock until `stop()`, and say how long it took."""
    began = w.time
    for _ in range(int(limit*60*4)):
        w.tick(.25)
        if stop():
            break
    return (w.time - began)/60.0


class MarkingOutTests(unittest.TestCase):
    def setUp(self):
        self.w = quiet()

    def test_a_marked_line_is_built_by_nobody(self):
        work, msg = self.w.lay_fortification('Blue', open_ground(self.w))
        self.assertIsNotNone(work)
        self.assertEqual(work.progress, 0.0)
        self.assertFalse(work.finished)
        self.assertIn('marked out', msg)
        self.assertIn(work, self.w.fortifications)

    def test_a_line_wants_two_points_on_dry_land(self):
        work, msg = self.w.lay_fortification('Blue', open_ground(self.w, 1))
        self.assertIsNone(work)
        self.assertIn('two points', msg)

    def test_a_scribble_is_not_a_line(self):
        a = open_ground(self.w, 1)[0]
        work, msg = self.w.lay_fortification('Blue', [a, [a[0]+.2, a[1]]])
        self.assertIsNone(work)
        self.assertIn('too short', msg)

    def test_length_is_the_run_of_the_path(self):
        pts = open_ground(self.w)
        work, _ = self.w.lay_fortification('Blue', pts)
        run = sum(math.dist(a, b) for a, b in zip(work.path, work.path[1:]))
        self.assertAlmostEqual(work.length, run, places=6)


class DiggingTests(unittest.TestCase):
    def setUp(self):
        self.w = quiet()
        self.work, _ = self.w.lay_fortification('Blue', open_ground(self.w))

    def put_to_work(self, kind='Infantry'):
        here = self.work.path[0]
        u = self.w.add_infantry('Blue', here[0], here[1], kind)
        self.w.order_troops([u.id], 'Fortify', here, self.work.id)
        return u

    def test_a_division_digs_about_a_mile_a_day(self):
        u = self.put_to_work()
        took = hours(self.w, lambda: self.work.finished)
        self.assertTrue(self.work.finished, 'the line never got finished')
        pace = self.work.length/(took/24.0)
        self.assertGreater(pace, .8)
        self.assertLess(pace, 1.3)
        self.assertEqual(u.order, 'Hold')

    def test_a_longer_line_takes_proportionally_longer(self):
        short = self.work
        self.put_to_work()
        quick = hours(self.w, lambda: short.finished)
        w2 = quiet()
        long, _ = w2.lay_fortification('Blue', open_ground(w2, 5, gap=4.0))
        here = long.path[0]
        u = w2.add_infantry('Blue', here[0], here[1])
        w2.order_troops([u.id], 'Fortify', here, long.id)
        slow = hours(w2, lambda: long.finished)
        self.assertTrue(long.finished)
        self.assertGreater(long.length, short.length)
        # Twice the line, twice the work, give or take the ground.
        self.assertAlmostEqual(slow/quick, long.length/short.length, delta=.25)

    def test_two_divisions_dig_twice_as_fast(self):
        self.put_to_work()
        self.put_to_work()
        took = hours(self.w, lambda: self.work.finished)
        self.assertTrue(self.work.finished)
        pace = self.work.length/(took/24.0)
        self.assertGreater(pace, 1.6)

    def test_guns_and_tanks_do_not_dig(self):
        u = self.put_to_work('Artillery')
        self.w.tick(1.0)
        self.assertEqual(u.order, 'Hold')
        self.assertEqual(self.work.progress, 0.0)

    def test_marines_dig(self):
        self.put_to_work('Marines')
        hours(self.w, lambda: self.work.progress > 5.0, limit=24*4)
        self.assertGreater(self.work.progress, 5.0)

    def test_nobody_digs_somebody_else_s_line(self):
        here = self.work.path[0]
        u = self.w.add_infantry('Red', here[0], here[1])
        self.w.order_troops([u.id], 'Fortify', here, self.work.id)
        self.w.tick(1.0)
        self.assertEqual(u.order, 'Hold')
        self.assertEqual(self.work.progress, 0.0)

    def test_digging_from_far_off_does_nothing_until_they_arrive(self):
        here = self.work.path[0]
        u = self.w.add_infantry('Blue', here[0], here[1])
        u.x, u.y = here[0]+30, here[1]
        u.order, u.target, u.destination = 'Fortify', self.work.id, None
        self.w.dig_in(u, 60.0)
        self.assertEqual(self.work.progress, 0.0)


class CrossingTests(unittest.TestCase):
    """A finished line across the line of march."""

    def lane(self, w, work):
        """Start and finish either side of the line, square on to it."""
        a, b = work.path[0], work.path[1]
        ang = math.atan2(b[1]-a[1], b[0]-a[0]) + math.pi/2
        mid = [(a[0]+b[0])/2, (a[1]+b[1])/2]
        off = 3.0
        return (w.dry_ground([mid[0]-math.cos(ang)*off, mid[1]-math.sin(ang)*off]),
                w.dry_ground([mid[0]+math.cos(ang)*off, mid[1]+math.sin(ang)*off]))

    def march(self, dug):
        w = quiet()
        work, _ = w.lay_fortification('Blue', open_ground(w))
        start, goal = self.lane(w, work)
        self.assertIsNotNone(start)
        self.assertIsNotNone(goal)
        if dug:
            work.progress = 100.0
            work.finished_at = w.time
        else:
            w.fortifications = []
        u = w.add_infantry('Red', start[0], start[1])
        before = u.strength
        w.order_troops([u.id], 'March', goal)
        took = hours(w, lambda: u.order != 'March' or not u.alive, limit=24*6)
        return took, before-u.strength, u

    def test_an_unopposed_march_costs_nothing(self):
        took, lost, u = self.march(dug=False)
        self.assertEqual(lost, 0)
        self.assertEqual(u.order, 'Hold')

    def test_crossing_the_wire_is_slower_and_costs_men(self):
        open_took, open_lost, _ = self.march(dug=False)
        wire_took, wire_lost, u = self.march(dug=True)
        self.assertGreater(wire_lost, 0, 'the wire cost nothing')
        self.assertGreater(wire_lost/u.max_strength, .05)
        self.assertGreater(wire_took, open_took*1.4)
        self.assertEqual(u.order, 'Hold', 'she never got across')

    def test_an_unfinished_line_is_no_obstacle(self):
        w = quiet()
        work, _ = w.lay_fortification('Blue', open_ground(w))
        work.progress = 99.0
        start, goal = self.lane(w, work)
        self.assertIsNone(w.crossing('Red', start, goal))

    def test_your_own_line_does_not_stop_you(self):
        w = quiet()
        work, _ = w.lay_fortification('Blue', open_ground(w))
        work.progress = 100.0
        start, goal = self.lane(w, work)
        self.assertIsNone(w.crossing('Blue', start, goal))
        self.assertIsNotNone(w.crossing('Red', start, goal))


class HoldingTests(unittest.TestCase):
    def setUp(self):
        self.w = quiet()
        self.work, _ = self.w.lay_fortification('Blue', open_ground(self.w))

    def test_a_finished_line_is_worth_holding(self):
        here = self.work.path[0]
        u = self.w.add_infantry('Blue', here[0], here[1])
        bare = self.w.holding_value(u, [])
        self.work.progress = 100.0
        self.work.finished_at = self.w.time
        dug = self.w.holding_value(u, [])
        self.assertAlmostEqual(dug/bare, simulation.FORT_COVER, places=5)

    def test_a_half_dug_line_is_worth_nothing_yet(self):
        here = self.work.path[0]
        u = self.w.add_infantry('Blue', here[0], here[1])
        bare = self.w.holding_value(u, [])
        self.work.progress = 50.0
        self.assertAlmostEqual(self.w.holding_value(u, []), bare, places=5)

    def test_you_have_to_be_on_the_line_to_hold_it(self):
        here = self.work.path[0]
        self.work.progress = 100.0
        self.work.finished_at = self.w.time
        u = self.w.add_infantry('Blue', here[0], here[1])
        self.assertIsNotNone(self.w.behind_a_line(u))
        u.x += simulation.FORT_REACH*4
        self.assertIsNone(self.w.behind_a_line(u))

    def test_the_enemy_gets_nothing_from_your_line(self):
        here = self.work.path[0]
        self.work.progress = 100.0
        self.work.finished_at = self.w.time
        u = self.w.add_infantry('Red', here[0], here[1])
        self.assertIsNone(self.w.behind_a_line(u))

    def test_entrenched_defenders_beat_the_same_force_in_the_open(self):
        here = self.work.path[0]

        def fight(dug):
            w = quiet()
            work, _ = w.lay_fortification('Blue', open_ground(w))
            if dug:
                work.progress = 100.0
                work.finished_at = w.time
            else:
                w.fortifications = []
            spot = work.path[0]
            d = w.add_infantry('Blue', spot[0], spot[1])
            a = w.add_infantry('Red', spot[0]+1.0, spot[1])
            hours(w, lambda: not d.alive or not a.alive, limit=24*8)
            return d, a

        dug_d, dug_a = fight(True)
        open_d, open_a = fight(False)
        self.assertGreater(dug_d.strength, open_d.strength,
                           'digging in bought the defender nothing')
        self.assertLess(dug_a.strength, open_a.strength,
                        'the attacker paid nothing for the line')


class SaveTests(unittest.TestCase):
    def test_a_line_survives_the_save(self):
        w = quiet()
        work, _ = w.lay_fortification('Blue', open_ground(w))
        work.progress = 42.5
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'line.json'
            w.save(str(path))
            back = World.load(str(path))
        self.assertEqual(len(back.fortifications), 1)
        kept = back.fortifications[0]
        self.assertIsInstance(kept, Fortification)
        self.assertEqual(kept.id, work.id)
        self.assertEqual(kept.side, 'Blue')
        self.assertAlmostEqual(kept.progress, 42.5)
        self.assertAlmostEqual(kept.length, work.length)
        self.assertEqual([list(p) for p in kept.path],
                         [list(p) for p in work.path])

    def test_an_older_save_simply_has_no_lines(self):
        w = quiet()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'old.json'
            w.save(str(path))
            import json
            data = json.loads(path.read_text())
            data['version'] = 8
            data.pop('fortifications', None)
            path.write_text(json.dumps(data))
            back = World.load(str(path))
        self.assertEqual(back.fortifications, [])


if __name__ == '__main__':
    unittest.main()
