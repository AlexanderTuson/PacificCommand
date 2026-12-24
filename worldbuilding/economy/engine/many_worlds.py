"""Run the same 1942 world many times with different luck, and compare the histories.

  python many_worlds.py run --worlds 1-6 --years 10 --level normal    runs worlds 1 to 6, three at a time
  python many_worlds.py run --worlds 1-3 --script my_levers.json      the same, with crowns pulling the levers listed in that file
  python many_worlds.py report                                        writes the histories and the comparison page again

A script is a list of rows such as {"month": 13, "nation": "Ner", "lever": "ban good", "target": "Zhaoren", "good": "coal"}; see levers.py.
Its worlds go into a folder of their own, named after the script. The calm world they are compared with pulls no levers.

Results go into the folder "Many Worlds": one short history for each world and "Comparison.md". A world that is
already finished is not run again, so a stopped batch can be continued with the same command.
"""
import argparse
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "Many Worlds"
STEPS = "fold materials ports farms fertilizer people industry resources modern_goods arms luxuries new_works".split()
ECONOMY = ("circulation foreign_bonds contracts industry yards exports payrolls recycle lifeline licensing gold currency war_debts prices sellers families "
           "factories wages investors careful scale docks uses pacts war fashions lenders defaults means posted insurance war_risks dredging release").split()
LIVING = ["luck", "dynasties", "relations", "levers", "rulers"]
TOLD = {"new ruler", "disputed succession", "new dynasty", "heir dies", "wedding", "royal wedding", "war", "peace", "status", "find", "running out",
        "epidemic", "storms", "country", "default", "deal", "bank failure", "insurer failure", "lever", "settlement", "lever ends", "refused", "strikes", "gives way"}   # what goes into a history


def one(name, number, years, level, cache, out, script=None):
    """One world, in its own process."""
    import warfighting_lab as lab
    scenario = lab.scenario
    lab.scenario = lambda stage, usual: scenario(stage, max(usual, years))
    features = ECONOMY + (LIVING if level != "off" else [])
    acts = json.loads(script.read_text(encoding="utf-8-sig")) if script and level != "off" else []
    lab.run(name, cache, out, 2, features, years * 12, "approved", {"world_number": number, "luck_level": level, "levers": acts}, world=STEPS)


SMALL = {"visit", "schools", "health", "housing", "reserve", "preferred supplier", "interest rate"}      # too ordinary for a history


def numbers(text):
    out = []
    for part in text.split(","):
        a, _, b = part.partition("-")
        out += range(int(a), int(b or a) + 1)
    return out


def finished(path, years):
    return path.exists() and len(json.loads(path.read_text(encoding="utf8"))["years"]) >= years


def batch(worlds, years, level, cache, out, parallel, script=None):
    out.mkdir(parents=True, exist_ok=True)
    waiting = [("calm-base", 0, "off")] + [(f"world-{n}", n, level) for n in worlds]
    waiting = [row for row in waiting if not finished(out / f"{row[0]}.json", years)]
    running = []
    while waiting or running:
        while waiting and len(running) < parallel:
            name, number, how = waiting.pop(0)
            log = open(out / f"{name}.log", "w", encoding="utf8")
            job = subprocess.Popen([sys.executable, __file__, "one", "--name", name, "--worlds", str(number), "--years", str(years), "--level", how,
                                    "--cache", str(cache), "--out", str(out), *(["--script", str(script)] if script else [])], stdout=log, stderr=log)
            running.append((name, job, log))
        name, job, log = running[0]
        try:
            job.wait(5)
        except subprocess.TimeoutExpired:
            pass
        for row in [x for x in running if x[1].poll() is not None]:
            running.remove(row)
            row[2].close()
            print(row[0], "finished" if row[1].returncode == 0 else f"FAILED, see {row[0]}.log", flush=True)


# ---- reports

def events(w):
    """Everything worth telling, in order: (year, month, kind, text)."""
    names, rows = w["names"], []
    for y, b in w.get("business", {}).items():
        for part in ("luck", "dynasties", "relations", "levers"):
            rows += [(e["month"], "small act" if e["what"] == "lever" and e["lever"] in SMALL else e["what"], e["text"] + (f" ({e['why']})" if e.get("why") else ""))
                     for e in b.get(part, {}).get("events", [])]
        for e in b.get("banks", {}).get("defaults", {}).get("events", []):
            text = {"default": "stops paying its debts", "deal": "makes a deal with its lenders", "bank failure": "sees its banks fail"}[e["what"]]
            rows.append((e["month"], e["what"], f"{names[e['nation']]} {text}"))
        for e in b.get("insurance", {}).get("events", []):
            rows.append((e["month"], e["what"], f"The insurers of {names[e['nation']]} cannot pay"))
    return [(1942 + (n - 1) // 12, (n - 1) % 12 + 1, what, text) for n, what, text in sorted(rows)]


def history(w):
    lines = [f"# World {w['changes'].get('world_number')}", "", f"Luck: {w['changes'].get('luck_level')}. Events of note only.", ""]
    year = None
    for y, _, what, text in events(w):
        if what in TOLD:
            if y != year:
                lines += ["", f"## {y}", ""]
                year = y
            lines.append(f"- {text}.")
    return "\n".join(lines) + "\n"


def total(w, y, k):
    return sum(row.get(k, 0) or 0 for row in w["years"][y].values())


def measures(w, base):
    """The health of one world against the calm one."""
    last = sorted(w["years"])[-1]
    share = lambda y: 100 * total(w, y, "food_short") / max(1, total(w, y, "food_need"))
    told = Counter(what for _, _, what, _ in events(w))
    acts = {}
    for b in w["business"].values():
        for key, q in b.get("rulers", {}).get("choices", {}).items():
            r, lever = key.split("|")
            acts.setdefault(r, Counter())[lever] += q
    gdp = {r: row["gdp"] / base["years"][last][r]["gdp"] - 1 for r, row in w["years"][last].items()}
    return {"output": total(w, last, "gdp") / total(base, last, "gdp") - 1, "acts": acts, "hunger": max(share(y) for y in w["years"]), "last_hunger": share(last), "told": told,
            "gdp": gdp, "status": w["business"][last].get("relations", {}).get("count", {}), "average": w["business"][last].get("relations", {}).get("average", 0)}


def report(out):
    base = json.loads((out / "calm-base.json").read_text(encoding="utf8"))
    worlds = {p.stem: json.loads(p.read_text(encoding="utf8")) for p in sorted(out.glob("world-*.json"), key=lambda p: int(p.stem.split("-")[1]))}
    years = min(len(w["years"]) for w in [base, *worlds.values()])
    for w in [base, *worlds.values()]:
        w["years"] = {y: w["years"][y] for y in sorted(w["years"])[:years]}
        w["business"] = {y: b for y, b in w["business"].items() if y in w["years"]}
    names, rows = base["names"], {}
    for name, w in worlds.items():
        (out / f"{name} history.md").write_text(history(w), encoding="utf8")
        rows[name] = measures(w, base)
    lines = ["# Many worlds compared", "", f"{len(rows)} worlds, {years} years each. Output is compared with the same years without luck, families, changing relationships or rulers who act.", "",
             "| World | World output | Worst year of hunger | Hunger at the end | New rulers | Disputed thrones | Royal matches abroad | Defaults | Wars |", "|---|---|---|---|---|---|---|---|---|"]
    for name, q in rows.items():
        t = q["told"]
        lines.append(f"| {name.split('-')[1]} | {100 * q['output']:+.1f}% | {q['hunger']:.2f}% | {q['last_hunger']:.2f}% | {t['new ruler'] + t['disputed succession'] + t['new dynasty']} | "
                     f"{t['disputed succession'] + t['new dynasty']} | {t['royal wedding']} | {t['default']} | {t['war']} |")
    lines += ["", f"Average world output: **{100 * sum(q['output'] for q in rows.values()) / len(rows):+.1f}%**. The calm world's worst year of hunger: "
              f"{max(100 * total(base, y, 'food_short') / max(1, total(base, y, 'food_need')) for y in base['years']):.2f}%.",
              "", "## How each nation fared", "", "Output in the last year against the calm world.", "", "| Nation | Average | Worst world | Best world |", "|---|---|---|---|"]
    for r in sorted(names, key=lambda r: -sum(q["gdp"][r] for q in rows.values())):
        g = [100 * q["gdp"][r] for q in rows.values()]
        lines.append(f"| {names[r]} | {sum(g) / len(g):+.1f}% | {min(g):+.1f}% | {max(g):+.1f}% |")
    lines += ["", "## Relationships at the end", "", "| World | Trading partners | Neutral | Rivals | Open enemies | Allies | Average score |", "|---|---|---|---|---|---|---|"]
    for name, q in rows.items():
        s = q["status"]
        lines.append(f"| {name.split('-')[1]} | {s.get('trade', 0)} | {s.get('neutral', 0)} | {s.get('rival', 0)} | {s.get('hostile', 0)} | {s.get('allied', 0)} | {q['average']:+.2f} |")
    if any(q["acts"] for q in rows.values()):
        lines += what_rulers_did(names, rows, years)
    (out / "Comparison.md").write_text("\n".join(lines) + "\n", encoding="utf8")
    print("\n".join(lines))


def what_rulers_did(names, rows, years):
    from rulers import AGAINST
    used, by, hard = Counter(), Counter(), Counter()
    for q in rows.values():
        for r, t in q["acts"].items():
            used.update(t)
            by[r] += sum(t.values())
            hard[r] += sum(t[x] for x in AGAINST)
    n = len(rows)
    lines = ["", "## What rulers did", "", f"In {years} years, for each world on average.", "", "| Lever | Times |", "|---|---|"]
    lines += [f"| {lever.capitalize()} | {q / n:.1f} |" for lever, q in used.most_common()]
    lines += ["", "| Nation | Acts | Of them against another nation |", "|---|---|---|"]
    return lines + [f"| {names[r]} | {q / n:.1f} | {hard[r] / n:.1f} |" for r, q in by.most_common()]


def main():
    a = argparse.ArgumentParser()
    a.add_argument("action", choices=("run", "report", "one"))
    a.add_argument("--worlds", default="1-6")
    a.add_argument("--years", type=int, default=10)
    a.add_argument("--level", choices=("off", "calm", "normal", "wild"), default="normal")
    a.add_argument("--parallel", type=int, default=3)
    a.add_argument("--cache", type=Path, default=HERE / "Warfighting Test" / "network.pickle")
    a.add_argument("--out", type=Path, default=OUT)
    a.add_argument("--name")
    a.add_argument("--script", type=Path)
    a = a.parse_args()
    if a.action == "one":
        return one(a.name, int(a.worlds), a.years, a.level, a.cache, a.out, a.script)
    if a.script and a.level == "off":
        raise SystemExit("Levers need a living world: use --level calm, normal or wild")
    if a.script and a.out == OUT:
        a.out = OUT / a.script.stem
    if a.action == "run":
        batch(numbers(a.worlds), a.years, a.level, a.cache, a.out, a.parallel, a.script)
    report(a.out)


if __name__ == "__main__":
    main()
