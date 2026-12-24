"""Build the offline Trade Routes edition from the revised Atlas save."""

import argparse
import hashlib
import json
from pathlib import Path

from atlas_resource_terrain import sample_terrain
from build_economic_atlas import embed_project, replace_economy_module, replace_once
from trade_economy import Market
from trade_network import FreightNetwork
from market_industry import readiness


HERE = Path(__file__).resolve().parent
BASE = HERE / "Atlas - Pacific Command Revised Resources.html"
SOURCE = HERE / "Pacific Command - 1942 Revised Resources.atlas.json"
CONFIG = HERE / "1942 Market Scenario.json"
ATLAS_NAME = "Atlas - Pacific Command Markets.html"
PROJECT_NAME = "Pacific Command - 1942 Markets.atlas.json"


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def serialize(data):
    return json.dumps(data, ensure_ascii=False, separators=(",", ":"), allow_nan=False)


def build(source, base, scenario, output, *, chrome=None, simulate_only=False, compare=(), reuse_opening=None):
    project = read_json(source)
    frame = next(row for row in project["frames"] if row["id"] == project["active"])
    world = frame["world"]
    if project["format"] != "Atlas" or not world["economy"].get("revision"):
        raise ValueError("The trade edition needs the revised resource data in the active Atlas frame.")
    raster = sample_terrain(base, project, chrome=chrome)
    source_hash = hashlib.sha256(source.read_bytes()).hexdigest()
    def calculate(path):
        config = read_json(path)
        network = FreightNetwork(world, raster, project["km"], config)
        print(f"{config['name']}  •  {len(network.ports)} ports and {len(network.gates)} passages", flush=True)
        market = Market(world, network, config).run()
        market["source_sha256"] = source_hash
        market["scenario_sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
        print(f"Verified {len(market['shipments']):,} dispatches across {len(market['routes']):,} lanes", flush=True)
        Market.options.cache_clear()
        for search in (network._sea_graph, network._sea_search, network.sea, network._land_graph,
                       network._land_search, network._ground_cached, network.feeder, network.overland):
            search.cache_clear()
        return market
    if reuse_opening:
        previous = read_json(reuse_opening)
        market = next(row for row in previous["frames"] if row["id"] == previous["active"])["world"]["economy"]["market"]
        scenario_hash = hashlib.sha256(scenario.read_bytes()).hexdigest()
        if market.get("version") != 2 or market.get("source_sha256") != source_hash or market.get("scenario_sha256") != scenario_hash:
            raise ValueError("The saved opening market must use the same source data and opening scenario.")
        market["readiness"] = readiness(world["economy"], market["profiles"], market["months"])
        world["economy"]["market"] = market
    else:
        world["economy"]["market"] = calculate(scenario)
    output.mkdir(parents=True, exist_ok=True)
    saved = output / PROJECT_NAME
    saved.write_text(serialize(project), encoding="utf-8")
    if compare:
        for path in compare:
            world["economy"].setdefault("market_cases", []).append(calculate(path))
            saved.write_text(serialize(project), encoding="utf-8")
    if not simulate_only:
        render(base, saved.read_text(encoding="utf-8"), output, world["economy"]["market"]["scenario_sha256"])


def render(base, serialized, output, scenario_hash=None):
    page = base.read_text(encoding="utf-8-sig")
    shelf = "markets.1942.v2" + ("." + scenario_hash[:12] if scenario_hash else "")
    page = replace_once(page, "revisedresources.1942.v1.", shelf + ".")
    page = replace_once(page, "Atlas.view.revisedresources.v1", "Atlas.view." + shelf)
    page = replace_once(page, "<title>Atlas · Pacific Command Revised Resources</title>",
                        "<title>Atlas · Pacific Command Markets</title>")
    page = replace_economy_module(page)
    end = "  start();\n})();\n</script>"
    addon = "\n".join((HERE / module).read_text(encoding="utf-8") for module in
                      ("trade_routes.js", "market_dashboard.js", "campaign_dashboard.js"))
    page = replace_once(page, end, addon + "\n" + end)
    (output / ATLAS_NAME).write_text(embed_project(page, serialized), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, default=SOURCE)
    parser.add_argument("--base-atlas", type=Path, default=BASE)
    parser.add_argument("--scenario", type=Path, default=CONFIG)
    parser.add_argument("--compare", type=Path, action="append", default=[])
    parser.add_argument("--reuse-opening", type=Path, help="Reuse the opening market from an existing Markets save.")
    parser.add_argument("--output", type=Path, default=HERE)
    parser.add_argument("--chrome", type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--simulate-only", action="store_true")
    mode.add_argument("--render-only", action="store_true")
    args = parser.parse_args()
    if args.render_only:
        args.output.mkdir(parents=True, exist_ok=True)
        saved = args.output / PROJECT_NAME
        project = read_json(saved)
        frame = next(row for row in project["frames"] if row["id"] == project["active"])
        econ = frame["world"]["economy"]
        for market in (econ["market"], *econ.get("market_cases", [])):
            market["readiness"] = readiness(econ, market["profiles"], market["months"])
        serialized = serialize(project)
        saved.write_text(serialized, encoding="utf-8")
        render(args.base_atlas, serialized, args.output, econ["market"].get("scenario_sha256"))
    else:
        build(args.project, args.base_atlas, args.scenario, args.output, chrome=args.chrome,
              simulate_only=args.simulate_only, compare=args.compare, reuse_opening=args.reuse_opening)


if __name__ == "__main__":
    main()
