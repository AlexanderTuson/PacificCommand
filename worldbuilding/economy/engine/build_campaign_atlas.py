"""Run a continuous Atlas campaign and write browseable yearly ledgers."""

import argparse
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path

from atlas_resource_terrain import sample_terrain
from build_trade_atlas import BASE, HERE, PROJECT_NAME, SOURCE, read_json, render, serialize
from market_industry import readiness
from rebalance_world import CAMPAIGN_OUTPUT, PROJECT, SCENARIO, write_resource_inputs
from trade_economy import FOOD, Market, fits
from trade_network import FreightNetwork


SUMMARY = "Campaign Summary.json"
ARCHIVE = "Market ledger.json.gz"


def local_rules(config, start, end):
    rules = {}
    for key in ("relations", "policies", "disruptions", "zones"):
        active = (row for row in config.get(key, []) if row.get("first_month", 1) <= end and row.get("last_month", end) > start)
        rules[key] = [{**row, "first_month": max(1, row.get("first_month", 1) - start),
                       "last_month": min(12, row.get("last_month", end) - start)} for row in active]
    return rules


def realm_metrics(months, realm, profiles):
    sums = Counter()
    food_demand = food_short = 0
    for month in months:
        f, g = month["realms"][realm], month["goods"][realm]
        sums.update(gdp=f["gdp"], imports=f["delivered_cost"], coal=g["coal"]["produced"],
                    oil=g["oil"]["produced"], oil_exports=g["oil"]["departed"], rubber=g["rubber"]["produced"],
                    machinery=g["machinery"]["produced"], refined=g["refined"]["produced"], arms=g["military"]["produced"],
                    repayment=f["ledger"].get("credit_repayment_paid", 0), new_credit=f["ledger"].get("credit_draw_received", 0),
                    investment=f["ledger"].get("infrastructure_investment_paid", 0),
                    procurement=f["ledger"].get("program_procurement_paid", 0))
        food_demand += sum(g[c]["needs"][0] for c in FOOD)
        food_short += sum(max(0, g[c]["needs"][0] - g[c]["use"][0] - g[c]["substituted"][0]) for c in FOOD)
    end = months[-1]["realms"][realm]
    program = months[-1].get("programs", {}).get(realm, {})
    return {**{k: round(v, 2) for k, v in sums.items()}, "closing_cash": end["cash"]["crown"],
            "foreign_reserves": end["foreign_reserves"], "debt": end["debt"], "credit_limit": profiles[realm]["credit_limit"],
            "food_demand": round(food_demand, 2), "food_short": round(food_short, 2),
            "trained": program.get("trained_additions", 0), "commissioned": program.get("commissioned_additions", 0),
            "real_gdp": round(sum(x["realms"][realm].get("real_gdp",x["realms"][realm]["gdp"]) for x in months),2),
            "household_income":round(sum(x["realms"][realm]["household_income"] for x in months),2), "development":end.get("development",{}), "population":end.get("development",{}).get("population",profiles[realm]["population"]), "bank":end.get("bank",{}), "service_sectors":{k:round(sum(x["realms"][realm].get("service_sectors",{}).get(k,0) for x in months),2) for k in end.get("service_sectors",{})}, "growth_projects":[o for x in months for o in x["realms"][realm].get("growth_projects",[]) if o.get("completion_month")==x.get("period",x["month"])],
            "projects": months[-1].get("investments", {}).get(realm, []), "orders": program.get("orders", [])}


class CampaignRecorder:
    def __init__(self, output, world):
        self.output = output
        self.cursor = 0
        self.carry = []
        self.last = None
        self.summary = {"year": world["economy"]["year"],
                        "realms": {row["id"]: row["name"] for row in world["economy"]["nations"]}, "years": []}

    def __call__(self, market, period):
        year = market.year + period // 12 - 1
        start = period - 12
        window = self.carry + market.shipments[self.cursor:]
        self.cursor = len(market.shipments)
        self.carry = [row for row in window if row["arrival_month"] > period]
        mapping = {row["id"]: i for i, row in enumerate(window)}
        shipments = [{**row, "id": mapping[row["id"]], "campaign_id": row["id"],
                      "departure_month": row["departure_month"] - start, "arrival_month": row["arrival_month"] - start,
                      **({"crossings": {k: n - start for k, n in row["crossings"].items()}} if row.get("crossings") else {})}
                     for row in window]
        months = [{**row, "month": row["month"] - start, "period": row["month"],
                   "departures": [mapping[i] for i in row["departures"]], "arrivals": [mapping[i] for i in row["arrivals"]]}
                  for row in market.all_months]
        if self.last:
            for realm, goods in months[0]["goods"].items():
                assert all(fits(row["open"], self.last["goods"][realm][c]["close"]) for c, row in goods.items())
                controls, previous = months[0]["economic_controls"][realm], self.last["realms"][realm]
                assert controls["opening_credit"] == previous["debt"] and controls["opening_fx"] == previous["foreign_reserves"]
        self.last = months[-1]
        routes = {row["route"] for row in shipments}
        feeders = {row[k] for row in shipments for k in ("origin", "destination") if k in row}
        snapshot = {"version": 2, "year": year, "campaign_start": market.year, "campaign_offset": start,
                    "scenario": market.config["name"], "width": market.network.width, "height": market.network.height,
                    "profiles": market.profiles, "ports": market.network.public_ports(),
                    "passages": list(market.network.gates.values()), "routes": [market.network.routes[k] for k in sorted(routes)],
                    "feeders": {k: market.feeders[k] for k in sorted(feeders)}, "shipments": shipments, "months": months,
                    "opening_money": market.opening_money, "rules": local_rules(market.config, start, period),
                    "scenario_config": market.config, "readiness": readiness(market.economy, market.profiles, months),
                    "in_transit_year_end": [mapping[row["id"]] for row in self.carry]}
        out = self.output / str(year)
        out.mkdir(parents=True, exist_ok=True)
        temp=out/(ARCHIVE+".tmp")
        with gzip.open(temp, "wt", encoding="utf-8", compresslevel=3) as saved:
            for chunk in json.JSONEncoder(ensure_ascii=False,separators=(",",":"),allow_nan=False).iterencode(snapshot):saved.write(chunk)
        temp.replace(out/ARCHIVE)
        realms = {r: realm_metrics(months, r, market.profiles) for r in market.realms}
        exports = Counter()
        for row in shipments:
            if row["commodity"] == "oil" and row["departure_month"] > 0:
                exports[row["from"]] += row["tonnes"]
        self.summary["years"].append({"year": year, "realms": realms, "oil_sellers": dict(exports),
                                      "departures": sum(len(row["departures"]) for row in months),
                                      "carry": len(self.carry), "bank_reserves": months[-1]["bank_reserves"], "readiness":snapshot["readiness"]})
        (self.output / SUMMARY).write_text(serialize(self.summary), encoding="utf-8")
        print(f"Saved {year}: {len(shipments):,} shipments including carryover; {len(self.carry):,} cargoes in transit", flush=True)


def render_years(source, output):
    import json
    from copy import deepcopy
    from development import GOODS

    project = read_json(source)
    frame = next(row for row in project["frames"] if row["id"] == project["active"])
    summary = read_json(output / SUMMARY)
    template = (HERE / "campaign_overview.html").read_text(encoding="utf-8")
    (output / "Campaign Overview.html").write_text(template.replace("__CAMPAIGN_DATA__", serialize(summary).replace("<", r"\u003c")),
                                                   encoding="utf-8")
    opening_industries=deepcopy(frame["world"]["economy"]["industries"])
    for record in summary["years"]:
        year = record["year"]
        folder = output / str(year)
        with gzip.open(folder / ARCHIVE, "rt", encoding="utf-8") as saved:
            market = json.load(saved)
        market["campaign_year_list"] = [row["year"] for row in summary["years"]]
        frame["year"] = year
        frame["world"]["economy"]["year"] = year
        frame["world"]["economy"]["market"] = market
        # Reconstruct capital changes from the completed project ledger for this map year.
        industries=deepcopy(opening_industries)
        activity=set().union(*(set(m["industries"]) for m in market["months"]))
        for past in summary["years"]:
            if past["year"]>year:break
            for r,v in past["realms"].items():
                for o in v.get("growth_projects",[]):
                    if o["kind"] in ("yard_expansion","heavy_slip") and o.get("capacity_added") and o.get("site"):
                        eligible=[x for x in industries if x["realm_id"]==r and x["commodity"]=="shipyard" and x["city"]==o["site"]]
                        if eligible:
                            yard=max(eligible,key=lambda x:x["capacity_tier"])
                            if o["kind"]=="heavy_slip":yard["capacity_tier"]=min(5,yard["capacity_tier"]+int(o["capacity_added"]))
                            else:industries.append({**yard,"id":"YARD-"+o["id"],"capacity_tier":min(3,yard["capacity_tier"]),"capacity_index":o["capacity_added"]})
                        continue
                    if o["kind"]!="factory" or not o.get("capacity_added") or not o.get("site"):continue
                    commodity=o["commodity"]; delta=o["capacity_added"]; new_id="NEW-"+o["id"]
                    existing=[p for p in industries if p["realm_id"]==r and p["commodity"]==commodity and p["city"]==o["site"]]
                    if existing:
                        base=max(existing,key=lambda p:(p.get("potential_output_tonnes_year") or p.get("output_tonnes_year") or 0)); ratio=delta/max(1,(base.get("potential_output_tonnes_year") or base.get("output_tonnes_year") or 0));base["potential_output_tonnes_year"]=(base.get("potential_output_tonnes_year") or base.get("output_tonnes_year") or 0)+delta
                        for k,q in base.get("potential_inputs_tonnes_year",{}).items():base["potential_inputs_tonnes_year"][k]+=q*ratio
                    elif commodity in GOODS or commodity in frame["world"]["economy"]["catalog"]:
                        options=[p for p in industries if p["realm_id"]==r and p["city"]==o["site"]]
                        if options:
                            base=max(options,key=lambda p:(p.get("potential_output_tonnes_year") or p.get("output_tonnes_year") or 0));recipe={c:delta*q for c,q in (GOODS[commodity][3] if commodity in GOODS else frame["world"]["economy"]["catalog"][commodity].get("inputs_tonnes_per_output_tonne",{})).items()}
                            industries.append({**base,"id":new_id,"commodity":commodity,"potential_output_tonnes_year":delta,"output_tonnes_year":delta,"potential_inputs_tonnes_year":recipe,"inputs_tonnes_year":recipe,"optional_market_inputs":{},"development_project":True})
        frame["world"]["economy"]["industries"]=industries
        for realm in frame["world"]["economy"]["nations"]:
            realm["pop_m"]=record["realms"][realm["id"]].get("population",market["profiles"][realm["id"]]["population"])/1e6
        payload = serialize(project)
        if year == summary["year"]:
            (folder / PROJECT_NAME).write_text(payload, encoding="utf-8")
        signature = hashlib.sha256(serialize(market["scenario_config"]).encode("utf-8")).hexdigest()[:7]
        render(BASE, payload, folder, f"{year}-{signature}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, default=CAMPAIGN_OUTPUT / PROJECT)
    parser.add_argument("--scenario", type=Path, default=CAMPAIGN_OUTPUT / SCENARIO)
    parser.add_argument("--output", type=Path, default=CAMPAIGN_OUTPUT)
    parser.add_argument("--chrome", type=Path)
    parser.add_argument("--refresh-resources", action="store_true", help="Generate the campaign map and scenario before simulating")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--simulate-only", action="store_true")
    mode.add_argument("--render-only", action="store_true")
    args = parser.parse_args()
    if not args.render_only:
        p = read_json(SOURCE if args.refresh_resources else args.project)
        terrain = sample_terrain(BASE, p, chrome=args.chrome)
        if args.refresh_resources:
            write_resource_inputs(p, terrain, args.output, campaign=True)
            args.project, args.scenario = args.output / PROJECT, args.output / SCENARIO
        world = next(f["world"] for f in p["frames"] if f["id"] == p["active"])
        config = read_json(args.scenario)
        if "campaign_years" not in config:
            raise ValueError("A campaign scenario needs campaign_years")
        network = FreightNetwork(world, terrain, p["km"], config)
        print(f"{config['name']} with {len(network.ports)} mapped ports", flush=True)
        Market(world, network, config).run(CampaignRecorder(args.output, world))
    if not args.simulate_only:
        render_years(args.project, args.output)


if __name__ == "__main__":
    main()
