"""Material mixes and strategic capacity estimates for the fictional Atlas."""

from collections import Counter
from math import floor

import arms
from public_procurement import NAVAL


def market_recipe(row, fiber_mix):
    if row.get("market_recipe_revision") == "balanced":
        return row
    inputs = row.get("potential_inputs_tonnes_year", {})
    output = row.get("potential_output_tonnes_year", 0)
    product = row["commodity"]
    if product == "textiles" and inputs.get("silk", 0) > output * .035:
        # Preserve total mill capacity and fiber requirements. Only a small finishing line uses silk.
        silk = output * .035
        coarser = inputs["silk"] - silk
        inputs = {**inputs, "silk": silk, "cotton": inputs.get("cotton", 0) + coarser * fiber_mix,
                  "wool": inputs.get("wool", 0) + coarser * (1 - fiber_mix)}
    if product == "luxury":
        # Small specialty lines use high-value parcels alongside the broader luxury output.
        optional = {c: output * rate for c, rate in {"gold": .00012, "silver": .0015, "gems": .000036,
                                                    "pearls": .000006, "incense": .006, "silk": .011, "furs": .002}.items()}
        row = {**row, "optional_market_inputs": optional}
    return {**row, "potential_inputs_tonnes_year": inputs}


def readiness(economy, profiles, months):
    yards = {}
    for plant in economy["industries"]:
        if plant["commodity"] == "shipyard":
            yards.setdefault(plant["realm_id"], []).append({"city": plant["city"], "tier": plant["capacity_tier"],
                                                            "index": plant["capacity_index"]})
    output = {}
    for realm, profile in profiles.items():
        series = [month["goods"][realm] for month in months]
        yard_rows = sorted(yards.get(realm, []), key=lambda site: (-site["tier"], site["city"]))
        totals = Counter()
        factors = {}
        balanced = "final_shortage" in series[0]["steel"]
        weapons = ("military",) if "military" in series[0] else tuple(arms.GOODS)
        for c in ("steel", "machinery", "refined", *weapons, "textiles", "food"):
            rows = [m[c] for m in series]
            if balanced:
                need = sum(sum(row["needs"]) for row in rows)
                shortage = sum(row["final_shortage"] for row in rows)
            else:
                need = sum(sum(row["needs"]) + row["input_need"] for row in rows)
                shortage = sum(row["shortage"] for row in rows)
            totals[c] = round(sum(row["produced"] + row["arrived"] for row in rows))
            factors[c] = round(max(0, min(1, 1 - shortage / max(1, need))), 3) if need else 1
        finances = [month["realms"][realm] for month in months]
        public_revenue = sum(sum(value for key, value in f["ledger"].items() if key in
                                 {"direct_tax_received", "enterprise_tax_received", "export_duty_received", "import_tariff_received", "commercial_business_tax_received"})
                             for f in finances)
        bank = finances[-1]
        fx_headroom = bank["foreign_reserves"] + max(0, profile["credit_limit"] - bank["debt"])
        supply = min(factors[k] for k in ("steel", "machinery", "refined"))
        on_months = max(0, profile.get("mobilization_end", 12) - profile.get("mobilization_month", 1) + 1)
        mobilization = min(1, max(0, profile.get("mobilization", 0))) * on_months / 12
        naval_funding = public_revenue * (.16 + .13 * mobilization) + bank["cash"]["crown"] * .25
        funding_factor = min(1, naval_funding / max(1, profile["population"] * .18))
        yard_index = sum(row["index"] for row in yard_rows)
        heavy_slips = sum(row["tier"] >= 5 for row in yard_rows)
        light = yard_index * .34 * (0.45 + .55 * funding_factor) * supply
        min_years = NAVAL["capital"]["months"] / 12 if balanced else 2.8
        capital_years = round(min_years / ((.60 + .40 * funding_factor) * supply), 2) if heavy_slips and supply >= .25 and funding_factor >= .15 else None
        army_factors = {k: factors.get(k, 1) for k in ("military", "textiles", "food", "refined")}
        if balanced:
            for name, goods in (("military", weapons), ("textiles", ("textiles",)), ("refined", ("refined",))):
                worth = {c: arms.GOODS[c][1] if c in arms.GOODS else 1 for c in goods}
                force_need = sum(m[c]["needs"][2] * worth[c] for m in series for c in goods)
                army_factors[name] = round(sum(m[c]["use"][2] * worth[c] for m in series for c in goods) / force_need, 3) if force_need else 1
        actor = 2 if balanced else 0
        food = [(row[k]["use"][actor] + row[k].get("substituted", [0, 0, 0])[actor], row[k]["needs"][actor])
                for row in series for k in ("wheat", "rice", "fish", "livestock", "food")]
        army_factors["food"] = round(sum(a for a, _ in food) / max(1, sum(b for _, b in food)), 3)
        army_supply = min(army_factors.values())
        # These are strategic game estimates rather than hull engineering or operational plans.
        personnel_budget = public_revenue * (.22 + .12 * mobilization) + bank["cash"]["crown"] * .18
        army_funding = min(1, personnel_budget / max(1, profile["population"] * .24))
        annual_induction = floor(min(profile["population"] * .0035, max(profile["army"], profile["population"] * .00045) * .48) *
                                 army_supply * (0.48 + .52 * army_funding) * (1 + mobilization * .40) / 100) * 100
        military_finance=[f["military_finance"] for f in finances if "military_finance" in f]
        coverage={}
        for label in ("standing_force_payroll","forces_procurement","expanded_payroll"):
            due=sum(f.get(label+"_due",0) for f in military_finance)
            paid=sum(f.get(label+"_paid",0) for f in military_finance)
            if due:coverage[label]=min(1,paid/due)
        paid_sustain=min(coverage.get("standing_force_payroll",1),coverage.get("forces_procurement",1))
        sustain = floor(profile["army"] * min(army_supply,paid_sustain) / 100) * 100
        output[realm] = {"yards": yard_rows, "heavy_slips": heavy_slips, "capital_years": capital_years,
                         "standard_hulls_year": [floor(light * .72), floor(light * 1.18 + .5)],
                         "existing_army": profile["army"], "existing_fleet": profile["warships"],
                         "army_sustain_equivalent": sustain, "annual_induction": annual_induction,
                         "army_factors": army_factors, "naval_factors": {k: factors[k] for k in ("steel", "machinery", "refined")},
                         "inputs_available_year": totals, "public_revenue": round(public_revenue),
                         "naval_budget_estimate": round(naval_funding), "fx_headroom": round(fx_headroom),
                         **({"military_payment_coverage":coverage} if military_finance else {}),
                         "estimated": True}
    return output
