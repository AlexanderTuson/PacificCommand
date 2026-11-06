"""How the sector's strategic materials are laid out, and what a home island
works on its own.

The sector is the same in every campaign, so these are assertions about one
fixed map rather than about a distribution. What they protect is the shape of
it: that the material in every hull's bill is the one with the most outlets,
that neither side opens the war without a domestic source of oil, and that no
deposit sits on ground that could not hold it.
"""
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
        # The landform is shared process-wide and carries the deposits, so a
        # world built by an earlier module would answer for this one.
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
        # Iron is 460 of the 1,017 tons in one of each hull — half again what
        # oil is — so it should be the material with the most places to get
        # it, not the fewest. It used to have five outlets against oil's six.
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
        # A material a single landing could take the whole of is a material
        # the war is decided by, not fought over.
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
        # Iron is the thing both sides have to take from somebody. Both home
        # islands are jungle and marsh throughout, so a range on either would
        # also be a lie about the ground.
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
        # The old floor was a flat 3.17 tons a day of everything alike: as
        # much wheat, which goes into nothing, as iron, which goes into
        # everything. It is now weighted the way the bills are.
        self.assertGreater(HOME_OUTPUT['Iron'], 2*HOME_OUTPUT['Wheat'])
        self.assertGreater(HOME_OUTPUT['Oil'], 2*HOME_OUTPUT['Wheat'])
        self.assertLess(sum(HOME_OUTPUT.values()), 10.0)

    def test_the_home_floor_cannot_pay_for_a_capital_ship(self):
        """Losing the sea should stop the yards building anything that matters.

        It must not stop them outright — a side with no outposts left can
        still replace a destroyer — but a battleship has to come by sea.
        """
        w = self.w
        before = dict(w.stock['Blue'])
        # The world is shared by the class, so the lanes are put back.
        held = [(i, i.resource, i.exports) for i in w.islands]
        clocks = (w.ai_timer, w.ai_purchase_at, w.operation_timer)
        try:
            for i in w.islands:          # cut every lane: nothing arrives
                i.resource = ''
                i.exports = []
            # And the staffs are stood down for the measurement. This is
            # a question about the exchequer, not about the war: with the
            # sector's harbours all held by somebody, the opponent now
            # comes straight for a side that is not fighting back, takes
            # its headquarters inside three weeks, and `step` returns the
            # moment there is a winner — so thirty days of home output
            # came out as eighteen.
            w.ai_timer = w.ai_purchase_at = w.operation_timer = 1e9
            w.step(30*DAY)
        finally:
            for i, resource, exports in held:
                i.resource, i.exports = resource, exports
            w.ai_timer, w.ai_purchase_at, w.operation_timer = clocks
        made = {k: w.stock['Blue'][k]-before.get(k, 0) for k in before}
        # Scaled by the power's own weight, as every rate now is: what a
        # seat of government works is a question of how much country
        # stands behind it.
        weight = w.powers['Blue'].scale
        self.assertAlmostEqual(made['Iron'], 30*HOME_OUTPUT['Iron']*weight,
                               delta=1)
        self.assertLess(made['Iron'], MATERIAL_COST['BB']['Iron'])
        self.assertGreater(made['Iron'], MATERIAL_COST['DD']['Iron'])


if __name__ == '__main__':
    unittest.main()
