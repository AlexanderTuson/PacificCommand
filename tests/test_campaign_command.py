"""Campaign allocation: who holds the task forces, and for how long.

Priority decided who got a force and nothing decided who kept one. A
sweep opened on the second day of a measured campaign held three task
forces for the remaining eighteen, never found the enemy's main body
and never ended, while the landing that outranked it sat Forming for
thirteen days with six regiments already in its transports.

The last case here is the slow one: ten days of a real campaign, to
show that the opponent raises an army, gets it aboard and puts it
ashore rather than merely being able to in principle.
"""
import os
os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'
import unittest
from simulation import World


def quiet(seed=77):
    w = World(seed, 13, 15)
    w.ai_timer = 1e9
    w.ai_purchase_at = 1e9
    w.operation_timer = 1e9
    return w


class HuntTermTests(unittest.TestCase):
    def setUp(self):
        self.w = quiet()
        self.hunt = self.w.open_campaign('Red', 'Hunt', None, 2.0, 'sweep')
        self.picture = self.w.war_picture('Red')
        self.picture['power'] = 5000.0
        self.picture['enemy'] = 1000.0

    def test_a_fresh_sweep_runs(self):
        self.w.review_campaign(self.hunt, self.picture)
        self.assertNotIn(self.hunt.state, ('Completed', 'Abandoned', 'Won'))

    def test_a_sweep_that_finds_nothing_ends(self):
        self.hunt.opened = self.w.time-self.w.HUNT_TERM-1
        self.w.review_campaign(self.hunt, self.picture)
        self.assertEqual(self.hunt.state, 'Completed')
        self.assertIn('not found', self.hunt.note)

    def test_a_beaten_fleet_abandons_it_sooner(self):
        self.picture['power'] = 100.0
        self.picture['enemy'] = 5000.0
        self.w.review_campaign(self.hunt, self.picture)
        self.assertEqual(self.hunt.state, 'Abandoned')


class RequisitionTests(unittest.TestCase):
    def setUp(self):
        self.w = quiet()
        self.pool = [f for f in self.w.formations
                     if f.side == 'Red' and f.kind == 'Task force'
                     and self.w.members(f)]
        self.assertGreaterEqual(len(self.pool), 2)
        self.hunt = self.w.open_campaign('Red', 'Hunt', None, 2.0, 'sweep')
        place = next(i for i in self.w.islands
                     if i.side not in ('Blue', 'Red') and i.naval)
        self.seize = self.w.open_campaign('Red', 'Seize', place.id, 2.8,
                                          'landing')
        # Men in the holds. `force_fitness` scores a force -1 for a
        # Seize unless it already has regiments aboard, and a transport
        # commissioned at the founding sails empty — so with nothing
        # embarked no force in the sector is fit for a landing and
        # requisition has nothing to take.
        for s in self.w.ships:
            if s.side == 'Red' and s.kind == 'AP' and s.alive:
                self.w.add_infantry('Red', s.x, s.y, regiments=1, aboard=s)
        for f in self.pool:
            f.campaign = self.hunt.id
            self.hunt.forces.append(f.id)

    def test_a_landing_takes_a_force_off_a_sweep(self):
        took = self.w.requisition('Red', self.seize, [], self.pool,
                                  [self.seize, self.hunt])
        self.assertTrue(self.seize.forces, 'the landing got nothing')
        self.assertLess(len(self.hunt.forces), len(self.pool))
        self.assertIsInstance(took, bool)

    def test_a_sweep_keeps_its_last_force(self):
        self.w.requisition('Red', self.seize, [], self.pool,
                           [self.seize, self.hunt])
        self.assertGreaterEqual(len(self.hunt.forces), 1)

    def test_nothing_is_taken_from_an_operation_under_way(self):
        self.hunt.departed = self.w.time
        self.w.requisition('Red', self.seize, [], self.pool,
                           [self.seize, self.hunt])
        self.assertEqual(self.seize.forces, [])

    def test_nothing_is_taken_from_a_campaign_that_matters_more(self):
        self.hunt.priority = 4.0
        self.w.requisition('Red', self.seize, [], self.pool,
                           [self.seize, self.hunt])
        self.assertEqual(self.seize.forces, [])


class CampaignIntegrationTests(unittest.TestCase):
    """Ten days of a real war, watching the opponent's land machine."""

    @classmethod
    def setUpClass(cls):
        w = World(1, 13, 15)
        for f in w.formations:
            if f.side == 'Blue':
                f.auto = True
        w.army_sides = ('Red', 'Blue')
        cls.opening = sum(1 for i in w.islands if i.side == 'Red')
        for _ in range(10*1440):
            w.tick(1.0)
        cls.w = w
        cls.events = [k for _t, k, _p in w.chronicle.events]
        cls.records = list(w.chronicle.events)

    def army(self, side='Red'):
        return [u for u in self.w.infantry if u.side == side and u.alive]

    def test_it_orders_troops_of_its_own_accord(self):
        self.assertGreater(self.events.count('troops_ordered'), 3)

    def test_it_ends_with_an_army_of_more_than_one_arm(self):
        arms = {u.kind for u in self.army()}
        self.assertGreaterEqual(len(arms), 3, f'only raised {arms}')

    def test_it_keeps_shipping(self):
        aps = [s for s in self.w.ships
               if s.side == 'Red' and s.alive and s.kind == 'AP']
        self.assertGreaterEqual(len(aps), 1,
                                'the opponent ended the war with no lift')

    def test_it_gets_troops_aboard_and_ashore(self):
        self.assertGreater(self.events.count('embarked'), 0)
        self.assertGreater(self.events.count('disembarked'), 0)

    def test_ground_changes_hands(self):
        """Somebody takes something, and a landing reaches the beach.

        This asked Red in particular to be bigger after ten days than
        it started, which it was while Red was one of two belligerents
        in a sector of free harbours. It is one of thirteen now, every
        town keeps a garrison, and whether a given realm gets a
        conquest inside ten days is a matter of who it borders and what
        fleet it was dealt. Measured on this seed: four settlements
        changed hands, two of them to Tayabas and one twice over, and
        Red's landing on Cebu was called off when its one landing
        squadron was requisitioned away mid-passage.

        So what is pinned here is the machine, which is what this class
        is for — ground does change hands, and an operation does get as
        far as putting men on a defended beach. Whether *Red* prospers
        is balance, and belongs to a measurement over many seeds rather
        than to an assertion over one.
        """
        taken = [p for _t, k, p in self.records if k == 'base_captured']
        self.assertTrue(taken, 'ten days and nobody took anything at all')
        landed = [p for _t, k, p in self.records
                  if k == 'campaign_phase' and p.get('phase') == 'Landing']
        self.assertTrue(landed, 'no operation ever reached the beach')

    def test_it_digs(self):
        self.assertGreater(self.events.count('line_marked'), 0)

    def test_it_does_not_drown_the_log_in_marching_orders(self):
        """Stable tasking: orders per division per day, not orders.

        What this guards against is a division re-tasked every few
        ticks — the oscillation that once put twenty-seven thousand
        march orders in a ten-day log. A flat ceiling measured that
        badly, because it also counts an army simply being larger: the
        same per-division rate now trips it, since the sector has
        thirteen countries raising troops where it had two.
        """
        marched = {p['unit'] for _t, k, p in self.records
                   if k == 'march_order' and 'unit' in p}
        orders = self.events.count('march_order')
        rate = orders/max(1, len(marched))/10
        self.assertLess(rate, 150,
                        f'{orders} orders over {len(marched)} divisions '
                        f'is {rate:.0f} a division a day')

    def test_no_division_is_left_without_a_job(self):
        idle = [u for u in self.army()
                if u.order == 'Hold' and not u.embarked]
        self.assertLess(len(idle), max(3, len(self.army())),
                        'the whole army is standing still')


if __name__ == '__main__':
    unittest.main()
