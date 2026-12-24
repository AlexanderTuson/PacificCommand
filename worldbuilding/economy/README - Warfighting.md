# Warfighting economy, 1942–1951

**This is an earlier stage.** Its rules are still in use, but the later [build log](README%20-%20Modern%20Economy.md) replaces these results.

This continues ChatGPT's fiscal and electricity reforms. The aim is nations that stay able to build fleets and keep armies, without free money or goods.

All figures below are **tested results**: ten simulated years with the approved 868-ship fleets, unless marked otherwise. They test the rules; they are not history.

## Results in 1951

| | Original rules | ChatGPT stages 1–2 | Full package | Original rules, 1942 |
|---|---|---|---|---|
| Tax income, bn | 4.7 | 4.2 | **8.2** | 9.4 |
| Naval budget estimate, bn | 0.78 | 0.70 | **1.39** | 1.56 |
| Hulls a year | 40–89 | 41–87 | **84–165** | 54–106 |
| Heavy slips | 8 | 8 | **18** | 8 |
| Army induction, m | 0.83 | 1.24 | **2.29** | 2.33 |
| Army that can be sustained, m | 1.8 | 2.1 | **4.8** | 4.9 |
| Fuel shortage | 29% | 24% | **10%** | 8% |
| Food shortage | 4.5% | 3.5% | **0.5%** | 0.1% |
| Warships afloat | 872 | 869 | **1,084** | 870 |
| GDP, bn | 112 | 114 | **121** | 99 |

Naval budget, hulls, induction and sustained army are the engine's capacity estimates. Warships afloat counts ships actually paid for and finished; no old ships retire.

## Causes found

1. **Exports shut down by accident.** Any small government order for steel, fuel or machinery made a nation stop exporting that good. World steel exports fell to almost nothing within months.
2. **Money drained out of importing nations.** All nations share one fixed pool of money. Importers spent the cash that pays wages at home, while savers in surplus nations left theirs idle.
3. **Investment ignored idle plants.** Refineries ran full while new money enlarged machine-tool and steel-fabrication lines that were mostly idle.
4. **Heavy-slip projects never finished.** They took planning places and were then refused as too expensive.
5. **Paying soldiers first was not enough.** ChatGPT's stage 1 does get base pay to about 100%, but tax income still halves.

## Switches

Set `warfighting_reform_stage` to 1 or 2, then list `warfighting_features`. With stage 0 and no features the original results are unchanged (36 months compared field by field).

| Switch | What it does | 1951 result if left out |
|---|---|---|
| `exports` | A nation with a real surplus keeps selling it. Arms inputs load before bulk cement. | Fuel shortage 26%, induction 0.37 m |
| `circulation` | Service businesses pay realized profit to owners each month, and owners pay income tax on it. | Tax income 7.0 bn |
| `foreign_bonds` | Savers in surplus nations lend to short treasuries. Never to rivals or enemies. Capped at seven months of national service output. | Tax income 4.9 bn, 14 nations credit-stressed |
| `contracts` | Rolling ship, recruit and arsenal orders sized by tax income and national strategy. A mobilized nation draws on its arsenal. | 869 ships, hulls 52–99 |
| `industry` | Investment goes to industries running full, including refineries. | Fuel shortage 16%, induction 1.76 m |
| `yards` | Large yards have several berths. Yard work has its own yearly plan. Finished slip projects always improve a yard or add a slip. | 8 heavy slips |

`yards` adds slips but not general hull capacity: without it the hull estimate is about the same (91–168).

Three other ideas were tested for three to ten years and removed because they changed almost nothing: returning bank interest to members, home war bonds, and making importers use credit earlier.

The numbers to adjust are at the top of `engine/warfighting_reform.py`: how much of tax income each strategy spends, how it is split between ships, recruits and arsenals, and yard prices.

## War test

Varmeya and Chavaran fully mobilized against each other from January to December 1946.

| 1946 | Stages 1–2 | Full package |
|---|---|---|
| Varmeya: fuel shortage / hulls a year | 30% / 4–7 | 3% / 6–10 |
| Chavaran: fuel shortage / hulls a year | 22% / 5–8 | 3% / 8–13 |

This tests supply and money only. There are no battle losses, blockades or damage.

## What is still wrong

- **Several great powers still go broke, only later.** By 1951 tax income is down 78–92% in Navarisse, Varmeya, Chavaran, Samarvan, Talumara and Seyakara. Foreign borrowing reaches 19 bn worldwide and some nations hit their limit.
- The likely cause is the shared fixed money: a trade deficit removes the cash that pays wages at home. Separate national currencies would address it, but this is a prediction, not a test, and it changes the rule that money is never created.
- ChatGPT's targets for tax income (120) and naval budget (140) are missed: both reach 72, with the package's own 1942 as 100. Induction reaches 100 against 125. Hull capacity reaches 136–140 against 145. Heavy slips meet their target (18).
- Marine-engine output halves because few are ordered; the capacity is there but mostly idle.
- Fleet growth is uneven: Nurakai goes from 54 to 132 ships, helped by no retirement of old ships.

## Run it

From `engine`:

```powershell
python warfighting_lab.py prepare
```

```powershell
python warfighting_lab.py run final --stage 2 --features exports circulation foreign_bonds contracts industry yards
```

```powershell
python warfighting_report.py final
```

Add `--war Varmeya Chavaran 49 60` for a war test, or `--fleets original` for the old fleets. Ten years takes about four minutes once sea and land routes are stored; the first run is slower. Unit tests: `python test_warfighting.py`.
