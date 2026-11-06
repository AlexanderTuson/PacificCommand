"""Provinces, sea areas and where the settlements go.

All of this is generated, so there is nothing in the game's behaviour that
would tell you it had gone wrong. A province boundary that drifts into the
water, two neighbours that stop agreeing where their shared border runs, or
an island that quietly fills up with harbours a few miles apart are all
things you would only notice by looking at the chart — which is exactly the
kind of thing worth pinning down here.
"""
import collections
import math
import unittest

import geography
import mapink
from simulation import World


class MapTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # The generated map, never whatever the player has drawn over it.
        geography._INK = mapink.MapInk(geography.MAP_SEED)
        # And never a landform some earlier module left lying about. It is a
        # process-wide singleton carrying the provinces' produce and their
        # census, and a World built on top of one another campaign has
        # already worked over is not the map this module means to measure:
        # the settlement allowance is read off that census, so the sector
        # comes out with a different list of harbours than it would alone.
        geography._LANDFORM = None
        cls.world = World()
        cls.board = cls.world.board
        cls.landform = cls.board.landform

    def setUp(self):
        # The landform is computed once and shared by every Board in the
        # process, so any test that builds a World of its own re-points
        # the provinces at *that* World's settlements. Put them back.
        self.world.assign_deposits(grade=False)

    # -- boundaries ------------------------------------------------------

    def test_no_province_boundary_runs_through_the_sea(self):
        stray = [(p['name'], v) for p in self.landform.provinces for v in p['polygon']
                 if not self.landform.solid(int(v[0]), int(v[1]))]
        self.assertEqual(stray[:5], [], f'{len(stray)} province border points at sea')

    def test_no_sea_boundary_runs_over_land(self):
        stray = [(r['name'], v) for r in self.board.regions for v in r['polygon']
                 if (int(v[0]), int(v[1])) in self.board._solid]
        self.assertEqual(stray[:5], [], f'{len(stray)} sea border points ashore')

    def test_neighbouring_provinces_share_their_border_exactly(self):
        # Smoothed one at a time, two provinces drew the same boundary as two
        # slightly different curves and left a sliver of nothing between them.
        seen = collections.Counter()
        for province in self.landform.provinces:
            for v in province['polygon']:
                seen[(v[0], v[1])] += 1
        shared = sum(1 for n in seen.values() if n > 1)
        self.assertGreater(shared, len(seen)*.3,
                           'province borders are not being shared between neighbours')

    def test_neighbouring_sea_areas_share_their_border_exactly(self):
        seen = collections.Counter()
        for region in self.board.regions:
            for v in region['polygon']:
                seen[(v[0], v[1])] += 1
        shared = sum(1 for n in seen.values() if n > 1)
        self.assertGreater(shared, len(seen)*.3,
                           'sea boundaries are not being shared between neighbours')

    def test_every_patch_of_open_water_belongs_to_an_area(self):
        cell = geography.REGION_CELL
        missing = 0
        for gy in range(geography.HEIGHT//cell):
            for gx in range(geography.WIDTH//cell):
                px, py = gx*cell+cell/2, gy*cell+cell/2
                if not self.board.open_sea((px, py)):
                    continue
                if self.board.region_at(px, py) is None:
                    missing += 1
        self.assertEqual(missing, 0)

    def test_every_acre_of_land_belongs_to_a_province(self):
        self.landform.index_provinces()
        loose = [c for c in self.landform.cells if self.landform.province_at(*c) is None]
        self.assertEqual(loose[:5], [])

    # -- names -----------------------------------------------------------

    def test_province_names_are_unique(self):
        names = [p['name'] for p in self.landform.provinces]
        doubled = [n for n, c in collections.Counter(names).items() if c > 1]
        self.assertEqual(doubled, [])

    def test_most_provinces_are_just_called_something(self):
        # A province is a district before it is a landscape. 'Rokan Tangle'
        # and 'Deep of Pembuang' were neither names nor descriptions.
        plain = sum(1 for p in self.landform.provinces if p['name'] == p['root'])
        self.assertGreater(plain, len(self.landform.provinces)*.35)

    def test_a_shared_root_means_one_stretch_of_country(self):
        # Rokan, Upper Rokan and the Rokan Delta have to be the same place.
        touching = self.landform._province_neighbours()
        by_root = collections.defaultdict(list)
        for province in self.landform.provinces:
            by_root[province['root']].append(province)
        for root, group in by_root.items():
            self.assertEqual(len({p['land'] for p in group}), 1,
                             f'{root} is scattered across islands')
            ids = {p['id'] for p in group}
            seen = {group[0]['id']}
            stack = [group[0]['id']]
            while stack:
                for n in touching[stack.pop()] & ids:
                    if n not in seen:
                        seen.add(n)
                        stack.append(n)
            self.assertEqual(seen, ids, f'{root} is in two separate pieces')

    def test_the_terrain_words_are_true_of_the_ground(self):
        touching = self.landform._province_neighbours()
        for province in self.landform.provinces:
            name = province['name']
            if 'Delta' in name:
                self.assertTrue(province['mouth'], f'{name} has no river mouth')
            if any(w in name for w in ('Range', 'Massif', 'Peaks', 'Heights')):
                self.assertIn(province['biome'], (8, 9), f'{name} is not mountains')
            if 'Foothills' in name:
                self.assertTrue(self.landform._below_a_range(province, touching),
                                f'{name} stands below nothing')
            if any(w in name for w in ('Marshes', 'Fens', 'Swamps', 'Mangroves')):
                self.assertIn(province['biome'], (1, 2), f'{name} is dry ground')

    def test_upper_and_lower_mean_what_they_say(self):
        by_root = collections.defaultdict(list)
        for province in self.landform.provinces:
            by_root[province['root']].append(province)
        for group in by_root.values():
            for province in group:
                if province['name'].startswith('Upper '):
                    self.assertEqual(province['height'],
                                     max(p['height'] for p in group))
                if province['name'].startswith('Lower '):
                    self.assertEqual(province['shore'],
                                     min(p['shore'] for p in group))

    def test_a_water_named_for_an_island_is_beside_that_island(self):
        # A chart with the Java Sea four hundred miles from Java is a list
        # of words, not a place.
        islands = {l['name'].split()[0]: l for l in self.board.land}
        for region in self.board.regions:
            first = region['name'].split()[0]
            land = islands.get(first)
            if land is None:
                continue
            gap = math.hypot(land['x']-region['x'], land['y']-region['y'])-land['r']
            self.assertLess(gap, 90, f"{region['name']} is nowhere near {land['name']}")

    # -- who lives there -------------------------------------------------

    def test_the_archipelago_holds_ten_million(self):
        total = self.landform.archipelago_people()
        self.assertEqual(total, 10_000_000)

    def test_the_two_great_islands_are_the_most_populous(self):
        lands = {l['id']: l for l in self.board.land}
        by_island = collections.Counter()
        for province in self.landform.provinces:
            by_island[province['land']] += province['people']
        order = [lands[i]['name'].replace(' Island', '').replace(' Islet', '')
                 for i, _ in by_island.most_common()]
        self.assertEqual(order[:2], ['Natuna', 'Siargao'], order[:4])
        # Calayan is the densest ground in the sector and still not the
        # biggest: too small to be, however hard it is farmed.
        density = {}
        for land_id, people in by_island.items():
            acres = sum(p['area'] for p in self.landform.provinces
                        if p['land'] == land_id)
            density[lands[land_id]['name'].replace(' Island', '')] = people/acres
        self.assertEqual(max(density, key=density.get), 'Calayan')
        self.assertIn('Calayan', order[2:5])

    def test_islands_do_not_all_have_the_same_density(self):
        lands = {l['id']: l for l in self.board.land}
        density = {}
        for province in self.landform.provinces:
            name = lands[province['land']]['name']
            got = density.setdefault(name, [0, 0])
            got[0] += province['people']; got[1] += province['area']
        rates = sorted(p/a for p, a in density.values() if a > 1200)
        self.assertGreater(len(rates), 6)
        self.assertGreater(rates[-1], rates[0]*3,
                           'every island is settled to the same degree')

    def test_population_follows_the_ground(self):
        # Flat watered coastal country carries more people than bare rock.
        good = [p['people']/p['area'] for p in self.landform.provinces
                if p['biome'] == 5 and p['shore'] <= 2]
        bare = [p['people']/p['area'] for p in self.landform.provinces
                if p['biome'] in (8, 9)]
        self.assertTrue(good and bare)
        self.assertGreater(sum(good)/len(good), sum(bare)/len(bare)*3)

    def test_the_centre_is_counted_inside_its_district_not_beside_it(self):
        for base in self.world.islands:
            self.assertLessEqual(base.people, base.district_people, base.name)
            self.assertEqual(base.district_people,
                             sum(p['people'] for p in
                                 self.landform.provinces_of(base.id)))

    def test_the_biggest_cities_are_substantial(self):
        biggest = max(i.people for i in self.world.islands)
        self.assertGreater(biggest, 100_000, f'largest centre is only {biggest:,}')
        # And most people are still in the countryside, not in the towns.
        urban = sum(i.people for i in self.world.islands)
        self.assertLess(urban, self.landform.archipelago_people()*.35)

    def test_bigger_places_hold_more_of_their_district(self):
        rank = {'Anchorage': 0, 'Village': 1, 'Town': 2, 'City': 3}
        shares = collections.defaultdict(list)
        for base in self.world.islands:
            if base.main or not base.district_people:
                continue
            shares[rank[base.place]].append(base.people/base.district_people)
        average = {k: sum(v)/len(v) for k, v in shares.items() if v}
        for lower, higher in zip(sorted(average), sorted(average)[1:]):
            self.assertLess(average[lower], average[higher])

    def test_output_does_not_follow_the_head_count_off_a_cliff(self):
        # The sector holds a hundred times the people it used to; a cargo
        # must not be a hundred times the size.
        tons = [p['output'] for p in self.landform.provinces if p['resource']]
        self.assertTrue(tons)
        self.assertLess(max(tons), 120, 'a single field out-ships a convoy')
        self.assertGreater(max(tons), min(tons)*1.5)

    # -- districts -------------------------------------------------------

    def test_every_settlement_administers_a_named_district(self):
        for base in self.world.islands:
            if not self.landform.provinces_of(base.id):
                continue
            self.assertTrue(base.district, base.name)

    def test_a_district_is_not_named_after_its_centre(self):
        towns = {i.name for i in self.world.islands}
        for base in self.world.islands:
            if not base.district:
                continue
            for word in base.district.replace('í', 'i').split():
                self.assertNotIn(word, towns,
                                 f'{base.district} is named for a settlement')

    def test_district_names_are_distinct_from_provinces_and_islands(self):
        taken = {p['name'] for p in self.landform.provinces}
        taken |= {p['root'] for p in self.landform.provinces}
        taken |= {l['name'].replace(' Island', '').replace(' Islet', '')
                  for l in self.board.land}
        for base in self.world.islands:
            for word in base.district.replace('í', 'i').split():
                self.assertNotIn(word, taken, base.district)

    def test_district_names_are_unique(self):
        names = [i.district for i in self.world.islands if i.district]
        self.assertEqual(len(names), len(set(names)))

    def test_one_island_keeps_one_naming_tradition(self):
        # Districts on an island have to read as divisions of one country,
        # which is what tells a reader where in the sector a report is from.
        by_island = collections.defaultdict(list)
        for base in self.world.islands:
            if base.district:
                by_island[base.geo_id].append(base)
        self.assertTrue(by_island)
        for land_id, here in by_island.items():
            families = {self.tradition_of(b.district) for b in here}
            self.assertNotIn('unknown', families,
                             [b.district for b in here])
            self.assertEqual(len(families), 1,
                             f'island {land_id} mixes traditions: '
                             f'{[b.district for b in here]}')

    @staticmethod
    def tradition_of(name):
        import landform as _landform
        for tradition, forms in _landform.DISTRICT_FORMS.items():
            for form in forms:
                head, tail = form.split('{name}')
                if name.startswith(head) and name.endswith(tail):
                    return tradition
        return 'unknown'

    def test_only_worked_districts_turn_anything_out(self):
        for province in self.landform.provinces:
            if province['resource']:
                self.assertGreater(province['output'], 0, province['name'])
            else:
                self.assertEqual(province['output'], 0, province['name'])

    def test_every_district_has_something_to_say_for_itself(self):
        for province in self.landform.provinces:
            blurb = self.landform.province_blurb(province)
            self.assertGreater(len(blurb), 40, province['name'])
            self.assertIn('square miles', blurb)
            sentences = [s for s in blurb.split('. ') if len(s) > 20]
            self.assertGreaterEqual(len(sentences), 2,
                                    f"{province['name']} says nothing but its size")

    def test_no_two_districts_in_sight_of_each_other_read_alike(self):
        # A phrase used twenty districts apart is one nobody sees twice;
        # the same phrase next door is the thing that reads as generated.
        touching = self.landform._province_neighbours()
        by_id = {p['id']: p for p in self.landform.provinces}

        def lines(province):
            return {s for s in province['note'].split('. ') if len(s) > 25}

        for province in self.landform.provinces:
            near = set(touching[province['id']])
            for other in list(near):
                near |= touching[other]
            near.discard(province['id'])
            for other in near:
                shared = lines(province) & lines(by_id[other])
                self.assertFalse(shared,
                                 f"{province['name']} and {by_id[other]['name']}: {shared}")

    def test_a_description_does_not_say_the_same_thing_twice(self):
        for province in self.landform.provinces:
            sentences = [s.strip() for s in province['note'].split('. ') if s.strip()]
            self.assertEqual(len(sentences), len(set(sentences)), province['name'])
            # One remark about water is enough; two both open 'a boat can'.
            boats = sum(1 for s in sentences if 'boat can' in s)
            self.assertLessEqual(boats, 1, province['name'])

    def test_a_field_is_named_for_its_district_not_for_a_direction(self):
        # 'Interior of Indragiri' used to yield 'Interior Copper Mines'.
        roots = {p['root'] for p in self.landform.provinces}
        for feature in self.landform.features:
            self.assertIn(feature['name'].split()[0], roots, feature['name'])

    # -- settlements -----------------------------------------------------

    def test_no_two_settlements_are_within_a_morning_of_each_other(self):
        # The two home islands are the exception: a developed heartland is
        # allowed to pack its four harbours in a little closer.
        home = set(self.board.home_land.values())
        close = []
        for n, a in enumerate(self.world.islands):
            for b in self.world.islands[n+1:]:
                if a.side == b.side and a.side in ('Blue', 'Red'):
                    continue
                gap = math.dist([a.x, a.y], [b.x, b.y])
                if gap < self.world.SPACING-1:
                    close.append((a.name, b.name, round(gap, 1)))
        self.assertEqual(close[:5], [])
        self.assertTrue(home)

    def test_no_island_is_crowded_relative_to_the_largest(self):
        lands = {l['id']: l for l in self.board.land}
        home = set(self.board.home_land.values())
        count = collections.Counter(i.geo_id for i in self.world.islands)
        for land_id, n in count.items():
            land = lands[land_id]
            if land['r'] < 20:
                continue        # an islet with one anchorage on it is not crowded
            cap = self.world.settlement_cap(land)
            if land_id in home:
                # A heartland is allowed its four harbours plus its interior.
                cap = max(cap, self.world.HOME_PORTS+max(1, cap//4))
            self.assertLessEqual(n, cap, f"{land['name']} carries {n} settlements")

    def test_each_side_opens_with_four_harbours_on_its_own_island(self):
        # Inland towns on the home island belong to that side too, so count
        # the harbours rather than everything flying the flag.
        for side in ('Blue', 'Red'):
            own = [i for i in self.world.islands if i.side == side]
            self.assertEqual(sum(1 for i in own if i.naval), self.world.HOME_PORTS)
            self.assertEqual(sum(1 for i in own if i.main), 1)
            self.assertEqual(len({i.geo_id for i in own}), 1)

    def test_most_settlements_are_on_the_major_islands(self):
        # The chart used to be a necklace of anchors round empty country:
        # a third of the harbours sat on islets of two hundred square
        # miles because every island was guaranteed one.
        lands = {l['id']: l for l in self.board.land}
        on_islets = [i.name for i in self.world.islands
                     if self.world.island_acres(lands[i.geo_id]) < self.world.HABITABLE]
        self.assertLess(len(on_islets), len(self.world.islands)*.12, on_islets)

    def test_island_capacity_is_measured_in_land_not_in_circles(self):
        # Sized off the circle round an island, a crescent measured five
        # times the ground it had, so sprawling islands filled with
        # harbours while compact ones of the same acreage stayed empty.
        lands = {l['id']: l for l in self.board.land}
        rates = []
        for land in lands.values():
            acres = self.world.island_acres(land)
            if acres < 4000:
                continue
            here = sum(1 for i in self.world.islands if i.geo_id == land['id'])
            rates.append(here/(acres/1000.0))
        self.assertTrue(rates)
        self.assertLess(max(rates), min(rates)*3.2,
                        'settlement density is wildly uneven between big islands')

    # -- inland towns ----------------------------------------------------

    def test_the_big_islands_all_have_an_interior(self):
        # Blanking an island in the map editor used to delete its towns as
        # well as its roads, so a single stroke anywhere emptied every
        # interior on the map.
        lands = {l['id']: l for l in self.board.land}
        for land in lands.values():
            want = self.world.inland_cap(land)
            if not want:
                continue
            here = sum(1 for i in self.world.islands
                       if i.geo_id == land['id'] and i.landlocked)
            self.assertGreaterEqual(here, 1, f"{land['name']} has no inland town")

    def test_blanking_an_island_keeps_its_towns(self):
        import mapink as _mapink
        ink = _mapink.MapInk(geography.MAP_SEED)
        for land in self.board.land:
            ink.take(land['id'])
        before = sum(1 for s in self.board.inland_sites
                     if s['settlement'] in ('Town', 'Village'))
        self.board.apply_ink(ink)
        after = sum(1 for s in self.board.inland_sites
                    if s['settlement'] in ('Town', 'Village'))
        # Hamlets are gone from the game entirely; nothing should produce
        # one, blanked island or not.
        hamlets = sum(1 for s in self.board.inland_sites
                      if s['settlement'] == 'Hamlet')
        self.board.apply_ink(_mapink.MapInk(geography.MAP_SEED))
        self.assertEqual(before, after, 'blanking the map deleted inland towns')
        self.assertEqual(hamlets, 0, 'hamlets should no longer exist at all')
        self.assertTrue(before, 'the interior should still have towns in it')

    def test_inland_towns_have_no_harbour_yard_or_guns(self):
        inland = [i for i in self.world.islands if i.landlocked]
        self.assertTrue(inland, 'the map should have some inland towns')
        for town in inland:
            self.assertEqual(town.level, 0)
            self.assertEqual(town.battery, 0)
            self.assertFalse(town.naval)
            self.assertEqual(town.exports, [])

    def test_an_inland_town_cannot_be_landed_on(self):
        w = World(31, 13, 15)
        town = next(i for i in w.islands if i.landlocked)
        ap = next(s for s in w.ships if s.side == 'Blue' and s.kind == 'AP')
        w.order_ships([ap.id], 'Land marines', target=town.id)
        self.assertNotEqual(ap.order, 'Land marines')
        self.assertIsNone(ap.target)

    def test_the_computer_never_sails_against_an_inland_town(self):
        w = World(31, 13, 15)
        for _ in range(8):
            w.step(1440)
        from simulation import Island
        chosen = [w.entity(s.target) for s in w.ships
                  if s.alive and s.order == 'Land marines' and s.target is not None]
        self.assertEqual([i.name for i in chosen
                          if isinstance(i, Island) and i.landlocked], [])

    # -- what the ground holds -------------------------------------------

    def test_every_province_answers_to_a_settlement_on_its_own_island(self):
        # Country belongs to a town on the same island, never to one across
        # a strait — except on an island nobody lives on, which is held as
        # a dependency by whoever is nearest.
        homes = {i.id: i.geo_id for i in self.world.islands}
        peopled = set(homes.values())
        for province in self.landform.provinces:
            if province['land'] not in peopled:
                continue
            self.assertIsNotNone(province['base'], province['name'])
            self.assertFalse(province['colony'], province['name'])
            self.assertEqual(homes[province['base']], province['land'],
                             f"{province['name']} answers to another island")

    def test_an_overseas_holding_is_a_whole_empty_island(self):
        homes = {i.id: i.geo_id for i in self.world.islands}
        peopled = set(homes.values())
        colonies = [p for p in self.landform.provinces if p.get('colony')]
        for province in colonies:
            self.assertNotIn(province['land'], peopled,
                             f"{province['name']} is a colony of an inhabited island")

    def test_one_landmass_is_one_island(self):
        # Nearest island centre put cells of one physical island under four
        # different ids, which had settlements holding ground across straits.
        solid = self.board._solid
        seen = set()
        for start in solid:
            if start in seen:
                continue
            stack = [start]
            seen.add(start)
            ids = set()
            while stack:
                x, y = stack.pop()
                ids.add(self.landform.owner.get((x, y)))
                for n in ((x+1, y), (x-1, y), (x, y+1), (x, y-1)):
                    if n in solid and n not in seen:
                        seen.add(n)
                        stack.append(n)
            self.assertEqual(len(ids), 1, 'one landmass carries several island ids')

    def test_a_settlement_ships_exactly_what_its_own_country_holds(self):
        for base in self.world.islands:
            held = self.landform.provinces_of(base.id)
            own = sorted(p['resource'] for p in held if p['resource'])
            shown = sorted(e['resource'] for e in base.exports)
            self.assertEqual(own, shown,
                             f'{base.name} ships something it does not hold')

    def test_ports_follow_the_global_population_and_resource_gradient(self):
        from demographics import port_levels
        levels = port_levels(self.world.islands, self.landform)
        self.assertEqual(min(levels.values()), 1)
        self.assertEqual(max(levels.values()), 5)
        self.assertEqual(set(levels.values()), {1, 2, 3, 4, 5})
        from simulation import PORT_MIN_BUILD
        for base in self.world.islands:
            # The eight harbours the two sides open with are rated off a
            # fixed ladder instead, so that neither side is dealt a better
            # dockyard than the other. Everywhere else follows the census.
            if base.home_rank >= 0:
                continue
            if base.capital and not base.landlocked:
                # A seat of government has a slipway whatever the census
                # made of its population: a country whose capital the
                # census rated a jetty could never lay down a hull, and
                # that is most of the sector.
                self.assertGreaterEqual(base.level, PORT_MIN_BUILD)
                self.assertEqual(base.level, max(levels.get(base.id, 0),
                                                 PORT_MIN_BUILD))
                continue
            self.assertEqual(base.level, levels.get(base.id, 0))

    def test_bigger_settlements_hold_more_country(self):
        # Leaving out the few places that are deliberately bigger than
        # their hinterland, the way Jakarta is.
        rank = {'Anchorage': 0, 'Village': 1, 'Town': 2, 'City': 3}
        weight = collections.defaultdict(list)
        for base in self.world.islands:
            if base.outgrown or base.main:
                continue
            weight[rank[base.place]].append(base.territory+base.acreage/900.0)
        average = {k: sum(v)/len(v) for k, v in weight.items() if v}
        for lower, higher in zip(sorted(average), sorted(average)[1:]):
            self.assertLess(average[lower], average[higher],
                            f'grade {higher} holds no more country than {lower}')

    def test_settlement_labels_reflect_residents_and_district_hubs(self):
        from demographics import settlement_label
        for base in self.world.islands:
            self.assertEqual(base.place,
                             settlement_label(base.people, base.district_people))
            if base.people >= 100_000:
                self.assertEqual(base.place, 'City')

    def test_the_dropped_materials_are_gone(self):
        from simulation import MATERIAL_ORDER, MATERIAL_COST, STARTING_STOCK
        import landform as L
        for gone in ('Tin', 'Bauxite', 'Nickel'):
            self.assertNotIn(gone, MATERIAL_ORDER)
            self.assertNotIn(gone, STARTING_STOCK)
            self.assertNotIn(gone, L.DEPOSIT_FEATURE)
            for item, bill in MATERIAL_COST.items():
                self.assertNotIn(gone, bill, f'{item} still needs {gone}')
        for feature in self.landform.features:
            self.assertNotIn(feature['resource'], ('Tin', 'Bauxite', 'Nickel'))

    def test_a_harbour_of_some_size_ships_something(self):
        # Anchorages have no hinterland worth the name; towns and cities do.
        traders = [i for i in self.world.islands
                   if i.naval and i.place in self.world.TRADING]
        bare = [i.name for i in traders if not i.exports]
        self.assertLess(len(bare), max(2, len(traders)*.2), f'idle harbours: {bare[:6]}')


if __name__ == '__main__':
    unittest.main()
