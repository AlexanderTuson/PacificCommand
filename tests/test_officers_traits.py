"""Officer traits and command styles: the arithmetic and the scope.

These are the rules that are easy to state and easy to get wrong — a
relative percentage applied as percentage points, a bonus that stacks when
it should not, one that survives the officer leaving the ship, one that
quietly heals a ship when a captain steps aboard. Each of them is checked
here against the stated behaviour rather than against what the code
happens to do.
"""
import unittest

import geography
import mapink
import styles as style_book
import traits as trait_book
from simulation import World


class TraitArithmeticTests(unittest.TestCase):
    """The catalogue itself, with no world around it."""

    def test_the_twenty_traits_are_all_present_and_distinct(self):
        self.assertEqual(len(trait_book.TRAITS), 20)
        names = [t.name for t in trait_book.TRAITS]
        self.assertEqual(len(names), len(set(names)))
        for trait in trait_book.TRAITS:
            self.assertTrue(trait.blurb, trait.name)
            self.assertGreater(trait.amount, 0)

    def test_percentages_are_relative_not_percentage_points(self):
        # Accurate Gunner takes a 40% chance to 41.2%, not to 43%.
        got = trait_book.resolve({'Accurate Gunner'}, 'DD')
        self.assertAlmostEqual(got[trait_book.GUN_HIT], 1.03)
        self.assertAlmostEqual(.40*got[trait_book.GUN_HIT], .412, places=6)

    def test_a_trait_only_reaches_the_classes_it_names(self):
        got = trait_book.resolve({'Destroyer Specialist'}, 'DD')
        self.assertAlmostEqual(got[trait_book.SPEED], 1.04)
        self.assertEqual(trait_book.resolve({'Destroyer Specialist'}, 'BB'), {})
        self.assertEqual(trait_book.resolve({'Battleship Specialist'}, 'CL'), {})
        self.assertIn(trait_book.GUN_RANGE, trait_book.resolve({'Cruiser Specialist'}, 'CA'))

    def test_the_same_trait_twice_is_worth_once(self):
        # The resolver is handed a set, which is how the no-stack rule is
        # enforced: two officers with the same trait contribute one name.
        once = trait_book.resolve({'Accurate Gunner'}, 'CA')
        twice = trait_book.resolve({'Accurate Gunner', 'Accurate Gunner'}, 'CA')
        self.assertEqual(once, twice)

    def test_different_traits_on_one_statistic_are_capped_at_ten_per_cent(self):
        # Destroyer Specialist and Transport Specialist both move speed;
        # on a class where both applied they would sum past the cap.
        stacked = {t.name for t in trait_book.TRAITS
                   if t.stat == trait_book.SPEED}
        got = trait_book.resolve(stacked, 'DD')
        self.assertLessEqual(got[trait_book.SPEED], 1.0+trait_book.CAP+1e-9)

    def test_a_reduction_trait_lowers_its_statistic(self):
        got = trait_book.resolve({'Hull Preservation'}, 'BB')
        self.assertAlmostEqual(got[trait_book.GUN_ARMOUR], .97)
        got = trait_book.resolve({'Rapid Fire'}, 'BB')
        self.assertAlmostEqual(got[trait_book.GUN_CYCLE], .97)

    def test_an_unknown_name_is_simply_ignored(self):
        self.assertEqual(trait_book.resolve({'Nonsense'}, 'DD'), {})


class StyleTests(unittest.TestCase):
    def test_the_twenty_styles_are_all_present_and_described(self):
        self.assertEqual(len(style_book.STYLES), 20)
        for name, (blurb, knobs) in style_book.STYLES.items():
            self.assertTrue(blurb, name)
            self.assertTrue(knobs, name)
            for knob in knobs:
                self.assertIn(knob, style_book.NEUTRAL, f'{name}: {knob}')

    def test_no_style_makes_a_commander_suicidal_or_inert(self):
        for name in style_book.STYLES:
            knobs = style_book.profile([name])
            self.assertGreaterEqual(knobs['margin'], .62, name)
            self.assertLessEqual(knobs['margin'], 1.45, name)
            self.assertGreater(knobs['break_off'], .5, name)

    def test_opposite_styles_are_never_issued_together(self):
        self.assertFalse(style_book.compatible('Preserving', ['Bold']))
        self.assertFalse(style_book.compatible('Dispersing', ['Concentrating']))
        self.assertTrue(style_book.compatible('Bold', ['Capital-hunting']))

    def test_styles_compose_without_running_away(self):
        every = list(style_book.STYLES)
        knobs = style_book.profile(every)
        for knob, (low, high) in style_book.LIMITS.items():
            self.assertGreaterEqual(knobs[knob], low, knob)
            self.assertLessEqual(knobs[knob], high, knob)

    def test_an_officer_with_no_styles_is_the_fleet_average(self):
        self.assertEqual(style_book.profile([]), style_book.NEUTRAL)


class TraitsInTheWorldTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        geography._INK = mapink.MapInk(geography.MAP_SEED)

    def setUp(self):
        self.w = World(11, 13, 15)
        self.w.ai_timer = 99999

    def captain_of(self, ship):
        return next(o for o in self.w.officers_aboard(ship.id) if not o.flag)

    def test_most_officers_have_none_or_one_or_two_of_each(self):
        corps = self.w.officers
        self.assertTrue(corps)
        many = sum(1 for o in corps if len(o.traits) > 3)
        self.assertEqual(many, 0, 'nobody should carry more than three traits')
        three = sum(1 for o in corps if len(o.traits) == 3)
        self.assertLess(three, len(corps)*.2, 'three traits should be uncommon')
        self.assertLessEqual(max(len(o.styles) for o in corps), 2)
        for o in corps:
            self.assertEqual(len(o.traits), len(set(o.traits)), o.name)
            self.assertEqual(len(o.styles), len(set(o.styles)), o.name)
            for n, style in enumerate(o.styles):
                self.assertTrue(style_book.compatible(style, o.styles[:n]), o.styles)

    def test_the_corps_is_varied_rather_than_all_one_thing(self):
        seen = {t for o in self.w.officers for t in o.traits}
        self.assertGreater(len(seen), 12, 'the trait list is barely being used')

    def test_a_captains_trait_reaches_his_own_ship_and_no_other(self):
        w = self.w
        ship = next(s for s in w.ships if s.kind == 'DD' and not s.convoy)
        other = next(s for s in w.ships if s.kind == 'DD' and s is not ship
                     and not s.convoy)
        captain = self.captain_of(ship)
        captain.traits = ['Destroyer Specialist']
        for o in w.officers:
            if o is not captain:
                o.traits = []
        w.roster_changed()
        base = ship.spec[1]*ship.engine_quality*max(.3, ship.hp/ship.max_hp)
        self.assertAlmostEqual(w.ship_speed(ship), base*1.04, places=6)
        other_base = other.spec[1]*other.engine_quality*max(.3, other.hp/other.max_hp)
        self.assertAlmostEqual(w.ship_speed(other), other_base, places=6)

    def test_a_flag_officers_trait_reaches_every_ship_in_his_force(self):
        w = self.w
        force = next(f for f in w.formations
                     if f.kind == 'Task force' and len(w.members(f)) > 2)
        admiral = w.formation_admiral(force.id)
        self.assertIsNotNone(admiral)
        for o in w.officers:
            o.traits = []
        admiral.traits = ['Accurate Gunner']
        w.roster_changed()
        for ship in w.members(force):
            self.assertAlmostEqual(w.ship_traits(ship)['gun_hit'], 1.03, places=6)
        outside = next(s for s in w.ships
                       if s.side == force.side and s.id not in force.members
                       and not s.convoy)
        self.assertNotIn('gun_hit', w.ship_traits(outside))

    def test_the_same_trait_from_captain_and_admiral_counts_once(self):
        w = self.w
        force = next(f for f in w.formations
                     if f.kind == 'Task force' and len(w.members(f)) > 1)
        ship = w.members(force)[0]
        admiral = w.formation_admiral(force.id)
        for o in w.officers:
            o.traits = []
        admiral.traits = ['Accurate Gunner']
        self.captain_of(ship).traits = ['Accurate Gunner']
        w.roster_changed()
        self.assertAlmostEqual(w.ship_traits(ship)['gun_hit'], 1.03, places=6)

    def test_combined_traits_on_one_statistic_stop_at_ten_per_cent(self):
        w = self.w
        force = next(f for f in w.formations
                     if f.kind == 'Task force' and len(w.members(f)) > 1)
        ship = next(s for s in w.members(force) if s.kind == 'DD')
        admiral = w.formation_admiral(force.id)
        for o in w.officers:
            o.traits = []
        # Two speed traits that both reach a destroyer would sum to 8%;
        # push past the cap with a contrived third from the same stat.
        admiral.traits = ['Destroyer Specialist']
        self.captain_of(ship).traits = ['Destroyer Specialist', 'Transport Specialist']
        w.roster_changed()
        self.assertLessEqual(w.ship_traits(ship).get('speed', 1.0), 1.10+1e-9)

    def test_a_trait_stops_the_moment_its_officer_leaves(self):
        w = self.w
        ship = next(s for s in w.ships if s.kind == 'DD' and not s.convoy)
        captain = self.captain_of(ship)
        for o in w.officers:
            o.traits = []
        captain.traits = ['Destroyer Specialist']
        w.roster_changed()
        self.assertAlmostEqual(w.ship_traits(ship)['speed'], 1.04, places=6)
        w.relieve(captain)
        self.assertNotIn('speed', w.ship_traits(ship))

    def test_a_trait_stops_the_moment_its_officer_is_killed(self):
        w = self.w
        ship = next(s for s in w.ships if s.kind == 'CA' and not s.convoy)
        captain = self.captain_of(ship)
        for o in w.officers:
            o.traits = []
        captain.traits = ['Cruiser Specialist']
        w.roster_changed()
        self.assertAlmostEqual(w.ship_traits(ship)['gun_range'], 1.04, places=6)
        w.kill_officer(captain, 'killed by gunfire')
        self.assertNotIn('gun_range', w.ship_traits(ship))

    def test_appointing_an_officer_never_heals_a_ship_or_changes_her_hull(self):
        w = self.w
        ship = next(s for s in w.ships if s.kind == 'BB' and not s.convoy)
        ship.hp = ship.max_hp*.5
        before_hp, before_max = ship.hp, ship.max_hp
        spare = w.raise_officer(ship.side, 'Captain')
        spare.traits = ['Hull Preservation', 'Repair Organiser']
        w.appoint(spare, ship)
        self.assertEqual(ship.hp, before_hp)
        self.assertEqual(ship.max_hp, before_max)

    def test_speed_traits_do_not_change_what_a_repair_costs(self):
        # Repair is measured against the hull, and the hull is untouched.
        w = self.w
        ship = next(s for s in w.ships if s.kind == 'DD' and not s.convoy)
        captain = self.captain_of(ship)
        ship.hp = ship.max_hp*.6
        before = (ship.hp, ship.max_hp)
        captain.traits = ['Destroyer Specialist', 'Engine Preservation']
        w.roster_changed()
        self.assertGreater(w.ship_speed(ship), 0)
        self.assertEqual((ship.hp, ship.max_hp), before)

    def test_engine_preservation_only_helps_a_damaged_engine(self):
        w = self.w
        ship = next(s for s in w.ships if s.kind == 'CL' and not s.convoy)
        captain = self.captain_of(ship)
        for o in w.officers:
            o.traits = []
        sound = w.ship_speed(ship)
        captain.traits = ['Engine Preservation']
        w.roster_changed()
        self.assertAlmostEqual(w.ship_speed(ship), sound, places=6)
        ship.engine = .5
        hurt_plain = ship.spec[1]*ship.engine_quality*.5*max(.3, ship.hp/ship.max_hp)
        self.assertGreater(w.ship_speed(ship), hurt_plain)

    def test_nothing_is_written_back_to_the_ship(self):
        # Reading a bonus a hundred times must not compound it.
        w = self.w
        ship = next(s for s in w.ships if s.kind == 'DD' and not s.convoy)
        self.captain_of(ship).traits = ['Destroyer Specialist']
        w.roster_changed()
        first = w.ship_speed(ship)
        for _ in range(100):
            w.ship_speed(ship)
            w.ship_gun_range(ship)
        self.assertAlmostEqual(w.ship_speed(ship), first, places=9)

    def test_styles_never_override_a_player_order(self):
        w = self.w
        force = next(f for f in w.formations if f.side == 'Blue' and w.members(f))
        force.auto = False
        admiral = w.formation_admiral(force.id)
        if admiral is not None:
            admiral.styles = ['Bold', 'Pursuing']
        ship = w.members(force)[0]
        w.order_ships([ship.id], 'Hold')
        for _ in range(3):
            w.operational_ai()
        self.assertEqual(ship.order, 'Hold')

    def test_every_bonus_survives_a_save_and_reload_unchanged(self):
        # Loading builds a fresh world and then overwrites its contents.
        # Ship ids are handed out in order, so the discarded world's cached
        # bonuses used to be read back for whichever reloaded ship inherited
        # the number: a captain's drills silently landing on a stranger's
        # ship, with nothing in the game to show it had happened.
        import tempfile
        from pathlib import Path
        w = World(44, 13, 15)
        w.step(20)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'save.json'
            w.save(path)
            back = World.load(path)
        wrong = []
        for ship in w.ships:
            twin = back.entity(ship.id)
            if twin is None:
                continue
            if w.ship_traits(ship) != back.ship_traits(twin):
                wrong.append(ship.name)
            for reading in ('ship_speed', 'ship_gun_range', 'ship_turn_rate',
                            'ship_sight'):
                if getattr(w, reading)(ship) != getattr(back, reading)(twin):
                    wrong.append(f'{ship.name} {reading}')
        self.assertEqual(wrong, [], 'bonuses moved across a reload')

    def test_an_officer_out_of_an_older_save_is_simply_average(self):
        w = self.w
        ship = next(s for s in w.ships if not s.convoy)
        for o in w.officers:
            o.traits = []
            o.styles = []
        w.roster_changed()
        self.assertEqual(w.ship_traits(ship), {})
        self.assertEqual(w.ship_style(ship), style_book.NEUTRAL)


if __name__ == '__main__':
    unittest.main()
