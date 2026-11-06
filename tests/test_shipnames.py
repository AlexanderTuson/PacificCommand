"""Ships are named for their class.

A nation's names used to be one pool rotated by a class offset, so every
class could reach every name and a destroyer came out called Indiana. The
pool is partitioned now, and these are the properties that partition has to
keep: nothing invented, nothing dropped, and no name on two classes.
"""
import os
os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'
import unittest
import nations
from nations import CLASS_ORDER, CLASS_ROOTS, class_names, national_roots, pick_name


def listed(index, kind):
    return [n.strip() for n in CLASS_ROOTS[index].get(kind, '').split(',') if n.strip()]


class ShipNameTests(unittest.TestCase):
    def test_every_nation_divides_its_names_by_class(self):
        for index in range(len(nations.NATIONS)):
            with self.subTest(nation=nations.nation(index)['name']):
                self.assertIn(index, CLASS_ROOTS)
                for kind in CLASS_ORDER:
                    self.assertTrue(listed(index, kind),
                                    f'{kind} has no names of its own')

    def test_the_partition_uses_every_name_exactly_once(self):
        for index in range(len(nations.NATIONS)):
            roots = national_roots(index)
            given = [n for kind in CLASS_ORDER for n in listed(index, kind)]
            with self.subTest(nation=nations.nation(index)['name']):
                self.assertEqual(sorted(given), sorted(set(given)),
                                 'a name is on two classes')
                self.assertEqual(set(given), set(roots),
                                 'a name was invented or dropped')

    def test_a_class_is_offered_its_own_names_first(self):
        for index in range(len(nations.NATIONS)):
            for kind in CLASS_ORDER:
                mine = listed(index, kind)
                with self.subTest(nation=index, kind=kind):
                    self.assertEqual(class_names(index, kind)[:len(mine)], mine)

    def test_a_battleship_name_does_not_go_to_a_destroyer(self):
        # The case that started it: the United States fielding a destroyer
        # called Indiana while Fletcher went spare.
        us = next(i for i in range(len(nations.NATIONS))
                  if nations.nation(i)['name'] == 'United States')
        for _ in range(12):
            self.assertNotIn(pick_name(us, 'DD', set()).split(' I')[0],
                             listed(us, 'BB'))
        self.assertEqual(pick_name(us, 'BB', set()), 'Washington')
        self.assertEqual(pick_name(us, 'DD', set()), 'Fletcher')
        self.assertEqual(pick_name(us, 'CA', set()), 'Astoria')

    def test_a_class_that_outlives_its_bank_still_gets_a_name(self):
        # Falling back is allowed; running out is not.
        index = 7
        used = set()
        for _ in range(40):
            name = pick_name(index, 'CL', used)
            self.assertTrue(name)
            self.assertNotIn(name, used)
            used.add(name)

    def test_the_whole_sector_can_name_a_fleet_without_collision(self):
        for index in range(len(nations.NATIONS)):
            used = set()
            for kind in CLASS_ORDER:
                for _ in range(8):
                    name = pick_name(index, kind, used)
                    with self.subTest(nation=index, kind=kind):
                        self.assertNotIn(name, used)
                    used.add(name)


if __name__ == '__main__':
    unittest.main()
