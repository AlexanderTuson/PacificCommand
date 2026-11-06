# Opening forces

**This is what the sector opens with now.** Both tables are live: they are
`NAVAL_DOCTRINE` in [operations.py](operations.py) and `ARMY_DOCTRINE` in
[armycommand.py](armycommand.py), keyed on the number of settlements a realm
holds. The same tables are the *establishment*, so what a country opens with
is what it keeps up to — and a country that loses ground drops a row and
pays off the difference.

Edit the numbers here and tell me, and I'll move the tables to match.

Everything below is reference: what each ship and each arm is for, what each
realm's ground looks like, and what it all costs in wall clock.

---

## Fleets

Blue and Red are not special. They are Middle powers on five settlements and
read the same row as Marudu, which has five settlements too.

| Realm | isl | BB | CA | CL | DD | AP | total |
|---|---:|---:|---:|---:|---:|---:|---:|
| Malay Sultanate | 8 | 1 | 2 | 4 | 6 | 2 | 15 |
| Tayabas | 7 | 1 | 2 | 3 | 5 | 2 | 13 |
| Blue *(you, by default)* | 5 | 0 | 1 | 2 | 4 | 2 | 9 |
| Red | 5 | 0 | 1 | 2 | 4 | 2 | 9 |
| Greater Marudu | 5 | 0 | 1 | 2 | 4 | 2 | 9 |
| Benguet | 4 | 0 | 1 | 2 | 4 | 1 | 8 |
| Kelabit Confederacy | 3 | 0 | 0 | 2 | 3 | 1 | 6 |
| Calayan | 3 | 0 | 0 | 2 | 3 | 1 | 6 |
| Kelantan Sultanate | 2 | 0 | 0 | 1 | 3 | 1 | 5 |
| Kenyah / Ponorogo / Abra / Banyumas | 1 each | 0 | 0 | 0 | 2 | 1 | 3 each |
| **sector** | 46 | 2 | 8 | 24 | 46 | 20 | **92** |

Dealt as squadrons, because a squadron is what becomes a task force:

| squadron | from | composition |
|---|---:|---|
| Battle Squadron | 7 isl | BB, CA, CA, CL, DD, DD |
| Cruiser Squadron | 8 isl | CL, CL, CL, DD, DD, DD |
| Cruiser Squadron | 7 isl | CL, CL, DD, DD |
| Cruiser Squadron | 4–5 isl | CA, CL, CL, DD, DD |
| Cruiser Squadron | 3 isl | CL, CL, DD, DD |
| Landing Squadron | 7 isl | AP, AP, DD |
| Escort Squadron | 5 isl | DD, DD, AP, AP |
| Escort Squadron | 4 isl | DD, DD, AP |
| Escort Squadron | 3 isl | DD, AP |
| Flotilla | 2 isl | CL, DD, DD, DD, AP |
| Guard Flotilla | 1 isl | DD, DD, AP |

Escorts outnumber cruisers, cruisers outnumber heavies. Light cruisers
appear from two settlements, heavy cruisers from four, capital ships only
from seven — so nobody gets one of everything, and the ladder is strictly
monotonic.

## Armies

Numbers are **divisions** — three regiments, so 3,000 infantry. One division
garrisons every settlement a realm holds; the field force stands at the seat
of government. **Everything starts ashore.**

| Realm | isl | garrison | field force | total |
|---|---:|---:|---|---:|
| Malay Sultanate | 8 | 8 Inf | 2 Mar, 1 Art, 2 Armour | 13 |
| Tayabas | 7 | 7 Inf | 2 Mar, 1 Art, 1 Armour | 11 |
| Blue *(you, by default)* | 5 | 5 Inf | 1 Mar, 1 Art | 7 |
| Red | 5 | 5 Inf | 1 Mar, 1 Art | 7 |
| Greater Marudu | 5 | 5 Inf | 1 Mar, 1 Art | 7 |
| Benguet | 4 | 4 Inf | 1 Mar, 1 Art | 6 |
| Kelabit Confederacy | 3 | 3 Inf | 1 Mar | 4 |
| Calayan | 3 | 3 Inf | 1 Mar | 4 |
| Kelantan Sultanate | 2 | 2 Inf | 1 Inf | 3 |
| Kenyah / Ponorogo / Abra / Banyumas | 1 each | 1 Inf | — | 1 each |
| **sector** | 46 | 46 | 20 | **66** |

Sector totals: **92 warships, 66 divisions, 185,100 men** — against 89 hulls,
34 loose regiments and 34,000 men before.

**It settled the city-state problem.** Kenyah used to be struck off on day
1.1 of every run and Kelantan capitulated on day 1.4. Over ten days of the
new sector, no realm is struck off and nobody capitulates.

### Also worth deciding while you're here

The settlement floors, which are the other half of whether a small realm can
be taken on the first morning. Every held settlement gets at least these;
a capital gets more.

| | port | battery | garrison |
|---|---:|---:|---:|
| any held settlement (floor) | 3 | 30 | 50 |
| a capital | — | 65 | 130 |
| City (its own scale) | 3 | 34 | 70 |
| Town | 2 | 22 | 48 |
| Village | 1 | 12 | 30 |
| inland anything | 0 | 0 | keeps its garrison |

---

## Reference — what the pieces are

**Ships.** Numbers are the establishment's own shorthand.

| | what she is | why you'd give one |
|---|---|---|
| BB | battleship | the heaviest gun afloat; shore bombardment and the line of battle |
| CA | heavy cruiser | a capital ship's work on a cruiser's hull; raiding and escort |
| CL | light cruiser | escort, scouting, and running down a raider |
| DD | destroyer | torpedoes, screening, and the only thing a one-harbour realm can afford |
| AP | marine transport | lifts three regiments. **No AP means no landing, ever** |
| AK | freighter | trade. Not part of an opening squadron — merchants are raised separately |

**Troops.**

| | men/regt | pace | what it's for |
|---|---:|---:|---|
| Infantry | 1,000 | 4.0 | holding ground and taking it the slow way |
| Marines | 900 | 4.2 | opposed landings; the staff asks for these first when a beach is defended |
| Artillery | 600 | 3.2 | breaking a garrison and a battery without a battleship |
| Armour | 700 | 7.0 | fast exploitation inland; wants oil and iron to raise |

---

## Reference — the ground each realm holds

`*` marks the seat of government. Settlements are listed largest first.

### Blue — Kingdom of Hawaii *(yours unless you pick another)*
Middle, 5 settlements, scale 1.25, its own home island. Neighbours: **none** —
it sits apart from everybody.
```
  Tandjoeng          Town   35,480   port 2  battery 30  garrison  50
* Honolulu Anchorage Town   20,549   port 3  battery 65  garrison 130
  Namlea             Town   16,726   port 2  battery 30  garrison  50
  Mare               Town    6,168   inland                garrison  50
  Manggar            Town    4,291   port 1  battery 30  garrison  50
```

### Red — Kingdom of Samoa
Middle, 5 settlements, scale 1.25, its own home island.
Neighbours: Abra, Banyumas, Calayan, Kenyah, Ponorogo — **five city-states
within reach, and no large power anywhere near it.**
```
  Bulukumba          City   84,115   inland                garrison  70
* Apia Anchorage     Town   39,633   port 3  battery 65  garrison 130
  Simpang            Town   20,502   port 2  battery 30  garrison  50
  Gane               Town   17,339   port 2  battery 30  garrison  50
  Penajam            Town    6,039   port 1  battery 30  garrison  50
```

### Malay Sultanate
Great, 8 settlements, scale 2.00, Natuna. Neighbours: Marudu (same island),
Kelantan, Abra, Ponorogo. **The sector's heavyweight — six cities.**
```
* Dumaguete          City  113,529   port 4  battery 34  garrison  70
  Ransiki            City  112,585   port 3  battery 34  garrison  70
  Bima               City   82,275   inland                garrison  70
  Poso               City   66,971   port 3  battery 34  garrison  70
  Ketapang           City   61,957   inland                garrison  70
  Masamba            City   51,423   port 3  battery 34  garrison  70
  Korido             Town   32,630   port 2  battery 30  garrison  50
  Bobong             Town   20,330   port 2  battery 30  garrison  50
```

### Greater Marudu
Middle, 5 settlements, scale 1.25, Natuna. Neighbours: Malay (same island),
Kelantan. **Exactly Blue's weight, and opens with half Blue's navy.**
```
* Jailolo            City   80,150   port 4  battery 34  garrison  70
  Fakfak             City   77,978   port 3  battery 34  garrison  70
  Watampone          Town   48,220   port 3  battery 30  garrison  50
  Wasile             Town   16,877   port 2  battery 30  garrison  50
  Kolaka             Village   327   port 1  battery 30  garrison  50
```

### Tayabas
Great, 7 settlements, scale 1.75, Siargao. Neighbours: Benguet (same island),
Calayan, Kenyah. **Two of its three cities are inland** — they cannot be
shelled from the sea, only marched on.
```
* Kebumen            City   80,509   inland                garrison  70
  Wairiang           City   75,159   inland                garrison  70
  Galela             City   70,962   port 3  battery 34  garrison  70
  Bantaeng           Town   21,143   port 2  battery 30  garrison  50
  Tarakan            Town   20,304   port 2  battery 30  garrison  50
  Oelua              Town   11,952   port 2  battery 30  garrison  50
  Sabang             Town    8,732   port 2  battery 30  garrison  50
```

### Kingdom of Benguet
Middle, 4 settlements, scale 1.00, Siargao. Neighbours: Tayabas (same island),
Calayan, Kelabit, Kenyah. Its capital is inland.
```
* Sangkulirang       City  105,634   inland                garrison  70
  Biak               Town   36,722   port 3  battery 30  garrison  50
  Kabau              Town   33,616   port 3  battery 30  garrison  50
  Takalar            Town   12,514   port 2  battery 30  garrison  50
```

### Kelantan Sultanate
Small, 2 settlements, scale 0.50, Tongatapu. Neighbours: six — Malay, Marudu,
Kelabit, Calayan, Abra, Ponorogo. **The most exposed realm of any size.**
```
* Palu               City   91,781   port 4  battery 34  garrison  70
  Majene             Town    7,706   port 2  battery 30  garrison  50
```

### Kelabit Confederacy
Middle, 3 settlements, scale 0.75, Wakatobi. Neighbours: Benguet, Calayan,
Kelantan, Ponorogo. **Holds Miri, the sector's only level-5 harbour.**
```
* Miri               City  145,073   port 5  battery 34  garrison  70
  Babo               Town   39,135   inland                garrison  48
  Sangatta           Town   31,136   port 2  battery 30  garrison  50
```

### Principality of Calayan
Middle, 3 settlements, scale 0.75, Calayan. Neighbours: **eight — everybody
except Malay, Marudu and Blue.** It sits in the middle of the sector.
```
* Sumbawa            City  171,746   inland                garrison  70
  Maba               City   98,281   port 3  battery 34  garrison  70
  Cebu               City   83,840   port 3  battery 34  garrison  70
```

### Kenyah League — city-state
1 settlement, scale 0.25, Camiguin. Neighbours: seven, **Red among them.**
Struck off on day 1.1 in every benchmark so far.
```
* Sandakan           Town   15,065   port 3  battery 30  garrison  50
```

### Ponorogo City — city-state
1 settlement, scale 0.25, Malaita. Neighbours: eight, Malay and Red among them.
```
* Kendari            Town   15,294   port 3  battery 30  garrison  50
```

### Abra — city-state
1 settlement, scale 0.25, Sumbawa. Neighbours: seven, Malay and Red among them.
```
* Pontianak          Town    4,615   port 3  battery 30  garrison  50
```

### Banyumas — city-state
1 settlement, scale 0.25, Karimun. Neighbours: Abra, Kenyah, Ponorogo, Red.
```
* Grogot             Town    2,987   port 3  battery 30  garrison  50
```

---

## Reference — what it costs to run

Hull count is the single biggest term in how long a campaign takes to
simulate, and it is **superlinear**: combat is every ship against every
visible enemy. Measured on this machine, seed 77:

| hulls on the board | wall clock, per campaign day |
|---:|---:|
| 88 | ~33 s |
| 95 | ~37 s |
| 107 | ~47 s |
| 117 | ~72 s |

A twenty-day campaign wants to stay inside about fifteen minutes.

**Where it stands: 520s for ten days**, so a twenty-day campaign is about
seventeen minutes. Still a little over, but the order of battle above is no
longer what is paying for it.

The table is misleading, and the profiler says why. The new sector carries
**81 warships** where Phase 4 carried 117. The cost was never in the hulls.
It went:

- **660s** with the new order of battle, limited by three things nothing had
  profiled: `Division.alive` summing a three-regiment roster eight million
  times per half-day; `embarked(ship)` sweeping every division in the
  sector to find the two in one hold; and `land_route` re-running its
  smoothing pass on every call behind an A\* cache that made it look solved.
- **520s** with all three fixed. `tick_troops` alone went from 20.1s to 3.1s
  of a profiled half-day.

**Not one ship or division was taken off anybody to get that**, and the
tables above do not have to move for the rest of it either. The land
pathfinding only became the dominant cost once the realms had armies ashore
to march — giving the countries garrisons did not create that inefficiency,
it revealed one that had been there all along.
