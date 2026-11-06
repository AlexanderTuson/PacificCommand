"""The officer corps: appointments, careers, casualties and the save."""
import tempfile
import unittest
from pathlib import Path
from simulation import World
from officers import RANKS, COMMAND_RANK, rank_index, surname_count, NATION_TRADITION
from nations import NATIONS


class OfficerTests(unittest.TestCase):
    def setUp(self):
        self.w = World(77, 13, 15)

    def test_every_nation_has_five_hundred_surnames(self):
        # Surnames are issued without replacement and never reused, so the
        # size of the surname list is the real limit on a nation's officers.
        self.assertEqual(len(NATION_TRADITION), len(NATIONS))
        for n in range(len(NATIONS)):
            self.assertGreaterEqual(surname_count(n), 500,
                                    f'{NATIONS[n][0]} has too few officer surnames')

    def test_nine_in_ten_officers_are_men(self):
        w = self.w
        for _ in range(600):
            w.raise_officer('Blue')
        men = sum(o.male for o in w.officers if o.side == 'Blue')
        total = sum(o.side == 'Blue' for o in w.officers)
        self.assertGreater(men/total, .84)
        self.assertLess(men/total, .96)

    def test_no_two_officers_ever_share_a_surname(self):
        w = self.w
        for _ in range(400):
            w.raise_officer('Red')
            w.raise_officer('Blue')
        surnames = [o.surname for o in w.officers]
        self.assertEqual(len(set(surnames)), len(surnames))

    def test_the_list_keeps_going_once_the_names_run_out(self):
        w = self.w
        while w.names_left('Blue'):
            w.raise_officer('Blue')
        for _ in range(20):
            w.raise_officer('Blue')
        surnames = [o.surname for o in w.officers if o.side == 'Blue']
        self.assertEqual(len(set(surnames)), len(surnames))

    def test_every_warship_has_a_captain_of_the_right_rate(self):
        w = self.w
        for s in w.ships:
            if s.convoy:
                self.assertIsNone(w.ship_officer(s.id), 'merchants are not commissioned')
                continue
            o = w.ship_officer(s.id)
            self.assertIsNotNone(o, f'{s.name} has nobody in command')
            self.assertEqual(o.side, s.side)
            self.assertGreaterEqual(rank_index(o.rank),
                                    rank_index(COMMAND_RANK[s.kind])-1)

    def test_each_fleet_has_an_admiral_aboard_its_flagship(self):
        w = self.w
        for f in w.formations:
            if f.kind != 'Task force' or not w.members(f):
                continue
            admiral = w.formation_admiral(f.id)
            self.assertIsNotNone(admiral, f'{f.name} has no flag officer')
            self.assertTrue(admiral.flag)
            self.assertEqual(admiral.ship, w.flagship_of(f).id)

    def test_designating_a_flagship_moves_the_flag(self):
        w = self.w
        f = next(v for v in w.formations if v.side == 'Blue' and w.members(v))
        other = next(s for s in w.members(f) if s.id != f.flagship)
        ok, _ = w.set_flagship(f, other.id)
        self.assertTrue(ok)
        self.assertEqual(f.flagship, other.id)
        self.assertEqual(w.formation_admiral(f.id).ship, other.id)
        stranger = next(s for s in w.ships if s.id not in f.members)
        self.assertFalse(w.set_flagship(f, stranger.id)[0])

    def test_promotion_demotion_and_dismissal(self):
        w = self.w
        o = next(x for x in w.officers if x.rank == 'Lieutenant Commander')
        start = rank_index(o.rank)
        self.assertTrue(w.promote(o, 'for the test')[0])
        self.assertEqual(rank_index(o.rank), start+1)
        self.assertTrue(w.demote(o)[0])
        self.assertEqual(rank_index(o.rank), start)
        top = w.raise_officer('Blue', RANKS[-1])
        self.assertFalse(w.promote(top)[0])
        w.dismiss_officer(o)
        self.assertEqual(o.status, 'Retired')
        self.assertIsNone(o.ship)

    def test_your_own_list_never_promotes_a_man_to_flag_rank(self):
        # A broad pendant is the player's gift. Sea time carries a man to
        # captain and stops there, however distinguished he is, and the list
        # does not conjure a spare admiral when yours are all employed.
        w = self.w
        flags = {o.id for o in w.officers if o.side == 'Blue' and o.flag}
        for o in w.officers:
            if o.side == 'Blue':
                o.seniority = 9000.0
                o.kills = 40
                o.battles = ['a'] * 20
        for _ in range(12):
            w.review_list('Blue')
        for o in w.officers:
            if o.side == 'Blue' and o.id not in flags:
                self.assertFalse(o.flag,
                                 f'{o.listing} was given flag rank without an order')
        self.assertEqual({o.id for o in w.officers if o.side == 'Blue' and o.flag}, flags)

    def test_the_opponents_staff_still_makes_its_own_admirals(self):
        w = self.w
        for o in [x for x in w.officers if x.side == 'Red' and x.flag]:
            w.dismiss_officer(o)
        for o in w.officers:
            if o.side == 'Red':
                o.seniority = 9000.0
                o.kills = 40
                o.battles = ['a'] * 20
        for _ in range(6):
            w.review_list('Red')
        self.assertTrue([o for o in w.officers
                         if o.side == 'Red' and o.flag and o.available],
                        'the opponent should promote his own flag officers')

    def test_the_player_can_still_make_a_flag_officer_himself(self):
        w = self.w
        captain = next(o for o in w.officers
                       if o.side == 'Blue' and o.rank == 'Captain' and not o.flag)
        self.assertTrue(w.promote(captain, 'by your order')[0])
        self.assertTrue(captain.flag)
        # Hoisting a pendant gives up a ship, and she does not stay captainless.
        w.fill_vacancies('Blue')
        for s in w.ships:
            if s.side == 'Blue' and s.alive and not s.convoy:
                self.assertIsNotNone(w.ship_officer(s.id))

    def test_a_flag_command_goes_on_the_record(self):
        # Commanding a fleet used to leave no mark at all: an admiral with a
        # task force and a flagship read 'Commands held: none yet'.
        w = self.w
        force = next(f for f in w.formations if f.side == 'Blue' and w.members(f))
        admiral = w.formation_admiral(force.id)
        held = [e for e in admiral.commands if e.get('kind') == 'Flag']
        self.assertTrue(held, 'a seagoing flag command is a command')
        self.assertEqual(held[-1]['name'], force.name)
        self.assertEqual(held[-1]['ship'], w.flagship_of(force).id)
        self.assertIsNone(held[-1]['to'])
        # Shifting the flag follows the admiral rather than opening a second.
        other = next(s for s in w.members(force) if s.id != force.flagship)
        w.set_flagship(force, other.id)
        open_entries = [e for e in admiral.commands if e['to'] is None]
        self.assertEqual(len(open_entries), 1)
        self.assertEqual(open_entries[0]['ship'], other.id)
        # And hauling it down closes the entry instead of leaving it running.
        w.haul_down(force)
        self.assertFalse([e for e in admiral.commands if e['to'] is None])

    def test_a_woman_officer_is_written_about_as_one(self):
        w = self.w
        o = next(x for x in w.officers if x.side == 'Blue')
        o.male = False
        self.assertEqual((o.he, o.He, o.him, o.his, o.His),
                         ('she', 'She', 'her', 'her', 'Her'))
        force = next(f for f in w.formations if f.side == 'Blue' and w.members(f))
        w.haul_down(force)
        w.promote(o, 'for the test', steps=5)
        w.assign_admiral(force, o)
        self.assertIn('Hoisted her flag', o.history[-1]['text'])
        other = next(s for s in w.members(force) if s.id != force.flagship)
        w.set_flagship(force, other.id)
        self.assertIn('Shifted her flag', o.history[-1]['text'])
        w.haul_down(force)
        self.assertIn('Hauled down her flag', o.history[-1]['text'])

    def test_a_sunk_ship_takes_most_of_her_officers_with_her(self):
        w = self.w
        lost = 0
        ships = [s for s in w.ships if s.side == 'Blue' and not s.convoy][:14]
        for s in ships:
            w.record_loss(s, 'test')
            lost += 1
        aboard = [o for o in w.officers if o.side == 'Blue' and o.status == 'Killed']
        self.assertGreater(len(aboard), lost*.4, 'officers should die with their ships')
        self.assertLess(len(aboard), lost*1.1)
        # Nobody is left posted to a ship that no longer exists.
        for o in w.officers:
            if o.ship is not None:
                self.assertTrue(w.entity(o.ship).alive)

    def test_an_admiral_is_credited_with_his_forces_actions(self):
        w = self.w
        force = next(f for f in w.formations if f.side == 'Blue' and len(w.members(f)) > 2)
        admiral = w.formation_admiral(force.id)
        flag = w.flagship_of(force)
        # A ship of his force that is not the flagship fights an action.
        other = next(s for s in w.members(force) if s.id != flag.id)
        enemy = next(s for s in w.ships if s.side == 'Red')
        enemy.x, enemy.y = other.x, other.y
        battle = w.commit(other, enemy)
        self.assertIn(battle.name, admiral.battles,
                      'the admiral fought the battle his fleet fought')
        before = admiral.kills
        w.credit_kill(other.id)
        self.assertEqual(admiral.kills, before+1)
        self.assertEqual(w.ship_officer(other.id).kills, 1)

    def test_vacant_commands_are_filled(self):
        w = self.w
        ship = next(s for s in w.ships if s.side == 'Blue' and not s.convoy)
        w.relieve(w.ship_officer(ship.id))
        self.assertIsNone(w.ship_officer(ship.id))
        w.fill_vacancies('Blue')
        self.assertIsNotNone(w.ship_officer(ship.id))

    def test_the_officer_list_survives_a_save(self):
        w = self.w
        w.step(2880)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'save.json'
            w.save(path)
            loaded = World.load(path)
        self.assertEqual(len(loaded.officers), len(w.officers))
        for a, b in zip(sorted(w.officers, key=lambda o: o.id),
                        sorted(loaded.officers, key=lambda o: o.id)):
            self.assertEqual((a.name, a.rank, a.ship, a.formation, a.status, a.kills),
                             (b.name, b.rank, b.ship, b.formation, b.status, b.kills))
        for f, g in zip(w.formations, loaded.formations):
            self.assertEqual(f.flagship, g.flagship)

    def test_an_old_save_is_given_an_officer_corps(self):
        import json
        w = self.w
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'old.json'
            w.save(path)
            data = json.loads(path.read_text())
            data['version'] = 5
            data.pop('officers', None)
            path.write_text(json.dumps(data))
            loaded = World.load(path)
        self.assertTrue(loaded.officers)
        for s in loaded.ships:
            if not s.convoy:
                self.assertIsNotNone(loaded.ship_officer(s.id))


if __name__ == '__main__':
    unittest.main()
