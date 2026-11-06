"""The register of powers, and the one test for hostility.

Hostility used to be a bare `x.side != y.side` written out about seventy
times. The point of these is not that `at_war` returns the right boolean
— that is two lines of code — but that the *simulation* now asks it, and
asks nothing else. So most of what follows makes peace between the two
belligerents and then checks that the shooting actually stops: guns,
torpedoes, coastal batteries and the fighting ashore. A site that still
compares side strings will keep firing and will fail here.
"""
import os
os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'
import json
import tempfile
import unittest
from pathlib import Path
from simulation import World
from diplomacy import WAR, PEACE, TRADE, UNCLAIMED


def quiet(seed=77):
    w = World(seed, 13, 15)
    w.ai_timer = 1e9
    w.ai_purchase_at = 1e9
    w.operation_timer = 1e9
    return w


class RegisterTests(unittest.TestCase):
    def setUp(self):
        self.w = quiet()

    def test_the_sector_opens_with_the_belligerents_at_war(self):
        """How many powers there are is `test_powers`; this is the war."""
        self.assertIn('Blue', self.w.powers)
        self.assertIn('Red', self.w.powers)
        self.assertTrue(self.w.at_war('Blue', 'Red'))
        self.assertTrue(self.w.at_war('Red', 'Blue'))
        self.assertEqual(self.w.stance('Blue', 'Red'), WAR)

    def test_unclaimed_ground_is_at_war_with_nobody(self):
        # No ground on the board is unclaimed any more, but the string
        # still has to be inert: it is what a settlement nobody holds
        # would carry, and nothing can declare war on it.
        self.assertFalse(self.w.at_war('Blue', UNCLAIMED))
        self.assertFalse(self.w.at_war(UNCLAIMED, 'Red'))
        self.assertFalse(self.w.is_power(UNCLAIMED))
        self.assertFalse(self.w.at_war_at_all(UNCLAIMED))

    def test_a_power_is_never_at_war_with_itself(self):
        for side in self.w.powers:
            with self.subTest(side):
                self.assertFalse(self.w.at_war(side, side))
                self.assertTrue(self.w.friendly(side, side))
                self.assertTrue(self.w.trades_with(side, side))

    def test_the_pair_is_the_same_whichever_way_round_it_is_asked(self):
        self.assertEqual(self.w.pair('Red', 'Blue'), self.w.pair('Blue', 'Red'))
        self.assertIs(self.w.relation('Red', 'Blue'),
                      self.w.relation('Blue', 'Red'))

    def test_the_player_is_the_one_the_staff_does_not_drive(self):
        self.assertTrue(self.w.powers['Blue'].player)
        self.assertFalse(self.w.automatic('Blue'))
        self.assertTrue(self.w.automatic('Red'))
        # And his staff sits last, which is the order it has always run
        # in. Everybody else's is driven, so everybody else comes first.
        order = self.w.staff_order()
        self.assertEqual(order[-1], 'Blue')
        self.assertEqual(order[0], 'Red')
        self.assertTrue(all(self.w.automatic(s) for s in order[:-1]))

    def test_timers_are_staggered_rather_than_dealt_alike(self):
        """Thirteen clocks expiring together is a spike in one frame."""
        dealt = self.w.by_side(2200.0, 400.0)
        # The two belligerents keep the values they were given by hand
        # before the stagger existed, so nothing about them has moved.
        self.assertEqual(dealt['Blue'], 2200.0)
        self.assertEqual(dealt['Red'], 2600.0)
        self.assertEqual(len(set(self.w.by_side(0.0, 7.0).values())),
                         len(self.w.powers))

    def test_every_side_keyed_table_is_built_from_the_register(self):
        for name in ('money', 'stock', 'contacts', 'enemy_memory', 'visible',
                     'convoy_at', 'merchant_pool', 'merchant_yard',
                     'reconstitute_at', 'port_intel', 'logistics_at',
                     'staff_at', 'fleet_names'):
            with self.subTest(name):
                self.assertEqual(set(getattr(self.w, name)),
                                 set(self.w.powers), name)


class CommandTests(unittest.TestCase):
    """Who the player is, asked once instead of written down everywhere."""

    def setUp(self):
        self.w = quiet()

    def test_the_player_commands_one_power_and_the_world_knows_which(self):
        self.assertEqual(self.w.me, 'Blue')
        self.assertTrue(self.w.mine('Blue'))
        self.assertFalse(self.w.mine('Red'))
        self.assertEqual([k for k, p in self.w.powers.items() if p.player],
                         ['Blue'])

    def test_command_can_be_handed_to_any_power(self):
        self.w.set_commander('Malay')
        self.assertEqual(self.w.me, 'Malay')
        self.assertTrue(self.w.mine('Malay'))
        self.assertFalse(self.w.mine('Blue'))
        self.assertEqual([k for k, p in self.w.powers.items() if p.player],
                         ['Malay'])

    def test_handing_it_over_moves_what_the_staff_drives(self):
        """`automatic` and `staff_order` follow the flag, not the colour."""
        self.w.set_commander('Malay')
        self.assertTrue(self.w.automatic('Blue'))
        self.assertFalse(self.w.automatic('Malay'))
        self.assertEqual(self.w.staff_order()[-1], 'Malay')

    def test_an_unknown_power_cannot_be_given_command(self):
        with self.assertRaises(KeyError):
            self.w.set_commander('Atlantis')
        self.assertEqual(self.w.me, 'Blue')

    def test_who_commands_survives_a_save(self):
        self.w.set_commander('Kelabit')
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'save.json'
            self.w.save(path)
            back = World.load(path)
        self.assertEqual(back.me, 'Kelabit')
        self.assertTrue(back.automatic('Blue'))


class StanceTests(unittest.TestCase):
    def setUp(self):
        self.w = quiet()

    def test_peace_empties_the_enemy_cache(self):
        self.w.set_stance('Blue', 'Red', PEACE, 'test')
        self.assertFalse(self.w.at_war('Blue', 'Red'))
        self.assertEqual(self.w.enemies_of('Blue'), frozenset())
        self.assertFalse(self.w.at_war_at_all('Red'))

    def test_the_cache_comes_back_when_war_is_declared_again(self):
        self.w.set_stance('Blue', 'Red', PEACE, 'test')
        self.w.set_stance('Blue', 'Red', WAR, 'test')
        self.assertEqual(self.w.enemies_of('Blue'), frozenset({'Red'}))

    def test_a_trade_partner_is_friendly_and_not_an_enemy(self):
        self.w.set_stance('Blue', 'Red', TRADE, 'test')
        self.assertFalse(self.w.at_war('Blue', 'Red'))
        self.assertTrue(self.w.friendly('Blue', 'Red'))
        self.assertTrue(self.w.trades_with('Blue', 'Red'))

    def test_peace_is_not_friendship(self):
        """A power you are not shooting at is still not one you trade with."""
        self.w.set_stance('Blue', 'Red', PEACE, 'test')
        self.assertFalse(self.w.friendly('Blue', 'Red'))
        self.assertFalse(self.w.trades_with('Blue', 'Red'))

    def test_the_principal_foe_is_the_one_holding_most_ground(self):
        self.assertEqual(self.w.principal_foe('Blue'), 'Red')
        self.w.set_stance('Blue', 'Red', PEACE, 'test')
        self.assertIsNone(self.w.principal_foe('Blue'))

    def test_a_change_is_written_into_the_chronicle(self):
        self.w.set_stance('Blue', 'Red', PEACE, 'they have had enough')
        entry = next(p for _t, k, p in self.w.chronicle.events
                     if k == 'stance_changed' and p['stance'] == PEACE)
        self.assertEqual(entry['previous'], WAR)
        self.assertEqual(entry['reason'], 'they have had enough')


class CeasefireTests(unittest.TestCase):
    """Make peace, and every weapon in the game has to stop by itself."""

    def setUp(self):
        self.w = quiet()
        self.w.set_stance('Blue', 'Red', PEACE, 'test')

    def pair_of_ships(self):
        blue = next(s for s in self.w.ships
                    if s.side == 'Blue' and s.kind in ('BB', 'CA', 'CL'))
        red = next(s for s in self.w.ships
                   if s.side == 'Red' and s.kind in ('BB', 'CA', 'CL'))
        red.x, red.y = blue.x+2.0, blue.y
        for s in (blue, red):
            s.order = 'Engage'
            s.weapons = 'All weapons'
            s.cooldown = 0
            s.ammo = 200
            self.w.visible['Blue'].add(red.id)
            self.w.visible['Red'].add(blue.id)
        return blue, red

    def test_guns_do_not_open_on_a_power_we_are_at_peace_with(self):
        blue, red = self.pair_of_ships()
        before = (blue.hp, red.hp)
        for _ in range(12):
            self.w.ship_combat(blue, .25)
            self.w.ship_combat(red, .25)
        self.assertIsNone(blue.firing)
        self.assertIsNone(red.firing)
        self.assertEqual((blue.hp, red.hp), before)

    def test_and_they_open_at_once_when_war_is_declared(self):
        blue, red = self.pair_of_ships()
        self.w.set_stance('Blue', 'Red', WAR, 'test')
        for _ in range(12):
            self.w.ship_combat(blue, .25)
            self.w.ship_combat(red, .25)
        self.assertEqual(blue.firing, red.id,
                         'the ceasefire test proves nothing if war is quiet too')

    def test_a_coastal_battery_holds_its_fire(self):
        port = next(i for i in self.w.islands if i.side == 'Red' and i.battery > 0)
        ship = next(s for s in self.w.ships if s.side == 'Blue' and s.kind == 'CL')
        ship.x, ship.y = port.anchor
        port.cooldown = 0
        before = ship.hp
        for _ in range(8):
            self.w.step(.25)
        self.assertEqual(ship.hp, before)

    def test_a_torpedo_in_the_water_runs_past(self):
        from simulation import Torpedo
        mark = next(s for s in self.w.ships if s.side == 'Red' and s.alive)
        fish = Torpedo(side='Blue', owner='test',
                       x=mark.x-.3, y=mark.y, dx=1.0, dy=0.0,
                       remaining=6.0, pace=1.0)
        self.w.torpedoes.append(fish)
        before = mark.hp
        for _ in range(6):
            self.w.update_torpedoes(.25)
        self.assertEqual(mark.hp, before)

    def test_regiments_in_contact_do_not_fight(self):
        home = next(i for i in self.w.islands if i.side == 'Blue' and i.main)
        spot = self.w.dry_ground([home.x, home.y])
        self.assertIsNotNone(spot)
        ours = self.w.add_infantry('Blue', spot[0], spot[1])
        theirs = self.w.add_infantry('Red', spot[0], spot[1])
        before = (ours.strength, theirs.strength)
        for _ in range(20):
            self.w.field_combat(1.0)
        self.assertEqual((ours.strength, theirs.strength), before)
        # The same two at war settle it, so the fixture is a real contact.
        self.w.set_stance('Blue', 'Red', WAR, 'test')
        self.w.field_combat(1.0)
        self.assertLess(ours.strength+theirs.strength, sum(before))


class PersistenceTests(unittest.TestCase):
    def test_the_register_survives_a_save(self):
        w = quiet()
        w.set_stance('Blue', 'Red', TRADE, 'test')
        w.relation('Blue', 'Red').opinion = 42.0
        roll = list(w.powers)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'save.json'
            w.save(path)
            self.assertEqual(json.loads(path.read_text(encoding='utf8'))['version'], 10)
            back = World.load(path)
        self.assertEqual(list(back.powers), roll)
        self.assertEqual(back.stance('Blue', 'Red'), TRADE)
        self.assertEqual(back.relation('Blue', 'Red').opinion, 42.0)
        self.assertFalse(back.at_war('Blue', 'Red'))

    def test_a_version_9_save_founds_the_belligerents_afresh(self):
        """It was written before powers existed. It resumes at war."""
        w = quiet()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'old.json'
            w.save(path)
            data = json.loads(path.read_text(encoding='utf8'))
            data['version'] = 9
            data.pop('diplomacy')
            path.write_text(json.dumps(data), encoding='utf8')
            back = World.load(path)
        self.assertEqual(list(back.powers), ['Blue', 'Red'])
        self.assertTrue(back.at_war('Blue', 'Red'))
        self.assertEqual(back.powers['Blue'].palette, w.nations['Blue'])

    def test_a_power_carries_its_palette_and_its_colour(self):
        w = quiet()
        self.assertEqual(w.powers['Red'].palette, w.nations['Red'])
        self.assertEqual(len(w.powers['Blue'].colour), 3)
        self.assertNotEqual(w.powers['Blue'].colour, w.powers['Red'].colour)


if __name__ == '__main__':
    unittest.main()
