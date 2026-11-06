# Pacific Command — surface-fleet prototype 0.6

An offline Python/Pygame naval campaign in a fictional alternate-history island sector. Capture the enemy headquarters to win.

## Run

Double-click **Launch Pacific Command.bat**, or run `python main.py` from this folder. Python 3.10+ and Pygame 2.6+ are required; install dependencies with `python -m pip install -r requirements.txt` if needed.

Save and close an older running game before restarting. **Start a new campaign for the Inner Passages map.** The campaign starts paused; Space or Resume starts time. Starting a campaign does not overwrite your save until you press Save.

## Surface fleets

Available ships are destroyers, light cruisers, heavy cruisers, battleships, marine transports, and cargo transports. There are no aircraft, carriers, seaplane tenders, patrol boats, or scouting missions. Nearby ships and shore stations generate contact reports automatically.

- Destroyers: fast screens and close-range torpedo attacks; fragile.
- Light cruisers: fast, affordable escorts and convoy raiders.
- Heavy cruisers: stronger guns and hulls with useful torpedoes.
- Battleships: heavy surface gunfire and shore bombardment; slow and costly.
- Marine transports: carry landing forces; replenish marines at supplied friendly ports.
- Cargo transports: deliver supplies; require protection.

There is no fuel model — ships never need refuelling. Individual ships of the same class vary slightly in hull strength, engines, and gunnery; a ship's panel and service record describe her particular character.

## Firing arcs

Weapons only fire where they can point. Every class has its mounts laid out along the hull, each with its own arc, and only the mounts that can train on the target contribute to a salvo.

| Class | Mounts | Ahead | Beam | Astern |
|---|---|---|---|---|
| Battleship | 4 turrets, 2 forward 2 aft | 56% | 100% | 44% |
| Heavy cruiser | 3 turrets, 2 torpedo mounts | 58% | 100% | 42% |
| Light cruiser | 2 turrets, 2 wing guns, 2 torpedo mounts | 36% | 85% | 34% |
| Destroyer | 2 guns, 2 torpedo mounts | 50% | 100% | 50% |
| Transports | 1 stern gun | 0% | 100% | 100% |

Torpedo tubes sit amidships and train out to the beam only, so a ship must show her side to use them at all — a destroyer bow-on cannot launch.

## Armour and angling

A broadside cuts both ways. Damage depends on how square-on you lie to the shot:

| Your aspect to the shot | Guns | Torpedoes |
|---|---|---|
| Square on the beam | ×1.35 | ×1.55 |
| 60 degrees off | ×1.24 | ×1.40 |
| 45 degrees off | ×1.12 | ×1.21 |
| 30 degrees, angled | ×0.95 | ×0.97 |
| Bow or stern on | ×0.55 | ×0.40 |

So the best heading is the sharpest angle that still has every gun bearing — about **30 degrees off the bow** for most classes, which keeps the full battery firing while cutting incoming damage by a third. Ships work round to that angle themselves while engaging, and a badly damaged ship angles harder still, giving up guns to present less hull. A ship under a move order holds her course and takes what comes, so chasing an enemy down is doubly expensive.

**WIKI → Armour** has the table and the reasoning.

**WIKI → Firing arcs** has the full table and a diagram of each class's arcs. The turrets drawn on the chart are the same mounts the rules use.

## Trade and harbour levels

A harbour is **rated by level**, not by a percentage of repair: no harbour, jetty, small port, port, naval base, fleet base. Level 1 can repair and resupply; level 3 has a slipway and can lay down warships; a fleet base at level 5 has two slipways and builds two ships at once. Harbour works, batteries and runways queue on their own and do not stand in a warship's way. (The opponent's second home harbour is an exception to the level-3 rule — see **Starting position**.)

Every settlement of village size or larger ships its **produce** home — rubber, copper, oil, copra, spices, quinine and the rest, fixed with the map. A cargo leaves about twice a day, sails for your headquarters, and **pays only when it is landed**: 38 credits from a jetty up to 175 from a fleet base, or, where the produce is a strategic material, the tonnage itself into the stockpile. So ground is worth what your sea lanes can carry, improving a harbour pays for itself through its own trade, and commerce raiding is a way of beating the enemy that never touches his fleet. Your own merchants keep rather less of a cargo than his do — 72% of the credits and 82% of the tonnage the harbour card quotes — which is one of the weights on his side of the scale.

**Hulls are on a register, not conjured per voyage.** Every cargo at sea is holding one of a finite number of bottoms; one that lands goes back on the register, and one that is sunk comes off it until a yard makes her good, which takes days and costs 110 credits. How many bottoms your economy supports rises with the harbours you hold, so taking ground buys carrying capacity as well as cargoes. A harbour that has just had a cargo taken off it also rests before the next sails, so a raider on a lane is not fed a fresh hull within the hour. Lose shipping faster than the yards replace it and you simply carry less, whatever your harbours produce — and the supply runs that keep your forward bases repairing draw on the same register.

**Your treasury can be overdrawn.** A cargo sunk is charged whatever is in hand, down to 1,500 credits of debt, and nothing can be ordered until the debt is worked off. The opponent's never goes below nothing; he simply goes without.

Trade is meant to be worth protecting, not to be the whole treasury: at the old rates a handful of harbours out-earned the war budget and money stopped being a constraint at all. The yard, not the exchequer, is what you should be waiting on.

A warship is **steel and fuel oil**. A battleship takes 150 tons of iron and 140 of oil against 18 of copper; copper goes into her wiring, her driving bands and her condensers, which is real and necessary and nothing like the tonnage of the other two. Building used to be gated on copper, which made the one accessory metal the thing every campaign was fought over.

## Turning circles

A ship cannot pivot. Every class has a **turning radius** — 0.40 nm for a destroyer, 0.85 for a battleship — and her rate of turn is speed over that radius, so a destroyer comes round in about four and a half minutes and a battleship takes thirteen. A ship slowed by damage turns more slowly in absolute terms, which is a real cost of staying in a fight. Torpedo water has to be left several minutes in advance rather than sidestepped.

Navigation was re-tested against this: 1,780 voyages — every harbour to every other, corner-to-corner legs, and random short hops in cramped water, across all six classes — with no ship stranded and none aground.

## Time

The campaign runs for months of simulated time, dated from 1 March 1942, while a single engagement still resolves in hours. Warships take **a day to five days** to build — a cargo hull in under a day, a destroyer in 1.2 days, a heavy cruiser in 2.85, a battleship in 5 — dockyard repairs take days, and a contested landing takes days ashore. Those times are set by how long you are willing to sit there rather than by how long a yard took in 1942: a simulated day is roughly an hour of play, so a battleship is most of a session to wait for and still leaves time to use her. The relative times are the historical ones, and the opponent's 70% multiplier sits on top, so he builds a battleship in three and a half days and keeps the same edge at any scale. Harbour works, batteries and garrisons sit where they always did against a hull — a little under a heavy cruiser, and downwards. Gun cooldowns, torpedo runs, and detection are unchanged, so a surface action plays out over an afternoon.

Clock settings run from **Action** (1 simulated minute per real second) to **Strategic** (1,800). The clock drops itself back to tactical pace automatically whenever an engagement is open, so fast-forwarding across the theatre never fast-forwards a battle.

The capability cards give speed, hull strength, weapons, and useful roles. Enemy health is current when sighted and explicitly last-known when contact is lost.

## Inner Passages board

The 960 × 640 nautical-mile board has 42 islands and islets, around 36 harbours placed by survey on the major islands at strategic positions, large indented coastlines, bays, a long western island, and narrow central channels inspired by the supplied reference. Roughly 200 named capes, points, bluffs, bays, sounds, straits, channels, narrows, banks and shoals cover the whole board, and a battle is reported against the nearest of them — "Battle off Belmont Spit", "Battle in the Bali Passage". Labels appear as you zoom in.

**The chart is fixed.** Every campaign is fought over the same sector: the same islands, the same straits, the same harbours with the same names. Learning that a particular cape commands the only deep-water passage north is knowledge worth keeping from one war to the next, which a freshly generated map throws away each time.

Harbours are places rather than map furniture. A large island carries a **city** and a few **towns**; a middling one a town and a **village**; a small one a village or a bare **anchorage**; the smallest are uninhabited. What a place is sets what it can support — a city opens with roughly four times the port works, battery and garrison of an anchorage, and produces several times as much of its own supply. Each has a name of its own, fixed with the map.

## The land

The ground is not decoration. Everything below is derived, in order, from the coastlines, and all of it is deterministic from the map seed — so it is rebuilt on load rather than stored, and it is the same ground in every campaign.

**Height** rises away from the coast and along a spine of ranges down each island's long axis. **Rainfall** falls with height and rises near water, and because the weather comes from the west, ground in the lee of a ridge sits in its rain shadow. **Biomes** follow from the two together: mangrove on the wet flats, marsh behind it, jungle on the warm lowlands, forest where it is drier, plains and savanna in the rain shadow, highland and mountain above. A typical board comes out roughly 29% jungle, 22% forest, 15% highland, 13% mangrove, 7% mountain, the rest plains, marsh and savanna.

**Uplands** are chains, not fences and not blobs. Each core is a spine walked across the island, with summits scattered either side of it to a width that swells and narrows along its length, so a range is two peaks deep in one place and six in another, with the occasional shoulder running off it. The relief on the chart is real hill shading computed from the height field and lit from the north-west — no drawn mountain symbols — with the green giving way to rock as the ground rises.

**Rivers** start inland, find which way the nearest coast lies and run that way with a slow meander across the course. One on a small island, up to five on the largest. Every course stops at the water's edge; none runs on out to sea.

**Provinces** divide the land the way the sea areas divide the water: about 210 of them against the sea's 121.

A province is a district before it is a landscape, so **most of them are simply called something** — *Rokan*, *Pembuang*, *Niut* — and take a terrain word only where the ground is worth remarking on. Districts that touch are grouped and share a root, so *Upper Sumbing*, *Sumbing*, *Lower Sumbing* and *Sumbing Foothills* are one stretch of country with the *Sumbing River* running through it, and a root is used in one place on the map and nowhere else.

Every qualifier is **true of the ground it is on**. Upper really is the higher end of its group and Lower the end nearer the sea; a Delta has a river mouth in it; Foothills stand below a range they actually touch; a Range is mountains and a Marsh is wet. Rivers are named for the district their mouth comes out in.

Every boundary on the chart, land and sea, is smoothed **once for the whole map** rather than once per region. A border belongs to both sides of it, so the two neighbours draw exactly the same line and there is no sliver of nothing between them; junctions where three regions meet are pinned so they cannot drift apart. Land boundaries are then pulled onto dry ground and sea boundaries onto water, so neither kind stands off where it does not belong. Every acre of land is in a province and every patch of open water is in a sea area.

## Provinces, districts and people

Three things, kept distinct. A **province** is one piece of land. A **district** is all the provinces administered from one settlement, and it has a name of its own. That settlement is the district's **administrative centre**; its residents are counted *inside* the district total, never added to it.

**The archipelago holds 10 million people.** The census favors cultivated lowlands, established islands, coastal access, and the roads and rivers actually visible on the map, including hand-drawn routes. Rice and other farmed provinces support more people than otherwise similar uncultivated country. Roadless inland country is penalized; rural mountain, peak, swamp and upland densities are capped, so a large backwater cannot acquire hundreds of thousands of residents just through acreage.

**Administrative centres hold 22% of the population.** Their hinterlands support their population and employment, and their residents are included in the province where the centre stands as well as in the district total. The countryside's settlement description uses rural density, so the presence of a city does not imply that its entire mountain or swamp province is densely farmed. Cargo output remains measured against the sector's average, keeping shipments within convoy scale.

**Labels follow actual size and district importance.** A city has at least 50,000 residents, or 25,000 when it administers at least 250,000 people. A town has at least 2,500 residents, or 1,500 in a district of at least 30,000. A village has at least 300; smaller centres are anchorages. There is no quota forcing a populous centre to be called a village. Loading a campaign or editing the map refreshes the census and labels while retaining garrisons, supplies and place names; ports use the global gradient described below.

**Click any stretch of land** to pick out the province: it is outlined on the chart and the panel gives its people, its acreage, its highest ground and what it produces in tons a sailing, then a short piece on the country itself. Below a rule, separately, the **district** it belongs to — *Kadipaten Wengker, administered from Meulaboh, a city; 714,000 in the district, including 168,000 in the centre* — and whether that is yours, enemy-held or unclaimed.

**Districts are named, not labelled.** A district is never called after its administrative centre, because a place and the country it is run from are two different things. The archipelago has been administered by three successive hands and the names show it: one island keeps the old Malay sultanate's divisions (*Negeri Sekampung*, *Mukim Kutai*, *Daerah Paser*), another the Iberian provincial forms (*Lanao Comarca*, *Alcaldía de Tausug*), another a Dutch residency (*Afdeeling Melawi*, *Subi Onderafdeeling*), another an inland principality (*Kadipaten Wengker*, *Cirebon Wetan*), another the older native terms (*Itawis Luak*, *the Isneg Marches*). An island keeps one tradition throughout, so its districts read as divisions of a single country and a report names the sector before it names anything else; the roots come from a pool shared with nothing else on the map, so no district is ever confused with a province, a town or an island.

The writing is assembled from what is true of the ground and says what that means to somebody crossing it, not merely what it looks like — *the tracks are cut by hand and close over in a season*, *you can see a column coming for an hour before it arrives*, *two passes cross it and both close after rain*. A phrase is never used again within two districts of where it has already appeared, so no two places you can see at once read alike; the same phrase twenty districts away is one nobody will ever notice twice. Every district has at least two things to say for itself, and the notes are movement intelligence as much as flavour, so they will still be earning their keep when there are troops to move over them.

**Every province answers to a settlement** — the nearest one *on its own island*, always. Country does not belong to a town across a strait. The one exception is an island nobody lives on: an empty islet is a dependency of whoever is nearest within reach, and it goes over whole rather than in pieces. Click a base and the country it holds is outlined on the chart, whether or not the province overlay is on, and the Bases panel lists every province with whatever lies in it. Nothing is fought over on land yet; this is the ground that will be.

Which island a cell belongs to is settled by walking the land, not by measuring to the nearest island centre. The coastlines are drawn as overlapping blobs, so one physical island is often several of them, and a cell on a long arm can easily be nearer the middle of the island across the water.

**Roads** are a coast road round each island, touching every port on the way, plus a saddle route over the middle where there is interior worth reaching. The coast road sits a few miles back from the beach rather than on the waterline, keeps off the mountains, and is smoothed into curves with the lattice angles taken out. Where a road meets a watercourse there is a **bridge** — not sought out or avoided, simply where the two happen to cross.

**Settlements** are coastal harbours plus inland towns, sited on flat, watered, workable ground. No two are within 34 nautical miles of each other.

How many an island carries is set by **the ground it actually has**, not by the circle drawn round it. An island's radius is the distance to its furthest headland, so a long thin one or a crescent measures several times the land it really holds — Belitung's circle is 97,000 square miles against 11,000 of ground. Sized off that, sprawling islands filled with harbours while compact ones of the same acreage stayed almost empty, and every islet of two hundred square miles was guaranteed a port of its own: a third of the sector's harbours sat on peripheral rocks and the chart read as a necklace of anchors round empty country.

Now an island needs about 1,200 square miles of ground before anyone lives on it at all, and below that only an islet that is the only land for seventy miles in any direction earns an outpost. Islands with nobody on them are simply uninhabited; their country is administered as a dependency of the nearest settlement, so nothing has to be invented to make the rest of the game work. Each side opens holding four harbours on its own island. Hamlets are drawn on the chart but are not settlements; they are there so an island reads as inhabited country.

**The interior is allotted before the coast is filled.** A big island carries two or three inland centres, a middling one a single market town, a small one none — otherwise the harbours take every slot and the inland towns never appear.

**Inland towns** have no water to them: no harbour, no yard, no coastal battery, and no landing from the sea. They cannot be bombarded, supplied, repaired at or taken by marines, and the computer never sails against one. They stand on the chart as a house rather than an anchor. They do nothing yet — they are the ground an army will march on in a later update.

**Resources sit in the ground, not on the harbour.** Deposits are spread across the map, four to eight of each kind, each lying in the province whose country suits it — oil under coastal plain and rainforest, iron in the ranges and the forested hills, copper high up, coffee and cinchona in the cool, paddy on the flat, sago in the swamp, pearl on the shore.

The materials a yard cannot do without have a **floor on the number of separate harbours that can ship them**, filled out of the commercial fields once the ordinary dealing is done, and placed well away from either side's home island: **iron out of seven harbours, oil out of six, rubber five, coal and copper four**. Dealing the whole list purely by rarity counted a field of hemp against a field of iron, and iron is in every hull's bill and in the largest quantity of anything — 460 tons of the 1,017 in one of each hull, half again what oil is — so it is the material with the most places to get it rather than the fewest. Iron ranges sit in forested hill country as well as the high ground, which is where the ore this sector actually shipped came from.

**Each side is given one oil field on its own island** — Manggar for you, Gane for your opponent — at a harbour that is not the headquarters, so it still has to be shipped home down a lane a raider can sit on. **Neither side is given iron.** Both home islands are jungle and marsh throughout, and iron is the thing both sides have to take from somebody: the nearest neutral range is 188 nm from your headquarters and 281 nm from his.

A field is worked by whoever holds the ground it is in, so **what a settlement ships out is exactly what lies in the provinces it holds** — never something from a port that merely happens to be nearer. Taking the place takes all of it, and the Bases panel shows the whole list before you go. Every harbour gets a field before any gets a second, so none is left with nothing worth taking; a wider hinterland supports a busier port, up to four different things and never the same thing twice. Inland towns hold country like anywhere else, but nothing is worked there yet — there is no way to move it and no army to take it with. Click any deposit token on the chart and it tells you what it is and which port exports it.

**A settlement is as big as its population and district role.** Size labels use resident counts and the population served by the centre, as described above. Harbour levels compare coastal centres globally, weighting centre population and district export tonnage equally. The combined score is scaled from level 1 at the bottom to level 5 at the top, with levels 2–4 between them. City labels and headquarters status do not impose floors. Inland centres remain level 0. Saved campaigns migrate to this gradient and retain identifiable purchased port improvements. A city can therefore have a modest port, and a smaller place a busy one; markers and label visibility follow settlement size.

Strategic materials — iron, oil, rubber, copper, coal — go into the stockpile the yards draw on. **Rice and wheat** are stockpiled the same way, against the troops that will need feeding. Everything else is mercantile and comes back as credits. **Land regions** outlines the provinces; **Sea areas** outlines the waters. They are separate toggles, so you can have one without the other.

None of this costs frame rate: the terrain, rivers, roads and bridges are baked once into the pre-rendered chart, so a frame costs five to eight milliseconds at any zoom, and the whole board builds in about five seconds and is then shared for the rest of the session.

## Drawing your own map

The generator lays down a workable map. **Map editor** is for when you want your own.

Pick **River**, **Road** or **Hamlet**, then left-click along the chart to lay points and right-click (or Enter) to finish the line. Hamlets go down with one click and name themselves. Middle-drag pans while the editor is open, since left-click is now the pen.

The moment you draw on an island, **that island is yours**: everything the generator put on it disappears and only your work is drawn there. Other islands are untouched, so you can redraw one coastline tonight and leave the rest. **Blank island** clears the island under the pointer without drawing anything, so you can start from nothing; **Restore island** hands it back to the generator, your drawings and all. **Erase** rubs out whatever you click nearest; **Undo** takes back the last thing of the current kind.

Bridges, river crossings and road-going are worked out from your lines exactly as from generated ones, so drawn features behave the same everywhere else in the game.

Your work is kept in **map_ink.json** beside the game, keyed to the map seed. The map never changes between campaigns, so a map drawn once stays drawn; ink from a different seed is ignored rather than laid over the wrong coastline. The ground itself — coastlines, hills, biomes, provinces, harbours, deposits — is still computed and is not editable. Only what is drawn on top of it is yours.

## Sea areas

**The water is named for the land it touches.** Once the islands are known, each stretch of water is offered the name of whatever it actually borders: the Natuna Sea washes Natuna, the Belitung Shelf lies off Belitung, and a strait or a headland takes the district on its shore. Not all of it — a sector in which every name echoes an island is as wrong as one where none does — so roughly a third keep independent names, and those are drawn from pools that contain no island names at all. There is no Java Sea four hundred miles from Java.

**Sea areas** turns on the sea-area view: the whole sea divided into its named bodies of water, each tinted and outlined, so you can see exactly where one ends and the next begins — where the Banda Sea gives way to the Sibutu Strait.

The division is worked out from the named geography. Every patch of open sea is awarded to the nearest named water, weighted by what sort of water it is: a sea reaches across open ocean, a channel or passage claims the gap it runs through, a bay or cove barely leaves its own indentation. Seas are seated in the middle of the open water near them rather than on a lattice, so the boundaries follow the islands instead of forming a grid. A typical board comes out with around 110 areas, from twenty-thousand-square-mile seas down to single coves.

These are the same areas **Patrol region** works on, and the same names battles are reported against. These are fictional geography palettes, not real historical borders.

The same land polygons control drawing and navigation. Ships route around land; gunfire and torpedoes cannot travel through islands. Geography labels can be toggled, and smaller labels appear as you zoom.

Every harbour is sited by a survey of the board: each stands on land, on workable ground, preferring river deltas and sheltered bays and favouring positions that command a strait. Ships berth at the anchorage just offshore. Rivers are real map data — the chart draws the same courses the survey used.

Forty selectable nation themes have per-class naming schemes: battleships take the realm's great names, heavy cruisers cities, light cruisers rivers, destroyers virtues and weapons, transports heights, and cargo ships merchant names. Each nation has several hundred names available, and a name is only reused with a numeral once the pool is spent.

## Starting position

You hold **Belitung Island** in the west; your opponent holds **Negros** in the east. These two are always the home islands. Each has **four harbours** rated 3 / 2 / 2 / 1, and each side owns all four of its own and nothing else. The level-3 one is the headquarters: it is where cargoes arrive rather than where they sail from, and it is the only harbour either side can lay a warship down at on day one.

Each side raises **three fleets of nine**, each with a marine transport in it, and each sailing under a rear admiral berthed in its flagship. First and Second lie at the headquarters; Third holds the second harbour.

| | Yours | His |
|---|---|---|
| First Fleet | BB, 3 CA, CL, 3 DD, AP | BB, 2 CA, 2 CL, 4 DD, AP |
| Second Fleet | BB, CA, 3 CL, 3 DD, AP | BB, CA, 3 CL, 3 DD, AP |
| Third Fleet | CA, 3 CL, 4 DD, AP | CA, 3 CL, 4 DD, AP |

**No cargo ship sails with a fighting formation**, and none can be built. The class still exists — every cargo at sea is one — but they are chartered civilian hulls that sail themselves. A fleet cargo ship had exactly one order, Supply, which no button in the game issued; her 300 tons never reloaded once spent; and at 14 knots she held the whole force to 14 where a battleship makes 24. Your fleets now steam at 16, limited by the marine transport.

The opponent also starts with **two reserve fleets** at his headquarters: twelve additional warships (one battleship, three heavy cruisers, four light cruisers and four destroyers), which you have no counterpart for. That brings him to **37 warships against your 24** — 3,327 hull points and 270 salvo against 2,115 and 181, so he opens with about half again your fleet. This applies to new campaigns; loading a save never grants extra ships. The heavy ships are the point of the reserve — a reserve of destroyers only would feed the one thing a battle line handles best.

All remaining harbours across the board start unclaimed. Everything between the two home islands is there to be taken.

Both sides start with 1,200 credits. The exchequer pays you about 100 credits a simulated day; the opponent draws at least 136 and pays 88% of construction prices. Neither figure is an income worth planning around — see [ECONOMY.md](ECONOMY.md): the war is paid for by shipping.

**The opponent builds faster, and in more places.** His yards take 70% of the time yours do, his fleet base lays down two ships at once where a lesser harbour lays down one, harbour works and batteries queue separately from ships rather than blocking them, and his second home harbour serves as an auxiliary yard from level 2 instead of waiting for a slipway at level 3. None of that is given to you.

**The opponent rebuilds.** When his fighting strength falls well below yours his war budget rises, up to about two and a half times normal, and his yards lay down heavier ships and more of them; once he is level again the extra stops. Destroying his fleet still buys you roughly three weeks of uncontested sea control, which is long enough to take ground with — but the war does not end there, and large fleet actions keep happening.

On the setup screen you choose **both** combatants: pick your own nation, switch the tab to Opponent and pick theirs, or leave it on **Random opponent** to be surprised. A nation already taken by one side is greyed out for the other.

## Commands and task forces

- Click and drag to pan. Zoom buttons, +/- keys, and the mouse wheel zoom, now down to individual-ship scale. Box select or Shift-drag selects multiple ships.
- Ships moored together overlap on the chart. **Click the same spot again to step down through the pile** — the toast says which ship you have and how many are stacked there. Hovering rings the ship under the cursor and names it, and names are only drawn for selected and hovered ships so a crowded anchorage stays readable.
- Moving several ships closes them up into a screen around the destination — heavies in the centre, transports behind, escorts outside — instead of preserving whatever spacing they had. A ship added to a task force joins where the force is going and the whole group re-forms around it.
- At strategic scale, click a task-force marker. Zoom in or choose **Individual units** for ship-level control. Locate centers the selection.
- Select a task force and choose **Add / remove ships**. Explicit Add and Remove buttons show membership and the previous group. Transfers do not require detaching first.
- Alternatively select ships, click **Assign to task force**, and choose a destination or create a new force.
- **Membership is persistent through ordinary orders, Hold, movement, and repair.** A manual ship order cancels its group's automatic patrol and delegation so the order is respected, but retains the roster. Use Remove or Detach to make ships independent.
- **Delete force** deletes only the organization. Its surviving ships become independent and keep their current orders; it does not sink or sell ships.
- Move then click the chart, or right-click, gives movement orders. Choose guns, torpedoes, all weapons, or hold fire.
- **Three fighting orders, which mean three different things.**
  - **Engage** is a gun action. She steams to **90% of her own gun range** and fights there, **angled about thirty degrees off the bearing** rather than flat beam-on, weaving across a two-mile band to hold the range without circling. Thirty degrees is where the whole broadside comes open on every class in the game, and it halves what the enemy has to aim at, so the shells that do arrive are more likely to glance. Beam-on brings no more guns to bear and presents twice the ship.
  - **Torpedo attack** is the order that goes in close: she closes to torpedo water, fires, and turns out to reload rather than loitering. **She will not do this unless told to.** A light ship ordered to Engage used to start a torpedo run on her own and charge to five miles for it, which is why Engage felt like a way to lose cruisers.
  - **Bombard** works a harbour over from gun range — not from its anchorage — and **ceases fire by herself** once the battery is out and the garrison is broken, which is the point at which a landing will stick.
- **Formation** opens the full layout for a task force. Shapes are **Screen** (compact, all-round), **Line ahead** (a column, nobody masking anybody's guns), **Line abreast** (widest search front), **Convoy** (transports inside a ring of warships), **Vanguard** (light ships pushed ahead) and **Rearguard** (light ships covering a withdrawal). You also set one to three columns, whether the heavy ships lead, sit amidships or bring up the rear, and the bearing the formation faces — Auto follows the course, or pick a compass point. The force re-forms immediately.
- **Patrol region** then a click on any sea area sets the force working a circuit of stations inside that area's real boundary, engaging whatever it meets. **Draw patrol** still takes a hand-drawn polygon of three or more water corners; Enter or Finish patrol commits it.
- Repair at port sends ships to a supplied friendly port. Land marines captures bases after an abstract landing battle.
- **Selecting a task force lists every ship in it** — class, name, health and commanding officer, the flagship marked — and a row is a click. **Set flagship** nominates the ship the flag flies in; **Flag officer…** appoints or relieves the admiral commanding the force. The roster shows as many ships as fit above those controls and pages through the rest, so the orders stay on the desk whatever the size of the force or the window.
- Space pauses, H holds, Escape cancels, F1 opens help, F5 saves, and F9 loads paused. Clock buttons run Action, Close, Cruise, Transit, and Strategic.

## Taking a harbour

A coastal battery can be **shot flat**. Naval gunfire wrecks emplacements faster than it kills infantry, so a task force ordered to **Bombard** a harbour will silence its guns in a handful of salvos, and once silenced they stay silenced until somebody rebuilds them. She stands off at gun range to do it and stops when the place is beaten, so a bombardment no longer needs watching. This works against unclaimed harbours as well as enemy ones. Suppress the battery first, then land; putting marines ashore under live guns is how a landing force gets destroyed.

Marines ashore grind out a capture over days. **The beachhead is not permanent.** If the landing force leaves — withdraws, is sunk, or is ordered elsewhere — the defenders are given an hour's grace and then push it back into the sea, and the progress is lost. Progress also belongs to whoever won it: if the other side lands on ground you were taking, it starts again from zero rather than inheriting your work.

## Opponent, supply and trade

The opponent launches multiple capture operations toward different bases, prioritizes undefended territory, purchases transports and surface escorts, replenishes exhausted marine forces, and withdraws from locally overwhelming opposition. It **organises its ships into proper task forces** — named for the seas they work, for their place in the line (Northern Force, Centre Force) or by staff numbers that are not consecutive (Task Force 17, Task Group 38.2) — and does not send ships to sea alone. A marine transport is never sailed unescorted: it gets an escort of its own or it joins a fighting force.

**You do not run the convoys.** The staff watches the stock at every harbour and charters merchant hulls to make up shortfalls, and ordinary trade runs between your ports besides — several merchant ships are at sea at any time. Supplies cannot be bought at any price.

Every harbour also produces a little for itself, scaled by what sort of place it is and the condition of its port: a city keeps a working stock without help, a bare anchorage barely ticks over. So a base is never quite dead when the sea lane is cut, but local production will not keep a damaged fleet in repair, and a base that runs dry cannot repair your ships at all. That is the planning problem; it is not meant to be crippling.

Arrival delivers the hull's cargo. Sinking a convoy costs its owner **180 credits**, reduces its intended destination's **port condition by 6 points** and **coastal battery condition by 4 points**, once per convoy, and leaves that harbour short of stores. Convoys whose destination changes ownership are recalled without a sinking penalty. They cannot be commanded or recruited into task forces — only escorted, or hunted.

## Officers

Every warship has a commanding officer of a rank that suits her rate: a lieutenant commander in a destroyer, a commander in a light cruiser or transport, a captain in a heavy cruiser or battleship. Every task force may have a **flag officer** — commodore, rear admiral, vice admiral or admiral — who lives aboard its flagship.

Names are drawn per nation. Each of the forty nations maps to one of thirty-three naming traditions with its own given names and surnames, and **every nation has a bank of at least 500 surnames** (865 for the largest) — 22,000 across the game. Nine in ten officers are men.

**A name is taken out of the pool when it is issued and never comes back**, so no two officers anywhere ever share a surname, in your navy or the enemy's. The handwritten stock is drawn first and only exhausted after several hundred officers; behind it sits a reserve composed the way each tradition actually forms names — English place elements (Ash + worth), Japanese compounds (Yama + moto), Thai and Sinhala Sanskrit compounds, Polynesian prefixed forms (Ka + hale), Malay and Sulu title-names (Daeng + root), Vietnamese lineage branches (Nguyen + Huu), Okinawan place-surnames. If a navy somehow outlives all of it, the list begins again with a numeral.

Hawaii's list reflects the modern islands rather than the nineteenth-century court alone: Hawaiian families alongside the Japanese, Chinese, Portuguese, Filipino, Korean and Samoan names that came with the plantations — Kealoha and Nakamura and Medeiros and Cabanilla on the same page.

**Ships are named for their class.** Each of the forty navies divides its names into battleship, heavy cruiser, light cruiser, destroyer, transport and cargo banks, so *Washington* and *Missouri* are battleships, *Astoria* and *Baltimore* heavy cruisers, *Helena* and *Atlanta* light cruisers, and *Fletcher* and *Johnston* destroyers. Japan's line takes the provinces and mountains and her destroyers the weather; the Dutch give their destroyers admirals' names; where a navy's names are places and nothing more, the realm and its rulers go to the capital ships, the great provinces to the cruisers, and the rivers and small towns to the destroyers. A class that outlives its own bank falls back on the rest of the nation's names rather than running out, and a name passes to a successor with a numeral.

- Sea time, ships sunk by their commands and actions fought earn **promotion**, reviewed every other day. Rank is capped by the ship held, so a man rises by being given better ships.
- **A flag officer is credited with every action his force fights**, whether or not the enemy came within range of the flagship herself, and with every ship his force sinks — his record reads "sunk by ships under his flag" where a captain's reads "sunk by his commands".
- From **Records → Officers** — the navy list, filterable by flag rank, at sea, unemployed or casualties — you can open anyone's record and **promote, demote, reassign or dismiss** him yourself. Any officer can be moved, not only flag officers: a captain's name in the task-force roster is itself a link to his record.
- **Reassigning is an exchange.** Move a captain to a ship somebody else has and the two swap commands, so no ship is left without a captain and nobody is beached for being in the way. Move an officer who has no ship and the man he replaces goes back on the list instead.
- **FLEET** opens the fleet screen: the whole navy on one page instead of a force at a time. **Ships** lists every task force — including one that has lost everything, so you can put it back together — with a sprite, health and captain for each hull, and a detail pane giving her statistics, her captain's fit for the class, and what she has done. **Drag a ship onto another force's heading to transfer her**, onto the green strip at the bottom to raise a new task force, or use **New task force**. A plain click only selects. If you would rather not drag, **Move to…** on any ship lists every force with what is in it, marks the one she is in now, and moves her on a click — or detaches her, or raises a force around her. Both lists carry a **scrollbar** you can drag or click to page.
- **Officers** is the same page for the navy list, filterable by the class a man is best suited to, every officer scored out of 100 with the reasons written out. **Change captain** on a ship ranks the whole list for that hull and appoints in one click, exchanging commands if the man you pick already has a ship.
- **The score is spread across six things**, because any one alone gets a navy wrong: the rate the class is commanded by (18), ships sunk and damage done and actions fought (30), sea time (10), days spent in that very class (14), the aptitudes that reach that hull (12), and how his command style suits the job (12). **A record is an aptitude** — a captain with three sinkings and no particular talent outranks an untried man with two traits, which is the whole reason the record carries the most weight. Damage counts on its own, so a captain who fights a cruiser to a standstill and loses the kill to somebody else's last salvo is not recorded as having done nothing; about four hundred tons of damage is worth one sinking.
- **Mention an officer in despatches** and he gains more than any aptitude can give him. It is the one judgement in the game that is not arithmetic, for the handling that won an action and left no trace in the figures, and it is **kept for good** — through promotion, reassignment and the loss of his ship, the way a decoration is.
- An officer's record holds every command he has held (each a link to that ship's service record), every action he fought **with what the ship he had sank in it**, and a dated history of his promotions, wounds and fate. A ship's own service record does the same — the name of an action tells you nothing you did not know, so each one now carries what she did in it. **A seagoing flag command counts as a command**, named for the force and linked to whichever ship the flag was flying in at the time; shifting the flag follows the entry rather than opening a second one, and hauling it down closes it.
- Nine in ten officers are men, and **the one in ten is written about as a woman** — pronouns in the record, the dossier and every signal come from the officer named, not from a default.
- **They are killed.** A hit may kill the men on the bridge, with the chance tracking the weight of the blow against the size of the ship; torpedoes are worse than shellfire. About a third of those caught are wounded and landed instead. When a ship sinks roughly four in five of her officers go with her; the rest are pulled out of the water and returned to the list.
- Clicking any ship, friendly or sighted enemy, shows who commands her, which task force she belongs to and who flies his flag over it.

## Construction, records, and saves

Build offers Ships and Facilities. Ship construction requires port condition of at least 40%. Facilities are port works, coastal batteries and garrison; supplies are not for sale. Each base has a six-project queue. Canceling refunds the project; capture cancels former-owner projects with half refunds.

**WIKI** opens the in-game field manual: a table of every ship class with speed, hull, range, salvo, torpedoes, cost, and build time, followed by what each class is for and how it dies; what each facility actually does; and how the campaign and its clock work.

Clicking a ship opens its panel, and **Service record** shows where she was built, her individual character, how far she has steamed, how many salvos she has fired and hits taken, every ship she has sunk, and every engagement she has fought — each one a link to that battle's report. A battle report lists every ship engaged with its class and fate; clicking any of them opens that ship's service record.

**What interrupts you.** The chart raises a card and stops the clock only for your own war: your ships in action against an enemy warship, a landing you are making or suffering, a harbour you gain or lose, and a warship sighted that you have not been told about in the last twelve hours. The opponent storming a neutral harbour across the sector, a battery being shot flat, a tramp steamer on the horizon, the same shadowed cruiser re-appearing all afternoon — those go in the log and nowhere else. A bombardment of a shore that cannot answer is not recorded as a battle at all, and an assault that goes quiet for a few hours and flares up again stays one battle rather than becoming "engagement 7".

Records → Losses tracks ship types, names, dates, and causes. Records → Game log stores campaign events. **Records → Battles** archives every committed engagement. Sightings alone do not start battles. Take command zooms into the same ongoing world; it does not start a separate simulation. Quiet engagements close after 25 simulated minutes. Completed reports freeze their results and survive saving and loading.

## Rumours

Every day or two a report comes in from somewhere in the sector, as a despatch card on the chart. Sources include coastwatchers, village informants, fishing crews, your own patrolling ships, long-range reconnaissance flights, neutral merchant skippers, prisoners under interrogation, harbour gossip and signals intelligence. Each has its own reliability and its own idea of what it is able to tell you — a fishing crew can report hulls on the horizon, a prisoner can only repeat what he was told about his orders.

**A rumour almost always starts from something real**, and then arrives bent:

- the plotted position drifts, by a few miles from a good source and fifty from a poor one;
- the ship count is miscounted, more wildly the worse the source;
- the harbour named as the objective is often a neighbouring one rather than the true target;
- about one report in ten is accurate but days out of date — the force really was there, and has since moved on.

Reports are graded **Reliable**, **Fair** or **Doubtful** from the source's standing, and that grade is honest even when the contents are not. Nothing a rumour tells you grants vision or a contact; it is a hint you may act on or ignore.

Plotted positions appear on the chart as a dashed circle of uncertainty which fades over three days. **Records → Intelligence** keeps every report with its age, and **Show on chart** jumps to the reported position. The chronicle records each rumour alongside what was actually true at the time, so a campaign history can say which whispers were worth believing.

## The chronicle

The game records a structured history of the whole war for later retelling, by you or by an AI. **Records → Export chronicle** writes a single JSON file containing:

- a dossier for every ship: class, side, where and when she was commissioned, her individual character, distance steamed, time under way, salvos fired, hits landed and taken, damage dealt and absorbed, every ship she sank, every engagement she fought, and how she was lost;
- an aggregated record of every gunnery and torpedo exchange — attacker, victim, weapon, shots, hits, total damage, the range it opened at, and when it started and stopped;
- sampled position tracks for every ship, so routes can be reconstructed;
- the geometry of each engagement, snapshotted while it ran: every participant's bearing, range, course, and health relative to the centre of the action;
- every battle with its full timeline, participants, losses and objectives;
- a typed event stream — commissionings, orders, first contacts, sinkings, captures, construction, convoys;
- the board's named geography and the state of every base.

Storage is bounded deliberately: positions are sampled rather than continuous and only kept when a ship has moved, and gunnery is aggregated per attacker/victim/weapon rather than per shell. A months-long campaign exports a few megabytes. The chronicle is also kept inside the save, so a mid-campaign save can be exported and written up without finishing the war.

Version 5 saves include the chronicle, the board, formations, battle archive, civilian convoy state and schedules, queues, and random state. Older saves retain their map and records: carriers convert to battleships, seaplane tenders to light cruisers, and patrol boats to destroyers while retaining ship IDs. Aircraft and squadrons are removed; queued discontinued items are refunded. Historical records are retained. The on-disk save is not changed until you explicitly Save.

## The opponent

Three clocks, because the questions are asked at three speeds.

**Every four hours a staff reads the war** — its own strength, what it has seen of the enemy's, where its trade is exposed and where his is — and decides what it is *trying to do*. Those intents are **campaigns** and they last weeks: **Seize** a named harbour, **Raid** commerce in a sea area, **Hunt** his main body, **Escort** our own shipping, or **Rebuild** when beaten badly enough that feeding squadrons in would only lose them. Forces are told off to campaigns by fitness, and a campaign is reviewed on a slow clock rather than reconsidered every cycle.

**It plans few things and commits to them.** At most three campaigns run at once; a landing is proposed only when there is a force fit to carry it out *that minute*, and an objective given up is left alone for three days before it may be proposed again. Without those three rules the staff would open an operation, find nobody to give it, abandon it at the next conference and open it again — which it did, against the same island, thirteen times in three days, while taking no ground at all.

**Campaigns have a term, and priority can take ships back.** Priority decided who got the task forces but not who kept them, so a sweep opened on the second day held three of them for the rest of the war — never finding the enemy's main body, never ending, while the landing that outranked it sat at its moorings for want of anybody to carry it out. A sweep now gives the ships back after five fruitless days, and a short-handed operation may **requisition** a force from a lower-priority campaign that has not yet sailed. One under way is left alone: breaking up an operation in progress is how both of them fail, and a donor is never stripped of its last force.

**It goes in heavy or it does not go.** A landing or a fleet action wants three task forces told off to it, not one; a force short of its allocation waits at its moorings and assembles instead of sailing anyway. The assumption behind it is that a human handles a force of his own size better than a staff does, so an even fight is one the staff should not be picking. The margin governs what it brings, not whether it will fight: once it is there, it fights.

**The first conference is not on the opening tick.** A navy does not have its war plan drafted and a squadron at sea in the first five minutes, and a raid proposed before anything has been sighted searches the middle of the sector rather than steering straight for the enemy's headquarters.

**Raiding squadrons are detached for the purpose**, not waited for. Every task force has a transport in it somewhere, so a brain that looked for an existing transport-free force would never raid at all. The best raider available is taken — up to three hulls, never stripping a force below a fighting minimum — but **never a capital ship**: a battleship on the trade routes is a battleship out of the line. A raider that takes a prize goes home with it, because a sinking tells you exactly where she is and she expects to be hunted.

**Every five minutes each campaign moves its forces on**, and an enemy in sight settles matters for now: the force fights under a **battle plan** held long enough to carry out. *Line of battle* lies across his track so the whole broadside bears. *Torpedo strike* sends the light ships in on the bow while the heavies stand off. *Pincer* splits onto diverging bearings so he cannot angle against both. *Reserve and counterattack* holds a division back until he has committed. *Fighting withdrawal* sends the cripples first with the strongest ship covering. There is proper screening, a scout pushed ahead of the main body, and a staged assault: silence the battery, hold the transport out of range, then land.

**Gunnery picks its targets** rather than shooting at whatever is nearest. Every enemy in reach is scored on what sinking her is worth, how nearly sunk she is already, whether she is shooting at us, and how many of our own guns are on her — so a force concentrates, finishes what it cripples, and a raider goes for the merchantmen instead of the escort.

### The opponent's army

The staff above runs the fleet. A second one, on the same two clocks, runs the ground war — and it exists because the first one, left alone, fought a naval war and lost a land one. Measured over twenty days before it was written: the opponent ordered twelve divisions in all, lost every transport it had by the seventh day, abandoned three landing operations, and then took no ground whatever for the last thirteen days while ten divisions stood holding country nobody was attacking.

**It buys an army, and the yards have to let it.** The two draw on one treasury and the yards are quicker off the mark — asked every four hours, buying the first hull they can afford — so the land staff, which will not order a division it cannot pay for, never ordered one and the opponent's treasury sat under two hundred credits for an entire war. A share of the purse is now set aside per division it is short, and the yards may not touch it. Lift is exempt: a transport is the army's ship in all but which list it is bought from.

**It builds mixed arms** — roughly five parts infantry to two of marines, two of guns and one and a half of armour — and raises whatever it is shortest of *relative to that shape*, not in absolute numbers. Marines come from harbours; everything else can come from the inland towns, which exist for it. What it wants grows with the ground it holds, the field army it means to put in the line, and **the shipping it owns**, because an army smaller than its own transports is an army that has decided not to attack.

**It concentrates before it attacks.** A division measures the odds *where it would be fighting* — within fourteen miles of the objective — and goes forward only at four to three or better. Below that it falls back on the nearest settlement of its own and waits for the rest, which is the whole difference between an army and a queue of divisions arriving one at a time.

**It uses the arms for what they are.** Guns post themselves six miles behind the fighting on the bearing the army came from, so when the line gives way they are behind it. Armour is held out of jungle, marsh and mountain, where it is worth less than the infantry it displaced, and is not used as a garrison. Marines are kept for the transports. Spare infantry dig: the staff marks a line in front of anything worth holding — facing the enemy if he is ashore, and otherwise facing the sea he will come from, because a line takes a week and an invasion gives a day's notice.

**Landings are sized to the objective.** It asks how many regiments a place wants — two at the floor, more for the garrison, the guns, and above all for any enemy army standing on it — and will not sail until the transports hold that many or there is nobody left to load. One regiment is never a landing. An objective it could not lift the men for is not chosen at all.

**And a landing has a second wave.** An emptied transport goes back to the harbour where troops are waiting, loads, and returns, while the regiments she put ashore are still fighting for the island she left. Her escorts stay and shell what is in front of them.

**Surplus divisions stage at the water.** An army that stands where it was raised is three days' march from every ship it owns, so whatever is not garrisoning something walks down to the harbour and waits there — which is how the transports are full when a landing is proposed.

**Orders are sticky.** A division already holding a place, or marching to it, keeps it. Re-dealing the garrisons by distance every five minutes had two divisions swapping towns for the rest of the war, each marching past the other: twenty-seven thousand marching orders in a single campaign, and nothing actually held.

## The land war

The sector used to be fought over entirely at sea. Ground changed hands only where a transport could park off a beach, and the **nine landlocked inland towns could never be taken by anybody**. The land was drawn beautifully and meant nothing.

**Every square mile of it now has a price.** One number per cell — the biome, the slope out of it, whether there is a road down it and whether there is a river across it — baked once and read by the pathfinder:

| Going | Speed | | Going | Speed |
|---|---|---|---|---|
| **Road** | **8.0 kn** | | Jungle | 1.5 kn |
| Plains | 3.5 kn | | Marsh | 1.2 kn |
| Savanna | 3.2 kn | | Mangrove | 1.0 kn |
| Forest | 2.0 kn | | Mountain | 0.8 kn |
| Highland | 1.4 kn | | **Peak** | **0.5 kn** |

Only **4.6% of this land is plains** — it is 34% jungle and 19% forest — so off-road is slow almost everywhere, and that is what makes a road worth having. A column marches at eight knots on one and about a fifth of that through the interior.

**Rivers are an obstacle except at a bridge**: eight times the cost of open going, and the watercourse is three cells wide, so fording one unbridged costs about twenty-four cost-miles. A road crossing a river has a bridge; a road running along a bank is still a road.

**The tall mountains take men.** A regiment standing on a peak loses strength steadily — the only terrain that hurts you for being on it rather than merely slowing you down.

**The roads are a network.** The generator lays a ring road round each coast and a saddle or two inland and leaves them disjoint; they are rasterised a cell wide so the ones that touch join up, and anything still separate is welded with a surveyed link road. Every island's roads are now one system you can march down end to end.

### The army

**The unit is the division; the division is its regiments.** A division is one counter on the board carrying a named roster inside it — three regiments at establishment. Its strength is not a stored number but the sum of the roster, so the roster is the unit rather than a decoration on it. Click a division and you see what is left of each regiment by name.

**Casualties fall on the weakest regiment first**, not evenly across the division. A division does not get uniformly tired; it loses battalions. A regiment reduced to nothing is struck off the list, so the roster reads as a history: *2nd Regiment 640/1000, 3rd Regiment destroyed.*

**Split and merge.** A division splits into its regiments, each becoming a unit in its own right, and regiments of the same arm standing together recombine into a division. Merging is single-arm by design — speed, cover and fighting value stay unambiguous.

**Four arms**, raised at any settlement you hold, including the inland towns which have no harbour and no slipway and were otherwise good for nothing. Each has its own build lane, so troops never queue behind a battleship.

| Arm | Men | Pace | Credits | Time | Food | Rubber | Iron | Oil |
|---|---|---|---|---|---|---|---|---|
| Infantry | 3 × 1000 | 4.0 kn | 150 | 1 day | 30 | 6 | — | — |
| Marines | 3 × 900 | 4.2 kn | 210 | 1.4 days | 32 | 10 | — | — |
| Artillery | 3 × 600 | 3.2 kn | 260 | 1.6 days | 24 | 12 | 30 | — |
| Armour | 3 × 700 | 7.0 kn | 340 | 2.1 days | 26 | 18 | 45 | 30 |

**Food is a one-off bill, payable in rice *or* wheat** — whichever grain you hold more of, falling back to the other. Raising men costs you a harvest once; it is not an ongoing drain. This is what finally gives **wheat** something to be for; until now it went into nothing at all.

**Marines pay no landing toll.** The `resistance × 7.0` term that wrecks an infantry division coming over a defended beach does not apply to them, which is the whole of what marines are for and what makes an opposed landing worth attempting.

**Armour is fast and wants open country.** Seven knots on the march, and a fighting value read off the ground under it — nearly double in plains and savanna, less than half in jungle, marsh, mangrove and mountain. Terrain is the only thing in the game that touches what a unit *deals* rather than what it takes, and armour is the reason it exists. It is also hard to kill: 1.8× the toughness of infantry, so tanks in the wrong country are blunted rather than destroyed.

**Artillery outranges contact.** Guns fire at eight miles, before anything is in contact, at enemies that cannot reach back — and they are feeble at close quarters, less than half value once something closes on them, so they must be screened. Unscreened guns are a gift.

**Transports carry divisions, not a number.** The `AP`'s old abstract `marines = 180` is gone. She has **three berths, counted in regiments** — one division, or three odd regiments, or a division's remnant and a regiment to fill the gap — puts them on the beach, and her part in the operation ends there. The troops then fight on their own feet, which is also what lets them walk inland afterwards to somewhere no ship could ever reach. She comes out of the yard with two regiments aboard and a berth to spare.

**Men have to be marched down to the ship.** Order a division to **Embark** and she walks to the harbour the transport is lying off and goes aboard when the gangway is close enough, so a division three days inland can still join a landing. A transport lying at her own anchorage loads over the quay, however far off the town the roadstead is. What she no longer does is *invent* troops: she used to manufacture a fresh division out of nothing every time she touched a supplied port, which made the whole army free and the build queue pointless.

**Taking a place is a siege.** The garrison has to be broken before the settlement begins to change hands at all, and investing it costs the besieger men. Both routes to capture — a landing from the sea and a column marching in by road — go through one piece of code, so the aircraft written off, the chronicle entry, the battle record and the campaign-ending check for a captured headquarters cannot drift apart.

**Orders:** March to any ground on the same island, Besiege a settlement, Fortify a marked line, Embark onto a transport lying within reach, Halt. Troops cannot cross water; the only way to another island is in a hull.

### Field actions

Opposing regiments within about three miles are fighting, and the fight settles itself. **Losses go with the number of men in front of you**, not with the difference between the two sides, so an unequal action runs away from the weaker side instead of grinding to a draw — two regiments against one finish it in two hours and keep three-quarters of their strength; three against one take an hour and keep five-sixths. Two even regiments on even ground wreck each other and both give way.

**Terrain and flanking work on what a regiment takes, never on what she deals.** Holding a jungle ridge does not improve your fire; it worsens theirs.

| Ground | Cover | | Ground | Cover |
|---|---|---|---|---|
| Peak | 2.1 | | Savanna | 1.05 |
| Mountain | 2.0 | | Plains | 1.00 |
| Jungle | 1.7 | | **Marsh** | **0.85** |
| Highland | 1.6 | | Forest | 1.5 |

Cover divides the losses you take, so a regiment in jungle dies at a little over half the rate of one in the open — worth about as much as fighting at two to one. **This is deliberately not the same table as the going.** The two usually agree, because broken country is slow to cross and good to hold, but a marsh is miserable to walk through *and* useless to defend: there is nothing to get behind and nowhere to move to. Measured: a regiment in jungle broke one in marsh in under three hours and was still at three-quarters strength.

**Being taken in the flank costs you the ground you are standing on.** Enemies on one bearing are a front; enemies ninety degrees apart are turning you; enemies on opposite sides have you surrounded, which cancels nearly all the cover you hold. **A column caught on the march** keeps only 70% of it — being in position matters.

**A beaten regiment gives way rather than dying where it stands.** Below 28% strength she breaks off and falls back on the nearest place of her own, which is what makes a field action something one side wins instead of a mutual massacre. Broken regiments show a red ring on the chart.

### Naval gunfire ashore

**A warship with a fighting order shells enemy troops within reach of her guns** — after she has seen to anything afloat, which always comes first. It is how a landing is supported and how a lodgement is broken up.

**It is terrible and it is not decisive.** The toll falls away with the share of the division still standing, raised to a power greater than one: the first thousand men are caught in the open and the last three hundred are in holes, dispersed over miles of country, and the same weight of shell finds fewer and fewer of them. Measured: one battleship standing off a beach takes about **seven hours** to break a fresh division and send it inland, and she never destroys it — three days of continuous shelling leaves men standing. Three battleships take a third as long, because weight of shell adds rather than compounding. A destroyer cannot do the job at all.

The same cover that governs a field action governs this, so **digging in roughly doubles how long it takes**, jungle and high ground help, and a column caught on the march pays for being on the march. Shooting from the top of a ship's range is worth about half what shooting from close in is. Ammunition is the other limit: a ship who spends all day bombarding has to go alongside for more.

### Fortifications

**You draw the line yourself.** Click out its corners on the chart the way you draw a patrol box, press Enter, and the line goes on the map at zero progress. Marking a line builds nothing: a line nobody digs is a line on a map.

**Only infantry and marines dig.** Order them to Fortify and they march to the line and work on it. Progress goes with the men at work and against the length of it, so **a division makes about a mile a day** and two divisions make two. A ten-mile line is the better part of a fortnight's work for one division — a real commitment, not something you scribble while retreating.

**A line is not a wall, it is a price.** A finished hostile line is felt for the last mile up to it: the ground is five times slower and the crossing costs men continuously while you are in the wire. Measured on open going, a fresh division crossing one came through having lost better than a tenth of its strength and taking most of an extra day about it; in worse country it is worse. And the defender standing on his own finished line fights with **2.2× cover** — worth more than any terrain in the game, and roughly the same as being outnumbered two to one in your favour.

An incomplete line is drawn dashed and is no obstacle to anybody; a finished one is drawn solid. Lines are per-campaign state and are saved with the campaign, unlike the editor's map ink, which belongs to the map and is shared by every game played on it.

## Sound

**Every sample is synthesised with numpy at startup.** Nothing is loaded from disk, nothing is downloaded, and the game stays a folder of source with no asset licensing attached to it.

**The guns are heard from a long way off**, because that is where you are. Air absorbs high frequencies first, so a heavy gun a few miles away has no crack left in it at all: what arrives is a slow swell and then a long roll as the same report comes back off the sea and the cloud base. Each report is filtered noise with a **0.4-second attack**, a **train of seven delayed and progressively duller echoes**, and a spectral centroid around **70 Hz** — thunder rather than a gunshot. Five variants, so a fleet action does not sound like one sound repeating. An action near the middle of your chart gets a sharper, shorter version.

There is a floor as well as a ceiling on how low it goes: filtered down to nothing but the bottom octave a gun stops sounding like a gun, and because almost no speaker reproduces twenty hertz, overdoing the bass makes the report *quieter* rather than deeper.

**Loudness falls with distance from the middle of the chart you are looking at**, and pans to the side it happened on, so zooming out over the whole sector turns a battle at the far end into a mutter on the horizon. You only hear what one of your own ships or aircraft can see. At most three reports sound at once — a broadside of thirty is a wall of noise, and three overlapping already reads as a battle.

**The music** is a slow four-voice pad on a low D minor, lowpassed and mixed well down, on a 44-second loop faded into itself at both ends. It is meant to be ignored.

**Guns** and **Music** on the chart bar switch each off independently. With no audio device at all the whole thing degrades to silence rather than refusing to start.

## Officers: aptitudes and command style

An officer may have **traits**, which move numbers, and a **command style**, which moves decisions. Most have none or one of each; three traits is uncommon.

**Twenty traits**, each a small relative modifier to one named statistic — Destroyer Specialist gives destroyers 4% more speed, Accurate Gunner takes a 40% chance of a hit to 41.2% (not 43%), Hull Preservation lightens incoming gunfire by 3%. A captain's reach his own ship; a flag officer's reach every eligible ship in his force. The same trait never stacks, different traits combine, and the total improvement to any one statistic is capped at **10%**. Everything is computed from the base figure at the point of use, so no bonus can be applied twice, survive the officer leaving, or be baked into a save — and an officer stepping aboard never heals a ship or changes her hull.

**Twenty command styles** are expressed as composable preferences rather than branches, so an officer who is both Bold and Preserving fights early *and* sends his cripples home instead of being two contradictory people. Given the same squadron and the same enemy: a Close-action commander goes in with torpedoes at 6 nm, a Stand-off man forms line and holds 11, a Counterattacking one keeps a division back and fights at 15. As the odds lengthen, Preserving and Raiding break off at three to two while Bold is still attacking at two to one. Screen-breaking shoots the escorts first, Capital-hunting goes for the heavy ships, Objective-focused ignores what is not the mission. Nobody is allowed to be suicidal and no style abandons the job it was given.

Both are shown in full on friendly **and** enemy officer panels, with the exact figure and its scope. Styles are descriptive only for forces under your direct orders: they never override a player order.

## Scope and verification

This remains a gameplay prototype. There is no water depth model, weather, armor penetration model, submarines, or mine warfare.

Navigation works on two resolutions: coastlines are rasterised to a one-mile grid at load time, which is what line of sight, gunfire and sailing are checked against, while route planning runs A* over a four-mile grid and smooths the result back down to one mile. Ships have no collision avoidance with each other, but they will edge around a shoreline rather than stall against it. Ground combat, economic penalties, construction, and damage are abstractions. Naming pools include invented combinations. Long campaigns still need balancing and playtesting.

**For testing and analysis there is a flight recorder** — see [TELEMETRY.md](TELEMETRY.md). Armed with `world.start_recording('action.jsonl')`, it writes down every salvo (including the hit chance *and the roll*), every torpedo from tube to outcome, every point of hull lost and what took it, and optionally the position and state of every ship on a quarter-minute interval and the scores behind every target and helm decision. It streams JSON Lines, so half a file is still readable, and `python -m telemetry <file> --guns --losses` reads one back without writing any code.

The one thing it must never do is disturb what it watches, so a test runs the same seed twice — once observed, once not — and compares the two worlds down to the state of the random number generator. The default channels cost no measurable time and 0.2 MB a simulated day; everything on costs about 1.5× and 66 MB a day.

Run checks with `python -m unittest discover -s tests -v`. Tests cover surface-only production, navigation, persistent membership, deletion, AI campaigns and force allocation, convoy outcomes and persistence, legacy migration, battle archives, interface controls, the officer corps, officer traits and command styles — the relative arithmetic, the no-stack rule, the 10% cap, scope by class and by command, and removal on relief or death — the hand-drawn map overlay, and the generated geography — boundaries that stay out of the wrong element and are shared between neighbours, settlement spacing and density, what each place holds and ships, and the rules inland towns live by.


Raiding sorties return for refit after two merchant kills, or one kill after six hours at sea; unsuccessful sorties rotate home after 36 hours. Damage, ammunition and torpedo shortages can end a sortie earlier. The force stays unavailable for a new campaign until it reaches a friendly base and recovers hull, engine, ammunition and torpedoes. Prize selection considers cargo quantity and visible escorts, excluding battery-covered targets before ranking them. Automated transit and raiding routes avoid active hostile battery zones; deliberate bombardment remains possible.
