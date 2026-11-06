"""Regiments fighting each other in the open.

Three things decide a field action: how many men are in front of you, what
the ground is worth to you, and how many directions they are coming from.
Losses go with the enemy's numbers rather than with the difference between
the two sides, so an unequal fight runs away from the weaker side instead
of grinding to a draw.

Terrain and flanking work on what a regiment *takes*, never on what she
deals — holding a jungle ridge does not improve your fire, it worsens
theirs.
"""
import os
os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'
import math
import unittest
from landform import BIOMES, COVER
from simulation import World


def quiet(seed=77):
    w = World(seed, 13, 15)
    w.ai_timer = 1e9
    w.ai_purchase_at = 1e9
    return w


def home_island(w):
    lf = w.board.landform
    home = next(i for i in w.islands if i.side == 'Blue' and i.main)
    return lf.island_at(int(home.x), int(home.y))


def open_ground(w, land):
    """A cell with room round it on the given landmass."""
    lf = w.board.landform
    for (x, y) in lf.cells:
        if lf.island_at(x, y) != land:
            continue
        if all(lf.island_at(x+dx, y+dy) == land
               for dx in (-2, 0, 2) for dy in (-2, 0, 2)):
            return (x, y)
    raise AssertionError('nowhere with elbow room on that island')


def fight(w, blues, reds, hours=14):
    """Run until one side gives way or is destroyed."""
    for _ in range(int(hours*60*4)):
        w.tick(.25)
        if any(not u.alive or u.order == 'Retreat' for u in blues+reds):
            break
    return (w.time-360)/60


class ContactTests(unittest.TestCase):
    def setUp(self):
        self.w = quiet()
        self.land = home_island(self.w)
        self.spot = open_ground(self.w, self.land)

    def test_regiments_of_one_side_do_not_fight_each_other(self):
        w = self.w
        a = w.add_infantry('Blue', *self.spot)
        b = w.add_infantry('Blue', self.spot[0]+1, self.spot[1])
        full = (a.strength, b.strength)
        for _ in range(4*60*4):
            w.tick(.25)
        self.assertEqual((a.strength, b.strength), full)

    def test_regiments_out_of_reach_of_each_other_do_not_fight(self):
        w = self.w
        a = w.add_infantry('Blue', *self.spot)
        b = w.add_infantry('Red', self.spot[0]+int(w.CONTACT)+6, self.spot[1])
        if math.dist([a.x, a.y], [b.x, b.y]) <= w.CONTACT:
            self.skipTest('could not place them far enough apart')
        full = (a.strength, b.strength)
        for _ in range(4*60*2):
            w.tick(.25)
        self.assertEqual((a.strength, b.strength), full)

    def test_enemies_in_contact_both_take_losses(self):
        w = self.w
        a = w.add_infantry('Blue', *self.spot)
        b = w.add_infantry('Red', self.spot[0]+1, self.spot[1])
        a.order = b.order = 'Hold'
        for _ in range(4*30):
            w.tick(.25)
        self.assertLess(a.strength, a.max_strength)
        self.assertLess(b.strength, b.max_strength)

    def test_an_engagement_is_entered_in_the_battle_record(self):
        w = self.w
        a = w.add_infantry('Blue', *self.spot)
        b = w.add_infantry('Red', self.spot[0]+1, self.spot[1])
        a.order = b.order = 'Hold'
        for _ in range(4*20):
            w.tick(.25)
        land = [v for v in w.battles if v.category == 'Land action']
        self.assertTrue(land, 'a field action went unrecorded')
        battle = land[0]
        self.assertIn(a.id, battle.participants)
        self.assertIn(b.id, battle.participants)
        # A regiment's health in the record is her strength.
        self.assertGreater(battle.forces[str(a.id)]['health'], 0)

    def test_a_land_action_is_named_after_the_ground_not_the_sea(self):
        """'Battle off Ziegler Point' for a fight two miles inland.

        The sea namer picks the nearest cape, strait or shelf, which is
        right for a fleet action and absurd for a column — it names the
        fight after a headland nobody involved can see. Ashore the
        province is the name of the ground itself, and 'of' replaces the
        nautical 'off'.
        """
        w = self.w
        a = w.add_infantry('Blue', *self.spot)
        b = w.add_infantry('Red', self.spot[0]+1, self.spot[1])
        a.order = b.order = 'Hold'
        for _ in range(4*20):
            w.tick(.25)
        battle = next(v for v in w.battles if v.category == 'Land action')
        province = w.board.landform.province_at(int(a.x), int(a.y))
        self.assertIsNotNone(province)
        self.assertIn(province['name'], battle.name)
        self.assertNotIn(' off ', battle.name)
        self.assertIn(' of ', battle.name)

    def test_a_sea_action_is_still_named_for_the_sea(self):
        w = self.w
        spot = (int(self.spot[0]), int(self.spot[1]))
        self.assertNotEqual(w.board.land_place(*spot),
                            w.board.battle_place(*spot),
                            'the two namers should not agree on land')
        ships = [s for s in w.ships if s.alive and not s.convoy]
        blue = next(s for s in ships if s.side == 'Blue')
        red = next(s for s in ships if s.side == 'Red')
        red.x, red.y = blue.x, blue.y
        battle = w.commit(blue, red)
        self.assertIsNotNone(battle)
        self.assertEqual(battle.category, 'Surface action')
        self.assertEqual(battle.name,
                         'Battle '+w.board.battle_place(battle.x, battle.y))


class OddsTests(unittest.TestCase):
    def setUp(self):
        self.w = quiet()
        self.land = home_island(self.w)
        self.spot = open_ground(self.w, self.land)

    def test_numbers_decide_and_decide_faster_the_longer_the_odds(self):
        """Losses go with the enemy's strength, so odds compound."""
        kept = {}
        for many in (1, 2, 3):
            w = quiet()
            spot = open_ground(w, home_island(w))
            blues = [w.add_infantry('Blue', spot[0], spot[1]) for _ in range(many)]
            reds = [w.add_infantry('Red', spot[0]+1, spot[1])]
            for u in blues+reds:
                u.order = 'Hold'
            fight(w, blues, reds)
            kept[many] = sum(u.strength for u in blues)/many
            with self.subTest(odds=f'{many}:1'):
                self.assertEqual(reds[0].order, 'Retreat',
                                 'the outnumbered side should give way')
        self.assertLess(kept[1], kept[2])
        self.assertLess(kept[2], kept[3])

    def test_an_even_fight_on_even_ground_ruins_both(self):
        w = self.w
        a = w.add_infantry('Blue', *self.spot)
        b = w.add_infantry('Red', self.spot[0]+1, self.spot[1])
        a.order = b.order = 'Hold'
        fight(w, [a], [b])
        self.assertAlmostEqual(a.strength, b.strength, delta=40)
        self.assertLess(a.strength, a.max_strength*.5)


class GroundTests(unittest.TestCase):
    def pair(self, w):
        """Two cells near each other, one good to hold and one bad."""
        lf = w.board.landform
        land = home_island(w)
        cover = {(x, y): lf.cover_at(x, y) for (x, y) in lf.cells
                 if lf.island_at(x, y) == land}
        for (x, y), here in cover.items():
            if here < 1.6:
                continue
            for dx in range(-2, 3):
                for dy in range(-2, 3):
                    other = (x+dx, y+dy)
                    if (other in cover and cover[other] <= 1.05
                            and math.hypot(dx, dy) >= 1.5):
                        return (x, y), other
        return None

    def test_cover_differs_by_ground_and_is_not_just_the_going(self):
        w = quiet()
        lf = w.board.landform
        self.assertGreater(COVER[3], COVER[5], 'jungle should beat plains')   # B_JUNGLE/B_PLAINS
        self.assertLess(COVER[2], COVER[5], 'a marsh is no place to defend')  # B_MARSH
        # And the two tables genuinely disagree somewhere: a marsh is slow
        # to cross *and* bad to hold, which the going alone cannot say.
        from landform import GOING, B_MARSH, B_PLAINS
        self.assertGreater(GOING[B_MARSH], GOING[B_PLAINS])
        self.assertLess(COVER[B_MARSH], COVER[B_PLAINS])

    def test_the_better_ground_wins_an_otherwise_even_fight(self):
        w = quiet()
        spots = self.pair(w)
        if spots is None:
            self.skipTest('no sharp cover contrast on the home island')
        good, bad = spots
        a = w.add_infantry('Blue', *good)
        b = w.add_infantry('Red', *bad)
        a.order = b.order = 'Hold'
        if math.dist([a.x, a.y], [b.x, b.y]) > w.CONTACT:
            self.skipTest('the two cells are out of contact')
        fight(w, [a], [b])
        self.assertEqual(b.order, 'Retreat', 'the side in the open should break')
        self.assertGreater(a.strength, b.strength*1.5)

    def test_holding_ground_is_worth_what_the_ground_is_worth(self):
        w = quiet()
        land = home_island(w)
        spot = open_ground(w, land)
        a = w.add_infantry('Blue', *spot)
        b = w.add_infantry('Red', spot[0]+1, spot[1])
        a.order = 'Hold'
        self.assertAlmostEqual(w.holding_value(a, [b]),
                               w.board.landform.cover_at(int(a.x), int(a.y)),
                               places=4)


class FlankTests(unittest.TestCase):
    def setUp(self):
        self.w = quiet()
        self.spot = open_ground(self.w, home_island(self.w))

    def test_one_enemy_is_no_flank_at_all(self):
        w = self.w
        a = w.add_infantry('Blue', *self.spot)
        b = w.add_infantry('Red', self.spot[0]+1, self.spot[1])
        self.assertEqual(w.spread_of(a, [b]), 0.0)

    def test_enemies_on_two_sides_are_a_wide_spread(self):
        w = self.w
        a = w.add_infantry('Blue', *self.spot)
        east = w.add_infantry('Red', self.spot[0]+2, self.spot[1])
        west = w.add_infantry('Red', self.spot[0]-2, self.spot[1])
        self.assertAlmostEqual(w.spread_of(a, [east, west]), 180.0, delta=25)

    def test_being_taken_from_two_sides_costs_the_ground_you_hold(self):
        w = self.w
        a = w.add_infantry('Blue', *self.spot)
        a.order = 'Hold'
        east = w.add_infantry('Red', self.spot[0]+2, self.spot[1])
        west = w.add_infantry('Red', self.spot[0]-2, self.spot[1])
        front = w.holding_value(a, [east])
        turned = w.holding_value(a, [east, west])
        self.assertLess(turned, front)
        # The full penalty at a hundred and eighty degrees of spread.
        self.assertAlmostEqual(turned, front/(1+w.FLANK), delta=front*.12)

    def test_a_column_caught_on_the_march_defends_worse(self):
        w = self.w
        a = w.add_infantry('Blue', *self.spot)
        b = w.add_infantry('Red', self.spot[0]+1, self.spot[1])
        a.order = 'Hold'
        dug_in = w.holding_value(a, [b])
        a.order = 'March'
        a.destination = [a.x+20, a.y]
        caught = w.holding_value(a, [b])
        self.assertAlmostEqual(caught, dug_in*w.CAUGHT, places=4)


class BreakingTests(unittest.TestCase):
    def setUp(self):
        self.w = quiet()
        self.spot = open_ground(self.w, home_island(self.w))

    def test_a_beaten_regiment_gives_way_rather_than_dying_where_it_stands(self):
        w = self.w
        a = w.add_infantry('Blue', *self.spot)
        reds = [w.add_infantry('Red', self.spot[0]+1, self.spot[1])
                for _ in range(3)]
        for u in [a]+reds:
            u.order = 'Hold'
        fight(w, [a], reds)
        self.assertTrue(a.alive, 'she was annihilated instead of breaking')
        self.assertEqual(a.order, 'Retreat')
        self.assertLess(a.strength, a.max_strength*w.BREAKING+1)

    def test_a_broken_regiment_actually_falls_back(self):
        w = self.w
        a = w.add_infantry('Blue', *self.spot)
        reds = [w.add_infantry('Red', self.spot[0]+1, self.spot[1])
                for _ in range(3)]
        for u in [a]+reds:
            u.order = 'Hold'
        fight(w, [a], reds)
        start = [a.x, a.y]
        for _ in range(4*60*3):
            w.tick(.25)
            if not a.alive:
                break
        if a.alive:
            self.assertGreater(math.dist([a.x, a.y], start), 3.0,
                               'she broke but never went anywhere')

    def test_a_regiment_ground_to_nothing_is_destroyed(self):
        w = self.w
        a = w.add_infantry('Blue', *self.spot)
        w.hurt_division(a, a.strength-4.0)
        reds = [w.add_infantry('Red', self.spot[0]+1, self.spot[1])
                for _ in range(2)]
        for u in [a]+reds:
            u.order = 'Hold'
        ident = a.id
        for _ in range(4*60):
            w.tick(.25)
            if not any(u.id == ident for u in w.infantry):
                break
        self.assertFalse(any(u.id == ident for u in w.infantry))
        self.assertTrue(any(l['id'] == ident and l['category'] == 'Troops'
                            for l in w.losses))

    def test_breaking_is_reported(self):
        w = self.w
        a = w.add_infantry('Blue', *self.spot)
        reds = [w.add_infantry('Red', self.spot[0]+1, self.spot[1])
                for _ in range(3)]
        for u in [a]+reds:
            u.order = 'Hold'
        fight(w, [a], reds)
        broken = [e for e in w.chronicle.events if e[1] == 'regiment_broken']
        self.assertTrue(broken)


class SiegeInteractionTests(unittest.TestCase):
    def test_a_garrisoning_regiment_contests_a_siege(self):
        """Troops holding a town fight the ones coming to take it."""
        w = quiet()
        target = next(i for i in w.islands if i.side not in ('Blue', 'Red')
                      and i.naval and not i.landlocked)
        target.battery = 0
        defender = w.add_infantry('Red', target.x, target.y)
        attacker = w.add_infantry('Blue', target.x, target.y)
        defender.order = 'Hold'
        attacker.order, attacker.target = 'Besiege', target.id
        for _ in range(4*60*8):
            w.tick(.25)
            if not (attacker.alive and defender.alive):
                break
            if 'Retreat' in (attacker.order, defender.order):
                break
        self.assertLess(defender.strength, defender.max_strength,
                        'the defenders took no part')
        self.assertLess(attacker.strength, attacker.max_strength)


if __name__ == '__main__':
    unittest.main()
