"""Divisions and the regiments inside them.

A division is one unit on the board that carries its regiments by name.
`strength` is derived from the roster rather than stored, so the thing to
pin is that casualties land on the roster in a way that means something,
and that splitting and recombining conserve men.
"""
import os
os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'
import json
import tempfile
import unittest
from pathlib import Path
from simulation import World, Division, TROOPS, LIFT


def quiet(seed=77):
    w = World(seed, 13, 15)
    w.ai_timer = 1e9
    w.ai_purchase_at = 1e9
    return w


def home_of(w):
    return next(i for i in w.islands if i.side == 'Blue' and i.main)


class RosterTests(unittest.TestCase):
    def setUp(self):
        self.w = quiet()
        self.home = home_of(self.w)

    def test_a_division_is_raised_at_full_establishment(self):
        u = self.w.add_infantry('Blue', self.home.x, self.home.y)
        label, men, _pace, count = TROOPS['Infantry']
        self.assertEqual(len(u.regiments), count)
        self.assertEqual(u.strength, men*count)
        self.assertEqual(u.max_strength, men*count)
        self.assertEqual(u.formed, 'Division')
        self.assertEqual(len({r['name'] for r in u.regiments}), count)

    def test_strength_is_the_roster_and_cannot_be_set_behind_its_back(self):
        u = self.w.add_infantry('Blue', self.home.x, self.home.y)
        with self.assertRaises(AttributeError):
            u.strength = 50
        u.regiments[0]['men'] = 100
        self.assertEqual(u.strength, 100+sum(r['men'] for r in u.regiments[1:]))

    def test_casualties_fall_on_one_regiment_at_a_time(self):
        """Not smeared across the roster.

        Spreading them evenly reads as nonsense — three regiments all
        exactly sixty per cent tired — and tells you nothing. Taking the
        weakest first makes the roster a history.
        """
        u = self.w.add_infantry('Blue', self.home.x, self.home.y)
        self.w.hurt_division(u, 400)
        men = sorted(r['men'] for r in u.regiments)
        self.assertEqual(men, [600, 1000, 1000])

    def test_a_regiment_ground_to_nothing_is_struck_off(self):
        u = self.w.add_infantry('Blue', self.home.x, self.home.y)
        self.w.hurt_division(u, 1200)
        self.assertEqual(len(u.regiments), 2)
        self.assertEqual(u.strength, 1800)
        self.assertTrue(any(e[1] == 'regiment_destroyed'
                            for e in self.w.chronicle.events))

    def test_the_last_regiment_going_kills_the_division(self):
        u = self.w.add_infantry('Blue', self.home.x, self.home.y)
        self.w.hurt_division(u, u.strength)
        self.assertEqual(u.regiments, [])
        self.assertFalse(u.alive)

    def test_casualties_never_exceed_the_men_there_are(self):
        u = self.w.add_infantry('Blue', self.home.x, self.home.y)
        took = self.w.hurt_division(u, 99999)
        self.assertEqual(took, 3000)
        self.assertEqual(u.strength, 0)

    def test_replacements_fill_the_regiments_that_are_left(self):
        """And only to their establishment — the rest are turned away.

        1400 casualties strike one regiment off and cut another to 600,
        so what is left can hold 2000 men and no more. The 400 spare
        replacements have nowhere to go: you raise a new unit instead.
        """
        u = self.w.add_infantry('Blue', self.home.x, self.home.y)
        self.w.hurt_division(u, 1400)
        self.assertEqual(u.max_strength, 2000)
        spare = self.w.reinforce_division(u, 800)
        self.assertEqual(u.strength, 2000)
        self.assertAlmostEqual(spare, 400)
        for r in u.regiments:
            with self.subTest(r['name']):
                self.assertLessEqual(r['men'], r['max'])

    def test_a_destroyed_regiment_does_not_come_back_from_replacements(self):
        u = self.w.add_infantry('Blue', self.home.x, self.home.y)
        self.w.hurt_division(u, 1200)
        self.w.reinforce_division(u, 5000)
        self.assertEqual(len(u.regiments), 2)
        self.assertEqual(u.strength, 2000)


class SplitMergeTests(unittest.TestCase):
    def setUp(self):
        self.w = quiet()
        self.home = home_of(self.w)

    def test_splitting_conserves_the_men_and_the_names(self):
        w = self.w
        u = w.add_infantry('Blue', self.home.x, self.home.y)
        w.hurt_division(u, 500)
        before = u.strength
        names = {r['name'] for r in u.regiments}
        parts = w.split_division(u)
        self.assertEqual(len(parts), 3)
        self.assertAlmostEqual(sum(p.strength for p in parts), before)
        self.assertEqual({p.regiments[0]['name'] for p in parts}, names)
        for p in parts:
            with self.subTest(p.name):
                self.assertEqual(len(p.regiments), 1)
                self.assertEqual(p.formed, 'Regiment')
                self.assertIs(w.entity(p.id), p)

    def test_a_lone_regiment_cannot_be_split(self):
        w = self.w
        u = w.add_infantry('Blue', self.home.x, self.home.y, regiments=1)
        self.assertEqual(w.split_division(u), [])

    def test_combining_conserves_the_men(self):
        w = self.w
        u = w.add_infantry('Blue', self.home.x, self.home.y)
        w.hurt_division(u, 700)
        parts = w.split_division(u)
        before = sum(p.strength for p in parts)
        lead, _ = w.merge_divisions(parts)
        self.assertIsNotNone(lead)
        self.assertEqual(len(lead.regiments), 3)
        self.assertAlmostEqual(lead.strength, before)
        self.assertEqual(lead.formed, 'Division')

    def test_the_absorbed_units_are_gone_from_the_board(self):
        w = self.w
        u = w.add_infantry('Blue', self.home.x, self.home.y)
        parts = w.split_division(u)
        lead, _ = w.merge_divisions(parts)
        survivors = [p for p in parts if p is not lead]
        for p in survivors:
            with self.subTest(p.name):
                self.assertNotIn(p, w.infantry)
                self.assertIsNone(w.entity(p.id))

    def test_a_division_is_one_arm(self):
        w = self.w
        foot = w.add_infantry('Blue', self.home.x, self.home.y)
        tanks = w.add_infantry('Blue', self.home.x, self.home.y, kind='Armour')
        lead, why = w.merge_divisions([foot, tanks])
        self.assertIsNone(lead)
        self.assertIn('one arm', why)

    def test_troops_too_far_apart_cannot_combine(self):
        w = self.w
        here = w.add_infantry('Blue', self.home.x, self.home.y)
        away = w.add_infantry('Blue', self.home.x, self.home.y)
        away.x += w.MERGE_REACH*4
        lead, why = w.merge_divisions([here, away])
        self.assertIsNone(lead)
        self.assertIn('too far', why)

    def test_the_other_side_cannot_be_absorbed(self):
        w = self.w
        mine = w.add_infantry('Blue', self.home.x, self.home.y)
        theirs = w.add_infantry('Red', self.home.x, self.home.y)
        lead, why = w.merge_divisions([mine, theirs])
        self.assertIsNone(lead)

    def test_one_body_is_not_a_merge(self):
        w = self.w
        u = w.add_infantry('Blue', self.home.x, self.home.y)
        lead, why = w.merge_divisions([u])
        self.assertIsNone(lead)


class ArmTests(unittest.TestCase):
    def test_there_are_four_arms_and_they_differ(self):
        self.assertEqual(set(TROOPS),
                         {'Infantry', 'Marines', 'Armour', 'Artillery'})
        paces = {k: v[2] for k, v in TROOPS.items()}
        self.assertGreater(paces['Armour'], paces['Infantry'])
        self.assertLess(paces['Artillery'], paces['Infantry'])

    def test_each_arm_raises_a_division_of_its_own_establishment(self):
        w = quiet()
        home = home_of(w)
        for arm, (label, men, _pace, count) in TROOPS.items():
            u = w.add_infantry('Blue', home.x, home.y, kind=arm)
            with self.subTest(arm):
                self.assertIsNotNone(u)
                self.assertEqual(u.kind, arm)
                self.assertEqual(len(u.regiments), count)
                self.assertEqual(u.strength, men*count)
                self.assertEqual(u.pace, _pace)


def load_two(w, side='Blue'):
    """A transport carrying the two single regiments she used to open with.

    A hull commissioned in the war still arrives with her complement;
    one dealt in the opening order of battle sails empty, because the
    realms' armies are now written out and stand ashore rather than
    being conjured two at a time by whatever transports a country
    happened to own.
    """
    ship = next(s for s in w.ships if s.kind == 'AP' and s.side == side)
    ship.hold = []
    for _ in range(2):
        w.add_infantry(side, ship.x, ship.y, aboard=ship, regiments=1)
    return ship


class CarriageTests(unittest.TestCase):
    def test_a_transport_dealt_at_the_opening_sails_empty(self):
        w = quiet()
        for ship in [s for s in w.ships if s.kind == 'AP']:
            with self.subTest(ship.name):
                self.assertEqual(w.embarked(ship), [])

    def test_a_transport_built_in_the_war_carries_two_single_regiments(self):
        w = quiet()
        home = home_of(w)
        ship = w.add_ship('Trial', 'AP', 'Blue', None,
                          home.anchor[0], home.anchor[1])
        aboard = w.embarked(ship)
        self.assertEqual(len(aboard), 2)
        for unit in aboard:
            self.assertEqual(len(unit.regiments), 1)
            self.assertEqual(unit.formed, 'Regiment')

    def test_berths_are_counted_in_regiments_not_in_units(self):
        """Her three berths are three regiments — one division.

        They used to be two *units*, which with divisions in the game
        meant one hull could carry six thousand men in two berths.
        """
        w = quiet()
        ship = load_two(w)
        self.assertEqual(w.regiments_aboard(ship), 2)
        self.assertEqual(w.lift(ship), LIFT['AP']-2)
        home = home_of(w)
        division = w.add_infantry('Blue', home.x, home.y)
        division.x, division.y = ship.x, ship.y
        ok, why = w.embark(division, ship)
        self.assertFalse(ok, 'a division fitted in one spare berth')
        self.assertIn('berth', why)
        # Empty her and the same division fills the hull exactly.
        for unit in list(w.embarked(ship)):
            unit.aboard = None
        ship.hold = []
        ok, why = w.embark(division, ship)
        self.assertTrue(ok, why)
        self.assertEqual(w.lift(ship), 0)
        self.assertEqual(w.regiments_aboard(ship), LIFT['AP'])


class PersistenceTests(unittest.TestCase):
    def test_a_roster_survives_a_save(self):
        w = quiet()
        u = w.add_infantry('Blue', *[home_of(w).x, home_of(w).y])
        w.hurt_division(u, 1150)
        roster = [(r['name'], r['men'], r['max']) for r in u.regiments]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'save.json'
            w.save(path)
            back = World.load(path)
        same = back.entity(u.id)
        self.assertIsInstance(same, Division)
        self.assertEqual([(r['name'], r['men'], r['max'])
                          for r in same.regiments], roster)
        self.assertAlmostEqual(same.strength, u.strength)

    def test_a_version_8_regiment_becomes_a_one_regiment_body(self):
        """Saves from before divisions carried a flat `strength`."""
        w = quiet()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'old.json'
            w.save(path)
            data = json.loads(path.read_text(encoding='utf8'))
            data['version'] = 8
            data['infantry'] = [{'id': 90001, 'name': '1st Regiment',
                                 'kind': 'Infantry', 'side': 'Blue',
                                 'x': 100.0, 'y': 100.0, 'strength': 640.0,
                                 'order': 'Hold'}]
            path.write_text(json.dumps(data), encoding='utf8')
            back = World.load(path)
        old = back.entity(90001)
        self.assertIsInstance(old, Division)
        self.assertEqual(len(old.regiments), 1)
        self.assertEqual(old.strength, 640.0)
        self.assertEqual(old.regiments[0]['name'], '1st Regiment')


if __name__ == '__main__':
    unittest.main()
