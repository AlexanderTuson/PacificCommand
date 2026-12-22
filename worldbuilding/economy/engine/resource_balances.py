"""Finite-input manufacturing and indicative 1942 trade in milli-tonnes."""

from collections import defaultdict
from itertools import permutations
from math import dist, floor


# Main processing materials make additional goods in the subsequent stages.
# All factories in the same stage share scarce inputs proportionally.
STAGES = (
    {"aluminum", "cement", "chemicals", "refined", "steel", "food"},
    {"ceramics", "fertilizer", "machinery", "paper", "textiles"},
    {"consumer", "luxury", "military"},
)
SCALE = 1000
CIVILIAN_PRIORITY = 1.15
RECIPES = {
    "food": {
        "rice": ("Rice mill", 1.18, {}),
        "wheat": ("Flour mill", 1.23, {}),
        "fish": ("Fish curing and canning", 1.33, {"salt": .06}),
        "fruit": ("Fruit drying and preserves", 1.45, {"sugar": .07}),
        "livestock": ("Meat and dairy processing", 1.25, {}),
    },
    "textiles": {
        "cotton": ("Cotton mills", 1.13, {"chemicals": .045}),
        "wool": ("Woolen mills", 1.25, {"chemicals": .04}),
        "silk": ("Silk spinning and finishing", 1.14, {"chemicals": .055}),
    },
}


def units(tonnes):
    return round((tonnes or 0) * SCALE)


def tonnes(amount):
    return amount / SCALE


def specialize(industries, raw, province_supply, demand):
    """Use the local supply mix to distinguish mills from canneries and dairies."""
    assigned = defaultdict(int)
    for row in sorted(industries, key=lambda r: (-units(r["output_tonnes_year"]), r["id"])):
        recipes = RECIPES.get(row["commodity"])
        if not recipes:
            yield row
            continue
        realm, province = row["realm_id"], row["province_id"]
        capacity = row["output_tonnes_year"]

        def support(commodity):
            _, ratio, _ = recipes[commodity]
            local = province_supply[province, commodity]
            national = raw[realm, commodity]
            surplus = max(0, national - demand.get((realm, commodity), 0))
            prior_use = assigned[realm, commodity]
            return (2.6 * local + .65 * surplus + .14 * national - .75 * prior_use) / ratio

        primary = max(recipes, key=support)
        name, ratio, ancillary = recipes[primary]
        assigned[realm, primary] += units(capacity * ratio)
        yield {
            **row, "industry_specialty": name,
            "legacy_inputs_tonnes_year": row["inputs_tonnes_year"],
            "inputs_tonnes_year": {
                primary: round(capacity * ratio, 3),
                **{commodity: round(capacity * amount, 3) for commodity, amount in ancillary.items()},
            },
        }


def estimate_industry(industries, raw, demand):
    supply = defaultdict(int)
    domestic = defaultdict(int)
    for (_, commodity), value in raw.items():
        supply[commodity] += value
    for (_, commodity), value in demand.items():
        domestic[commodity] += value

    used = defaultdict(int)
    produced = defaultdict(int)
    active = {}
    for stage in STAGES:
        batch = [row for row in industries if row["commodity"] in stage]
        need = defaultdict(int)
        for row in batch:
            for commodity, amount in row["inputs_tonnes_year"].items():
                need[commodity] += units(amount)
        scale = {}
        for commodity, total in need.items():
            available = max(0, supply[commodity] - used[commodity])
            public = domestic[commodity]
            # Share a shortage with public demand instead of closing every
            # processor below a single reserve cutoff. A real lack of an
            # input can still close an affected plant.
            if not total or available >= public + total:
                scale[commodity] = 1
            else:
                scale[commodity] = available / (total + CIVILIAN_PRIORITY * public)
        for row in batch:
            inputs = row["inputs_tonnes_year"]
            factor = min((scale[c] for c, value in inputs.items() if value > 0), default=1)
            actual = {commodity: floor(units(amount) * factor) for commodity, amount in inputs.items()}
            output = floor(units(row["output_tonnes_year"]) * factor)
            for commodity, amount in actual.items():
                used[commodity] += amount
            produced[row["realm_id"], row["commodity"]] += output
            active[row["id"]] = {
                **row, "output_tonnes_year": tonnes(output),
                "potential_output_tonnes_year": row["output_tonnes_year"],
                "inputs_tonnes_year": {commodity: tonnes(amount) for commodity, amount in actual.items()},
                "potential_inputs_tonnes_year": inputs,
                "capacity_used": round(factor, 6),
                "limited_by": [c for c in inputs if inputs[c] > 0 and scale[c] < 1 and abs(scale[c] - factor) < .0001],
            }
        # No factory may consume the modeled output of another factory in
        # its own stage. Stage output becomes available for the next stage.
        for row in batch:
            supply[row["commodity"]] += units(active[row["id"]]["output_tonnes_year"])
    for row in industries:
        if row["id"] not in active:
            if row["commodity"] != "shipyard":
                raise ValueError(f"Unknown industrial commodity {row['commodity']}.")
            active[row["id"]] = row
    return [active[row["id"]] for row in industries], produced


def rebalance(baseline, distribution):
    catalog = distribution["catalog"]
    realms = {n["id"]: n for n in distribution["nations"]}
    domestic = {
        (row["realm_id"], row["commodity"]): units(row["civilian_and_public_demand_tonnes_year"])
        for row in baseline["balances"]
    }
    raw = defaultdict(int)
    province_supply = defaultdict(int)
    for row in distribution["sites"]:
        if row["status"] != "operating":
            continue
        products = row.get("products_tonnes_year", {row["commodity"]: row["production_tonnes_year"]})
        for commodity, amount in products.items():
            raw[row["realm_id"], commodity] += units(amount)
            province_supply[row["province_id"], commodity] += units(amount)

    plants = list(specialize(distribution["industries"], raw, province_supply, domestic))
    industries, industrial_output = estimate_industry(plants, raw, domestic)
    industrial_need = defaultdict(int)
    for row in industries:
        for commodity, amount in row["inputs_tonnes_year"].items():
            industrial_need[row["realm_id"], commodity] += units(amount)
    pairs = sorted(permutations(realms, 2), key=lambda pair: (
        dist(realms[pair[0]]["trade_anchor"], realms[pair[1]]["trade_anchor"]), *pair,
    ))
    balances, flows = [], []
    for commodity in catalog:
        if commodity == "shipyard":
            continue
        output = {realm: raw[realm, commodity] + industrial_output[realm, commodity] for realm in realms}
        surplus = dict(output)
        shipments = defaultdict(int)

        def meet_demand(needs):
            short = {}
            for realm in realms:
                landed = min(needs[realm], surplus[realm])
                short[realm] = needs[realm] - landed
                surplus[realm] -= landed
            for source, destination in pairs:
                shipped = min(surplus[source], short[destination])
                if shipped:
                    surplus[source] -= shipped
                    short[destination] -= shipped
                    shipments[source, destination] += shipped
            return short

        input_demand = {realm: industrial_need[realm, commodity] for realm in realms}
        local_demand = {realm: domestic.get((realm, commodity), 0) for realm in realms}
        if any(meet_demand(input_demand).values()):
            raise ValueError(f"Industry exceeds available {commodity} after trade.")
        short = meet_demand(local_demand)
        arrivals, departures = defaultdict(int), defaultdict(int)
        for (source, destination), shipped in sorted(shipments.items()):
            arrivals[destination] += shipped
            departures[source] += shipped
            flows.append({
                "commodity": commodity, "exporter_id": source, "importer_id": destination,
                "exporter": realms[source]["name"], "importer": realms[destination]["name"],
                "tonnes_year": tonnes(shipped), "mode": "indicative nearest supply",
                "status": "Estimated allocation; transport and contracts remain unmodeled",
            })
        for realm in realms:
            need = local_demand[realm] + input_demand[realm]
            net = output[realm] - need
            assert output[realm] + arrivals[realm] - departures[realm] == need - short[realm] + surplus[realm]
            balances.append({
                "realm_id": realm, "realm": realms[realm]["name"], "commodity": commodity,
                "production_tonnes_year": tonnes(output[realm]),
                "civilian_and_public_demand_tonnes_year": tonnes(local_demand[realm]),
                "industrial_input_demand_tonnes_year": tonnes(input_demand[realm]),
                "total_demand_tonnes_year": tonnes(need), "surplus_tonnes_year": tonnes(net),
                "indicative_exports_tonnes_year": tonnes(departures[realm]),
                "indicative_imports_tonnes_year": tonnes(arrivals[realm]),
                "unserved_tonnes_year": tonnes(short[realm]),
                "remaining_surplus_tonnes_year": tonnes(surplus[realm]),
            })
    return {"industries": industries, "balances": balances, "trade_flows": flows}
