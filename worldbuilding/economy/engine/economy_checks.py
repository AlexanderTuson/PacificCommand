"""Compare a ten-year run with the yardstick and say plainly what got better or worse.

  python economy_checks.py NAME [--against yardstick] [--same]

--same only asks whether two runs are identical. Otherwise the stage 2 pass marks are checked.
"""
import argparse, json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
FAILING = ("Navarisse", "Varmeya", "Chavaran", "Samarvan", "Talumara", "Seyakara")
# Industries with fewer makers than this, or a leader above 30%, break the approved rivalry rules.
RIVALRY = ("steel", "machinery", "chemicals", "consumer", "textiles", "refined", "fertilizer", "cement", "paper",
           "aluminum", "military", "tanks", "artillery", "ammunition", "small_arms", "food")


def load(name, folders):
    for folder in folders:
        path = Path(folder) / f"{name}.json"
        if path.is_file():
            return json.loads(path.read_text(encoding="utf8"))
    raise SystemExit(f"No saved run called {name}")


def world(run, year):
    t = Counter()
    for row in run["years"][year].values():
        t.update({k: v for k, v in row.items() if not k.startswith("$")})
    cash = [k for k in t if k.startswith("cash_")]
    t["held"] = sum(t[k] for k in cash) + t["fx"]
    return t


def concentration(run, year):
    """For each industry: the leader's share, the top three's share and makers with at least 2%."""
    rows = {}
    for c in RIVALRY:
        made = sorted((v[0] for v in run["goods"][year].get(c, {}).values()), reverse=True)
        total = sum(made)
        if total:
            rows[c] = made[0] / total, sum(made[:3]) / total, sum(q / total >= .02 for q in made)
    return rows


def good_short(run, year):
    out = {}
    for c, rows in run["goods"][year].items():
        need = sum(v[1] for v in rows.values())
        if need:
            out[c] = sum(v[2] for v in rows.values()) / need
    return out


def same(a, b):
    """First difference between two runs, or None. Only years and fields both runs recorded are compared."""
    for year in sorted(set(a["years"]) & set(b["years"])):
        for r, row in a["years"][year].items():
            other = b["years"][year][r]
            for k in row.keys() & other.keys():
                if row[k] != other[k]:
                    return f"{year} {a['names'][r]} {k}: {row[k]} against {other[k]}"
    return None


def months_owed(row):
    """Foreign debt in months of service output, the measure lenders use. The most a nation can owe is about ten."""
    return pct(row.get("foreign_bonds", 0) + row.get("stability_loans", 0) + row.get("debt", 0) + row.get("war_debt", 0) + row.get("bank_loans", 0), row["services"] / 12)


def climbing(run):
    """Nations owing over three months whose debt rose by more than half a month in each of the last two three-year spans."""
    years = sorted(run["years"])[-7::3]
    if len(years) < 3:
        return {}
    out = {}
    for r, name in run["names"].items():
        a, b, c = (months_owed(run["years"][y][r]) for y in years)
        if c > 3 and b - a > .5 and c - b > .5:
            out[name] = a, b, c
    return out


def pct(part, whole):
    return part / whole if whole else 0


def report(run, old):
    first, last = min(run["years"]), max(run["years"])
    ids = {v: k for k, v in run["names"].items()}
    then, now, was = world(run, first), world(run, last), world(old, last)
    opening = world(old, min(old["years"]))
    print(f"{run['name']} against {old['name']}, {last}\n")
    print(f"{'':28s}{'1942 before':>12s}{'before':>10s}{'now':>10s}")
    for label, f in (("GDP, bn", lambda t: t["gdp"] / 1e9), ("Tax income, bn", lambda t: t["revenue"] / 1e9),
                     ("Food shortage, %", lambda t: 100 * pct(t["food_short"], t["food_need"])),
                     ("Fuel shortage, %", lambda t: 100 * pct(t["fuel_short"], t["fuel_need"])),
                     ("Money held by nations, bn", lambda t: t["held"] / 1e9), ("Trade debt, bn", lambda t: t["debt"] / 1e9),
                     ("Foreign bonds, bn", lambda t: t["foreign_bonds"] / 1e9),
                     ("Stability loans, bn", lambda t: t["stability_loans"] / 1e9),
                     ("Nations at credit limit", lambda t: t["stressed"]), ("Army induction, m", lambda t: t["induction"] / 1e6),
                     ("Naval budget, bn", lambda t: t["naval_budget"] / 1e9), ("Warships", lambda t: t["warships"])):
        print(f"{label:28s}{f(opening):12.2f}{f(was):10.2f}{f(now):10.2f}")
    print("\nTax income kept since 1942 (year end nation by nation, before -> now)")
    kept, broke = {}, {"before": 0, "now": 0}
    for name in sorted(ids):
        r = ids[name]
        start = old["years"][min(old["years"])][r]["revenue"]
        a, b = pct(old["years"][last][r]["revenue"], start), pct(run["years"][last][r]["revenue"], start)
        kept[name] = b
        broke["before"] += a < .6
        broke["now"] += b < .6
        if a < .6 or b < .6 or name in FAILING:
            print(f"  {name:12s}{a:6.0%} ->{b:6.0%}")
    tests = [("Food shortage under 0.5%", pct(now["food_short"], now["food_need"]) < .005),
             ("Fuel shortage no worse than before", pct(now["fuel_short"], now["fuel_need"]) <= pct(was["fuel_short"], was["fuel_need"]) + .002),
             ("The six failing powers keep 60% of tax income", all(kept[n] >= .6 for n in FAILING)),
             ("Fewer nations lose 40% of tax income", broke["now"] < broke["before"]),
             ("No nation newly falls below 60%", all(kept[n] >= .6 or pct(old["years"][last][ids[n]]["revenue"], old["years"][min(old["years"])][ids[n]]["revenue"]) < .6 for n in kept)),
             ("World output not lower", now["gdp"] >= was["gdp"] * .995)]
    rising = climbing(run)
    tests.append(("No nation's debt keeps climbing", not rising))
    print("\nDebt still climbing, months of service output over the last six years:",
          ", ".join(f"{n} {a:.1f}, {b:.1f}, {c:.1f}" for n, (a, b, c) in sorted(rising.items(), key=lambda t: -t[1][2])) or "none")
    print(f"\nNations below 60%: {broke['before']} before, {broke['now']} now")
    if "goods" in run and "goods" in old and last in old["goods"]:
        a, b = good_short(old, last), good_short(run, last)
        worse = {c: (a.get(c, 0), v) for c, v in b.items() if v > a.get(c, 0) + .03}
        print("Goods at least 3 points shorter:", ", ".join(f"{c} {x:.0%}->{y:.0%}" for c, (x, y) in sorted(worse.items(), key=lambda t: t[1][0] - t[1][1])[:12]) or "none")
        print("Industries breaking the rivalry rules:", ", ".join(f"{c} (leader {s[0]:.0%}, top three {s[1]:.0%}, {s[2]} makers)" for c, s in concentration(run, last).items() if s[0] > .30 or s[1] > .60 or s[2] < 6) or "none")
    print()
    for label, passed in tests:
        print("PASS" if passed else "FAIL", label)
    return all(p for _, p in tests)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("name")
    a.add_argument("--against", default="yardstick")
    a.add_argument("--same", action="store_true")
    a.add_argument("--folder", default=None, help="another folder of saved runs to look in first")
    a = a.parse_args()
    folders = [f for f in (a.folder, HERE / "Warfighting Test") if f]
    run, old = load(a.name, folders), load(a.against, folders)
    if a.same:
        found = same(run, old)
        print(f"Different: {found}" if found else f"Identical: {a.name} and {a.against}")
        raise SystemExit(bool(found))
    raise SystemExit(0 if report(run, old) else 1)


if __name__ == "__main__":
    main()
