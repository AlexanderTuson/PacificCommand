"""Procedural chart artwork; rendering never changes simulation state."""
import math
import random
import pygame as pg
from simulation import Ship, Island, WIDTH, HEIGHT
from terrain import TerrainView
from simulation import MOUNTS, MATERIALS
from geography import REGION_WEIGHT
from geography import BAY_KINDS, OPEN_KINDS

OCEAN_KINDS={'Sea','Shelf'}
CHANNEL_KINDS={'Strait','Passage','Channel','Narrows'}
WATER_KINDS=set(BAY_KINDS)|set(OPEN_KINDS)

BLUE=(100,215,229);RED=(246,145,126);GOLD=(235,202,133);MUTED=(151,175,184)
# Chart colours are darker than the panel colours so they read on the bright ocean.
MAP_BLUE=(24,66,158);MAP_RED=(184,38,36);MAP_NEUTRAL=(112,118,112);MAP_GOLD=(255,206,56);HALO=(238,246,252)
def color(side):return MAP_BLUE if side=='Blue' else MAP_RED if side=='Red' else MAP_NEUTRAL


def shade(colour,factor):
    return tuple(max(0,min(255,int(c*factor))) for c in colour)

# (length, beam) in pixels at 1x for each ship class.
SHIP_DIMS={'BB':(40,9.5),'CA':(34,8),'CL':(30,7),'DD':(25,5.4),'AP':(30,8.4),'AK':(28,8.4)}
BASE_FILL={'Blue':(30,86,196),'Red':(206,50,44),'Neutral':(150,156,150)}
UNHELD=(150,156,150)

class ChartArtwork:
    # Every colour the chart gives a side comes out of the register, so
    # a sector of thirteen countries draws from one table rather than
    # from five scattered pairs of literals. Unheld ground stays grey.
    def base_fill(self,side):
        """The colour a power's settlements and its hulls are drawn in."""
        held=self.world.powers.get(side)
        return tuple(held.colour) if held is not None else UNHELD

    def map_colour(self,side):
        """The same, darkened for labels so it reads on a bright ocean."""
        if side=='Blue':return MAP_BLUE
        if side=='Red':return MAP_RED
        held=self.world.powers.get(side)
        return shade(held.colour,.78) if held is not None else MAP_NEUTRAL

    # Friend or foe, with thirteen countries on the chart.
    #
    # Blue-for-friendly and red-for-enemy carried the whole question
    # while there were two sides, and it cannot carry it now: a realm's
    # colour has to say which realm it is, because that is the thing
    # there are thirteen of. So colour says who they are and the ring
    # says where you stand with them — and the ring moves the moment a
    # war begins, which is exactly when the player needs to see it.
    #
    # The two are told apart by shape as well as by colour, because
    # several of the thirteen national colours are reddish and a chart
    # that needs the player to judge a hue against a hue at a glance is
    # a chart that will be misread: a friend wears a closed ring and an
    # enemy a broken one.
    FRIEND_RING=(238,250,242)
    FOE_RING=(238,62,46)
    FOE_ARCS=4

    def standing_ring(self,side):
        """The marking a power's units carry, or None for drawn plain."""
        w=self.world
        me=w.me
        if me is None or side not in w.powers:return None
        if w.friendly(me,side):return self.FRIEND_RING,False
        if w.at_war(me,side):return self.FOE_RING,True
        return None

    def mark_standing(self,side,x,y,r,width=2):
        """Ring whatever is at (x,y) according to where you stand."""
        mark=self.standing_ring(side)
        if mark is None:return False
        colour,broken=mark
        x,y,r=int(x),int(y),int(r)
        if not broken:
            pg.draw.circle(self.screen,colour,(x,y),r,width)
            return True
        box=(x-r,y-r,2*r,2*r)
        span=math.tau/self.FOE_ARCS
        for n in range(self.FOE_ARCS):
            start=span*n+span*.25
            pg.draw.arc(self.screen,colour,box,start,start+span*.5,width)
        return True

    def panel_tint(self,side):
        """A power's colour, lightened to read as text on a dark panel."""
        if side=='Blue':return BLUE
        if side=='Red':return RED
        held=self.world.powers.get(side)
        return shade(held.colour,1.45) if held is not None else MUTED

    def holder(self,side,short=False):
        """Who holds this, said the way the player would say it.

        His own keeps the word it always had, and so does anybody he is
        actually fighting; everybody else is named, because 'unclaimed'
        stopped being true the moment the sector had countries in it.
        The enemy used to be whoever was called Red, which was the
        opponent's name rather than his standing.
        """
        if self.world.mine(side):return 'yours'
        held=self.world.powers.get(side)
        if held is None:return 'unclaimed'
        if self.world.at_war(self.world.me,side):
            return held.short if short else f'{held.name} (the enemy)'
        name=held.short if short else held.name
        standing=self.world.stance(self.world.me,side)
        return name if short else f'{name} ({standing.lower()})'

    def shape(self,points,x,y,heading,fill,scale=1):
        c,s=math.cos(heading),math.sin(heading)
        vertices=[(x+(dx*c-dy*s)*scale,y+(dx*s+dy*c)*scale) for dx,dy in points]
        pg.draw.polygon(self.screen,fill,vertices)

    def map_label(self,text,x,y,size=12,c=MAP_BLUE):
        """Dark text with a pale halo so it reads on both ocean and land."""
        font=self.fonts[size]
        halo=font.render(str(text),True,HALO)
        for dx,dy in ((-1,0),(1,0),(0,-1),(0,1),(-1,-1),(1,1),(-1,1),(1,-1)):self.screen.blit(halo,(x+dx,y+dy))
        self.screen.blit(font.render(str(text),True,c),(x,y))

    def ring(self,x,y,r,c,width=2):
        pg.draw.circle(self.screen,(10,24,40),(x,y),r+1,width+2)
        pg.draw.circle(self.screen,c,(x,y),r,width)

    # How big a place is drawn, by what sort of place it is.
    PLACE_SIZE={'City':14,'Town':12,'Village':10,'Anchorage':8}
    # The zoom at which a place is worth naming on the chart.
    LABEL_ZOOM={'City':1.0,'Town':2.0,'Village':2.8,'Anchorage':3.6}

    def base_art(self,i):
        """Round base marker, sized by the standing of the place."""
        x,y=self.world_to_screen(i.x,i.y)
        # The marker says how much the place is worth, so a fishing
        # anchorage does not sit on the chart looking like a fleet base.
        # An inland town is drawn smaller again: nothing you can do from a
        # ship happens there.
        base=16 if i.capital else self.PLACE_SIZE.get(i.place,11)
        if i.landlocked:base-=3
        r=int(base+min(5,self.zoom*.5))
        fill=self.base_fill(i.side)
        pg.draw.circle(self.screen,(8,24,40),(x+2,y+3),r+2)
        pg.draw.circle(self.screen,(250,252,255),(x,y),r+2)
        pg.draw.circle(self.screen,fill,(x,y),r)
        pg.draw.circle(self.screen,tuple(min(255,v+55) for v in fill),(x,y),r-3,1)
        if i.capital:
            # A star on every seat of government, not on two of them.
            # Thirteen stars is what the sector actually looks like, and
            # the ring drawn over the top says which of them you are at
            # war with.
            pts=[]
            for n in range(10):
                a=-math.pi/2+n*math.pi/5;rr=(r-4) if n%2==0 else (r-4)*.42
                pts.append((x+math.cos(a)*rr,y+math.sin(a)*rr))
            pg.draw.polygon(self.screen,(255,244,200),pts)
        elif i.landlocked:
            # A roof and a chimney rather than an anchor: there is no water
            # here and an anchor on an inland town reads as a harbour.
            c=(250,252,255);u=r/12
            pg.draw.polygon(self.screen,c,[(x,y-5*u),(x+5*u,y),(x-5*u,y)])
            pg.draw.rect(self.screen,c,(x-4*u,y,8*u,5*u))
        else:
            # Simple anchor: ring, shank, stock and flukes.
            c=(250,252,255);u=r/12
            pg.draw.circle(self.screen,c,(x,int(y-5*u)),max(1,int(2*u)),1)
            pg.draw.line(self.screen,c,(x,y-3*u),(x,y+5*u),max(1,int(1.6*u)))
            pg.draw.line(self.screen,c,(x-3*u,y-1*u),(x+3*u,y-1*u),max(1,int(1.4*u)))
            pg.draw.arc(self.screen,c,(x-5*u,y-1*u,10*u,9*u),math.pi,math.tau,max(1,int(1.6*u)))
        self.mark_standing(i.side,x,y,r+4)
        if i.capture:
            pg.draw.arc(self.screen,MAP_GOLD,(x-r-5,y-r-5,2*r+10,2*r+10),math.pi/2,math.pi/2+math.tau*min(1,i.capture/100),4)
        if i.id in self.selected:self.ring(x,y,r+7,MAP_GOLD,3)
        return x,y,r

    def troop_art(self,u,x,y):
        """A counter, not a ship.

        Land units read as blocks on a map rather than as silhouettes;
        drawing a regiment as a little hull would make the chart lie
        about what it is looking at.
        """
        w,h=15,11
        box=pg.Rect(int(x-w/2),int(y-h/2),w,h)
        pg.draw.rect(self.screen,(10,22,32),box.inflate(2,2),border_radius=2)
        pg.draw.rect(self.screen,self.base_fill(u.side),box,border_radius=2)
        pg.draw.rect(self.screen,(236,244,250),box,1,border_radius=2)
        # The crossed belts of an infantry counter.
        pg.draw.line(self.screen,(236,244,250),box.topleft,box.bottomright,1)
        pg.draw.line(self.screen,(236,244,250),box.bottomleft,box.topright,1)
        self.mark_standing(u.side,x,y,10)
        share=max(0.0,min(1.0,u.strength/max(1.0,u.max_strength)))
        if share<.999:
            bar=pg.Rect(box.x,box.bottom+2,w,2)
            pg.draw.rect(self.screen,(60,22,22),bar)
            pg.draw.rect(self.screen,(214,86,70) if share<.5 else (120,196,128),
                         pg.Rect(bar.x,bar.y,int(w*share),2))
        return box

    def draw_troops(self):
        """Every regiment ashore that you can see."""
        for u in self.world.infantry:
            if not u.alive or u.embarked:continue
            if not self.world.mine(u.side) and u.id not in self.world.visible[self.world.me]:continue
            x,y=self.world_to_screen(u.x,u.y)
            if not self.map.collidepoint(x,y):continue
            box=self.troop_art(u,x,y)
            if u.order=='Retreat':
                # A broken regiment is worth seeing at a glance.
                pg.draw.circle(self.screen,(226,96,80),(x,y),13,2)
            if u.id in self.selected:
                self.ring(x,y,13,MAP_GOLD,2)
                if u.destination:
                    dx,dy=self.world_to_screen(*u.destination)
                    pg.draw.line(self.screen,MAP_GOLD,(x,y),(dx,dy),1)
            if u.id in self.selected or self.zoom>=2.2:
                self.map_label(u.name,x+12,y-14,12,self.map_colour(u.side))

    def hull_sprite(self,kind,side):
        """Draw a ship at 4x facing east; callers scale and rotate it."""
        length,beam=SHIP_DIMS.get(kind,SHIP_DIMS['CL']);S=4
        L,B=length*S,beam*S
        surf=pg.Surface((int(L+24),int(B+24)),pg.SRCALPHA);cx,cy=surf.get_width()/2,surf.get_height()/2
        def poly(scale_x,scale_y,fill):
            pts=[(L/2,0),(L/2-.14*L,B/2*.78),(L/2-.3*L,B/2),(-L/2+.08*L,B/2),(-L/2,B/2*.8),(-L/2,-B/2*.8),(-L/2+.08*L,-B/2),(L/2-.3*L,-B/2),(L/2-.14*L,-B/2*.78)]
            pg.draw.polygon(surf,fill,[(cx+px*scale_x,cy+py*scale_y) for px,py in pts])
        hull=shade(self.base_fill(side),.9) if side in self.world.powers else (120,126,120)
        trade=kind in ('AP','AK')
        poly(1.04,1.12,(238,246,252));poly(1,1,(14,28,44));poly(.97,.9,hull)
        poly(.88,.62,(150,118,84) if trade else (176,182,178))
        dark=(58,64,70);mid=(96,102,108)
        def rect(x0,x1,half,fill):pg.draw.rect(surf,fill,(cx+x0*L,cy-half*B,(x1-x0)*L,2*half*B))
        def turret(px,facing,rad):
            c=(cx+px*L,cy);pg.draw.circle(surf,dark,c,int(rad*B));pg.draw.circle(surf,(124,130,136),(c[0]-rad*B*.25,c[1]-rad*B*.25),max(1,int(rad*B*.45)))
            for off in (-.09,.09):pg.draw.line(surf,(34,38,42),(c[0],c[1]+off*B),(c[0]+facing*rad*B*2.0,c[1]+off*B),max(2,int(.07*B)))
        def funnel(px,rad):
            pg.draw.ellipse(surf,(40,44,48),(cx+px*L-rad*B*1.3,cy-rad*B,rad*B*2.6,rad*B*2))
            pg.draw.ellipse(surf,(78,82,86),(cx+px*L-rad*B*.9,cy-rad*B*.7,rad*B*1.6,rad*B*1.2))
        if trade:
            for px,w in ((.28,.1),(.12,.1),(-.04,.1)):
                rect(px-w/2,px+w/2,.2,(112,84,56) if kind=='AK' else (96,120,110))
                rect(px-w/2+.012,px+w/2-.012,.14,(138,104,70) if kind=='AK' else (122,148,136))
            rect(-.3,-.2,.26,mid);rect(-.29,-.21,.2,(150,156,160));funnel(-.34,.14)
            pg.draw.line(surf,dark,(cx+.38*L,cy),(cx+.38*L,cy-B*.3),2)
        else:
            heavy=kind in ('BB','CA')
            rect(.0,.11,.2 if heavy else .16,mid);rect(.02,.09,.12,(150,156,160))
            funnel(-.07,.14 if kind!='DD' else .1);funnel(-.18,.14 if kind!='DD' else .1)
            if kind in ('DD','CA'):rect(-.12,-.1,.2,(70,76,82))
            # Turrets and tubes are drawn from the same table the gunnery rules
            # use, so what you see on the chart is what can actually fire.
            size={'BB':.2,'CA':.17,'CL':.14,'DD':.13}.get(kind,.13)
            # Bearing 90 is starboard, which with the sprite facing east and
            # screen y running downwards is +y. Keeping that straight here is
            # what makes a muzzle flash appear on the side that is shooting.
            for m in MOUNTS.get(kind,()):
                side_sign=1 if m['centre']==90 else -1
                if m['weapon']=='gun':
                    if m['centre'] in (90,270):
                        pg.draw.circle(surf,dark,(cx+m['station']*L,cy+side_sign*B*.34),int(size*B*.6))
                    else:
                        turret(m['station'],1 if m['centre']==0 else -1,size)
                else:
                    pg.draw.rect(surf,(44,50,56),(cx+m['station']*L-size*B*.9,
                                                  cy+side_sign*B*.22-size*B*.3,
                                                  size*B*1.8,size*B*.6))
        return surf

    def ship_sprite(self,kind,side,zoom_factor,heading):
        cache=getattr(self,'_ship_sprites',None)
        if cache is None or len(cache)>4000:cache=self._ship_sprites={}
        bucket=int(round(math.degrees(heading)/6))%60
        key=(kind,side,round(zoom_factor,1),bucket)
        sprite=cache.get(key)
        if sprite is None:
            base=cache.get((kind,side,'base'))
            if base is None:base=cache[(kind,side,'base')]=self.hull_sprite(kind,side)
            f=zoom_factor/4
            small=pg.transform.smoothscale(base,(max(4,int(base.get_width()*f)),max(4,int(base.get_height()*f))))
            sprite=cache[key]=pg.transform.rotozoom(small,-bucket*6,1)
        return sprite

    def ship_zoom(self):
        """Hulls grow with the chart but level off, so deep zoom stays readable."""
        return min(2.6,max(1.0,.55+self.zoom*.32))

    def ship_art(self,s,x,y):
        zf=self.ship_zoom();length=SHIP_DIMS.get(s.kind,SHIP_DIMS['CL'])[0]*zf
        dx,dy=math.cos(s.heading),math.sin(s.heading)
        if s.destination or s.route:
            # V-shaped wake with a foam trail so movement and heading are obvious.
            for side in (-1,1):
                a=s.heading+math.pi+side*.28
                pg.draw.aaline(self.screen,(232,244,252),(x-dx*length*.42,y-dy*length*.42),(x+math.cos(a)*length*1.1,y+math.sin(a)*length*1.1))
            pg.draw.line(self.screen,(214,234,248),(x-dx*length*.5,y-dy*length*.5),(x-dx*length*1.25,y-dy*length*1.25),2)
        sprite=self.ship_sprite(s.kind,s.side,zf,s.heading)
        shadow=sprite.copy();shadow.fill((0,30,70,90),special_flags=pg.BLEND_RGBA_MULT)
        self.screen.blit(shadow,shadow.get_rect(center=(x+2,y+3)))
        # Under the hull rather than around it: a ring drawn over the
        # sprite hides the thing it is annotating, and the standing is
        # context for the ship, not a part of her.
        self.mark_standing(s.side,x,y,length*.62)
        self.screen.blit(sprite,sprite.get_rect(center=(x,y)))

    def plane_art(self,p,x,y):
        size=1.15 if p.role=='Land bomber' else .9
        size*=min(1.4,max(1,self.zoom*.5))
        outline=[(11,0),(5,-1),(1,-2),(-2,-10),(-5,-10),(-3,-2),(-9,-1),(-11,-4),(-13,-4),(-11,0),(-13,4),(-11,4),(-9,1),(-3,2),(-5,10),(-2,10),(1,2),(5,1)]
        self.shape(outline,x,y,p.heading,self.map_colour(p.side),size)
        if p.role=='Land bomber':
            for offset in (-6,6):self.shape([(2,offset-1),(-2,offset-1),(-2,offset+1),(2,offset+1)],x,y,p.heading,(222,220,191),size)

    def draw_map(self):
        pg.draw.rect(self.screen,(18,77,119),self.map,border_radius=8)
        self.screen.set_clip(self.map)
        pg.draw.rect(self.screen,(50,138,204),self.map)
        if not hasattr(self,'terrain'):self.terrain=TerrainView()
        self.terrain.draw(self.screen,self.world.board,self.map,self.center,self.scale)
        self.draw_board()
        markers=self.formation_markers()
        grouped={u.id for f,x,y in markers for u in self.world.members(f)}
        labels=getattr(self,'label_rects',[]);pending=[]
        for s in self.world.ships:
            if not s.alive or s.id in grouped:continue
            if self.world.mine(s.side):x,y=self.world_to_screen(s.x,s.y)
            else:
                contact=self.world.contacts[self.world.me].get(s.id)
                if not contact:continue
                x,y=self.world_to_screen(*contact[:2])
                if s.id not in self.world.visible[self.world.me]:
                    self.ring(x,y,10,MAP_RED,2);self.map_label('?',x-4,y-10,14,MAP_RED);continue
            chosen=s.id in self.selected
            if chosen:
                self.ring(x,y,int(22*self.ship_zoom()/1.6),MAP_GOLD,2)
                if self.world.mine(s.side):
                    # Only draw the gun circle for a small selection; a dozen rings is noise.
                    if s.gun_range and len(self.selected)<=3:pg.draw.circle(self.screen,(236,244,250),(x,y),int(s.gun_range*self.scale),1)
                    point=s.destination
                    if s.target:
                        target=self.world.entity(s.target)
                        point=[target.x,target.y] if isinstance(target,Island) else self.world.contacts[self.world.me].get(s.target,[s.x,s.y])[:2]
                    if point:pg.draw.line(self.screen,MAP_GOLD,(x,y),self.world_to_screen(*point),2)
            self.ship_art(s,x,y)
            bar=int(SHIP_DIMS.get(s.kind,SHIP_DIMS['CL'])[0]*min(1.4,self.ship_zoom())*.8)
            top=y+int(9*self.ship_zoom())
            if s.hp<s.max_hp or chosen:
                pg.draw.rect(self.screen,(10,24,40),(x-bar//2-1,top-1,bar+2,5))
                pg.draw.rect(self.screen,(70,84,92),(x-bar//2,top,bar,3))
                pg.draw.rect(self.screen,(70,200,90) if s.hp>s.max_hp*.5 else (240,190,50) if s.hp>s.max_hp*.25 else (230,60,50),(x-bar//2,top,max(0,int(bar*s.hp/s.max_hp)),3))
            pending.append((chosen,s,x,y))
        # Names are only worth the clutter for ships you are working with: the
        # ones you have selected and the one under the cursor. Everything else
        # is identified by its hull and by the Fleet list.
        hover=getattr(self,'hover',None)
        crowd=len(pending)>3
        for chosen,s,x,y in sorted(pending,key=lambda v:not v[0]):
            pointed=s.id==hover
            if pointed:self.ring(x,y,int(16*self.ship_zoom()),(250,252,255),2)
            if not (chosen or pointed or (self.zoom>2.4 and not crowd)):continue
            text=f'{s.spec[0]} {s.name}' if (chosen or pointed) and self.zoom>1.5 else s.spec[0]
            w=self.fonts[12].size(text)[0]
            reach=int(13*self.ship_zoom())
            # Try a few berths for the label before giving up on it.
            spots=[(x+reach,y-18),(x+reach,y+2),(x-reach-w,y-18),(x-reach-w,y+2),
                   (x+reach,y-34),(x+reach,y+18),(x-w//2,y-36),(x-w//2,y+26)]
            box=None
            for sx,sy in spots:
                candidate=pg.Rect(sx,sy,w,16)
                if not any(candidate.colliderect(old) for old in labels):box=candidate;break
            if box is None:
                if not (chosen or pointed):continue
                box=pg.Rect(x+reach,y-18,w,16)
            labels.append(box)
            # A label pushed clear of its hull needs a line back to it.
            anchor=(box.centerx,box.centery)
            if math.hypot(anchor[0]-x,anchor[1]-y)>reach+22:
                pg.draw.line(self.screen,(236,244,250),(x,y),(box.left-2 if box.centerx>x else box.right+2,box.centery),1)
            self.map_label(text,box.x,box.y,12,
                           MAP_GOLD if pointed and not chosen else self.map_colour(s.side) if chosen else (46,58,70))
        for p in self.world.planes:
            if p.id in grouped or not p.airborne or not self.world.mine(p.side) and p.id not in self.world.visible[self.world.me]:continue
            x,y=self.world_to_screen(p.x,p.y)
            self.plane_art(p,x,y)
            if p.id in self.selected:
                self.ring(x,y,15,MAP_GOLD,2)
                if len(self.selected)<5:self.map_label(p.role,x+17,y-12,12,self.map_colour(p.side))
        self.draw_troops()
        for f,x,y in markers:
            pg.draw.circle(self.screen,(14,31,43),(x,y),14)
            pg.draw.circle(self.screen,MAP_GOLD if f.id==self.selected_formation else (236,244,250),(x,y),14,2)
            self.text('TF' if f.kind=='Task force' else 'SQ',x-9,y-9,12,BLUE)
            label=f.name+' / '+str(len(self.world.members(f))) if f.id==self.selected_formation or self.zoom>=1.6 else str(len(self.world.members(f)))
            self.map_label(label,x+18,y-10,12,MAP_BLUE)
        self.draw_rumour_marks()
        self.draw_operation_overlays()
        for t in self.world.torpedoes:
            if self.world.mine(t.side) or any(self.world.mine(s.side) and s.alive and math.hypot(s.x-t.x,s.y-t.y)<8 for s in self.world.ships):
                x,y=self.world_to_screen(t.x,t.y);pg.draw.line(self.screen,GOLD,(x,y),(x-t.dx*9,y-t.dy*9),2)
        observers=[(s.x,s.y,24) for s in self.world.ships if self.world.mine(s.side) and s.alive]+[(p.x,p.y,26) for p in self.world.planes if self.world.mine(p.side) and p.airborne]
        for effect in self.world.effects:
            x1,y1,x2,y2,time,kind=effect[:6]
            if not any(math.hypot(x-x2,y-y2)<r for x,y,r in observers):continue
            a=self.world_to_screen(x1,y1);b=self.world_to_screen(x2,y2)
            if kind=='hit':
                pg.draw.circle(self.screen,(255,236,150),b,9);pg.draw.circle(self.screen,(255,120,30),b,6);pg.draw.circle(self.screen,(255,250,225),b,3)
                continue
            mount=effect[6] if len(effect)>6 else None
            if mount:
                # Start the tracer at the gun that fired it rather than at the
                # middle of the ship, so you can see which turrets are bearing.
                station,centre,heading,kind_of=mount
                length,beam=SHIP_DIMS.get(kind_of,SHIP_DIMS['CL'])
                f=self.ship_zoom()
                px=station*length*f
                py=0.0 if centre in (0,180) else (beam*.34*f if centre==90 else -beam*.34*f)
                c,s=math.cos(heading),math.sin(heading)
                a=(a[0]+px*c-py*s,a[1]+px*s+py*c)
                pg.draw.circle(self.screen,(255,246,206),(int(a[0]),int(a[1])),max(2,int(1.6*f)))
            pg.draw.line(self.screen,(255,226,120),a,b,2)
        if self.drag:
            pos=getattr(self,'pointer',pg.mouse.get_pos())
            r=pg.Rect(self.drag,(pos[0]-self.drag[0],pos[1]-self.drag[1]));r.normalize()
            pg.draw.rect(self.screen,BLUE,r,1)
        self.map_label('INNER PASSAGES  /  960 x 640 NM     BLUE: FRIENDLY    RED: ENEMY',self.map.x+12,self.map.bottom-25,12,(30,50,70))
        self.screen.set_clip(None)
        pg.draw.rect(self.screen,(43,66,78),self.map,1,border_radius=8)

    def region_tint(self,region):
        """Colour a sea area by what kind of water it is, varied so neighbours differ."""
        base={'Sea':(46,96,168),'Shelf':(38,118,150),
              'Strait':(28,140,138),'Passage':(32,132,150),'Channel':(30,124,158),'Narrows':(24,150,130),
              'Gulf':(52,116,96),'Sound':(46,124,104),'Bight':(58,124,88),'Bay':(64,130,84),
              'Inlet':(70,134,78),'Cove':(78,138,74),
              'Bank':(150,124,52),'Shoal':(158,132,48),'Reef':(164,116,56),
              'Deep':(70,80,150),'Grounds':(120,110,60),'Rise':(104,112,64)}.get(region['kind'],(60,100,150))
        shift=(region['id']*53%44)-22
        return tuple(max(0,min(255,c+shift)) for c in base)

    def draw_sea_regions(self):
        """The sea divided into its named bodies of water, with their boundaries."""
        board=self.world.board
        key=(self.map.size,round(self.center[0],1),round(self.center[1],1),round(self.scale,4),
             len(board.regions))
        if getattr(self,'_region_key',None)!=key:
            layer=pg.Surface(self.map.size,pg.SRCALPHA)
            offset=(self.map.x,self.map.y)
            for region in board.regions:
                points=[self.world_to_screen(*v) for v in region['polygon']]
                points=[(px-offset[0],py-offset[1]) for px,py in points]
                xs=[p[0] for p in points];ys=[p[1] for p in points]
                if max(xs)<0 or min(xs)>self.map.w or max(ys)<0 or min(ys)>self.map.h:continue
                tint=self.region_tint(region)
                pg.draw.polygon(layer,tint+(104,),points)
                pg.draw.lines(layer,(10,26,42,210),True,points,3)
                pg.draw.lines(layer,tuple(min(255,c+70) for c in tint)+(255,),True,points,1)
            self._region_layer=layer;self._region_key=key
        self.screen.blit(self._region_layer,self.map.topleft)
        # Name the areas big enough to be worth naming at this zoom.
        used=[]
        for region in sorted(board.regions,key=lambda r:-r['area']):
            x,y=self.world_to_screen(region['x'],region['y'])
            if not self.map.collidepoint(x,y):continue
            span=math.sqrt(region['area'])*self.scale
            if span<64:continue
            size=18 if span>240 else 16 if span>140 else 12
            title=region['name'].upper() if region['kind'] in ('Sea','Shelf') else region['name']
            width=self.fonts[size].size(title)[0]
            if width>span*1.5:continue
            box=pg.Rect(x-width//2,y-size//2,width,size+4)
            if any(box.inflate(10,6).colliderect(old) for old in used):continue
            used.append(box)
            self.map_label(title,box.x,box.y,size,(14,34,54))

    def draw_board(self):
        if self.sea_regions:self.draw_sea_regions()
        if self.land_regions:self.draw_provinces()
        self.draw_held_provinces()
        self.draw_hamlets()
        self.draw_resource_marks()
        # One collision map for every label on the chart, so base, geography and
        # ship names never stack on top of one another.
        used=self.label_rects=[]
        # Lesser places first, so a city is never hidden behind an anchorage,
        # and each place earns its label at the zoom its standing deserves:
        # the cities read on the overview, the anchorages only close in.
        for i in sorted(self.world.islands,key=lambda b:self.PLACE_SIZE.get(b.place,8)):
            x,y,r=self.base_art(i)
            shows=self.LABEL_ZOOM.get(i.place,3.6)
            if self.geo_labels and (self.zoom>=shows or i.capital or i.id in self.selected):
                # 'HQ' is for your own seat of government and nowhere
                # else. It used to mark the two belligerents' harbours,
                # which read as though the sector had two headquarters
                # and eleven provinces.
                text=('HQ / ' if i.capital and self.world.mine(i.side) else '')+i.name
                size=14 if i.capital or i.place=='City' else 12
                box=pg.Rect(x+r+5,y-6,self.fonts[size].size(text)[0],size+4)
                used.append(box)
                self.map_label(text,box.x,box.y,size,self.map_colour(i.side))
        if self.geo_labels:
            tier=1 if self.zoom<1.6 else 2 if self.zoom<2.6 else 3
            for feature in sorted(self.world.board.features,key=lambda f:f['tier']):
                if feature['tier']>tier:continue
                # The region view names the water itself; don't label it twice.
                if self.sea_regions and feature['kind'] in REGION_WEIGHT:continue
                x,y=self.world_to_screen(feature['x'],feature['y'])
                if not self.map.collidepoint(x,y):continue
                kind=feature['kind']
                size=18 if kind in OCEAN_KINDS else 14 if kind in CHANNEL_KINDS or kind=='Island' else 12
                title=feature['name'].upper() if feature['tier']==0 else feature['name']
                width=self.fonts[size].size(title)[0]
                rect=pg.Rect(x-width//2,y-8,width,size+6)
                if any(rect.inflate(12,8).colliderect(old) for old in used):continue
                used.append(rect)
                # A sea's centre can fall on land, so every label carries a halo.
                if kind in OCEAN_KINDS:self.map_label(title,rect.x,rect.y,size,(22,74,138))
                elif kind in CHANNEL_KINDS or kind in WATER_KINDS:
                    self.map_label(title,rect.x,rect.y,size,(30,92,152))
                else:self.map_label(title,rect.x,rect.y,size,(52,46,28))

    # A quick glyph per resource: a derrick for oil, an ingot for iron, a
    # tapped tree for rubber. Drawn small, so the chart reads at a glance.
    RESOURCE_TINT={'Oil':(28,28,34),'Iron':(126,96,82),'Coal':(48,48,54),
                   'Copper':(182,112,66),'Rubber':(78,116,64)}

    def draw_resource_marks(self):
        """Where the sector's produce actually comes out of the ground.

        Only what is on screen and only once the chart is close enough to
        read; the loop is over deposits, of which there are a few dozen, so
        it costs nothing per frame.
        """
        board=self.world.board
        land=getattr(board,'landform',None)
        if land is None or self.zoom<1.3:return
        owner={i.id:i.side for i in self.world.islands}
        for feature in land.features:
            x,y=self.world_to_screen(feature['x'],feature['y'])
            if not self.map.collidepoint(x,y):continue
            resource=feature['resource']
            tint=self.RESOURCE_TINT.get(resource,(150,120,60))
            side=owner.get(feature['port'],'Neutral')
            ring=shade(self.base_fill(side),1.35) if side in self.world.powers else (214,206,170)
            r=5 if self.zoom<3 else 7
            pg.draw.circle(self.screen,(248,246,238),(x,y),r+2)
            pg.draw.circle(self.screen,ring,(x,y),r+2,2)
            pg.draw.circle(self.screen,tint,(x,y),r)
            if resource in ('Oil','Coal'):
                pg.draw.line(self.screen,(250,248,240),(x,y-r+1),(x,y+r-1),2)
            elif resource in ('Iron','Copper'):
                pg.draw.rect(self.screen,(250,248,240),(x-r+2,y-2,2*r-4,4))
            else:
                pg.draw.circle(self.screen,(250,248,240),(x,y),max(1,r-3))
            # The token always shows; its name obeys the declutter toggle,
            # because a dozen field names at once is a lot to read through.
            if self.geo_labels and self.zoom>=2.6:
                self.map_label(feature['name'],x+r+4,y-7,12,(52,44,26))
            # Clicking the token says which harbour ships it, which is the
            # question worth asking: it tells you what taking that port buys.
            self.buttons.append((pg.Rect(x-r-3,y-r-3,2*r+6,2*r+6),
                                 lambda f=feature:self.explain_deposit(f)))

    def explain_deposit(self,feature):
        port=self.world.entity(feature['port'])
        held=self.holder(getattr(port,'side',''))
        kind=('a strategic material' if feature['resource'] in MATERIALS
              else 'sold for credits')
        self.message(f"{feature['name']} in {feature.get('region','the interior')}: "
                     f"{feature['resource']}, {kind}. Shipped out through "
                     f"{port.name if port else 'no harbour'} ({held}).")

    def draw_hamlets(self):
        """The inland towns and villages that are not themselves bases.

        They are there so an island reads as inhabited country rather than
        empty green, and so there is somewhere for a road to go. Hamlets
        used to be scattered among them; they were never places anything
        happened at and they are gone.
        """
        board=self.world.board
        if self.zoom<1.8:return
        for site in getattr(board,'inland_sites',()):
            x,y=self.world_to_screen(*site['point'])
            if not self.map.collidepoint(x,y):continue
            kind=site['settlement']
            if kind=='Town':
                pg.draw.rect(self.screen,(252,248,238),(x-4,y-4,8,8))
                pg.draw.rect(self.screen,(72,60,40),(x-4,y-4,8,8),2)
            elif kind=='Village':
                pg.draw.circle(self.screen,(250,246,236),(x,y),4)
                pg.draw.circle(self.screen,(84,70,46),(x,y),4,2)
            else:
                pg.draw.circle(self.screen,(236,230,214),(x,y),2)
                pg.draw.circle(self.screen,(96,82,56),(x,y),2,1)
            if self.geo_labels and (self.zoom>=2.6 or kind=='Town'):
                self.map_label(site['place'],x+7,y-7,12,(58,48,30))

    def draw_held_provinces(self):
        """Outline the country belonging to whichever base is selected.

        Shown whether or not the land-region overlay is on: the question
        'what does this place actually control?' is worth being able to ask
        without turning the whole province map on.
        """
        board=self.world.board
        land=getattr(board,'landform',None)
        if land is None:return
        chosen=[i for i in self.world.islands if i.id in self.selected]
        for base in chosen:
            glow=(shade(self.base_fill(base.side),1.5)
                  if base.side in self.world.powers else (236,214,150))
            for province in land.provinces_of(base.id):
                self.outline_province(province,glow,2)
        # A single district the player has clicked on, picked out on its own.
        here=self.province_chosen()
        if here is not None:
            self.outline_province(here,(255,226,128),3,fill=(255,226,128,34))

    def province_chosen(self):
        """The district the player has clicked, if it still exists."""
        land=getattr(self.world.board,'landform',None)
        if land is None or getattr(self,'selected_province',None) is None:return None
        return next((p for p in land.provinces if p['id']==self.selected_province),None)

    def outline_province(self,province,colour,width,fill=None):
        if len(province['polygon'])<3:return
        points=[self.world_to_screen(*v) for v in province['polygon']]
        xs=[p[0] for p in points];ys=[p[1] for p in points]
        if max(xs)<self.map.x or min(xs)>self.map.right:return
        if max(ys)<self.map.y or min(ys)>self.map.bottom:return
        if fill:
            wash=pg.Surface(self.map.size,pg.SRCALPHA)
            pg.draw.polygon(wash,fill,[(x-self.map.x,y-self.map.y) for x,y in points])
            self.screen.blit(wash,self.map.topleft)
        pg.draw.lines(self.screen,(12,26,38),True,points,width+2)
        pg.draw.lines(self.screen,colour,True,points,width)

    def draw_provinces(self):
        """Land divided into its provinces, the way the sea is into areas."""
        board=self.world.board
        land=getattr(board,'landform',None)
        if land is None:return
        key=(self.map.size,round(self.center[0],1),round(self.center[1],1),
             round(self.scale,4),len(land.provinces))
        if getattr(self,'_province_key',None)!=key:
            layer=pg.Surface(self.map.size,pg.SRCALPHA)
            offset=(self.map.x,self.map.y)
            for province in land.provinces:
                if len(province['polygon'])<3:continue
                points=[self.world_to_screen(*v) for v in province['polygon']]
                points=[(px-offset[0],py-offset[1]) for px,py in points]
                xs=[p[0] for p in points];ys=[p[1] for p in points]
                if max(xs)<0 or min(xs)>self.map.w or max(ys)<0 or min(ys)>self.map.h:continue
                pg.draw.lines(layer,(38,30,18,190),True,points,2)
            self._province_layer=layer
            self._province_key=key
        self.screen.blit(self._province_layer,self.map.topleft)
        if self.zoom>=2.4:
            for province in land.provinces:
                x,y=self.world_to_screen(province['x'],province['y'])
                if not self.map.collidepoint(x,y):continue
                # A district with a field in it has a token sitting on its
                # middle, and the name used to be printed straight over the
                # top of it. Lift the name clear.
                drop=-24 if province['resource'] else -7
                width=self.fonts[12].size(province['name'])[0]
                self.map_label(province['name'],x-width//2,y+drop,12,(60,50,30))

    def draw_rumour_marks(self):
        """Plot recent hearsay as a circle of uncertainty, fading as it ages."""
        now=self.world.time
        for report in self.world.rumours[-10:]:
            if not report['position']:continue
            age=now-report['time']
            if age>4320:continue                      # three days and it is history
            x,y=self.world_to_screen(*report['position'])
            radius=max(8,int(report['spread']*self.scale))
            if not self.map.inflate(radius*2,radius*2).collidepoint(x,y):continue
            fade=max(40,int(190*(1-age/4320)))
            tone={'Reliable':(140,220,160),'Fair':(236,200,110)}.get(report['confidence'],(220,130,120))
            ring=pg.Surface((radius*2+4,radius*2+4),pg.SRCALPHA)
            # A dashed ring: hearsay, not a contact.
            for step in range(0,72,2):
                a=step*math.tau/72;b=(step+1)*math.tau/72
                pg.draw.line(ring,tone+(fade,),
                             (radius+2+math.cos(a)*radius,radius+2+math.sin(a)*radius),
                             (radius+2+math.cos(b)*radius,radius+2+math.sin(b)*radius),1)
            self.screen.blit(ring,(x-radius-2,y-radius-2))
            pg.draw.line(self.screen,tone+(fade,),(x-4,y),(x+4,y),1)
            pg.draw.line(self.screen,tone+(fade,),(x,y-4),(x,y+4),1)
            if self.zoom>=1.6 and age<2880:
                label=report['destination'] if report['source'] in ('intercept','harbour','prisoner') else 'reported'
                self.map_label(label or 'reported',x+radius+4,y-8,12,(58,62,70))

    def draw_fortifications(self):
        """Entrenchments: dashed while they are being dug, solid when done.

        Drawn every frame rather than baked into the terrain, because
        progress moves continuously and re-baking the ground for it
        would thrash the terrain cache.
        """
        for work in self.world.fortifications:
            if len(work.path)<2:continue
            mine=self.world.mine(work.side)
            colour=(96,186,120) if mine else (214,96,84)
            points=[self.world_to_screen(*p) for p in work.path]
            if work.finished:
                pg.draw.lines(self.screen,(12,26,20),False,points,5)
                pg.draw.lines(self.screen,colour,False,points,3)
            else:
                # Dashed: every other segment of each leg.
                for a,b in zip(points,points[1:]):
                    span=math.hypot(b[0]-a[0],b[1]-a[1])
                    steps=max(1,int(span/9))
                    for n in range(0,steps,2):
                        t0,t1=n/steps,min(1.0,(n+1)/steps)
                        pg.draw.line(self.screen,colour,
                                     (a[0]+(b[0]-a[0])*t0,a[1]+(b[1]-a[1])*t0),
                                     (a[0]+(b[0]-a[0])*t1,a[1]+(b[1]-a[1])*t1),2)
            if mine and not work.finished:
                self.map_label(f'{work.progress:.0f}%',points[0][0]+8,
                               points[0][1]-14,12,MAP_BLUE)

    def draw_operation_overlays(self):
        self.draw_fortifications()
        f=self.selected_group()
        if f and f.polygon:
            pg.draw.lines(self.screen,GOLD,True,[self.world_to_screen(*v) for v in f.polygon],2)
        if f and f.kind=='Task force':
            members=self.world.members(f)
            if members:
                leader=members[0]
                if leader.route:
                    pg.draw.lines(self.screen,GOLD,False,[self.world_to_screen(leader.x,leader.y)]+[self.world_to_screen(*v) for v in leader.route],1)
        if self.patrol_points:
            points=[self.world_to_screen(*v) for v in self.patrol_points]
            if len(points)>1:pg.draw.lines(self.screen,GOLD,False,points,2)
            for p in points:pg.draw.circle(self.screen,GOLD,p,4)
        for b in self.world.battles:
            if b.ended is not None and b.id!=self.battle_focus:continue
            x,y=self.world_to_screen(b.x,b.y)
            pg.draw.circle(self.screen,RED,(x,y),20,2)
            pg.draw.line(self.screen,RED,(x-7,y-7),(x+7,y+7),2)
            pg.draw.line(self.screen,RED,(x+7,y-7),(x-7,y+7),2)
            if b.id==self.battle_focus or self.zoom>2:self.text(b.name,x+25,y-10,12,RED)
        planes=[p for p in self.selected_entities() if hasattr(p,'airborne') and self.world.mine(p.side) and p.status!='Lost']
        if not planes:return
        homes={p.home for p in planes}
        for home_id in homes:
            home=self.world.entity(home_id)
            if home:
                x,y=self.world_to_screen(home.x,home.y)
                pg.draw.rect(self.screen,GOLD,(x-10,y-10,20,20),2)
                self.text('HOME: '+home.name,x+15,y-24,12,GOLD)
        for p in planes:
            x,y=self.world_to_screen(p.x,p.y);pg.draw.circle(self.screen,BLUE,(x,y),8,1)
            home=self.world.entity(p.home)
            if home and p.airborne:pg.draw.line(self.screen,(126,157,122),(x,y),self.world_to_screen(home.x,home.y),1)
        if not self.range_overlay:return
        # Show the limiting member rather than an unsafe average range.
        p=min(planes,key=lambda p:(p.endurance if p.airborne else 160)*p.speed)
        budget=max(0,(p.endurance if p.airborne else 160)-20)*p.speed/60
        x,y=self.world_to_screen(p.x,p.y)
        home=self.world.entity(p.home)
        return_distance=math.hypot(home.x-p.x,home.y-p.y) if home else budget
        safe=max(0,(budget-return_distance)/2)
        pg.draw.circle(self.screen,(110,223,224),(x,y),max(1,int(safe*self.scale)),1)
        radius=budget*self.scale
        for n in range(0,72,2):
            a=n*math.tau/72;b=(n+1)*math.tau/72
            pg.draw.line(self.screen,GOLD,(x+math.cos(a)*radius,y+math.sin(a)*radius),(x+math.cos(b)*radius,y+math.sin(b)*radius),1)
        if self.recovery_base:
            recovery=self.world.entity(self.recovery_base)
            if recovery:
                dest=self.world_to_screen(recovery.x,recovery.y);pg.draw.line(self.screen,GOLD,(x,y),dest,2)
                self.text('RECOVER: '+recovery.name,dest[0]+12,dest[1]+12,12,GOLD)

