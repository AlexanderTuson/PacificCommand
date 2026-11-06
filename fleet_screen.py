"""The fleet at a glance: every ship, every officer, and who should have what.

The command desk is a column 430 pixels wide. It is the right shape for
giving one force an order and the wrong shape for every question that
begins 'which' — which of my destroyers is short a captain, which of these
men has actually sunk anything, which ship was it that fought at Panay.
Answering those meant clicking through a force at a time.

This is the other view: the whole navy laid out at once, a list on the left
and the thing you picked on the right. It gives no orders. It appoints
officers, and it tells you what everybody has done.
"""
import pygame as pg

import appraisal
from simulation import Ship, SPECS, span_days
from panels import stamp

EDGE = (43, 66, 78)
TEXT = (234, 240, 236)
MUTED = (132, 157, 169)
BLUE = (88, 205, 224)
RED = (245, 127, 112)
GOLD = (231, 192, 115)
GREEN = (133, 177, 139)

CLASSES = ('BB', 'CA', 'CL', 'DD', 'AP', 'AK')


class FleetScreen:
    """Mixin on App: the fleet list, the navy list, and the appointments."""

    def init_fleet_screen(self):
        self.fleet_open = False
        self.fleet_view = 'Ships'
        self.fleet_scroll = 0
        self.fleet_ship = None
        self.fleet_officer = None
        self.fleet_filter = 'All'
        self.fleet_appoint = None      # the ship we are choosing a captain for
        self.fleet_transfer = None     # the ship we are choosing a force for
        self.fleet_bar = None          # (track, thumb, span, slide) or None
        self.fleet_bar_grab = None     # where on the thumb it was taken hold of
        self.fleet_drag = None         # a ship being carried to another force
        self.fleet_drag_from = (0, 0)
        self.fleet_drag_pos = (0, 0)
        self.fleet_bands = []          # (rect, formation id) drop targets
        self.fleet_rows_at = {}        # ship id -> the row she is drawn on
        self._fit_cache = {}

    # -- opening and closing ----------------------------------------------

    def open_fleet_screen(self):
        self.fleet_open = True
        self.fleet_scroll = 0
        self.fleet_appoint = None
        self.fleet_transfer = None
        self.fleet_bar_grab = None
        self._fit_cache = {}
        self.paused = True
        if self.fleet_ship is None:
            mine = self.fleet_ships()
            self.fleet_ship = mine[0].id if mine else None

    def close_fleet_screen(self):
        self.fleet_open = False
        self.fleet_appoint = None
        self.fleet_transfer = None

    def set_fleet_view(self, view):
        self.fleet_view = view
        self.fleet_scroll = 0
        self.fleet_appoint = None
        self.fleet_transfer = None

    def set_fleet_filter(self, kind):
        self.fleet_filter = kind
        self.fleet_scroll = 0

    # -- the data ----------------------------------------------------------

    def fleet_ships(self):
        """Every ship of yours, grouped by the force she belongs to."""
        ships = [s for s in self.world.ships
                 if self.world.mine(s.side) and s.alive and not s.convoy]
        order = {f.id: n for n, f in enumerate(self.world.formations)}
        rank = {k: n for n, k in enumerate(CLASSES)}

        def place(s):
            f = self.world.formation_for(s.id)
            return (order.get(f.id, 999) if f else 999,
                    rank.get(s.kind, 9), s.name)
        return sorted(ships, key=place)

    def fleet_officers(self):
        """The navy list, in the order the current filter wants it."""
        pool = [o for o in self.world.officers
                if self.world.mine(o.side) and o.available and not o.flag]
        if self.fleet_filter in CLASSES:
            graded = appraisal.best_for(self.world, self.fleet_filter, pool=pool)
            return [(o, score, why) for score, o, why in graded]
        rows = []
        for o in pool:
            kind, score = appraisal.best_class(self.world, o)
            rows.append((o, score, [f'best suited to a {SPECS[kind][0].lower()}'
                                    if kind else 'unrated']))
        rows.sort(key=lambda row: (-row[1], -row[0].seniority, row[0].id))
        return rows

    def fit_for(self, officer, kind):
        key = (officer.id, kind, len(officer.commands), officer.kills,
               len(officer.battles))
        got = self._fit_cache.get(key)
        if got is None:
            got = self._fit_cache[key] = appraisal.appraise(self.world, officer, kind)
        return got

    # -- what a ship did, in words ----------------------------------------

    def ship_actions(self, ship_id, book):
        """Each engagement with what she actually did in it.

        'Battle in the Kalaotoa Passage' on its own tells you nothing you
        did not already know. What you want to read is that she sank the
        heavy cruiser Chitose in it, and the only way to get that before
        was to open the battle report and work backwards.
        """
        rows = []
        kills = (book or {}).get('kills', [])
        for title in (book or {}).get('battles', []):
            battle = next((b for b in self.world.battles if b.name == title), None)
            if battle is None:
                rows.append((title, None, []))
                continue
            end = battle.ended if battle.ended is not None else self.world.time
            took = [k for k in kills if battle.started <= k['time'] <= end]
            rows.append((title, battle, took))
        # Anything sunk outside a named action still belongs on the record.
        inside = {id(k) for _, b, took in rows for k in took}
        loose = [k for k in kills if id(k) not in inside]
        if loose:
            rows.append((None, None, loose))
        return rows

    def officer_actions(self, officer):
        """Each action he fought, and what the ship he had sank in it."""
        rows = []
        for title in officer.battles:
            battle = next((b for b in self.world.battles if b.name == title), None)
            if battle is None:
                rows.append((title, None, [], None))
                continue
            end = battle.ended if battle.ended is not None else self.world.time
            # Which of his commands he held while it was fought.
            held = next((e for e in officer.commands
                         if e['from'] <= end and (e['to'] is None or e['to'] >= battle.started)),
                        None)
            took = []
            if held is not None:
                book = self.world.chronicle.dossiers.get(held['ship'], {})
                took = [k for k in book.get('kills', [])
                        if battle.started <= k['time'] <= end]
            rows.append((title, battle, took, held['name'] if held else None))
        return rows

    @staticmethod
    def kill_phrase(kill):
        return f"{SPECS.get(kill['kind'],(kill['kind'],))[0].lower()} {kill['victim']}"

    # -- drawing -----------------------------------------------------------

    def fleet_sprite(self, kind, side, length):
        cache = getattr(self, '_fleet_sprites', None)
        if cache is None:
            cache = self._fleet_sprites = {}
        key = (kind, side, length)
        art = cache.get(key)
        if art is None:
            base = self.hull_sprite(kind, side)
            scale = length/max(1, base.get_width())
            art = cache[key] = pg.transform.smoothscale(
                base, (max(6, int(base.get_width()*scale)),
                       max(3, int(base.get_height()*scale))))
        return art

    def draw_fleet_screen(self, r):
        self.text('THE FLEET', r.x+24, r.y+18, 22, GOLD)
        x = r.x+24
        y = r.y+52
        for n, view in enumerate(('Ships', 'Officers')):
            self.button(view, x+n*110, y, 104, 28,
                        lambda v=view: self.set_fleet_view(v),
                        self.fleet_view == view)
        if (self.fleet_view == 'Ships' and self.fleet_appoint is None
                and self.fleet_transfer is None):
            self.button('New task force', x+232, y, 150, 28,
                        self.new_force_from_selection)
        self.button('Close', r.right-124, r.y+16, 100, 30, self.close_fleet_screen)
        split = r.x+int(r.w*.56)
        top = y+40
        # The list leaves a lane on its right for the scrollbar.
        lw = split-r.x-44-self.BAR_WIDTH-8
        self.fleet_bar = None
        if self.fleet_transfer is not None:
            self.draw_transfer_list(r, r.x+24, top, lw)
        elif self.fleet_appoint is not None:
            self.draw_appointment_list(r, r.x+24, top, lw)
        elif self.fleet_view == 'Ships':
            self.draw_fleet_list(r, r.x+24, top, lw)
        else:
            self.draw_navy_list(r, r.x+24, top, lw)
        pg.draw.line(self.screen, EDGE, (split-8, r.y+46), (split-8, r.bottom-20))
        detail = split+8
        width = r.right-detail-24
        if self.fleet_view == 'Ships' or self.fleet_appoint is not None:
            self.draw_ship_detail(r, detail, r.y+52, width)
        else:
            self.draw_officer_detail(r, detail, r.y+52, width)

    def fleet_rows(self, r, top, step):
        return max(3, (r.bottom-28-top)//step)

    # -- the scrollbar -----------------------------------------------------

    BAR_WIDTH = 9

    def draw_scrollbar(self, x, y, height, total, shown):
        """A real bar beside the list: it shows how much more there is.

        A wheel alone tells you nothing about where you are or how much is
        below you, and on a list of forty hulls that matters.
        """
        self.fleet_bar = None
        if total <= shown or height < 40:
            return
        track = pg.Rect(x, y, self.BAR_WIDTH, height)
        pg.draw.rect(self.screen, (23, 36, 46), track, border_radius=4)
        span = max(1, total-shown)
        deep = max(26, int(height*shown/total))
        slide = height-deep
        at = min(1.0, max(0.0, self.fleet_scroll/span))
        thumb = pg.Rect(x, y+int(slide*at), self.BAR_WIDTH, deep)
        held = self.fleet_bar_grab is not None
        pg.draw.rect(self.screen, BLUE if held else (66, 96, 112), thumb,
                     border_radius=4)
        self.fleet_bar = (track, thumb, span, slide)

    def scrollbar_press(self, pos):
        """Grab the thumb, or page by clicking the track above or below it."""
        if not self.fleet_bar:
            return False
        track, thumb, span, slide = self.fleet_bar
        if thumb.collidepoint(pos):
            self.fleet_bar_grab = pos[1]-thumb.y
            return True
        if track.collidepoint(pos):
            self.fleet_scroll = max(0, min(span, self.fleet_scroll
                                           + (6 if pos[1] > thumb.y else -6)))
            return True
        return False

    def scrollbar_drag(self, pos):
        if self.fleet_bar_grab is None or not self.fleet_bar:
            return
        track, thumb, span, slide = self.fleet_bar
        if slide <= 0:
            return
        at = (pos[1]-self.fleet_bar_grab-track.y)/slide
        self.fleet_scroll = max(0, min(span, int(round(span*at))))

    def fleet_lines(self):
        """The list as drawn: every task force, then the ships in each.

        Driven off the formation list rather than off the ships, so a force
        that has lost everything still appears — it is a command that
        exists and can be given ships again, and a list that hid it was a
        list you could not use to put it back together.
        """
        held = {}
        for s in self.fleet_ships():
            f = self.world.formation_for(s.id)
            held.setdefault(f.id if f else None, []).append(s)
        lines = []
        for f in self.world.formations:
            if not self.world.mine(f.side) or f.kind != 'Task force':
                continue
            lines.append(('head', f))
            mine = held.get(f.id, [])
            for s in mine:
                lines.append(('ship', s))
            if not mine:
                lines.append(('empty', f))
        loose = held.get(None, [])
        if loose:
            lines.append(('head', None))
            for s in loose:
                lines.append(('ship', s))
        lines.append(('new', None))
        return lines

    def draw_fleet_list(self, r, x, y, w):
        # Laid out against the bottom of the panel rather than to a row
        # count: the force headings are part of the list, and counting only
        # the ships ran the last two off the end of the card.
        lines = self.fleet_lines()
        ships = [s for kind, s in lines if kind == 'ship']
        floor = r.bottom-26
        self.fleet_scroll = max(0, min(self.fleet_scroll,
                                       max(0, len(lines)-(floor-y-22)//34)))
        self.fleet_list_rect = pg.Rect(x, y, w, floor-y)
        vacant = sum(1 for s in ships if self.world.ship_officer(s.id) is None)
        head = f'{len(ships)} ships'+(f'  •  {vacant} without a captain' if vacant else '')
        self.text(head, x, y, 12, GOLD if vacant else MUTED)
        corner = (x+w-96, y)
        y += 22
        shown = 0
        drawn = 0
        self.fleet_bands = []
        band = None
        bar_top = y
        for kind, item in lines[self.fleet_scroll:]:
            height = {'head': 22, 'ship': 34, 'empty': 24, 'new': 40}[kind]
            if y+height > floor:
                break
            drawn += 1
            if kind in ('head', 'new'):
                if band is not None:
                    band[0].height = y-band[0].y
                target = item.id if kind == 'head' and item is not None else (
                    'new' if kind == 'new' else None)
                band = [pg.Rect(x, y, w, height), target]
                self.fleet_bands.append(band)
            if kind == 'head':
                name = item.name if item is not None else 'Independent'
                self.text(self.compact(name.upper(), w-70), x, y+5, 12, BLUE)
                if item is not None:
                    count = sum(1 for k, v in lines if k == 'ship'
                                and self.world.formation_for(v.id)
                                and self.world.formation_for(v.id).id == item.id)
                    self.text(f'{count}', x+w-24, y+5, 12, MUTED)
            elif kind == 'empty':
                self.text('    no ships — drag one here', x, y+4, 12, MUTED)
            elif kind == 'new':
                zone = pg.Rect(x, y+4, w, 30)
                live = self.fleet_drag is not None
                pg.draw.rect(self.screen, (26, 46, 40) if live else (21, 33, 43),
                             zone, border_radius=4)
                pg.draw.rect(self.screen, GREEN if live else EDGE, zone, 1,
                             border_radius=4)
                # A plain '+', not the fullwidth one: the interface font has
                # no glyph for that and draws it as an empty box.
                self.text('+   raise a new task force'
                          + ('' if live else ' — drag a ship here, or use the button'),
                          x+10, y+11, 12, GREEN if live else MUTED)
            else:
                self.draw_fleet_row(item, x, y, w)
                shown += 1
            y += height
        if band is not None:
            band[0].height = max(band[0].height, y-band[0].y)
        seen = sum(1 for k, _ in lines[:self.fleet_scroll] if k == 'ship')
        if shown < len(ships):
            self.text(f'{seen+1}–{seen+shown} of {len(ships)}', *corner, 12, MUTED)
        self.draw_scrollbar(x+w+8, bar_top, floor-bar_top, len(lines), drawn)
        self.highlight_drop()

    def draw_fleet_row(self, s, x, y, w):
        row = pg.Rect(x, y, w, 31)
        chosen = s.id == self.fleet_ship
        if chosen:
            pg.draw.rect(self.screen, (30, 57, 68), row, border_radius=4)
            pg.draw.rect(self.screen, BLUE, row, 1, border_radius=4)
        art = self.fleet_sprite(s.kind, s.side, 44)
        self.screen.blit(art, art.get_rect(center=(x+28, y+15)))
        health = s.hp/s.max_hp
        shade = RED if health < .4 else GOLD if health < .8 else TEXT
        self.text(s.kind, x+58, y+8, 12, MUTED)
        self.text(self.compact(s.name, 112), x+84, y+7, 14, shade)
        self.text(f'{health:.0%}', x+202, y+8, 12, shade)
        captain = self.world.ship_officer(s.id)
        if captain is None:
            self.text('NO CAPTAIN', x+244, y+8, 12, GOLD)
        else:
            self.text(self.compact(captain.listing, w-256), x+244, y+8, 12, MUTED)
        self.buttons.append((row, lambda i=s.id: self.pick_fleet_ship(i)))
        self.fleet_rows_at[s.id] = row

    def pick_fleet_ship(self, ship_id):
        self.fleet_ship = ship_id
        self.fleet_appoint = None

    # -- moving ships between forces ---------------------------------------

    def drop_target(self, pos):
        """The force band under the pointer, if any."""
        for rect, target in getattr(self, 'fleet_bands', ()):
            if rect.collidepoint(pos):
                return target
        return None

    def highlight_drop(self):
        """Outline the force a dragged ship would land in, and draw her."""
        if self.fleet_drag is None:
            return
        target = self.drop_target(self.fleet_drag_pos)
        for rect, where in getattr(self, 'fleet_bands', ()):
            if where == target and where != 'new':
                pg.draw.rect(self.screen, GREEN, rect, 2, border_radius=5)
        s = self.world.entity(self.fleet_drag)
        if not isinstance(s, Ship):
            return
        px, py = self.fleet_drag_pos
        art = self.fleet_sprite(s.kind, s.side, 44)
        art = art.copy()
        art.set_alpha(210)
        self.screen.blit(art, art.get_rect(center=(px+26, py)))
        self.text(s.name, px+54, py-8, 14, GOLD)

    def carry_ship(self, ship_id, pos):
        self.fleet_drag = ship_id
        self.fleet_drag_from = pos
        self.fleet_drag_pos = pos

    def drop_ship(self, pos):
        """Let go: reassign if she was actually carried somewhere else."""
        ship_id, self.fleet_drag = self.fleet_drag, None
        if ship_id is None:
            return
        moved = abs(pos[0]-self.fleet_drag_from[0])+abs(pos[1]-self.fleet_drag_from[1])
        if moved < 8:
            return                      # a click, not a drag
        s = self.world.entity(ship_id)
        if not isinstance(s, Ship):
            return
        if not getattr(self, 'fleet_list_rect', pg.Rect(0, 0, 0, 0)).collidepoint(pos):
            return                      # let go off the list: no decision made
        target = self.drop_target(pos)
        now = self.world.formation_for(ship_id)
        if target == 'new':
            f = self.world.make_formation([ship_id])
            if f is not None:
                self.message(f'{s.name} raises {f.name}.')
            return
        if target is None:
            if now is not None:
                self.world.detach(ship_id)
                self.message(f'{s.name} detached from {now.name}; '
                             'she holds her present orders.')
            return
        if now is not None and now.id == target:
            return
        f = next((v for v in self.world.formations if v.id == target), None)
        if f is None:
            return
        if self.world.assign_member(f, ship_id):
            self.message(f'{s.name} joins {f.name}.')
        else:
            self.message(f'{s.name} cannot join {f.name}.')

    def begin_transfer(self, ship_id):
        self.fleet_transfer = ship_id
        self.fleet_ship = ship_id
        self.fleet_scroll = 0

    def draw_transfer_list(self, r, x, y, w):
        """Move a ship by picking her new force off a list.

        The same job as dragging her, for when dragging is not what you
        want — it names every force, says what is in each, and marks the
        one she is in now.
        """
        s = self.world.entity(self.fleet_transfer)
        if not isinstance(s, Ship):
            self.fleet_transfer = None
            return
        self.text(self.compact(f'WHERE DOES {s.name.upper()} GO?', w), x, y, 14, GOLD)
        y += 20
        self.text('She keeps her present orders until the force gives her new ones.',
                  x, y, 12, MUTED)
        y += 22
        here = self.world.formation_for(s.id)
        forces = [f for f in self.world.formations
                  if self.world.mine(f.side) and f.kind == 'Task force']
        step = 42
        per = max(3, (r.bottom-62-y)//step-1)
        self.fleet_scroll = max(0, min(self.fleet_scroll, max(0, len(forces)-per)))
        self.draw_scrollbar(x+w+8, y, r.bottom-62-y, len(forces)+1, per+1)
        for f in forces[self.fleet_scroll:self.fleet_scroll+per]:
            crew = self.world.members(f)
            mine = here is not None and f.id == here.id
            row = pg.Rect(x, y, w, 38)
            pg.draw.rect(self.screen, (30, 57, 68) if mine else (23, 40, 51),
                         row, border_radius=4)
            pg.draw.rect(self.screen, GOLD if mine else EDGE, row, 1, border_radius=4)
            self.text(self.compact(f.name+('  — she is here' if mine else ''), w-80),
                      x+9, y+4, 14, GOLD if mine else TEXT)
            kinds = ' '.join(f'{sum(1 for u in crew if u.kind == k)}×{k}'
                             for k in CLASSES
                             if any(u.kind == k for u in crew)) or 'no ships'
            self.text(self.compact(f'{f.mission}  —  {kinds}', w-80), x+9, y+21, 12, MUTED)
            if not mine:
                self.buttons.append((row, lambda i=f.id: self.transfer_to(i)))
            y += step
        self.button('+   Raise a new task force for her', x, y, w, 30,
                    self.transfer_to_new)
        self.button('Cancel', x, r.bottom-50, 120, 28,
                    lambda: setattr(self, 'fleet_transfer', None))
        if here is not None:
            self.button('Detach — no force', x+130, r.bottom-50, 180, 28,
                        self.transfer_detach)

    def transfer_to(self, force_id):
        s = self.world.entity(self.fleet_transfer)
        f = next((v for v in self.world.formations if v.id == force_id), None)
        if isinstance(s, Ship) and f is not None:
            self.message(f'{s.name} joins {f.name}.'
                         if self.world.assign_member(f, s.id)
                         else f'{s.name} cannot join {f.name}.')
        self.fleet_transfer = None
        self.fleet_scroll = 0

    def transfer_to_new(self):
        s = self.world.entity(self.fleet_transfer)
        if isinstance(s, Ship):
            f = self.world.make_formation([s.id])
            if f is not None:
                self.message(f'{s.name} raises {f.name}.')
        self.fleet_transfer = None
        self.fleet_scroll = 0

    def transfer_detach(self):
        s = self.world.entity(self.fleet_transfer)
        if isinstance(s, Ship):
            self.world.detach(s.id)
            self.message(f'{s.name} detached; she holds her present orders.')
        self.fleet_transfer = None
        self.fleet_scroll = 0

    def new_force_from_selection(self):
        s = self.world.entity(self.fleet_ship)
        if not isinstance(s, Ship):
            self.message('Pick a ship first; a task force needs one to exist.')
            return
        f = self.world.make_formation([s.id])
        if f is not None:
            self.message(f'{s.name} raises {f.name}.')

    def draw_navy_list(self, r, x, y, w):
        rows = self.fleet_officers()
        step = 46
        self.text('SUITED TO', x, y+3, 12, MUTED)
        choices = ('All',)+CLASSES
        bw = (w-62)//len(choices)
        for n, kind in enumerate(choices):
            self.button(kind, x+62+n*bw, y, bw-3, 22,
                        lambda k=kind: self.set_fleet_filter(k),
                        self.fleet_filter == kind)
        y += 30
        per = self.fleet_rows(r, y+18, step)
        self.fleet_scroll = max(0, min(self.fleet_scroll, max(0, len(rows)-per)))
        spare = sum(1 for o, _, _ in rows if o.ship is None)
        self.text(f'{len(rows)} on the list  •  {spare} unemployed', x, y, 12, MUTED)
        if len(rows) > per:
            self.text(f'{self.fleet_scroll+1}–{min(len(rows),self.fleet_scroll+per)}'
                      f' of {len(rows)}', x+w-96, y, 12, MUTED)
        y += 18
        bar_top = y
        for o, score, why in rows[self.fleet_scroll:self.fleet_scroll+per]:
            self.draw_officer_row(o, score, why, x, y, w)
            y += step
        self.draw_scrollbar(x+w+8, bar_top, r.bottom-26-bar_top, len(rows), per)

    def draw_officer_row(self, o, score, why, x, y, w):
        row = pg.Rect(x, y, w, 42)
        chosen = o.id == self.fleet_officer
        pg.draw.rect(self.screen, (30, 57, 68) if chosen else (23, 40, 51),
                     row, border_radius=4)
        pg.draw.rect(self.screen, BLUE if chosen else EDGE, row, 1, border_radius=4)
        self.text(self.compact(o.listing, w-86), x+9, y+4, 14, TEXT)
        ship = self.world.entity(o.ship) if o.ship is not None else None
        berth = f'{ship.spec[0]} {ship.name}' if ship else 'unemployed'
        self.text(self.compact(f'{berth}  —  '+'; '.join(why), w-86), x+9, y+23, 12, MUTED)
        band = GREEN if score >= 62 else GOLD if score >= 42 else MUTED
        self.text(f'{score}', x+w-38, y+11, 18, band)
        self.buttons.append((row, lambda i=o.id: setattr(self, 'fleet_officer', i)))

    # -- the right-hand pane -----------------------------------------------

    def draw_ship_detail(self, r, x, y, w):
        s = self.world.entity(self.fleet_ship)
        if not isinstance(s, Ship):
            self.wrap('Pick a ship on the left.', x, y, w, 14, MUTED)
            return
        art = self.fleet_sprite(s.kind, s.side, min(w-40, 190))
        self.screen.blit(art, art.get_rect(center=(x+w//2, y+26)))
        y += 56
        self.text(self.compact(f'{s.spec[0]}  {s.name}', w, 18), x, y, 18, GOLD)
        y += 26
        f = self.world.formation_for(s.id)
        self.text(self.compact((f.name if f else 'Independent')+f'  •  {s.order}', w),
                  x, y, 12, BLUE)
        y += 20
        health = s.hp/s.max_hp
        self.text(f'Hull {s.hp:.0f}/{s.max_hp}  ({health:.0%})   '
                  f'{s.speed:.0f} kn   salvo {s.salvo:.1f}   torpedoes {s.torpedoes}',
                  x, y, 12, RED if health < .4 else TEXT)
        y += 22
        captain = self.world.ship_officer(s.id)
        if captain is None:
            self.text('No commanding officer.', x, y, 14, GOLD)
            y += 24
        else:
            score, why = self.fit_for(captain, s.kind)
            self.button(self.compact(captain.listing, w-20), x, y, w, 25,
                        lambda i=captain.id: self.open_officer(i))
            y += 29
            band = GREEN if score >= 62 else GOLD if score >= 42 else MUTED
            self.text(f'Fit for the class: {score} / 100', x, y, 12, band)
            y += 18
            y = self.wrap('; '.join(why), x, y, w, 12, MUTED)+6
        book = self.world.chronicle.dossiers.get(s.id)
        if book:
            self.text(f"{book['shots_fired']} salvos, {book['hits_landed']} hits  •  "
                      f"{book['distance']:.0f} nm steamed", x, y, 12, MUTED)
            y += 20
        y = self.draw_action_log(self.ship_actions(s.id, book), x, y, w, r.bottom-120)
        third = (w-10)//3
        self.button('Service record', x, r.bottom-84, third, 28,
                    lambda i=s.id: self.open_service(i))
        self.button('Change captain', x+third+5, r.bottom-84, third, 28,
                    lambda i=s.id: self.begin_appointment(i))
        self.button('Move to…', x+2*third+10, r.bottom-84, w-2*third-10, 28,
                    lambda i=s.id: self.begin_transfer(i))

    def draw_action_log(self, rows, x, y, w, floor):
        self.text('WHAT SHE HAS DONE', x, y, 12, GOLD)
        y += 19
        if not rows:
            self.text('No actions fought.', x, y, 12, MUTED)
            return y+18
        for title, battle, took, *rest in rows:
            if y > floor-34:
                break
            if title is None:
                for kill in took:
                    self.text(self.compact('Sank the '+self.kill_phrase(kill)
                                           + f" {kill['place']}", w), x, y, 12, RED)
                    y += 17
                continue
            self.text(self.compact(f'{title}  —  {stamp(battle.started)}'
                                   if battle else title, w), x, y, 12, TEXT)
            y += 17
            if took:
                for kill in took:
                    self.text(self.compact('   sank the '+self.kill_phrase(kill), w),
                              x, y, 12, RED)
                    y += 16
            else:
                self.text('   no sinkings', x, y, 12, MUTED)
                y += 16
        return y+4

    def draw_officer_detail(self, r, x, y, w):
        o = self.world.officer(self.fleet_officer)
        if o is None:
            self.wrap('Pick an officer on the left to see what he has done '
                      'and what he is suited to.', x, y, w, 14, MUTED)
            return
        self.text(self.compact(o.full, w, 18), x, y, 18, GOLD)
        y += 26
        ship = self.world.entity(o.ship) if o.ship is not None else None
        self.text(self.compact(f'In command of {ship.name} ({ship.spec[0]})'
                               if ship else 'Awaiting an appointment', w), x, y, 12, BLUE)
        y += 20
        served = span_days(max(0.0, self.world.time-o.joined))
        self.text(f'{served:.0f} days on the list  •  {o.kills} sunk  •  '
                  f'{o.damage:.0f} damage done  •  {len(o.battles)} actions',
                  x, y, 12, TEXT)
        y += 20
        if o.commendations:
            self.text(f'{len(o.commendations)}× mentioned in despatches — '
                      + self.compact(o.commendations[-1]['note'], w-190), x, y, 12, GOLD)
            y += 20
        y = self.draw_officer_qualities(o, x, y, w)
        self.text('SUITED TO', x, y, 12, GOLD)
        y += 18
        graded = sorted(((self.fit_for(o, k)[0], k) for k in CLASSES), reverse=True)
        for score, kind in graded[:4]:
            band = GREEN if score >= 62 else GOLD if score >= 42 else MUTED
            self.text(f'{SPECS[kind][0]:16}', x, y, 12, TEXT)
            pg.draw.rect(self.screen, (28, 44, 56), (x+112, y+4, w-150, 8), border_radius=3)
            pg.draw.rect(self.screen, band, (x+112, y+4, int((w-150)*score/100), 8),
                         border_radius=3)
            self.text(f'{score}', x+w-30, y, 12, band)
            y += 19
        y += 4
        best = graded[0][1] if graded else 'CL'
        y = self.wrap('; '.join(self.fit_for(o, best)[1]), x, y, w, 12, MUTED)+6
        rows = [(t, b, k) for t, b, k, _ in self.officer_actions(o)]
        y = self.draw_action_log(rows, x, y, w, r.bottom-96)
        third = (w-10)//3
        self.button('Full record', x, r.bottom-84, third, 28,
                    lambda i=o.id: self.open_officer(i))
        self.button(f'Give {o.him} a ship', x+third+5, r.bottom-84, third, 28,
                    lambda i=o.id: self.open_posting(i))
        self.button('Mention in despatches', x+2*third+10, r.bottom-84, w-2*third-10, 28,
                    lambda i=o.id: self.commend_officer(i))

    def commend_officer(self, officer_id):
        o = self.world.officer(officer_id)
        if o is None:
            return
        self.message(self.world.commend(o)[1])
        self._fit_cache = {}

    # -- appointing --------------------------------------------------------

    def begin_appointment(self, ship_id):
        self.fleet_appoint = ship_id
        self.fleet_ship = ship_id
        self.fleet_scroll = 0

    def draw_appointment_list(self, r, x, y, w):
        s = self.world.entity(self.fleet_appoint)
        if not isinstance(s, Ship):
            self.fleet_appoint = None
            return
        self.text(self.compact(f'A CAPTAIN FOR {s.name.upper()}', w), x, y, 14, GOLD)
        y += 20
        y = self.wrap(f'Ranked for a {s.spec[0].lower()}. The man she has now is '
                      'marked; taking somebody who already has a ship exchanges '
                      'the two.', x, y, w, 12, MUTED)+6
        sitting = self.world.ship_officer(s.id)
        rows = appraisal.best_for(self.world, s.kind)
        step = 46
        per = max(3, (r.bottom-62-y)//step)
        self.fleet_scroll = max(0, min(self.fleet_scroll, max(0, len(rows)-per)))
        self.draw_scrollbar(x+w+8, y, r.bottom-62-y, len(rows), per)
        for score, o, why in rows[self.fleet_scroll:self.fleet_scroll+per]:
            row = pg.Rect(x, y, w, 42)
            here = sitting is not None and o.id == sitting.id
            pg.draw.rect(self.screen, (30, 57, 68) if here else (23, 40, 51),
                         row, border_radius=4)
            pg.draw.rect(self.screen, GOLD if here else EDGE, row, 1, border_radius=4)
            self.text(self.compact(o.listing+('  — has her' if here else ''), w-86),
                      x+9, y+4, 14, GOLD if here else TEXT)
            held = self.world.entity(o.ship) if o.ship is not None else None
            berth = f'from {held.name}' if held else 'unemployed'
            self.text(self.compact(f'{berth}  —  '+'; '.join(why), w-86), x+9, y+23, 12, MUTED)
            band = GREEN if score >= 62 else GOLD if score >= 42 else MUTED
            self.text(f'{score}', x+w-38, y+11, 18, band)
            if not here:
                self.buttons.append((row, lambda i=o.id, t=s.id: self.appoint_from_fleet(i, t)))
            y += step
        self.button('Cancel', x, r.bottom-50, 120, 28,
                    lambda: setattr(self, 'fleet_appoint', None))

    def appoint_from_fleet(self, officer_id, ship_id):
        self.post_officer(officer_id, ship_id)
        self.fleet_appoint = None
        self.fleet_scroll = 0
        self._fit_cache = {}

    # -- events ------------------------------------------------------------

    def fleet_wheel(self, amount):
        self.fleet_scroll = max(0, self.fleet_scroll-amount*2)

    def fleet_event(self, e):
        """The scrollbar, and dragging a ship from one force to another.

        A press on a ship still falls through to the ordinary button
        handling, so picking her up also selects her; only letting go
        somewhere else actually moves her.
        """
        # The bar works in every view, and takes precedence over the list.
        if e.type == pg.MOUSEBUTTONDOWN and e.button == 1:
            if self.scrollbar_press(e.pos):
                return True
        elif e.type == pg.MOUSEMOTION and self.fleet_bar_grab is not None:
            self.scrollbar_drag(e.pos)
            return True
        elif e.type == pg.MOUSEBUTTONUP and e.button == 1 and self.fleet_bar_grab is not None:
            self.fleet_bar_grab = None
            return True
        if (self.fleet_view != 'Ships' or self.fleet_appoint is not None
                or self.fleet_transfer is not None):
            self.fleet_drag = None
            return False
        if e.type == pg.MOUSEBUTTONDOWN and e.button == 1:
            for ship_id, row in getattr(self, 'fleet_rows_at', {}).items():
                if row.collidepoint(e.pos):
                    self.carry_ship(ship_id, e.pos)
                    break
        elif e.type == pg.MOUSEMOTION and self.fleet_drag is not None:
            self.fleet_drag_pos = e.pos
        elif e.type == pg.MOUSEBUTTONUP and e.button == 1 and self.fleet_drag is not None:
            self.drop_ship(e.pos)
            return True
        return False
