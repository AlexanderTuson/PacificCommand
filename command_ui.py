"""Formation-first command desk and battle management UI."""
import math
import pygame as pg
from simulation import Ship, Plane, Island, SPECS, span_days
from operations import CAPABILITIES
from panels import CommandPanels, BLUE, GOLD, TEXT, MUTED, RED, PANEL, EDGE, stamp
from simulation import INCOME

FORMATION_NOTES={
 'Screen':'Heavy ships in the middle, transports behind them, escorts ringing the outside. '
          'The default: compact, all-round, and nobody is exposed.',
 'Line ahead':'A column, one astern of the next. Every ship can fire to either beam without '
              'masking its neighbours, which is why fleets fought this way.',
 'Line abreast':'Ships side by side across the line of advance. Covers the widest front for '
                'searching, but turns the whole force broadside to anything ahead.',
 'Convoy':'Transports closed up in the middle, warships ringing them at a distance. For moving '
          'marines and cargo through water you do not own.',
 'Vanguard':'Light ships pushed out ahead of the heavies, to find trouble before the capital '
            'ships steam into it.',
 'Rearguard':'Light ships held astern, covering the withdrawal of the heavy ships ahead of them.',
}


class OperationsUI:
    def init_command_ui(self):
        self.selected_formation=None;self.unit_view=False
        self.geo_labels=True;self.range_overlay=True
        # Sea areas and land provinces are separate overlays: wanting the
        # named waters up does not mean wanting every province outlined.
        self.sea_regions=False;self.land_regions=False
        self.patrol_points=[];self.roster_form=None;self.roster_scroll=0
        self.rename_form=None;self.rename_text='';self.modal_buttons=[]
        self.battle_focus=None;self.battle_auto_pause=True
        self.recovery_base=None;self.capability_open=False
        self.report_battle=None;self.report_scroll=0
        self.assign_ships=None;self.assign_scroll=0;self.roster_note=''
        self.wiki_open=False;self.wiki_page='Ships';self.wiki_scroll=0;self.wiki_arc_class='BB'
        self.journal_form=False;self.journal_text='';self.journal_subject=''
        self.journal_cursor=0;self.journal_scroll=0;self.journal_top=0
        self.journal_box=None;self._journal_wrap=(None,)
        self.formation_form=None
        self.service_ship=None;self.service_scroll=0;self.service_return=None
        self.officer_record=None;self.officer_scroll=0;self.officer_filter='All'
        self.flag_form=None;self.admiral_form=None;self.posting_form=None
        self.flag_scroll=0;self.admiral_scroll=0
        self.force_scroll=0

    def draw_army(self,x,y,w):
        """The land forces: who is ashore, who is at sea, and their orders."""
        ashore=[u for u in self.world.infantry
                if self.world.mine(u.side) and u.alive and not u.embarked]
        riding=[u for u in self.world.infantry
                if self.world.mine(u.side) and u.alive and u.embarked]
        men=sum(u.strength for u in ashore)
        self.text(f'{len(ashore)} formation{"" if len(ashore)==1 else "s"} ashore'
                  f'  •  {men:,.0f} men  •  {len(riding)} embarked',
                  x,y,12,MUTED);y+=22
        if ashore:
            self.button('Select all ashore',x,y,w//2-3,27,
                        lambda ids=[u.id for u in ashore]:self.choose(ids))
            self.button('Locate',x+w//2+3,y,w//2-3,27,self.focus_selected);y+=33
        listed=ashore+riding
        self.scroll=min(self.scroll,max(0,len(listed)-4))
        for u in listed[self.scroll:self.scroll+4]:
            ship=self.world.entity(u.aboard) if u.embarked else None
            where=('aboard '+ship.name if ship else 'embarked') if u.embarked else u.order
            place=self.world.entity(u.target)
            if place is not None and not u.embarked:
                where+=' / '+getattr(place,'name','')
            self.card(f'{u.name}  •  {u.strength/u.max_strength:.0%} strength',
                      f'{u.spec[0]} {u.formed.lower()}, {len(u.regiments)} rgt / {where}',x,y,w,
                      lambda u=u:self.choose([u.id]),u.id in self.selected);y+=47
        if not listed:
            y=self.wrap('No troops raised yet. Infantry can be built at any '
                        'settlement you hold, including the inland towns that '
                        'no ship can reach.',x,y,w,14,MUTED)+6
        self.pager(x,y,w,len(listed),4);y+=36
        self.draw_inspector(x,y,w)

    def selected_group(self):return next((f for f in self.world.formations if f.id==self.selected_formation),None)

    def formation_markers(self):
        if self.zoom>=3 or self.unit_view:return []
        result=[]
        for f in self.world.formations:
            if not self.world.mine(f.side):continue
            members=self.world.members(f)
            if not members:continue
            if f.kind=='Squadron' and not any(p.airborne for p in members) and f.id!=self.selected_formation:continue
            pos=self.world.formation_position(f)
            x,y=self.world_to_screen(*pos)
            result.append((f,x,y))
        return result

    def hit_formation(self,pos):
        candidates=[(math.hypot(x-pos[0],y-pos[1]),f) for f,x,y in self.formation_markers() if math.hypot(x-pos[0],y-pos[1])<16]
        return min(candidates,key=lambda v:v[0])[1] if candidates else None

    def choose_formation(self,f):
        self.choose([u.id for u in self.world.members(f)])
        self.selected_formation=f.id;self.unit_view=False;self.force_scroll=0
        self.tab='Fleet' if f.kind=='Task force' else 'Air wing'
        self.message(f'{f.name} highlighted. Locate centers its current position; task-force ships are highlighted.')

    def new_formation(self):
        f=self.world.make_formation(self.selected)
        if f:self.choose_formation(f)
        else:self.message('Select ships in Individual units first.')

    def detach_selection(self):
        for uid in self.selected:self.world.detach(uid)
        self.selected_formation=None;self.unit_view=True
        self.message('Selected units detached; their current movement continues until you give new orders.')

    def edit_roster(self):
        f=self.selected_group()
        if f:self.roster_form=f.id;self.roster_scroll=0;self.roster_note='';self.paused=True
        else:self.message('Select a task force or squadron first.')

    def open_ship_assignment(self):
        self.assign_ships=[u.id for u in self.selected_entities() if isinstance(u,Ship) and self.world.mine(u.side) and u.alive and not u.convoy]
        if not self.assign_ships:
            self.assign_ships=None;self.message('Select a friendly ship first.');return
        self.assign_scroll=0;self.paused=True

    def assign_selected_ships(self,f=None):
        ids=self.assign_ships or []
        if f is None:f=self.world.make_formation(ids)
        else:
            for uid in ids:
                if uid not in f.members:self.world.assign_member(f,uid)
        self.assign_ships=None
        if f:
            self.choose_formation(f)
            self.message(f'{len(ids)} ship(s) assigned to {f.name}. Distant ships sail to join the task force.')

    def delete_selected_force(self):
        f=self.selected_group()
        if not f:return
        name=f.name
        self.world.delete_formation(f)
        self.selected_formation=None;self.unit_view=True
        self.message(f'{name} deleted. Its ships are independent and retain their current orders.')

    def rename_group(self):
        f=self.selected_group()
        if f:self.rename_form=f.id;self.rename_text=f.name;self.paused=True;self.typing(True)

    def start_patrol(self):
        f=self.selected_group()
        if not f or f.kind!='Task force':self.message('Select a task force first.');return
        self.mode='Draw patrol';self.patrol_points=[]
        self.message('Click water to add polygon corners. Enter or Finish patrol completes it. Escape cancels.')

    def finish_patrol(self):
        f=self.selected_group()
        if not f:return
        ok,msg=self.world.patrol(f,self.patrol_points);self.message(msg)
        if ok:self.mode='Select';self.patrol_points=[]

    # -- entrenchments -----------------------------------------------------

    def start_line(self):
        """Mark out a fortification, corner by corner.

        The same shape as drawing a patrol: click the turns, Enter to
        commit. Deliberately not the map editor — that writes to the
        shared ink file every campaign on this map reads, and a trench
        belongs to this war only.
        """
        self.mode='Draw line';self.patrol_points=[]
        self.message('Click along the ground to mark a line of entrenchments. '
                     'Enter or Finish line completes it. Escape cancels.')

    def finish_line(self):
        work,msg=self.world.lay_fortification(self.world.me,self.patrol_points)
        self.message(msg)
        if work is not None:
            self.mode='Select';self.patrol_points=[]
            # Anything selected that can dig is put straight onto it.
            from simulation import DIGGERS
            diggers=[u for u in self.selected_entities()
                     if getattr(u,'kind','') in DIGGERS
                     and self.world.mine(getattr(u,'side',''))]
            if diggers:
                self.world.order_troops([u.id for u in diggers],'Fortify',
                                        work.path[0],work.id)
                self.message(f'{msg} {len(diggers)} formation(s) digging.')

    def patrol_region(self):
        f=self.selected_group()
        if not f or f.kind!='Task force':return
        self.mode='Patrol region';self.message('Click a sea region to assign a patrol within it.')

    def reinforce_group(self):
        f=self.selected_group()
        if f:self.message(self.world.reinforce(f)[1])

    def cycle_recovery(self):
        ids=[None]+[i.id for i in self.world.islands if self.world.mine(i.side) and i.runway>25]+[s.id for s in self.world.ships if self.world.mine(s.side) and s.kind in ('CV','AV') and s.alive]
        self.recovery_base=ids[(ids.index(self.recovery_base)+1)%len(ids)] if self.recovery_base in ids else None

    def focus_selected(self):
        units=self.selected_entities()
        if not units:return
        flying=[u for u in units if isinstance(u,Plane) and u.airborne]
        points=flying or units
        if len(points)==1 and points[0].side=='Red':return CommandPanels.focus_selected(self)
        self.center=[sum(u.x for u in points)/len(points),sum(u.y for u in points)/len(points)]
        spread=max((math.hypot(u.x-self.center[0],u.y-self.center[1]) for u in points),default=0)
        self.zoom=min(14,max(2,220/max(25,spread)))

    def take_battle(self,b):
        self.battle_focus=b.id;self.center=[b.x,b.y];self.zoom=8
        self.tab='Battles';self.unit_view=True;self.world.battle_notice=None
        self.message('Battle view: the same world and clock. Select any ship to intervene.')

    def draw_panel(self):
        pg.draw.rect(self.screen,PANEL,self.panel,border_radius=8)
        x=self.panel.x+14;y=self.panel.y+12;w=self.panel.w-28
        self.text('COMMAND DESK',x,y,18)
        self.text(self.treasury_line(),x+175,y+3,14,self.treasury_colour());y+=34
        tabs=['Fleet','Army','Bases','Build','Powers','Records','Battles']
        tw=(w-24)//len(tabs)
        for n,t in enumerate(tabs):self.button(t,x+n*(tw+4),y,tw,29,lambda t=t:self.change_tab(t),self.tab==t)
        y+=42
        if self.tab=='Build':self.draw_build(x,y,w);return
        if self.tab=='Powers':self.draw_powers(x,y,w);return
        if self.tab=='Records':self.draw_records(x,y,w);return
        if self.tab=='Battles':self.draw_battles(x,y,w);return
        if self.tab=='Army':self.draw_army(x,y,w);return
        if self.tab=='Bases':
            bases=self.world.islands;self.scroll=min(self.scroll,max(0,len(bases)-5))
            for i in bases[self.scroll:self.scroll+5]:
                trade=f' / {i.resource}' if i.resource else ''
                self.card(i.name,f'{i.side} / {i.port_name} L{i.level} / Battery {i.battery:.0f}%{trade}',
                          x,y,w,lambda i=i:self.choose([i.id]),i.id in self.selected);y+=47
            self.pager(x,y,w,len(bases),5);y+=36
            self.draw_inspector(x,y,w);return
        self.button('Task forces' if self.tab=='Fleet' else 'Squadrons',x,y,126,28,lambda:self.set_unit_view(False),not self.unit_view)
        self.button('Individual units',x+132,y,126,28,lambda:self.set_unit_view(True),self.unit_view)
        self.button('Locate',x+264,y,w-264,28,self.focus_selected);y+=36
        kind='Task force' if self.tab=='Fleet' else 'Squadron'
        if not self.unit_view:
            groups=[f for f in self.world.formations if self.world.mine(f.side) and f.kind==kind]
            self.scroll=min(self.scroll,max(0,len(groups)-4))
            for f in groups[self.scroll:self.scroll+4]:
                members=self.world.members(f);ready=sum(getattr(u,'status','')=='Ready' for u in members)
                status=f'{len(members)} ships' if kind=='Task force' else f'{len(members)}/{f.desired} aircraft / {ready} ready'
                self.card(f.name,f'{status} / {f.mission}',x,y,w,lambda f=f:self.choose_formation(f),f.id==self.selected_formation);y+=47
            self.pager(x,y,w,len(groups),4);y+=34
        else:
            if self.tab=='Air wing':
                self.button('Type: '+self.air_role,x,y,w//2-3,27,self.cycle_unit_role)
                self.button('Select all matching',x+w//2+3,y,w//2-3,27,lambda:self.pick_role(self.air_role));y+=33
                units=self.air_list(self.air_role)
            else:units=[s for s in self.world.ships if self.world.mine(s.side) and s.alive and not s.convoy]
            self.scroll=min(self.scroll,max(0,len(units)-3))
            for u in units[self.scroll:self.scroll+3]:
                group=self.world.formation_for(u.id)
                label=u.spec[0] if isinstance(u,Ship) else u.role
                self.card(f'{u.name} / {label}',group.name if group else 'Independent / reserve',x,y,w,lambda u=u:self.select_unit_row(u),u.id in self.selected);y+=47
            self.pager(x,y,w,len(units),3);y+=34
        actions=[('New group',self.new_formation),('Edit roster',self.edit_roster),('Detach',self.detach_selection),('Rename',self.rename_group)]
        if self.tab=='Fleet':
            actions=([('Assign to task force',self.open_ship_assignment),('New task force',self.new_formation),('Detach',self.detach_selection)] if self.unit_view else [('Add / remove ships',self.edit_roster),('Rename',self.rename_group),('Delete force',self.delete_selected_force)])
        for n,(label,fn) in enumerate(actions):
            bw=(w-4*(len(actions)-1))//len(actions);self.button(label,x+n*(bw+4),y,bw,27,fn)
        y+=37
        f=self.selected_group()
        if f and not self.unit_view:self.draw_formation_inspector(f,x,y,w)
        else:
            self.button('Unit capabilities',x,y,w,27,lambda:setattr(self,'capability_open',True));y+=34
            self.draw_inspector(x,y,w)

    def set_unit_view(self,value):self.unit_view=value;self.scroll=0

    def cycle_unit_role(self):
        from simulation import ROLES
        opts=['All types']+list(ROLES);self.air_role=opts[(opts.index(self.air_role)+1)%len(opts)];self.scroll=0

    def select_unit_row(self,u):
        if pg.key.get_mods()&pg.KMOD_SHIFT:
            ids=self.selected.copy()
            if u.id in ids:ids.remove(u.id)
            else:ids.append(u.id)
            self.choose(ids)
        else:self.choose([u.id])
        self.unit_view=True

    def draw_formation_inspector(self,f,x,y,w):
        members=self.world.members(f);pos=self.world.formation_position(f)
        self.text(self.compact(f.name,w),x,y,18,BLUE);y+=27
        self.text(f'Mission: {f.mission}',x,y,14);y+=23
        if pos:
            region=self.world.board.region_at(*pos)
            self.text(self.compact('Location: '+(region['name'] if region else f'{pos[0]:.0f}, {pos[1]:.0f}'),w),x,y,14,MUTED);y+=23
        if f.kind=='Task force':
            guns=sum(s.salvo for s in members)
            admiral=self.world.formation_admiral(f.id)
            flag=self.world.flagship_of(f)
            if admiral:
                where=f' — flag in {flag.name}' if flag else ''
                self.button(self.compact(admiral.listing+where,w-20),x,y,w,25,
                            lambda i=admiral.id:self.open_officer(i));y+=30
            else:
                self.text('No flag officer appointed.',x,y,14,MUTED);y+=24
            self.text(f'{len(members)} ships  •  salvo {guns:.0f}'+
                      (f'  •  {min(s.speed for s in members):.0f} kn' if members else ''),x,y,14,GOLD);y+=22
            detail=f.shape+(f' x{f.columns}' if f.shape.startswith('Line') and f.columns>1 else '')
            self.text(f'{detail}  •  heavies {f.heavy.lower()}  •  facing {f.facing.lower()}',x,y,12,BLUE);y+=20
            # The orders below the roster are the whole point of the panel, so
            # they are budgeted for first: the roster shows however many ships
            # still fit above them and pages through the rest.
            y=self.draw_force_roster(f,members,flag,x,y,w,
                                     self.roster_rows(y,len(members),160))
            y=min(y,self.panel.bottom-12-160)
            # Four across rather than three: the three fighting orders have
            # to fit alongside the rest without pushing the flag and roster
            # controls off the bottom of the desk.
            for n,(label,mode,fn) in enumerate([
                    ('Move','Move',lambda:self.set_mode('Move')),
                    ('Engage','Engage',lambda:self.set_mode('Engage')),
                    ('Torpedoes','Torpedo attack',lambda:self.set_mode('Torpedo attack')),
                    ('Bombard','Bombard',lambda:self.set_mode('Bombard')),
                    ('Hold','',self.hold),
                    ('Repair','Repair',lambda:self.set_mode('Repair')),
                    ('Patrol line','',self.start_patrol),
                    ('Patrol area','',self.patrol_region)]):
                bw=(w-12)//4;self.button(label,x+n%4*(bw+4),y+n//4*33,bw,28,fn,
                                         bool(mode) and self.mode==mode)
            y+=69
            self.button('Formation…',x,y,w//2-3,27,self.open_formation)
            self.button('Land marines',x+w//2+3,y,w//2-3,27,lambda:self.set_mode('Land marines'));y+=32
            self.button('Set flagship',x,y,w//2-3,27,lambda i=f.id:self.open_flag_form(i))
            self.button('Flag officer…',x+w//2+3,y,w//2-3,27,lambda i=f.id:self.open_admiral_form(i));y+=32
            self.button('Add / remove ships',x,y,w//2-3,27,self.edit_roster)
            self.button("Log a note",x+w//2+3,y,w//2-3,27,lambda n=f.name:self.open_journal(n))
        else:
            home=self.world.entity(f.home)
            self.text(self.compact('Home: '+(home.name if home else 'Mixed / unassigned'),w),x,y,14,GOLD);y+=23
            states={state:sum(p.status==state for p in members) for state in ('Ready','Airborne','Rearming')}
            self.text(' / '.join(f'{n} {k.lower()}' for k,n in states.items()),x,y,14);y+=25
            for n,(label,fn) in enumerate([('Strike',lambda:self.set_mode('Strike')),('Fighter patrol',lambda:self.set_mode('CAP')),('Defend base',lambda:self.set_mode('Defend base')),('Rebase',lambda:self.set_mode('Rebase')),('Reinforce',self.reinforce_group),('Recall',self.hold)]):
                bw=(w-8)//3;self.button(label,x+n%3*(bw+4),y+n//3*35,bw,29,fn)
            y+=72
            home=self.world.entity(self.recovery_base)
            self.button(self.compact('Recover: '+(home.name if home else 'Current home'),w-12),x,y,w,27,self.cycle_recovery);y+=34
            self.button('Target: '+self.facility,x,y,w//2-3,27,self.cycle_facility)
            self.button('Capabilities / range',x+w//2+3,y,w//2-3,27,lambda:setattr(self,'capability_open',True))

    def roster_rows(self,y,count,tail):
        """How many roster lines fit between here and the orders below them.

        A maximised window on a machine with a taskbar loses the last inch of
        the panel, and a dozen-ship task force used to push Set flagship and
        Flag officer… into it. The buttons are fixed furniture; the list is
        what gives way.
        """
        room=self.panel.bottom-12-tail-(y+8+18+13)
        return max(2,min(count,int(room//23)))

    def draw_force_roster(self,f,members,flag,x,y,w,per=6):
        """The whole task force at a glance: every ship, one line each.

        Picking a ship out of a task force used to mean hunting for it on the
        chart under four other hulls. Here the force is simply a list, and a
        row is a click.
        """
        pg.draw.line(self.screen,(34,48,60),(x,y+2),(x+w,y+2));y+=8
        rows=members
        self.force_scroll=max(0,min(self.force_scroll,max(0,len(rows)-per)))
        if len(rows)>per:
            self.text(f'SHIPS {self.force_scroll+1}–{min(len(rows),self.force_scroll+per)} of {len(rows)}',x,y,12,MUTED)
            self.button('▲',x+w-54,y-3,24,19,lambda:setattr(self,'force_scroll',max(0,self.force_scroll-per)))
            self.button('▼',x+w-26,y-3,24,19,lambda:setattr(self,'force_scroll',self.force_scroll+per))
        else:self.text('SHIPS',x,y,12,MUTED)
        y+=18
        order={'BB':0,'CA':1,'CL':2,'DD':3,'AP':4,'AK':5}
        rows=sorted(rows,key=lambda s:(order.get(s.kind,9),s.name))
        for s in rows[self.force_scroll:self.force_scroll+per]:
            row=pg.Rect(x,y,w,23)
            chosen=s.id in self.selected and len(self.selected)==1
            if chosen:pg.draw.rect(self.screen,(30,57,68),row,border_radius=3)
            health=s.hp/s.max_hp
            shade=(226,120,110) if health<.4 else GOLD if health<.8 else TEXT
            wears_flag=flag is not None and s.id==flag.id
            captain=self.world.ship_officer(s.id)
            if wears_flag:
                # A pennant drawn rather than typed; the font has no flag glyph.
                pg.draw.polygon(self.screen,GOLD,[(x+4,y+4),(x+4,y+18),(x+13,y+11)])
            self.text(s.kind,x+18,y+3,14,GOLD if wears_flag else MUTED)
            self.text(self.compact(s.name,118),x+48,y+3,14,shade)
            self.text(f'{health:.0%}',x+172,y+3,12,shade)
            self.text(self.compact(captain.listing if captain else '-',w-218),x+212,y+4,12,MUTED)
            self.buttons.append((row,lambda i=s.id:self.choose([i])))
            # The captain's name is his own hit area, so his record — and the
            # reassignment that goes with it — is one click from the roster.
            if captain is not None:
                self.buttons.append((pg.Rect(x+206,y,w-206,23),
                                     lambda i=captain.id:self.open_officer(i)))
            y+=23
        if not rows:self.text('No ships.',x+4,y,14,MUTED);y+=23
        pg.draw.line(self.screen,(34,48,60),(x,y+3),(x+w,y+3))
        return y+10

    def draw_battles(self,x,y,w):
        battles=list(reversed(self.world.battles));self.scroll=min(self.scroll,max(0,len(battles)-4))
        if not battles:self.wrap('No committed engagements yet. Contact reports alone do not start battles. Gunfire, attacks and contested landings do.',x,y,w,16);return
        for b in battles[self.scroll:self.scroll+4]:
            self.card(b.name,f'{b.category} / '+('ACTIVE' if b.ended is None else 'Ended '+stamp(b.ended)),x,y,w,lambda b=b:self.take_battle(b),b.id==self.battle_focus);y+=47
        self.pager(x,y,w,len(battles),4);y+=36
        b=next((b for b in battles if b.id==self.battle_focus),battles[0])
        self.text(self.compact(b.name,w),x,y,18,GOLD);y+=29
        self.text(f'Started {stamp(b.started)} / {len(b.participants)} participants',x,y,14);y+=27
        losses=[l for l in self.world.losses if l['id'] in b.participants and l['time']>=b.started and (b.ended is None or l['time']<=b.ended)]
        self.text(f'Losses: you {sum(l["side"]=="Blue" for l in losses)} / enemy {sum(l["side"]=="Red" for l in losses)}',x,y,14,RED);y+=29
        for l in b.losses[-5:]:y=self.wrap(f"{l['name']} sunk by {l.get('by') or 'unknown'}",x,y,w,12,TEXT)+6
        y=min(y,self.panel.bottom-128)
        self.button('Take command',x,y,w//2-3,30,lambda:self.take_battle(b))
        self.button('Read full report',x+w//2+3,y,w//2-3,30,lambda:self.open_report(b));y+=37
        self.button('Write up this action',x,y,w,30,lambda n=b.name:self.open_journal(n));y+=37
        self.button('Return to campaign view',x,y,w,30,self.leave_battle)

    def open_report(self,b):self.report_battle=b.id;self.report_scroll=0;self.paused=True

    # -- the officer list ----------------------------------------------------

    def open_officer(self,oid,back=None):
        self.officer_record=oid;self.officer_scroll=0;self.paused=True
        if back is not None:self.service_return=back

    def close_officer(self):self.officer_record=None

    def open_flag_form(self,fid):self.flag_form=fid;self.flag_scroll=0;self.paused=True

    def open_admiral_form(self,fid):self.admiral_form=fid;self.admiral_scroll=0;self.paused=True

    def open_posting(self,oid):self.posting_form=oid;self.paused=True

    def pick_flagship(self,fid,ship_id):
        f=next((v for v in self.world.formations if v.id==fid),None)
        if f:self.message(self.world.set_flagship(f,ship_id)[1])
        self.flag_form=None

    def pick_admiral(self,fid,oid):
        f=next((v for v in self.world.formations if v.id==fid),None)
        o=self.world.officer(oid)
        if f and o:
            # Say which force he is being taken from. Appointing an admiral
            # who already has one silently left that force without a flag,
            # and nothing on this screen said so.
            held=next((v for v in self.world.formations
                       if v.id==o.formation and v.id!=f.id),None)
            ok,note=self.world.assign_admiral(f,o)
            if ok and held is not None:
                note+=f' {held.name} is left without a flag officer.'
            self.message(note)
        self.admiral_form=None

    def raise_to_flag(self,fid,oid):
        """Promote a captain to commodore and give him the force, in one act.

        Your list never promotes a man to flag rank on its own, so this is
        the one door into it. He gives up his ship, as any officer does on
        hoisting a broad pendant; she gets a new captain off the list.
        """
        o=self.world.officer(oid)
        if o is None:
            self.admiral_form=None;return
        ok,note=self.world.promote(o,'to flag rank by your order')
        if not ok:
            self.message(note);self.admiral_form=None;return
        self.world.fill_vacancies(self.world.me)
        self.pick_admiral(fid,oid)

    def clear_admiral(self,fid):
        f=next((v for v in self.world.formations if v.id==fid),None)
        if f:self.message(self.world.haul_down(f)[1])
        self.admiral_form=None

    def post_officer(self,oid,ship_id):
        """Move an officer to another ship.

        If somebody already has her the two exchange commands, so no ship is
        left without a captain and no officer is beached for having been in
        the way. If the mover had no ship, the man he replaces goes back on
        the list for the next appointment.
        """
        w=self.world
        o=w.officer(oid);ship=w.entity(ship_id)
        if not o or not ship:
            self.posting_form=None;return
        if o.ship==ship_id:
            self.posting_form=None
            self.message(f'{o.listing} already has {ship.name}.');return
        vacated=w.entity(o.ship) if o.ship is not None else None
        sitting=w.ship_officer(ship_id)
        o.formation=None
        w.appoint(o,ship,'appointed')
        if sitting is not None and sitting is not o:
            if vacated is not None and vacated.alive:
                w.appoint(sitting,vacated,'exchanged into')
                self.message(f'{o.listing} and {sitting.listing} exchange commands: '
                             f'{ship.name} and {vacated.name}.')
            else:
                w.relieve(sitting)
                self.message(f'{o.listing} takes command of {ship.name}; '
                             f'{sitting.listing} goes back on the list.')
        else:
            self.message(f'{o.listing} takes command of {ship.name}.')
        self.posting_form=None

    def promote_officer(self,oid):
        o=self.world.officer(oid)
        if o:self.message(self.world.promote(o,'by your order')[1])

    def demote_officer(self,oid):
        o=self.world.officer(oid)
        if o:self.message(self.world.demote(o,'by your order')[1])

    def dismiss_officer_now(self,oid):
        o=self.world.officer(oid)
        if o:
            self.message(self.world.dismiss_officer(o)[1])
            self.officer_record=None

    def officer_list(self):
        people=[o for o in self.world.officers if self.world.mine(o.side)]
        if self.officer_filter=='Flag':people=[o for o in people if o.flag and o.status!='Killed']
        elif self.officer_filter=='At sea':people=[o for o in people if o.ship is not None and o.status=='Active']
        elif self.officer_filter=='Unemployed':
            people=[o for o in people if o.status=='Active' and o.ship is None and o.formation is None]
        elif self.officer_filter=='Casualties':people=[o for o in people if o.status in ('Killed','Retired')]
        from officers import rank_index
        return sorted(people,key=lambda o:(-rank_index(o.rank),-o.seniority,o.surname))

    def cycle_officer_filter(self):
        options=['All','Flag','At sea','Unemployed','Casualties']
        self.officer_filter=options[(options.index(self.officer_filter)+1)%len(options)]
        self.scroll=0

    def draw_battle_archive(self,x,y,w):
        battles=list(reversed(self.world.battles));per=7
        self.scroll=min(self.scroll,max(0,len(battles)-per))
        self.text('PERMANENT BATTLE ARCHIVE',x,y,16,GOLD);y+=30
        if not battles:
            self.wrap('Every battle is archived here, including the participants, losses, objectives, outcome and action timeline. Reports survive saving and loading.',x,y,w,16)
            return
        for b in battles[self.scroll:self.scroll+per]:
            self.card(b.name,f'{stamp(b.started)} / {b.result}',x,y,w,lambda b=b:self.open_report(b));y+=48
        self.pager(x,y,w,len(battles),per)

    def leave_battle(self):self.battle_focus=None;self.reset_view();self.unit_view=False

    def draw_command_overlays(self):
        if self.mode=='Draw patrol':
            self.button(f'Finish patrol ({len(self.patrol_points)} corners)',self.map.x+15,self.map.y+15,220,32,self.finish_patrol)
        if self.mode=='Draw line':
            run=sum(math.dist(a,b) for a,b in zip(self.patrol_points,
                                                  self.patrol_points[1:]))
            self.button(f'Finish line ({run:.0f} nm, {len(self.patrol_points)} points)',
                        self.map.x+15,self.map.y+15,250,32,self.finish_line)
        if self.world.battle_notice and not self.setup_open and not self.help:
            b=next((b for b in self.world.battles if b.id==self.world.battle_notice),None)
            if b:
                x=self.map.x+15;y=self.map.y+15
                pg.draw.rect(self.screen,(21,29,38),(x,y,min(self.map.w-30,520),100),border_radius=6)
                self.text(self.compact(b.name,self.map.w-60),x+12,y+10,18,GOLD)
                self.button('Take command',x+12,y+46,145,32,lambda:self.take_battle(b))
                self.button('Continue automatically',x+165,y+46,185,32,self.dismiss_battle)
                self.button('Log a note',x+358,y+46,120,32,lambda n=b.name:self.open_journal(n))
        self.draw_rumour_notice(self.draw_despatch_notice())
        if self.modal_active():
            start=len(self.buttons);self.draw_command_modal();self.modal_buttons=self.buttons[start:]

    def current_rumour(self):
        notice=self.world.rumour_notice
        return next((r for r in self.world.rumours if r['id']==notice),None) if notice else None

    def current_despatch(self):
        """The offer at the top of the pile, if there is one.

        One at a time. The desk holds up to three, and three cards
        stacked down the chart would cover the water the player is
        supposed to be looking at while he decides.
        """
        for deal in getattr(self.world,'despatches',()):
            if deal.other==self.world.me:return deal
        return None

    def draw_despatch_notice(self):
        """An offer from a foreign government, and the two answers to it.

        Built on the intelligence card rather than on a modal, for the
        same reason that one is a card: a proposal from a neighbour is
        not an emergency, and stopping the war to read it would make
        the chancelleries an interruption instead of a thing going on
        around the player. It stands for two days and withdraws
        itself. Returns the room it took, so the intelligence card
        below it knows where to start.
        """
        if self.setup_open or self.help or self.modal_active():return 0
        deal=self.current_despatch()
        if deal is None:return 0
        w=min(self.map.w-30,480)
        x=self.map.right-w-15;y=self.map.y+15
        terms=[('They offer',deal.give),('They ask',deal.take)]
        lines=[deal.reason] if deal.reason else []
        for label,column in terms:
            if column:lines.append(f'{label}: '+', '.join(str(c) for c in column))
        if not lines:lines=['Terms to be discussed.']
        height=58+len(lines)*19+38
        pg.draw.rect(self.screen,(20,28,37),(x,y,w,height),border_radius=7)
        pg.draw.rect(self.screen,GOLD,(x,y,w,height),1,border_radius=7)
        self.text('DESPATCH',x+12,y+10,12,GOLD)
        name=self.world.power_name(deal.proposer)
        self.text(self.compact(name,w-24),x+12,y+28,12,MUTED)
        for n,text in enumerate(lines):
            self.text(self.compact(text,w-24),x+12,y+50+n*19,14,TEXT)
        row=y+height-32
        self.button('Accept',x+12,row,100,24,
                    lambda d=deal:self.answer_despatch(d,True))
        self.button('Refuse',x+w-96,row,84,24,
                    lambda d=deal:self.answer_despatch(d,False))
        return height+12

    def answer_despatch(self,deal,accept):
        self.world.answer_despatch(deal.despatch,accept)

    def draw_rumour_notice(self,below=0):
        """A despatch card on the chart; it waits, it does not interrupt."""
        if self.setup_open or self.help or self.modal_active():return
        report=self.current_rumour()
        if report is None:return
        w=min(self.map.w-30,480)
        x=self.map.right-w-15;y=self.map.y+15+below
        lines=[]
        line=''
        for word in report['text'].split():
            trial=(line+' '+word).strip()
            if self.fonts[14].size(trial)[0]>w-24:lines.append(line);line=word
            else:line=trial
        lines.append(line)
        height=58+len(lines)*19+38
        pg.draw.rect(self.screen,(20,28,37),(x,y,w,height),border_radius=7)
        pg.draw.rect(self.screen,GOLD,(x,y,w,height),1,border_radius=7)
        shade={'Reliable':(120,210,140),'Fair':(236,200,110)}.get(report['confidence'],(226,120,110))
        self.text('INTELLIGENCE',x+12,y+10,12,GOLD)
        self.text(report['confidence'].upper(),x+w-12-self.fonts[12].size(report['confidence'].upper())[0],y+10,12,shade)
        self.text(stamp(report['time']),x+12,y+28,12,MUTED)
        for n,text in enumerate(lines):self.text(text,x+12,y+50+n*19,14,TEXT)
        row=y+height-32
        if report['position']:
            self.button('Plot it',x+12,row,100,24,lambda r=report:self.plot_rumour(r))
        self.button('Dismiss',x+w-96,row,84,24,self.dismiss_rumour)

    def plot_rumour(self,report):
        self.center=list(report['position']);self.zoom=max(self.zoom,2.4)
        self.dismiss_rumour()

    def dismiss_rumour(self):
        report=self.current_rumour()
        if report is not None:report['read']=True
        self.world.rumour_notice=None

    def modal_active(self):
        return bool(self.roster_form or self.rename_form or self.capability_open or self.report_battle
                    or self.assign_ships or self.wiki_open or self.service_ship
                    or self.journal_form or self.formation_form or self.officer_record
                    or self.flag_form or self.admiral_form or self.posting_form
                    or self.fleet_open)

    def fleet_on_top(self):
        """True when the fleet screen is the thing being looked at.

        A service record or an officer's dossier opened from it draws over
        the top and hands back when it closes, so the fleet screen is only
        in charge when none of those is up.
        """
        return bool(self.fleet_open and not (
            self.service_ship or self.officer_record or self.posting_form
            or self.wiki_open or self.journal_form or self.report_battle))

    def typing(self,on):
        """Let a held key repeat while a text field has the keyboard.

        Repeat is switched on only for the fields that want it; the chart's
        own keys must not fire again because a finger rested on them.
        """
        if on:pg.key.set_repeat(350,30)
        else:pg.key.set_repeat()

    def open_journal(self,subject=''):
        self.journal_form=True;self.journal_text='';self.journal_subject=subject
        self.journal_cursor=0;self.journal_scroll=0;self._journal_wrap=(None,)
        self.paused=True;self.typing(True)

    def close_journal(self):
        self.journal_form=False;self.typing(False)

    def save_journal(self):
        self.world.write_journal(self.journal_text,self.journal_subject)
        self.journal_form=False;self.journal_text='';self.journal_cursor=0
        self.typing(False)
        self.message('Entered in the commander\'s log.')

    def open_formation(self):
        f=self.selected_group()
        if not f or f.kind!='Task force':self.message('Select a task force first.');return
        self.formation_form=f.id;self.paused=True

    def set_formation(self,field,value):
        f=next((g for g in self.world.formations if g.id==self.formation_form),None)
        if not f:return
        setattr(f,field,value)
        units=self.world.members(f)
        # Re-form at once on whatever the force is doing now.
        if units:
            point=f.destination or self.world.formation_position(f)
            if f.mission=='Patrol' and f.waypoints:point=f.waypoints[f.leg%len(f.waypoints)]
            if point:self.world.move_group(units,point,manual=False,f=f)

    def open_service(self,ship_id,back=None):
        self.service_ship=ship_id;self.service_scroll=0;self.service_return=back;self.paused=True

    def close_service(self):
        back=self.service_return
        self.service_ship=None;self.service_return=None
        if back is not None:self.report_battle=back

    def dismiss_battle(self):self.world.battle_notice=None;self.paused=False

    def arc_diagram(self,kind,cx,cy,length,reach_out):
        """A top-down plan of one class: hull, mounts, and the arcs they cover."""
        from simulation import MOUNTS
        beam=length*.3
        span=int(reach_out*2+length)
        arcs=pg.Surface((span,span),pg.SRCALPHA)
        ox=oy=span/2
        mounts=list(MOUNTS.get(kind,()))
        # Nest each mount's arc at its own radius, so overlapping fields of fire
        # stay legible instead of merging into one wash of colour.
        for index,m in enumerate(mounts):
            reach=reach_out*(.45+.55*(index+1)/max(1,len(mounts)))
            start=math.radians(m['centre']-m['arc']);end=math.radians(m['centre']+m['arc'])
            seat=(ox+m['station']*length*.5,oy)
            rim=[]
            steps=max(8,int(m['arc']/4))
            for n in range(steps+1):
                a=start+(end-start)*n/steps
                rim.append((seat[0]+math.cos(a)*reach,seat[1]+math.sin(a)*reach))
            gun=m['weapon']=='gun'
            pg.draw.polygon(arcs,(96,170,235,38) if gun else (238,186,74,52),[seat]+rim)
            pg.draw.lines(arcs,(126,196,250,190) if gun else (248,200,96,220),False,
                          [seat]+rim+[seat],1)
        self.screen.blit(arcs,(cx-ox,cy-oy))
        # Hull on top of the arcs, bow to the right.
        hull=[(cx+length*.5,cy),(cx+length*.28,cy-beam*.5),(cx-length*.46,cy-beam*.5),
              (cx-length*.5,cy-beam*.3),(cx-length*.5,cy+beam*.3),(cx-length*.46,cy+beam*.5),
              (cx+length*.28,cy+beam*.5)]
        pg.draw.polygon(self.screen,(44,62,78),hull)
        pg.draw.polygon(self.screen,(150,186,208),hull,1)
        for m in MOUNTS.get(kind,()):
            seat=(int(cx+m['station']*length*.5),int(cy))
            if m['weapon']=='gun':
                if m['centre'] in (90,270):
                    seat=(seat[0],int(cy+(-1 if m['centre']==90 else 1)*beam*.3))
                pg.draw.circle(self.screen,(206,222,236),seat,max(2,int(beam*.17)))
            else:
                offset=(-1 if m['centre']==90 else 1)*beam*.22
                pg.draw.rect(self.screen,(238,186,74),(seat[0]-beam*.16,cy+offset-beam*.08,beam*.32,beam*.16))
        self.text('bow',cx+length*.54,cy-8,12,MUTED)

    # -- the log as a real text field --------------------------------------

    def journal_spans(self,width):
        """Wrap the entry, keeping each display line's source index range.

        Holding the index range per line is what lets the caret be placed by
        eye: a click resolves to a line and a column, and a column resolves
        back to a position in the text. Recomputed only when the text or the
        box width changes, since measuring is not free.
        """
        key=(self.journal_text,width)
        if getattr(self,'_journal_wrap',(None,))[0]==key:
            return self._journal_wrap[1]
        font=self.fonts[14];text=self.journal_text
        spans=[];base=0
        for paragraph in text.split('\n'):
            n=len(paragraph);start=0
            while True:
                end=start;last_space=-1
                while end<n:
                    if paragraph[end]==' ':last_space=end
                    if end>start and font.size(paragraph[start:end+1])[0]>width:break
                    end+=1
                if end>=n:
                    spans.append((base+start,base+n));break
                brk=last_space+1 if last_space>start else end
                spans.append((base+start,base+brk))
                start=brk
            base+=n+1      # step over the newline itself
        return self._cache_wrap(key,spans)

    def _cache_wrap(self,key,spans):
        self._journal_wrap=(key,spans)
        return spans

    def journal_rowcol(self,spans):
        """Which display line the caret sits on, and how far along it."""
        for row,(start,end) in enumerate(spans):
            if self.journal_cursor<=end:
                return row,self.journal_cursor-start
        return len(spans)-1,spans[-1][1]-spans[-1][0]

    def journal_click(self,pos,box,spans,top):
        """Put the caret where the writer pointed."""
        font=self.fonts[14]
        row=max(0,min(len(spans)-1,top+(pos[1]-box.y-10)//19))
        start,end=spans[row]
        line=self.journal_text[start:end]
        offset=pos[0]-box.x-12
        best=len(line)
        for n in range(len(line)+1):
            if font.size(line[:n])[0]>=offset-3:
                best=n;break
        self.journal_cursor=start+best

    def journal_insert(self,text):
        room=1200-len(self.journal_text)
        text=text[:max(0,room)]
        if not text:return
        at=self.journal_cursor
        self.journal_text=self.journal_text[:at]+text+self.journal_text[at:]
        self.journal_cursor=at+len(text)

    def journal_delete(self,back=True):
        at=self.journal_cursor
        if back and at>0:
            self.journal_text=self.journal_text[:at-1]+self.journal_text[at:]
            self.journal_cursor=at-1
        elif not back and at<len(self.journal_text):
            self.journal_text=self.journal_text[:at]+self.journal_text[at+1:]

    def journal_move(self,key,spans):
        text=self.journal_text
        if key==pg.K_LEFT:self.journal_cursor=max(0,self.journal_cursor-1)
        elif key==pg.K_RIGHT:self.journal_cursor=min(len(text),self.journal_cursor+1)
        elif key in (pg.K_UP,pg.K_DOWN):
            row,col=self.journal_rowcol(spans)
            row=max(0,min(len(spans)-1,row+(-1 if key==pg.K_UP else 1)))
            start,end=spans[row]
            self.journal_cursor=min(end,start+col)
        elif key in (pg.K_HOME,pg.K_END):
            row,_=self.journal_rowcol(spans)
            self.journal_cursor=spans[row][0 if key==pg.K_HOME else 1]

    def draw_journal_form(self,r,x,y,w):
        """Write the commander's own account into the record."""
        self.text("COMMANDER'S LOG",x,y,22,GOLD);y+=30
        self.text(stamp(self.world.time)+('  /  '+self.journal_subject if self.journal_subject else ''),
                  x,y,14,MUTED);y+=26
        y=self.wrap('Your intentions, your reading of the situation, your account of how it went. '
                    'Saved with the campaign and written into the chronicle, so the history of '
                    'this war is told in your words as well as its own.',x,y,w,14,MUTED)+8
        box=pg.Rect(x,y,w,r.bottom-y-96)
        pg.draw.rect(self.screen,(13,20,28),box,border_radius=5)
        pg.draw.rect(self.screen,EDGE,box,1,border_radius=5)
        self.journal_cursor=max(0,min(self.journal_cursor,len(self.journal_text)))
        spans=self.journal_spans(box.w-24)
        room=max(1,(box.h-20)//19)
        row,_=self.journal_rowcol(spans)
        # Keep the caret in view without yanking the page around.
        top=max(0,min(self.journal_scroll,max(0,len(spans)-room)))
        if row<top:top=row
        elif row>=top+room:top=row-room+1
        self.journal_scroll=top=max(0,min(top,max(0,len(spans)-room)))
        font=self.fonts[14]
        for n in range(top,min(len(spans),top+room)):
            start,end=spans[n]
            line=self.journal_text[start:end]
            ly=box.y+10+(n-top)*19
            self.text(line,box.x+12,ly,14,TEXT)
            if n==row:
                # A drawn caret, so it sits between characters instead of
                # being a pipe always stuck on the end of the last line.
                cx=box.x+12+font.size(self.journal_text[start:self.journal_cursor])[0]
                if (pg.time.get_ticks()//450)%2==0:
                    pg.draw.line(self.screen,BLUE,(cx,ly+1),(cx,ly+16))
        self.journal_box=box
        self.journal_top=top
        self.text(f'{len(self.journal_text)} / 1200 characters   '
                  'Click to place the cursor  /  arrows move it  /  Enter starts a new line',
                  x,r.bottom-80,12,MUTED)
        self.button('Save entry',x,r.bottom-55,160,30,self.save_journal,True,
                    disabled=not self.journal_text.strip())
        self.button('Discard',x+w-110,r.bottom-55,110,30,self.close_journal)

    def draw_formation_form(self,r,x,y,w):
        """Everything about how a task force arranges itself."""
        f=next((g for g in self.world.formations if g.id==self.formation_form),None)
        if not f:self.formation_form=None;return
        units=self.world.members(f)
        self.text('FORMATION  /  '+self.compact(f.name,w-220,22),x,y,22,GOLD);y+=30
        self.text(f'{len(units)} ships  •  mission {f.mission}',x,y,14,MUTED);y+=26
        rows=[('Shape','shape',self.world.SHAPES),
              ('Columns','columns',(1,2,3)),
              ('Heavy ships','heavy',('Front','Centre','Rear')),
              ('Facing','facing',tuple(self.world.BEARINGS))]
        for label,field,options in rows:
            self.text(label.upper(),x,y,12,MUTED);y+=19
            per=min(len(options),5 if field=='facing' else 6)
            bw=(w-(per-1)*6)//per
            for n,option in enumerate(options):
                column=n%per;line=n//per
                self.button(str(option),x+column*(bw+6),y+line*32,bw,27,
                            lambda fl=field,v=option:self.set_formation(fl,v),
                            getattr(f,field)==option)
            y+=32*((len(options)+per-1)//per)+10
        y+=4
        y=self.wrap(FORMATION_NOTES.get(f.shape,''),x,y,w,14,TEXT)+6
        if f.shape in ('Line ahead','Line abreast'):
            self.wrap('Facing sets which way the line points. A line at right angles to the enemy '
                      'approach puts every gun on the target while they answer with their bow '
                      'turrets only.',x,y,w,12,MUTED)
        self.button('Done',x+w-110,r.bottom-55,110,30,lambda:setattr(self,'formation_form',None),True)

    def draw_wiki(self,r,x,y,w):
        from wiki import ship_rows,facility_rows,STRATEGY
        self.text('FIELD MANUAL',x,y,22,GOLD);y+=36
        pages=('Ships','Firing arcs','Armour','Facilities','Campaign')
        for n,page in enumerate(pages):
            bw=(w-8*(len(pages)-1))//len(pages)
            self.button(page,x+n*(bw+8),y,bw,28,lambda p=page:self.set_wiki_page(p),self.wiki_page==page)
        y+=40
        if self.wiki_page=='Firing arcs':self.draw_wiki_arcs(r,x,y,w);return
        if self.wiki_page=='Armour':self.draw_wiki_armour(r,x,y,w);return
        lines=[]
        if self.wiki_page=='Ships':
            lines.append(('head','CLASS            SPEED  HULL  RANGE  SALVO  TORP   COST   BUILD'))
            for row in ship_rows():
                lines.append(('row',f"{row['key']}  {row['name']:<16}{row['speed']:>4}kn{row['hull']:>6}"
                                    f"{row['range']:>6}nm{row['salvo']:>6}{row['torpedoes']:>6}"
                                    f"{row['cost']:>7}{row['days']:>6.0f}d"))
            lines.append(('gap',''))
            for row in ship_rows():
                lines.append(('title',f"{row['name']}  ({row['key']})"))
                lines.append(('body',row['summary']))
                for point in row['points']:lines.append(('bullet',point))
                lines.append(('gap',''))
        elif self.wiki_page=='Facilities':
            for row in facility_rows():
                price=(f"{row['cost']} credits   {row['days']:.0f} days" if row['cost']
                       else 'cannot be bought')
                lines.append(('title',f"{row['name']}   {price}"))
                lines.append(('body',row['summary']))
                for point in row['points']:lines.append(('bullet',point))
                lines.append(('gap',''))
        else:
            for title,body in STRATEGY:
                lines.append(('title',title));lines.append(('body',body));lines.append(('gap',''))
        # Wrap the prose rows to the panel width before paging.
        flat=[]
        for kind,text in lines:
            if kind in ('body','bullet'):
                prefix='   • ' if kind=='bullet' else ''
                line=''
                for word in text.split():
                    trial=(line+' '+word).strip()
                    if self.fonts[14].size(prefix+trial)[0]>w-10:
                        flat.append((kind,prefix+line));line=word;prefix='     ' if kind=='bullet' else ''
                    else:line=trial
                flat.append((kind,prefix+line))
            else:flat.append((kind,text))
        per=(r.bottom-70-y)//20
        self.wiki_scroll=max(0,min(self.wiki_scroll,max(0,len(flat)-per)))
        for kind,text in flat[self.wiki_scroll:self.wiki_scroll+per]:
            if kind=='head':self.text(text,x,y,12,MUTED)
            elif kind=='row':self.text(text,x,y,14,TEXT)
            elif kind=='title':self.text(text,x,y,16,BLUE)
            elif kind=='bullet':self.text(text,x,y,14,MUTED)
            else:self.text(text,x,y,14,TEXT)
            y+=20
        by=r.bottom-55
        self.button('Up',x,by,110,30,lambda:setattr(self,'wiki_scroll',max(0,self.wiki_scroll-per)))
        self.button('Down',x+120,by,110,30,lambda:setattr(self,'wiki_scroll',self.wiki_scroll+per))
        self.text(f'{self.wiki_scroll+1}–{min(len(flat),self.wiki_scroll+per)} / {len(flat)}',x+245,by+7,12,MUTED)
        self.button('Close',x+w-100,by,100,30,lambda:setattr(self,'wiki_open',False))

    def draw_wiki_armour(self,r,x,y,w):
        """The other half of the broadside question: what it costs to be hit."""
        from wiki import ARCS_INTRO,ANGLE_ROWS
        for paragraph in ARCS_INTRO[2:]:
            y=self.wrap(paragraph,x,y,w,14,TEXT)+8
        y+=8
        self.text('DAMAGE TAKEN, BY HOW SQUARE-ON YOU LIE TO THE SHOT',x,y,12,MUTED)
        self.text('GUNS',x+400,y,12,MUTED);self.text('TORPEDOES',x+480,y,12,MUTED);y+=24
        for label,angle,guns,torps in ANGLE_ROWS:
            self.text(label,x+12,y,16,TEXT)
            for n,value in enumerate((guns,torps)):
                shade=(226,120,110) if value>1.05 else (236,200,110) if value>.8 else (120,210,140)
                self.text(f'x{value:.2f}',x+400+n*80,y,16,shade)
            # A bar makes the shape of the curve obvious at a glance.
            pg.draw.rect(self.screen,(28,44,58),(x+12,y+21,420,5))
            pg.draw.rect(self.screen,(226,120,110) if guns>1.05 else (120,210,140),
                         (x+12,y+21,int(420*guns/1.6),5))
            y+=36
        y+=6
        y=self.wrap('Turning broadside brings every gun to bear and exposes the whole hull at once. '
                    'Holding the enemy about 30 degrees off the bow keeps the full battery firing while '
                    'cutting what you take by a third. Your ships do this automatically when engaging; '
                    'a ship under a move order holds her course and takes what comes.',x,y,w,14,MUTED)
        self.button('Close',x+w-100,r.bottom-55,100,30,lambda:setattr(self,'wiki_open',False))

    def draw_wiki_arcs(self,r,x,y,w):
        from wiki import ARCS_INTRO,arc_rows
        rows=arc_rows()
        for paragraph in ARCS_INTRO[:2]:
            y=self.wrap(paragraph,x,y,w,14,TEXT)+4
        y+=6
        self.text('BEARING OFF THE BOW',x,y,12,MUTED)
        for n,head in enumerate(('AHEAD','45','BEAM','ASTERN')):
            self.text(head,x+228+n*62,y,12,MUTED)
        self.text('MOUNTS',x+w-120,y,12,MUTED);y+=21
        for row in rows:
            tubes=f"  {row['tubes']} tubes" if row['tubes'] else ''
            self.text(f"{row['key']}  {row['name']}",x,y,14,TEXT)
            for n,value in enumerate((row['bow'],row['quarter'],row['beam'],row['stern'])):
                shade=(120,210,140) if value>=.95 else (236,200,110) if value>=.5 else (226,120,110)
                self.text(f'{value*100:3.0f}%',x+228+n*62,y,14,shade)
            self.text(f"{row['guns']} guns{tubes}",x+w-120,y,12,MUTED)
            y+=21
        y+=8
        picked=self.wiki_arc_class
        for n,row in enumerate(rows):
            bw=(w-20)//6
            self.button(row['key'],x+n*(bw+4),y,bw,26,
                        lambda k=row['key']:setattr(self,'wiki_arc_class',k),picked==row['key'])
        y+=32
        spec=SPECS[picked]
        self.text(f'{spec[0]}  —  salvo {spec[4]}, {spec[5]} torpedoes, range {spec[3]} nm',x,y,14,BLUE)
        # The diagram fills whatever room is left above the footer.
        top=y+22;bottom=r.bottom-74
        reach=max(40,min(84,(bottom-top)//2-6))
        self.arc_diagram(picked,x+w//2,(top+bottom)//2,reach*1.9,reach)
        self.text('Blue wedges: gun arcs.   Amber: torpedo tubes.   Bow points right.',x,r.bottom-66,12,MUTED)
        self.button('Close',x+w-100,r.bottom-55,100,30,lambda:setattr(self,'wiki_open',False))

    def set_wiki_page(self,page):self.wiki_page=page;self.wiki_scroll=0

    def draw_service_record(self,r,x,y,w):
        unit=self.world.entity(self.service_ship)
        book=self.world.chronicle.dossiers.get(self.service_ship)
        if unit is None and book is None:
            self.service_ship=None;return
        name=book['name'] if book else unit.name
        kind=book['kind'] if book else unit.kind
        side=book['side'] if book else unit.side
        self.text(self.compact(f'{SPECS[kind][0]}  {name}',w,22),x,y,22,GOLD);y+=32
        self.text(('Friendly' if self.world.mine(side) else 'Enemy')+f' • {kind}',x,y,14,MUTED);y+=26
        rows=[]
        if unit is not None and getattr(unit,'alive',False):
            rows.append(f'Afloat — hull {unit.hp:.0f}/{unit.max_hp}  ({unit.hp/unit.max_hp:.0%})')
            rows.append(f'Speed {unit.speed:.0f} knots • salvo {unit.salvo:.1f} • range {unit.gun_range:.1f} nm • torpedoes {unit.torpedoes}')
            rows.append(f'Individual character: {unit.quality_note()}')
            rows.append(f'Current orders: {unit.order}')
        if book:
            if book.get('commissioned') is not None:
                rows.append(f"Commissioned {stamp(book['commissioned'])} at {book['commissioned_at']}")
            if book.get('namesake'):
                rows.append(book['namesake']['reason'])
            rows.append(f"Steamed {book['distance']:.0f} nm • "
                        f"{span_days(book['minutes_underway']):.0f} days under way")
            if book.get('movement_note'):rows.append(book['movement_note'])
            rows.append(f"Fired {book['shots_fired']} salvos • {book['hits_landed']} hits • {book['damage_dealt']:.0f} damage dealt")
            rows.append(f"Took {book['hits_taken']} hits • {book['damage_taken']:.0f} damage absorbed")
            fate=book.get('fate')
            if fate:
                rows.append(f"LOST {stamp(fate['time'])} {fate['place']}")
                rows.append(f"Sunk by {fate['by'] or 'unknown'} ({fate['cause']})")
        for row in rows:self.text(self.compact(row,w),x,y,14,TEXT);y+=21
        y+=8
        kills=book['kills'] if book else []
        self.text(f'SHIPS SUNK — {len(kills)}',x,y,16,GOLD);y+=24
        if not kills:self.text('None.',x,y,14,MUTED);y+=21
        for kill in kills[:9]:
            self.text(self.compact(f"{stamp(kill['time'])}  {SPECS.get(kill['kind'],(kill['kind'],))[0]} {kill['victim']}  {kill['place']}",w),x,y,14,RED);y+=21
        y+=8
        fought=book['battles'] if book else []
        self.text(f'ENGAGEMENTS — {len(fought)}',x,y,16,GOLD);y+=24
        if not fought:self.text('None recorded.',x,y,14,MUTED);y+=21
        # What she did in each, not merely that she was there. Reading the
        # name of an action and then opening its report to work out whether
        # this ship sank anything in it was the commonest thing anybody had
        # to do with this screen.
        for title,battle,took in self.ship_actions(self.service_ship,book)[-6:]:
            if y>r.bottom-96:break
            if title is None:
                for kill in took:
                    self.text(self.compact('Sank the '+self.kill_phrase(kill)
                                           +f" {kill['place']}",w),x,y,13,RED);y+=19
                continue
            if battle is None:self.text(self.compact(title,w),x,y,14,TEXT);y+=21;continue
            self.button(self.compact(title,w-20),x,y,w,25,lambda b=battle:self.open_report(b));y+=27
            if took:
                for kill in took:
                    self.text(self.compact('    sank the '+self.kill_phrase(kill),w),
                              x,y,12,RED);y+=17
            else:
                self.text('    no sinkings',x,y,12,MUTED);y+=17
        by=r.bottom-55
        self.button('Close',x+w-100,by,100,30,self.close_service)

    def draw_officer_qualities(self,o,x,y,w):
        """What he is good at and how he goes about it, exactly.

        Shown the same way for the enemy's officers as for your own: a
        captured intelligence summary is worth as much as a fitness
        report, and knowing that the cruiser squadron ahead is led by a
        Close-action man who shoots at escorts first is the point.
        """
        import traits as trait_book
        import styles as style_book
        scope={'BB':f'{o.his} battleships','CL':f'{o.his} cruisers','CA':f'{o.his} cruisers',
               'DD':f'{o.his} destroyers','AP':f'{o.his} transports','AK':f'{o.his} transports'}
        reach=('every ship under '+o.his+' command' if o.flag else o.his+' own ship')
        self.text('APTITUDES',x,y,16,GOLD);y+=22
        if not o.traits:
            self.text('A sound officer with no particular speciality.',x,y,14,MUTED);y+=21
        for name in o.traits:
            trait=trait_book.BY_NAME.get(name)
            if trait is None:continue
            where=(', '.join(sorted({scope.get(k,k) for k in trait.classes}))
                   if trait.classes else reach)
            self.text(self.compact(f'{trait.name}: {trait.blurb}',w),x,y,14,TEXT);y+=19
            self.text(self.compact(f'    applies to {where}'+
                                   ('' if trait.classes else ''),w),x,y,12,MUTED);y+=19
        if len(o.traits)>1:
            self.text('No two officers stack the same aptitude; the combined '
                      'gain to any one figure stops at 10%.',x,y,12,MUTED);y+=19
        y+=4
        self.text('COMMAND STYLE',x,y,16,GOLD);y+=22
        if not o.styles:
            self.text(f'Carries out {o.his} orders as written.',x,y,14,MUTED);y+=21
        for name in o.styles:
            self.text(self.compact(style_book.describe(name),w),x,y,14,TEXT);y+=19
        if o.styles:
            force=next((f for f in self.world.formations if f.id==o.formation),None)
            if force is not None and not (self.world.mine(force.side) and not force.auto):
                line=f'{force.name}: {force.mission}'
                campaign=next((c for c in self.world.campaigns
                               if c.id==force.campaign),None)
                if campaign is not None:
                    line+=f' — {campaign.name}'
                self.text(self.compact(line,w),x,y,12,BLUE);y+=19
                if force.plan:
                    self.text(self.compact(f'Fighting under: {force.plan}',w),x,y,12,BLUE);y+=19
            elif force is not None:
                self.text(f'Under your direct orders; {o.his} preferences do not '
                          'override them.',x,y,12,MUTED);y+=19
        return y+6

    def draw_officer_record(self,r,x,y,w):
        """One man's war: where he has served, what he did, and what became of him."""
        o=self.world.officer(self.officer_record)
        if o is None:
            self.officer_record=None;return
        self.text(self.compact(o.full,w,22),x,y,22,GOLD);y+=30
        state={'Killed':'Killed in action','Retired':'Removed from the active list'}.get(o.status,'On the active list')
        tint=(226,120,110) if o.status=='Killed' else MUTED
        self.text(state+(f' — {o.note}' if o.note else ''),x,y,14,tint);y+=24
        ship=self.world.entity(o.ship) if o.ship is not None else None
        force=next((f for f in self.world.formations if f.id==o.formation),None)
        if force:
            self.text(self.compact(f'Flag officer commanding {force.name}'+
                                   (f', in {ship.name}' if ship else ''),w),x,y,14,BLUE);y+=22
        elif ship is not None:
            self.text(self.compact(f'In command of {ship.name} ({ship.spec[0]})',w),x,y,14,BLUE);y+=22
        elif o.status=='Active':
            self.text('Awaiting an appointment.',x,y,14,MUTED);y+=22
        served=span_days(max(0.0,self.world.time-o.joined))
        spell=(f'{served:.0f} days' if served<60 else
               f'{served/30.44:.0f} months' if served<730 else f'{served/365:.1f} years')
        sank=f'sunk by ships under {o.his} flag' if o.flag else f'sunk by {o.his} commands'
        self.text(f'{spell} on the list  •  {o.kills} {sank}'
                  f'  •  {len(o.battles)} actions',x,y,14,TEXT);y+=22
        self.text(f'{o.damage:.0f} damage done by ships under {o.his} command',
                  x,y,12,MUTED);y+=22
        if o.commendations:
            self.text(f'MENTIONED IN DESPATCHES — {len(o.commendations)}',x,y,14,GOLD);y+=20
            for mark in o.commendations[-3:]:
                self.text(self.compact(f"{stamp(mark['time'])}  as {mark['rank']}, "
                                       f"{mark['note']}",w),x,y,12,GOLD);y+=18
            y+=4
        y=self.draw_officer_qualities(o,x,y,w)
        self.text('COMMANDS HELD',x,y,16,GOLD);y+=23
        if not o.commands:self.text('None yet.',x,y,14,MUTED);y+=21
        for entry in o.commands[-7:]:
            until='present' if entry['to'] is None else stamp(entry['to'])
            if entry.get('kind')=='Flag':
                # A seagoing flag command names the force, and the ship behind
                # it is whichever one the flag was flying in.
                flew=self.world.entity(entry['ship'])
                rate=f' (flag in {flew.name})' if flew is not None else ''
                label=f"{entry['name']}{rate} — {stamp(entry['from'])} to {until}"
            else:
                label=f"{SPECS.get(entry.get('kind'),(entry.get('kind',''),))[0]} {entry['name']} — {stamp(entry['from'])} to {until}"
            target=self.world.entity(entry['ship'])
            if target is not None or entry['ship'] in self.world.chronicle.dossiers:
                self.button(self.compact(label,w-20),x,y,w,24,
                            lambda i=entry['ship']:self.open_service(i));y+=27
            else:
                self.text(self.compact(label,w),x,y,14,TEXT);y+=23
        y+=6
        self.text('ACTIONS FOUGHT',x,y,16,GOLD);y+=23
        if not o.battles:self.text('None.',x,y,14,MUTED);y+=21
        # With the ship he had at the time and what she sank under him, so
        # the record answers 'what did he actually do' without a trip
        # through the battle reports.
        for title,battle,took,aboard in self.officer_actions(o)[-4:]:
            if y>r.bottom-130:break
            if battle is None:self.text(self.compact(title,w),x,y,14,TEXT);y+=21;continue
            self.button(self.compact(title+(f'  —  in {aboard}' if aboard else ''),w-20),
                        x,y,w,24,lambda b=battle:self.open_report(b));y+=26
            for kill in took:
                self.text(self.compact('    sank the '+self.kill_phrase(kill),w),
                          x,y,12,RED);y+=17
        y+=6
        self.text('RECORD',x,y,16,GOLD);y+=23
        for entry in o.history[-5:]:
            y=self.wrap(f"{stamp(entry['time'])}  {entry['text']}",x,y,w,12,TEXT)
        by=r.bottom-96
        if self.world.mine(o.side) and o.status=='Active':
            self.button('Promote',x,by,88,30,lambda i=o.id:self.promote_officer(i))
            self.button('Demote',x+94,by,88,30,lambda i=o.id:self.demote_officer(i))
            self.button('Reassign',x+188,by,88,30,lambda i=o.id:self.open_posting(i))
            self.button('Dismiss',x+282,by,88,30,lambda i=o.id:self.dismiss_officer_now(i))
            self.button('Mention in despatches',x+376,by,w-376,30,
                        lambda i=o.id:self.commend_officer(i))
        self.button('Close',x+w-100,r.bottom-50,100,30,self.close_officer)

    def draw_flag_form(self,r,x,y,w):
        f=next((v for v in self.world.formations if v.id==self.flag_form),None)
        if f is None:
            self.flag_form=None;return
        self.text('DESIGNATE FLAGSHIP',x,y,22);y+=34
        admiral=self.world.formation_admiral(f.id)
        y=self.wrap(f'Which ship of {f.name} wears the flag. The admiral shifts '
                    f'{admiral.his if admiral else "the"} flag to her, and goes down with '
                    'her if she is lost.',x,y,w,14)+10
        members=sorted(self.world.members(f),key=lambda s:(s.kind!='BB',s.kind,s.name))
        # A force of a dozen ships used to show the first nine and no way to
        # reach the rest, so the back half of a big fleet could never be
        # given the flag at all.
        per=9
        self.flag_scroll=max(0,min(self.flag_scroll,max(0,len(members)-per)))
        if len(members)>per:
            self.text(f'{self.flag_scroll+1}–{min(len(members),self.flag_scroll+per)}'
                      f' of {len(members)}',x+w-90,y-20,12,MUTED)
        for s in members[self.flag_scroll:self.flag_scroll+per]:
            captain=self.world.ship_officer(s.id)
            self.card(f'{s.spec[0]}  {s.name}'+('   — wears the flag' if s.id==f.flagship else ''),
                      f'{s.hp/s.max_hp:.0%} health  /  '+(captain.listing if captain else 'no captain'),
                      x,y,w,lambda i=s.id:self.pick_flagship(f.id,i),s.id==f.flagship);y+=47
        if len(members)>per:
            self.button('Previous',x,r.bottom-50,110,30,
                        lambda:setattr(self,'flag_scroll',max(0,self.flag_scroll-per)))
            self.button('Next',x+120,r.bottom-50,110,30,
                        lambda:setattr(self,'flag_scroll',self.flag_scroll+per))
        self.button('Cancel',x+w-120,r.bottom-50,120,30,lambda:setattr(self,'flag_form',None))

    def draw_admiral_form(self,r,x,y,w):
        f=next((v for v in self.world.formations if v.id==self.admiral_form),None)
        if f is None:
            self.admiral_form=None;return
        self.text('APPOINT A FLAG OFFICER',x,y,22);y+=34
        current=self.world.formation_admiral(f.id)
        y=self.wrap(f'{f.name} is commanded by '+(current.full if current else 'nobody of flag rank')+
                    '. A flag officer lives aboard the flagship and the record of the '
                    'force follows them. Taking one who already has a force leaves that '
                    'one without a flag.',
                    x,y,w,14)+10
        from officers import rank_index, FLAG_RANKS
        # Your list never promotes a man into flag rank on its own, so the
        # eligible captains are shown here too: one click makes a commodore
        # and gives him the force. Senior unemployed admirals come first.
        pool=sorted([o for o in self.world.officers
                     if self.world.mine(o.side) and o.available and o.flag],
                    key=lambda o:(o.formation is not None,-rank_index(o.rank),-o.seniority))
        captains=sorted([o for o in self.world.officers
                         if self.world.mine(o.side) and o.status=='Active' and not o.flag
                         and rank_index(o.rank)>=rank_index('Captain')],
                        key=lambda o:-(o.seniority+o.kills*60))
        rows=[(o,False) for o in pool]+[(o,True) for o in captains]
        if not rows:
            self.text('Nobody on the list is fit for a flag.',x,y,14,MUTED);y+=28
        per=8
        self.admiral_scroll=max(0,min(self.admiral_scroll,max(0,len(rows)-per)))
        if len(rows)>per:
            self.text(f'{self.admiral_scroll+1}–{min(len(rows),self.admiral_scroll+per)}'
                      f' of {len(rows)}',x+w-90,y-20,12,MUTED)
        for o,raise_him in rows[self.admiral_scroll:self.admiral_scroll+per]:
            holding=next((v.name for v in self.world.formations if v.id==o.formation),None)
            if raise_him:
                ship=self.world.entity(o.ship) if o.ship is not None else None
                note=(f'promote to {FLAG_RANKS[0].lower()} and appoint — gives up '
                      +(ship.name if ship is not None else 'no ship'))
                fn=lambda i=o.id:self.raise_to_flag(f.id,i)
            else:
                note=(f'{o.kills} sunk  /  {len(o.battles)} actions  /  '+
                      (f'now commanding {holding}' if holding else 'unemployed'))
                fn=lambda i=o.id:self.pick_admiral(f.id,i)
            self.card(o.full,note,x,y,w,fn,o is current,
                      GOLD if raise_him else BLUE);y+=47
        if len(rows)>per:
            self.button('Previous',x+(210 if current else 0),r.bottom-50,105,30,
                        lambda:setattr(self,'admiral_scroll',max(0,self.admiral_scroll-per)))
            self.button('Next',x+(325 if current else 115),r.bottom-50,105,30,
                        lambda:setattr(self,'admiral_scroll',self.admiral_scroll+per))
        if current:
            self.button('Haul down the flag',x,r.bottom-50,200,30,lambda i=f.id:self.clear_admiral(i))
        self.button('Cancel',x+w-120,r.bottom-50,120,30,lambda:setattr(self,'admiral_form',None))

    def draw_posting_form(self,r,x,y,w):
        o=self.world.officer(self.posting_form)
        if o is None:
            self.posting_form=None;return
        self.text('REASSIGN',x,y,22);y+=34
        held=self.world.entity(o.ship) if o.ship is not None else None
        y=self.wrap(f'Give {o.full} another ship. '+
                    (f'{o.He} has {held.name} now, so {o.he} and her captain exchange '
                     'commands and neither ship is left without one.' if held is not None else
                     f'{o.He} has no ship, so whoever holds the one you pick goes back '
                     'on the list.'),
                    x,y,w,14)+10
        ships=sorted([s for s in self.world.ships if self.world.mine(s.side) and s.alive and not s.convoy],
                     key=lambda s:({'BB':0,'CA':1,'CL':2,'DD':3,'AP':4,'AK':5}.get(s.kind,9),s.name))
        per=8
        self.officer_scroll=max(0,min(self.officer_scroll,max(0,len(ships)-per)))
        for s in ships[self.officer_scroll:self.officer_scroll+per]:
            sitting=self.world.ship_officer(s.id)
            group=self.world.formation_for(s.id)
            if s.id==o.ship:note=f'{o.his} present command'
            elif sitting is None:note='vacant — no exchange needed'
            elif held is not None:note=f'exchange with {sitting.listing}'
            else:note=f'{sitting.listing} stands down'
            self.card(f'{s.spec[0]}  {s.name}',note+'  /  '+(group.name if group else 'independent'),
                      x,y,w,lambda i=s.id:self.post_officer(o.id,i),s.id==o.ship);y+=47
        if len(ships)>per:
            self.button('Previous',x,r.bottom-50,110,30,lambda:setattr(self,'officer_scroll',max(0,self.officer_scroll-per)))
            self.button('Next',x+120,r.bottom-50,110,30,lambda:setattr(self,'officer_scroll',self.officer_scroll+per))
        self.button('Cancel',x+w-120,r.bottom-50,120,30,lambda:setattr(self,'posting_form',None))

    def draw_command_modal(self):
        shade=pg.Surface((self.w,self.h),pg.SRCALPHA);shade.fill((0,5,10,220));self.screen.blit(shade,(0,0))
        if self.fleet_on_top():
            # The fleet screen is a reading room, not a form: it wants the
            # whole window rather than the 720-pixel card the others use.
            fw=min(self.w-60,1200);fh=min(self.h-60,800)
            r=pg.Rect(self.w//2-fw//2,self.h//2-fh//2,fw,fh)
            pg.draw.rect(self.screen,PANEL,r,border_radius=10)
            self.draw_fleet_screen(r);return
        r=pg.Rect(self.w//2-360,self.h//2-320,720,640);pg.draw.rect(self.screen,PANEL,r,border_radius=10)
        x=r.x+24;y=r.y+22;w=r.w-48
        if self.wiki_open:self.draw_wiki(r,x,y,w);return
        if self.posting_form:self.draw_posting_form(r,x,y,w);return
        if self.flag_form:self.draw_flag_form(r,x,y,w);return
        if self.admiral_form:self.draw_admiral_form(r,x,y,w);return
        if self.officer_record:self.draw_officer_record(r,x,y,w);return
        if self.service_ship:self.draw_service_record(r,x,y,w);return
        if self.journal_form:self.draw_journal_form(r,x,y,w);return
        if self.formation_form:self.draw_formation_form(r,x,y,w);return
        if self.assign_ships:
            self.text('ASSIGN TO TASK FORCE',x,y,22);y+=38
            names=', '.join(self.world.entity(uid).name for uid in self.assign_ships)
            self.text(self.compact(f'{len(self.assign_ships)} selected: '+names,w),x,y,16,BLUE);y+=32
            self.text('Choose a destination. Ships transfer automatically from their old group.',x,y,14,MUTED);y+=32
            groups=[f for f in self.world.formations if self.world.mine(f.side) and f.kind=='Task force']
            self.assign_scroll=min(self.assign_scroll,max(0,len(groups)-7))
            for f in groups[self.assign_scroll:self.assign_scroll+7]:
                self.card(f.name,f'{len(self.world.members(f))} ships / {f.mission} — click to assign',x,y,w,lambda f=f:self.assign_selected_ships(f));y+=47
            self.button('Previous',x,y,120,28,lambda:setattr(self,'assign_scroll',max(0,self.assign_scroll-7)))
            self.button('Next',x+130,y,120,28,lambda:setattr(self,'assign_scroll',self.assign_scroll+7))
            self.button('Create new task force',x,r.bottom-55,230,32,self.assign_selected_ships)
            self.button('Cancel',x+w-120,r.bottom-55,120,32,lambda:setattr(self,'assign_ships',None));return
        if self.report_battle:
            b=next((b for b in self.world.battles if b.id==self.report_battle),None)
            if not b:self.report_battle=None;return
            self.text(self.compact(b.name,w,22),x,y,22,GOLD);y+=30
            self.text(self.compact(f'{b.category} • {stamp(b.started)} • '+
                                   ('in progress' if b.ended is None else b.result),w),x,y,14,MUTED);y+=26
            # Every participant is a link to that ship's own service record.
            self.text('SHIPS ENGAGED',x,y,16,GOLD);y+=24
            entries=sorted(b.forces.items(),key=lambda kv:(not self.world.mine(kv[1]['side']),kv[1]['type']))
            per=min(9,max(3,(r.bottom-230-y)//28))
            self.report_scroll=max(0,min(self.report_scroll,max(0,len(entries)-per)))
            for key,v in entries[self.report_scroll:self.report_scroll+per]:
                final=b.final_states.get(key)
                state='lost' if final and final['status']=='Lost' else 'survived' if final else 'engaged'
                label=f"{v['side'][0]}  {v['type']}  {v['name']}  — {state}"
                unit=self.world.entity(int(key))
                if isinstance(unit,Island) or int(key) not in self.world.chronicle.dossiers:
                    self.text(self.compact(label,w),x,y+5,14,MUTED);y+=28;continue
                self.button(self.compact(label,w-20),x,y,w,26,
                            lambda k=int(key):self.open_service(k,back=b.id));y+=28
            if len(entries)>per:
                self.button('Previous',x,y,110,26,lambda:setattr(self,'report_scroll',max(0,self.report_scroll-per)))
                self.button('Next',x+120,y,110,26,lambda:setattr(self,'report_scroll',self.report_scroll+per))
                self.text(f'{self.report_scroll+1}–{min(len(entries),self.report_scroll+per)} / {len(entries)}',x+245,y+6,12,MUTED)
                y+=32
            y+=6
            sunk=[v for v in b.losses if v.get('category','Ship')=='Ship']
            self.text(f'SHIPS SUNK — {len(sunk)}',x,y,16,GOLD);y+=24
            if not sunk:self.text('No ships sunk.',x,y,14,MUTED);y+=21
            for v in sunk[:6]:
                killer=v.get('by')
                self.text(self.compact(f"{SPECS.get(v['type'],(v['type'],))[0] if v['type'] in SPECS else v['type']} "
                                       f"{v['name']} ({v['side']}) — sunk by {killer or 'unknown'}",w),x,y,14,RED);y+=21
            by=r.bottom-55
            self.button('Close',x+w-100,by,100,30,lambda:setattr(self,'report_battle',None));return
        if self.rename_form:
            self.text('RENAME FORMATION',x,y,22);y+=48
            self.text(self.rename_text+'|',x,y,22,BLUE);y+=50
            self.wrap('Type a name. Enter saves it; Escape cancels.',x,y,w,16)
            return
        if self.capability_open:
            self.text('SHIP CAPABILITIES',x,y,22);y+=40
            keys=[]
            for u in self.selected_entities():
                key=u.kind if isinstance(u,Ship) else u.role if isinstance(u,Plane) else None
                if key and key not in keys:keys.append(key)
            for key in keys[:4]:
                title,desc,stats=CAPABILITIES[key]
                self.text((self.world.entity(self.selected[0]).spec[0] if len(keys)==1 and isinstance(self.world.entity(self.selected[0]),Ship) else key)+' / '+title,x,y,16,BLUE);y+=26
                y=self.wrap(desc,x,y,w,14,TEXT);y=self.wrap(stats,x,y,w,14,GOLD)+15
            self.button('Close',x,r.bottom-55,w,32,lambda:setattr(self,'capability_open',False));return
        f=next((f for f in self.world.formations if f.id==self.roster_form),None)
        if not f:self.roster_form=None;return
        self.text(self.compact(f.name,w,22),x,y,22);y+=32
        self.text(f'{len(self.world.members(f))} members / Changes apply immediately. Done closes this window.',x,y,14,BLUE);y+=25
        self.text('Add transfers from the listed group. Distant ships sail to join you.',x,y,14,MUTED);y+=25
        units=[u for u in (self.world.ships if f.kind=='Task force' else self.world.planes) if u.side==f.side and not getattr(u,'convoy',False) and (u.alive if isinstance(u,Ship) else u.status!='Lost' and u.role==f.role)]
        self.roster_scroll=min(self.roster_scroll,max(0,len(units)-8))
        for u in units[self.roster_scroll:self.roster_scroll+8]:
            g=self.world.formation_for(u.id);label=(u.spec[0] if isinstance(u,Ship) else u.role)+' / '+u.name
            joined=u.id in f.members
            self.text(self.compact(label,w-125),x,y,16,BLUE if joined else TEXT)
            self.text(self.compact('In this group' if joined else 'From: '+(g.name if g else 'Independent / reserve'),w-125),x,y+22,12,MUTED)
            self.button('Remove' if joined else 'Add',x+w-110,y,110,34,lambda uid=u.id:self.toggle_member(f,uid),joined);y+=47
        self.text(self.compact(self.roster_note,w),x,y,14,GOLD);y+=27
        self.button('Previous',x,y,120,28,lambda:setattr(self,'roster_scroll',max(0,self.roster_scroll-8)))
        self.button('Next',x+130,y,120,28,lambda:setattr(self,'roster_scroll',self.roster_scroll+8))
        self.button('Done',x+w-120,y,120,28,self.close_roster)

    def toggle_member(self,f,uid):
        unit=self.world.entity(uid)
        if uid in f.members:
            self.world.detach(uid);self.roster_note=f'{unit.name} removed. It is now independent.'
        else:
            self.world.assign_member(f,uid);self.roster_note=f'{unit.name} added to {f.name}.'
        self.selected=[u.id for u in self.world.members(f)]

    def close_roster(self):self.roster_form=None

    def command_event(self,e):
        if not self.modal_active():return False
        if e.type==pg.KEYDOWN:
            if e.key==pg.K_ESCAPE:
                if self.posting_form:self.posting_form=None
                elif self.flag_form:self.flag_form=None
                elif self.admiral_form:self.admiral_form=None
                elif self.service_ship:self.close_service()
                elif self.officer_record:self.close_officer()
                elif self.fleet_open:
                    # Back out one layer at a time: the picker, then the screen.
                    if self.fleet_appoint is not None:self.fleet_appoint=None
                    elif self.fleet_transfer is not None:self.fleet_transfer=None
                    else:self.close_fleet_screen()
                else:
                    self.roster_form=None;self.rename_form=None;self.capability_open=False
                    self.report_battle=None;self.assign_ships=None;self.wiki_open=False
                    self.formation_form=None
                    if self.journal_form:self.close_journal()
                    self.typing(False)
            elif self.journal_form:
                spans=self.journal_spans(getattr(self,'journal_box',pg.Rect(0,0,600,0)).w-24)
                if e.key==pg.K_BACKSPACE:self.journal_delete(True)
                elif e.key==pg.K_DELETE:self.journal_delete(False)
                elif e.key==pg.K_RETURN:self.journal_insert('\n')
                elif e.key in (pg.K_LEFT,pg.K_RIGHT,pg.K_UP,pg.K_DOWN,pg.K_HOME,pg.K_END):
                    self.journal_move(e.key,spans)
                elif e.unicode.isprintable() or e.unicode=='\t':
                    self.journal_insert(e.unicode)
            elif self.rename_form:
                if e.key==pg.K_RETURN:
                    f=next((f for f in self.world.formations if f.id==self.rename_form),None)
                    if f and self.rename_text.strip():f.name=self.rename_text.strip()[:48]
                    self.rename_form=None;self.typing(False)
                elif e.key==pg.K_BACKSPACE:self.rename_text=self.rename_text[:-1]
                elif len(self.rename_text)<48 and e.unicode.isprintable():self.rename_text+=e.unicode
        elif self.fleet_on_top() and self.fleet_event(e):return True
        elif e.type==pg.MOUSEBUTTONDOWN and e.button==1:
            # A click in the text box places the caret rather than pressing a button.
            if self.journal_form and getattr(self,'journal_box',None) and self.journal_box.collidepoint(e.pos):
                self.journal_click(e.pos,self.journal_box,
                                   self.journal_spans(self.journal_box.w-24),self.journal_top)
                return True
            for rect,fn in reversed(self.modal_buttons):
                if rect.collidepoint(e.pos):fn();break
        elif e.type==pg.MOUSEWHEEL and self.fleet_on_top():self.fleet_wheel(e.y)
        elif e.type==pg.MOUSEWHEEL and self.report_battle:self.report_scroll=max(0,self.report_scroll-e.y*3)
        elif e.type==pg.MOUSEWHEEL and self.roster_form:self.roster_scroll=max(0,self.roster_scroll-e.y*3)
        elif e.type==pg.MOUSEWHEEL and self.assign_ships:self.assign_scroll=max(0,self.assign_scroll-e.y*3)
        elif e.type==pg.MOUSEWHEEL and self.wiki_open:self.wiki_scroll=max(0,self.wiki_scroll-e.y*3)
        elif e.type==pg.MOUSEWHEEL and self.posting_form:self.officer_scroll=max(0,self.officer_scroll-e.y*3)
        elif e.type==pg.MOUSEWHEEL and self.flag_form:self.flag_scroll=max(0,self.flag_scroll-e.y*3)
        elif e.type==pg.MOUSEWHEEL and self.admiral_form:self.admiral_scroll=max(0,self.admiral_scroll-e.y*3)
        elif e.type==pg.MOUSEWHEEL and self.journal_form:self.journal_scroll=max(0,self.journal_scroll-e.y*2)
        return e.type not in (pg.QUIT,pg.VIDEORESIZE)

