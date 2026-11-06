"""Command panels: lists, inspected-unit details, procurement, records, setup."""
import math
import random
import pygame as pg
from simulation import (Ship, Plane, Island, Division, SPECS, ROLES, CATALOG,
                        INCOME, item_name, World, datestamp, span_days,
                        MATERIAL_ORDER, MATERIALS)
from landform import BIOMES
from operations import TRADE_INTERVAL
from nations import NATIONS, nation
from diplomacy import UNCLAIMED

TEXT=(225,235,233);MUTED=(151,175,184);BLUE=(100,215,229);RED=(246,145,126)
GOLD=(235,202,133);EDGE=(43,66,78);PANEL=(17,30,41)

def stamp(t):return datestamp(t)

class CommandPanels:
    def init_panels(self):
        self.air_role='All types'
        self.air_status='All active'
        self.air_home=None
        self.build_base=None
        self.build_category='Ships'
        self.record_mode='Losses'
        self.drag_tool='Pan'
        self.setup_open=False
        self.setup_page=0
        self.setup_nation=0
        self.setup_enemy=None      # None means a randomly chosen opponent
        self.setup_side='Your nation'
        self.setup_buttons=[]
        self.show_balance=False   # F8 reveals the playtesting dials

    def compact(self,text,width,size=14):
        text=str(text)
        if self.fonts[size].size(text)[0]<=width:return text
        while text and self.fonts[size].size(text+'…')[0]>width:text=text[:-1]
        return text+'…'

    def card(self,line1,line2,x,y,w,fn,active=False,accent=BLUE):
        rect=pg.Rect(x,y,w,43)
        pg.draw.rect(self.screen,(30,57,68) if active else (23,40,51),rect,border_radius=4)
        pg.draw.rect(self.screen,accent if active else EDGE,rect,1,border_radius=4)
        self.text(self.compact(line1,w-18),x+9,y+3,14,accent if active else TEXT)
        self.text(self.compact(line2,w-18,12),x+9,y+23,12,MUTED)
        self.buttons.append((rect,fn))

    # Great first, then down to the city-states, which is the order a
    # staff would read them in rather than alphabetical.
    TIER_ORDER=('Great','Middle','Small','City state')

    # What a standing reads as. The number behind it runs -100 to 100
    # and is no use to anybody at a glance; the word is what a foreign
    # office would actually write in the margin, and it is what the
    # player needs in order to guess whether an offer will be taken.
    STANDINGS=((60,'cordial'),(25,'friendly'),(-10,'correct'),
               (-40,'strained'),(-101,'hostile'))

    def standing_word(self,other):
        regard=self.world.regard(self.world.me,other)
        return next(word for mark,word in self.STANDINGS if regard>=mark)

    def draw_powers(self,x,y,w):
        """The sector's other countries, and where you stand with each.

        Still read-only: a proposal is answered on the card it arrives
        on, and the negotiating table where the player makes his own
        is Phase 6. What this adds over the Phase 2 list is the
        standing — the thing that decides whether anybody will deal
        with him at all — and whatever has actually been signed.
        """
        world=self.world
        ground={}
        for i in world.islands:
            ground[i.side]=ground.get(i.side,0)+1
        rows=[p for key,p in world.powers.items() if key!=world.me]
        rows.sort(key=lambda p:(self.TIER_ORDER.index(p.tier)
                                if p.tier in self.TIER_ORDER else 9,
                                -ground.get(p.key,0),p.key))
        wars=[p for p in rows if world.at_war(world.me,p.key)]
        waiting=sum(1 for d in getattr(world,'despatches',())
                    if d.other==world.me)
        self.text(f'{len(rows)} powers in the sector  •  '
                  f'{len(wars)} at war with you'
                  +(f'  •  {waiting} offer{"" if waiting==1 else "s"} on '
                    'your desk' if waiting else ''),x,y,12,MUTED);y+=24
        per=max(1,(self.panel.bottom-y-42)//47)
        self.scroll=max(0,min(self.scroll,max(0,len(rows)-per)))
        for p in rows[self.scroll:self.scroll+per]:
            stance=world.stance(world.me,p.key)
            seat=world.entity(p.capital)
            places=ground.get(p.key,0)
            tint=self.panel_tint(p.key)
            note=stance.lower()
            if world.truce(world.me,p.key):note+=', under truce'
            if p.extinct:note='struck off'
            self.card(p.name,
                      f'{p.tier} • {places} settlement{"" if places==1 else "s"}'
                      + (f' • seat {seat.name}' if seat is not None else '')
                      + f' • {note} • {self.standing_word(p.key)}',
                      x,y,w,lambda p=p:self.locate_power(p),
                      world.at_war(world.me,p.key),accent=tint)
            # A swatch down the left edge, so the card and the chart
            # agree about which country is which colour.
            pg.draw.rect(self.screen,tuple(p.colour),
                         pg.Rect(x+1,y+1,5,41),border_radius=2)
            y+=47
        self.pager(x,self.panel.bottom-38,w,len(rows),per)

    def locate_power(self,power):
        """Put the chart on a country's capital and select it."""
        seat=self.world.entity(power.capital)
        if seat is None:return
        self.choose([seat.id])
        self.focus_selected()

    def pager(self,x,y,w,total,per_page):
        self.scroll=max(0,min(self.scroll,max(0,total-per_page)))
        self.button('Previous',x,y,82,25,lambda:setattr(self,'scroll',max(0,self.scroll-per_page)),disabled=self.scroll==0)
        self.text(f'{min(total,self.scroll+1)}–{min(total,self.scroll+per_page)} / {total}',x+100,y+3,12,MUTED)
        self.button('Next',x+w-82,y,82,25,lambda:setattr(self,'scroll',min(max(0,total-per_page),self.scroll+per_page)),disabled=self.scroll+per_page>=total)

    def air_list(self,role=None):
        return [p for p in self.world.planes if self.world.mine(p.side) and p.status!='Lost'
                and (self.air_home is None or p.home==self.air_home)
                and (self.air_status=='All active' or p.status==self.air_status)
                and (role in (None,'All types') or p.role==role)]

    def pick_role(self,role):
        self.air_role=role;self.scroll=0
        self.choose([p.id for p in self.air_list(role)])
        self.tab='Air wing'

    def cycle_air_status(self):
        options=['All active','Ready','Airborne']
        self.air_status=options[(options.index(self.air_status)+1)%len(options)];self.scroll=0

    def cycle_home(self):
        homes=[None]+[h.id for h in self.world.ships+self.world.islands if self.world.mine(h.side) and (isinstance(h,Island) or h.alive and h.kind in ('CV','AV'))]
        self.air_home=homes[(homes.index(self.air_home)+1)%len(homes)] if self.air_home in homes else None
        self.scroll=0

    def focus_selected(self):
        units=self.selected_entities()
        if not units:return
        u=units[0]
        if self.world.mine(u.side) or isinstance(u,Island):self.center=[u.x,u.y]
        else:self.center=self.world.contacts[self.world.me].get(u.id,[u.x,u.y])[:2]
        self.zoom=max(2,self.zoom)

    def treasury_line(self):
        """The balance, and whether it is a balance or a debt.

        Your treasury can be overdrawn — a cargo sunk is charged whatever is
        in hand — so the figure has to be able to say so rather than quietly
        stopping at nought.
        """
        money=self.world.money[self.world.me]
        if money<0:
            return f'OVERDRAWN {-money:,.0f}  +{INCOME*1440:.0f}/day'
        return f'{money:,.0f} credits  +{INCOME*1440:.0f}/day'

    def treasury_colour(self):
        return RED if self.world.money[self.world.me]<0 else GOLD

    def draw_panel(self):
        pg.draw.rect(self.screen,PANEL,self.panel,border_radius=8)
        x=self.panel.x+14;y=self.panel.y+12;w=self.panel.w-28
        self.text('COMMAND DESK',x,y,18)
        self.text(self.treasury_line(),x+175,y+3,14,self.treasury_colour())
        y+=34
        tabs=['Fleet','Army','Air wing','Bases','Build','Records']
        tw=(w-20)//6
        for n,t in enumerate(tabs):self.button(t,x+n*(tw+4),y,tw,29,lambda t=t:self.change_tab(t),self.tab==t)
        y+=42
        if self.tab=='Build':self.draw_build(x,y,w);return
        if self.tab=='Records':self.draw_records(x,y,w);return
        if self.tab=='Fleet':
            groups=['Carrier group','Surface group','Landing group','Support group']
            for n,g in enumerate(groups):
                ids=[s.id for s in self.world.ships if self.world.mine(s.side) and s.group==g and s.alive]
                self.button(g,x+(n%2)*(w//2+3),y+(n//2)*31,w//2-3,27,lambda ids=ids:self.choose(ids),bool(ids) and set(ids)==set(self.selected))
            y+=66
            ships=[s for s in self.world.ships if self.world.mine(s.side) and s.alive]
            self.scroll=max(0,min(self.scroll,max(0,len(ships)-4)))
            for s in ships[self.scroll:self.scroll+4]:
                self.card(f'{s.spec[0]}  •  {s.hp/s.max_hp:.0%} health',f'{s.name}  /  {s.order}',x,y,w,lambda s=s:self.choose([s.id]),s.id in self.selected)
                y+=47
            self.pager(x,y,w,len(ships),4);y+=35
        elif self.tab=='Army':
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
                y+=32
            listed=ashore+riding
            self.scroll=max(0,min(self.scroll,max(0,len(listed)-4)))
            for u in listed[self.scroll:self.scroll+4]:
                where='aboard '+(self.world.entity(u.aboard).name
                                 if self.world.entity(u.aboard) else 'ship') \
                      if u.embarked else u.order
                self.card(f'{u.spec[0]}  •  {u.strength/u.max_strength:.0%} strength',
                          f'{u.name}  /  {where}',x,y,w,
                          lambda u=u:self.choose([u.id]),u.id in self.selected)
                y+=47
            if not listed:
                self.text('No troops raised. Build infantry at any settlement '
                          'you hold.',x,y,14,MUTED);y+=24
            self.pager(x,y,w,len(listed),4);y+=35
        elif self.tab=='Air wing':
            for n,role in enumerate(['All types']+list(ROLES)):
                count=len(self.air_list(role))
                bw=(w-8)//3
                self.button(f'{role} ({count})',x+(n%3)*(bw+4),y+(n//3)*31,bw,27,lambda role=role:self.pick_role(role),self.air_role==role)
            y+=66
            self.button(self.air_status,x,y,109,27,self.cycle_air_status)
            home=self.world.entity(self.air_home)
            self.button(self.compact('Base: '+(home.name if home else 'All'),w-130),x+115,y,w-115,27,self.cycle_home);y+=34
            planes=self.air_list(self.air_role)
            self.scroll=max(0,min(self.scroll,max(0,len(planes)-3)))
            for p in planes[self.scroll:self.scroll+3]:
                home=self.world.entity(p.home)
                self.card(f'{p.role}  •  {p.status}  •  {p.hp:.0f}% health',f'{p.name}  /  {home.name if home else "No base"}',x,y,w,lambda p=p:self.choose([p.id]),p.id in self.selected)
                y+=47
            self.pager(x,y,w,len(planes),3);y+=35
        else:
            self.text('Capture the enemy headquarters to win.',x,y,14,GOLD);y+=27
            self.scroll=max(0,min(self.scroll,max(0,len(self.world.islands)-5)))
            for i in self.world.islands[self.scroll:self.scroll+5]:
                affiliation=('Your base' if self.world.mine(i.side) else 'Enemy base'
                     if self.world.at_war(self.world.me,i.side)
                     else self.holder(i.side).capitalize())
                # Every realm has a seat of government; only yours is a
                # headquarters. 'Enemy base' likewise follows the
                # register rather than the literal 'Red'.
                self.card(i.name+('  /  HEADQUARTERS' if i.capital and self.world.mine(i.side)
                                  else '  /  SEAT OF GOVERNMENT' if i.capital else ''),f'{affiliation}  •  {i.port_name} (level {i.level})'+(f'  •  {i.resource}' if i.resource else ''),x,y,w,lambda i=i:self.choose([i.id]),i.id in self.selected)
                y+=47
            self.pager(x,y,w,len(self.world.islands),5);y+=35
        y=max(y,self.panel.y+405)
        self.draw_inspector(x,y,w)

    def draw_province_card(self,x,y,w):
        """The district under the pointer: who lives there and what it makes.

        The country is going to be fought over on foot before long, so it
        is worth being able to ask what a given stretch of it actually is
        without owning anything near it.
        """
        province=self.province_chosen()
        if province is None:return False
        land=self.world.board.landform
        base=self.world.entity(province['base']) if province['base'] is not None else None
        island=next((l for l in self.world.board.land if l['id']==province['land']),None)
        self.text(province['name'],x,y,18,GOLD);y+=27
        where=island['name'] if island else 'the sector'
        self.text(f"{province['terrain']} province of {where}",x,y,14,MUTED);y+=24
        # Everything above the rule is the province itself. Nothing about
        # the district it belongs to appears up here, because a figure for
        # the district's people beside a figure for the province's is read
        # as one number twice.
        rows=[('People',f"{province['people']:,}"),
              ('Ground',f"{province['area']:,} sq mi"),
              ('Highest ground',f"{int(province['height']*2600):,} ft")]
        if province['resource']:
            rows.append((province['resource'],f"{province['output']:,} tons a sailing"))
        for label,value in rows:
            self.text(label,x,y,12,MUTED)
            self.text(value,x+132,y,12,GOLD if label==province['resource'] else TEXT);y+=20
        y+=8
        y=self.wrap(land.province_blurb(province),x,y,w,12,TEXT)
        y+=8
        pg.draw.line(self.screen,EDGE,(x,y),(x+w,y));y+=12
        if base is not None:
            kind='inland town' if base.landlocked else base.place.lower()
            standing=(('yours',BLUE) if self.world.mine(base.side)
                      else ('enemy-held',RED) if base.side=='Red'
                      else (self.holder(base.side),self.panel_tint(base.side)))
            self.text('DISTRICT',x,y,12,GOLD);y+=19
            self.text(base.district or 'Unorganised',x,y,14,TEXT);y+=21
            y=self.wrap(f'Administered from {base.name}, {"an" if kind[0] in "aeiou" else "a"} '
                        f'{kind}.',x,y,w,12,MUTED)
            self.text(f'{base.district_people:,} in the district, including '
                      f'{base.people:,} in the centre.',x,y,12,MUTED);y+=19
            self.text(standing[0].capitalize(),x,y,12,standing[1]);y+=23
            if province.get('colony'):
                self.text('Administered from across the water.',x,y,12,MUTED);y+=19
            self.button(f'Show {base.name}',x,y,w,28,
                        lambda i=base.id:self.choose([i]));y+=33
        else:
            self.text('DISTRICT',x,y,12,GOLD);y+=19
            self.text('Unorganised — no settlement administers it.',x,y,12,MUTED);y+=24
        self.button('Clear selection',x,y,w,26,
                    lambda:setattr(self,'selected_province',None))
        return True

    def draw_inspector(self,x,y,w):
        pg.draw.line(self.screen,EDGE,(x,y),(x+w,y));y+=10
        units=self.selected_entities()
        if not units:
            if self.draw_province_card(x,y,w):return
            self.wrap('Select a task force or ship on the chart, or click any '
                      'stretch of land to read the district.',x,y,w,16)
            return
        unit=units[0] if len(units)==1 else None
        if unit and unit.side=='Red' and not isinstance(unit,Island):
            kind=unit.spec[0] if isinstance(unit,Ship) else unit.role
            self.text('ENEMY '+kind.upper(),x,y,16,RED);y+=26
            self.text(unit.name,x,y,16);y+=26
            if unit.id in self.world.recorded_losses:
                loss=next(entry for entry in self.world.losses if entry['id']==unit.id)
                self.text('Destroyed / health 0%',x,y,16,RED);y+=28
                self.text('Recorded '+stamp(loss['time']),x,y,14,MUTED)
                return
            contact=self.world.contacts[self.world.me].get(unit.id)
            if contact:
                age=self.world.time-contact[2]
                hp,maximum=(unit.hp,unit.max_hp if isinstance(unit,Ship) else 100) if unit.id in self.world.visible[self.world.me] else (contact[4:6] if len(contact)>=6 else (None,None))
                self.text(f'Health: {hp:.0f} / {maximum:.0f} ({hp/maximum:.0%})' if hp is not None else 'Health: unknown',x,y,16,GOLD);y+=28
                self.text('Currently sighted' if unit.id in self.world.visible[self.world.me] else f'Last seen {age:.0f} minutes ago — health may have changed',x,y,12,MUTED);y+=30
            else:self.text('No current sighting report.',x,y,14,MUTED);y+=30
            # What the staff has pieced together about who we are fighting.
            if isinstance(unit,Ship):
                group=self.world.formation_for(unit.id)
                captain=self.world.ship_officer(unit.id)
                self.text('IDENTIFICATION',x,y,12,GOLD);y+=20
                if captain:
                    self.button(self.compact('Captain: '+captain.full,w-20),x,y,w,25,
                                lambda i=captain.id:self.open_officer(i));y+=29
                else:self.text('Commanding officer unidentified.',x,y,14,MUTED);y+=22
                if group:
                    self.text(self.compact('Attached to '+group.name,w),x,y,14,TEXT);y+=21
                    admiral=self.world.formation_admiral(group.id)
                    if admiral:
                        flag=self.world.entity(admiral.ship) if admiral.ship is not None else None
                        self.button(self.compact(admiral.full+(f', flag in {flag.name}' if flag else ''),w-20),
                                    x,y,w,25,lambda i=admiral.id:self.open_officer(i));y+=29
                else:self.text('Operating independently.',x,y,14,MUTED);y+=21
                if unit.id in self.world.chronicle.dossiers:
                    self.button('Service record',x,y,w,27,lambda i=unit.id:self.open_service(i));y+=31
            self.wrap('Select your ships and use Engage to attack this contact.',x,y,w)
            return
        if isinstance(unit,Island):
            self.text(unit.name,x,y,18,GOLD);y+=28
            held=('Friendly' if self.world.mine(unit.side) else 'Enemy' if unit.side=='Red'
                  else self.holder(unit.side,short=True))
            line=f'{held} {getattr(unit,"place","anchorage").lower()}'
            if unit.people:
                line+=f'  /  {unit.people:,} residents'
            self.text(line,x,y,14,MUTED);y+=22
            if unit.district:
                self.text(f'Administrative centre of {unit.district}',x,y,12,GOLD);y+=21
            battery=('silenced' if unit.battery<=0 else f'{unit.battery:.0f}%')
            if unit.landlocked:
                # An inland town has no sea to defend against and no water
                # to launch into. Saying its battery is 'silenced' implied
                # it had one, and that it might be worth shooting at.
                rows=['Inland town — no harbour, no yard, no shore guns',
                      f'Garrison {unit.garrison:.0f}    Supplies {unit.supplies:.0f} tons',
                      'Reached overland only; no ship can touch it.']
            else:
                rows=[f'{unit.port_name} (level {unit.level})    Coastal battery {battery}',
                      f'Garrison {unit.garrison:.0f}    Supplies {unit.supplies:.0f} tons']
            for row in rows:
                self.text(row,x,y,14,RED if unit.battery>0 and 'Coastal' in row and unit.side=='Red' else TEXT);y+=24
            # The district this place administers, and what is in it.
            # Everything here comes with the settlement if you take it,
            # which is the whole reason to want the place.
            land=getattr(self.world.board,'landform',None)
            held=land.provinces_of(unit.id) if land else []
            if held:
                worked=sum(1 for p in held if p['resource'])
                self.text(f'DISTRICT  /  {len(held)} provinces, '
                          f'{unit.acreage:,} sq mi, {worked} worked',x,y,12,GOLD);y+=19
                if unit.district_people:
                    self.text(f'{unit.district_people:,} in the district, of whom '
                              f'{unit.people:,} live here',x+4,y,12,MUTED);y+=18
                for province in sorted(held,key=lambda p:(not p['resource'],-p['area'])):
                    tag=province['resource'] or f"{province['people']:,}"
                    note=' (overseas)' if province.get('colony') else ''
                    self.text(self.compact(province['name']+note,w-86),x+4,y,12,
                              TEXT if province['resource'] else MUTED)
                    self.text(tag,x+w-82,y,12,GOLD if province['resource'] else MUTED);y+=17
                y+=4
            if unit.exports:
                worth=self.world.trade_value(unit)
                # A strategic material used to be marked only 'material',
                # which told you nothing: a cargo of iron and a cargo of
                # oil read alike whatever the harbour was worth. Both
                # kinds now show what one landed sailing actually brings
                # in, tons against credits.
                load=self.world.material_yield(unit.side if unit.side!=UNCLAIMED else self.world.me,unit)
                self.text('SHIPS OUT  /  one landed cargo',x,y,12,GOLD);y+=19
                for item in unit.exports:
                    strategic=item['resource'] in MATERIALS
                    kind=f'{load:.0f} t' if strategic else f'{worth} cr'
                    self.text(self.compact(f"{item['resource']}  —  {item['feature']}, "
                                           f"{item['province']}",w-70),x+4,y,12,TEXT)
                    self.text(kind,x+w-62,y,12,GOLD if strategic else MUTED);y+=18
                # What the harbour is worth over time, which is the number
                # that actually decides whether it is worth defending.
                rate=1440.0/((TRADE_INTERVAL[0]+TRADE_INTERVAL[1])/2.0)
                any_strategic=any(i['resource'] in MATERIALS for i in unit.exports)
                any_sold=any(i['resource'] not in MATERIALS for i in unit.exports)
                share=rate/max(1,len(unit.exports))
                daily=[]
                if any_sold:daily.append(f'{worth*share*sum(1 for i in unit.exports if i["resource"] not in MATERIALS):.0f} credits')
                if any_strategic:daily.append(f'{load*share*sum(1 for i in unit.exports if i["resource"] in MATERIALS):.0f} tons')
                self.text(f'Sails {rate:.1f} times a day: about '
                          f'{" and ".join(daily)} a day if the lane holds.',
                          x,y,12,MUTED);y+=19
                if self.world.mine(unit.side) and unit.level<5:
                    nxt=self.world.PORT_TRADE_NEXT(unit)
                    tons=self.world.material_yield(unit.side,unit,level=unit.level+1)
                    better=[]
                    if any_sold:better.append(f'{nxt} credits')
                    if any_strategic:better.append(f'{tons:.0f} tons')
                    self.text(f'Better works would make a cargo worth '
                              f'{" or ".join(better)}.',x,y,12,MUTED);y+=19
            elif unit.landlocked:
                self.text('Its produce stays where it is: nothing ships overland yet.',x,y,12,MUTED);y+=20
            else:
                self.text('No hinterland worth shipping out.',x,y,12,MUTED);y+=20
            if unit.capture>0:
                self.text(f'Landing in progress: {unit.capture:.0f}% ({unit.capture_side})',x,y,14,GOLD);y+=24
                self.wrap('Progress is lost if the landing force leaves the beach.',x,y,w,12);y+=20
            if unit.supplies<60 and unit.side!='Neutral':
                y=self.wrap('Short of supplies: no repairs here until a convoy gets through.',x,y,w,12)+4
            if self.world.mine(unit.side):
                # Keep both actions visible beneath a resource-rich port card
                # at the smallest supported window height.
                half=(w-8)//2;y=min(y,self.panel.bottom-34)
                self.button('Build at this island',x,y,half,30,lambda:self.open_build(unit.id))
                self.button('Center map here',x+half+8,y,w-half-8,30,self.focus_selected)
            else:
                self.button('Center map here',x,min(y,self.panel.bottom-32),w,28,self.focus_selected)
            return
        if isinstance(unit,Ship) and unit.convoy:
            self.text('MERCHANT SHIPPING',x,y,18,GOLD);y+=30
            dest=self.world.entity(unit.convoy_destination)
            if unit.trade_value:
                self.wrap(f'{unit.name}, carrying {unit.goods.lower()} for '
                          f'{dest.name if dest else "an unknown port"}, worth '
                          f'{unit.trade_value:.0f} credits when she lands it. Sunk, that is '
                          f'{unit.trade_value+180:.0f} credits off your treasury. Escort her.',x,y,w,14)
                return
            if unit.material:
                # An export sailing carries no general cargo, only its own
                # produce, so quoting her hold in tons of supplies read '0'.
                self.wrap(f'{unit.name}, carrying {unit.material_amount:.0f} tons of '
                          f'{unit.material.lower()} for {dest.name if dest else "an unknown port"}. '
                          f'Sunk, the yards never see it, and that is 180 credits off '
                          f'your treasury as well. Escort her.',x,y,w,14)
                return
            self.wrap(f'{unit.name}, {unit.cargo:.0f} tons for {dest.name if dest else "an unknown port"}. '
                      'Chartered hulls sail without orders from you; they cannot be commanded, only '
                      'escorted. If she is sunk: 180 credits lost, and the port she was bound for '
                      'loses condition and goes on short supply.',x,y,w,14)
            return
        friendly=[u for u in units if self.world.mine(u.side)]
        self.text(f'{len(friendly)} SELECTED'+('  /  '+unit.name if unit else ''),x,y,14,BLUE);y+=25
        if isinstance(unit,Ship):
            book=self.world.chronicle.dossiers.get(unit.id,{})
            for row in [f'{unit.spec[0]}  •  Health {unit.hp:.0f}/{unit.max_hp} ({unit.hp/unit.max_hp:.0%})',
                        f'{unit.order}  •  '+('AI command' if unit.auto else 'Your command'),
                        f'Ammunition {unit.ammo:.0f}%  •  Torpedoes {unit.torpedoes}  •  Speed {unit.speed:.0f} knots',
                        f'Fire {unit.fire:.1f}  •  Flooding {unit.flooding:.1f}  •  {unit.quality_note()}']:
                self.text(self.compact(row,w),x,y,14);y+=21
            if book:
                self.text(f"Sank {len(book.get('kills',[]))}  •  {len(book.get('battles',[]))} engagements"
                          f"  •  {book.get('distance',0):.0f} nm steamed",x,y,14,MUTED);y+=21
            target=self.world.entity(unit.target)
            if target:self.text('Destination: '+self.compact(target.name,w-90),x,y,14,GOLD);y+=21
            elif unit.kind in ('AP','AK'):
                aboard=self.world.embarked(unit) if unit.kind=='AP' else []
                troops=(', '.join(f'{u.name} ({u.strength:.0f})' for u in aboard)
                        if aboard else 'empty')
                self.text(self.compact(f'Hold: {troops}'
                                       +(f'  •  Cargo {unit.cargo:.0f}' if unit.cargo else ''),w),
                          x,y,14,GOLD);y+=21
            captain=self.world.ship_officer(unit.id)
            if captain:
                self.button(self.compact(captain.full,w-20),x,y,w,26,
                            lambda i=captain.id:self.open_officer(i));y+=30
            if self.world.mine(unit.side) or unit.id in self.world.visible[self.world.me]:
                self.button('Service record',x,y,w,27,lambda i=unit.id:self.open_service(i));y+=33
        elif isinstance(unit,Division):
            lf=self.world.board.landform
            ground=(BIOMES[lf.biome[int(unit.y)*960+int(unit.x)]]
                    if not unit.embarked else '')
            rows=[f'{unit.spec[0]} {unit.formed.lower()}  •  '
                  f'{unit.strength:.0f}/{unit.max_strength:.0f} men'
                  f'  ({unit.strength/unit.max_strength:.0%})']
            if unit.embarked:
                ship=self.world.entity(unit.aboard)
                rows.append(f'Aboard {ship.name if ship else "a transport"}')
            else:
                going=lf.going_at(int(unit.x),int(unit.y))
                onroad=(int(unit.x),int(unit.y)) in lf.road_cells
                rows.append(f'{unit.order}  •  standing in {ground.lower()}'
                            +('  •  on a road' if onroad else ''))
                rows.append(f'Going {going:.1f}  •  making {unit.pace/max(.01,going):.1f} knots'
                            f'  •  {unit.marched:.0f} nm marched')
                if lf.punishing(int(unit.x),int(unit.y)):
                    rows.append('On the high ground — losing men to it.')
                # What the ground and her posture are worth if it comes to
                # a fight, and whether it already has.
                foes=[e for e in self.world.infantry
                      if e.alive and not e.embarked and e.side!=unit.side
                      and math.dist([e.x,e.y],[unit.x,unit.y])<=self.world.CONTACT]
                hold=self.world.holding_value(unit,foes)
                rows.append(f'Cover {hold:.2f}'
                            +('  •  dug in' if unit.order=='Hold' else '  •  on the move')
                            +(f'  •  IN CONTACT with {len(foes)}' if foes else ''))
                if foes and len(foes)>1:
                    rows.append(f'Taken from {self.world.spread_of(unit,foes):.0f}° of front.')
                if unit.order=='Retreat':
                    rows.append('Broken — falling back.')
            for row in rows:
                alarm=('high ground' in row or 'IN CONTACT' in row
                       or 'Broken' in row or '° of front' in row)
                self.text(self.compact(row,w),x,y,14,RED if alarm else TEXT);y+=21
            target=self.world.entity(unit.target)
            if target is not None:
                self.text('Objective: '+self.compact(getattr(target,'name',''),w-90),
                          x,y,14,GOLD);y+=21
            y=self.draw_regiments(unit,x,y,w)
        elif isinstance(unit,Plane):
            home=self.world.entity(unit.home)
            for row in [f'{unit.role}  •  Health {unit.hp:.0f}%  •  {unit.status}',
                        'Mission: '+(unit.mission or 'Awaiting orders'),
                        'Home: '+(home.name if home else 'None'),
                        f'Endurance {unit.endurance:.0f} min  •  Payload '+('Ready' if unit.load else 'Expended')]:
                self.text(self.compact(row,w),x,y,14);y+=22
        else:
            # A harbour can be in here too. Shift-clicking one on the chart
            # appends it to the selection the same as a ship, and so does a
            # plain click while the box tool is up, and an Island has no
            # spec: the summary used to crash the whole panel on the next
            # frame, which took the game down with it.
            # Troops can be in here as well, and have neither a spec[0]
            # that reads as a ship class nor a harbour's port name.
            roles={}
            for u in friendly:
                key=(u.role if isinstance(u,Plane) else
                     u.spec[0] if isinstance(u,Ship) else
                     f'{u.spec[0]} {u.formed.lower()}' if isinstance(u,Division) else
                     'inland town' if u.landlocked else u.port_name)
                roles[key]=roles.get(key,0)+1
            y=self.wrap(', '.join(f'{n} {k.lower()}' for k,n in roles.items()),x,y,w,14)
        y+=8
        if self.tab=='Air wing':
            for n,(label,mode) in enumerate([('Defend base','Defend base'),('Fighter patrol','CAP'),('Strike','Strike')]):
                bw=(w-8)//3
                self.button(label,x+n*(bw+4),y,bw,29,lambda mode=mode:self.set_mode(mode),self.mode==mode)
            y+=36
            self.button('Rebase',x,y,w//2-3,29,lambda:self.set_mode('Rebase'),self.mode=='Rebase')
            self.button('Return to base',x+w//2+3,y,w//2-3,29,self.hold);y+=36
            self.button('Strike target: '+self.facility,x,y,w,29,self.cycle_facility);y+=36
            self.wrap('Type buttons select all matching planes. Use Ready / Airborne and Base filters to narrow them.',x,y,w,12)
        elif self.tab=='Army':
            for n,(label,mode) in enumerate([('March','March'),('Besiege','Besiege'),
                                             ('Embark','Embark'),('Halt','Hold')]):
                bw=(w-12)//4
                self.button(label,x+n*(bw+4),y,bw,29,
                            self.halt_troops if mode=='Hold'
                            else lambda mode=mode:self.set_mode(mode),
                            self.mode==mode)
            y+=36
            picked=[u for u in self.selected_entities()
                    if isinstance(u,Division) and self.world.mine(u.side) and u.alive]
            one=picked[0] if len(picked)==1 else None
            self.button('Split into regiments',x,y,w//2-3,29,self.split_selected,
                        disabled=not (one is not None and len(one.regiments)>1
                                      and not one.embarked))
            self.button('Combine into division',x+w//2+3,y,w//2-3,29,
                        self.merge_selected,disabled=len(picked)<2);y+=36
            # Only foot and marines dig; armour and guns have no shovels.
            diggers=[u for u in picked if u.kind in ('Infantry','Marines')]
            self.button('Fortify a line',x,y,w//2-3,29,self.start_line,
                        self.mode=='Draw line',disabled=not diggers)
            self.button('Work on a line',x+w//2+3,y,w//2-3,29,
                        lambda:self.set_mode('Fortify'),self.mode=='Fortify',
                        disabled=not (diggers and self.world.fortifications));y+=36
            self.wrap('March to any ground on the same island — troops cannot cross '
                      'water. Besiege a settlement to take it. Embark onto one of '
                      'your marine transports to cross to another island. A division '
                      'is one arm throughout, so only like combines with like.',
                      x,y,w,12)
        elif self.tab=='Fleet':
            for n,(label,mode) in enumerate([('Move','Move'),('Engage','Engage'),
                                             ('Torpedoes','Torpedo attack'),('Bombard','Bombard'),
                                             ('Hold','Hold'),('Land','Land marines'),
                                             ('Repair','Repair')]):
                bw=(w-12)//4
                self.button(label,x+(n%4)*(bw+4),y+(n//4)*35,bw,29,self.hold if mode=='Hold' else lambda mode=mode:self.set_mode(mode),self.mode==mode)
            y+=73
            ships=[u for u in friendly if isinstance(u,Ship)]
            self.button(ships[0].weapons if ships else 'Weapons',x,y,w//2-3,29,self.cycle_weapons)
            self.button('Delegate / Take over',x+w//2+3,y,w//2-3,29,self.delegate)

    def draw_regiments(self,unit,x,y,w):
        """What a division is made of, and what is left of each of it.

        Casualties fall on one regiment at a time rather than being
        smeared across the roster, so this reads as a history: a
        regiment struck off, one cut about, one still fresh.
        """
        self.text(f'REGIMENTS — {len(unit.regiments)}',x,y,12,GOLD);y+=19
        for r in unit.regiments:
            share=r['men']/max(1.0,r['max'])
            tint=RED if share<.35 else GOLD if share<.75 else TEXT
            self.text(self.compact(r['name'],w-112),x+8,y,12,tint)
            self.text(f"{r['men']:.0f}/{r['max']:.0f}",x+w-108,y,12,tint)
            bar=pg.Rect(x+w-44,y+4,40,5)
            pg.draw.rect(self.screen,(42,30,30),bar)
            pg.draw.rect(self.screen,tint,pg.Rect(bar.x,bar.y,int(40*share),5))
            y+=18
        if not unit.regiments:
            self.text('None left.',x+8,y,12,RED);y+=18
        return y+4

    def select_based(self,base_id):
        self.air_home=base_id;self.air_status='All active';self.air_role='All types';self.pick_role('All types')

    def open_build(self,base_id):self.build_base=base_id;self.change_tab('Build')

    def build_sites(self):
        """Where you could order this. Troops are the odd one out.

        A yard needs water to launch into, so ships and works are only
        offered at a harbour. Men are not launched: any settlement you
        hold can raise them, and the inland towns — which can build
        nothing else at all — are the whole reason that distinction
        exists.
        """
        troops=self.build_category=='Troops'
        return [i for i in self.world.islands
                if self.world.mine(i.side) and (troops or i.naval)]

    def cycle_build_base(self):
        ids=[i.id for i in self.build_sites()]
        if ids:self.build_base=ids[(ids.index(self.build_base)+1)%len(ids)] if self.build_base in ids else ids[0]

    def buy(self,item):
        ok,msg=self.world.purchase(self.world.me,self.build_base,item)
        self.message(msg)

    def draw_build(self,x,y,w):
        owned=self.build_sites()
        if self.build_base not in [i.id for i in owned]:self.build_base=owned[0].id if owned else None
        base=self.world.entity(self.build_base)
        label=base.name+(' (inland)' if base is not None and base.landlocked else '') if base else 'No friendly base'
        self.button('Build at: '+label,x,y,w,30,self.cycle_build_base);y+=38
        for n,cat in enumerate(('Ships','Facilities','Troops')):
            bw=(w-8)//3
            self.button(cat,x+n*(bw+4),y,bw,28,lambda cat=cat:self.set_build_category(cat),self.build_category==cat)
        y+=36
        # The stockpile: what the yards have to work with.
        stock=self.world.stock[self.world.me]
        self.text('STOCKPILE  /  tons',x,y,12,GOLD);y+=18
        for n,name in enumerate(MATERIAL_ORDER):
            col=n%4;row=n//4
            held=stock.get(name,0.0)
            shade=(226,120,110) if held<30 else GOLD if held<90 else TEXT
            self.text(f'{name} {held:.0f}',x+col*(w//4),y+row*18,12,shade)
        y+=40
        items=[key for key,value in CATALOG.items() if value[2]==self.build_category]
        for item in items:
            cost,minutes,cat=CATALOG[item]
            error=self.world.build_error(self.world.me,self.build_base,item)
            bill=self.world.material_bill(self.world.me,item)
            needs='  '.join(f'{k[:4]} {v:.0f}' for k,v in bill.items())
            # Food is the one cost payable in either grain, so it is
            # shown as one figure rather than as rice and wheat apart.
            grain=self.world.food_bill(self.world.me,item)
            if grain:
                needs=(f'Food {grain:.0f} (rice or wheat)'
                       +('  '+needs if needs else ''))
            # A tenth of a day where it matters: the small hulls are under
            # a day now, and rounding them all to '1 d' hid the difference
            # between a cargo ship and a transport.
            days=span_days(minutes)
            spell=f'{days:.0f} d' if days>=2 else f'{days:.1f} d'
            self.button(f'{item_name(item)}  •  {cost} cr  •  {spell}',
                        x,y,w,26,lambda item=item:self.buy(item),disabled=bool(error));y+=27
            short=({k for k,_ in self.world.material_shortfall(self.world.me,item)}
                   or self.world.food_shortfall(self.world.me,item))
            self.text(self.compact(needs,w-12),x+10,y,12,
                      (226,120,110) if short else MUTED);y+=19
        y+=8
        self.text('BASE QUEUE  /  click a project to cancel & refund',x,y,12,GOLD);y+=24
        projects=[q for q in self.world.build_queue if q['side']==self.world.me and q['base']==self.build_base]
        for q in projects[:6]:
            remaining=max(0,q['finish']-self.world.time)
            label=item_name(q['item'])+('  •  waiting for repairs' if remaining==0 else f'  •  {remaining:.0f} min left')
            self.button(label,x,y,w,25,lambda q=q:self.world.cancel_build(q['id'],self.world.me));y+=29
        if not projects:self.text('No projects queued.',x,y,14,MUTED);y+=27
        if y<self.panel.bottom-50:
            mine=self.world.powers.get(self.world.me)
            weight=mine.scale if mine is not None else 1.0
            self.wrap(f'The exchequer pays only {INCOME*1440*weight:.0f} credits a day — barely a quarter of a destroyer a month, and it is reckoned on the ground you hold. Everything else comes in by sea: every harbour you hold sails a cargo to the capital several times a day, and it pays when it arrives and not before. Take producing ground, improve its works, and keep the lane to it patrolled. Every other power in the sector is funded on exactly the same terms — no country here is given anything you are not — so sinking a rival’s trade starves his yards as surely as sinking his fleet, and he can do the same to you.',x,y,w,12)

    def set_build_category(self,category):self.build_category=category

    def draw_records(self,x,y,w):
        modes=['Losses','Game log','Battles','Intelligence','Log','Officers']
        if self.show_balance:modes.append('Balance')
        bw=(w-4*len(modes))//len(modes)
        for n,mode in enumerate(modes):
            self.button(mode,x+n*(bw+4),y,bw,28,lambda mode=mode:self.set_record_mode(mode),self.record_mode==mode)
        y+=33
        if self.record_mode=='Intelligence':self.draw_intelligence(x,y,w);return
        if self.record_mode=='Log':self.draw_journal(x,y,w);return
        if self.record_mode=='Officers':self.draw_officers(x,y,w);return
        if self.record_mode=='Balance':self.draw_balance(x,y,w);return
        chronicle=self.world.chronicle
        self.button(f'Export chronicle  ({len(chronicle.events)} events)',x,y,w,27,self.export_chronicle)
        y+=33
        if self.record_mode=='Battles':self.draw_battle_archive(x,y,w);return
        if self.record_mode=='Losses':
            self.text('TYPE',x,y,12,MUTED);self.text('ENEMY LOST',x+w-170,y,12,RED);self.text('YOUR LOSSES',x+w-85,y,12,BLUE);y+=24
            enemy=self.world.loss_counts('Red');ours=self.world.loss_counts(self.world.me)
            for kind in [v[0] for v in SPECS.values()]+list(ROLES):
                self.text(kind,x,y,14);self.text(enemy.get(kind,0),x+w-130,y,14,RED);self.text(ours.get(kind,0),x+w-45,y,14,BLUE);y+=21
            self.text('All ship losses, including civilian supply convoys.',x,y+4,12,MUTED);y+=32
            entries=list(reversed(self.world.losses));per=max(1,(self.panel.bottom-y-40)//47)
            self.scroll=min(self.scroll,max(0,len(entries)-per))
            for loss in entries[self.scroll:self.scroll+per]:
                self.text(self.compact(f"{stamp(loss['time'])}  {loss['type']} — {loss['name']}",w),x,y,14,RED if loss['side']=='Red' else BLUE)
                self.text(loss['cause'],x,y+21,12,MUTED);y+=47
            if not entries:self.text('No losses recorded.',x,y,14,MUTED);y+=25
            self.pager(x,y,w,len(entries),per)
        else:
            entries=self.world.log;per=max(1,(self.panel.bottom-y-40)//58)
            self.scroll=min(self.scroll,max(0,len(entries)-per))
            for time,msg in entries[self.scroll:self.scroll+per]:
                self.text(stamp(time),x,y,12,GOLD)
                self.wrap(msg,x,y+17,w,12,TEXT);y+=58
            self.pager(x,y,w,len(entries),per)

    def draw_journal(self,x,y,w):
        """The commander's own log: what he meant to do, and what he made of it."""
        entries=list(reversed(self.world.journal))
        self.button('Write an entry',x,y,w,28,lambda:self.open_journal(''));y+=36
        self.text("COMMANDER'S LOG",x,y,16,GOLD);y+=24
        if not entries:
            self.wrap('Nothing written yet. Record your intentions before an operation and your '
                      'reading of it afterwards; the entries are kept with the campaign and go '
                      'into the chronicle alongside what actually happened.',x,y,w,14)
            return
        per=max(1,(self.panel.bottom-y-46)//104)
        self.scroll=max(0,min(self.scroll,max(0,len(entries)-per)))
        for entry in entries[self.scroll:self.scroll+per]:
            self.text(stamp(entry['time']),x,y,12,GOLD)
            if entry.get('subject'):
                self.text(self.compact(entry['subject'],w-170),x+168,y,12,BLUE)
            end=y+16
            for paragraph in entry['text'].split('\n'):
                end=self.wrap(paragraph,x,end,w,14,TEXT)
            y=end+14
            pg.draw.line(self.screen,(34,48,60),(x,y-8),(x+w,y-8))
        self.pager(x,self.panel.bottom-40,w,len(entries),per)

    # Every rate the economy runs on, adjustable in play. Label, tuning key,
    # and what one notch is worth.
    # One dial per rate. There used to be a pair for income and a pair
    # for convoy yield, yours and the opponent's, which cannot be asked
    # of a sector with thirteen countries in it: every rate now applies
    # to everybody and a power's own weight scales it.
    DIALS=[('Income (all powers)','income',.1),
           ('Material per convoy','material_yield',.1),
           ('Credits per trade convoy','trade_credits',.1),
           ('Domestic output','home_output',.1)]

    def nudge(self,key,step):
        self.world.tuning[key]=round(max(0.0,min(8.0,self.world.tuning[key]+step)),2)

    def draw_balance(self,x,y,w):
        """Playtesting dials. Hidden behind a key; not part of the game proper."""
        self.text('BALANCE / PLAYTESTING',x,y,16,GOLD);y+=22
        y=self.wrap('Multipliers on the economy, live. These exist so you can feel the '
                    'balance while playing instead of guessing at it. They are saved with '
                    'the campaign. Press F8 to hide this tab again.',x,y,w,12)+8
        for label,key,step in self.DIALS:
            value=self.world.tuning[key]
            shade=TEXT if abs(value-1)<1e-9 else GOLD
            self.text(self.compact(label,w-170),x,y+5,14,shade)
            self.text(f'x{value:.2f}',x+w-160,y+5,14,shade)
            self.button('-',x+w-104,y,30,24,lambda k=key,s=step:self.nudge(k,-s))
            self.button('+',x+w-70,y,30,24,lambda k=key,s=step:self.nudge(k,s))
            self.button('1',x+w-34,y,30,24,lambda k=key:self.world.tuning.__setitem__(k,1.0))
            y+=30
        y+=6
        rate=INCOME*1440*self.world.tuning['income']
        mine=self.world.powers.get(self.world.me)
        self.text(f'You now earn {rate*(mine.scale if mine else 1):.0f} credits a day '
                  f'on a weight of {mine.scale if mine else 1}; a power of one '
                  f'settlement earns {rate*.25:.0f}.',x,y,12,MUTED);y+=22
        self.text('STOCKPILES  /  tons',x,y,12,GOLD);y+=20
        for n,name in enumerate(MATERIAL_ORDER):
            self.text(f'{name}',x,y,12,MUTED)
            self.text(f'{self.world.stock["Blue"].get(name,0):.0f}',x+120,y,12,BLUE)
            self.text(f'{self.world.stock["Red"].get(name,0):.0f}',x+200,y,12,RED)
            self.button('+100',x+280,y-3,54,20,lambda k=name:self.world.stock[self.world.me].__setitem__(k,self.world.stock[self.world.me].get(k,0)+100))
            y+=20

    def draw_officers(self,x,y,w):
        """The navy list: who holds what, and who is coming up behind them."""
        people=self.officer_list()
        self.button('Showing: '+self.officer_filter,x,y,w//2-3,27,self.cycle_officer_filter)
        active=[o for o in self.world.officers if self.world.mine(o.side) and o.status=='Active']
        dead=[o for o in self.world.officers if self.world.mine(o.side) and o.status=='Killed']
        self.text(f'{len(active)} serving  •  {len(dead)} killed',x+w//2+9,y+6,14,MUTED);y+=35
        if not people:
            self.wrap('Nobody on the list matches that filter.',x,y,w,14);return
        per=max(1,(self.panel.bottom-y-44)//42)
        self.scroll=max(0,min(self.scroll,max(0,len(people)-per)))
        for o in people[self.scroll:self.scroll+per]:
            rect=pg.Rect(x,y,w,38)
            pg.draw.rect(self.screen,(23,40,51),rect,border_radius=4)
            pg.draw.rect(self.screen,EDGE,rect,1,border_radius=4)
            tint=(226,120,110) if o.status=='Killed' else GOLD if o.flag else TEXT
            self.text(self.compact(o.full,w-110),x+9,y+3,14,tint)
            ship=self.world.entity(o.ship) if o.ship is not None else None
            force=next((f for f in self.world.formations if f.id==o.formation),None)
            if o.status=='Killed':billet=o.note or 'Killed in action'
            elif force:billet=f'Commanding {force.name}'+(f', flag in {ship.name}' if ship else '')
            elif ship is not None:billet=f'{ship.spec[0]} {ship.name}'
            elif o.status=='Retired':billet='Removed from the list'
            else:billet='Unemployed, awaiting a ship'
            self.text(self.compact(f'{billet}  •  {o.kills} sunk  •  {len(o.battles)} actions',w-18),x+9,y+21,12,MUTED)
            self.buttons.append((rect,lambda i=o.id:self.open_officer(i)))
            y+=42
        self.pager(x,self.panel.bottom-40,w,len(people),per)

    def draw_intelligence(self,x,y,w):
        """Everything we have been told, newest first, true or not."""
        reports=list(reversed(self.world.rumours))
        self.text('REPORTS FROM THE SECTOR',x,y,16,GOLD);y+=24
        if not reports:
            self.wrap('Nothing has come in yet. Patrols, coastwatchers, informants and signals '
                      'intelligence pass on what they hear; some of it will be wrong.',x,y,w,14)
            return
        per=max(1,(self.panel.bottom-y-46)//96)
        self.scroll=max(0,min(self.scroll,max(0,len(reports)-per)))
        for report in reports[self.scroll:self.scroll+per]:
            shade={'Reliable':(120,210,140),'Fair':(236,200,110)}.get(report['confidence'],(226,120,110))
            age=span_days(self.world.time-report['time'])
            self.text(stamp(report['time']),x,y,12,MUTED)
            self.text(report['confidence'],x+w-self.fonts[12].size(report['confidence'])[0],y,12,shade)
            if age>=1:self.text(f'{age:.0f} days old',x+150,y,12,MUTED)
            end=self.wrap(report['text'],x,y+16,w,14,TEXT)
            if report['position']:
                self.button('Show on chart',x,end+4,130,24,lambda r=report:self.plot_rumour(r))
                end+=32
            y=end+16
            pg.draw.line(self.screen,(34,48,60),(x,y-8),(x+w,y-8))
        self.pager(x,self.panel.bottom-40,w,len(reports),per)

    def set_record_mode(self,mode):self.record_mode=mode;self.scroll=0

    def open_setup(self):self.setup_open=True;self.paused=True;self.help=False

    def pick_nation(self,index):
        """Assign the clicked nation to whichever side the setup screen is on."""
        if self.setup_side=='Opponent':
            self.setup_enemy=None if self.setup_enemy==index else index
        else:
            self.setup_nation=index
            if self.setup_enemy==index:self.setup_enemy=None

    def start_campaign(self):
        self.init_command_ui()
        enemy=self.setup_enemy
        if enemy is not None and enemy==self.setup_nation:enemy=None
        self.world=World(random.SystemRandom().randrange(2**31),self.setup_nation,enemy)
        self.selected=[];self.mode='Select';self.tab='Fleet';self.scroll=0;self.accumulator=0
        self.air_home=None;self.build_base=None;self.reset_view();self.setup_open=False;self.help=False
        self.paused=True
        group=next((f for f in self.world.formations if self.world.mine(f.side)),None)
        if group:self.choose_formation(group)
        self.message('Campaign ready. Choose your forces, then press Resume.')

    def draw_setup(self):
        shade=pg.Surface((self.w,self.h),pg.SRCALPHA);shade.fill((3,10,17,230));self.screen.blit(shade,(0,0))
        r=pg.Rect(self.w//2-435,self.h//2-370,870,740)
        pg.draw.rect(self.screen,PANEL,r,border_radius=12);pg.draw.rect(self.screen,EDGE,r,1,border_radius=12)
        x=r.x+28;y=r.y+20;w=r.w-56
        picking_enemy=self.setup_side=='Opponent'
        self.text('CHOOSE THE COMBATANTS',x,y,28);y+=42
        y=self.wrap('Forty historical and alternate-history naming themes, each with its own ships '
                    'and its own officer corps. You hold Belitung Island, your opponent holds '
                    'Negros, two harbours each and three fleets a side. Everything between is '
                    'unclaimed. The sector itself is the same chart every campaign. The veteran '
                    'opponent starts stronger, earns more, pays less, and rebuilds hard after a beating.',x,y,w,16)
        y+=10
        # One grid, switched between the two sides you are choosing for.
        for n,(label,active) in enumerate((('Your nation',not picking_enemy),('Opponent',picking_enemy))):
            self.button(label,x+n*(w//2+4),y,w//2-4,30,
                        lambda v=label:setattr(self,'setup_side',v),active)
        y+=38
        start=self.setup_page*20
        for n,(name,port,ships) in enumerate(NATIONS[start:start+20]):
            index=start+n
            chosen=(self.setup_enemy==index) if picking_enemy else (self.setup_nation==index)
            taken=index==(self.setup_nation if picking_enemy else self.setup_enemy)
            self.button(name,x+(n%2)*(w//2+4),y+(n//2)*37,w//2-4,31,
                        lambda i=index:self.pick_nation(i),chosen,disabled=taken)
        y+=378
        self.button('Previous nations',x,y,150,30,lambda:setattr(self,'setup_page',0),disabled=self.setup_page==0)
        self.button('More nations',x+158,y,150,30,lambda:setattr(self,'setup_page',1),disabled=self.setup_page==1)
        self.text(f'{self.setup_page+1} / 2',x+320,y+5,14,MUTED)
        if picking_enemy:
            self.button('Random opponent',x+w-170,y,170,30,lambda:setattr(self,'setup_enemy',None),self.setup_enemy is None)
        y+=40
        mine=nation(self.setup_nation)
        self.text(self.compact('You: '+mine['name']+'   /   '+', '.join(mine['ships'][:3]),w),x,y,16,BLUE);y+=26
        if self.setup_enemy is None:
            self.text('Opponent: randomly chosen when the campaign starts',x,y,16,RED);y+=30
        else:
            theirs=nation(self.setup_enemy)
            self.text(self.compact('Opponent: '+theirs['name']+'   /   '+', '.join(theirs['ships'][:3]),w),x,y,16,RED);y+=30
        self.button('START NEW CAMPAIGN',x,y,290,37,self.start_campaign,True)
        self.button('Return to current game',x+302,y,225,37,lambda:setattr(self,'setup_open',False))
        self.button('Load saved campaign',x+539,y,w-539,37,self.load)
        self.text('Starting a new campaign replaces the current unsaved game.',x,y+49,12,MUTED)


