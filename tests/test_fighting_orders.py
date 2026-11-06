"""The three fighting orders: Engage, Torpedo attack, Bombard.

Engage used to be the only one, and it meant 'go at him'. A cruiser told
to engage a battleship would start a torpedo run on her own initiative and
close to five miles to make it, which is not what the order says and not
what anybody wanted. The three are now distinct, and each is tested for
the thing that distinguishes it.
"""
import os
os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'
import math
import unittest
from combathelm import COMBAT_ORDERS
from simulation import World, Island, Ship, gun_fraction


def arena(seed=77, mine='CA', theirs='BB', gap=16.0):
    """Two ships alone in clear water, the enemy lying stopped."""
    w = World(seed, 13, 15)
    w.ai_timer = 1e9
    a = next(s for s in w.ships if s.side == 'Blue' and s.kind == mine and not s.convoy)
    b = next(s for s in w.ships if s.side == 'Red' and s.kind == theirs and not s.convoy)
    a.x, a.y = b.x-gap, b.y
    a.heading = 0.0
    w.ships = [a, b]
    for f in w.formations:
        f.auto = False
    for s in (a, b):
        s.auto = False
        s.order, s.destination, s.station = 'Hold', None, None
    b.weapons = 'Hold fire'
    w.detect()
    return w, a, b


def settle(w, a, b, minutes):
    """Run the action, returning (range, relative bearing) each quarter."""
    track = []
    for _ in range(int(minutes*4)):
        w.tick(.25)
        if not (a.alive and b.alive):
            break
        phi = math.degrees(math.atan2(b.y-a.y, b.x-a.x)-a.heading) % 360
        track.append((math.dist([a.x, a.y], [b.x, b.y]), min(phi, 360-phi)))
    return track


class EngageTests(unittest.TestCase):
    def test_engage_stands_off_near_the_edge_of_its_range(self):
        w, a, b = arena(mine='CA', theirs='BB')
        w.order_ships([a.id], 'Engage', [b.x, b.y], b.id, manual=True,
                      intent=w.ORDER_INTENT['Engage'])
        track = settle(w, a, b, 90)
        tail = track[-len(track)//4:]
        held = sorted(d for d, _ in tail)[len(tail)//2]
        reach = w.ship_gun_range(a)
        self.assertGreater(held/reach, .70, 'she closed far inside her own range')
        self.assertLess(held/reach, 1.15, 'she never came into range at all')

    def test_engage_does_not_start_a_torpedo_run(self):
        """The complaint that prompted all this.

        A light ship told to engage would reach the third clause of the
        attack test — no role, light ship, heavy enemy — and charge to
        torpedo water behind the player's back. Engage sets a role, so it
        cannot.
        """
        for mine in ('CL', 'DD'):
            w, a, b = arena(mine=mine, theirs='BB')
            w.order_ships([a.id], 'Engage', [b.x, b.y], b.id, manual=True,
                          intent=w.ORDER_INTENT['Engage'])
            with self.subTest(mine):
                self.assertEqual(a.tactical_role, 'gunline')
                settle(w, a, b, 20)
                self.assertNotEqual(a.attack_run, 'in',
                                    'she began a torpedo run she was not ordered to make')

    def test_the_station_is_set_at_the_range_the_order_wants(self):
        w, a, b = arena(mine='CA', theirs='BB', gap=24.0)
        w.order_ships([a.id], 'Engage', [b.x, b.y], b.id, manual=True,
                      intent=w.ORDER_INTENT['Engage'])
        want = w.ship_gun_range(a)*w.ENGAGE_STAND
        self.assertAlmostEqual(math.dist(a.station, [b.x, b.y]), want, delta=2.5)

    def test_a_ship_already_too_close_is_backed_off(self):
        """The station pulls her out as readily as it pulls her in."""
        w, a, b = arena(mine='CA', theirs='BB', gap=3.0)
        w.order_ships([a.id], 'Engage', [b.x, b.y], b.id, manual=True,
                      intent=w.ORDER_INTENT['Engage'])
        self.assertGreater(math.dist(a.station, [b.x, b.y]), 6.0)

    def test_she_fights_angled_rather_than_flat_broadside(self):
        """Full broadside, half the target.

        Lying beam-on brings no more guns to bear than thirty degrees does
        and hands the enemy the whole length of the ship. The helm used to
        count guns and nothing else, so every action was fought beam-on.
        """
        w, a, b = arena(mine='CA', theirs='BB')
        w.order_ships([a.id], 'Engage', [b.x, b.y], b.id, manual=True,
                      intent=w.ORDER_INTENT['Engage'])
        track = settle(w, a, b, 90)
        tail = track[-len(track)//4:]
        guns = sum(gun_fraction(a.kind, phi) for _, phi in tail)/len(tail)
        shown = sum(abs(math.sin(math.radians(phi))) for _, phi in tail)/len(tail)
        self.assertGreater(guns, .80, 'she gave up her broadside')
        self.assertLess(shown, .92, 'she lay flat beam-on all action')


class TorpedoAttackTests(unittest.TestCase):
    def test_a_torpedo_attack_closes_and_fires(self):
        w, a, b = arena(mine='DD', theirs='BB')
        loaded = a.torpedoes
        self.assertGreater(loaded, 0)
        w.order_ships([a.id], 'Torpedo attack', [b.x, b.y], b.id, manual=True,
                      intent=w.ORDER_INTENT['Torpedo attack'])
        self.assertEqual(a.tactical_role, 'torpedo')
        settle(w, a, b, 120)
        self.assertLess(a.torpedoes, loaded, 'she never fired')

    def test_her_station_is_torpedo_water(self):
        w, a, b = arena(mine='DD', theirs='BB', gap=20.0)
        w.order_ships([a.id], 'Torpedo attack', [b.x, b.y], b.id, manual=True,
                      intent=w.ORDER_INTENT['Torpedo attack'])
        self.assertAlmostEqual(math.dist(a.station, [b.x, b.y]),
                               w.TORPEDO_RUN, delta=2.0)

    def test_she_turns_out_once_her_tubes_are_spent(self):
        w, a, b = arena(mine='DD', theirs='BB')
        w.order_ships([a.id], 'Torpedo attack', [b.x, b.y], b.id, manual=True,
                      intent=w.ORDER_INTENT['Torpedo attack'])
        settle(w, a, b, 180)
        self.assertIn(a.attack_run, ('out', 'regroup', ''),
                      'she should break off after the attack, not loiter')


class BombardTests(unittest.TestCase):
    def shore(self, w):
        return next(i for i in w.islands
                    if i.side == 'Red' and i.battery > 0 and not i.landlocked)

    def gunship(self, w, place):
        s = next(x for x in w.ships if x.side == 'Blue' and x.kind == 'BB')
        s.x, s.y = w.board.sea_point([place.anchor[0]-14, place.anchor[1]])
        w.ships = [s]
        w.ai_timer = 1e9
        for f in w.formations:
            f.auto = False
        s.auto = False
        s.order, s.destination, s.station = 'Hold', None, None
        return s

    def test_a_bombardment_silences_the_battery_and_then_stops(self):
        w = World(77, 13, 15)
        place = self.shore(w)
        gun = self.gunship(w, place)
        w.order_ships([gun.id], 'Bombard', place.anchor, place.id, manual=True,
                      intent=w.ORDER_INTENT['Bombard'])
        self.assertEqual(gun.tactical_role, 'bombard')
        for _ in range(4*60*24):
            w.tick(.25)
            if gun.order != 'Bombard' or not gun.alive:
                break
        self.assertTrue(gun.alive)
        self.assertEqual(gun.order, 'Hold', 'she should cease fire by herself')
        self.assertLessEqual(place.battery, 0)
        self.assertLessEqual(place.garrison, w.BOMBARD_DONE)

    def test_she_stops_if_the_place_becomes_ours(self):
        w = World(77, 13, 15)
        place = self.shore(w)
        gun = self.gunship(w, place)
        w.order_ships([gun.id], 'Bombard', place.anchor, place.id, manual=True,
                      intent=w.ORDER_INTENT['Bombard'])
        place.side = 'Blue'
        w.tick(.25)
        self.assertEqual(gun.order, 'Hold')

    def test_she_does_not_steam_onto_the_battery(self):
        """A bombardment is made from gun range, not from the anchorage.

        Clicking a harbour hands the order its anchor, and steaming to the
        anchor put a battleship a mile off the guns shooting at her.
        """
        w = World(77, 13, 15)
        place = self.shore(w)
        gun = self.gunship(w, place)
        w.order_ships([gun.id], 'Bombard', place.anchor, place.id, manual=True,
                      intent=w.ORDER_INTENT['Bombard'])
        self.assertGreater(math.dist(gun.station, place.anchor), 6.0)
        closest = math.dist([gun.x, gun.y], place.anchor)
        for _ in range(4*60*6):
            w.tick(.25)
            if gun.order != 'Bombard':
                break
            closest = min(closest, math.dist([gun.x, gun.y], place.anchor))
        self.assertGreater(closest, 4.0, 'she went alongside the battery')


class OrderPlumbingTests(unittest.TestCase):
    def test_the_fighting_orders_are_the_three_of_them(self):
        self.assertEqual(set(COMBAT_ORDERS),
                         {'Engage', 'Torpedo attack', 'Bombard'})
        w = World(77, 13, 15)
        self.assertEqual(set(w.ORDER_INTENT), set(COMBAT_ORDERS))

    def test_an_ordinary_order_clears_the_fighting_intent(self):
        w, a, b = arena()
        w.order_ships([a.id], 'Engage', [b.x, b.y], b.id, manual=True,
                      intent=w.ORDER_INTENT['Engage'])
        self.assertTrue(a.tactical_role)
        w.order_ships([a.id], 'Move', [a.x+5, a.y], manual=True)
        self.assertEqual(a.tactical_role, '')
        self.assertEqual(a.tactical_range, 0.0)

    def test_switching_between_fighting_orders_switches_the_intent(self):
        w, a, b = arena(mine='DD')
        for order, role in (('Engage', 'gunline'), ('Torpedo attack', 'torpedo'),
                            ('Bombard', 'bombard'), ('Engage', 'gunline')):
            w.order_ships([a.id], order, [b.x, b.y], b.id, manual=True,
                          intent=w.ORDER_INTENT[order])
            with self.subTest(order):
                self.assertEqual(a.tactical_role, role)


if __name__ == '__main__':
    unittest.main()
