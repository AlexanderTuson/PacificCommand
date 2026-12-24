# Pacific Command — 1942 capital ship visual design and handling guide

**Status:** Expanded design baseline for Blender blockouts, 24 December 2026. Builds on the approved 136 capital ships and 96 classes. The numerical secondary battery, gun ranges, hull dimensions and maneuvering values are new conceptual design estimates, not validated weapon/ship engineering calculations or an implemented game balance patch. Use the individual [specifications CSV](BATTLESHIP_CLASSES_1942.csv) and [class blueprint JSON](BATTLESHIP_VISUAL_BLUEPRINTS_1942.json). The JSON contains one entry per class with shared hull geometry and a sister-ship list containing individually defined appearance variations and stable hull IDs. All 136 ships are covered. No aircraft, launch catapults or submarine models.

## Modeling conventions

- Blender units: metric, 1 Blender unit = 1 metre. Model waterline at Z=0. Draft extends below water, freeboard above. Bow at longitudinal fraction 0, stern at 1. For model-space conversion use X=(x-0.5)*length overall; Y=y*beam/2, with negative Y port and positive Y starboard, before any chosen Blender orientation. Z is local weather-deck height plus visual mounting level (0=weather deck; 1=raised/superfiring level; -1=casemate opening below deck). Hull freeboard tapers toward bow/stern as specified.
- Hull geometry: use dimensions, bow and stern profile, longitudinal sheer and freeboard. Bridge, director and funnel shapes have explicit profile, anchor and approximate block size. Hull dimensions and block sizes are silhouette starting values, not hydrodynamic hull lines or fitted engineering plans.
- Each main mount has a model anchor, caliber, barrel count and visual block dimensions. Secondary mounts have per-side anchors, caliber and single/twin type; close-defense mounts have placement anchors. Clearance is a modeling task: anchor positions are illustrative, not guaranteed collision-free; adjust small positions and terrace heights while retaining the specified architecture and count. Aft and forward bridge blocks and funnel placement distinguish crowded and experimental hulls. Do not silently replace quirky geometries with conventional arrangements. No cross-deck blast restriction.
- Main turrets: F forward, A aft, M centerline amidships, E echelon (cross-deck permitted), W wing. M/E/W are simplified game arcs, not historical firing restrictions. Port and starboard secondary mounts are mirrored visual layouts; while targeting either beam only mounts bearing on that side engage. Use sector/range fields rather than modeling individual muzzle blasts. All main turrets of a class share a max firing range but have different arcs. Effective range is an initial balancing threshold, not a separate hard limit.
- Detail hierarchy: hull and main batteries first; bridge/stack/mast silhouette next; secondary guns/terraces; cranes/boats, ventilators, deck rails and lights last. Simple hull colors and deck variations are cosmetic (not new official fleet liveries or pennant numbers). Each sister has an individual visual distinction; keep the class's hull, weapon mounts and performance identical. No accidental implication of a specific historical refit. Model turret and rudder objects separately for animation; real internal machinery or weapon construction details are outside scope.
- Close-defense battery serves only surface targets (small vessels and torpedo craft) in a world without aircraft. No gun labeled AA. No functional torpedo armament is assigned to BBs by this expansion; torpedo protection is the previous 1–5 rating. Fire-control and optical/electronic housings are visual systems, optional early electronic provision only, not a claim about a given ship's confirmed equipment.

## Game handling/range

Ranges are nautical miles rather than historical ballistic tables. Max range defines ability to engage; effective range is the initial game sweet spot (hit effectiveness tuning remains unimplemented). Secondary guns should have their own hit model, per-side firing arcs and targets, separate from main guns. Close guns cover only short surface range. Caliber, total guns, arc geometry, armor and quality remain separate from max range. The existing prototype uses a constant-radius turning convention (speed over radius); the class value replaces the uniform 0.85 nm BB radius eventually. Full-circle time at listed maximum speed is estimated as 60 × 2π × radius / knots. Damage-related speed reduction also reduces absolute turn rate under this simplified rule. Turning radius is not diameter; no real naval maneuver trial is asserted. Faster light designs trade fuel/endurance or machinery expense for speed; exact CU cost and range need simulation calibration. Existing game code is not altered.

## Revised fast cruiser-hunting designs

| Class | Ships | Old knots | New knots | Role |
|---|---|---:|---:|---|
| Patria | Patria | 28.5 | 31 | Fast independent cruiser hunter |
| Araksar | Araksar | 30 | 32 | Fast independent cruiser hunter |
| Ilawen | Ilawen | 29 | 31.5 | Fast independent cruiser hunter |
| Panen | Panen, Sulanjana | 28 | 30.5 | Mobile regional deterrent |
| Unbowed | Unbowed | 28 | 30 | Mobile regional deterrent |
| Kamurua | Kamurua, Covenant | 29 | 32 | Fast independent cruiser hunter |
| Independence | Independence | 28 | 31.5 | Fast independent cruiser hunter |
| Kaio | Kaio | 29 | 31 | Fast independent cruiser hunter |
| Liberation | Liberation, Vigilant | 28 | 30.5 | Mobile regional deterrent |

Kalivard, Khan and Seven Standards retain their slower, heavily armed regional roles instead of making every small design a fast ship. Light battleships are not simply inferior full battleships; their maneuverability, speed and affordability may be valuable. Retain displacement, armament and armor of these already approved ships; machinery performance in the fiction accounts for the revised speeds, with cost/endurance balance pending.

## Blueprint schema

Top level: units, coordinate conventions, classes. Each class has class ID, realm, class name, hull dimensions, profile, handling, main battery, secondary battery, close defense, superstructure, sister-ships. Mount IDs are class-local, hull IDs match existing CSV. Each main mount contains normalized x/y, level, guns, caliber, sector, range and visual block size in meters (not weapon engineering measurements). Secondary and close-defense placements are conceptual. The CSV duplicates the summary specs per hull for convenient sorting, filtering and downstream game integration.

## Quick reference for modelers

| Realm | Class | L × B × draft m | Speed kn | Turn radius nm | Main max nm | Secondaries (mounts × guns × caliber) | Secondary max nm | Funnel count | Silhouette |
|---|---|---|---:|---:|---:|---|---:|---:|---|
| Suravena | The Nine Seals | 193 × 29.7 × 8.5 | 23 | 0.69 | 16.5 | 12 × 1 × 152 mm (casemate-single) | 7 | 2 | low stepped bridge; paired tall narrow stacks; long casemate gallery |
| Suravena | Kesarine | 230 × 33.1 × 9.2 | 27 | 0.79 | 19.1 | 8 × 2 × 127 mm (enclosed-twin) | 6.9 | 1 | broad enclosed tower; one massive oval funnel; twin aft galleries |
| Naviraya | Farrokhzad | 213 × 30.6 × 8.6 | 26.5 | 0.73 | 18.2 | 6 × 2 × 127 mm (enclosed-twin) | 6.9 | 2 | low square bridge and two unequal funnels; continuous enclosed boat deck |
| Mazheran | Meziran | 197 × 29.9 × 8.5 | 24 | 0.7 | 15.9 | 14 × 1 × 152 mm (casemate-single) | 7 | 2 | tall tripod foremast, two thin funnels, open wing galleries |
| Mazheran | Erzamara | 211 × 31.9 × 8.9 | 25 | 0.75 | 17.5 | 6 × 2 × 140 mm (enclosed-twin) | 6.4 | 2 | massive forward armored tower, paired broad stacks and heavy aft director |
| Mazheran | Nahravan | 231 × 32.9 × 9.1 | 28 | 0.81 | 19.2 | 8 × 2 × 152 mm (enclosed-twin) | 8.1 | 2 | tapered compact tower, swept paired funnels and low aft deckhouse |
| Farvik | Hrafnar | 169 × 25.8 × 7.6 | 21 | 0.61 | 13.4 | 10 × 1 × 152 mm (casemate-single) | 7 | 2 | open tripod bridge, thin tall twin stacks, long low center battery |
| Farvik | Sundamar | 226 × 32.9 × 9.1 | 26 | 0.78 | 19.4 | 8 × 2 × 127 mm (enclosed-twin) | 6.9 | 1 | tall enclosed angular bridge, one broad funnel, raised sheer forward |
| Zhaoren | The August Prince | 208 × 33.5 × 8.8 | 23 | 0.73 | 14.5 | 14 × 1 × 152 mm (casemate-single) | 7 | 2 | two compact open control islands between the wing batteries, tall narrow stacks |
| Zhaoren | Qingluo | 204 × 30.8 × 8.7 | 25 | 0.72 | 16.6 | 10 × 1 × 140 mm (shielded-single) | 6.4 | 2 | tall tiered bridge and compact pair of funnels |
| Zhaoren | Shanlu | 217 × 32.3 × 9 | 26.5 | 0.76 | 17.6 | 6 × 2 × 140 mm (enclosed-twin) | 6.4 | 2 | symmetrical box bridge, broad split stack, matching forward and aft directors |
| Zhaoren | Mandate | 234 × 33.1 × 9.2 | 29 | 0.81 | 18.4 | 8 × 2 × 140 mm (enclosed-twin) | 7.5 | 2 | narrow tapered tower with projecting platforms, raked two-stack profile |
| Zhaoren | Beiyang | 240 × 32.7 × 9.3 | 30 | 0.84 | 18.9 | 8 × 2 × 140 mm (enclosed-twin) | 7.5 | 1 | compact stepped modern tower; broad trunked funnel; wide enclosed forecastle |
| Ner | Elefthera | 189 × 28.7 × 8.3 | 24 | 0.67 | 16 | 12 × 1 × 152 mm (casemate-single) | 7 | 2 | slender tripod with open bridge wings; two narrow upright funnels |
| Ner | Patria | 191 × 25.4 × 7.8 | 31 | 0.58 | 16.8 | 4 × 2 × 120 mm (enclosed-twin) | 5.5 | 2 | low cruiser-like bridge, two swept stacks, broad aft working deck |
| Ner | Thalassa | 213 × 30.4 × 8.6 | 27 | 0.72 | 18.7 | 6 × 2 × 127 mm (enclosed-twin) | 6.9 | 1 | square forward bridge with rounded wings; single oval stack |
| Veyland | Northwind | 177 × 29.5 × 8 | 22 | 0.63 | 13.7 | 10 × 1 × 152 mm (casemate-single) | 7 | 2 | low diamond-battery islands, twin thin stacks, tall open director mast |
| Veyland | Solvara | 227 × 31.9 × 8.9 | 29 | 0.78 | 18.4 | 6 × 2 × 127 mm (enclosed-twin) | 6.9 | 2 | enclosed cold-weather bridge with angular wings; twin broad stacks |
| Omarvik | Havkonung | 172 × 29 × 7.9 | 21 | 0.62 | 13.5 | 10 × 1 × 152 mm (casemate-single) | 7 | 2 | low echelon battery island, two narrow stacks, high forecastle |
| Omarvik | Vikenhaven | 222 × 32.3 × 9 | 25.5 | 0.77 | 18.8 | 6 × 2 × 127 mm (enclosed-twin) | 6.9 | 1 | broad armored bridge, tall single stack and covered side galleries |
| Nurakai | Gurundai | 193 × 29 × 8.3 | 25 | 0.68 | 15.2 | 12 × 1 × 152 mm (casemate-single) | 7 | 3 | stepped early bridge, three slender chimneys, tall open aft mast |
| Nurakai | Kalluvik | 208 × 30.8 × 8.7 | 25 | 0.73 | 16.9 | 10 × 1 × 140 mm (shielded-single) | 6.4 | 2 | low split superstructure around middle turret; paired narrow funnels |
| Nurakai | Khoradai | 215 × 29.7 × 8.7 | 30 | 0.76 | 17.3 | 10 × 1 × 140 mm (shielded-single) | 6.4 | 2 | long lean hull, narrow raked tower with twin swept stacks |
| Nurakai | Princess Kirana | 238 × 32.3 × 9.2 | 30 | 0.83 | 18.9 | 8 × 2 × 140 mm (enclosed-twin) | 7.5 | 2 | graceful tiered bridge with curved wings, two oval swept stacks |
| Nurakai | Seri Laut | 246 × 37.6 × 9.7 | 27.5 | 0.85 | 18.8 | 8 × 2 × 140 mm (enclosed-twin) | 7.5 | 2 | wide low central island between offset triples, paired offset visual exhaust caps |
| Nurakai | Aisingkara | 248 × 34.1 × 9.6 | 30 | 0.87 | 20.3 | 8 × 2 × 140 mm (enclosed-twin) | 7.5 | 1 | large enclosed tiered tower, one wide trunked funnel, compact aft director |
| Samarvan | Lawgiver | 199 × 30.4 × 8.6 | 24 | 0.71 | 16.9 | 8 × 1 × 140 mm (shielded-single) | 6.4 | 2 | high rectangular bridge with open platforms, two upright stacks |
| Samarvan | Araksar | 188 × 24.6 × 7.6 | 32 | 0.56 | 17.6 | 4 × 2 × 120 mm (enclosed-twin) | 5.5 | 2 | long unobstructed forecastle, low forward cruiser bridge and two swept stacks; lone aft turret |
| Samarvan | The Four Roads | 229 × 32.9 × 9.1 | 27 | 0.79 | 19.1 | 8 × 2 × 127 mm (enclosed-twin) | 6.9 | 2 | broad square citadel silhouette, paired tall rectangular-oval stacks |
| Samarvan | Samarvan | 244 × 33.3 × 9.4 | 30 | 0.85 | 19.5 | 8 × 2 × 127 mm (enclosed-twin) | 6.9 | 2 | ocean liner-like high forecastle, narrow tower and two raked funnels |
| Merekhet | Meret | 205 × 31.3 × 8.8 | 24 | 0.73 | 17.1 | 10 × 1 × 140 mm (shielded-single) | 6.4 | 2 | high open foremast with tiered platforms; twin straight stacks; older boat galleries |
| Oravento | Esvaran | 194 × 29.5 × 8.4 | 24 | 0.69 | 16 | 12 × 1 × 152 mm (casemate-single) | 7 | 2 | narrow tripod bridge with tall twin straight stacks and low stern |
| Oravento | Aurora | 228 × 32.1 × 9 | 29 | 0.79 | 18.2 | 6 × 2 × 152 mm (enclosed-twin) | 8.1 | 2 | curved tapered enclosed bridge; twin raked stacks; elegant sheer |
| Oravento | The Seven Princesses | 253 × 34.8 × 9.5 | 28.5 | 0.89 | 20.3 | 8 × 2 × 152 mm (enclosed-twin) | 8.1 | 2 | ornate broad stepped bridge, two tall sweeping funnels; proud high bow and long aft gallery |
| Ilaron | Ilawen | 197 × 26.2 × 7.9 | 31.5 | 0.59 | 16.1 | 6 × 1 × 120 mm (shielded-single) | 5.5 | 2 | low cruiser tower, twin thin stacks and slim stern |
| Ilaron | Kalivard | 198 × 27.8 × 8 | 27.5 | 0.57 | 19.2 | 4 × 2 × 120 mm (enclosed-twin) | 6.6 | 1 | compact angular bridge with one oversized funnel; conspicuous asymmetric turrets |
| Ilaron | Olaraya | 229 × 32.1 × 9 | 29.5 | 0.79 | 19.1 | 6 × 2 × 127 mm (enclosed-twin) | 6.9 | 2 | tall angular enclosed bridge, twin low swept stacks |
| Seyakara | Kurogane | 198 × 29.7 × 8.5 | 25 | 0.7 | 16.5 | 12 × 1 × 152 mm (casemate-single) | 7 | 2 | tall open tiered foremast, twin vertical chimneys and aft lookout |
| Seyakara | Prince Akihiro | 217 × 31.5 × 8.8 | 29 | 0.77 | 17.9 | 6 × 2 × 140 mm (enclosed-twin) | 6.4 | 2 | slender pagoda-like tiered mast, two swept funnels, pronounced bow sheer |
| Seyakara | Thunder Mountain | 234 × 33.7 × 9.3 | 27 | 0.81 | 19.9 | 8 × 2 × 140 mm (enclosed-twin) | 7.5 | 1 | wide tall tiered armored tower and immense single trunked stack |
| Seyakara | Demirkan | 244 × 32.9 × 9.3 | 31 | 0.85 | 19.7 | 8 × 2 × 140 mm (enclosed-twin) | 7.5 | 2 | lean tapered bridge, paired swept stacks; low aft signal platform |
| Dunseol | Aserun | 218 × 31.3 × 8.8 | 27 | 0.74 | 18.1 | 6 × 2 × 140 mm (enclosed-twin) | 7.5 | 1 | compact tower between immense quintuple mounts, single wide funnel |
| Dunseol | Seorun | 232 × 33.3 × 9.2 | 27.5 | 0.8 | 18.9 | 8 × 2 × 140 mm (enclosed-twin) | 7.5 | 1 | stepped slab bridge with offset platforms, single broad stack |
| Nalaru | Panen | 192 × 24.6 × 7.6 | 30.5 | 0.57 | 17 | 4 × 2 × 120 mm (enclosed-twin) | 6.6 | 2 | low bridge with open wings; narrow twin swept stacks, slim hull |
| Nalaru | Halumai | 226 × 31.7 × 8.9 | 29 | 0.78 | 18.9 | 6 × 2 × 127 mm (enclosed-twin) | 6.9 | 2 | high graceful tiered bridge, twin oval funnels; pronounced flared bow |
| Yaxara | Khan | 160 × 22.2 × 6.8 | 26 | 0.47 | 16.8 | 4 × 2 × 120 mm (enclosed-twin) | 6.6 | 1 | stubby square bridge, single upright stack and short stern |
| Varmeya | Varmanapura | 171 × 26.2 × 7.7 | 21 | 0.61 | 13.2 | 10 × 1 × 152 mm (casemate-single) | 7 | 3 | open platform tripod, three thin funnels crowded amidships |
| Varmeya | Kadamar | 197 × 29.9 × 8.5 | 24 | 0.7 | 15.6 | 14 × 1 × 152 mm (casemate-single) | 7 | 2 | wide stepped foremast, twin straight chimneys and long casemate gallery |
| Varmeya | King Suryavarman | 220 × 31.9 × 8.9 | 29 | 0.78 | 17.9 | 6 × 2 × 140 mm (enclosed-twin) | 6.4 | 2 | tall tiered tower with cantilever bridge wings; separate pair of raked funnels |
| Varmeya | Montara | 226 × 30.5 × 8.8 | 30 | 0.78 | 18.8 | 6 × 2 × 127 mm (enclosed-twin) | 6.9 | 1 | compact central angular bridge, one broad oval funnel between quadruples |
| Varmeya | Andravolo | 238 × 32.3 × 9.2 | 30 | 0.83 | 19.1 | 8 × 2 × 127 mm (enclosed-twin) | 6.9 | 2 | sloping enclosed tower with two swept low stacks |
| Varmeya | Varmeya | 249 × 33.9 × 9.5 | 31 | 0.87 | 20.3 | 8 × 2 × 127 mm (enclosed-twin) | 6.9 | 1 | wide modern stepped tower and single tall trunked funnel; low aft control mast |
| Talumara | Venture Star | 181 × 28.7 × 7.8 | 26 | 0.64 | 13.5 | 10 × 1 × 152 mm (casemate-single) | 7 | 2 | long narrow hull, open tripod control island and twin thin stacks between echelon turrets |
| Talumara | Prosperity | 211 × 30.6 × 8.6 | 28.5 | 0.74 | 15.7 | 14 × 1 × 152 mm (casemate-single) | 7 | 2 | forward cruiser-like control island and twin swept funnels ahead of all aft artillery |
| Talumara | Samudra | 217 × 31.3 × 8.8 | 29.5 | 0.76 | 17.6 | 6 × 2 × 140 mm (enclosed-twin) | 6.4 | 3 | narrow tapered bridge, three slim swept funnels and low stern |
| Talumara | Horizon | 232 × 30.7 × 8.9 | 32 | 0.79 | 18.5 | 6 × 2 × 127 mm (enclosed-twin) | 6.9 | 2 | very long slender clipper hull, tall thin tower and two low swept stacks |
| Talumara | Fortune | 241 × 32.5 × 9.3 | 31 | 0.83 | 19.5 | 8 × 2 × 127 mm (enclosed-twin) | 6.9 | 1 | swept enclosed bridge with broad combined stack; low aft superstructure |
| Chavaran | Chavaran | 174 × 29.5 × 8 | 20.5 | 0.63 | 12.8 | 10 × 1 × 152 mm (casemate-single) | 7 | 3 | low central superstructure flanked by four wing mounts; three narrow stacks |
| Chavaran | Ascendant | 217 × 32.5 × 9 | 26 | 0.77 | 17.5 | 6 × 2 × 152 mm (enclosed-twin) | 7 | 2 | bulky stepped armored bridge and two tall stacks; low ends |
| Chavaran | Anhai | 232 × 33.5 × 9.3 | 27 | 0.8 | 18.9 | 8 × 2 × 152 mm (enclosed-twin) | 8.1 | 2 | wide angular tower, twin independent straight stacks and elevated stern director |
| Chavaran | Lior | 244 × 34.5 × 9.5 | 29.5 | 0.85 | 20 | 8 × 2 × 152 mm (enclosed-twin) | 8.1 | 2 | tiered enclosed tower; low pair of swept funnels; raised bow sheer |
| Chavaran | Leviathan | 282 × 43 × 10.7 | 27.5 | 1.12 | 20.8 | 12 × 2 × 152 mm (enclosed-twin) | 8.1 | 1 | massive stepped citadel tower, one immense oval trunk funnel, wide staggered secondary terraces |
| Rakhthai | Unbowed | 195 × 26.5 × 8 | 30 | 0.59 | 16.4 | 4 × 2 × 120 mm (enclosed-twin) | 5.5 | 2 | slender cruiser bridge, twin small swept stacks and narrow stern |
| Rakhthai | Garuda | 216 × 31.3 × 8.8 | 26 | 0.74 | 18.7 | 6 × 2 × 127 mm (enclosed-twin) | 6.9 | 2 | low broad armored block, paired wide upright funnels |
| Aruhanga | Kamurua | 165 × 19.8 × 6.5 | 32 | 0.5 | 16.5 | 6 × 1 × 105 mm (shielded-single) | 5.8 | 2 | low island-cruiser bridge, twin swept funnels and flush open quarterdeck |
| Vairao | Independence | 161 × 19.4 × 6.4 | 31.5 | 0.49 | 16.5 | 6 × 1 × 105 mm (shielded-single) | 5.8 | 1 | compact single tall swept funnel, narrow angular bridge and uncluttered deck |
| Navarisse | Inevitable | 203 × 30.6 × 8.6 | 21 | 0.72 | 13.9 | 14 × 1 × 152 mm (casemate-single) | 7 | 2 | elongated seven centerline battery; small separate control towers and two thin stacks |
| Navarisse | Civilization | 200 × 30.8 × 8.7 | 23 | 0.72 | 16.8 | 10 × 1 × 140 mm (shielded-single) | 6.4 | 3 | massive open high tripod, three tall narrow chimneys and full boat gallery |
| Navarisse | Navarograd | 217 × 32.9 × 9.1 | 25 | 0.78 | 18.5 | 8 × 2 × 152 mm (enclosed-twin) | 7 | 2 | long forward battery; large rearward square control tower and two upright funnels |
| Navarisse | Naporov | 237 × 33.5 × 9.3 | 29 | 0.83 | 19.1 | 8 × 2 × 152 mm (enclosed-twin) | 8.1 | 2 | tall tapering bridge and pair of swept stacks; conventional battery layout |
| Navarisse | White Empress | 248 × 36.5 × 9.9 | 26 | 0.89 | 19.5 | 8 × 2 × 152 mm (enclosed-twin) | 8.1 | 2 | huge rectangular enclosed tower, two broad straight funnels and aft director terrace |
| Indravai | Ananta | 188 × 28.5 × 8.2 | 22 | 0.67 | 14.4 | 12 × 1 × 152 mm (casemate-single) | 7 | 3 | low open deckhouses either side of middle turret, three narrow straight chimneys |
| Indravai | Ashvamedha | 214 × 30.6 × 8.6 | 27 | 0.73 | 18.2 | 6 × 2 × 127 mm (enclosed-twin) | 6.9 | 2 | tiered angular bridge, twin oval raked stacks, high clipper bow |
| Indravai | Golden Harvest | 235 × 33.1 × 9.2 | 29.5 | 0.82 | 19.7 | 8 × 2 × 127 mm (enclosed-twin) | 6.9 | 1 | tall curved tower and broad combined funnel, long open quarterdeck |
| Walim | Al-Mithaq | 213 × 30.4 × 8.6 | 27 | 0.72 | 18.8 | 6 × 2 × 127 mm (enclosed-twin) | 6.9 | 2 | compact rectangular bridge, two upright oval funnels, open boat deck |
| Walim | Bayani the Great | 232 × 32.7 × 9.1 | 29 | 0.8 | 19.7 | 6 × 2 × 127 mm (enclosed-twin) | 6.9 | 2 | tapered tiered bridge, twin swept funnels and pronounced flared bow |
| Koralen | Seven Standards | 157 × 21.4 × 6.6 | 27 | 0.46 | 18.7 | 4 × 2 × 120 mm (enclosed-twin) | 6.6 | 1 | cruiser-sized hull with massive bow triple, forward bridge just aft of it and small secondary stern gallery |
| Orunaka | Kaio | 189 × 25.2 × 7.7 | 31 | 0.57 | 16.3 | 4 × 2 × 120 mm (enclosed-twin) | 5.5 | 2 | lean cruiser bridge with tall narrow twin stacks, compact aft deck |
| Orunaka | Orunaka | 203 × 29.9 × 8.5 | 27 | 0.7 | 17.6 | 6 × 2 × 140 mm (enclosed-twin) | 6.4 | 2 | stepped enclosed bridge, two upright stacks, open stern galleries |
| Orunaka | Ekaiteregina | 229 × 30.9 × 8.9 | 30 | 0.79 | 18.7 | 6 × 2 × 127 mm (enclosed-twin) | 6.9 | 2 | slim angular tower and two swept stacks; raised foredeck |
| Orunaka | Ancestor | 238 × 32.3 × 9.2 | 30 | 0.83 | 19.8 | 8 × 2 × 127 mm (enclosed-twin) | 6.9 | 1 | graceful tall tiered tower, broad trunked funnel and low aft deckhouse |
| Aravela | Wrath | 214 × 32.5 × 9 | 23 | 0.76 | 14.7 | 16 × 1 × 152 mm (casemate-single) | 7 | 3 | very long five-turret hull; paired split control islands and narrow chimneys |
| Aravela | Queen Elenora | 212 × 31.7 × 8.9 | 24 | 0.75 | 17.1 | 10 × 1 × 140 mm (shielded-single) | 6.4 | 2 | large open tripod bridge, two unequal tall stacks between middle battery |
| Aravela | Aravela | 219 × 33.1 × 9.2 | 25 | 0.78 | 18.1 | 8 × 2 × 140 mm (enclosed-twin) | 6.4 | 2 | wide squared forward tower, twin tall funnels and rounded stern gallery |
| Aravela | King Edward I | 226 × 32.9 × 9.1 | 29 | 0.8 | 18.5 | 8 × 2 × 140 mm (enclosed-twin) | 6.4 | 1 | enclosed angular tower, tall single oval funnel and open signal bridge |
| Aravela | Aravewaddy | 237 × 34.7 × 9.5 | 26 | 0.83 | 19.4 | 8 × 2 × 127 mm (enclosed-twin) | 6.9 | 1 | two separate control islands at the ends; compact central gun group and narrow offset exhausts |
| Aravela | Salena | 245 × 33.5 × 9.5 | 30 | 0.86 | 19.9 | 8 × 2 × 127 mm (enclosed-twin) | 6.9 | 2 | sleek stepped bridge and twin swept funnels, slender aft deckhouse |
| Aravela | Dynasty | 257 × 35.2 × 9.8 | 31 | 0.91 | 20.1 | 8 × 2 × 127 mm (enclosed-twin) | 6.9 | 1 | large sloped enclosed tower and single broad trunk funnel, low aft director |
| Savarene | Soberana | 199 × 30.4 × 8.6 | 24 | 0.71 | 16 | 14 × 1 × 152 mm (casemate-single) | 7 | 3 | low widely spaced battery; split open bridge islands and three slender funnels |
| Savarene | Indómita | 216 × 32.1 × 9 | 25 | 0.76 | 17.2 | 10 × 1 × 140 mm (shielded-single) | 6.4 | 2 | tall squared forward bridge, two upright funnels and a low central turret |
| Savarene | Savi | 234 × 31.7 × 9.1 | 30 | 0.81 | 18.9 | 6 × 2 × 127 mm (enclosed-twin) | 6.9 | 2 | concentrated forward quadruples; slender aft-shifted tower and two swept funnels |
| Savarene | Bravena | 242 × 33.1 × 9.4 | 30 | 0.85 | 19.2 | 8 × 2 × 127 mm (enclosed-twin) | 6.9 | 2 | curved stepped enclosed tower, two swept oval stacks, graceful bow |
| Savarene | Reina Marisol | 249 × 36 × 9.8 | 28 | 0.87 | 20.3 | 8 × 2 × 127 mm (enclosed-twin) | 6.9 | 1 | high elegant tapered tower with rounded wings, single broad stack, raised forecastle |
| Daranow | King Jan II | 192 × 29.2 × 8.4 | 24 | 0.68 | 16.3 | 12 × 1 × 152 mm (casemate-single) | 7 | 2 | open tripod bridge, twin tall upright chimneys and compact stern gallery |
| Daranow | Daranow | 219 × 31.7 × 8.9 | 26 | 0.75 | 18.8 | 6 × 2 × 127 mm (enclosed-twin) | 6.9 | 2 | squared low armored tower, two broad vertical stacks, covered aft decks |
| Tharawa | Liberation | 184 × 23.4 × 7.3 | 30.5 | 0.55 | 17.3 | 4 × 2 × 120 mm (enclosed-twin) | 6.6 | 2 | fast narrow cruiser hull; low angular bridge with two swept stacks |

## Scope and validation

96 hull-class visual specs and 136 hull-specific records, same class ID and hull ID as the register; main turret counts and individual turret gun counts match original approved BB definitions. Per-side secondary counts mirror; secondary and close defense are newly assigned. All values are preliminary gameplay/modeling estimates; they should not be treated as real-world naval architecture. No Blender file has been constructed or rendered, and no simulation of speed, range or cost has been run. Individual ship appearance differences and provisional electronic housing are proposed visual cues, not historical canon of refits or color schemes.
