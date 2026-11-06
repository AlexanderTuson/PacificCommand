"""Regiments: raising them, marching them, and taking ground with them.

Ground used to change hands only where a ship could park off the beach,
and the nine landlocked towns could never be taken by anybody at all.
A transport now carries actual regiments rather than a quantity called
`marines`; she puts them ashore and they fight on their own feet, which
is also what lets them walk inland afterwards.
"""
import os
os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'
import math
import tempfile
import unittest
from pathlib import Path
from simulation import World, Division, Ship, LIFT, TROOPS, DAY


def quiet(seed=77):
    """A world with both staffs asleep, so a test drives it alone."""
    w = World(seed, 13, 15)
    w.ai_timer = 1e9
    w.ai_purchase_at = 1e9
    return w


def same_island(w, island):
    lf = w.board.landform
    land = lf.island_at(int(island.x), int(island.y))
    return [i for i in w.islands if i is not island
            and lf.island_at(int(i.x), int(i.y)) == land]


class RaisingTests(unittest.TestCase):
    def setUp(self):
        self.w = quiet()

    def test_a_regiment_can_be_raised_and_is_found_by_id(self):
        w = self.w
        home = next(i for i in w.islands if i.side == 'Blue' and i.main)
        u = w.add_infantry('Blue', home.x, home.y, base=home)
        self.assertIsNotNone(u)
        # A division, not a lone regiment: three of them at full strength.
        self.assertEqual(len(u.regiments), TROOPS['Infantry'][3])
        self.assertEqual(u.strength, TROOPS['Infantry'][1]*TROOPS['Infantry'][3])
        self.assertIs(w.entity(u.id), u,
                      'the entity cache has to know about troops')

    def test_a_regiment_stands_on_dry_land(self):
        w = self.w
        home = next(i for i in w.islands if i.side == 'Blue' and i.main)
        u = w.add_infantry('Blue', home.anchor[0], home.anchor[1])
        self.assertIn((int(u.x), int(u.y)), w.board._solid)

    def test_troops_can_be_raised_anywhere_you_hold(self):
        """Including the inland towns, which have no harbour and no yard."""
        w = self.w
        home = next(i for i in w.islands if i.side == 'Blue' and i.main)
        self.assertEqual(w.build_error('Blue', home.id, 'Infantry'), '')
        inland = next((i for i in w.islands if i.landlocked), None)
        self.assertIsNotNone(inland, 'no inland towns on this map')
        inland.side = 'Blue'
        self.assertFalse(w.can_build_at('Blue', inland),
                         'an inland town cannot build ships')
        self.assertTrue(w.can_recruit_at('Blue', inland))
        self.assertEqual(w.build_error('Blue', inland.id, 'Infantry'), '')

    def test_you_cannot_raise_troops_in_somebody_elses_town(self):
        w = self.w
        theirs = next(i for i in w.islands if i.side == 'Red')
        self.assertTrue(w.build_error('Blue', theirs.id, 'Infantry'))

    def test_a_purchased_regiment_turns_up(self):
        w = self.w
        home = next(i for i in w.islands if i.side == 'Blue' and i.main)
        w.money['Blue'] = 99999
        for m in w.stock['Blue']:
            w.stock['Blue'][m] = 9999
        before = len(w.infantry)
        ok, _ = w.purchase('Blue', home.id, 'Infantry')
        self.assertTrue(ok)
        w.step(1.1*DAY)
        self.assertEqual(len(w.infantry), before+1)

    def test_raising_men_does_not_queue_behind_a_battleship(self):
        w = self.w
        # Where Blue builds, which is no longer the harbour the map
        # generator flagged: `main` is a fact about the map now and the
        # slipway follows the seat of government.
        home = w.home_port('Blue')
        w.money['Blue'] = 99999
        for m in w.stock['Blue']:
            w.stock['Blue'][m] = 9999
        w.purchase('Blue', home.id, 'BB')
        w.purchase('Blue', home.id, 'Infantry')
        ship = next(q for q in w.build_queue if q['item'] == 'BB')
        men = next(q for q in w.build_queue if q['item'] == 'Infantry')
        self.assertNotEqual(ship['lane'], men['lane'])
        self.assertLess(men['finish'], ship['finish'])


class MarchingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.w = quiet()
        cls.home = next(i for i in cls.w.islands if i.side == 'Blue' and i.main)
        cls.near = same_island(cls.w, cls.home)

    def test_a_regiment_marches_to_where_it_is_sent(self):
        w = self.w
        self.assertTrue(self.near, 'the headquarters island has no neighbours')
        target = self.near[0]
        u = w.add_infantry('Blue', self.home.x, self.home.y)
        w.order_troops([u.id], 'March', [target.x, target.y])
        for _ in range(4*60*24*5):
            w.tick(.25)
            if u.order == 'Hold':
                break
        self.assertEqual(u.order, 'Hold', 'she never arrived')
        self.assertLess(math.dist([u.x, u.y], [target.x, target.y]), 2.0)
        self.assertGreater(u.marched, 0)

    def test_she_never_walks_into_the_sea(self):
        w = self.w
        target = self.near[0]
        u = w.add_infantry('Blue', self.home.x, self.home.y)
        w.order_troops([u.id], 'March', [target.x, target.y])
        for _ in range(4*60*24):
            w.tick(.25)
            with self.subTest(at=(round(u.x), round(u.y))):
                self.assertIn((int(u.x), int(u.y)), w.board._solid)
            if u.order == 'Hold':
                break

    def test_she_cannot_be_sent_to_another_island(self):
        w = self.w
        lf = w.board.landform
        here = lf.island_at(int(self.home.x), int(self.home.y))
        away = next(i for i in w.islands
                    if lf.island_at(int(i.x), int(i.y)) not in (here, None))
        u = w.add_infantry('Blue', self.home.x, self.home.y)
        w.order_troops([u.id], 'March', [away.x, away.y])
        for _ in range(400):
            w.tick(.25)
        self.assertEqual(u.order, 'Hold', 'she set off for an island she cannot reach')
        self.assertEqual(lf.island_at(int(u.x), int(u.y)), here)

    def test_the_high_ground_wears_a_column_down(self):
        """The one terrain that hurts you for being on it."""
        w = quiet()
        lf = w.board.landform
        peak = next(((x, y) for (x, y) in lf.cells if lf.punishing(x, y)), None)
        if peak is None:
            self.skipTest('no peaks on this map')
        u = w.add_infantry('Blue', peak[0], peak[1])
        self.assertTrue(lf.punishing(int(u.x), int(u.y)))
        full = u.strength
        for _ in range(4*60*6):
            w.tick(.25)
        self.assertLess(u.strength, full, 'a regiment on a peak took no harm')

    def test_level_ground_costs_her_nothing(self):
        w = quiet()
        lf = w.board.landform
        flat = next(((x, y) for (x, y) in lf.cells if not lf.punishing(x, y)), None)
        u = w.add_infantry('Blue', flat[0], flat[1])
        full = u.strength
        for _ in range(4*60*6):
            w.tick(.25)
        self.assertEqual(u.strength, full)


class EmbarkationTests(unittest.TestCase):
    def setUp(self):
        self.w = quiet()

    def loaded(self, side='Blue'):
        """A transport carrying two of her three berths.

        Every hull used to open that way, and the sector's whole army
        was that rule applied to whatever transports a country
        happened to own: no soldier anywhere stood on land. The
        armies are written out now and start ashore, so a transport
        dealt in the opening order of battle sails empty and a test
        about carriage has to load her itself.
        """
        ship = next(s for s in self.w.ships
                    if s.kind == 'AP' and s.side == side)
        ship.hold = []
        for _ in range(2):
            self.w.add_infantry(side, ship.x, ship.y, aboard=ship, regiments=1)
        return ship

    def test_a_transport_dealt_at_the_opening_sails_empty(self):
        for ship in [s for s in self.w.ships if s.kind == 'AP']:
            with self.subTest(ship.name):
                self.assertEqual(ship.hold, [])
                self.assertEqual(self.w.lift(ship), LIFT['AP'])

    def test_a_transport_built_in_the_war_sails_with_her_regiments(self):
        """Two of her three berths, so there is one for the staff to fill.

        Berths are counted in regiments. A transport that came out of
        the yard full would give the land staff no reason to march
        anybody down to the water.
        """
        w = self.w
        home = next(i for i in w.islands if i.side == 'Blue' and i.main)
        ship = w.add_ship('Trial', 'AP', 'Blue', None,
                          home.anchor[0], home.anchor[1])
        self.assertEqual(len(ship.hold), 2)
        self.assertEqual(len(w.embarked(ship)), 2)
        self.assertEqual(w.regiments_aboard(ship), 2)
        self.assertEqual(w.lift(ship), LIFT['AP']-2)

    def test_an_embarked_regiment_rides_with_her_ship(self):
        w = self.w
        ship = self.loaded()
        unit = w.embarked(ship)[0]
        self.assertTrue(unit.embarked)
        ship.x, ship.y = ship.x+40, ship.y+10
        w.tick(.25)
        self.assertAlmostEqual(unit.x, ship.x, places=3)
        self.assertAlmostEqual(unit.y, ship.y, places=3)

    def test_a_regiment_ashore_can_be_taken_back_aboard(self):
        w = self.w
        ship = next(s for s in w.ships if s.kind == 'AP' and s.side == 'Blue')
        for unit in list(w.embarked(ship)):
            unit.aboard = None
        ship.hold = []
        home = next(i for i in w.islands if i.side == 'Blue' and i.main)
        u = w.add_infantry('Blue', home.x, home.y)
        ship.x, ship.y = u.x, u.y
        ok, _ = w.embark(u, ship)
        self.assertTrue(ok)
        self.assertTrue(u.embarked)
        self.assertIn(u.id, ship.hold)

    def test_a_hull_will_not_take_more_than_she_can_lift(self):
        w = self.w
        ship = self.loaded()
        home = next(i for i in w.islands if i.side == 'Blue' and i.main)
        extra = w.add_infantry('Blue', home.x, home.y)
        ship.x, ship.y = extra.x, extra.y
        ok, why = w.embark(extra, ship)
        self.assertFalse(ok)
        self.assertIn('room', why)

    def test_a_regiment_too_far_off_cannot_wade_out(self):
        w = self.w
        ship = next(s for s in w.ships if s.kind == 'AP' and s.side == 'Blue')
        for unit in list(w.embarked(ship)):
            unit.aboard = None
        ship.hold = []
        home = next(i for i in w.islands if i.side == 'Blue' and i.main)
        u = w.add_infantry('Blue', home.x, home.y)
        ship.x, ship.y = u.x+200, u.y
        ok, _ = w.embark(u, ship)
        self.assertFalse(ok)

    def test_troops_go_down_with_their_transport(self):
        w = self.w
        ship = self.loaded()
        aboard = w.embarked(ship)
        self.assertTrue(aboard)
        w.record_loss(ship, 'torpedoed')
        w.ships = [s for s in w.ships if s.alive]
        w.tick(.25)
        for unit in aboard:
            with self.subTest(unit.name):
                self.assertFalse(unit.alive)


class CaptureTests(unittest.TestCase):
    def setUp(self):
        self.w = quiet()

    def beach(self, w):
        return next(i for i in w.islands if i.side not in ('Blue', 'Red')
                    and i.naval and not i.landlocked)

    def undefend(self, place, reach=6.0):
        """Draw the division holding this town off it.

        Every settlement in the sector now opens with one standing in
        it, which is the point of the garrison rule and is a real
        force: three thousand men. These tests are about the
        *mechanism* — that a landing puts men ashore and that they can
        take a place, that ground no ship can reach can be taken on
        foot — not about whether one division beats another, so the
        defence is cleared the same way the battery already was.
        """
        w = self.w
        held = [u for u in w.infantry
                if u.alive and not u.embarked
                and math.dist([u.x, u.y], [place.x, place.y]) <= reach]
        for u in held:
            u.regiments = []
        w.infantry = [u for u in w.infantry if u not in held]
        return held

    def test_a_landing_puts_regiments_on_the_beach_and_they_take_the_place(self):
        w = self.w
        target = self.beach(w)
        self.undefend(target)
        ship = next(s for s in w.ships if s.kind == 'AP' and s.side == 'Blue')
        ship.hold = []
        for _ in range(2):
            w.add_infantry('Blue', ship.x, ship.y, aboard=ship, regiments=1)
        ship.x, ship.y = w.board.sea_point([target.anchor[0], target.anchor[1]])
        target.battery = 0
        w.order_ships([ship.id], 'Land marines', target.anchor, target.id, manual=True)
        for _ in range(4*60*96):
            w.tick(.25)
            if target.side == 'Blue':
                break
        self.assertEqual(target.side, 'Blue')
        self.assertFalse(ship.hold, 'the transport never unloaded')
        self.assertTrue([u for u in w.infantry if not u.embarked and u.side == 'Blue'])

    def test_the_garrison_has_to_be_broken_before_the_place_changes_hands(self):
        w = self.w
        target = self.beach(w)
        target.battery = 0
        u = w.add_infantry('Blue', target.x, target.y)
        u.order, u.target = 'Besiege', target.id
        self.assertGreater(target.garrison, 1)
        for _ in range(200):
            w.press_siege(u, 1.0)
            if target.garrison <= .5:
                break
            self.assertEqual(target.capture, 0,
                             'the town began to fall with men still holding it')

    def test_a_siege_costs_the_besieger_men(self):
        w = self.w
        target = self.beach(w)
        u = w.add_infantry('Blue', target.x, target.y)
        u.order, u.target = 'Besiege', target.id
        full = u.strength
        for _ in range(120):
            w.press_siege(u, 1.0)
        self.assertLess(u.strength, full)

    def test_an_inland_town_can_be_taken_on_foot(self):
        """The nine towns no ship could ever reach.

        This is the point of the whole feature: ground that was
        permanently neutral because the only way to take anything was to
        park a transport off its beach, and these have no beach.
        """
        w = self.w
        lf = w.board.landform
        pair = None
        for town in w.islands:
            if not town.landlocked or town.side in ('Blue', 'Red'):
                continue
            for friend in same_island(w, town):
                if w.board.land_route([friend.x, friend.y], [town.x, town.y]):
                    pair = (friend, town)
                    break
            if pair:
                break
        self.assertIsNotNone(pair, 'no reachable inland town on this map')
        start, town = pair
        self.undefend(town)
        u = w.add_infantry('Blue', start.x, start.y)
        w.order_troops([u.id], 'Besiege', [town.x, town.y], town.id)
        for _ in range(4*60*24*10):
            w.tick(.25)
            if town.side == 'Blue':
                break
        self.assertEqual(town.side, 'Blue',
                         'a regiment could not take an inland town on foot')

    def test_taking_a_capital_breaks_the_realm_and_not_the_campaign(self):
        """A seat of government falling is an ending for one country.

        It used to be the ending for everybody: `main` was the only
        capture that set `winner`, which made two of the sector's
        thirteen harbours the whole of the war. The realm now moves
        its government to whatever it has left and sues for peace.
        """
        w = self.w
        enemy = next(i for i in w.islands if i.capital and i.side == 'Red')
        enemy.battery = enemy.garrison = 0
        enemy.capture, enemy.capture_side = 99, 'Blue'
        u = w.add_infantry('Blue', enemy.x, enemy.y)
        u.order, u.target = 'Besiege', enemy.id
        w.press_siege(u, 15)
        self.assertEqual(enemy.side, 'Blue')
        self.assertIsNone(w.winner)
        self.assertFalse(enemy.capital, 'the captor kept the loser\'s seat')
        moved = next(i for i in w.islands if i.side == 'Red' and i.capital)
        self.assertEqual(w.powers['Red'].capital, moved.id)

    def test_capture_writes_off_the_aircraft_based_there(self):
        """The bookkeeping both paths share."""
        w = self.w
        target = self.beach(w)
        target.side = 'Red'
        plane = w.add_plane('Fighter', 'Red', target)
        plane.status = 'Ready'
        u = w.add_infantry('Blue', target.x, target.y)
        w.take_settlement(target, 'Blue', u)
        self.assertEqual(target.side, 'Blue')
        self.assertEqual(plane.status, 'Lost')

    def test_a_siege_keeps_the_beachhead_alive(self):
        """The decay loop runs on every settlement every tick.

        It takes 1.6 points a minute off any capture nobody has touched
        for an hour. A regiment standing in the town is touching it.
        """
        w = self.w
        target = self.beach(w)
        target.battery = 0
        target.garrison = 0
        u = w.add_infantry('Blue', target.x, target.y)
        u.order, u.target = 'Besiege', target.id
        for _ in range(4*90):
            w.tick(.25)
            if target.side == 'Blue':
                break
        self.assertTrue(target.side == 'Blue' or target.capture > 0,
                        'the siege rotted away under the decay loop')


class PersistenceTests(unittest.TestCase):
    def test_regiments_survive_a_save(self):
        w = quiet()
        home = next(i for i in w.islands if i.side == 'Blue' and i.main)
        u = w.add_infantry('Blue', home.x, home.y)
        w.hurt_division(u, u.strength-812.5)
        u.order, u.target = 'Besiege', home.id
        ship = next(s for s in w.ships if s.kind == 'AP' and s.side == 'Blue')
        # Opening transports sail empty now, so put somebody aboard
        # before asking whether she survives the round trip.
        riding = w.add_infantry('Blue', ship.x, ship.y,
                                aboard=ship, regiments=1).id
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'save.json'
            w.save(path)
            back = World.load(path)
        same = back.entity(u.id)
        self.assertIsInstance(same, Division)
        self.assertAlmostEqual(same.strength, 812.5)
        self.assertEqual(same.order, 'Besiege')
        self.assertEqual(len(back.infantry), len(w.infantry))
        carried = back.entity(riding)
        self.assertTrue(carried.embarked)
        self.assertIn(riding, back.entity(ship.id).hold)

    def test_a_save_from_before_troops_existed_gets_its_transports_loaded(self):
        """An old campaign must not resume with hulls that can land nothing.

        Those transports were carrying an abstract 180 marines, a field
        that no longer exists, so they come back from a version 7 save
        with empty holds — and the staff would never plan another
        landing for the rest of the war.
        """
        w = quiet()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'old.json'
            w.save(path)
            import json
            data = json.loads(path.read_text(encoding='utf8'))
            data['version'] = 7
            data.pop('infantry', None)
            path.write_text(json.dumps(data), encoding='utf8')
            back = World.load(path)
        transports = [s for s in back.ships
                      if s.kind == 'AP' and s.alive and not s.convoy]
        self.assertTrue(transports)
        for ship in transports:
            with self.subTest(ship.name):
                self.assertEqual(len(ship.hold), LIFT['AP'])
                self.assertEqual(len(back.embarked(ship)), LIFT['AP'])
        # And nothing was loaded onto a wreck, which would drown on the
        # next tick.
        for unit in back.infantry:
            carrier = back.entity(unit.aboard)
            with self.subTest(unit.name):
                self.assertTrue(carrier is None or carrier.alive)
        before = len(back.infantry)
        back.step(120)
        self.assertEqual(len(back.infantry), before,
                         'regiments were lost immediately after loading')


if __name__ == '__main__':
    unittest.main()
