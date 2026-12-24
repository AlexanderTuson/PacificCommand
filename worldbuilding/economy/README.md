# Economy simulation

A month-by-month model of trade, industry, money, food, shipbuilding, rulers and relations for all 38 realms from 1942. It tests the game's rules; its results are not history.

- [Build log](README%20-%20Modern%20Economy.md): what is built, how it tested, what is still wrong, and every switch.
- [Living world plan](Living%20World%20-%20Plan.md): what comes next.
- [Warfighting economy](README%20-%20Warfighting.md): the earlier stage that set how navies and armies are paid for. Its rules are still in use.
- The other plans are the approved designs behind each stage. Roads and railways are only a brainstorm.
- `engine/`: the program and its inputs. The map itself is read from [`worldbuilding/atlas`](../atlas/README.md).

## Run

Needs Python with NumPy, SciPy and Shapely, plus Playwright with Chrome to read the map's terrain. From `engine`, once after a fresh download:

```powershell
python warfighting_lab.py prepare
```

Then run as many versions of the world as you like. Each number gives different luck:

```powershell
python many_worlds.py run --worlds 1-3 --years 10
```

Results stay on your computer; Git ignores them.
