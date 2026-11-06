import copy
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import demographics as D
from simulation import World
from diplomacy import UNCLAIMED


class CensusTests(unittest.TestCase):
    def test_apportion_is_exact_and_respects_caps(self):
        self.assertEqual(D.apportion(10, {0: 9, 1: 1}, {0: 3, 1: 20}),
                         {0: 3, 1: 7})
        self.assertEqual(sum(D.apportion(101, {0: 1, 1: 1, 2: 1}).values()), 101)

    def test_absolute_size_and_district_hub_labels(self):
        for people, district, expected in [(100_000, 200_000, 'City'),
                (25_000, 300_000, 'City'), (25_000, 50_000, 'Town'),
                (1_500, 40_000, 'Town'), (900, 4_000, 'Village'),
                (200, 3_000, 'Anchorage')]:
            self.assertEqual(D.settlement_label(people, district), expected)

    def landscape(self):
        provinces = [dict(id=i, area=100, biome=5, resource='', shore=5,
                          deep=30, land=0, base=None) for i in range(3)]
        land = SimpleNamespace(provinces=provinces, seed=123, rivers=[], roads=[],
                board=SimpleNamespace(land=[dict(id=0, name='Natuna Island')]))
        land.province_at = lambda x, y: provinces[min(2, max(0, int(x)//10))]
        land.provinces_of = lambda bid: [p for p in provinces if p['base'] == bid]
        return land

    def test_farms_and_real_routes_attract_people(self):
        land = self.landscape()
        # Equivalent provinces; the middle one has farms, the last a road.
        land.provinces[1]['resource'] = 'Rice'
        land.roads = [dict(land=0, path=[[21, 0], [29, 0]])]
        with patch.object(D, 'TARGET_POPULATION', 10_000):
            D.take_census(land)
        self.assertGreater(land.provinces[1]['people'], land.provinces[0]['people'])
        self.assertGreater(land.provinces[2]['people'], land.provinces[0]['people'])

    def test_long_strokes_mark_intermediate_provinces_and_clear_stale_water(self):
        land = self.landscape()
        land.rivers = [dict(land=0, path=[[1, 0], [29, 0]])]
        D.mark_routes(land)
        self.assertTrue(all(p['river'] for p in land.provinces))
        land.rivers = []
        D.mark_routes(land)
        self.assertFalse(any(p['river'] or p['mouth'] for p in land.provinces))

    def test_remote_mountains_are_capped_and_count_is_repeatable(self):
        land = self.landscape()
        land.provinces[0]['biome'] = 8
        with patch.object(D, 'TARGET_POPULATION', 10_000):
            D.take_census(land)
            first = copy.deepcopy(land.provinces)
            D.take_census(land)
        self.assertLessEqual(land.provinces[0]['people'], 800)
        self.assertEqual(first, land.provinces)
        self.assertEqual(sum(p['people'] for p in land.provinces), 10_000)

    def test_centres_live_in_their_physical_province(self):
        land = self.landscape()
        land.provinces[0]['base'] = land.provinces[1]['base'] = 1
        base = SimpleNamespace(id=1, x=1, y=0)
        with patch.object(D, 'TARGET_POPULATION', 10_000):
            D.take_census(land, [base])
        self.assertEqual(base.people, land.provinces[0]['centre_people'])
        self.assertEqual(base.district_people, sum(p['people'] for p in land.provinces[:2]))
        self.assertGreaterEqual(land.provinces[0]['people'], base.people)

    def test_loading_refreshes_old_labels_without_resetting_campaign(self):
        w = World()
        base = max(w.islands, key=lambda b: b.people)
        base.place, base.people, base.district_people = 'Village', 1, 1
        base.port, base.garrison, base.supplies = 2, 17, 123
        name, bid = base.name, base.id
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/'campaign.json'
            w.save(path)
            loaded = World.load(path)
        base = loaded.entity(bid)
        self.assertEqual((base.garrison, base.supplies, base.name), (17, 123, name))
        self.assertEqual(base.port, base.port_census_level)
        self.assertEqual(base.place, 'City')
        self.assertGreater(base.people, 50_000)
        self.assertEqual(loaded.board.landform.archipelago_people(), 10_000_000)

    def test_port_gradient_uses_population_and_resources_not_labels(self):
        bases = [SimpleNamespace(id=i, people=i*25_000, naval=True, place='City')
                 for i in range(5)]
        land = SimpleNamespace(provinces_of=lambda bid: [dict(resource='Rice', output=bid*10)])
        self.assertEqual(D.port_levels(bases, land), {0: 1, 1: 2, 2: 3, 3: 4, 4: 5})
        bases[0].naval = False
        self.assertNotIn(0, D.port_levels(bases, land))
        # A resource-rich port outranks an equally populated resource-poor one.
        for b in bases:
            b.people = 10_000
        self.assertLess(D.port_levels(bases, land)[1], D.port_levels(bases, land)[4])

    def test_port_upgrades_survive_regrading_and_loads(self):
        w = World()
        base = min((b for b in w.islands if b.naval), key=lambda b: b.port)
        base.port += 1
        upgraded = base.port
        w.assign_deposits(grade=False)
        self.assertEqual(base.port, upgraded)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/'campaign.json'
            w.save(path)
            loaded = World.load(path)
        self.assertEqual(loaded.entity(base.id).port, upgraded)

    def test_legacy_ports_migrate_to_gradient_and_retain_extra_works(self):
        w = World()
        base = min((b for b in w.islands if b.naval and not b.main
                    and b.side not in ('Blue', 'Red')), key=lambda b: b.port)
        fields = sum(bool(p['resource']) for p in w.board.landform.provinces_of(base.id))
        old = min(5, fields+1)
        # A legacy save is being reconstructed here, and in one the
        # harbour is unclaimed: every settlement belonging to somebody
        # is new. It matters because `grade_ports` rebuilds the old
        # baseline as max(3 if held else 1, fields+1), so leaving it
        # owned invents a floor of three the legacy scheme never gave
        # it and swallows the purchased works this is checking for.
        base.side = UNCLAIMED
        base.port_census_level = 0
        base.port_census_bonus = 0
        base.port = min(5, old+1)
        w.grade_ports()
        self.assertEqual(base.port, min(5, base.port_census_level+min(1, 5-old)))


if __name__ == '__main__':
    unittest.main()
