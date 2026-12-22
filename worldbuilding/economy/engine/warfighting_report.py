"""Side-by-side comparison of warfighting_lab results. python warfighting_report.py NAME ... [--dir D] [--years 1942 1951]"""
import argparse, json
from pathlib import Path

# label, field, divisor, kind (sum over realms, or a ratio of two sums in percent)
ROWS = [("GDP, bn", "gdp", 1e9), ("Goods value added, bn", "goods_va", 1e9), ("Tax revenue, bn", "revenue", 1e9),
        ("Naval budget est., bn", "naval_budget", 1e9), ("Hulls/yr low", "hulls_low", 1), ("Hulls/yr high", "hulls_high", 1),
        ("Heavy slips", "heavy_slips", 1), ("Capital-ready realms", "capital_ready", 1), ("Army induction, m", "induction", 1e6),
        ("Army sustained, m", "sustain", 1e6), ("Warships", "warships", 1), ("Standing army, m", "army", 1e6),
        ("Base payroll paid, m", "$standing_force_payroll_paid", 1e6), ("Forces goods paid, bn", "$forces_procurement_paid", 1e9),
        ("Forces goods filled %", ("force_use", "force_need"), 100), ("Fuel gap %", ("fuel_short", "fuel_need"), 100),
        ("Food gap %", ("food_short", "food_need"), 100), ("Credit-stressed", "stressed", 1), ("External debt, bn", "debt", 1e9),
        ("Public loans, bn", "public_loans", 1e9), ("Household cash, bn", "cash_households", 1e9),
        ("Firm cash, bn", "cash_estates_firms", 1e9), ("Merchant cash, bn", "cash_merchants", 1e9),
        ("Treasury cash, bn", "cash_crown", 1e9), ("Local banks, bn", "cash_bank", 1e9), ("FX, bn", "fx", 1e9),
        ("Foreign bonds, bn", "foreign_bonds", 1e9), ("Arsenal value, m", "arsenal", 1e6)]
ROWS += [(c.replace("_", " ").capitalize() + ", m t", "out_" + c, 1e6) for c in
         ("steel", "fabricated_steel", "machinery", "machine_tools", "marine_engines", "military", "oil", "refined", "coal")]


ROWS += [(c.replace("_", " ").capitalize() + " capacity", "cap_" + c, 1e6) for c in ("machine_tools", "marine_engines", "military", "refined")]


def total(rows, field, divisor):
    if isinstance(field, tuple):
        a, b = (sum(r.get(k, 0) for r in rows.values()) for k in field)
        return 100 * a / b if b else 0
    return sum(r.get(field, 0) for r in rows.values()) / divisor


def main():
    a = argparse.ArgumentParser()
    a.add_argument("names", nargs="+")
    a.add_argument("--dir", type=Path, default=Path(__file__).resolve().parent / "Warfighting Test")
    a.add_argument("--years", nargs="*")
    a = a.parse_args()
    runs = [json.loads((a.dir / f"{n}.json").read_text(encoding="utf8")) for n in a.names]
    last = min(max(r["years"]) for r in runs)
    first = min(runs[0]["years"])
    years = a.years or [first, last]
    print(f"{'':24}" + "".join(f"{n[:9] + ' ' + y[2:]:>13}" for n in a.names for y in years) + f"   (index {last}/{first}=100)")
    for label, field, divisor in ROWS:
        values = [[total(r["years"][y], field, divisor) for y in years] for r in runs]
        if not any(map(any, values)):
            continue
        index = " ".join(f"{100 * v[-1] / v[0]:6.0f}" if v[0] and "%" not in label else "     -" for v in values)
        print(f"{label:24}" + "".join(f"{x:13.3f}" for v in values for x in v) + "   " + index)
    for n, r in zip(a.names, runs):
        done = {}
        for row in r["years"][last].values():
            for k, v in row.items():
                if k.startswith("done_"):
                    kind = k[5:].split(":")[0]
                    done[kind] = done.get(kind, 0) + int(v)
        print(n, "projects", done)


if __name__ == "__main__":
    main()
