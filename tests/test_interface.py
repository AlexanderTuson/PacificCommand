import os
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'
import unittest
import pygame as pg
from main import App
from simulation import WIDTH, HEIGHT, World, Plane, Ship


class InterfaceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.app=App()

    @classmethod
    def tearDownClass(cls):pg.quit()

    def setUp(self):
        a=self.app;a.screen=pg.display.set_mode((1440,900))
        a.world=World();a.init_panels();a.init_command_ui();a.selected=[];a.help=False
        a.mode='Select';a.tab='Fleet';a.scroll=0;a.reset_view();a.layout();a.render()

    def test_intro_button_and_command_clicks(self):
        a=self.app;a.help=True;a.render()
        a.event(pg.event.Event(pg.MOUSEBUTTONDOWN,button=1,pos=a.buttons[-1][0].center))
        self.assertFalse(a.help)
        s=next(s for s in a.world.ships if s.side=='Blue')
        a.choose([s.id]);a.render()
        a.event(pg.event.Event(pg.MOUSEBUTTONDOWN,button=3,pos=a.world_to_screen(50,70)))
        self.assertEqual(s.order,'Move')
        # A click lands on a whole pixel, so the order carries the rounding.
        self.assertAlmostEqual(s.destination[0],50,delta=1.0)

    def test_enemy_cannot_be_given_hold_orders(self):
        a=self.app;s=next(s for s in a.world.ships if s.side=='Red')
        s.order='Move';a.choose([s.id]);a.hold()
        self.assertEqual(s.order,'Move')

    def test_left_drag_pans_without_issuing_pending_order(self):
        a=self.app;a.help=False;a.reset_view();a.layout()
        s=next(s for s in a.world.ships if s.side=='Blue')
        a.choose([s.id]);a.mode='Move';before=s.destination
        start=a.world_to_screen(s.x,s.y);end=(start[0]+50,start[1]+25)
        pg.key.set_mods(0)
        a.event(pg.event.Event(pg.MOUSEBUTTONDOWN,button=1,pos=start))
        a.event(pg.event.Event(pg.MOUSEMOTION,pos=end))
        a.event(pg.event.Event(pg.MOUSEBUTTONUP,button=1,pos=end))
        self.assertLess(a.center[0],WIDTH/2)
        self.assertLess(a.center[1],HEIGHT/2)
        self.assertEqual(s.destination,before)
        self.assertEqual(a.mode,'Move')
        self.assertEqual(a.selected,[s.id])
        self.assertIsNone(a.pan)
        a.reset_view();a.mode='Select';a.layout()

    def test_shift_drag_selects_and_plain_click_still_selects(self):
        a=self.app;a.help=False;a.mode='Select';a.reset_view();a.layout()
        s=next(s for s in a.world.ships if s.side=='Blue')
        x,y=a.world_to_screen(s.x,s.y)
        pg.key.set_mods(pg.KMOD_SHIFT)
        try:
            a.event(pg.event.Event(pg.MOUSEBUTTONDOWN,button=1,pos=(x-12,y-12)))
            a.event(pg.event.Event(pg.MOUSEMOTION,pos=(x+12,y+12)))
            a.event(pg.event.Event(pg.MOUSEBUTTONUP,button=1,pos=(x+12,y+12)))
        finally:pg.key.set_mods(0)
        self.assertIn(s.id,a.selected)
        self.assertEqual(a.center,[WIDTH/2,HEIGHT/2])
        a.selected=[];a.unit_view=True
        a.event(pg.event.Event(pg.MOUSEBUTTONDOWN,button=1,pos=(x,y)))
        a.event(pg.event.Event(pg.MOUSEBUTTONUP,button=1,pos=(x,y)))
        self.assertEqual(a.selected,[s.id])




    def test_box_tool_selects_without_shift_and_without_panning(self):
        a=self.app;s=a.world.ships[0];a.tab='Fleet';a.drag_tool='Box'
        x,y=a.world_to_screen(s.x,s.y);pg.key.set_mods(0)
        a.event(pg.event.Event(pg.MOUSEBUTTONDOWN,button=1,pos=(x-12,y-12)))
        a.event(pg.event.Event(pg.MOUSEMOTION,pos=(x+12,y+12)))
        a.event(pg.event.Event(pg.MOUSEBUTTONUP,button=1,pos=(x+12,y+12)))
        self.assertIn(s.id,a.selected)
        self.assertEqual(a.center,[WIDTH/2,HEIGHT/2])

    def test_enemy_health_and_full_build_queue_render(self):
        a=self.app;enemy=next(s for s in a.world.ships if s.side=='Red')
        enemy.x,enemy.y=a.world.ships[0].x+5,a.world.ships[0].y
        a.world.detect();enemy.hp/=2;a.choose([enemy.id]);a.render()
        base=next(i for i in a.world.islands if i.side=='Blue' and i.main)
        a.world.money['Blue']=10000
        for _ in range(6):a.world.purchase('Blue',base.id,'DD')
        a.open_build(base.id);a.render()
        for rect,fn in a.buttons:self.assertLessEqual(rect.bottom,a.h)
        a.setup_open=True;a.render()
        for rect,fn in a.setup_buttons:self.assertLessEqual(rect.bottom,a.h)

    def test_enemy_inspector_uses_last_known_health_and_reports_losses(self):
        from unittest.mock import patch
        a=self.app;enemy=next(s for s in a.world.ships if s.side=='Red' and s.kind=='DD')
        enemy.x,enemy.y=a.world.ships[0].x+5,a.world.ships[0].y
        enemy.hp=40;a.world.detect()
        enemy.x,enemy.y=WIDTH,0;enemy.hp=10;a.world.time+=5;a.world.detect()
        a.choose([enemy.id])
        with patch.object(a,'text') as rendered:
            a.render()
            lines=[str(call.args[0]) for call in rendered.call_args_list]
        # Hull strength varies a little from ship to ship, so read it off the ship.
        self.assertTrue(any(f'Health: 40 / {enemy.max_hp}' in line for line in lines))
        self.assertTrue(any('Last seen 5 minutes' in line for line in lines))
        a.world.damage(enemy,999)
        with patch.object(a,'text') as rendered:
            a.render()
            lines=[str(call.args[0]) for call in rendered.call_args_list]
        self.assertIn('Destroyed / health 0%',lines)

    def test_all_panels_render_at_supported_sizes(self):
        a=self.app;a.help=False
        for size in [(1440,900),(1180,850),(1180,800)]:
            a.screen=pg.display.set_mode(size);a.layout()
            for tab in ['Fleet','Bases','Build','Records','Battles']:
                a.change_tab(tab)
                for entity in [a.world.ships[0],a.world.ships[6],a.world.islands[0]]:
                    a.choose([entity.id]);a.change_tab(tab);a.render()
                    for rect,fn in a.buttons:
                        self.assertLessEqual(rect.bottom,a.h)
                        self.assertLessEqual(rect.right,a.w)

    def test_a_big_task_force_keeps_its_orders_on_screen(self):
        """Set flagship and Flag officer… must stay inside the panel.

        A dozen-ship force used to push the bottom two rows of buttons off
        the end of the desk — under the taskbar on a maximised window — so
        a new fleet could not be given a flagship or an admiral at all.
        """
        a=self.app;w=a.world
        f=next(v for v in w.formations if v.side=='Blue' and v.kind=='Task force')
        for s in w.ships:
            if s.side=='Blue' and s.alive and not s.convoy and s.id not in f.members:
                w.assign_member(f,s.id,gather=False)
        self.assertGreater(len(w.members(f)),9)
        for size in [(1920,1032),(1536,826),(1440,900),(1180,850),(1180,800)]:
            a.screen=pg.display.set_mode(size);a.layout()
            a.choose_formation(f);a.force_scroll=0;a.render()
            for rect,fn in a.buttons:
                if rect.left>=a.panel.left:
                    self.assertLessEqual(rect.bottom,a.panel.bottom,
                                         f'a control runs off the desk at {size}')
            # And both forms are still reachable from the panel. The handler
            # is read rather than called: the same row holds Delete force.
            reached={name for rect,fn in a.buttons if rect.left>=a.panel.left
                     for name in fn.__code__.co_names
                     if name in ('open_flag_form','open_admiral_form')}
            self.assertEqual(reached,{'open_flag_form','open_admiral_form'},
                             f'the flag controls are unreachable at {size}')

    def test_a_harbour_in_a_multiple_selection_does_not_crash_the_panel(self):
        """Shift-clicking one of your own harbours used to kill the game.

        The inspector's summary line asked every selected unit for its
        spec, which a harbour has not got, and it ran on the next frame —
        so the exception came out of render() and took the process down.
        """
        a=self.app;w=a.world
        base=next(i for i in w.islands if i.side=='Blue' and not i.landlocked)
        other=next(i for i in w.islands if i.side=='Blue' and i is not base)
        ship=next(s for s in w.ships if s.side=='Blue' and s.alive and not s.convoy)
        for ids in ([base.id,ship.id],[base.id,other.id],
                    [base.id,other.id,ship.id]):
            a.choose(ids);a.selected=ids
            for tab in ('Bases','Fleet','Build','Records','Battles'):
                a.tab=tab
                with self.subTest(ids=len(ids),tab=tab):
                    a.render()
        # And the same selection reached by shift-clicking the chart.
        a.choose([ship.id])
        a.click_shift=True
        a.selected.append(base.id)
        a.tab='Bases';a.render()
        self.assertIn(base.id,a.selected)

    def test_strategic_click_selects_persistent_formation(self):
        a=self.app;f=next(f for f in a.world.formations if f.side=='Blue' and f.kind=='Task force')
        a.choose_formation(f);a.render()
        pos=a.world_to_screen(*a.world.formation_position(f))
        a.event(pg.event.Event(pg.MOUSEBUTTONDOWN,button=1,pos=pos))
        a.event(pg.event.Event(pg.MOUSEBUTTONUP,button=1,pos=pos))
        self.assertEqual(a.selected_formation,f.id)
        self.assertEqual(set(a.selected),set(f.members))
        a.mode='Move';a.issue([450,300])
        self.assertEqual(a.selected_formation,f.id)
        self.assertTrue(all(a.world.formation_for(uid)==f for uid in f.members))

    def test_battle_archive_and_report_modal(self):
        a=self.app;w=a.world
        blue=w.ships[0];red=next(s for s in w.ships if s.side=='Red')
        battle=w.commit(blue,red);w.damage(red,999);w.finish_battle(battle)
        w.battle_notice=None
        a.tab='Records';a.record_mode='Battles';a.render()
        a.open_report(battle);a.render()
        self.assertTrue(a.paused)
        self.assertEqual(a.report_battle,battle.id)
        self.assertTrue(a.modal_buttons)
        for rect,fn in a.modal_buttons:self.assertLessEqual(rect.bottom,a.h)

    def test_assign_ship_to_existing_force_without_detaching_first(self):
        a=self.app;s=a.world.ships[0];old=a.world.formation_for(s.id)
        target=next(f for f in a.world.formations if f.side=='Blue' and f.kind=='Task force' and f!=old)
        a.choose([s.id]);a.unit_view=True;a.open_ship_assignment();a.render()
        self.assertEqual(a.assign_ships,[s.id])
        a.assign_selected_ships(target)
        self.assertNotIn(s.id,old.members)
        self.assertIn(s.id,target.members)
        self.assertEqual(a.selected_formation,target.id)
        self.assertIsNone(a.assign_ships)

    def test_roster_explicit_add_and_remove_buttons(self):
        a=self.app;f=next(f for f in a.world.formations if f.side=='Blue' and f.kind=='Task force')
        s=next(s for s in a.world.ships if s.side=='Blue' and s.id not in f.members)
        a.choose_formation(f);a.edit_roster();a.toggle_member(f,s.id);a.render()
        self.assertIn(s.id,f.members);self.assertIn('added',a.roster_note)
        a.toggle_member(f,s.id);self.assertIsNone(a.world.formation_for(s.id))
        self.assertIn('independent',a.roster_note)
        for rect,fn in a.modal_buttons:self.assertLessEqual(rect.bottom,a.h)

    def test_assignment_cancel_keeps_original_group(self):
        a=self.app;s=a.world.ships[0];original=a.world.formation_for(s.id)
        a.choose([s.id]);a.open_ship_assignment()
        a.command_event(pg.event.Event(pg.KEYDOWN,key=pg.K_ESCAPE))
        self.assertIsNone(a.assign_ships)
        self.assertEqual(a.world.formation_for(s.id),original)


if __name__=='__main__':unittest.main()
