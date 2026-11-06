"""The fleet screen, and the judgement behind the recommendations."""
import os
os.environ['SDL_VIDEODRIVER'] = 'dummy'
os.environ['SDL_AUDIODRIVER'] = 'dummy'
import copy
import tempfile
import unittest
from pathlib import Path
import pygame as pg
import appraisal
from main import App
from simulation import World, DAY


class AppraisalTests(unittest.TestCase):
    def setUp(self):
        self.w = World(77, 13, 15)
        self.men = [o for o in self.w.officers
                    if o.side == 'Blue' and not o.flag and o.available]

    def plain(self):
        """A captain with no aptitudes and no style at all."""
        o = copy.copy(next(x for x in self.men))
        o.traits, o.styles = [], []
        o.kills, o.damage, o.battles, o.commendations = 0, 0.0, [], []
        return o

    def test_a_record_counts_for_more_than_aptitudes(self):
        """The case the whole thing exists for.

        A captain with three ships to his name and no particular talent
        must not be beaten by an untried man who happens to have traits.
        """
        done = self.plain(); done.kills = 3
        untried = self.plain()
        untried.traits = ['Accurate Gunner', 'Ship Handler']
        for kind in ('BB', 'CA', 'CL', 'DD'):
            with self.subTest(kind):
                self.assertGreater(appraisal.appraise(self.w, done, kind)[0],
                                   appraisal.appraise(self.w, untried, kind)[0])

    def test_a_man_with_nothing_is_still_rated(self):
        score, why = appraisal.appraise(self.w, self.plain(), 'DD')
        self.assertGreater(score, 0)
        self.assertIn('no record yet', '; '.join(why))

    def test_damage_counts_even_without_the_kill(self):
        """A captain who fought her to a standstill and lost the last salvo."""
        fought = self.plain(); fought.damage = 300.0
        idle = self.plain()
        self.assertGreater(appraisal.appraise(self.w, fought, 'CL')[0],
                           appraisal.appraise(self.w, idle, 'CL')[0])
        self.assertIn('300 damage done',
                      '; '.join(appraisal.appraise(self.w, fought, 'CL')[1]))

    def test_a_sinking_is_still_worth_more_than_a_little_damage(self):
        sank = self.plain(); sank.kills = 1
        hurt = self.plain(); hurt.damage = 120.0
        self.assertGreater(appraisal.appraise(self.w, sank, 'CA')[0],
                           appraisal.appraise(self.w, hurt, 'CA')[0])

    def test_your_own_recommendation_outweighs_the_arithmetic(self):
        marked = self.plain()
        bare = self.plain()
        before, _ = appraisal.appraise(self.w, marked, 'DD')
        self.w.commend(marked, 'for the handling of his ship')
        after, why = appraisal.appraise(self.w, marked, 'DD')
        self.assertGreater(after, before)
        self.assertEqual(appraisal.appraise(self.w, bare, 'DD')[0], before)
        self.assertIn('mentioned in despatches', '; '.join(why))

    def test_a_recommendation_is_kept_for_good(self):
        o = next(x for x in self.men if x.rank != 'Captain')
        self.w.commend(o, 'at Belitung')
        self.w.promote(o, 'on the strength of it')
        ship = next(s for s in self.w.ships
                    if s.side == 'Blue' and s.alive and not s.convoy)
        self.w.appoint(o, ship)
        self.assertEqual(len(o.commendations), 1)
        self.assertEqual(o.commendations[0]['note'], 'at Belitung')
        # And it survives the save, like any other part of a record.
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'save.json'
            self.w.save(path)
            back = World.load(path)
        same = back.officer(o.id)
        self.assertEqual(len(same.commendations), 1)

    def test_a_flag_officer_is_not_offered_a_ship(self):
        admiral = next(o for o in self.w.officers if o.side == 'Blue' and o.flag)
        score, why = appraisal.appraise(self.w, admiral, 'BB')
        self.assertEqual(score, 0)
        self.assertNotIn(admiral.id, [o.id for _, o, _ in
                                      appraisal.best_for(self.w, 'BB')])

    def test_the_right_rate_is_preferred_for_the_class(self):
        graded = appraisal.best_for(self.w, 'DD', limit=5)
        self.assertTrue(graded)
        from officers import COMMAND_RANK, rank_index
        wanted = rank_index(COMMAND_RANK['DD'])
        self.assertLessEqual(abs(rank_index(graded[0][1].rank)-wanted), 1)


class FleetScreenTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = App()

    @classmethod
    def tearDownClass(cls):
        pg.quit()

    def setUp(self):
        a = self.app
        a.screen = pg.display.set_mode((1440, 900))
        a.world = World(77, 13, 15)
        a.init_panels(); a.init_command_ui(); a.init_fleet_screen()
        a.selected = []; a.help = False; a.mode = 'Select'; a.tab = 'Fleet'
        a.reset_view(); a.layout()
        a.open_fleet_screen()

    def crowd(self, extra=20):
        """Put enough hulls on the list that it cannot fit the panel.

        The two belligerents used to open with 22 and 27 warships, so
        the ship list overflowed by itself. They open with 15 now —
        their own ground supports eleven — and a list that fits wants
        no scrollbar, which is correct of the screen and useless for
        testing one. So the tests that are about the bar say how long
        a list they need instead of inheriting it from the fleet.
        """
        a = self.app
        home = a.world.home_port(a.world.me)
        for n in range(extra):
            a.world.add_ship(f'Extra {n}', 'DD', a.world.me, 'First Fleet',
                             home.anchor[0]+n*.3, home.anchor[1])
        a.render()

    def test_it_opens_over_the_chart_and_closes_again(self):
        a = self.app
        self.assertTrue(a.modal_active())
        self.assertTrue(a.fleet_on_top())
        a.render()
        a.close_fleet_screen()
        self.assertFalse(a.fleet_open)

    def test_every_control_stays_inside_the_panel(self):
        a = self.app
        for size in ((1920, 1032), (1440, 900), (1180, 800)):
            a.screen = pg.display.set_mode(size); a.layout()
            for view in ('Ships', 'Officers'):
                a.set_fleet_view(view)
                a.render()
                fw = min(a.w-60, 1200); fh = min(a.h-60, 800)
                r = pg.Rect(a.w//2-fw//2, a.h//2-fh//2, fw, fh)
                for rect, _ in a.modal_buttons:
                    with self.subTest(size=size, view=view):
                        self.assertTrue(r.contains(rect))

    def test_every_task_force_is_listed_even_an_empty_one(self):
        a = self.app
        force = next(f for f in a.world.formations
                     if f.side == 'Blue' and f.kind == 'Task force')
        for uid in list(force.members):
            a.world.detach(uid)
        a.render()
        heads = [item for kind, item in a.fleet_lines() if kind == 'head']
        self.assertIn(force.id, [f.id for f in heads if f is not None])

    def test_dragging_a_ship_moves_her_to_the_other_force(self):
        a = self.app
        a.set_fleet_view('Ships'); a.render()
        ship = next(s for s in a.fleet_ships() if a.world.formation_for(s.id))
        was = a.world.formation_for(ship.id)
        other = next(f for f in a.world.formations
                     if f.side == 'Blue' and f.kind == 'Task force' and f.id != was.id)
        row = a.fleet_rows_at[ship.id]
        band = next(rect for rect, t in a.fleet_bands if t == other.id)
        a.event(pg.event.Event(pg.MOUSEBUTTONDOWN, button=1, pos=row.center))
        a.event(pg.event.Event(pg.MOUSEMOTION, pos=band.center))
        a.event(pg.event.Event(pg.MOUSEBUTTONUP, button=1, pos=band.center))
        self.assertEqual(a.world.formation_for(ship.id).id, other.id)

    def test_a_click_selects_and_does_not_move_anything(self):
        a = self.app
        a.set_fleet_view('Ships'); a.render()
        ship = next(s for s in a.fleet_ships() if a.world.formation_for(s.id))
        was = a.world.formation_for(ship.id).id
        row = a.fleet_rows_at[ship.id]
        a.event(pg.event.Event(pg.MOUSEBUTTONDOWN, button=1, pos=row.center))
        a.event(pg.event.Event(pg.MOUSEBUTTONUP, button=1, pos=row.center))
        self.assertEqual(a.world.formation_for(ship.id).id, was)
        self.assertEqual(a.fleet_ship, ship.id)

    def test_the_scrollbar_runs_the_list_end_to_end(self):
        a = self.app
        a.set_fleet_view('Ships'); self.crowd()
        self.assertIsNotNone(a.fleet_bar, 'a list longer than the panel wants a bar')
        track, thumb, span, slide = a.fleet_bar
        self.assertGreater(span, 0)
        a.event(pg.event.Event(pg.MOUSEBUTTONDOWN, button=1, pos=thumb.center))
        self.assertIsNotNone(a.fleet_bar_grab)
        a.event(pg.event.Event(pg.MOUSEMOTION, pos=(thumb.centerx, track.bottom)))
        self.assertEqual(a.fleet_scroll, span, 'the thumb should reach the end')
        a.event(pg.event.Event(pg.MOUSEBUTTONUP, button=1, pos=(thumb.centerx, track.bottom)))
        self.assertIsNone(a.fleet_bar_grab)
        a.render()
        track, thumb, span, slide = a.fleet_bar
        a.event(pg.event.Event(pg.MOUSEBUTTONDOWN, button=1, pos=thumb.center))
        a.event(pg.event.Event(pg.MOUSEMOTION, pos=(thumb.centerx, track.y)))
        self.assertEqual(a.fleet_scroll, 0, 'and come back to the top')
        a.event(pg.event.Event(pg.MOUSEBUTTONUP, button=1, pos=(thumb.centerx, track.y)))

    def muster(self, extra=20):
        """Enough officers on the list that it cannot fit the panel.

        The same reason `crowd` exists, one list over: a realm's
        officer corps is sized by the fleet it has to find captains
        for, and the fleet is rolled now rather than fixed. A navy
        dealt a short hand musters a list that fits the panel, which
        wants no scrollbar.
        """
        a = self.app
        for _ in range(extra):
            a.world.raise_officer(a.world.me)
        a.render()

    def test_the_officers_list_has_a_bar_too(self):
        a = self.app
        a.set_fleet_view('Officers'); self.muster()
        self.assertIsNotNone(a.fleet_bar)

    def test_grabbing_the_bar_never_drags_a_ship(self):
        a = self.app
        a.set_fleet_view('Ships'); self.crowd()
        track, thumb, span, slide = a.fleet_bar
        a.event(pg.event.Event(pg.MOUSEBUTTONDOWN, button=1, pos=thumb.center))
        self.assertIsNone(a.fleet_drag)

    def test_a_ship_can_be_moved_by_button(self):
        a = self.app
        a.set_fleet_view('Ships'); a.render()
        ship = next(s for s in a.fleet_ships() if a.world.formation_for(s.id))
        was = a.world.formation_for(ship.id)
        other = next(f for f in a.world.formations
                     if f.side == 'Blue' and f.kind == 'Task force' and f.id != was.id)
        a.begin_transfer(ship.id)
        a.render()
        a.transfer_to(other.id)
        self.assertEqual(a.world.formation_for(ship.id).id, other.id)
        self.assertIsNone(a.fleet_transfer)

    def test_a_ship_can_be_detached_or_given_a_new_force_by_button(self):
        a = self.app
        a.set_fleet_view('Ships'); a.render()
        ship = next(s for s in a.fleet_ships() if a.world.formation_for(s.id))
        a.begin_transfer(ship.id); a.render(); a.transfer_detach()
        self.assertIsNone(a.world.formation_for(ship.id))
        before = len(a.world.formations)
        a.render(); a.begin_transfer(ship.id); a.render(); a.transfer_to_new()
        self.assertEqual(len(a.world.formations), before+1)
        self.assertEqual(a.world.formation_for(ship.id).members, [ship.id])

    def test_a_ship_can_raise_a_new_task_force(self):
        a = self.app
        a.set_fleet_view('Ships'); a.render()
        ship = next(s for s in a.fleet_ships() if a.world.formation_for(s.id))
        before = len(a.world.formations)
        a.fleet_ship = ship.id
        a.new_force_from_selection()
        self.assertEqual(len(a.world.formations), before+1)
        self.assertEqual(a.world.formation_for(ship.id).members, [ship.id])

    def test_appointing_a_captain_from_the_screen(self):
        a = self.app
        a.set_fleet_view('Ships'); a.render()
        ship = next(s for s in a.fleet_ships() if a.world.ship_officer(s.id))
        a.begin_appointment(ship.id); a.render()
        ranked = appraisal.best_for(a.world, ship.kind)
        pick = next(o for _, o, _ in ranked
                    if a.world.ship_officer(ship.id).id != o.id)
        a.appoint_from_fleet(pick.id, ship.id)
        self.assertEqual(a.world.ship_officer(ship.id).id, pick.id)
        self.assertIsNone(a.fleet_appoint)

    def test_a_record_says_what_she_did_not_merely_where_she_was(self):
        """A kill is shown against the action it happened in.

        The record used to list the names of the battles and nothing else,
        so finding out whether this ship actually sank anything in one
        meant opening the report and working backwards.
        """
        a = self.app
        blue = next(s for s in a.world.ships if s.side == 'Blue' and not s.convoy)
        red = next(s for s in a.world.ships if s.side == 'Red' and not s.convoy)
        red.x, red.y = blue.x, blue.y
        battle = a.world.commit(blue, red)
        a.world.tick(1)
        book = a.world.chronicle.dossiers[blue.id]
        book['kills'].append({'time': battle.started, 'victim': red.name,
                              'kind': red.kind, 'side': 'Red',
                              'place': 'off the Head'})
        if battle.name not in book['battles']:
            book['battles'].append(battle.name)
        rows = a.ship_actions(blue.id, book)
        named = {title: took for title, _, took in rows}
        self.assertIn(battle.name, named)
        self.assertEqual([k['victim'] for k in named[battle.name]], [red.name])
        self.assertIn(red.name, a.kill_phrase(named[battle.name][0]))

    def test_an_officers_record_says_what_his_ship_did(self):
        a = self.app
        blue = next(s for s in a.world.ships if s.side == 'Blue' and not s.convoy)
        red = next(s for s in a.world.ships if s.side == 'Red' and not s.convoy)
        red.x, red.y = blue.x, blue.y
        battle = a.world.commit(blue, red)
        a.world.tick(1)
        captain = a.world.ship_officer(blue.id)
        a.world.chronicle.dossiers[blue.id]['kills'].append(
            {'time': battle.started, 'victim': red.name, 'kind': red.kind,
             'side': 'Red', 'place': 'off the Head'})
        if battle.name not in captain.battles:
            captain.battles.append(battle.name)
        rows = a.officer_actions(captain)
        hit = next((row for row in rows if row[0] == battle.name), None)
        self.assertIsNotNone(hit)
        self.assertEqual([k['victim'] for k in hit[2]], [red.name])
        self.assertEqual(hit[3], blue.name, 'the ship he had at the time')


if __name__ == '__main__':
    unittest.main()
