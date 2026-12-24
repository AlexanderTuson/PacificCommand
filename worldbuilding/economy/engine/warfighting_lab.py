"""Lean controlled experiments for the warfighting economy.

Every variant starts from the same 1942 opening. Only compact yearly figures are kept, so
several ten-year runs fit in memory side by side.

  python warfighting_lab.py prepare --prior <campaign folder>   build the shared map cache once
  python warfighting_lab.py routes                              save the routes found so far for the repository
  python warfighting_lab.py run NAME --stage 2 --features yards --months 120 --fleets approved
"""
import argparse, ast, contextlib, copy, gzip, io, json, pickle, time
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path
from market_industry import readiness
from trade_economy import Market
from warfighting_reform import FEATURES
from modern_economy import MODERN_FEATURES
import banks
import free_market
import market_response
import modern_world
import new_1942
from trade_network import rounded
from run_military_industrial import source, scenario
from run_recovery import network_setup
from build_trade_atlas import read_json

HERE = Path(__file__).resolve().parent
ROUTES = HERE / "Known Routes 1942.txt.gz"      # routes already found on the fixed 1942 map, so a fresh copy need not search again
OUTPUT = ("steel fabricated_steel machinery machine_tools marine_engines military tanks artillery ammunition small_arms oil refined coal "
          "electrical_equipment chemicals explosives textiles food").split()
FUEL = ("coal", "oil", "refined", "gas")
FOODS = ("wheat", "rice", "fish", "livestock", "food")
TAXES = ("direct_tax_received", "enterprise_tax_received", "export_duty_received",
         "import_tariff_received", "commercial_business_tax_received")


def prepare(cache, prior):
    net = network_setup()
    seed = {}
    for path in sorted(prior.glob("*/Market ledger.json.gz")) if prior else ():
        with gzip.open(path, "rt", encoding="utf8") as f:
            old = json.load(f)
        ports = {p["id"]: p for p in old["ports"]}
        for q in old["routes"]:
            x, y, mode = q.get("from_port"), q.get("to_port"), q.get("mode")
            if (x in net.ports and y in net.ports and x in ports and y in ports and q["id"] == f"{x}/{y}/{mode}"
                    and all(ports[k]["point"] == list(rounded(net.ports[k]["point"])) for k in (x, y))):
                seed[x, y, mode] = {**q, "path": []}
        del old
    if not seed and ROUTES.exists():
        seed, *known = ast.literal_eval(gzip.decompress(ROUTES.read_bytes()).decode("utf8"))
        with open(Path(cache).parent / "paths-known.pickle", "wb") as f:
            pickle.dump(tuple(known), f, protocol=5)
    net.__dict__.pop("sea", None)
    source(8)
    with open(cache, "wb") as f:
        pickle.dump((net, seed), f, protocol=5)
    print("Cached", len(seed), "routes", flush=True)


def share_routes(cache, target=ROUTES):
    """Write every route found so far into one small text file for the repository."""
    def plain(x):
        if isinstance(x, dict):
            return {plain(k): plain(v) for k, v in sorted(x.items(), key=lambda kv: repr(kv[0]))}
        if isinstance(x, (list, tuple)):
            return type(x)(plain(v) for v in x)
        return float(x) if isinstance(x, float) else x
    with open(cache, "rb") as f:
        seed = pickle.load(f)[1]
    known = {}, {}
    for path in sorted(Path(cache).parent.glob("paths-*.pickle")):
        with open(path, "rb") as f:
            for store, found in zip(known, pickle.load(f)):
                for key, value in found.items():
                    store.setdefault(key, value)
    target.write_bytes(gzip.compress(repr(plain((seed, *known))).encode("utf8"), 9, mtime=0))
    print("Shared", len(seed) + sum(map(len, known)), "routes", flush=True)


def yearly(m, months):
    """Compact annual figures for each realm; world totals are sums of these rows."""
    ready = readiness(m.economy, m.profiles, months)
    rows = {}
    for r in m.realms:
        t = Counter()
        for mo in months:
            a = mo["realms"][r]
            t["gdp"] += a["real_gdp"]
            t["services"] += a["services_value"]
            for k, n in a["ledger"].items():
                t["$" + k] += n
                if k in TAXES:
                    t["revenue"] += n
            for k, n in a.get("military_finance", {}).items():
                if isinstance(n, (int, float)) and not isinstance(n, bool):
                    t["mil_" + k] += n
            for c, g in mo["goods"][r].items():
                t["goods_va"] += (g["produced"] - g["input"]) * m.anchor[c]
                if c in OUTPUT:
                    t["out_" + c] += g["produced"]
                if c in FUEL:
                    t["fuel_need"] += sum(g["needs"]) * m.anchor[c]
                    t["fuel_short"] += g["final_shortage"] * m.anchor[c]
                if c in FOODS:
                    t["food_need"] += g["needs"][0]
                    t["food_short"] += max(0, g["needs"][0] - g["use"][0] - g["substituted"][0])
                t["force_need"] += g["needs"][2] * m.anchor[c]
                t["force_use"] += (g["use"][2] + g["substituted"][2]) * m.anchor[c]
        end = months[-1]["realms"][r]
        q = ready[r]
        t.update({"cash_" + k: n for k, n in end["cash"].items()})
        t["arsenal"] = sum(q * m.anchor[c] for (k, c), q in m.arsenal.items() if k == r)
        t["foreign_bonds"] = sum(q for (_, b), q in m.development.foreign_bonds.items() if b == r)
        for plant in m.plants[r]:
            if plant["commodity"] in ("machine_tools", "marine_engines", "military", "tanks", "artillery", "ammunition", "small_arms", "fabricated_steel", "steel", "refined"):
                t["cap_" + plant["commodity"]] += plant["potential_output_tonnes_year"]
        t["cash_bank"] = m.cash[r, "bank"]
        t["fx"] = end["foreign_reserves"]
        if "currency" in end:
            t["rate"] = end["currency"]["rate"]
            t["balance"] = sum(mo["realms"][r]["currency"]["balance"] for mo in months)
        t["debt"] = end["debt"]
        t["stability_loans"] = m.stability_loans[r]
        if banks.active(m):
            t["bank_loans"] = sum(q for (_, b, _), q in m.loans.items() if b == r)
            t["lent_abroad"] = sum(q for (a, _, _), q in m.loans.items() if a == r) + sum(q for (a, _), q in m.deposits.items() if a == r)
        if hasattr(m, "war_debts"):
            t["war_debt"] = new_1942.owed(m, r)
            t["war_debt_late"] = sum(q for (_, b), q in m.war_debt_arrears.items() if b == r)
        t["public_loans"] = m.development.public_loans[r]
        t["stressed"] = end["debt"] >= .95 * end.get("credit_limit", m.profiles[r]["credit_limit"])
        t["naval_budget"] = q["naval_budget_estimate"]
        t["hulls_low"], t["hulls_high"] = q["standard_hulls_year"]
        t["induction"] = q["annual_induction"]
        t["sustain"] = q["army_sustain_equivalent"]
        t["heavy_slips"] = q["heavy_slips"]
        t["capital_ready"] = q["capital_years"] is not None
        t["yard_index"] = sum(y["index"] for y in q["yards"])
        t["population"] = m.profiles[r]["population"]
        t["army"] = m.profiles[r]["army"] + m.procurement.recruited[r] + (m.called[r] if m.war else 0)
        t["warships"] = m.profiles[r]["warships"] + m.procurement.commissioned[r]
        t["operating"] = m.profiles[r].get("industrial_operating_factor", 1)
        for o in m.development.completed[r]:
            t["done_" + o["kind"] + (":" + o["commodity"] if o["kind"] == "factory" else "")] += 1
        rows[r] = {k: round(float(v), 3) for k, v in t.items()}
    return rows


def by_good(m, months):
    """Tonnes made, needed, short and exported in a year: {good: {realm: [made, need, short, exported]}}."""
    table = {}
    for c in m.commodities:
        rows = {}
        for r in m.realms:
            g = [mo["goods"][r][c] for mo in months]
            row = [sum(x["produced"] for x in g), sum(sum(x["needs"]) + x["input_need"] for x in g),
                   sum(x["final_shortage"] for x in g), sum(x["departed"] for x in g)]
            if any(row):
                rows[r] = [round(v, 4) for v in row]
        table[c] = rows
    return table


def remember_geometry(net, seed, cache):
    """Reuse sea and land paths found by earlier runs. They depend only on the fixed 1942 map.

    Only distances, costs, ports and passages matter here, so the drawn line of each route is left out.
    """
    def plain(found):
        if isinstance(found, dict):
            return {**found, "path": []}
        return found and (found[0], found[1], [found[2][0], found[2][-1]])

    known = {}, {}
    for path in cache.parent.glob("paths-*.pickle"):
        with open(path, "rb") as f:
            for store, found in zip(known, pickle.load(f)):
                for key, value in found.items():
                    store.setdefault(key, value)
    find = net.sea, net._ground_cached
    net.new_paths = {}, {}

    def lookup(i, *key):
        if key not in known[i]:
            known[i][key] = net.new_paths[i][key] = plain(find[i](*key))
        found = known[i][key]
        return found and (found if i == 0 else (found[0], found[1], list(found[2])))

    def sea_route(a, b, mode, closed=()):
        return seed.get((a, b, mode)) if not closed and (a, b, mode) in seed else lookup(0, a, b, mode, closed)

    net.sea, net._ground_cached = sea_route, lambda realms, a, b: lookup(1, realms, a, b)


def slim(net):
    """Shrink the caches that hold whole-map searches. Finished paths are remembered separately."""
    for name, size in (("_sea_search", 12), ("_land_search", 12), ("_sea_graph", 3), ("_land_graph", 24)):
        method = getattr(type(net), name)
        if method.cache_info().maxsize != size:
            setattr(type(net), name, lru_cache(maxsize=size)(method.__wrapped__))


def load(cache, conf, fleets):
    with open(cache, "rb") as f:
        net, seed = pickle.load(f)
    slim(net)
    remember_geometry(net, seed, Path(cache))
    world = read_json(HERE / "Military Industrial Stage 8.atlas.json")["frames"][0]["world"]
    modern_world.apply(world, conf)
    if fleets == "approved":
        approved = read_json(HERE / "Approved Fleets 1942.json")["warships"]
        for row in world["economy"]["nations"]:
            row["warships"] = approved[row["name"]]
    net.world, net.config, net.routes = world, conf, {}
    net.origins, net.destinations, net.cities = (defaultdict(list) for _ in range(3))
    net._build_endpoints()
    net.ports = copy.deepcopy(net.opening_ports)
    net.port_ids = copy.deepcopy(net.opening_port_ids)
    m = Market(world, net, conf)
    modern_world.enlarge_ports(m, read_json(HERE / "Harbour Upgrades 1942.json")["ports"])
    modern_world.widen_straits(m)
    return m


def add_war(conf, sides, first, last):
    """Put two nations at war and fully mobilize both, as a test of the economy rather than of history."""
    ids = {row["name"]: row["id"] for row in read_json(HERE / "Military Industrial Stage 8.atlas.json")
           ["frames"][0]["world"]["economy"]["nations"]}
    a, b = (ids[name] for name in sides)
    conf["relations"] = [*conf["relations"], {"a": a, "b": b, "stance": "war", "score": -10, "first_month": first, "last_month": last}]
    conf["realms"] = dict(conf.get("realms", {}))
    for r in (a, b):
        conf["realms"][r] = {**conf["realms"].get(r, {}), "mobilization": 1, "mobilization_month": first, "mobilization_end": last}


def run(name, cache, out, stage, features, months, fleets, changes=None, war=None, world=()):
    unknown = set(features) - set(FEATURES) - set(MODERN_FEATURES)
    if unknown or (features and not stage):
        raise ValueError(f"Unknown features {unknown}, or features used without stage 1 or 2")
    conf = scenario(8, 10)
    conf.update(military_industrial_revision=2, warfighting_reform_stage=stage, warfighting_features=list(features),
                world_steps=list(world), name=name, **(changes or {}))
    if war:
        add_war(conf, war[:2], int(war[2]), int(war[3]))
    m = load(cache, conf, fleets)
    began = time.time()
    result = {"name": name, "stage": stage, "features": list(features), "world": list(world), "fleets": fleets, "changes": changes or {}, "war": war,
              "names": {r: row["name"] for r, row in m.realms.items()}, "years": {}, "goods": {}, "money": {},
              "prices": {c: m.anchor[c] for c in m.commodities}}
    path = Path(out) / f"{name}.json"

    def keep(market, number):
        result["years"][market.year + number // 12 - 1] = yearly(market, market.all_months)
        result["goods"][market.year + number // 12 - 1] = by_good(market, market.all_months)
        if market.free:
            result.setdefault("home_prices", {})[market.year + number // 12 - 1] = free_market.yearly_prices(market)
        if market.react:
            result.setdefault("business", {})[market.year + number // 12 - 1] = market_response.yearly(market)
        result["money"][market.year + number // 12 - 1] = round(sum(market.cash.values()), 2)
        result["seconds"] = round(time.time() - began)
        path.write_text(json.dumps(result, ensure_ascii=False), encoding="utf8")
        # Delivered shipment records are only needed by the map; drop them to save memory.
        market.shipments[:] = [None] * len(market.shipments)
        net = market.network
        for held in (net._land_search, net._sea_search, net._sea_graph, net._land_graph):
            held.cache_clear()
        if any(net.new_paths):
            target = Path(cache).parent / f"paths-{name}.pickle"
            with open(target.with_suffix(".tmp"), "wb") as f:
                pickle.dump(net.new_paths, f, protocol=5)
            target.with_suffix(".tmp").replace(target)

    with contextlib.redirect_stdout(io.StringIO()):
        m.run(on_year=keep, stop_after=months)
    print(name, "finished", months, "months in", result["seconds"], "s", flush=True)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("action", choices=("prepare", "run", "routes"))
    a.add_argument("name", nargs="?")
    a.add_argument("--cache", type=Path, default=HERE / "Warfighting Test" / "network.pickle")
    a.add_argument("--out", type=Path, default=HERE / "Warfighting Test")
    a.add_argument("--prior", type=Path)
    a.add_argument("--stage", type=int, default=0)
    a.add_argument("--features", nargs="*", default=[])
    a.add_argument("--world", nargs="*", default=[], choices=modern_world.WORLD_STEPS)
    a.add_argument("--months", type=int, default=120)
    a.add_argument("--fleets", choices=("original", "approved"), default="approved")
    a.add_argument("--changes", type=json.loads, default={})
    a.add_argument("--war", nargs=4, metavar=("NATION", "NATION", "FIRST_MONTH", "LAST_MONTH"))
    a = a.parse_args()
    a.cache.parent.mkdir(parents=True, exist_ok=True)
    a.out.mkdir(parents=True, exist_ok=True)
    if a.action == "prepare":
        prepare(a.cache, a.prior)
    elif a.action == "routes":
        share_routes(a.cache)
    else:
        run(a.name, a.cache, a.out, a.stage, a.features, a.months, a.fleets, a.changes, a.war, a.world)


if __name__ == "__main__":
    main()
