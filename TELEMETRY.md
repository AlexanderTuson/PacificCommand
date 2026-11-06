# The flight recorder

Enough detail to rebuild an action shell by shell: who fired, from where,
on what bearing, what the odds were, what the die said, what it did.

This is separate from the **chronicle**, which is deliberately lossy —
gunnery aggregated per attacker/victim/weapon, positions sampled every
twelve minutes, the whole thing carried inside the save file. That is the
right shape for a record a player reads across a campaign of months. It is
the wrong shape for answering "why did that cruiser lose".

## Turning it on

```python
from simulation import World
import telemetry

w = World(77, 13, 15)
rec = w.start_recording('action.jsonl')     # default channels
w.step(2*1440)
w.stop_recording()
```

With no path the rows stay in memory on `rec.keep`, which suits a test.
With a path they **stream to disk as they happen**, so a run that is
killed or crashes still leaves everything up to that moment, and memory
does not grow with the length of the run.

```python
w.start_recording('everything.jsonl',
                  channels=telemetry.CHANNELS,   # all of them
                  interval=.25,                  # state sampling, sim minutes
                  limit=4_000_000,               # row cap
                  note='seed 77, both staffs')
```

## The channels

| channel | what it holds | cost |
|---|---|---|
| `salvo` | every gun salvo: firer, target, both positions, range, bearing, which mounts bore, the share of the broadside, the hit chance, **the roll**, hit or miss, damage, the angle it arrived at, ammo left | small |
| `torpedo` | launch with lead and aim-off, **every leg of the run**, and how it ended | small |
| `damage` | every application of damage with hull before and after, including **fire and flooding**, which is the only way a ship loses hull with nobody shooting at her | small |
| `shore` | coastal batteries firing, and bombardment landing ashore | tiny |
| `order` | orders issued, by you and by either staff, with the intent behind them | small |
| `event` | everything the chronicle already notices — sinkings, captures, battles opening and closing, refits, sightings — mirrored in | small |
| `state` | position, heading, hull, ammo, torpedoes, fire, flooding, engine, order, target, station and role of **every ship** on the interval | **large** |
| `decision` | what each ship was laid on and why, every target it weighed with the scores, every helm choice with the score behind it | **large** |

`telemetry.DEFAULT` is everything except `state` and `decision`: all the
facts of an action, none of the reasoning. That is the one to run by
default — it is free.

## What it costs

Measured over one simulated day of a full campaign with both staffs
driving, on this machine:

| channels | run time | file |
|---|---|---|
| off | 9.7 s | — |
| default | 9.8 s (**1.00×**) | 0.2 MB/day |
| default + `state` | 12.1 s (1.24×) | 46 MB/day |
| everything | 14.9 s (1.53×) | 66 MB/day |

So a fortnight with everything on is most of a gigabyte. Coarsen
`interval` to cut `state` proportionally — `interval=1.0` is a quarter the
rows — or arm the expensive channels only around the action you care
about. The `limit` is there so a runaway script cannot fill a disk; rows
past it are counted in `rec.dropped` rather than written.

## Reading it back

The format is **JSON Lines**: one self-describing object per line, so half
a file is still readable, and anything that reads text can read it —
`Replay`, pandas, `jq`.

```bash
python -m telemetry action.jsonl --guns --losses
python -m telemetry action.jsonl --ship Waimea --track
python -m telemetry action.jsonl --from 4300 --to 4400
```

```python
r = telemetry.Replay.load('action.jsonl')
r.summary()               # rows by kind, and the span covered
r.gunnery()               # shots, hits, hit rate, damage, mean range per firer
r.losses()                # who sank, when, to whom
r.track('Waimea')         # [(time, x, y, heading), ...]
r.ship('Waimea').of('salvo')
r.between(4300, 4400).of('damage')
r.torpedoes()             # every torpedo matched from launch to outcome
```

## The three rules it keeps

**It never touches the simulation.** Nothing in it consumes a random
number, mutates a ship, or changes a decision. `test_telemetry.py` runs
the same seed twice — once observed, once not — and compares the worlds
afterwards down to the state of the random number generator. If that test
fails the recorder is lying about the thing it exists to observe, and
every conclusion drawn from it is about a war that was not fought.

**It streams**, so a killed run still leaves usable data.

**It is bounded**, so it cannot fill the disk.

## What the books have to balance

Two cross-checks worth knowing about, both enforced by tests:

- The `salvo` rows for a ship sum to exactly the shots, hits and damage
  the chronicle counted for her independently.
- The `damage` rows against a ship sum to exactly the hull she lost —
  which is what forced `attrition` into the damage channel, because fire
  and flooding were quietly eating hull that nothing accounted for.

Each salvo row also carries both the chance and the roll, so
`hit == (roll < chance)` can be checked on every line. If it ever is not,
the recording and the simulation have diverged.
