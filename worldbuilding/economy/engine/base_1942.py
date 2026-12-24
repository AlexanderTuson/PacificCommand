"""The fixed opening world: the official 1942 map, its settings, and the freight network laid over it."""
import copy
import json
from pathlib import Path

from atlas_resource_terrain import sample_terrain
from trade_network import FreightNetwork

HERE = Path(__file__).resolve().parent
ATLAS = HERE.parents[1] / "atlas"
MAP = ATLAS / "Pacific Command - 1942.atlas.json"
VIEWER = ATLAS / "Pacific Command - 1942 Atlas.html"
SCENARIO = HERE / "Base Scenario 1942.json"
YEARS = 10
POLICIES = {
    "01A": "commerce", "01B": "agriculture", "01C": "resources", "02A": "heavy_industry", "02B": "heavy_industry",
    "02C": "naval", "03A": "technology", "03B": "agriculture", "03C": "resources", "04A": "resources",
    "04B": "heavy_industry", "04C": "commerce", "05A": "commerce", "05B": "resources", "05C": "heavy_industry",
    "06A": "naval", "06C": "naval", "07A": "continental", "07B": "agriculture", "07C": "agriculture",
    "08A": "commerce", "08B": "agriculture", "08C": "naval", "09A": "continental", "09B": "heavy_industry",
    "09C": "commerce", "10A": "continental", "10B": "commerce", "10C": "agriculture", "11A": "commerce",
    "11B": "agriculture", "11C": "resources", "12A": "naval", "12B": "resources", "12C": "commerce",
    "13A": "technology", "13B": "resources", "13C": "agriculture",
}


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def opening_world():
    return read_json(MAP)["frames"][0]["world"]


def scenario(years=YEARS):
    c, end = read_json(SCENARIO), years * 12
    for k in ("relations", "policies", "disruptions", "zones", "economic_policies"):
        c[k] = [{**x, **({"last_month": min(end, x["last_month"])} if "last_month" in x else {})} for x in c.get(k, []) if x.get("first_month", 1) <= end]
    for k in ("investment_programs", "procurement_programs", "development_orders"):
        if k in c:
            c[k] = [x for x in c[k] if x.get("first_month", 1) <= end]
    food = {"agriculture": "self_sufficiency", "naval": "strategic_reserve", "continental": "strategic_reserve"}
    c.update(recovery_stage=10, campaign_years=years, military_industrial_stage=8, industrial_policy=POLICIES,
             food_policy={r: food.get(v, "market") for r, v in POLICIES.items()})
    return c


def network():
    project = read_json(MAP)
    net = FreightNetwork(project["frames"][0]["world"], sample_terrain(VIEWER, project), project["km"], scenario())
    net.opening_ports, net.opening_port_ids = copy.deepcopy(net.ports), copy.deepcopy(net.port_ids)
    return net
