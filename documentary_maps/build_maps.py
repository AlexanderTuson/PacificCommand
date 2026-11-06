from pathlib import Path
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Circle
import matplotlib.patheffects as pe

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent
S = json.loads((ROOT / 'campaign_save.json').read_text(encoding='utf-8'))
BASES = {i['name'].replace(' Anchorage', ''): i for i in S['islands']}
BATTLES = {b['id']: b for b in S['battles']}
PAPER, SEA, LAND, COAST = '#f5f1e7', '#e4edf0', '#bcc9b0', '#647a69'
INK, BLUE, RED, GOLD = '#183647', '#1c6092', '#a23f38', '#aa7629'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 11,
                     'text.color': INK, 'axes.labelcolor': INK,
                     'xtick.color': INK, 'ytick.color': INK})
HALO = [pe.withStroke(linewidth=3, foreground=PAPER)]


def canvas(title, subtitle, bounds, panel=False):
    fig = plt.figure(figsize=(15, 9.5), facecolor=PAPER)
    ax = fig.add_axes([.055, .13, .60 if panel else .89, .72])
    ax.set_facecolor(SEA)
    for l in S['board']['land']:
        ax.add_patch(Polygon(l['polygon'], facecolor=LAND, edgecolor=COAST,
                             linewidth=.8, zorder=2))
    x0, x1, y0, y1 = bounds
    ax.set_xlim(x0, x1)
    ax.set_ylim(y1, y0)
    ax.set_aspect('equal', adjustable='box')
    ax.grid(color='white', alpha=.65, linewidth=.7, zorder=1)
    ax.set_xlabel('East–west chart position (nautical miles)', fontsize=9)
    ax.set_ylabel('North–south chart position (nautical miles)', fontsize=9)
    ax.tick_params(labelsize=8)
    for sp in ax.spines.values(): sp.set_color('#a1afb0')
    fig.text(.055, .953, 'THE INNER PASSAGES  /  SPIRIT OF MOLOKAI', fontsize=10,
             color=GOLD, weight='bold', va='top')
    fig.text(.055, .913, title, fontsize=25, weight='bold', va='top')
    fig.text(.055, .867, subtitle, fontsize=11, va='top')
    # North is up; the save uses downward-increasing screen coordinates.
    ax.annotate('N', xy=(.96, .94), xytext=(.96, .82), xycoords='axes fraction',
                ha='center', weight='bold', fontsize=11,
                arrowprops={'arrowstyle': '-|>', 'color': INK, 'lw': 1.5})
    scale = 100 if x1-x0 > 500 else 25
    sx, sy = x0+(x1-x0)*.06, y1-(y1-y0)*.065
    ax.plot([sx, sx+scale], [sy, sy], color=INK, lw=2, zorder=5)
    for xx in [sx, sx+scale]:
        ax.plot([xx, xx], [sy-(y1-y0)*.008, sy+(y1-y0)*.008], color=INK, lw=1)
    ax.text(sx+scale/2, sy-(y1-y0)*.02, f'{scale} nautical miles', ha='center',
            fontsize=8, path_effects=HALO, zorder=8)
    return fig, ax


def base(ax, name, label=None, offset=(8, 8), color=BLUE):
    p = BASES[name]
    ax.scatter(p['x'], p['y'], s=65, marker='s', c=color, edgecolors='white',
               linewidths=1.2, zorder=6)
    if label is not False:
        ax.annotate(label or name, (p['x'], p['y']), xytext=offset,
                    textcoords='offset points', fontsize=10, weight='bold',
                    path_effects=HALO, zorder=8,
                    ha='left' if offset[0]>=0 else 'right', va='center')


def landlabel(ax, name, x, y, size=12):
    ax.text(x, y, name, fontsize=size, color='#46604e', style='italic',
            ha='center', va='center', zorder=4)


def finish(fig, name, note):
    fig.text(.055, .055, note, fontsize=9, color='#526773', va='bottom', linespacing=1.5)
    fig.savefig(OUT / name, dpi=170, facecolor=PAPER)
    plt.close(fig)


def paneltext(fig, y, title, body, color=INK):
    fig.text(.705, y, title, fontsize=12, weight='bold', color=color, va='top')
    fig.text(.705, y-.027, body, fontsize=10.5, linespacing=1.5, va='top')


# 1. A theatre chart: locations are exact; ownership is deliberately not a
# blanket colouring of territory that would imply unchanged wartime borders.
fig, ax = canvas('01  |  The sea they fought over',
                 'The whole theatre • western Hawaiian bases, eastern Samoan bases, and the contested centre',
                 (20, 930, 0, 640))
for name, off in [('Honolulu',(10,-8)), ('Enggano East',(-10,14)),
                  ('Morotai',(-12,-8)), ('Talaud',(10,-12)),
                  ('Mentawai',(10,-10)), ('Cebu',(-10,-12))]:
    base(ax,name,offset=off)
for name,off in [('Apia',(10,0)), ('Mindoro North',(10,12)),
                 ('Numfor',(10,-8)), ('Culion East',(-10,-16))]:
    base(ax,name,offset=off,color=RED)
base(ax,'Anambas',offset=(10,13),color=GOLD)
landlabel(ax,'ENGGANO',310,150)
landlabel(ax,'MOROTAI',310,305,9)
landlabel(ax,'DINAGAT',113,380)
landlabel(ax,'MINDORO',754,225)
landlabel(ax,'CULION',660,530)
ax.text(225,570,'HAWAIIAN APPROACHES',fontsize=12,weight='bold',color=BLUE,ha='center')
ax.text(765,440,'SAMOAN APPROACHES',fontsize=12,weight='bold',color=RED,ha='center')
ax.text(510,265,'CENTRAL\nANCHORAGES',fontsize=9,color=GOLD,ha='center',weight='bold')
finish(fig,'01_theatre.png',
       'Squares mark anchorages. Blue: Hawaiian-held at the save endpoint; red: Samoan-held. Gold: Anambas, captured by Samoa during Molokai’s campaign.\nCoastlines and port positions come from the save. Names describe this fictional theatre, not real-world Pacific geography.')


# 2. Strategic prelude. Numbered leaders locate events, never claim routes.
fig, ax = canvas('02  |  How the war reached Molokai',
                 'March 1942–June 1943 • the early campaign and the losses she inherited',
                 (270, 830, 75, 445),panel=True)
for name,off in [('Honolulu',(-8,-12)),('Enggano East',(-10,15)),
                 ('Morotai',(-8,14)),('Talaud',(-12,12)),
                 ('Mentawai',(8,-5)),('Cebu',(-10,-10))]: base(ax,name,offset=off)
base(ax,'Apia',offset=(-10,14),color=RED)
landlabel(ax,'ENGGANO',355,170)
landlabel(ax,'MINDORO',753,242)
for number,bid,badge in [(1,70,(650,205)), (2,89,(552,250)),
                          (3,173,(775,390)),(4,222,(640,260)),
                          (5,230,(380,365))]:
    b=BATTLES[bid]
    ax.scatter(b['x'],b['y'],s=36,c=RED,marker='x',linewidths=2,zorder=9)
    ax.annotate(str(number),(b['x'],b['y']),xytext=badge,textcoords='data',
                color='white',ha='center',va='center',weight='bold',zorder=10,
                bbox={'boxstyle':'circle,pad=.30','fc':INK,'ec':PAPER},
                arrowprops={'arrowstyle':'-','color':INK,'lw':1})
paneltext(fig,.80,'1  Opening advance','Chaldon Promontory, March 1942\nKamehameha sinks Fagaloa.')
paneltext(fig,.69,'2  Landing group destroyed','Jardine Bluff, May 1942\nMaui, Kauai and the original cruiser\nMolokai are lost to Palauli.')
paneltext(fig,.55,'3  A veteran cruiser lost','New Georgia Channel, late 1942\nLiliuokalani is sunk by\nSpirit of Palauli.')
paneltext(fig,.41,'4  The old flagship lost','Jardine Bluff, June 1943\nPride of Aiga sinks Kamehameha.')
paneltext(fig,.29,'5  Another battleship lost','Morotai approaches, June 1943\nFalealupo sinks Spirit of Kauai.')
finish(fig,'02_early_war.png',
       'Crosses are saved battle reference points; leaders connect those points to numbered labels, not ship movements.\nCalendar dates follow the documentary’s fictional two-year chronology. This map shows selected events, not every action in the war.')


# 3. Molokai's six independent actions. Close points use separated badges.
fig, ax = canvas('03  |  Molokai’s northern campaign',
                 'September 1943–January 1944 • six independent actions, seven credited sinkings',
                 (450, 700, 65, 270),panel=True)
for name,off in [('Enggano East',(6,-14)),('Anambas',(-12,-12)),
                 ('Talaud',(-12,-10)),('Mindoro North',(-10,14))]:
    base(ax,name,offset=off,color=GOLD if name=='Anambas' else RED if name=='Mindoro North' else BLUE)
landlabel(ax,'TALAUD\nISLAND',540,195,10)
landlabel(ax,'ENGGANO',463,175,10)
for number,bid,badge in [(1,248,(603,215)),(2,256,(644,210)),
                          (3,258,(663,174)),(4,264,(645,132)),
                          (5,275,(553,90)),(6,277,(514,101))]:
    b=BATTLES[bid]
    ax.scatter(b['x'],b['y'],s=35,c=RED,marker='x',linewidths=2,zorder=9)
    ax.annotate(str(number),(b['x'],b['y']),xytext=badge,textcoords='data',
                color='white',ha='center',va='center',weight='bold',zorder=10,
                bbox={'boxstyle':'circle,pad=.32','fc':INK,'ec':PAPER},
                arrowprops={'arrowstyle':'-','color':INK,'lw':1})
paneltext(fig,.81,'1  Vansittart · 8 Sep 1943','Pride of Safotu sunk.\nMolokai takes no recorded damage.')
paneltext(fig,.70,'2  Vansittart · 12 Oct 1943','Spirit of Palauli and Pride of Manono\nsunk in the same engagement.')
paneltext(fig,.59,'3  Northcote · 19 Oct 1943','Pride of Salamasina sunk.\nFurther damage to Molokai.')
paneltext(fig,.48,'4  Driftwood · 2 Nov 1943','Pride of Malietoa sunk, after Samoa\nhas already captured Anambas.')
paneltext(fig,.37,'5  Jarrow · 9 Jan 1944','Pride of Lalomanu sunk:\na transport still carrying troops.')
paneltext(fig,.26,'6  Jarrow · 12 Jan 1944','Leulumoega sunk. Molokai then\nreturns to Enggano East for repairs.')
finish(fig,'03_northern_campaign.png',
       'Numbered leaders locate recorded engagements; they do not trace a voyage. The save has no continuous historical track for Molokai.\nAll six actions list Molokai as the only Hawaiian participant. Dates are reconstructed; locations and sinking credits follow the save.')


# 4. Local geography and an exact sequence, without invented tactical positions.
fig, ax = canvas('04  |  Talaud: a victory at a terrible cost',
                 '26 February 1944 • the seventh engagement off Jardine Bluff',
                 (490, 665, 150, 290),panel=True)
for name,off in [('Talaud',(-14,-25))]: base(ax,name,offset=off)
landlabel(ax,'TALAUD ISLAND',536,189,12)
landlabel(ax,'MENTAWAI\nISLAND',507,281,9)
b=BATTLES[287]
ax.add_patch(Circle((b['x'],b['y']),5,fill=False,ec=RED,lw=2,zorder=7))
ax.scatter(b['x'],b['y'],s=90,marker='x',c=RED,linewidths=2,zorder=8)
ax.annotate('JARDINE BLUFF\nRecorded battle reference point',
            (b['x'],b['y']),xytext=(611,254),fontsize=10,weight='bold',
            arrowprops={'arrowstyle':'-','color':RED},path_effects=HALO,zorder=9)
ax.text(611,177,'Northern approaches\ntoward Anambas',fontsize=10,ha='center',path_effects=HALO)
ax.text(609,280,'Southern passage\ntoward Mentawai',fontsize=10,ha='center',path_effects=HALO)
paneltext(fig,.81,'03:57–08:50  Relief under fire',
          'Samoan bombardment begins.\nWaimea and the cruisers fight back.\nHanalei enters service and fights.')
paneltext(fig,.66,'09:09  Molokai enters the record',
          'Present in the battle area; no fire\nfrom her is explicitly logged yet.',BLUE)
paneltext(fig,.54,'09:16–09:55  The squadron breaks',
          '09:16  Spirit of Lanai lost\n09:24  Kaena sinks Palauli\n09:38  Spirit of Waimea lost\n09:43  Kahala lost\n09:50  Kaena lost\n09:55  Kaena’s final victim sinks',RED)
paneltext(fig,.31,'10:01–10:28  The final exchange',
          'Molokai engages Pride of Aiga.\nThe battle ends after disengagement.\nTalaud remains Hawaiian.',BLUE)
finish(fig,'04_talaud.png',
       'The ring highlights the reference point, not the full battle footprint. No historical ship positions or firing arcs are available in this save.\nTimes follow the recorded action sequence, rounded to minutes. The calendar date and explanation for Molokai’s delayed fire are dramatized.')

print('Created four campaign maps in',OUT)
