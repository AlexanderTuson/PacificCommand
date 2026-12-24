"""How the sector's strategic materials are laid out, and what a home island works on its own."""
import os
os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'
import unittest
import geography
import landform as L
from simulation import World, MATERIAL_COST, HOME_OUTPUT, DAY
from operations import MATERIALS


class ResourceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        geography._LANDFORM = None
        cls.w = World(77, 13, 15)
        cls.land = geography._LANDFORM

    def outlets(self, resource, contested=None):
        """Harbours shipping a material; contested=True excludes home ground."""
        homes = {i.geo_id for i in self.w.islands if i.main}
        isle = {i.id: i for i in self.w.islands}
        found = set()
        for p in self.land.provinces:
            if p.get('resource') != resource or p.get('port') not in isle:
                continue
            at_home = isle[p['port']].geo_id in homes
            if contested is None or contested != at_home:
                found.add(p['port'])
        return found

    def test_iron_has_the_widest_spread_of_any_material_in_the_bill(self):
        bill = {m: sum(b.get(m, 0) for b in MATERIAL_COST.values()) for m in MATERIALS}
        self.assertEqual(max(bill, key=bill.get), 'Iron')
        iron = self.outlets('Iron', contested=True)
        self.assertGreaterEqual(len(iron), 7)
        self.assertGreaterEqual(len(iron), len(self.outlets('Oil', contested=True)))

    def test_every_material_a_yard_needs_has_several_separate_outlets(self):
        for resource in ('Iron', 'Oil', 'Coal', 'Rubber', 'Copper'):
            with self.subTest(resource):
                self.assertGreaterEqual(len(self.outlets(resource)),
                                        L.OUTLET_FLOOR)

    def test_no_material_is_all_on_one_island(self):
        geo = {i.id: i.geo_id for i in self.w.islands}
        for resource in ('Iron', 'Oil', 'Coal', 'Rubber', 'Copper'):
            islands = {geo[p] for p in self.outlets(resource) if p in geo}
            with self.subTest(resource):
                self.assertGreater(len(islands), 1)

    def test_both_sides_open_the_war_with_oil_of_their_own(self):
        for side in ('Blue', 'Red'):
            held = [i for i in self.w.islands if i.side == side]
            shipping = [i for i in held
                        if any(e['resource'] == 'Oil' for e in (i.exports or []))]
            with self.subTest(side):
                self.assertTrue(shipping, f'{side} has no domestic oil')
                # It still has to come home by sea, so it can still be cut.
                self.assertTrue(any(not i.main for i in shipping),
                                f"{side}'s oil is at the headquarters already")

    def test_neither_side_is_handed_iron_at_home(self):
        for side in ('Blue', 'Red'):
            held = [i for i in self.w.islands if i.side == side]
            with self.subTest(side):
                self.assertFalse([i for i in held if any(
                    e['resource'] == 'Iron' for e in (i.exports or []))])

    def test_every_deposit_sits_on_ground_that_could_hold_it(self):
        for p in self.land.provinces:
            resource = p.get('resource')
            wants = (L.DEPOSIT_FEATURE.get(resource) or (None, ()))[1]
            if not wants:
                continue
            with self.subTest(province=p['name'], resource=resource):
                self.assertIn(p['biome'], wants)

    def test_a_home_island_works_iron_faster_than_wheat(self):
        self.assertGreater(HOME_OUTPUT['Iron'], 2*HOME_OUTPUT['Wheat'])
        self.assertGreater(HOME_OUTPUT['Oil'], 2*HOME_OUTPUT['Wheat'])
        self.assertLess(sum(HOME_OUTPUT.values()), 10.0)

    def test_the_home_floor_cannot_pay_for_a_capital_ship(self):
        """Losing the sea should stop the yards building anything that matters."""
        w = self.w
        before = dict(w.stock['Blue'])
        # The world is shared by the class, so the lanes are put back.
        held = [(i, i.resource, i.exports) for i in w.islands]
        clocks = (w.ai_timer, w.ai_purchase_at, w.operation_timer)
        try:
            for i in w.islands:          # cut every lane: nothing arrives
                i.resource = ''
                i.exports = []
            w.ai_timer = w.ai_purchase_at = w.operation_timer = 1e9
            w.step(30*DAY)
        finally:
            for i, resource, exports in held:
                i.resource, i.exports = resource, exports
            w.ai_timer, w.ai_purchase_at, w.operation_timer = clocks
        made = {k: w.stock['Blue'][k]-before.get(k, 0) for k in before}
        weight = w.powers['Blue'].scale
        self.assertAlmostEqual(made['Iron'], 30*HOME_OUTPUT['Iron']*weight,
                               delta=1)
        self.assertLess(made['Iron'], MATERIAL_COST['BB']['Iron'])
        self.assertGreater(made['Iron'], MATERIAL_COST['DD']['Iron'])


if __name__ == '__main__':
    unittest.main()
