"""Reference text for the in-game wiki: what each ship class and facility does.

Numbers here are pulled from the live tables where possible, so the wiki cannot
drift away from the simulation.
"""
from simulation import SPECS, CATALOG, DAY, MOUNTS, gun_fraction, torpedoes_bear

CLASS_ORDER = ['BB', 'CA', 'CL', 'DD', 'AP', 'AK']

CLASS_NOTES = {
 'BB': ("Battleship",
        "The heaviest gun platform afloat and the only ship that can trade blows with another "
        "battleship. Its salvo outranges every other class, so it wins any engagement it can "
        "fight at arm's length, and it is the right tool for flattening a defended port.",
        ["Slow: it sets the speed of any task force it joins.",
         "No torpedoes, so a destroyer that closes inside a few miles is genuinely dangerous.",
         "Expensive in both credits and build time; losing one is a campaign-level setback.",
         "Screen it with destroyers and light cruisers rather than sailing it alone."]),
 'CA': ("Heavy cruiser",
        "The workhorse. Strong enough to lead a surface action, fast enough to keep up with a "
        "raiding force, and it carries torpedoes. If you only build one warship class, build this.",
        ["Good gun range and a useful torpedo battery.",
         "Durable enough to survive a bad opening exchange and withdraw.",
         "Ideal as the flagship of a hunting group or the escort of a landing force."]),
 'CL': ("Light cruiser",
        "An affordable escort and convoy raider. Fast, lightly armoured, and effective against "
        "destroyers and transports — but badly outmatched by anything heavier.",
        ["Cheap and quick to build, so it is the easiest way to add hulls in a hurry.",
         "Best used in numbers, or detached to hunt enemy supply traffic.",
         "Avoid pitting it against heavy cruisers and battleships."]),
 'DD': ("Destroyer",
        "The screen. Fast, fragile, and armed with the heaviest torpedo load in the fleet. A "
        "destroyer that gets inside torpedo range of a capital ship can kill it outright.",
        ["Fastest class afloat; use it to scout, screen and chase.",
         "Short gun range: it has to close to fight, which is how destroyers die.",
         "Torpedoes are fired automatically inside about seven miles when weapons are free.",
         "Set weapons to Torpedoes only if you want it to hold fire until it is in close."]),
 'AP': ("Marine transport",
        "Carries the landing force. Nothing else in the fleet can take a base, so the whole "
        "campaign ultimately runs through these ships.",
        ["Three berths, counted in regiments — one division — put on the beach; "
         "from there they fight on foot and can march inland.",
         "Loads troops waiting at any supplied friendly port, and makes good the "
         "losses of those already aboard. She cannot raise them: order them built "
         "and marched down to the water.",
         "Nearly defenceless. Never send one anywhere without an escort.",
         "Land marines on a base once the garrison and batteries have been worn down."]),
 'AK': ("Cargo transport",
        "Moves supplies between ports. Supplies are what repair ships, rebuild facilities and "
        "keep a forward base functioning.",
        ["Merchant hulls sail under charter and route themselves; you cannot give them orders.",
         "Sinking the enemy's costs him credits, damages the port he was bound for and leaves "
         "it short of stores — which is how a raiding campaign actually bites.",
         "Slow and weak — a raider's favourite target, so escort your own."]),
}

FACILITIES = [
 ('Port works',
  "Raises the harbour one level: jetty, small port, port, naval base, fleet base.",
  ["A harbour is rated by level, not by a percentage of repair.",
   "Level 1 and up can repair and resupply ships lying off it.",
   "Level 3 and up has a slipway and can lay down warships.",
   "Every level raises what a cargo from that harbour is worth when it is "
   "landed at your headquarters: 110 credits at level 1, up to 500 at level 5. "
   "A port you improve pays for itself through its own trade."]),
 ('Coastal battery',
  "Shore guns that engage enemy ships that come within about nine miles.",
  ["Fires automatically; needs no orders and no crew from your fleet.",
   "Can be shot flat. Naval gunfire wrecks emplacements faster than it kills "
   "infantry, so a few salvos from cruisers or a battleship will silence a battery.",
   "Once silenced it stays silenced until it is rebuilt, so suppress the guns "
   "before you put marines on the beach rather than during.",
   "Does not stop a landing by itself — it shoots ships, not troops — but it "
   "adds to the resistance the landing force has to grind through."]),
 ('Garrison',
  "Ground troops holding the island.",
  ["This is what an invader actually has to destroy to capture the base.",
   "A strong garrison can make a landing fail outright by exhausting the marines.",
   "Garrison and batteries together set how long a capture takes.",
   "Build this on any forward base you intend to keep."]),
 ('Supplies',
  "Tons of stores held at the base. These cannot be bought.",
  ["Supplies are consumed by repairing ships, rearming, and replenishing marines.",
   "A base with no supplies cannot repair your fleet, whatever its port condition.",
   "Every harbour you hold produces a little for itself — a city a good deal, a "
   "bare anchorage almost nothing — so a base never quite dies, but local "
   "production will not keep a fleet in repair.",
   "Everything beyond that arrives by sea. Merchant shipping sails between your "
   "harbours on its own; you cannot order it, only escort it.",
   "Which is why raiding the enemy's trade works, and why losing yours hurts."]),
]

ARCS_INTRO = [
 "A ship fights with the weapons that can actually point at the enemy. A turret forward cannot "
 "shoot through its own ship, so a battleship charging bow-on fights with barely half her main "
 "battery; turn her side-on and everything bears. Torpedo tubes sit amidships and train out to "
 "the beam only, so a ship has to show her side to use them at all.",
 "This is why heading matters. A ship that is simply engaging will work round to a broadside by "
 "herself, slowly for a battleship and quickly for a destroyer. A ship under orders to be "
 "somewhere holds her course and fights with whatever bears, so chasing an enemy down means "
 "firing with your forward guns only.",
 "But a broadside cuts both ways. A shell that crosses the hull square-on has the whole length "
 "of the ship to bite into and does half as much again; one that arrives down the bow or stern "
 "finds a narrow target and is as likely to glance away, for barely half damage. Torpedoes are "
 "fussier still: devastating on the beam, nearly harmless head-on.",
 "So the best heading is the sharpest angle that still has every gun bearing — about 30 degrees "
 "off the bow for most classes. Ships work round to it by themselves, and a badly damaged ship "
 "angles harder, giving up guns to present less hull.",
]

ANGLE_ROWS = [
 ('Square on the beam', 90, 1.35, 1.55),
 ('60 degrees off', 60, 1.24, 1.40),
 ('45 degrees off', 45, 1.12, 1.21),
 ('30 degrees, angled', 30, 0.95, 0.97),
 ('Bow or stern on', 0, 0.55, 0.40),
]


def arc_rows():
    """Per class: how much of the battery bears bow-on, on the beam, and astern."""
    rows = []
    for key in CLASS_ORDER:
        rows.append({
            'key': key, 'name': SPECS[key][0],
            'bow': gun_fraction(key, 0), 'quarter': gun_fraction(key, 45),
            'beam': gun_fraction(key, 90), 'stern': gun_fraction(key, 180),
            'guns': sum(1 for m in MOUNTS[key] if m['weapon'] == 'gun'),
            'tubes': sum(1 for m in MOUNTS[key] if m['weapon'] == 'torpedo'),
            'torpedo_beam': torpedoes_bear(key, 90),
        })
    return rows


STRATEGY = [
 ("Winning", "Capture the enemy headquarters. Everything else — sea control, raiding, "
             "taking neutral harbours — exists to get a loaded marine transport alongside it."),
 ("Formations", "Select a task force and open Formation. Screen is the compact default. Line "
                "ahead is a column where nobody masks anybody's guns. Line abreast sweeps a "
                "wide front. Convoy puts the transports inside a ring of warships. Vanguard "
                "pushes the light ships ahead to find trouble first; Rearguard holds them "
                "back to cover a withdrawal. You also choose one to three columns, whether "
                "the heavy ships lead, sit in the middle or bring up the rear, and which way "
                "the formation faces. The force re-forms as soon as you change it."),
 ("Patrolling", "Patrol region, then click any sea area, and the force works a circuit of "
                "stations inside that area's real boundary, engaging what it meets. Draw "
                "patrol is still there for a shape of your own."),
 ("Your log", "Records, Log keeps the commander's own account: what you intend before an "
              "operation and what you make of it afterwards. Entries are saved with the "
              "campaign and written into the chronicle beside what actually happened, so the "
              "history of the war can be told in your words as well as its own."),
 ("Heading", "Weapons only fire where they can point. Turn broadside to bring a whole battery "
             "and your torpedo tubes to bear; chase an enemy bow-on and you fight with half "
             "your guns and no torpedoes at all. But beam-on is not the best angle either: "
             "the whole broadside is already open at about thirty degrees off the bearing, "
             "and at thirty degrees you show the enemy half the ship you show him side-on, "
             "with the shells that do arrive far likelier to glance. See the Firing arcs page."),
 ("Fighting orders", "Three, and they mean three different things. ENGAGE is a gun action: "
                     "she holds ninety per cent of her own gun range and fights angled, "
                     "weaving across a two-mile band rather than circling beam-on. TORPEDO "
                     "ATTACK is the one that goes in close — she closes to torpedo water, "
                     "fires, and turns out to reload; a ship will not make a torpedo run "
                     "unless you order it. BOMBARD works a harbour over from gun range and "
                     "ceases fire on its own once the battery is out and the garrison "
                     "broken, which is when a landing will stick."),
 ("Names", "Every fleet names its ships from its own vocabulary, and each class draws on a "
           "different part of it. A name passes to a successor with a numeral once the first "
           "ship of that name is gone."),
 ("Rumours", "Coastwatchers, informants, fishing crews, patrols, reconnaissance flights, "
             "neutral skippers, prisoners and signals intelligence pass on what they hear, "
             "every day or two. A report almost always starts from something real, but the "
             "details arrive bent: the position drifts, the count is off, the harbour named "
             "is the wrong one in the right direction, and now and then the news is simply "
             "out of date. Judge them by the source. Reported positions are plotted on the "
             "chart as a dashed circle of uncertainty that fades over three days, and every "
             "report is kept under Records, Intelligence."),
 ("Time", "The campaign runs for months. Use the Transit and Strategic clock settings to cross "
          "open water, and the clock drops itself back to tactical pace the moment an "
          "engagement opens, so a surface action still plays out over hours."),
 ("Building", "Warships take from under a day to five days to build — a cargo hull in "
              "sixteen hours, a destroyer in a day and a bit, a battleship in five — and must "
              "be laid down at a base with a working port. The opponent's yards take 70% as "
              "long as yours. Plan replacements before you need them."),
 ("Repair", "Dockyard work also runs in days. A badly damaged capital ship is out of the war "
            "for a week or more, so withdrawing early is often better than fighting on."),
 ("Materials", "Warships are made of iron, copper, oil, rubber and coal, and none of "
               "it can be bought at any price. Each side opens with a "
               "modest stock of everything, one oil field of its own, and a home "
               "island that produces a trickle — weighted towards the iron and oil "
               "that go into everything, and enough on its own to replace a destroyer "
               "in a fortnight and never a battleship. Nobody is given iron: there are "
               "seven ranges in the sector and all seven have to be taken from "
               "somebody, the nearest about a week's steaming from either "
               "headquarters. Everything beyond the trickle "
               "comes out of ground you hold: a harbour that works a material sends a "
               "ship out from your headquarters, and the tonnage goes into the "
               "stockpile when she completes the passage. So a shortage of copper is a "
               "reason to go and take somebody's copper, and sinking the enemy's "
               "merchantmen starves his yards as surely as sinking his cruisers "
               "empties his line. The Build tab shows your stock and what each hull "
               "draws from it; a cancelled project returns its materials."),
 ("Trade", "Every settlement you hold — city, town or village — ships its produce "
           "home. A cargo leaves every day or two, sails for your headquarters, and "
           "pays out only when it is landed: 110 credits from a jetty, 500 from a "
           "fleet base. That is what ground is worth, and why improving a harbour "
           "pays for itself. It is also why the enemy's sea lanes are a target: a "
           "cargo you sink costs him the voyage and the charter both, and he can do "
           "the same to you. Click any harbour to see what it produces and what a "
           "cargo from it currently fetches."),
 ("Supply", "You do not run the convoys. The staff watches the stock at every harbour and "
            "charters merchant hulls to make up shortfalls, and ordinary trade runs between "
            "your ports besides. Every harbour also feeds itself a little from its own "
            "hinterland, so a base is never quite dead — but a city produces several times "
            "what a bare anchorage does, and nothing produced locally will keep a damaged "
            "fleet in repair. A base that runs dry cannot repair your ships at all. You "
            "cannot buy supplies; you can only protect the shipping that carries them, and "
            "sink the shipping that carries his."),
 ("Taking a harbour", "Silence the guns first. A coastal battery can be shot flat by naval "
                      "gunfire in a few salvos, and once it is out it stays out until "
                      "somebody rebuilds it. Order a task force to Bombard the harbour — an "
                      "unclaimed one as well as an enemy one — and let it work the battery "
                      "and the garrison down before the transports go in. Marines ashore "
                      "take days to grind out a capture, and if they leave the beach, the "
                      "defenders push the beachhead back and the progress is lost. Progress "
                      "belongs to whoever won it: if another nation lands on ground you were "
                      "taking, it starts again from nothing."),
 ("The going", "Every square mile of land has a price for a marching column. A made "
               "road is the fastest going there is at eight knots; open plains are "
               "half that, forest a quarter, jungle and mountain slower again, and a "
               "peak is a crawl that also costs you men for standing on it. Only one "
               "mile in twenty of this sector is open country, so a road is worth "
               "holding. Rivers cost eight times open going to cross except at a "
               "bridge. Troops cannot cross water at all: to reach another island "
               "they go aboard a transport."),
 ("The army", "Raise a division at any settlement you hold — including the inland "
              "towns, which have no harbour and can build nothing else. A division "
              "is three regiments; click it to see what is left of each by name. "
              "Casualties fall on the weakest regiment first, so a division loses "
              "battalions rather than wearing down evenly. You can split a division "
              "into its regiments and merge regiments of the same arm back into a "
              "division. A marine transport lifts two units and puts them on the "
              "beach; from there they march. To take a place, Besiege it: the "
              "garrison has to be broken before the settlement starts to change "
              "hands, and investing it costs the besieger men. An inland town can "
              "only ever be taken on foot."),
 ("The four arms", "Infantry are the line: three thousand men at four knots, and "
                   "cheap. Marines pay no penalty coming over a defended beach, "
                   "which is the only way an opposed landing is worth trying. "
                   "Armour marches at seven knots and fights by the ground — nearly "
                   "double value in plains and savanna, less than half in jungle, "
                   "marsh and mountain — and is hard to kill anywhere. Artillery "
                   "fires at eight miles, before anything is in contact, at men who "
                   "cannot reach back, and is nearly useless once something closes "
                   "on it, so it has to be screened. All four cost food, payable in "
                   "rice or wheat, and rubber; the guns and the tanks cost iron, and "
                   "the tanks oil as well."),
 ("Naval gunfire ashore", "A warship with a fighting order shells enemy "
                          "troops within range of her guns, once she has "
                          "nothing afloat to shoot at. It is how you support "
                          "a landing and how you break up a lodgement, and it "
                          "will not win the ground for you: the thinner a "
                          "division gets the harder the same shells are to "
                          "place, so one battleship takes most of a day to "
                          "break a fresh division and never finishes one at "
                          "all. Troops that have dug in take about half the "
                          "harm; troops caught on the march take more. Somebody "
                          "has to go ashore."),
 ("Carrying troops", "A marine transport has three berths, counted in "
                     "regiments: one division, or three odd regiments. Order "
                     "a formation to Embark and she marches to the harbour "
                     "the ship is lying off and goes aboard there, so troops "
                     "raised inland can still join a landing. A transport "
                     "alongside a supplied port of yours also takes on "
                     "whatever is waiting at the quay."),
 ("Fortifications", "Click out a line on the chart, corner by corner, and press "
                    "Enter to mark it. Marking builds nothing — order infantry or "
                    "marines to Fortify it and they march up and dig. A division "
                    "makes about a mile a day, two divisions two, so a long line is "
                    "a serious commitment. A finished enemy line is felt for the "
                    "last mile up to it: the ground is five times slower and the "
                    "wire costs men the whole time you are in it. Holding your own "
                    "finished line is worth more than any terrain in the sector. An "
                    "unfinished line is drawn dashed and stops nobody."),
 ("Field actions", "Regiments within about three miles of each other are fighting, "
                   "and it settles itself. Losses go with the number of men facing "
                   "you, so odds compound: two against one is decided in a couple of "
                   "hours and three against one in about one. Ground and flanking "
                   "change what you take, not what you deal — jungle and high ground "
                   "are worth roughly twice open country, a marsh is worth less than "
                   "nothing, a column caught marching loses most of the benefit, and "
                   "enemies on opposite sides cancel nearly all of it. A regiment "
                   "below a quarter strength breaks off and falls back rather than "
                   "being destroyed where she stands."),
 ("Sound", "The guns are heard from where you are standing, which is a long way off: "
           "a slow swell and a long roll rather than a bang, because distance takes the "
           "crack out of a heavy gun and the report comes back off the sea for seconds "
           "afterwards. How loud it is depends on how far the action is from the middle "
           "of your chart, and it pans to the side it happened on. You hear only what "
           "one of your own ships or aircraft can see. Guns and Music on the chart bar "
           "turn each off. Every sound in the game is generated, not recorded."),
 ("The fleet screen", "FLEET opens the whole navy on one page. Ships lists every task "
                      "force with its hulls, their health and their captains; drag a ship "
                      "onto another force's heading to transfer her, or onto the strip at "
                      "the bottom to raise a new task force. Move to... does the same by "
                      "button if you would rather not drag, and can also detach her. Both "
                      "lists have a scrollbar. Officers is the navy list, "
                      "filterable by the class a man suits, each scored out of 100 with the "
                      "reasons given — the rate he holds, ships sunk and damage done and "
                      "actions fought, sea time, days in that class, his aptitudes and his "
                      "temperament. A record counts for more than talent: a captain with "
                      "three sinkings and no particular gift outranks an untried man with "
                      "two aptitudes. Mention an officer in despatches and he outscores "
                      "them all; that mark is yours to give, for the handling that won an "
                      "action and left no trace in the figures, and he keeps it for good."),
 ("Officers", "Every ship has a commanding officer of a rank that suits her rate — a "
              "lieutenant commander in a destroyer, a captain in a battleship — and every "
              "task force may have a flag officer, who lives aboard its flagship and goes "
              "down with her. Sea time, ships sunk and actions fought earn promotion as far "
              "as captain, and no further: flag rank is yours to give. Nobody on your list "
              "becomes a commodore unless you make one, either from the record under "
              "Records, Officers or straight out of the Flag officer form on a task force, "
              "which promotes and appoints in one act. The enemy's staff promotes its own "
              "admirals as it pleases. You can also demote, reassign or dismiss anyone "
              "yourself. Officers are killed when their ships are hit and "
              "usually lost when their ships sink, though some are pulled out of the water "
              "and returned to the list. Click a ship, friendly or sighted enemy, to see who "
              "has her, which force she belongs to and whose flag flies over it."),
 ("The chart", "The sector is the same in every campaign. The islands, straits, capes and "
               "harbours do not move from one war to the next, so what you learn about the "
               "ground is worth keeping."),
]


def ship_rows():
    """One table row per class, read straight from the simulation tables."""
    rows = []
    for key in CLASS_ORDER:
        name, speed, hull, reach, salvo, torps, aa = SPECS[key]
        # The AK sails under charter and is not in the build catalogue: she
        # still belongs in the reference, priced at nothing you can pay.
        cost, minutes, _ = CATALOG.get(key, (0, 0, ''))
        rows.append({
            'key': key, 'name': name, 'speed': speed, 'hull': hull, 'range': reach,
            'salvo': salvo, 'torpedoes': torps, 'cost': cost,
            'days': minutes/DAY,
            'summary': CLASS_NOTES[key][1], 'points': CLASS_NOTES[key][2],
        })
    return rows


def facility_rows():
    """Buildable works carry their price; supplies are listed but cannot be bought."""
    rows = []
    for name, summary, points in FACILITIES:
        cost, minutes, _ = CATALOG.get(name, (0, 0, ''))
        rows.append({'name': name, 'cost': cost, 'days': minutes/DAY,
                     'summary': summary, 'points': points})
    return rows
