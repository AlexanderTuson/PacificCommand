# Economy simulation

A month-by-month model of trade, industry, money, food, shipbuilding and recruitment for all 38 realms, 1942–1951.

**Status:** the results here were made with the old fleets (47 battleships, 619 warships). The approved fleets are now 868 warships, so the simulation needs a rerun. They are a peaceful test of the game's rules, not history.

- `outputs/` — the last scenario, results, country report and resource changes. Start with `Military Industrial Results.md`.
- `engine/` — the program and the inputs it needs. Keep `engine` and `outputs` side by side; the program reads from both.
- The other documents explain trade routes, markets and planned roads and railways.

## Run

Needs Python with NumPy, SciPy, Shapely and Playwright, plus Chrome. From `engine`:

```powershell
python run_military_industrial.py revised
```

```powershell
python military_report.py "Military Industrial Revised Campaign"
```

Each full run writes tens of megabytes of yearly records into `engine`. Git ignores those folders.

Some scripts used only to build earlier test versions were left out, along with the large yearly records from past runs.
