import copy
import json
import math
import tempfile
import unittest
from pathlib import Path

from chronicle import Chronicle
from operations import Campaign, Formation
from simulation import World, Ship, Island, Division, CATALOG


class RecoveryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.template = World(77, 11, 6)

    def setUp(self):
        self.w = copy.deepcopy(self.template)
        self.w.ai_timer = self.w.ai_purchase_at = 1e9

    def battle(self):
        w = self.w
        red = Ship(10001, 'Test Red', 'CA', 'Red', 'Test', 850, 180, 115,
                   heading=math.pi / 2)
        blue = Ship(10002, 'Test Blue', 'CA', 'Blue', 'Test', 858, 180, 115,
                    heading=math.pi / 2)
        w.ships = [red, blue]
        w.formations = []
        w.campaigns = []
        w._entity_count = -1
        w.detect()
        return red, blue

    def test_bombardment_answers_an_immediate_surface_threat(self):
        red, blue = self.battle()
        shore = Island(10003, 'Target', 860, 180, 'Neutral', ax=860, ay=180)
        self.w.islands.append(shore)
        red.order, red.target = 'Engage', shore.id
        self.w.ship_combat(red)
        self.assertEqual(red.firing, blue.id)
        self.assertEqual(self.w.chronicle.dossiers[red.id]['shots_fired'], 1)

    def test_unreachable_preferred_target_does_not_suppress_fire(self):
        red, blue = self.battle()
        far = Ship(10003, 'Cripple', 'CA', 'Blue', '', 865, 180, 30)
        self.w.ships.append(far)
        red.target = far.id
        self.w.detect()
        self.w.ship_combat(red)
        self.assertEqual(red.firing, blue.id)

    def test_explicit_station_is_not_replaced_by_enemy_position(self):
        red, blue = self.battle()
        red.weapons = blue.weapons = 'Hold fire'
        self.w.order_ships([red.id], 'Engage', [850, 190], blue.id, manual=False)
        self.w.tick(.25)
        self.assertAlmostEqual(red.x, 850, places=5)
        self.assertGreater(red.y, 180)

    def test_station_arrival_releases_navigation_for_combat_motion(self):
        red, blue = self.battle()
        red.weapons = blue.weapons = 'Hold fire'
        self.w.order_ships([red.id], 'Engage', [850, 180], blue.id, manual=False)
        self.w.tick(.25)
        self.assertIsNone(red.destination)
        self.assertFalse(red.route)
        self.assertEqual(red.station, [850, 180])

    def test_distant_cargo_cannot_hide_local_battle(self):
        red, blue = self.battle()
        red.kind, red.hp = 'DD', 55
        blue.kind, blue.hp = 'BB', 210
        other = Ship(10003, 'Screen', 'DD', 'Red', '', 850, 182, 55)
        cargo = Ship(10004, 'Distant cargo', 'AK', 'Red', '', 600, 400, 80)
        self.w.ships += [other, cargo]
        f = Formation(11000, 'Screen', 'Red', 'Task force', members=[red.id, other.id, cargo.id])
        self.w.formations = [f]
        self.w.detect()
        self.assertLess(math.dist(self.w.tactical_position(f), [red.x, red.y]), 3)
        self.assertIsNotNone(self.w.heavier_force_near(f))

    def test_withdrawal_has_a_commitment_period(self):
        red, blue = self.battle()
        red.kind, red.hp = 'DD', 55
        blue.kind, blue.hp = 'BB', 210
        f = Formation(11000, 'Screen', 'Red', 'Task force', members=[red.id])
        self.w.formations = [f]
        self.w.detect()
        self.assertTrue(self.w.break_off(f, [red]))
        point = list(f.withdraw_point)
        self.w.contacts['Red'].clear()
        self.w.time += 10
        self.assertTrue(self.w.break_off(f, [red]))
        self.assertEqual(f.withdraw_point, point)
        self.assertEqual(red.order, 'Move')

    def test_rebuild_reclaims_existing_offensive_assignment(self):
        red, blue = self.battle()
        f = Formation(11000, 'Remnant', 'Red', 'Task force', members=[red.id], campaign=12000)
        seize = Campaign(12000, 'Red', 'Seize', 'Old', forces=[f.id], priority=2.4)
        rebuild = Campaign(12001, 'Red', 'Rebuild', 'Recover', priority=3)
        self.w.formations = [f]
        self.w.campaigns = [seize, rebuild]
        self.w.allocate('Red')
        self.assertEqual(f.campaign, rebuild.id)
        self.assertEqual(rebuild.forces, [f.id])
        self.assertEqual(seize.state, 'Abandoned')

    def test_transport_cannot_bypass_escort_checks(self):
        red, blue = self.battle()
        red.kind = 'AK'
        f = Formation(11000, 'Cargo remnants', 'Red', 'Task force', members=[red.id])
        ap = Ship(10003, 'New AP', 'AP', 'Red', '', 851, 180, 85)
        self.w.ships.append(ap)
        # A transport carries regiments now, not a quantity of marines.
        for n in range(2):
            label = f'{n+1} Regiment'
            self.w.infantry.append(
                Division(10110+n, label, 'Infantry', 'Red', ap.x, ap.y,
                         regiments=[{'name': label, 'men': 1000., 'max': 1000.}],
                         aboard=ap.id))
            ap.hold.append(10110+n)
        self.w._entity_count = -1
        self.w.formations = [f]
        self.w.ai_organise('Red')
        reserve = self.w.formation_for(ap.id)
        self.assertIsNot(reserve, f)
        self.assertEqual(reserve.mission, 'Assemble')
        # She may be *told off* to a landing — a loaded transport is
        # most of what a landing is made of, and the screen comes from
        # another squadron, because the sector's forces are organised
        # by class. What she may not do is go in alone, and that is
        # checked where it belongs: at the beach, and at the moment
        # the operation asks leave to sail.
        self.assertFalse(self.w.landing_ready(reserve))
        seize = Campaign(12002, 'Red', 'Seize', 'Test', forces=[reserve.id],
                         priority=2.8)
        self.assertFalse(self.w.operation_ready(seize, [reserve]),
                         'an unescorted transport was cleared to sail')

    def test_strategic_memory_outlives_position_contact(self):
        red, blue = self.battle()
        self.assertIn(blue.id, self.w.enemy_memory['Red'])
        blue.x, blue.y = 2000, 2000
        self.w.time += 1000
        self.w.detect()
        self.assertNotIn(blue.id, self.w.contacts['Red'])
        self.assertIn(blue.id, self.w.enemy_memory['Red'])

    def test_observed_sinking_removes_strategic_memory(self):
        red, blue = self.battle()
        blue.hp = 0
        self.w.detect()
        self.assertNotIn(blue.id, self.w.enemy_memory['Red'])

    def fund(self, side):
        self.w.money[side] = 100000
        self.w.stock[side] = {k: 100000 for k in self.w.stock[side]}
        self.w.build_queue = []

    def test_fleet_base_has_two_ship_slots_and_separate_facilities(self):
        self.fund('Blue')
        base = self.w.home_port('Blue')
        base.port = 5
        for item in ('DD', 'DD', 'Coastal battery', 'DD'):
            self.assertTrue(self.w.purchase('Blue', base.id, item)[0])
        a, b, facility, waiting = self.w.build_queue
        self.assertEqual({a['lane'], b['lane'], facility['lane']}, {0, 1, -1})
        self.assertTrue(all(q['start'] == self.w.time for q in (a, b, facility)))
        self.assertEqual(waiting['start'], a['finish'])
        self.w.cancel_build(a['id'], 'Blue')
        self.assertEqual(waiting['start'], self.w.time)

    def test_one_yard_rule_and_one_building_rate_for_everybody(self):
        """The auxiliary yard and the quick yard were both the handicap.

        The opponent could lay a hull down at a level-2 harbour nobody
        else could build at, and turned it round in .7 of the time. A
        slipway big enough for a warship is PORT_MIN_BUILD now, for all
        thirteen, and every yard works at one rate; what a country
        opens with instead is a capital that is never below that level.
        """
        from simulation import PORT_MIN_BUILD
        self.fund('Red')
        base = next(i for i in self.w.islands
                    if i.side == 'Red' and i.home_rank == 1)
        base.port = PORT_MIN_BUILD-1
        self.assertFalse(self.w.purchase('Red', base.id, 'DD')[0])
        base.port = PORT_MIN_BUILD
        self.assertTrue(self.w.purchase('Red', base.id, 'DD')[0])
        q = self.w.build_queue[-1]
        self.assertAlmostEqual(q['finish'] - q['start'], CATALOG['DD'][1])
        # And a realm's seat of government can always lay one down.
        for key, power in self.w.powers.items():
            seat = self.w.entity(power.capital)
            if seat is None or seat.landlocked:
                continue
            with self.subTest(key):
                self.assertTrue(self.w.can_build_at(key, seat))

    def test_procurement_does_not_build_unescorted_transport(self):
        self.fund('Red')
        self.w.ships = [s for s in self.w.ships if s.side == 'Blue']
        self.w.ai_purchase()
        self.assertTrue(self.w.build_queue)
        # Red's own yards, not the sector's: twelve other realms order
        # from the same queue and a transport is the right thing for a
        # navy that still has a screen to put round it.
        self.assertNotIn('AP', [q['item'] for q in self.w.build_queue
                                if q['side'] == 'Red'])

    def test_commercial_arrival_does_not_create_local_supplies(self):
        base = self.w.home_port('Blue')
        ship = Ship(10001, 'Trade', 'AK', 'Blue', '', *base.anchor, 80,
                    convoy=True, convoy_destination=base.id, trade_value=62, cargo=0)
        supplies, money = base.supplies, self.w.money['Blue']
        self.w.resolve_convoy(ship, True)
        self.assertEqual(base.supplies, supplies)
        # The cargo pays in credits and in nothing else, and it pays what
        # it is worth: there is no longer a per-side share taken off it.
        self.assertAlmostEqual(self.w.money['Blue'], money + 62)

    def test_coastal_shipping_conserves_supply(self):
        before = sum(i.supplies for i in self.w.islands)
        self.w.time = max(self.w.convoy_at.values())
        self.w.tick_convoys()
        cargo = sum(s.cargo for s in self.w.ships if s.convoy)
        self.assertGreater(cargo, 0)
        self.assertAlmostEqual(before, sum(i.supplies for i in self.w.islands) + cargo)

    def test_export_rotation_does_not_depend_on_global_clock(self):
        base = next(i for i in self.w.islands if i.side == 'Blue' and not i.main and i.level)
        for i in self.w.islands:
            i.resource = ''
        base.resource = 'Coffee'
        base.exports = [{'resource': 'Coffee'}, {'resource': 'Oil'}]
        cargoes = []
        self.w.sail_convoy = lambda *args, **kwargs: cargoes.append(kwargs) or True
        for _ in range(2):
            base.trade_at = 0
            self.w.tick_trade()
        self.assertEqual(cargoes[0]['goods'], 'Coffee')
        self.assertEqual(cargoes[1]['material'], 'Oil')

    def test_four_oil_outlets_and_an_even_opening_establishment(self):
        oil = [i for i in self.w.islands if any(e['resource'] == 'Oil' for e in i.exports)]
        self.assertGreaterEqual(len(oil), 4)
        self.assertGreaterEqual(sum(i.side not in ('Blue', 'Red') for i in oil), 2)
        # Thirty-seven warships against Blue's twenty-four was the
        # Veteran reserve, and twelve apiece was the fixed
        # establishment that replaced it. Neither survives: a realm now
        # rolls its opening order of battle inside the band its ground
        # puts it in, so Blue and Red are dealt from the same deck as
        # everybody else but not dealt the same hand. What can still be
        # asserted is that the roll stays inside its own band and that
        # nobody opens with nothing.
        war = ('BB', 'CA', 'CL', 'DD')
        counts = {side: sum(s.side == side and s.kind in war
                            for s in self.w.ships)
                  for side in self.w.powers}
        for side, n in counts.items():
            band = self.w.naval_band(side)
            lo = sum(pair[0] for pair in band.values())
            hi = sum(pair[1] for pair in band.values())
            with self.subTest(side):
                self.assertGreaterEqual(n, lo)
                self.assertLessEqual(n, hi)
        self.assertEqual(self.w.naval_band('Red'), self.w.naval_band('Blue'),
                         'the two belligerents hold the same ground and '
                         'should be weighed alike')
        self.assertTrue(all(n > 0 for n in counts.values()),
                        f'some country opens with no warship at all: {counts}')

    def test_charter_is_not_prewar_establishment(self):
        ship = self.w.add_ship('Charter', 'AK', 'Blue', 'Civilian convoy', 850, 180)
        event = self.w.chronicle.events[-1]
        self.assertFalse(event[2]['starting'])
        self.assertTrue(self.w.chronicle.dossiers[ship.id]['civilian'])

    def test_stationary_samples_do_not_recount_movement(self):
        red, blue = self.battle()
        self.w.ships = [red]
        c = Chronicle()
        self.w.time = 0
        c.sample(self.w)
        red.x += 1
        for t in (12, 24, 36):
            self.w.time = t
            c.sample(self.w)
        self.assertEqual(c.dossiers[red.id]['distance'], 1)
        self.assertEqual(c.dossiers[red.id]['minutes_underway'], 12)
        restored = Chronicle.from_data(json.loads(json.dumps(c.data())))
        self.w.time = 48
        restored.sample(self.w)
        self.assertEqual(restored.dossiers[red.id]['distance'], 1)

    def test_legacy_queue_migration_is_not_applied_twice(self):
        self.fund('Red')
        base = self.w.home_port('Red')
        self.w.purchase('Red', base.id, 'DD')
        q = self.w.build_queue[0]
        q['finish'] = q['start'] + CATALOG['DD'][1]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'test.json'
            self.w.save(path)
            data = json.loads(path.read_text())
            data['version'] = 6
            path.write_text(json.dumps(data))
            loaded = World.load(path)
            first = loaded.build_queue[0]['finish']
            self.assertAlmostEqual(first - loaded.time, CATALOG['DD'][1] * .7)
            loaded.save(path)
            again = World.load(path)
            self.assertEqual(first, again.build_queue[0]['finish'])


if __name__ == '__main__':
    unittest.main()
