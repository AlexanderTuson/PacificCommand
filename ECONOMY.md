# The economy: how shipping pays for the war

Every number in this document lives in one of two places. The rates and
tables are at the top of `operations.py`; the exchequer's own revenue is
`INCOME` at the top of `simulation.py`. Nothing else sets a price.

## 1. Where money and material come from

There are four kinds of hull on the water and only two of them pay.

**The exchequer** (`INCOME`, `simulation.economy`). A flat trickle, the
same every minute whatever is happening. It is now **101 credits a day** —
down from 432. A destroyer costs 400, so the treasury alone funds about one
destroyer a month and nothing else. This is deliberate: it is a floor that
stops a beaten player being unable to build anything at all, not an income.

**Export sailings** (`tick_trade`). The paying trade. Every harbour you hold
that has produce sends a merchantman to your headquarters. It pays **when it
arrives and not before**:

- produce on the mercantile list lands as **credits** — `PORT_TRADE` by the
  level of the harbour it sailed from: 38 / 62 / 92 / 130 / 175 for a jetty
  up to a fleet base;
- oil, iron, rubber, copper, coal, rice and wheat land as **tons** into the
  stockpile the yards and the garrisons draw on — `MATERIAL_CARGO` times a
  share again per harbour level: 11 / 17 / 23 / 29 / 35 / 42 tons.

A harbour with several products rotates through them, so a port with rubber
and hemp sends both rather than only ever the first.

**Supply runs** (`tick_logistics`). The staff charters a hull whenever a base
drops below 240 tons of supplies. These pay nothing. They are how a forward
base keeps repairing ships, and starving one is a legitimate way to beat it.

**Coastal traffic** (`tick_convoys`). Hulls moving between two of your own
bases, carrying nothing that pays. They exist so the sea lanes are populated:
they are what a raider finds, and what a screen has to cover. The tonnage is
real: it comes off a base with a surplus and is only credited to the base it
reaches, so sinking a coaster destroys supplies rather than inconveniencing
nobody. Export sailings carry only their own produce and land no supplies at
all; a base is fed by `tick_logistics` and by coastal traffic, not by trade.

## 2. How often, and what it is worth

| | interval | cap afloat |
|---|---|---|
| export sailing, per harbour | 450–750 min (**≈2.4 a day**) | 12 laden, side-wide |
| coastal run | 420–900 min | 8, side-wide |
| supply run | 260–460 min | — |

Three rules do most of the balancing work and are easy to miss:

1. **A harbour can only have one cargo in flight at a time.** It will not
   send a second until the first has arrived or been sunk. So income is very
   nearly *linear in the number of producing harbours you hold*, and sinking
   a cargo does not just cost its value — it costs the voyage time too.
2. **A harbour that has just lost a cargo rests.** `Island.convoy_wait` holds
   it for another full sailing interval, so a raider sitting on a lane is not
   fed a fresh hull within the hour.
3. **The register, not the interval, is the real ceiling.** See below.

## 2a. The merchant register

Hulls are not conjured for each voyage. Each side has a register of bottoms
— `merchant_pool` — and every cargo at sea is holding one of them. A cargo
that lands puts its hull back on the register; a cargo that is sunk takes
its hull off for good.

| | |
|---|---|
| register a side can support | `MERCHANT_BASE` 7 + 1.4 a harbour, ceiling 24 |
| replacement, your yards | 2,700–4,100 min, faster the further behind you are |
| replacement, his yards | 1,800–2,600 min, same |
| what a replacement costs | `MERCHANT_REPLACEMENT_COST` 110 credits |

Three consequences worth understanding:

- **Taking ground raises the ceiling.** More harbours support more bottoms,
  so conquest buys carrying capacity as well as cargoes.
- **A sustained raiding campaign actually bites.** A side that loses hulls
  faster than its yards replace them carries less and less, whatever its
  harbours produce. In an eighteen-day test with no escorts at all, Blue's
  register fell from twelve bottoms to four and stayed there.
- **Supply runs draw on the same register.** Lose enough shipping and the
  forward bases stop being fed, which is how a beaten merchant marine loses
  a campaign rather than merely costing money.

## 2b. The two sides are not paid the same

`TRADE_SHARE` and `MATERIAL_SHARE` say what each side actually keeps out of a
landed cargo. Yours is **72% of the credits and 82% of the tonnage** the
harbour card quotes; his is all of it. It is a handicap in his favour that
costs him nothing, gives him no free hulls, and is felt most by a player who
does not escort.

Your treasury can also be **overdrawn**. A lost cargo is charged whatever is
in hand, down to `OVERDRAFT_LIMIT` (1,500 credits of debt), and nothing can
be ordered until the debt is worked off. His never goes below nothing: he
simply goes without. Spending the last credit before a raider finds your
shipping is no longer free.

Measured over 20 simulated days from a fresh campaign, both sides left to the
AI. These figures predate the resource retune below — the credit side is
unaffected by it, but the material line will now read higher for both sides:

```
convoys landed   trade 199   material 57   supply 69
convoys lost     trade  23   supply   9        (about a 10% loss rate)
Blue    4,232 credits from trade   +  2,016 passive   =  68% from shipping
Red     9,957 credits from trade   +  1,716 tons landed
```

Both sides open with the same establishment — `HOME_PORT_LADDER`, four
harbours rated 3 / 2 / 2 / 1. The level-3 one is the headquarters, which is
the only harbour either side can lay a warship down at on day one, and which
does not trade: the headquarters is where cargoes arrive, not where they
sail from. So each side trades out of a 2, a 2 and a 1 and nothing else
until it takes ground.

Red still out-earns Blue roughly two to one, because Red's hinterland is
richer, not because his harbours are better. That gap is the game: it is
closed by taking ground or by sinking Red's trade, and nothing else will
close it.

### What is on the map, and where

`SCARCE_OUTLETS` in `landform.py` puts a floor under the number of separate
harbours that can ship each material a yard cannot do without, filled out of
the commercial fields once the ordinary dealing is done. It counts
**contestable** outlets: a deposit on a side's own island is endowed by
`HOME_DEPOSITS` and does not pay towards the floor, or the two sides' home
ground would be quietly subtracted from what there is to fight over.

| | Iron | Oil | Rubber | Coal | Copper |
|---|---|---|---|---|---|
| Contestable outlets | 7 | 6 | 5 | 4 | 4 |
| On home ground | — | 1 each | 1 each | — | — |
| Tons in one of each hull | 460 | 370 | 48 | 55 | 54 |
| **Tons per outlet** | **66** | **46** | 7 | 14 | 14 |

Iron is 460 of the 1,017 tons in one of each hull, half again what oil is, so
it is the material that should have the most places to get it. It used to
have the fewest — five against oil's six, and before that two. Seven is the
honest ceiling on this map without taking an outlet off something else: only
nine ported provinces in the sector are highland or above, and iron, copper
and coal were all competing for them. Iron now also sits on forested hill
country, which is where the ore this sector actually shipped came from
(Surigao, Larap — lateritic, weathered, not quarried off alpine rock), and
that is what opened the two extra outlets.

Copper went from three outlets to four as a side effect: moving iron onto
forest released a highland port that copper could then take. Copper is only
54 tons a hull, so the fourth is for robustness — losing one outlet was a
third of your supply — rather than for volume.

Coal is the one still worth a look. It has four outlets but they sit on only
two islands, because the base deal places most fields before the spreading
tiebreak in the top-up ever runs. At 55 tons a hull it is low stakes, so it
is noted rather than fixed.

**Neither side is given iron at home.** Both home islands are jungle and
marsh throughout, so a range on either would be a lie about the ground, and
iron is the thing both sides have to take from somebody — which is the point
of it. The nearest neutral iron is 188 nm from Blue's headquarters and 281 nm
from Red's: a week's work, not an expedition, so the opening is a choice of
expansions with a clock on it rather than a forced march.

**Both sides are given oil at home**, at a harbour that is not the
headquarters — Manggar for Blue, Gane for Red — so it still has to come home
by sea and can still be cut.

The seven iron ranges divide usefully: Majene (188 nm) and Watampone (268)
are Blue's natural expansions, Maba (281) and Tarakan (336) are Red's, and
Biak (346 / 353) and Ransiki (387 / 388) are all but equidistant — ground
neither side can take cheaply and neither can ignore.

## 2c. What the army costs

Troops are bought out of the same two currencies as hulls, with one
difference: they also eat.

| | Credits | Food | Rubber | Iron | Oil |
|---|---|---|---|---|---|
| Infantry | 150 | 30 | 6 | — | — |
| Marines | 210 | 32 | 10 | — | — |
| Artillery | 260 | 24 | 12 | 30 | — |
| Armour | 340 | 26 | 18 | 45 | 30 |

**`FOOD_COST` is a one-off bill, not upkeep**, and it is payable in *either*
grain: the charge comes out of whichever of rice and wheat the side holds
more of and falls back on the other if that one runs short. Raising a
division costs you a harvest once and then costs nothing. An army that
drained food every day would turn every campaign into a logistics game,
which is a different game from this one.

This is what `FOOD = ('Rice', 'Wheat')` was declared for. Before the army,
rice fed the commercial trade and **wheat went into nothing whatever** — it
was shipped, counted, stockpiled and never spent. The army is the first and
only outlet for it.

**The opponent's two spenders share one treasury**, and before anything
arbitrated between them the yards took all of it. They are asked every
four hours and buy the first hull they can afford; the land staff will
not order a division it cannot pay for, so it never ordered one. Over a
measured twenty-day war the opponent's balance stayed between twenty and
two hundred and fifty credits throughout, twelve divisions were raised
in all, and after the opening its army never attacked anything again.
`ArmyCommand.ARMY_SHARE` now sets aside 160 credits for each division
the army is short of its establishment, capped at 620, and the yards may
not spend below that line. Transports are exempt — a transport is the
army's ship in all but which list it is bought from — and nothing is held
back from a side whose army is at establishment or has nowhere to raise
men. Raise `ARMY_SHARE` and the opponent fights on land at the expense of
the sea; drop it to zero and you have the old behaviour back.

The scale to hold onto: an infantry division is a destroyer's worth of
credits and an armoured one a light cruiser's. Armour is the only land unit
that touches oil, and at 30 tons it is a fifth of a battleship's bill — so a
mechanised campaign and a battle line genuinely compete for the same tankers,
which is the point of charging for it at all.

## 3. What to turn, and what each knob does

In rough order of how bluntly each one moves things.

**`INCOME`** — the floor, and the share of the economy that cannot be
interdicted. At 0.07 it is 23% of Blue's opening income and shrinks to
nothing as you take ground. Raise it and the game forgives a lost sea lane;
lower it and a bad fortnight is unrecoverable. I would not go below ~0.05.

**`TRADE_INTERVAL`** — tempo, and therefore *granularity*. Faster sailings
mean each loss hurts less but a blockade compounds faster, and there is
always something on the water to hunt. Slower sailings make every single
cargo a dramatic event, which sounds good and plays badly: it turns raiding
into a lottery. 450–750 is about the fastest that still leaves gaps in the
traffic for a raider to be *lucky*.

**`PORT_TRADE`** — total credit supply, and the reward gradient for
investment. The gaps between levels are what make Port works worth building:
at level 2→3 a cargo goes 62→92, which is +72 credits a day against a
180-credit, ten-day build. That pays back in under three days of trading, so
upgrading a safe harbour is currently close to automatic. If you want the
build queue to involve a real choice between hulls and harbours, either flatten
the upper end of this table or raise the cost of Port works.

**`TRADE_AFLOAT`** — diminishing returns on conquest. Low cap: the first few
harbours matter enormously and a wide empire adds nothing. High cap: territory
scales cleanly and a big map winner runs away with it. It now sits under the
merchant register, so it only shapes how the register is divided between
paying cargoes and coasters; the register is the ceiling.

**`MERCHANT_BASE` / `MERCHANT_PER_PORT` / `MERCHANT_MAX`** — how much
shipping exists at all, and how much of it conquest buys. **`MERCHANT_
REPLACEMENT`** is how fast a beaten merchant marine recovers, and is the
single strongest lever on whether commerce raiding decides campaigns or
merely annoys. Lengthen it and a fortnight of unescorted sailing can lose
the war; shorten it and escorting stops mattering.

**`CATALOG` build minutes** — how often the yards matter, and the one
figure here set by real time rather than by game balance. A simulated day
is about an hour of play and a campaign runs five or six days, so the
anchor is a **five-day battleship**: most of a session to wait for, with
time left to use her. Everything else keeps its historical ratio against
her (CA .57, CL .38, DD .24, AP .19, AK .14), and facilities sit a little
under a heavy cruiser. At the original figures — 21 days for a battleship
— a campaign was decided before anything a player ordered ever joined his
fleet, so the Build tab was scenery. The opponent's 0.7 multiplier is
applied on top, so he keeps the same edge at any scale.

**`TRADE_SHARE` / `MATERIAL_SHARE`** — the handicap. Lower Blue's figures to
make the player poorer without giving the opponent anything, which is the
cheapest difficulty lever here: it costs no hulls and no code. They were
.72 and .82 and are now .95 and 1.0, because the opponent's own behaviour
is supposed to be the difficulty: a staff that concentrates and commits is
a better source of pressure than a harbour that pays you less than the
card says it does. If the opponent is ever made passive again, this is the
first dial to turn back.

**`OVERDRAFT_LIMIT`** — how badly a run of convoy losses can set the player
back. Nought restores the old behaviour, where spending down to zero made
losses free.

**`MATERIAL_CARGO` / `MATERIAL_PER_LEVEL`** — the second currency, entirely
separate from credits. Material is a *hard* constraint where credits are a
soft one: no amount of money builds a battleship without 140 tons of oil. If
you want material to bite, cut these rather than cutting credits.

**`HOME_OUTPUT`** — the share of the *material* economy that cannot be
interdicted, the way `INCOME` is for credits. It was a flat 3.17 tons a day
of every material alike, 22 tons a day all told, which paid for a good deal
of the war without a hull putting to sea and handed a side as much wheat,
which feeds only the army, as iron, which goes into everything. It is now 6.5
tons a day, weighted the way the bills are. The test of the number is at the
bottom: with every lane cut, 30 days of it should build a destroyer's worth
of iron and nowhere near a battleship's. Raise it and a strangled side
recovers on its own; cut it and a lost sea lane is the end of the campaign.

**`SCARCE_OUTLETS` / `HOME_DEPOSITS`** — how many places there are worth
taking, and what each side starts with. Raising an entry does nothing unless
the sector has ground that will carry it: the top-up takes commercial fields
first and only then another material's, and never below that material's own
floor, so an unreachable number quietly does nothing rather than
cannibalising the map. Check what a change actually produced rather than
assuming it took.

**`COASTER_INTERVAL` / `COASTER_AFLOAT`** — pure texture. These change how
busy the sea looks and how much screening work there is, without changing
anyone's income by a credit. Turn them up if the map feels empty.

**Per-game dials already in the balance panel** — `tuning['trade_credits']`,
`blue_yield` / `red_yield`, `blue_money` / `red_money`, and
`difficulty['income']`. Use these to tune a single campaign without touching
the tables.

## 4. The shape I would aim for

A convoy-led economy is balanced when all four of these hold:

- **Passive income is under a quarter of the total at the start, and under a
  tenth by mid-campaign.** It is at 23% now and falls as you take ground.
- **Losing the sea for a week is survivable; losing it for a month is not.**
  At the present rates a total blockade costs Blue about 210 credits a day —
  roughly a destroyer a fortnight in deferred construction.
- **Each new producing harbour is worth about as much as the last**, until
  the afloat cap bites. That is what makes territory the thing you want.
- **Raiding and escorting are both worth doing.** The measured 10% loss rate
  is about right: high enough that an unescorted lane is visibly bleeding,
  low enough that you are not obliged to escort everything.

The lever I would reach for first if the campaign feels too poor is
`TRADE_INTERVAL`, not `PORT_TRADE` — more cargoes keeps the sea interesting,
where fatter cargoes just makes each one a coin flip.
