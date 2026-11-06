"""The four arms, and what they cost.

Each arm has to be worth raising for a reason that is not simply "it is
better". Marines land unscathed where infantry are cut up on the way in.
Armour wants open country and is a liability in the jungle. Artillery
kills what cannot reach it and dies to anything that can.

The yardstick throughout is the even infantry fight: two divisions on the
same ground wreck each other over several hours and both give way. Every
claim below is measured against that rather than asserted.
"""
import os
os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'
import math
import unittest
from landform import BIOMES, ARMOUR_GROUND, B_PLAINS, B_JUNGLE
from simulation import World, TROOPS, FOOD, FOOD_COST, MATERIAL_COST, CATALOG


def quiet(seed=77):
    w = World(seed, 13, 15)
    w.ai_timer = 1e9
    w.ai_purchase_at = 1e9
    return w


def clear_spot(w, biome=None, room=4):
    """Ground on the home island with elbow room, of a named biome."""
    lf = w.board.landform
    home = next(i for i in w.islands if i.side == 'Blue' and i.main)
    land = lf.island_at(int(home.x), int(home.y))
    for (x, y) in lf.cells:
        if lf.island_at(x, y) != land:
            continue
        if biome and BIOMES[lf.biome[y*960+x]] != biome:
            continue
        if all(lf.island_at(x+dx, y+dy) == land
               for dx in (-room, 0, room) for dy in (-room, 0, room)):
            return (x, y)
    return None


def duel(blue_arm, red_arm, biome=None, gap=1, hours=18):
    w = quiet()
    spot = clear_spot(w, biome)
    if spot is None:
        return None
    a = w.add_infantry('Blue', spot[0], spot[1], kind=blue_arm)
    b = w.add_infantry('Red', spot[0]+gap, spot[1], kind=red_arm)
    a.order = b.order = 'Hold'
    for _ in range(int(hours*60*4)):
        w.tick(.25)
        if not (a.alive and b.alive) or 'Retreat' in (a.order, b.order):
            break
    return w, a, b


class ArmourTests(unittest.TestCase):
    def test_armour_marches_faster_than_foot(self):
        self.assertGreater(TROOPS['Armour'][2], TROOPS['Infantry'][2])

    def test_the_ground_decides_what_armour_is_worth(self):
        self.assertGreater(ARMOUR_GROUND[B_PLAINS], 1.5)
        self.assertLess(ARMOUR_GROUND[B_JUNGLE], .6)
        w = quiet()
        lf = w.board.landform
        plains = clear_spot(w, 'Plains')
        jungle = clear_spot(w, 'Jungle')
        if plains is None or jungle is None:
            self.skipTest('no such ground on the home island')
        open_tank = w.add_infantry('Blue', *plains, kind='Armour')
        deep_tank = w.add_infantry('Blue', *jungle, kind='Armour')
        self.assertGreater(w.delivery(open_tank), w.delivery(deep_tank)*2)

    def test_only_armour_cares_where_it_is_standing(self):
        w = quiet()
        spot = clear_spot(w, 'Jungle') or clear_spot(w)
        for arm in ('Infantry', 'Marines', 'Artillery'):
            u = w.add_infantry('Blue', *spot, kind=arm)
            with self.subTest(arm):
                self.assertEqual(w.delivery(u), 1.0)

    def test_armour_beats_foot_in_the_open(self):
        got = duel('Armour', 'Infantry', 'Plains')
        if got is None:
            self.skipTest('no plains on the home island')
        w, tanks, foot = got
        self.assertEqual(foot.order, 'Retreat', 'the infantry should break')
        self.assertNotEqual(tanks.order, 'Retreat')
        self.assertGreater(tanks.strength, foot.strength)

    def test_and_loses_to_foot_in_the_jungle(self):
        got = duel('Armour', 'Infantry', 'Jungle')
        if got is None:
            self.skipTest('no jungle on the home island')
        w, tanks, foot = got
        self.assertEqual(tanks.order, 'Retreat', 'the tanks should break')
        self.assertGreater(foot.strength, tanks.strength)

    def test_armour_is_armoured(self):
        w = quiet()
        spot = clear_spot(w)
        tanks = w.add_infantry('Blue', *spot, kind='Armour')
        foot = w.add_infantry('Blue', *spot, kind='Infantry')
        tanks.order = foot.order = 'Hold'
        enemy = w.add_infantry('Red', spot[0]+1, spot[1])
        self.assertGreater(w.holding_value(tanks, [enemy]),
                           w.holding_value(foot, [enemy]))


class ArtilleryTests(unittest.TestCase):
    def test_guns_hurt_what_cannot_reach_them(self):
        w = quiet()
        spot = clear_spot(w, room=8)
        guns = w.add_infantry('Blue', *spot, kind='Artillery')
        mark = w.add_infantry('Red', spot[0]+6, spot[1])
        guns.order = mark.order = 'Hold'
        self.assertGreater(math.dist([guns.x, guns.y], [mark.x, mark.y]),
                           w.CONTACT)
        self.assertLess(math.dist([guns.x, guns.y], [mark.x, mark.y]),
                        w.GUN_REACH)
        for _ in range(4*120):
            w.tick(.25)
        self.assertLess(mark.strength, mark.max_strength, 'the guns were silent')
        self.assertEqual(guns.strength, guns.max_strength,
                         'the guns took losses from something out of reach')

    def test_beyond_their_reach_the_guns_do_nothing(self):
        w = quiet()
        spot = clear_spot(w, room=14)
        if spot is None:
            self.skipTest('nowhere with that much room')
        guns = w.add_infantry('Blue', *spot, kind='Artillery')
        far = w.add_infantry('Red', spot[0]+int(w.GUN_REACH)+5, spot[1])
        guns.order = far.order = 'Hold'
        if math.dist([guns.x, guns.y], [far.x, far.y]) <= w.GUN_REACH:
            self.skipTest('could not place it out of reach')
        for _ in range(4*120):
            w.tick(.25)
        self.assertEqual(far.strength, far.max_strength)

    def test_guns_are_overrun_by_anything_that_closes(self):
        got = duel('Artillery', 'Infantry', gap=1)
        w, guns, foot = got
        self.assertEqual(guns.order, 'Retreat')
        self.assertGreater(foot.strength, guns.strength*4)

    def test_being_closed_with_is_what_ruins_them(self):
        w = quiet()
        spot = clear_spot(w)
        guns = w.add_infantry('Blue', *spot, kind='Artillery')
        guns.order = 'Hold'
        foe = w.add_infantry('Red', spot[0]+1, spot[1])
        self.assertAlmostEqual(w.holding_value(guns, [foe]),
                               w.holding_value(guns, [])*w.ARTILLERY_CLOSE,
                               places=4)


class MarineTests(unittest.TestCase):
    def beach(self, w):
        return next(i for i in w.islands if i.side not in ('Blue', 'Red')
                    and i.naval and not i.landlocked)

    def land_with(self, arm):
        """Put one body of this arm onto a defended beach and see what is left."""
        w = quiet()
        target = self.beach(w)
        target.garrison = 90
        target.battery = 40
        ship = next(s for s in w.ships if s.kind == 'AP' and s.side == 'Blue')
        for unit in list(w.embarked(ship)):
            unit.aboard = None
        ship.hold = []
        troops = w.add_infantry('Blue', target.x, target.y, kind=arm, regiments=1)
        troops.aboard = ship.id
        ship.hold = [troops.id]
        ship.x, ship.y = w.board.sea_point([target.anchor[0], target.anchor[1]])
        full = troops.strength
        w.landing(ship, target, 1.0)
        return full, troops.strength

    def test_marines_land_unscathed_where_infantry_are_cut_up(self):
        """The whole reason to raise them."""
        full, foot = self.land_with('Infantry')
        _full, marines = self.land_with('Marines')
        self.assertLess(foot, full, 'the infantry landing cost nothing')
        self.assertEqual(marines, _full, 'the marines paid a toll')

    def test_marines_are_not_simply_better_infantry(self):
        """They are fewer and no stronger in the field."""
        self.assertLess(TROOPS['Marines'][1], TROOPS['Infantry'][1])
        w, marines, foot = duel('Marines', 'Infantry')
        self.assertLessEqual(marines.strength, foot.strength)


class CostTests(unittest.TestCase):
    def setUp(self):
        self.w = quiet()
        self.home = next(i for i in self.w.islands
                         if i.side == 'Blue' and i.main)
        self.w.money['Blue'] = 99999

    def test_every_arm_is_buildable_and_costs_what_it_should(self):
        for arm in TROOPS:
            with self.subTest(arm):
                self.assertIn(arm, CATALOG)
                self.assertEqual(CATALOG[arm][2], 'Troops')
                self.assertGreater(self.w.food_bill('Blue', arm), 0)
                self.assertIn('Rubber', MATERIAL_COST[arm])

    def test_the_mechanised_arms_want_iron_and_armour_wants_oil(self):
        self.assertIn('Iron', MATERIAL_COST['Armour'])
        self.assertIn('Iron', MATERIAL_COST['Artillery'])
        self.assertGreater(MATERIAL_COST['Armour']['Iron'],
                           MATERIAL_COST['Artillery']['Iron'])
        self.assertIn('Oil', MATERIAL_COST['Armour'])
        self.assertNotIn('Oil', MATERIAL_COST['Infantry'])
        self.assertNotIn('Iron', MATERIAL_COST['Infantry'])

    def test_food_is_payable_in_either_grain(self):
        """Which is what finally gives wheat something to be for."""
        w = self.w
        w.stock['Blue']['Rice'] = 0
        w.stock['Blue']['Wheat'] = 400
        self.assertEqual(w.food_shortfall('Blue', 'Infantry'), 0)
        self.assertEqual(w.build_error('Blue', self.home.id, 'Infantry'), '')
        ok, _ = w.purchase('Blue', self.home.id, 'Infantry')
        self.assertTrue(ok)
        self.assertEqual(w.stock['Blue']['Wheat'], 400-FOOD_COST['Infantry'])
        # And the other way round.
        w.stock['Blue']['Rice'] = 400
        w.stock['Blue']['Wheat'] = 0
        ok, _ = w.purchase('Blue', self.home.id, 'Marines')
        self.assertTrue(ok)
        self.assertEqual(w.stock['Blue']['Rice'], 400-FOOD_COST['Marines'])

    def test_neither_grain_and_nothing_is_raised(self):
        w = self.w
        for grain in FOOD:
            w.stock['Blue'][grain] = 2
        error = w.build_error('Blue', self.home.id, 'Infantry')
        self.assertIn('food', error.lower())

    def test_the_grain_goes_back_when_a_project_is_cancelled(self):
        w = self.w
        before = w.food_in_hand('Blue')
        ok, _ = w.purchase('Blue', self.home.id, 'Armour')
        self.assertTrue(ok)
        self.assertLess(w.food_in_hand('Blue'), before)
        w.cancel_build(w.build_queue[-1]['id'], 'Blue')
        self.assertAlmostEqual(w.food_in_hand('Blue'), before)

    def test_ships_do_not_eat(self):
        self.assertEqual(self.w.food_bill('Blue', 'DD'), 0)
        self.assertEqual(self.w.food_bill('Blue', 'Port works'), 0)

    def test_an_arm_bought_turns_up_as_a_division_of_that_arm(self):
        w = self.w
        for grain in FOOD:
            w.stock['Blue'][grain] = 900
        for name in ('Iron', 'Oil', 'Rubber'):
            w.stock['Blue'][name] = 900
        ok, _ = w.purchase('Blue', self.home.id, 'Armour')
        self.assertTrue(ok)
        for _ in range(int(CATALOG['Armour'][1]/60)+4):
            w.step(60)
            if any(u.kind == 'Armour' for u in w.infantry):
                break
        tanks = [u for u in w.infantry if u.kind == 'Armour']
        self.assertTrue(tanks, 'the armour never arrived')
        self.assertEqual(len(tanks[0].regiments), TROOPS['Armour'][3])


if __name__ == '__main__':
    unittest.main()
