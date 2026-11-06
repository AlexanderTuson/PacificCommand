# Fleet recovery: what was built, and what it does

This is the validation record `RECOVERY_PLAN.md` asks for. The plan's four
stages are implemented; this document says what was finished afterwards,
what the tests and the seeded runs actually show, and what is still wrong.

## 1. The state the work was left in

The four stages were written in one sitting and the session ended before any
of them had been run. The new regression suite, `tests/test_recovery.py`, had
been started once and was still printing when the session stopped. Finishing
the work meant: making it run at all, running everything else, and measuring
whether the behaviour changed in the direction the plan claimed.

### Defects found in the delivered code

**`purchase()` raised `NameError` on every call** (`simulation.py`). The new
parallel-slipway scheduling calls `next_build_slot(side, base, item)`, but
`purchase` only ever had `base_id`; `base` was never resolved. Nothing could
be built by either side, and because the opponent's staff buys on a timer,
*any* campaign that ran for four hours of simulated time died with a
traceback. Fourteen tests across five modules failed on it. Fixed by
resolving the base at the top of the function.

**A bombardment test was passing on the strength of the bug it was meant to
outlive** (`tests/test_surface.py`). `_assault_force` puts four ships in a
harbour mouth and orders them to engage the base ashore; for the opponent's
own harbour, that mouth also contains the opponent's fleet. Under the old
targeting the four ships ignored a heavy cruiser two miles away and went on
shelling the beach, which is the Bedil Spit failure exactly, and the battery
duly fell. Under the new targeting they fought the fleet and were destroyed.
The test is about whether guns laid on a base ashore have a sight line, so
the helper now clears hostile warships out of the anchorage first and tests
that one thing.

**`test_bigger_settlements_hold_more_country` failed in the full suite and
passed alone** (`tests/test_geography.py`). The landform is a process-wide
singleton: the first `World` built in a process creates it, and every later
one shares it, census and produce included. The settlement allowance is read
off that census, so the geography module was measuring a sector that another
module's campaign had already worked over — 37 harbours alone, 38 after
`test_campaign` had run. Adding three oil fields to the map changed the
census enough to tip the grades over the line. The module now clears
`geography._LANDFORM` in `setUpClass` and measures the map it means to
measure. This is a latent order-dependence that predates the recovery work;
clearing the singleton is the cheapest honest fix and does not touch the
population code.

**The staff and the campaign step were countermanding each other every five
minutes** (`operations.py`, `aitactics.py`). Two oscillations, both new:

- `operational_ai` marked an assembled reserve `Hold`; `step_seize` found it
  still short of a transport and ordered it to assemble again; round it went.
  `allocate()` already releases a ready `Assemble` force, so the `Hold` flip
  was redundant as well as harmful. Removed.
- `landing_ready` was re-tested every cycle *during* a landing. A transport
  standing in to the beach draws away from her screen, so the check failed,
  the landing was called off, the force was recalled to the rendezvous, and
  it all began again on the next cycle. The escort rule is now a condition of
  setting out, not of continuing: once a transport is landing marines or the
  beachhead is ours, the operation runs.
- `assemble()` recomputed the rendezvous from the group's own centre every
  cycle, so the station walked away from the ships steering for it. It now
  issues the move once and leaves the force alone while it is still steering.

Together these were **32% of every order the opponent issued**.

### Small gaps closed

- The merchant-ship panel read `0 tons` for an export sailing, because trade
  cargoes now carry only their own produce. It names the material and the
  tonnage.
- `ECONOMY.md` and `README.md` describe the economy as it now is: coastal
  traffic debits its source, trade lands no supplies, income is about 100
  credits a day rather than 200, a landed cargo pays 38–175 rather than
  60–290, and the opponent's industrial advantages are stated.

## 2. The test suite

`python -m unittest discover -s tests` — **199 tests, all passing.** That
includes the 20 new cases in `tests/test_recovery.py`, one for each failure
the plan set out to fix.

One further test had to be made honest. `test_rumours_are_grounded_in_
something_real` asserted that at least one report names the wrong harbour —
but only two or three reports in a simulated month name a harbour at all, so
whether it passed came down to a coin toss, and it came up heads once the
campaign changed. It now holds every checkable detail — harbour, ship count,
position — against what was really so, and requires a sample worth judging
on. The garbling itself was working the whole time.

## 3. The saved campaign

`campaign_save.json` (version 6, 26,197 minutes, 103 ships) loads, migrates
and re-saves without being touched on disk — its SHA-256 is unchanged.

- The build queue is rescheduled **once**: remaining work is preserved, the
  opponent's remaining ship work is converted to the 70% rate, and projects
  are dealt into slipways. His fleet base now has a destroyer and a transport
  building side by side instead of one behind the other.
- Loading the migrated save a second time changes nothing. The legacy pass
  does not run twice.
- The chronicle migrates from version 1 to 2. The impossible underway totals
  (`Bearn` reported 9.5 million minutes in a 26,000-minute war) are reset to
  zero, distance is recomputed from the retained track as a sampled lower
  bound, and every dossier carries the note the ship card now prints:
  *"Distance is a sampled lower bound; underway time starts at the recovery
  update."*
- 240 minutes of the real save step without an exception.

## 4. Seeded campaigns

Three seeds, eighteen simulated days each, the opponent driven by the staff
and the player's side left passive. Passive is not a human, so these numbers
measure whether the opponent does sensible things, not whether it would win.
The same harness on the pre-recovery sources gives the baseline.

| seed 404, 18 days | before | after |
|---|---:|---:|
| Opponent's starting warships | 25 | 31 |
| Opponent's warships afloat at the end | 14 | 21 |
| Opponent's warships lost | 21 | 18 |
| Player's warships lost | 18 | 10 |
| **Opponent's ships lost without firing** | 1 | **0** |
| Hulls built | 10 | 8 |
| Credits left unspent | 7,679 | 1,971 |
| Oil outlets on the map | 1 | 4 |

Across all three seeds after the work: **one ship lost without firing, out of
46 opponent warships lost**. In the campaign that prompted this, it was
twelve of twenty-eight. That is the single result the whole first stage was
for, and it holds on every seed.

The other changes hold as well. The opponent ends the eighteen days with
21–29 warships afloat and formations sweeping, raiding and reducing
defences — not one run reached the Rebuild death spiral where every force
sits at the fleet base refusing action. It builds eight hulls and spends its
money instead of banking it. Four oil outlets exist on every seed, two of
them neutral, so oil is something to campaign for rather than a lottery.

Two results are worth stating plainly because they are not improvements:

**The opponent kills fewer of the player's ships** (10 against 18 on seed
404). It is more careful than it was — it commits to withdrawals, assembles
before it attacks, and declines actions it would lose. Against a passive
opponent that reads as timidity. Against the battle line that annihilated it
in the real campaign, losing 18 ships to sink 18 of yours is not obviously
worse than losing 21 to sink 18. This wants a played game, not another
simulation.

**Order churn is still bad, and worse than before.** Seed 404: 20,341 orders
over 119,165 nm, against 7,697 over 83,269 nm before — 5.9 nm an order
against 10.8. Removing the two oscillations cut orders by 32% over the first
five days, where they were measured call-site by call-site; over eighteen
days the total barely moved, because what the oscillations had been stealing
time from was bombardment, which re-aims its own station every cycle and is
now the largest single source. That part predates this work. Some of the
rest is honest — the opponent runs several campaigns at once instead of
sitting still, so it has more to say. None of it shows up in behaviour these
runs can see, but it is the reason a dossier's order count cannot be read as
a count of decisions.

## 5. What was deliberately not done

- **Torpedo doctrine** — committing attackers together, turning away after a
  useful salvo, not spending the anti-warship weapon on merchants. Out of the
  plan's scope and a balance change in its own right.
- **A shortage forecast in the build panel** ("oil available 16.8, next
  destroyer needs 17.2 more, Watampone can supply it"). Worth doing; it is
  interface work, not recovery work.
- **The damage-to-speed curve.** A destroyer loses most of its speed
  advantage over a battleship after one substantial hit, which is why
  withdrawals arrive too late to matter. Better doctrine was the first fix
  and is now in; changing the curve affects the player's ships too and should
  be a separate experiment.
- **A finite strategic reserve** released on a delay after a major defeat.
  Held back until a played game shows whether production alone is enough.
