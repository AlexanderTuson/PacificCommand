# After-action report: `campaign_save.json`

France (Blue, you) against Japan (Red, the computer). 18.2 simulated days,
1–19 March 1942. 19 engagements, 59 hulls lost, 3,227 recorded events.
No winner declared, but the campaign was decided on day 6.

---

## 1. What happened

| | Blue (you) | Red (AI) |
|---|---|---|
| Warships lost | **2** (both destroyers) | **27** of 28 |
| Merchant/amphibious lost | 15 | 15 |
| Settlements held at the save | 13 | 8 |
| Bases captured during the war | 8 | 3 |
| Warships still afloat | 23 | **1** |
| Credits in hand | 5,822 | 3,896 |

A 13.5-to-1 exchange rate in warships. Red took its last base on day 3.7
and never took another.

### The war was over on day 6

```
day   Blue  Red    cumulative
  0     0    1     B 0 R 1
  1     2    8     B 2 R 9
  2     0    8     B 2 R17
  3     0    1     B 2 R18
  4     0    3     B 2 R21
  5     0    4     B 2 R25
  6     0    1     B 2 R26
 7-11   0    0     B 2 R26
 12     0    1     B 2 R27
13-18   0    0     B 2 R27
```

Twelve of the eighteen days had no fighting in them at all. Everything
after day 6 was one-sided mopping up: thirteen consecutive engagements
where you brought one to nine warships and Red brought one or none.

---

## 2. Combat: what worked and what didn't

### Gunnery is not the problem

| | shots | hits | hit rate | damage | per shot |
|---|---|---|---|---|---|
| Blue gunfire | 778 | 358 | 46.0% | 2,626 | 3.38 |
| Red gunfire | 470 | 228 | **48.5%** | 1,487 | 3.16 |

Red shot *more accurately than you did*. Per class the two sides are
within a hair of each other — Red's battleships averaged 6.08 damage a
shot against your 6.82, its cruisers 2.74 against your 3.59. The AI's
ships fight perfectly competently when they fight. **Every problem below
is about getting ships to the right place in the right numbers, not about
what happens once they are shooting.**

### Red fired a third as many shells as you did

778 against 470, with Red holding *more* warships at the start (28 to 22).
Red's hulls spent the war not shooting.

### 43% of Red's navy died without firing a shot

Twelve of twenty-eight Red warships were sunk with `shots_fired = 0`:

> Pontianak (CL), Palembang (DD), Malang (CL), Semarang (DD), Kediri (DD),
> Medan (DD), Abraham Crijnssen (CL) — **all seven on day 1.6**
> Witte de With (CL), Evertsen (CL), Soerabaja (DD), Tjilatjap (DD) — day 2.9
> Probolinggo (CL) — still afloat, has never fired

Those two dates are the two Bedil Spit battles, both logged as
`Bombardment`. Red sent squadrons to shoot up a harbour, they loitered at
the anchorage for 209 and 910 minutes, your battle line arrived, and they
were destroyed while still pointed at the shore. Seven dead for nothing,
then nine more.

This is the single most expensive failure in the save, and it is a
specific hole in the code. In `aitactics.step_seize`, a bombarding force
is ordered `'Engage'` against *the island*, and the only thing that pulls
it off is `break_off()` → `heavier_force_near()`, which reads
`self.contacts[side]` — **sighted** enemies only, inside 48 nm, seen in
the last 120 minutes. A fleet that closes from outside detection range
arrives before the force ever reconsiders, and the bombarding ships never
re-target from the shore to the ships killing them.

### Torpedoes: you used them, the AI didn't

| | torpedo hits | damage | per hit |
|---|---|---|---|
| Blue | **37** | 1,193 | 32.3 |
| Red | 14 | 345 | 24.6 |

A torpedo hit is worth **4.6 gun hits**. Your 37 torpedo hits did 45% as
much damage as your entire gunnery output, from a fraction of the events.
You launched from destroyers (26 hits) and light cruisers (10). Red's
whole navy managed 14, six of them from a heavy cruiser.

`choose_plan` has a `Torpedo strike` branch and Red almost never reached
it, because Red's formations were locked in `Evade` and `Fighting
withdrawal` plans for most of the war — see below.

### Shore batteries are a waste of 200 credits

296 recorded battery hits across 18 engagements did **380 damage total** —
1.28 per hit. A coastal battery costs 200 credits and nine days, and over
the whole campaign every battery on the map combined did less damage than
one battleship did in a single action. Nothing was ever driven off by one.

### Concentration: you massed, Red trickled

Distinct attacker→victim gunnery pairings: **Blue 140, Red 58.** You
routinely brought several shooters onto one target; Red fought as
individuals. Engagement by engagement, you outnumbered Red in thirteen of
nineteen actions, and in the last six Red brought literally nothing but
merchantmen.

Red *did* win twice, and both times it had concentrated:

- **Arjuno Bluff (day 1.6)** — a single Red battleship in a coastal
  defence action killed **five** of your units and lost nothing.
- **Kalaotoa Pass (day 3.5)** — Red brought 3 warships against your 8 and
  killed **8** for 3.

So the AI can hurt you badly when it commits. It almost never commits.

---

## 3. The strategic death spiral

This is the core of it, and it is a feedback loop in three pieces of code.

**Step 1 — `assess_ai()` locks Red into avoidance.**

```python
if own < 150 or ratio < .6:
    self.ai_strategy = 'Sea denial'
    self.ai_reason = 'raid exposed convoys and avoid stronger fleets.'
```

Once Red's fleet strength falls below 150, it is permanently in Sea
denial. At the save Red's whole navy is 165 hp. It will never choose
another posture for the rest of the war.

**Step 2 — Sea denial means disperse, and dispersal means dying alone.**

Every Red formation in the save:

| force | members | mission | plan |
|---|---|---|---|
| First Fleet | 9 | Withdraw | Fighting withdrawal |
| Second Fleet | 8 | Raid trade | Evade |
| Third Fleet | 10 | Rebuild | Fighting withdrawal |
| Raiding Squadron | 3 | Raid trade | Evade |
| Arafura Fleet | 3 | Raid trade | Evade |
| Arafura Squadron | 2 | Raid trade | Evade |

Six forces, every one of them evading, withdrawing or rebuilding. Not one
is seeking action. The `Rebuild` campaign's own note reads *"Concentrate
at the fleet base and refuse action."* Red has written itself out of the
war.

**Step 3 — the campaigns declare victory anyway.**

Ten campaigns on the books. Nine are Raid or Escort; five of them are
marked **`"state": "Won"`** — including four raids on the same target
(island 83), run one after another, while Red's navy was being
annihilated. `review_campaign` is grading raids as successes on criteria
that have nothing to do with whether Red is winning the war.

**Step 4 — Red cannot replace its losses, and spends what it has on the
wrong things.**

```python
bases = [i for i in self.islands if i.side == 'Red' and i.level >= 3]
```

Red holds **two** harbours of level 3 or better. Blue holds **six**. The
build loop queues at most one item per qualifying base per cycle, capped
at 4 per base. So Red's entire war production runs through two slipways
while yours runs through six.

And the priority order is backwards for a side that has just lost its navy:

```python
if AP < 3:                    item = 'AP'     # marine transports first
elif DD < 5:                  item = 'DD'
elif recovery > 1.6 and BB<2: item = 'BB'
```

Red lost four transports, so **every purchase cycle buys amphibious
shipping before warships** — for an invasion it has no escorts to cover.
Two of the six items in Red's queue at the save are APs.

Net result over 18 days: Red lost 27 warships and built **4 hulls** (2 DD,
1 CL, 1 AP), while sitting on 3,896 unspent credits. `ai_budget` was
pinned at its 2.4 maximum the whole time and it made no difference,
because money was never the constraint.

### Order churn: the AI thinks faster than its ships can steam

| | warships | nm steamed | orders | nm per order |
|---|---|---|---|---|
| Blue | 22 | 69,580 | 1,755 | **39.6** |
| Red | 28 | 22,787 | 4,127 | **5.5** |

Red issued **2.4× as many orders** to its ships and moved them **less than
a third as far**. Worst offenders:

```
Red  Probolinggo  CL   715 orders over   536 nm   (0.7 nm per order)
Red  Borneo       CA   474 orders over 1,767 nm   (3.7 nm per order)
Red  Bali         CA   470 orders over 1,721 nm   (3.7 nm per order)
Blue Jeanne d'Arc DD   170 orders over 5,525 nm   (32.5 nm per order)
```

Probolinggo — the one Red warship still afloat — received 715 orders and
travelled 536 nm. It has never fired a shot. The staff conference, the
campaign executor and the battle-plan layer are each re-tasking ships, and
between them they countermand each other faster than a ship can cross
open water. A force that is re-ordered every few minutes never arrives
anywhere and never commits to an action.

---

## 4. The economy

The convoy rebalance did work directionally. Passive income over the whole
war was 1,834 credits for Blue — against 5,822 in hand and 2,380 committed,
so the great majority of your money came in by sea, which is what we wanted.

But three things went wrong.

### Commerce raiding doesn't bite

| | arrived | lost | interdicted |
|---|---|---|---|
| Blue | 176 | 12 | **6.4%** |
| Red | 147 | 9 | **5.8%** |

Red's entire declared strategy was commerce raiding, pursued across five
separate campaigns, and it took 6% of your shipping. You weren't even
trying and took 5.8% of Red's. At that rate trade warfare is not a
strategy, it is weather. Nine or ten cargoes a day arrive on each side and
a handful a week are lost.

### Oil is the real currency, and there are two oil wells on the map

| material | Blue | Red | Neutral | total on map |
|---|---|---|---|---|
| **Oil** | 1 | 1 | 0 | **2** |
| Iron | 1 | 1 | 1 | 3 |
| Coal | 0 | 0 | 2 | **2** |
| Rubber | 0 | 2 | 3 | 5 |
| Copper | 0 | 1 | 2 | 3 |

Oil appears in the bill for every single hull — 140 for a battleship, 34
for a destroyer — and there are exactly two oil ports in the whole
archipelago: Cebu (Red) and Watampone (Blue), and you only took Watampone
on **day 16**.

The result is that the side that won the war crushingly cannot build a
destroyer:

```
Blue stock:  Oil 17   Iron 92   Rubber 79   Copper 68   Coal 122
    can build 0.5 destroyers, 0.1 battleships — short of Oil
Red  stock:  Oil 107  Iron 248  Rubber 858  Copper 345  Coal 177
    can build 3.1 destroyers, 0.8 battleships — short of Oil
```

Both sides are sitting on thousands of unspendable credits. Credits have
stopped being a constraint at all and oil has become the only one. Neither
side holds a coal source; all the coal on the map is neutral.

### The yard, not the exchequer — but not like this

The intended design was that the shipyard, not the treasury, is what you
wait on. What actually happened is that a *single captured harbour* is the
difference between having a navy and not, with no gradient in between and
no second source to fight over.

---

## 5. Was it engaging?

**Days 0–6: genuinely good.** Red had real forces at sea, fought two
actions it won outright, took three of your bases, and the Arjuno Bluff
battleship action cost you five units. The early game works.

**Days 7–18: nothing happened.** One warship loss in twelve days. Your
fleet sailed around capturing undefended neutral ports against an opponent
that had chosen never to fight again. Two thirds of the save is dead air.

The failure mode is not that the AI is bad at fighting. It is that the AI
*stops fighting* and the game has no mechanism to put it back on the board.

---

## 6. What to change

Ordered by how much each would have changed this save.

### A. Stop the death spiral (biggest single win)

1. **Remove the one-way latch in `assess_ai`.** Sea denial should be a
   phase, not a terminus. Give it a clock: after N days in Sea denial with
   a rebuilt force, it must attempt one concentrated action.
2. **Make `Rebuild` actually rebuild and then re-enter the war.** Today it
   says "refuse action" and never revisits. It should have an exit
   condition: at X hulls, convert to a Hunt or Seize campaign.
3. **Fix `review_campaign` grading.** Four raids on one island, all "Won",
   while the navy is destroyed. A campaign should be graded against the
   war's state, not against its own narrow objective.

### B. Never lose a ship without firing again

4. **A bombarding force must re-target.** When a surface contact appears
   inside gun range, drop the shore target and fight the ships. This alone
   would have saved 12 of Red's 28 warships.
5. **Widen the break-off horizon for a stationary force.** `reach=48` and
   120-minute-old contacts is fine for a force under way, far too narrow
   for one anchored off a hostile harbour for 900 minutes. Loitering
   should increase scouting, not reduce it.

### C. Cut the order churn

6. **Put a minimum dwell on an order.** A ship that was re-tasked in the
   last N minutes should not be re-tasked again except by a battle plan.
   Target 20+ nm per order, in the range you achieve as a human.
7. **One authority at a time.** Decide whether the campaign executor or the
   battle plan owns a force and don't let both write orders in the same
   tick.

### D. Compensate with material, as you asked

Given we will never out-think a human, Red needs to be able to lose and
keep coming. Concretely:

8. **Let Red build at level 2 harbours** (`i.level >= 2` instead of `>= 3`).
   That takes Red from 2 slipways to 6 — parity with you — and is a
   one-character change.
9. **Fix the purchase priority.** Warships before transports when the fleet
   is beaten. `AP < 3` should be gated on `recovery < 1.3`, i.e. only top
   up amphibious shipping when there is a fleet to escort it.
10. **Give Red a build-time discount, not just a cost discount.**
    `difficulty` has `cost: 0.88` but nothing for *speed*. Add
    `build_time: 0.7` for Red. Red's problem was never money.
11. **Raise Red's starting establishment** (`difficulty['starting']` is
    1.5). Red started with 28 warships to your 22 and that was not nearly
    enough. 1.8–2.0 would make the opening fight real.
12. **Consider a floor on Red's navy** — if Red drops below ~6 warships,
    reinforcements arrive from off-map. Crude, but it is what keeps the
    back half of a campaign alive.

### E. Make trade warfare matter

13. **Raiders need to find convoys.** 6% interdiction means raiders are
    searching badly, not that convoys are tough. Give a raiding campaign
    actual route knowledge — convoys sail base-to-base on predictable
    lanes.
14. **Escort should cost something.** Right now you lost nothing by not
    escorting. If interdiction rose to 20–25% on unescorted lanes, keeping
    a screen out becomes a real decision.

### F. Economy

15. **More oil, and more contested oil.** Two sources on a 46-settlement
    map is too few for the material that gates every hull. Four to six,
    with at least two neutral, makes oil something to fight a campaign
    over rather than a lottery at setup.
16. **Put coal somewhere a side can hold.** Neither side held any.
17. **Re-examine the credit/material balance.** Both sides ended with
    thousands of unspendable credits. Either raise material yields or cut
    credit income further so the two constraints bind at the same time —
    at the moment credits are free and oil is everything.
18. **Shore batteries need a real effect** — 1.28 damage a hit for 200
    credits is not worth building. Either raise battery damage
    substantially or drop the price.

---

## 7. Two recording bugs found on the way

- **`minutes_underway` is nonsense.** The chronicle reports Blue's
  warships as underway for 40,194,263 minutes — 6,974% of the campaign.
  In `Chronicle.sample`, the increment is `world.time - last[0]` where
  `last` is the last *kept* track point, but points are only kept when a
  ship has moved 2 nm. A slow ship's gap keeps growing and is re-added on
  every sample. Distance steamed is correct; the time figure is not.
- **Chartered merchantmen are logged as pre-war establishment.** The
  commissioning record shows `('Blue','AK'): 202` and `('Red','AK'): 165`
  under `starting=True`. Those are the 349 convoy hulls chartered during
  the war, not a starting fleet. It makes the fleet-strength history
  unreadable.
