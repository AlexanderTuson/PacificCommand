"""The map editor: draw the rivers and roads yourself.

The generator lays down a workable map. This is for when you want your own.
Turn the editor on, pick a tool, and click along the chart; the stroke goes
down where you put it and the island it was drawn on stops being generated,
so what you see from then on is your work and not a mixture of the two.

Everything is kept in map_ink.json beside the game and keyed to the map seed,
which never changes, so a map drawn once stays drawn.

Nothing here touches the ground itself — the coastlines, the hills, the
biomes, the provinces and the harbours are all still computed. Only what is
drawn on top of the ground is yours.
"""
import math
import pygame as pg

from geography import load_ink
from mapink import RIVER, ROAD, island_under

TOOLS = (RIVER, ROAD)
TOOL_LABEL = {RIVER: 'River', ROAD: 'Road'}
INK_RIVER = (74, 148, 206)
INK_ROAD = (196, 172, 124)
INK_GUIDE = (255, 214, 92)


class MapEditor:
    """Chart-drawing controls, mixed into the App."""

    def init_map_editor(self):
        self.ink_mode = False
        self.ink_tool = ROAD
        self.ink_erase = False
        self.stroke = []
        self.confirm_blank = False
        self.confirm_restore = False
        self.ink_press = None
        self.ink_dragged = False
        self.ink = load_ink()

    # -- turning it on and off -------------------------------------------

    def toggle_ink_mode(self):
        self.ink_mode = not self.ink_mode
        self.stroke = []
        self.clear_confirm()
        if self.ink_mode:
            self.paused = True
            self.message('Map editor. Click to lay points, right-click to finish '
                         'the line. Drag or use the arrow keys to pan.')
        else:
            self.commit_ink()

    def set_ink_tool(self, tool):
        self.finish_stroke()
        self.ink_tool = tool
        self.ink_erase = False
        self.clear_confirm()

    def toggle_ink_erase(self):
        self.finish_stroke()
        self.ink_erase = not self.ink_erase
        self.clear_confirm()

    def clear_confirm(self):
        """Any other action cancels a pending whole-map confirmation."""
        self.confirm_blank = False
        self.confirm_restore = False

    # -- the drawing itself ----------------------------------------------

    def ink_click(self, point):
        """A left-click on the chart while the editor is open."""
        board = self.world.board
        self.clear_confirm()
        if self.ink_erase:
            gone = self.ink.erase_near(point[0], point[1])
            if gone:
                self.rebake_ink()
                self.message(f'{TOOL_LABEL[gone]} erased.')
            else:
                self.message('Nothing drawn close enough to erase.')
            return
        self.stroke.append([point[0], point[1]])

    def finish_stroke(self):
        """Close off the line being drawn and put it on the map."""
        if len(self.stroke) < 2:
            self.stroke = []
            return False
        board = self.world.board
        land_id = island_under(board, *self.stroke[0])
        if land_id is None:
            self.message('That line is not on an island. Discarded.')
            self.stroke = []
            return False
        kind = self.ink_tool
        self.ink.add_stroke(kind, self.stroke, land_id)
        self.stroke = []
        self.rebake_ink()
        name = next((l.get('name', 'the island') for l in board.land
                     if l['id'] == land_id), 'the island')
        rivers, roads = self.ink.count(land_id)[:2]
        self.message(f'{TOOL_LABEL[kind]} drawn on {name} — now {roads} roads '
                     f'and {rivers} rivers, all yours.')
        return True

    def cancel_stroke(self):
        if self.stroke:
            self.stroke = []
            return True
        return False

    def undo_ink(self):
        if self.cancel_stroke():
            return
        if self.ink.undo(self.ink_tool):
            self.rebake_ink()
            self.message(f'Last {TOOL_LABEL[self.ink_tool].lower()} removed.')
        else:
            self.message(f'No drawn {TOOL_LABEL[self.ink_tool].lower()} to undo.')

    # -- whole islands ---------------------------------------------------

    def island_at_pointer(self):
        point = self.screen_to_world(getattr(self, 'pointer', self.map.center))
        return island_under(self.world.board, *point)

    def blank_all(self):
        """Clear every island at once, for drawing the whole map yourself.

        Asked twice, because it takes the generated rivers and roads off the
        entire board. Nothing drawn is lost — only generated work goes — and
        Restore all puts it back.
        """
        if not self.confirm_blank:
            self.confirm_blank = True
            self.message('Blank the whole map? Click again to confirm.')
            return
        self.confirm_blank = False
        for land in self.world.board.land:
            self.ink.take(land['id'])
        self.rebake_ink()
        self.message('Whole map cleared. Every island is yours to draw.')

    def restore_all(self):
        """Hand the whole board back to the generator, drawings and all."""
        if not self.confirm_restore:
            self.confirm_restore = True
            self.message('Throw away every drawing and restore the generated '
                         'map? Click again to confirm.')
            return
        self.confirm_restore = False
        for land_id in sorted(self.ink.hand):
            self.ink.restore(land_id)
        self.rebake_ink()
        self.message('Generated map restored everywhere.')

    def blank_island(self):
        """Wipe an island clean so you can draw it from nothing."""
        self.clear_confirm()
        land_id = self.island_at_pointer()
        if land_id is None:
            self.message('Point at an island first.')
            return
        if self.ink.take(land_id):
            self.rebake_ink()
            self.message('Island cleared. Everything on it is yours to draw.')
        else:
            self.message('That island is already yours.')

    def restore_island(self):
        """Give an island back to the generator, drawings and all."""
        self.clear_confirm()
        land_id = self.island_at_pointer()
        if land_id is None:
            self.message('Point at an island first.')
            return
        if self.ink.restore(land_id):
            self.rebake_ink()
            self.message('Island handed back to the generator.')
        else:
            self.message('That island was never yours.')

    # -- putting it on the chart -----------------------------------------

    def rebake_ink(self):
        """Re-lay the drawings and let the chart know its picture is stale."""
        self.world.board.apply_ink(self.ink)
        self.world.assign_deposits(grade=False)
        self.commit_ink()

    def commit_ink(self):
        if self.ink.dirty:
            try:
                self.ink.save()
            except OSError as err:
                self.message(f'Could not write map_ink.json: {err}')

    def save_map(self):
        """Write the drawn map out and say plainly what that means.

        It is saved after every stroke anyway, but a map is a lot of work
        and it should be possible to be told in so many words that the work
        is safe and which campaigns it applies to.
        """
        self.ink.dirty = True
        self.commit_ink()
        rivers, roads = len(self.ink.rivers), len(self.ink.roads)
        self.message(f'Map saved to map_ink.json — {roads} roads and {rivers} '
                     f'rivers over {len(self.ink.hand)} islands. Every campaign '
                     f'on this map now uses it.')

    # -- what you see while editing --------------------------------------

    def draw_ink_bar(self):
        """The editor's own controls, floating over the top of the chart."""
        left, top = self.map.x+10, self.map.y+10
        bar = pg.Rect(left-6, top-6, 560, 118 if self.stroke else 100)
        skin = pg.Surface(bar.size, pg.SRCALPHA)
        skin.fill((7, 18, 28, 232))
        self.screen.blit(skin, bar.topleft)
        pg.draw.rect(self.screen, (120, 150, 170), bar, 1, border_radius=5)
        x = left
        for tool in TOOLS:
            self.button(TOOL_LABEL[tool], x, top, 74, 28,
                        lambda t=tool: self.set_ink_tool(t),
                        self.ink_tool == tool and not self.ink_erase)
            x += 78
        self.button('Erase', x, top, 66, 28, self.toggle_ink_erase, self.ink_erase)
        x += 70
        self.button('Undo', x, top, 62, 28, self.undo_ink)
        x, row = left, top+32
        self.button('Blank island', x, row, 92, 28, self.blank_island)
        x += 96
        self.button('Restore island', x, row, 100, 28, self.restore_island)
        x += 104
        self.button('Sure? Blank all' if self.confirm_blank else 'Blank all',
                    x, row, 112 if self.confirm_blank else 70, 28,
                    self.blank_all, self.confirm_blank)
        x += 116 if self.confirm_blank else 74
        self.button('Sure?' if self.confirm_restore else 'Restore all',
                    x, row, 58 if self.confirm_restore else 82, 28,
                    self.restore_all, self.confirm_restore)
        self.button('Save map', left+326, top, 80, 28, self.save_map)
        self.button('Done', left+410, top, 80, 28, self.toggle_ink_mode, True)
        rivers, roads = len(self.ink.rivers), len(self.ink.roads)
        snapped = getattr(self.world.board.landform, 'snapped', {})
        joined = sum(snapped.values()) if snapped else 0
        self.text(f'{roads} roads / {rivers} rivers drawn, {len(self.ink.hand)} '
                  f'islands yours, {joined} ends snapped together. Drag or arrow '
                  f'keys to pan; saved for every campaign on this map.',
                  left, top+66, 12, (168, 196, 212))
        if self.stroke:
            n = len(self.stroke)
            self.text(f'{n} point{"" if n == 1 else "s"} down — right-click or '
                      f'Enter to finish the line, Esc to discard it.',
                      left, top+84, 12, INK_GUIDE)

    def draw_ink_overlay(self):
        """The line being drawn, and markers on everything already drawn."""
        colour = INK_RIVER if self.ink_tool == RIVER else INK_ROAD
        # Everything the player has drawn gets a small handle, so it is
        # obvious what is yours and what the generator put there.
        for item in self.ink.rivers:
            self._ink_dots(item['path'], INK_RIVER)
        for item in self.ink.roads:
            self._ink_dots(item['path'], INK_ROAD)
        if len(self.stroke) > 1:
            points = [self.world_to_screen(*p) for p in self.stroke]
            pg.draw.lines(self.screen, (10, 24, 36), False, points, 5)
            pg.draw.lines(self.screen, colour, False, points, 3)
        for p in self.stroke:
            sx, sy = self.world_to_screen(*p)
            pg.draw.circle(self.screen, INK_GUIDE, (sx, sy), 4)
            pg.draw.circle(self.screen, (10, 24, 36), (sx, sy), 4, 1)
        if self.stroke and self.map.collidepoint(getattr(self, 'pointer', (0, 0))):
            last = self.world_to_screen(*self.stroke[-1])
            pg.draw.line(self.screen, INK_GUIDE, last, self.pointer, 1)

    def _ink_dots(self, path, colour):
        """A handle at each end of a drawn line, if it is on screen."""
        for p in (path[0], path[-1]):
            sx, sy = self.world_to_screen(*p)
            if self.map.collidepoint(sx, sy):
                pg.draw.circle(self.screen, colour, (sx, sy), 3)
                pg.draw.circle(self.screen, (10, 24, 36), (sx, sy), 3, 1)

    # -- input -----------------------------------------------------------

    def editor_event(self, e):
        """Handle an event while the editor is open. True if it was consumed."""
        if not self.ink_mode or self.help or getattr(self, 'setup_open', False):
            return False
        if e.type == pg.KEYDOWN:
            if e.key == pg.K_ESCAPE:
                if not self.cancel_stroke():
                    self.toggle_ink_mode()
                return True
            if e.key in (pg.K_RETURN, pg.K_KP_ENTER):
                self.finish_stroke()
                return True
            if e.key in (pg.K_z, pg.K_BACKSPACE):
                self.undo_ink()
                return True
            if e.key == pg.K_1:
                self.set_ink_tool(RIVER); return True
            if e.key == pg.K_2:
                self.set_ink_tool(ROAD); return True
            if e.key == pg.K_e:
                self.toggle_ink_erase(); return True
            if e.key == pg.K_s and pg.key.get_mods() & pg.KMOD_CTRL:
                self.save_map(); return True
            # Arrow keys pan, for anyone without a middle mouse button and
            # for nudging the view a little without losing the cursor.
            step = 60/max(.2, self.scale)
            if e.key in (pg.K_LEFT, pg.K_RIGHT, pg.K_UP, pg.K_DOWN):
                dx = -step if e.key == pg.K_LEFT else step if e.key == pg.K_RIGHT else 0
                dy = -step if e.key == pg.K_UP else step if e.key == pg.K_DOWN else 0
                self.pan_chart(dx, dy)
                return True
            return False
        if e.type == pg.MOUSEBUTTONDOWN and self.map.collidepoint(e.pos):
            # The bar's own buttons are dispatched the usual way.
            if any(rect.collidepoint(e.pos) for rect, _fn in self.buttons):
                return False
            if e.button == 1:
                # Held, not acted on yet: a press that turns into a drag is a
                # pan and a press that does not is a point. That way the chart
                # still moves under the pen without a middle mouse button.
                self.ink_press = e.pos
                self.ink_dragged = False
                return True
            if e.button == 3:
                self.finish_stroke()
                return True
        if e.type == pg.MOUSEMOTION:
            self.pointer = e.pos
            if self.ink_press and e.buttons[0]:
                if not self.ink_dragged and math.dist(self.ink_press, e.pos) > 5:
                    self.ink_dragged = True
                if self.ink_dragged:
                    self.pan_chart((self.ink_press[0]-e.pos[0])/self.scale,
                                   (self.ink_press[1]-e.pos[1])/self.scale)
                    self.ink_press = e.pos
                    return True
        if e.type == pg.MOUSEBUTTONUP and e.button == 1 and self.ink_press:
            if not self.ink_dragged and self.map.collidepoint(e.pos):
                self.ink_click(self.screen_to_world(e.pos))
            self.ink_press = None
            self.ink_dragged = False
            return True
        if e.type == pg.MOUSEBUTTONUP and e.button == 3:
            # Swallow the release so the usual handling does not also issue
            # a move order to whatever is selected.
            return self.map.collidepoint(e.pos)
        return False

    def pan_chart(self, dx, dy):
        from simulation import WIDTH, HEIGHT
        self.center[0] = max(0, min(WIDTH, self.center[0]+dx))
        self.center[1] = max(0, min(HEIGHT, self.center[1]+dy))
