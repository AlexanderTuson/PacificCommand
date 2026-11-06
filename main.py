"""Run with python main.py. No network or external assets required."""
import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = '1'
import math
from pathlib import Path
import sys
import pygame as pg
from simulation import (datestamp, calendar, World, Ship, Plane, Island,
                        Division, SPECS, WIDTH, HEIGHT)
from panels import CommandPanels
from chart import ChartArtwork
from audio import Audio
from command_ui import OperationsUI
from fleet_screen import FleetScreen
from mapeditor import MapEditor
from geography import inside
from nations import nation
from diplomacy import UNCLAIMED

ROOT = Path(__file__).resolve().parent
SAVE = ROOT / 'campaign_save.json'
BG=(8,12,18); PANEL=(16,24,33); EDGE=(65,84,97); TEXT=(234,240,236)
MUTED=(132,157,169); BLUE=(88,205,224); RED=(245,127,112); GOLD=(231,192,115)
GREEN=(133,177,139)
ZOOM_MAX=40
# Simulated minutes per real second. A campaign is meant to run for months,
# so the strategic settings move the calendar in days a second; the clock
# drops itself back to tactical pace the moment shooting starts, which is
# what keeps an engagement an afternoon's work rather than a blur.
SPEEDS=[('Action',1),('Close',12),('Cruise',240),('Transit',1440),('Strategic',4320)]
TACTICAL_CAP=12
# The largest slice handed to the world at once. The world subdivides this
# itself, finely where something is happening and coarsely where nothing is.
MAX_CHUNK=30.0

def color(side): return BLUE if side=='Blue' else RED if side=='Red' else GOLD

class App(OperationsUI, FleetScreen, Audio, CommandPanels, ChartArtwork, MapEditor):
    def __init__(self):
        pg.init()
        self.screen=pg.display.set_mode((1440,900),pg.RESIZABLE)
        pg.display.set_caption('Pacific Command | The Inner Passages')
        self.fonts={n:pg.font.SysFont('segoeui',n) for n in (12,14,16,18,22,28,36)}
        self.mono=pg.font.SysFont('consolas',14)
        self.world=World()
        self.selected=[s.id for s in self.world.ships if self.world.mine(s.side) and s.group=='Surface group']
        self.paused=True
        self.speed=10
        self.zoom=1
        self.hover=None;self.hover_count=0
        self.stack_at=None;self.stack_index=0
        self.center=[WIDTH/2,HEIGHT/2]
        self.mode='Select'
        self.tab='Fleet'
        self.buttons=[]
        self.scroll=0
        self.help=True
        self.toast=''
        self.toast_until=0
        self.drag=None
        self.pan=None
        self.pan_button=None
        self.click_start=None
        self.click_shift=False
        self.running=True
        self.auto_pause=True
        self.facility='Coastal batteries'
        self.selected_province=None
        self.accumulator=0
        self.init_panels()
        self.init_command_ui()
        self.init_fleet_screen()
        self.init_audio()
        self.init_map_editor()
        self.layout()
        group=next((f for f in self.world.formations if self.world.mine(f.side) and f.name=='Surface group'),None)
        if group:self.choose_formation(group)

    def layout(self):
        self.w,self.h=self.screen.get_size()
        self.panel=pg.Rect(self.w-442,78,430,self.h-92)
        self.map=pg.Rect(14,206,self.w-470,self.h-362)
        self.scale=min(self.map.w/WIDTH,self.map.h/HEIGHT)*self.zoom

    def text(self,text,x,y,size=16,c=TEXT):
        self.screen.blit(self.fonts[size].render(str(text),True,c),(x,y))

    def wrap(self,text,x,y,width,size=14,c=MUTED):
        line=''
        for word in text.split():
            trial=line+' '+word if line else word
            if self.fonts[size].size(trial)[0]>width and line:
                self.text(line,x,y,size,c); y+=size+5; line=word
            else: line=trial
        self.text(line,x,y,size,c)
        return y+size+5

    def button(self,label,x,y,w,h,fn,active=False,disabled=False):
        rect=pg.Rect(x,y,w,h)
        hover=rect.collidepoint(pg.mouse.get_pos()) and not self.help
        bg=(38,69,80) if active else (31,48,61) if hover else (23,38,50)
        pg.draw.rect(self.screen,bg,rect,border_radius=5)
        pg.draw.rect(self.screen,BLUE if active else EDGE,rect,1,border_radius=5)
        font=self.fonts[14]
        surf=font.render(label,True,(75,94,106) if disabled else BLUE if active else TEXT)
        self.screen.blit(surf,surf.get_rect(center=rect.center))
        if not disabled:self.buttons.append((rect,fn))

    def world_to_screen(self,x,y):
        return (round(self.map.centerx+(x-self.center[0])*self.scale),round(self.map.centery+(y-self.center[1])*self.scale))

    def screen_to_world(self,pos):
        return [max(0,min(WIDTH,(pos[0]-self.map.centerx)/self.scale+self.center[0])),max(0,min(HEIGHT,(pos[1]-self.map.centery)/self.scale+self.center[1]))]

    def message(self,text):
        self.toast=text;self.toast_until=pg.time.get_ticks()+5500

    # What each order is actually asking the player to click, and what the
    # ships will do once they get there.
    MODE_HINT={
        'Engage':'Engage: click an enemy ship or harbour. They will fight at the '
                 'top of their gun range, angled so the broadside bears without '
                 'presenting the whole side.',
        'Torpedo attack':'Torpedo attack: click an enemy ship. They will close to '
                         'torpedo water, fire, and turn out to reload.',
        'Bombard':'Bombard: click an enemy or unclaimed harbour. They will shell it '
                  'until the battery is out and the garrison broken, then cease fire.',
        'March':'March: click any ground on the same island. Troops cannot cross '
                'water, and they go by road where there is one.',
        'Besiege':'Besiege: click a settlement that is not yours. They will march on '
                  'it, break the garrison, and take it.',
        'Embark':'Embark: click one of your marine transports lying within reach.',
    }

    def set_mode(self,mode):
        self.mode=mode
        if mode=='Select':return
        self.message(self.MODE_HINT.get(
            mode,f'{mode}: click a destination or target on the chart.'))

    def pick_province(self,pos):
        """Click bare land to select the district under the pointer.

        Only fires when nothing else was hit, so it never gets in the way
        of picking up a ship or a base; clicking open water clears it.
        """
        land=getattr(self.world.board,'landform',None)
        if land is None:return False
        point=self.screen_to_world(pos)
        province=land.province_at(*point)
        if province is None or not land.solid(int(point[0]),int(point[1])):
            if self.selected_province is not None:
                self.selected_province=None
                return True
            return False
        self.selected_province=province['id']
        self.selected=[];self.selected_formation=None
        self.tab='Bases'
        return True

    def selected_entities(self):
        return [self.world.entity(i) for i in self.selected if self.world.entity(i)]

    def choose(self,ids):
        self.selected=ids;self.mode='Select';self.selected_formation=None
        if ids:self.selected_province=None
        if len(ids)==1:self.unit_view=True
        unit=self.world.entity(ids[0]) if ids else None
        if isinstance(unit,Ship):self.tab='Fleet'
        elif isinstance(unit,Division):self.tab='Army'
        elif isinstance(unit,Plane):self.tab='Air wing'
        elif isinstance(unit,Island):self.tab='Bases'

    def issue(self,point,target=None):
        if self.mode in ('Draw patrol','Draw line'):self.patrol_points.append(point);return
        if self.mode=='Patrol region':
            f=self.selected_group();region=self.world.board.region_at(*point)
            if f and region:
                ok,msg=self.world.patrol_area(f,region);self.message(msg)
                if ok:self.mode='Select'
            elif f:self.message('That is not a sea area. Click open water.')
            return
        units=self.selected_entities()
        ships=[s for s in units if isinstance(s,Ship) and self.world.mine(s.side) and s.alive]
        planes=[p for p in units if isinstance(p,Plane) and self.world.mine(p.side) and p.status!='Lost']
        troops=[u for u in units if isinstance(u,Division) and self.world.mine(u.side)
                and u.alive and not u.embarked]
        if troops:
            self.order_troops_at(troops,point,target)
            return
        if self.mode in ('Rebase','Defend base'):
            if not isinstance(target,(Ship,Island)) or not self.world.mine(target.side):
                self.message('Choose a friendly carrier, seaplane tender, or airfield.');return
            if self.mode=='Defend base' and any(p.role!='Fighter' for p in planes):
                self.message('Base defense requires a fighter squadron.');return
            count=self.world.rebase([p.id for p in planes],target.id)
            f=self.selected_group()
            if self.mode=='Defend base' and not f and count:
                f=self.world.make_formation([p.id for p in planes if p.home==target.id],name=target.name+' Defense')
                if f:self.selected_formation=f.id
            if f and count:
                f.home=target.id;f.target=target.id;f.mission='Defend base' if self.mode=='Defend base' else 'Rebase'
            self.message(f'{count} aircraft rebasing; {len(planes)-count} unavailable, out of range, or incompatible.')
            self.mode='Select';return
        if self.mode in ('Strike','Scout','CAP'):
            if self.mode=='Strike' and (not target or isinstance(target,Plane) or self.world.mine(target.side) or target.side==UNCLAIMED):
                self.message('Select an enemy ship contact or enemy island.');return
            mission=f'Strike:{self.facility}' if self.mode=='Strike' else self.mode
            eligible=[p for p in planes if (self.mode!='CAP' or p.role=='Fighter') and (self.mode!='Strike' or p.role!='Scout')]
            if self.mode=='Strike':
                eligible=[p for p in eligible if self.world.strike_feasible(p,point,self.recovery_base)]
            count=self.world.launch([p.id for p in eligible],mission,point,target.id if target else None)
            assigned=0
            for p in eligible:
                if p.airborne:
                    assigned+=1
                    if not self.selected_group():self.world.detach(p.id)
                    p.mission=mission;p.destination=list(point);p.target=target.id if target else None
                    if self.recovery_base:p.home=self.recovery_base
            if not planes:self.message('Select aircraft in the Air wing tab first.');return
            f=self.selected_group()
            if f:
                f.mission=mission;f.destination=list(point);f.target=target.id if target else None
                if self.recovery_base:f.home=self.recovery_base
            self.message(f'{assigned} aircraft tasked; {count} launched; {len(planes)-assigned} unavailable or incompatible.')
        elif self.mode in ('Land marines','Supply','Engage','Torpedo attack','Bombard','Repair'):
            if self.mode in ('Land marines','Supply','Repair') and not isinstance(target,Island):
                self.message('Choose an island.');return
            if self.mode=='Engage' and (not target or self.world.mine(target.side) or isinstance(target,Plane)
                                        or (target.side=='Neutral' and not isinstance(target,Island))):
                self.message('Choose an enemy ship contact, or a harbour you mean to take.');return
            # A torpedo attack is made on a ship. There is nothing to aim a
            # torpedo at ashore, and a bombardment is made on a place.
            if self.mode=='Torpedo attack' and (not isinstance(target,Ship) or self.world.mine(target.side)):
                self.message('Choose an enemy ship contact. Torpedoes are no use against a harbour.');return
            if self.mode=='Bombard':
                if not isinstance(target,Island):
                    self.message('Choose a harbour to bombard.');return
                if self.world.mine(target.side):
                    self.message('That harbour is yours.');return
                if target.landlocked:
                    self.message(f'{target.name} is inland; no ship can reach it.');return
                if target.battery<=0 and target.garrison<=self.world.BOMBARD_DONE:
                    self.message(f'{target.name} is already beaten down.');return
            eligible=[s for s in ships
                      if self.mode in ('Engage','Repair','Bombard')
                      or self.mode=='Torpedo attack' and s.torpedoes>0
                      or self.mode=='Land marines' and s.hold
                      or self.mode=='Supply' and s.cargo>0]
            if not eligible:
                self.message('No selected ship has torpedoes left.' if self.mode=='Torpedo attack'
                             else 'Select ships with the required troops, cargo, or weapons.');return
            if self.mode=='Repair' and (not self.world.mine(target.side) or target.level<1):
                self.message('Repair needs a friendly harbour of at least level 1.');return
            if self.mode=='Supply' and not self.world.mine(target.side):self.message('Supplies can only be unloaded at friendly islands.');return
            if self.mode=='Land marines' and self.world.mine(target.side):self.message('This island is already friendly.');return
            # Orders against a base steer to its anchorage, not the buildings ashore.
            if isinstance(target,Island):point=target.anchor
            f=self.selected_group()
            if f:
                f.mission=self.mode;f.target=target.id;f.destination=point
            self.world.order_ships([s.id for s in eligible],self.mode,point,target.id,
                                   manual=f is None,
                                   intent=self.world.ORDER_INTENT.get(self.mode))
            if f and self.mode=='Land marines':
                for escort in ships:
                    if escort not in eligible:self.world.order_ships([escort.id],'Move',point,manual=False)
            self.message(f'{self.mode} order issued to {len(eligible)} ships.')
        else:
            if not ships:self.message('Select a friendly ship or group first.');return
            f=self.selected_group()
            if f:f.mission='Move';f.destination=point;f.target=None
            if len(ships)==1:self.world.order_ships([ships[0].id],'Move',point,manual=f is None)
            else:self.world.move_group(ships,point,manual=f is None,f=f)
            shape=f.shape.lower() if f and f.shape!='Screen' else 'a close screen'
            self.message(f'Move order issued to {len(ships)} ships; forming {shape}.')
        self.mode='Select'

    def order_troops_at(self,troops,point,target=None):
        """A click on the chart with regiments selected.

        Troops have their own small vocabulary and their own dispatch,
        because `order_ships` walks the ship list and its landlocked
        guard gives up on the whole call rather than on one unit.
        """
        ids=[u.id for u in troops]
        if self.mode=='Fortify':
            from simulation import DIGGERS
            diggers=[u for u in troops if u.kind in DIGGERS]
            if not diggers:
                self.message('Only infantry and marines dig.');self.mode='Select';return
            near=[(self.world.near_line(point,f)[0],f)
                  for f in self.world.fortifications if self.world.mine(f.side)]
            if not near:
                self.message('No line has been marked out yet.');self.mode='Select';return
            gap,work=min(near,key=lambda row:row[0])
            if gap>8:
                self.message('That is not near a line of ours.');self.mode='Select';return
            n=self.world.order_troops([u.id for u in diggers],'Fortify',
                                      work.path[0],work.id)
            self.message(f'{n} formation(s) digging; the line is '
                         f'{work.progress:.0f}% done.')
        elif self.mode=='Embark':
            if not isinstance(target,Ship) or not self.world.mine(target.side) or target.kind!='AP':
                self.message('Choose one of your own marine transports.');return
            done=0
            for u in troops:
                ok,why=self.world.embark(u,target)
                if ok:done+=1
                else:self.message(why)
            if done:self.message(f'{done} regiment(s) aboard {target.name}.')
        elif self.mode=='Besiege':
            if not isinstance(target,Island) or self.world.mine(target.side):
                self.message('Choose a settlement that is not already yours.');return
            n=self.world.order_troops(ids,'Besiege',[target.x,target.y],target.id)
            self.message(f'{n} regiment(s) marching on {target.name}.')
        else:
            spot=[target.x,target.y] if isinstance(target,Island) else point
            n=self.world.order_troops(ids,'March',spot)
            self.message(f'{n} regiment(s) on the march.'
                         if n else 'No way overland to that ground.')
        self.mode='Select'

    def hit_entity(self,pos):
        candidates=[]
        for e in self.world.ships+self.world.islands+self.world.planes+self.world.infantry:
            if self.mode in ('Rebase','Defend base','Repair','Land marines','Supply','Bombard') and isinstance(e,Plane):continue
            if isinstance(e,Ship) and not e.alive:continue
            if isinstance(e,Plane) and not e.airborne:continue
            # A regiment in a transport's hold is not on the chart.
            if isinstance(e,Division) and (not e.alive or e.embarked):continue
            if not self.world.mine(e.side) and not isinstance(e,Island):
                contact=self.world.contacts[self.world.me].get(e.id)
                if not contact:continue
                x,y=contact[:2]
            else:x,y=e.x,e.y
            sx,sy=self.world_to_screen(x,y)
            d=math.hypot(pos[0]-sx,pos[1]-sy)
            base=isinstance(e,Island)
            if base and self.mode in ('Land marines','Supply','Repair','Engage','Bombard','Select','Move'):
                reach=int((16 if e.capital else 12)+min(5,self.zoom*.5))+8
            elif base:reach=max(24,3*self.scale)
            elif isinstance(e,Division):reach=11
            else:reach=max(14,int(13*self.ship_zoom()))
            # A base marker is large, so a ship sitting in its harbour must still be clickable.
            if d<reach:candidates.append((base,d,e))
        return min(candidates,key=lambda p:(p[0],p[1]))[2] if candidates else None

    def hit_stack(self,pos):
        """Everything under the cursor, nearest first, ships ahead of bases."""
        stack=[]
        for e in self.world.ships+self.world.islands+self.world.planes+self.world.infantry:
            if self.mode in ('Rebase','Defend base','Repair','Land marines','Supply','Bombard') and isinstance(e,Plane):continue
            if isinstance(e,Ship) and not e.alive:continue
            if isinstance(e,Plane) and not e.airborne:continue
            # A regiment in a transport's hold is not on the chart.
            if isinstance(e,Division) and (not e.alive or e.embarked):continue
            if not self.world.mine(e.side) and not isinstance(e,Island):
                contact=self.world.contacts[self.world.me].get(e.id)
                if not contact:continue
                x,y=contact[:2]
            else:x,y=e.x,e.y
            sx,sy=self.world_to_screen(x,y)
            d=math.hypot(pos[0]-sx,pos[1]-sy)
            base=isinstance(e,Island)
            if base and self.mode in ('Land marines','Supply','Repair','Engage','Bombard','Select','Move'):
                reach=int((16 if e.capital else 12)+min(5,self.zoom*.5))+8
            elif base:reach=max(24,3*self.scale)
            elif isinstance(e,Division):reach=11
            else:reach=max(14,int(13*self.ship_zoom()))
            if d<reach:stack.append((base,d,e))
        stack.sort(key=lambda p:(p[0],p[1]))
        return [e for _,_,e in stack]

    def pick_from_stack(self,pos):
        """Click a pile of ships repeatedly to step down through it.

        Moored squadrons overlap badly at close range, and the ship you want is
        often the one underneath. Clicking the same spot again takes the next
        one down rather than reselecting the top of the heap.
        """
        stack=self.hit_stack(pos)
        if not stack:
            self.stack_at=None;self.stack_index=0;return None
        if self.stack_at and math.dist(self.stack_at,pos)<14 and len(stack)>1:
            self.stack_index=(self.stack_index+1)%len(stack)
        else:
            self.stack_index=0
        self.stack_at=pos
        if len(stack)>1:
            self.message(f'{stack[self.stack_index].name}  —  {self.stack_index+1} of {len(stack)} here; click again for the next.')
        return stack[self.stack_index]

    def hold(self):
        f=self.selected_group()
        if f:f.mission='Hold';f.polygon=[];f.waypoints=[]
        self.world.order_ships([u.id for u in self.selected_entities() if self.world.mine(u.side)],'Hold',manual=f is None)
        for p in self.selected_entities():
            if isinstance(p,Plane) and self.world.mine(p.side) and p.airborne:p.mission='Return'
        self.message('Ships hold position.')

    def split_selected(self):
        troops=[u for u in self.selected_entities()
                if isinstance(u,Division) and self.world.mine(u.side) and u.alive]
        if len(troops)!=1:
            self.message('Select one division to break up.');return
        parts=self.world.split_division(troops[0])
        if not parts:
            self.message('There is nothing to split: she is one regiment.');return
        self.choose([p.id for p in parts])
        self.tab='Army'
        self.message(f'{len(parts)} regiments now manoeuvre separately.')

    def merge_selected(self):
        troops=[u for u in self.selected_entities()
                if isinstance(u,Division) and self.world.mine(u.side) and u.alive]
        lead,why=self.world.merge_divisions(troops)
        self.message(why)
        if lead is not None:
            self.choose([lead.id]);self.tab='Army'

    def halt_troops(self):
        troops=[u for u in self.selected_entities()
                if isinstance(u,Division) and self.world.mine(u.side)]
        self.world.order_troops([u.id for u in troops],'Hold')
        self.message(f'{len(troops)} regiment(s) halted.')

    def delegate(self):
        for s in self.selected_entities():
            if isinstance(s,Ship) and self.world.mine(s.side):s.auto=not s.auto
        f=self.selected_group()
        if f:f.auto=not f.auto
        self.world.ai_timer=0
        self.message('Delegation toggled for selected ships.')

    def cycle_weapons(self):
        options=['All weapons','Guns only','Torpedoes only','Hold fire']
        ships=[s for s in self.selected_entities() if isinstance(s,Ship) and self.world.mine(s.side)]
        if ships:
            setting=options[(options.index(ships[0].weapons)+1)%len(options)]
            for s in ships:s.weapons=setting

    def save(self):
        try:self.world.save(SAVE);self.message('Campaign saved.')
        except OSError as e:self.message(f'Could not save: {e}')

    def open_wiki(self):
        self.wiki_open=True;self.wiki_scroll=0;self.paused=True

    def export_chronicle(self):
        y,m,d,hh,mm=calendar(self.world.time)
        path=ROOT/f'chronicle-{y}{m:02}{d:02}-{hh:02}{mm:02}.json'
        try:
            self.world.chronicle.export(self.world,path)
            self.message(f'Chronicle written to {path.name} ({path.stat().st_size//1024} KB).')
        except OSError as e:self.message(f'Could not export chronicle: {e}')

    def load(self):
        try:
            self.world=World.load(SAVE);self.paused=True;self.accumulator=0;self.selected=[]
            self.init_command_ui();self.setup_open=False;self.help=False;self.reset_view();self.scroll=0
            self.message('Campaign loaded and paused.')
        except (OSError,ValueError,KeyError,TypeError) as e:self.message(f'Could not load campaign: {e}')

    def render(self):
        self.layout();self.buttons=[]
        self.screen.fill(BG)
        self.text('PACIFIC / COMMAND',22,15,28)
        self.text(self.compact(nation(self.world.nations[self.world.me])['name']+'  /  vs  '+nation(self.world.nations['Red'])['name'],self.w-420,12),24,51,12,MUTED)
        self.text(datestamp(self.world.time),self.w-600,20,22,GOLD)
        if self.tactical_hold():self.text('ACTION — tactical time',self.w-600,46,12,RED)
        self.button('RESUME' if self.paused else 'PAUSE',self.w-437,18,100,38,self.toggle_pause,active=self.paused)
        self.button('FLEET',self.w-327,18,76,38,self.open_fleet_screen)
        self.button('SAVE',self.w-243,18,64,38,self.save)
        self.button('LOAD',self.w-171,18,64,38,self.load)
        self.button('WIKI',self.w-99,18,66,38,self.open_wiki)
        pg.draw.line(self.screen,EDGE,(14,77),(self.w-14,77))
        self.text('SECTOR CHART',22,91,14,BLUE)
        x=145
        for label,speed in SPEEDS:
            self.button(label,x,87,74,30,lambda v=speed:setattr(self,'speed',v),self.speed==speed);x+=80
        self.button('Contact pause: '+('ON' if self.auto_pause else 'OFF'),x+8,87,144,30,lambda:setattr(self,'auto_pause',not self.auto_pause),self.auto_pause)
        self.button('Reset view',x+160,87,90,30,self.reset_view)
        self.button('Pan map',22,128,91,28,lambda:setattr(self,'drag_tool','Pan'),self.drag_tool=='Pan')
        self.button('Box select',119,128,99,28,lambda:setattr(self,'drag_tool','Box'),self.drag_tool=='Box')
        self.button('Zoom +',224,128,76,28,lambda:setattr(self,'zoom',min(ZOOM_MAX,self.zoom*1.3)))
        self.button('Zoom -',306,128,76,28,lambda:setattr(self,'zoom',max(1,self.zoom/1.3)))
        self.button('Center unit',388,128,92,28,self.focus_selected)
        self.button('New campaign',486,128,118,28,self.open_setup)
        self.button('Geography: '+('ON' if self.geo_labels else 'OFF'),22,165,130,28,lambda:setattr(self,'geo_labels',not self.geo_labels),self.geo_labels)
        self.button('Sea areas',158,165,88,28,lambda:setattr(self,'sea_regions',not self.sea_regions),self.sea_regions)
        self.button('Land regions',252,165,104,28,lambda:setattr(self,'land_regions',not self.land_regions),self.land_regions)
        self.button('Campaign view',362,165,122,28,self.leave_battle)
        self.button('Battle pause: '+('ON' if self.battle_auto_pause else 'OFF'),490,165,145,28,lambda:setattr(self,'battle_auto_pause',not self.battle_auto_pause),self.battle_auto_pause)
        self.button('Map editor',641,165,96,28,self.toggle_ink_mode,self.ink_mode)
        self.button('Help',743,165,62,28,self.toggle_help)
        self.button('Guns: '+('ON' if self.sound_on else 'OFF'),811,165,86,28,
                    self.toggle_sound,self.sound_on)
        self.button('Music: '+('ON' if self.music_on else 'OFF'),903,165,92,28,
                    self.toggle_music,self.music_on)
        self.draw_map()
        if self.ink_mode:
            self.draw_ink_overlay()
            self.draw_ink_bar()
        self.draw_panel()
        self.text('SIGNALS & REPORTS',22,self.h-143,14,BLUE)
        for n,(time,msg) in enumerate(self.world.log[:4]):
            stamp=datestamp(time,clock=False)[:6]+f' {int(time)//60%24:02}:{int(time)%60:02}'
            self.text(stamp,22,self.h-117+n*23,14,GOLD)
            # The report starts clear of the date stamp and stays in the chart column.
            left=22+self.fonts[14].size(stamp)[0]+14
            max_width=self.map.w-left
            while self.fonts[14].size(msg)[0]>max_width and len(msg)>4:msg=msg[:-5]+'…'
            self.text(msg,left,self.h-117+n*23,14,TEXT if n==0 else MUTED)
        if self.toast and pg.time.get_ticks()<self.toast_until:
            rect=pg.Rect(self.map.x+16,self.map.bottom-52,self.map.w-32,38)
            pg.draw.rect(self.screen,(29,51,62),rect,border_radius=6)
            self.text(self.toast[:110],rect.x+12,rect.y+10,14,GOLD)
        if not self.help and not self.setup_open:self.draw_command_overlays()
        if self.help:self.draw_help()
        if self.setup_open:
            start=len(self.buttons);self.draw_setup();self.setup_buttons=self.buttons[start:]
        if self.world.winner:
            r=pg.Rect(self.map.centerx-240,self.map.centery-75,480,150)
            pg.draw.rect(self.screen,PANEL,r,border_radius=10)
            pg.draw.rect(self.screen,GOLD,r,2,border_radius=10)
            self.text('SECTOR SECURED' if self.world.mine(self.world.winner) else 'MAIN BASE LOST',r.x+35,r.y+24,28,GOLD)
            self.text('Campaign complete. Load a save or restart the game.',r.x+35,r.y+85,16)
        pg.display.flip()

    def reset_view(self):self.center=[WIDTH/2,HEIGHT/2];self.zoom=1
    def toggle_pause(self):self.paused=not self.paused
    def toggle_help(self):self.help=not self.help

    def change_tab(self,tab):self.tab=tab;self.scroll=0
    def cycle_facility(self):
        options=['Coastal batteries','Port','Garrison']
        self.facility=options[(options.index(self.facility)+1)%len(options)]

    def draw_help(self):
        overlay=pg.Surface((self.w,self.h),pg.SRCALPHA);overlay.fill((3,10,17,220));self.screen.blit(overlay,(0,0))
        r=pg.Rect(self.w//2-350,self.h//2-290,700,580)
        pg.draw.rect(self.screen,PANEL,r,border_radius=12);pg.draw.rect(self.screen,EDGE,r,1,border_radius=12)
        x,y=r.x+36,r.y+30
        self.text('WELCOME, COMMANDER',x,y,28);y+=46
        y=self.wrap('Capture the enemy headquarters. Establish sea control, suppress the defenses, then bring your marine transport close enough to land.',x,y,625,18)
        y+=20
        for title,body in [
            ('01  CHOOSE YOUR FORCE','Click a ship or a group in the Fleet tab. Shift-click adds ships; Shift-drag or use Box select to select several.'),
            ('02  ISSUE ORDERS','Right-click the chart to move. For combat, choose Engage then click an enemy contact or island. Weapons fire automatically unless held.'),
            ('03  ORGANIZE YOUR FLEET','Select a task force to see every ship in it, with its captain. Add / remove ships, name a flagship, and give the force a flag officer — the same form will promote a captain to commodore and appoint them in one go, which is the only way anyone on your list reaches flag rank. Records, Officers is the navy list: promote, demote, reassign or dismiss anyone.'),
            ('04  SECURE THE ISLANDS','Engage a harbour first and shoot its coastal battery flat — it stays out until rebuilt. Then land marines and keep them there: pull the landing force off the beach and the ground won is lost. Supplies move themselves; protect the merchant shipping that carries them.'),
            ('05  CONTROL THE PACE','Space pauses. Speed is game minutes per real second. Wheel zooms; click and drag to pan. New contacts can pause automatically.')]:
            self.text(title,x,y,14,BLUE);y+=23
            y=self.wrap(body,x,y,625,14);y+=12
        self.text('PROTOTYPE 0.3  /  Far Reaches campaign / seeded geography / persistent formations.',x,r.bottom-78,12,GOLD)
        self.button('TAKE COMMAND',x,r.bottom-49,625,32,self.toggle_help,True)

    def event(self,e):
        if self.command_event(e):return
        if hasattr(e,'pos'):self.pointer=e.pos
        if self.setup_open and e.type not in (pg.QUIT,pg.VIDEORESIZE):
            if e.type==pg.MOUSEBUTTONDOWN and e.button==1:
                for rect,fn in reversed(self.setup_buttons):
                    if rect.collidepoint(e.pos):fn();break
            elif e.type==pg.KEYDOWN and e.key==pg.K_ESCAPE:self.setup_open=False
            return
        if e.type==pg.QUIT:self.running=False
        elif self.editor_event(e):return
        elif e.type==pg.VIDEORESIZE:
            # The window is never forced taller than the window manager gave
            # us. Maximised on a display with a taskbar — and more so under
            # display scaling — the work area can be shorter than the old
            # 850-pixel floor, and the floor then pushed the bottom of the
            # command desk, the flag controls included, off the monitor.
            self.screen=pg.display.set_mode((max(1180,e.w),max(800,e.h)),pg.RESIZABLE)
        elif e.type==pg.KEYDOWN:
            if e.key==pg.K_ESCAPE:
                if self.help:self.help=False
                else:self.mode='Select';self.patrol_points=[]
            elif e.key==pg.K_RETURN and self.mode=='Draw patrol':self.finish_patrol()
            elif e.key==pg.K_RETURN and self.mode=='Draw line':self.finish_line()
            elif e.key==pg.K_F1:self.toggle_help()
            elif e.key==pg.K_SPACE and not self.help:self.toggle_pause()
            elif e.key==pg.K_F5:self.save()
            elif e.key==pg.K_F8:
                # Playtesting dials, deliberately not advertised anywhere.
                self.show_balance=not self.show_balance
                if self.show_balance:self.tab='Records';self.record_mode='Balance'
                elif self.record_mode=='Balance':self.record_mode='Losses'
                self.message('Balance tab '+('shown.' if self.show_balance else 'hidden.'))
            elif e.key==pg.K_F9:self.load()
            elif e.key==pg.K_h and not self.help:self.hold()
            elif e.key in (pg.K_EQUALS,pg.K_PLUS) and not self.help:self.zoom=min(ZOOM_MAX,self.zoom*1.3)
            elif e.key==pg.K_MINUS and not self.help:self.zoom=max(1,self.zoom/1.3)
        elif e.type==pg.MOUSEWHEEL and not self.help:
            if self.map.collidepoint(pg.mouse.get_pos()):self.zoom=max(1,min(ZOOM_MAX,self.zoom*(1.15**e.y)))
            elif self.panel.collidepoint(pg.mouse.get_pos()):self.scroll=max(0,self.scroll-e.y)
        elif e.type==pg.MOUSEBUTTONDOWN:
            if e.button==1:
                if self.help:
                    rect,fn=self.buttons[-1]
                    if rect.collidepoint(e.pos):fn()
                    return
                for rect,fn in reversed(self.buttons):
                    if rect.collidepoint(e.pos):
                        fn()
                        return
                if self.map.collidepoint(e.pos):
                    self.click_start=e.pos
                    self.click_shift=bool(pg.key.get_mods()&pg.KMOD_SHIFT) or self.drag_tool=='Box'
                    if self.click_shift:self.drag=e.pos
            elif e.button==3 and not self.help and self.map.collidepoint(e.pos):
                self.mode='Move';self.issue(self.screen_to_world(e.pos))
            elif e.button==2 and not self.help and self.map.collidepoint(e.pos):
                self.pan=e.pos;self.pan_button=2
        elif e.type==pg.MOUSEBUTTONUP:
            if e.button==1 and self.click_start:
                moved=math.dist(self.click_start,e.pos)>5
                if self.drag and moved:
                    r=pg.Rect(self.drag,(e.pos[0]-self.drag[0],e.pos[1]-self.drag[1]));r.normalize()
                    pool=self.world.planes if self.tab=='Air wing' else self.world.ships
                    self.choose([u.id for u in pool if self.world.mine(u.side) and (u.airborne if isinstance(u,Plane) else u.alive) and r.collidepoint(self.world_to_screen(u.x,u.y))])
                elif not moved and self.pan_button!=1 and self.map.collidepoint(e.pos) and not self.help:
                    group=self.hit_formation(e.pos) if self.mode=='Select' else None
                    if group:
                        self.choose_formation(group);self.drag=None;self.click_start=None;return
                    target=self.pick_from_stack(e.pos) if self.mode=='Select' else self.hit_entity(e.pos)
                    if self.mode!='Select':self.issue(self.screen_to_world(e.pos),target)
                    elif target is None and self.pick_province(e.pos):pass
                    elif target:
                        if self.click_shift and self.world.mine(target.side):
                            if target.id in self.selected:self.selected.remove(target.id)
                            else:self.selected.append(target.id)
                        else:self.choose([target.id])
                        if isinstance(target,Ship):self.tab='Fleet'
                        elif isinstance(target,Plane):self.tab='Air wing'
                        elif isinstance(target,Island):self.tab='Bases'
                self.drag=None;self.click_start=None
            if e.button==self.pan_button:self.pan=None;self.pan_button=None
        elif e.type==pg.MOUSEMOTION:
            self.pointer=e.pos
            self.hover=None
            if self.map.collidepoint(e.pos) and not self.help and not self.setup_open:
                under=self.hit_stack(e.pos)
                self.hover=under[min(self.stack_index,len(under)-1)].id if under else None
                self.hover_count=len(under)
            if self.click_start and not self.click_shift and not self.pan and math.dist(self.click_start,e.pos)>5:
                self.pan=self.click_start;self.pan_button=1
            if self.pan:
                self.center[0]=max(0,min(WIDTH,self.center[0]-(e.pos[0]-self.pan[0])/self.scale))
                self.center[1]=max(0,min(HEIGHT,self.center[1]-(e.pos[1]-self.pan[1])/self.scale))
                self.pan=e.pos

    def tactical_hold(self):
        """True while an engagement is live, so the clock stays at fighting pace."""
        return any(b.ended is None for b in self.world.battles)

    def effective_speed(self):
        return min(self.speed,TACTICAL_CAP) if self.tactical_hold() else self.speed

    def run(self):
        clock=pg.time.Clock()
        while self.running:
            elapsed=min(.15,clock.tick(60)/1000)
            for e in pg.event.get():self.event(e)
            if not self.paused and not self.help and not self.setup_open and not self.roster_form and not self.rename_form:
                self.accumulator+=elapsed*self.effective_speed()
                # Hand the world as much time as it has earned and let it
                # choose its own resolution. Feeding it quarter-minutes threw
                # away the adaptive clock entirely: every minute of an empty
                # ocean cost four full ticks, which is what made the strategic
                # settings crawl.
                budget=pg.time.get_ticks()+22
                while self.accumulator>=.25 and not self.paused:
                    chunk=min(self.accumulator,MAX_CHUNK)
                    self.world.step(chunk);self.accumulator-=chunk
                    # Never let the simulation eat the frame. If the clock is
                    # set faster than the machine can run, time is dropped
                    # rather than banked, so the window stays answerable
                    # instead of freezing and then lurching.
                    if pg.time.get_ticks()>budget:
                        self.accumulator=min(self.accumulator,MAX_CHUNK)
                        break
                    if self.world.alert:
                        if self.battle_auto_pause if self.world.alert.startswith('Battle begun:') else self.auto_pause:
                            self.paused=True;self.message(self.world.alert+' — paused for orders.')
                        self.world.alert=''
                    if self.world.winner:self.paused=True
            # Guns are heard once a frame, after the world has moved and
            # before it is drawn, so a salvo and its flash arrive together.
            self.hear_the_war()
            self.update_music()
            self.render()
        pg.quit()

if __name__=='__main__':
    app=App()
    if '--screenshot' in sys.argv:
        app.help=False;app.render()
        pg.image.save(app.screen,str(ROOT/'preview.png'))
        pg.quit()
    else:
        app.help=False;app.setup_open=True
        app.run()
