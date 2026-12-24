"""Deterministic monthly goods, transport and settlement ledgers for the opening Atlas."""

from collections import Counter, defaultdict
from copy import deepcopy
from dataclasses import dataclass, field
from datetime import date, timedelta
from functools import lru_cache
from math import ceil, cos, floor, pi, sqrt

from resource_balances import STAGES
from trade_network import SPEED
from market_industry import market_recipe, readiness
from public_procurement import Procurement
from campaign_economy import CampaignEconomy, ESSENTIAL
from trade_policy import Diplomacy, cool
from development import Development, GOODS, FOOD_SPECIAL
import warfighting_reform as reform
import modern_economy as modern
import banks
import currency
import insurance
import free_market
import market_response
import real_uses
import crowding
import pacts
import new_1942
import new_industries
import arms
import war
import luxuries
import living
import relations
import dynasties
import levers
import rulers


FOOD = set("wheat rice fish livestock food".split())
FARMS = FOOD | set("fruit olives sugar cotton wool tea coffee cocoa spices tobacco wine silk rubber".split()) | luxuries.CROPS
FUEL = {"oil", "refined", "coal", "gas"}
EXPORT_FUELS = {"oil", "coal"}
DEMAND_FACTORS = {"timber": .66, "chemicals": .42, "fertilizer": .63, "food": .80, "cement": .74,
                  "salt": .72, "textiles": .87, "machinery": .90, "cotton": .68, "sulfur": .77,
                  "iron": .78, "phosphates": .60}
BULK = set("iron coal copper tin nickel bauxite tungsten sulfur uranium phosphates wheat rice timber hardwood salt steel aluminum fertilizer cement marble alloy_steel".split())
TANKER = {"oil", "refined"}
LUXURY = set("pearls tea coffee cocoa spices tobacco wine silk furs incense gold silver gems ivory luxury".split()) | luxuries.GOODS.keys()
PARCELS = {"gold", "silver", "gems", "pearls", "uranium"} | luxuries.PARCELS
PUBLIC = set("cement steel paper machinery chemicals fertilizer consumer textiles military refined coal food wheat rice".split())
FORCES = {"military": .68, "refined": .27, "food": .08, "wheat": .035, "rice": .035,
          "steel": .14, "textiles": .095, "machinery": .12, "coal": .06, "rubber": .12}
ACTORS = ("households", "estates_firms", "crown", "merchants")
BANK = ("clearing_bank", "reserves")
EPSILON = 1e-6


def units(value):
    return max(0, floor(value * 100_000 + .00001) / 100_000)


def lot(commodity):
    return .001 if commodity in PARCELS else .05 if commodity in LUXURY else 1


def money(value):
    return round(value, 2)


def fits(a, b):
    return abs(a - b) < max(.0002, abs(a) * 1e-10, abs(b) * 1e-10)


def cargo(commodity):
    if commodity == "gas":
        return "land"
    if commodity in TANKER:
        return "tanker"
    if commodity in BULK:
        return "bulk"
    return "general"


def choice(commodity, category):
    if commodity in FOOD or commodity in {"refined", "oil"}:
        return 0
    if commodity in FUEL or commodity == "military" or commodity in arms.GOODS or category in {"Manufactured", "Strategic"} and commodity not in LUXURY:
        return 1
    return 3 if commodity in LUXURY else 2


@dataclass
class Month:
    goods: dict = field(default_factory=dict)
    production: Counter = field(default_factory=Counter)
    curtailed: Counter = field(default_factory=Counter)
    substituted: Counter = field(default_factory=Counter)
    substituted_stock: Counter = field(default_factory=Counter)
    substitution_source: Counter = field(default_factory=Counter)
    intermediate: Counter = field(default_factory=Counter)
    domestic: Counter = field(default_factory=Counter)
    trade: Counter = field(default_factory=Counter)
    corridor: Counter = field(default_factory=Counter)
    quota: Counter = field(default_factory=Counter)
    reasons: dict = field(default_factory=lambda: defaultdict(Counter))
    competition: dict = field(default_factory=dict)
    imports: Counter = field(default_factory=Counter)
    exports: Counter = field(default_factory=Counter)
    shipments: list = field(default_factory=list)
    arrivals: list = field(default_factory=list)
    finance: Counter = field(default_factory=Counter)
    external: Counter = field(default_factory=Counter)
    military_finance: dict = field(default_factory=dict)
    industry: dict = field(default_factory=dict)
    procurement_used: Counter = field(default_factory=Counter)
    arsenal_release: Counter = field(default_factory=Counter)
    procurement_orders: Counter = field(default_factory=Counter)
    economic: dict = field(default_factory=dict)
    investments: dict = field(default_factory=dict)
    investment_used: Counter = field(default_factory=Counter)


class Market:
    def __init__(self, world, network, config):
        self.economy = world["economy"]
        self.network = network
        self.config = config
        self.catalog = self.economy["catalog"]
        self.year = self.economy["year"]
        self.commodities = sorted(c for c, val in self.catalog.items() if c != "shipyard" and val.get("reference_value_per_tonne"))
        self.anchor = {c: self.catalog[c]["reference_value_per_tonne"] for c in self.commodities}
        self.realms = {row["id"]: row for row in self.economy["nations"]}
        self.balanced = config.get("balance_rules", False)
        years = config.get("campaign_years", 1)
        if not isinstance(years, int) or not 1 <= years <= 20:
            raise ValueError("An Atlas campaign must run between 1 and 20 years")
        self.periods = years * 12
        self.procurement = Procurement(config, self.realms, self.economy["industries"], self.periods)
        self.diplomacy = Diplomacy(self.realms, self.catalog, config, self.periods)
        self.demand = {}
        self.recipes = Counter()
        self.plants = defaultdict(list)
        self.raw = defaultdict(list)
        self.closing = {}
        self.stocks = Counter()
        self.cash = Counter()
        self.debt = Counter()
        self.expected = Counter()
        self.prices = {(r, c): self.anchor[c] for r in self.realms for c in self.commodities}
        self.profiles = {}
        self.shipments = []
        self.feeders = {}
        self.scheduled = defaultdict(list)
        self.all_months = []
        self.prior_exports = Counter()
        self.global_pressure = Counter()
        self.recent_suppliers=Counter()
        self.recent_inputs = Counter()
        self.prior_farm_access = defaultdict(lambda: .6)
        self.arsenal = Counter()
        self.new_program = 0
        self.stability_loans = Counter()
        self.minted = 0
        self.force_share, self.crown_share = dict(FORCES), {}
        self.arms = arms.goods(self)
        self.war = False
        self._prepare()
        if new_industries.active(self):
            new_industries.open_buyers(self)
        if arms.active(self):
            arms.open_buyers(self)
        if luxuries.split_active(self):
            luxuries.open_buyers(self)
        self.campaign = CampaignEconomy(self) if "campaign_years" in config else None
        self.development = Development(self) if config.get("development_enabled") else None
        self.floating = currency.active(self)
        if banks.active(self):
            banks.open_banks(self)
        if self.floating:
            if insurance.active(self):
                insurance.open_insurance(self)
            currency.open_currencies(self)
        if reform.on(self, "war_debts"):
            new_1942.open_debts(self)
        self.free = free_market.active(self)
        if self.free:
            free_market.open_market(self)
        self.react = market_response.active(self)
        if self.react:
            market_response.open_response(self)
        if pacts.active(self):
            pacts.open_pacts(self)
        if luxuries.active(self):
            luxuries.open_fashions(self)
        if war.active(self):
            war.open_war(self)
            self.war = True
        if living.active(self):
            living.open_luck(self)
        if relations.active(self):
            relations.open_relations(self)
        if dynasties.active(self):
            dynasties.open_dynasties(self)
        if levers.active(self):
            levers.open_levers(self)
        if rulers.active(self):
            rulers.open_rulers(self)

    def _prepare(self):
        for row in self.economy["sites"]:
            if row["status"] != "operating":
                continue
            for commodity, amount in row.get("products_tonnes_year", {}).items():
                if commodity in self.anchor:
                    latitude = (row["anchor"][1] / self.network.height - .5) * 2
                    self.raw[row["realm_id"], commodity].append((amount / 12, latitude))
        for row in self.economy["industries"]:
            if row["commodity"] not in self.anchor:
                continue
            realm = row["realm_id"]
            cotton = sum(amount for amount, _ in self.raw[realm, "cotton"])
            wool = sum(amount for amount, _ in self.raw[realm, "wool"])
            row = market_recipe(row, min(.85, max(.45, cotton / (cotton + wool))) if cotton + wool else .72)
            if "campaign_years" in self.config:
                row = deepcopy(row)
                if row["commodity"] == "machinery" and "rubber" in row["potential_inputs_tonnes_year"]:
                    rubber = row["potential_inputs_tonnes_year"].pop("rubber")
                    row.setdefault("optional_market_inputs", {})["rubber"] = rubber
                    row["rubber_sensitive_output"] = .32
            self.plants[realm].append(row)
            for group in (row["potential_inputs_tonnes_year"], row.get("optional_market_inputs", {})):
                for commodity, amount in group.items():
                    self.recipes[realm, commodity] += amount / 12
        fx_base = Counter()
        food_imports = Counter()
        for row in self.economy["balances"]:
            r, c = row["realm_id"], row["commodity"]
            public = row["civilian_and_public_demand_tonnes_year"] / 12
            if c not in self.anchor:
                continue
            if c == "gas":
                # Only mapped gas-producing or licensed receiving realms have material access in 1942.
                access = .07 if self.raw[r, c] else .005
                if any(link["buyer"] == r for link in self.config.get("gas_corridors", [])):
                    access = .7
                public *= access
            if c in LUXURY:
                development = self.realms[r]["development_index"]
                public *= (.40 + 1.45 * development ** 1.35) if c in PARCELS or c in {"luxury", "silk", "furs", "incense"} else .74 + .53 * development
            if self.balanced:
                public *= DEMAND_FACTORS.get(c, 1)
                if c == "coal":
                    latitude = abs(self.realms[r]["trade_anchor"][1] / self.network.height - .5)
                    public *= min(.92, (.62 if self.raw[r, c] else .45) + .50 * latitude)
                if c in FOOD:
                    local = sum(n for n, _ in self.raw[r, c]) + sum(
                        p["potential_output_tonnes_year"] / 12 * .65 for p in self.plants[r] if p["commodity"] == c)
                    food_imports[r] += max(0, public - local) * self.anchor[c] * 1.25
            self.demand[r, c] = public
            fx_base[r] += row["indicative_imports_tonnes_year"] * self.anchor[c] / 12
        for r, nation in self.realms.items():
            p = nation["pop_m"] * 1_000_000
            dev = nation["development_index"]
            override = self.config.get("realms", {}).get(r, {})
            farm = sum(n for (owner, c), rows in self.raw.items() if owner == r and c in FARMS for n, _ in rows)
            port_total = sum(self.network.ports[key]["monthly_tonnes"] for key in self.network.port_ids[r])
            institutions = {"estate_share": round(max(.20, .56 - .34 * dev), 3),
                            "tax_rate": round(.095 + .09 * dev, 3), "tariff_rate": .055, "export_duty": .025,
                            "government": "Mixed crown, estates and private markets", "confidence": "Scenario estimate"}
            if self.config.get('military_industrial_stage',0)>=7:
                for k,limit in (('tax_rate',.45),('tariff_rate',.50),('export_duty',.35)):
                    if k in override:institutions[k]=max(0,min(limit,float(override[k])))
            estimated_services = p * (22 + 49 * dev) / 12
            per_city = sorted(self.network.cities[r], key=lambda pair: pair[0]["name"])
            city_weights = [(city["id"], max(1., len([x for x in self.plants[r] if x.get("city_id") == city["id"]]) + 1.5)
                             + (2 if city["id"] in self.network.port_ids[r] else 0)) for city, _ in per_city]
            urban_share = override.get("urban_share", min(.66, max(.12, .12 + .39 * dev + min(.08, port_total / max(p, 1)))))
            urban = round(p * urban_share) if city_weights else 0
            weight = sum(n for _, n in city_weights)
            urban_left = urban
            settlements = {}
            for i, (cid, n) in enumerate(city_weights):
                assigned = round(urban * n / weight) if i + 1 < len(city_weights) else urban_left
                settlements[cid] = assigned
                urban_left -= assigned
            starting_fx = round(max(fx_base[r] * 3.2, estimated_services * .15, 150_000))
            credit = round(max(fx_base[r] * 2.2, estimated_services * .11, 100_000))
            if self.balanced:
                food_finance = food_imports[r] * override.get("food_credit_months", 0)
                starting_fx += round(food_finance * .45)
                credit += round(food_finance * .55)
            profile = {**institutions, "population": round(p), "army": nation["army"], "warships": nation["warships"],
                       "development": dev, "urban_share": round(urban_share, 4), "rural_population": round(p) - urban,
                       "settlements": settlements, "agricultural_tonnes_month": round(farm),
                       "services_value_month": round(estimated_services), "opening_fx": starting_fx, "credit_limit": credit,
                       "mobilization": 0, "export_conversion": .10,
                       "merchant_payload": {m: round(port_total * frac * (.55 + dev))
                                            for m, frac in [("general", .78), ("bulk", .49), ("tanker", .40)]},
                       "reserve_months": {"food": 1.5, "fuel": 1.1, "other": .65}, **override}
            self.profiles[r] = profile
            self.cash[r, "fx"] = profile["opening_fx"]
            for actor, factor in zip(ACTORS, (.85, 1.7, .55, .4)):
                self.cash[r, actor] = round(estimated_services * factor)
            for c in self.commodities:
                public = self.demand.get((r, c), 0)
                requirements = public + self.recipes[r, c]
                opening = profile.get("opening_stock_months", 2.15 if c in FOOD else 1.55 if c in FUEL else 1.12)
                if c in {"silk", "gold", "gems", "pearls", "gas"}:
                    local = sum(n for n, _ in self.raw[r, c])
                    requirements = min(requirements, public + .7 * local)
                self.stocks[r, c] = units(requirements * opening)
        self.cash[BANK] = round(sum(p["credit_limit"] for p in self.profiles.values()) * self.config.get("bank_funding_share", .72))
        self.opening_money = sum(self.cash.values())

    def transfer(self, month, category, origin, destination, amount):
        if self.floating:
            return currency.exchange(self, month, category, origin, destination, amount)
        amount = money(min(amount, self.cash[origin]))
        if amount <= 0 or origin == destination:
            return 0
        self.cash[origin] = money(self.cash[origin] - amount)
        self.cash[destination] = money(self.cash[destination] + amount)
        if origin[0] in self.realms:
            month.finance[origin[0], category + "_paid"] += amount
        if destination[0] in self.realms:
            month.finance[destination[0], category + "_received"] += amount
        if origin[0] != destination[0]:
            month.external[origin[0], "out"] += amount
            month.external[destination[0], "in"] += amount
        return amount

    def crown_part(self, c):
        return self.crown_share.get(c, .17 if c in PUBLIC else .05)

    def needs(self, r, c, month):
        p = self.profiles[r]
        latitude = self.realms[r]["trade_anchor"][1] / self.network.height - .5
        winter = (1 + .115 * min(1, abs(latitude) * 2.5) * cos(2 * pi * (month - (1 if latitude < 0 else 7)) / 12)) if c in FUEL else 1
        # Families that reacted to prices have already changed the national figure; undo that before splitting it.
        change, blend = self.family.get((r, c), (1, 1)) if self.react else (1, 1)
        work = sum(self.work.get((r, c), {}).values()) if real_uses.active(self) and self.react else 0
        public = units((self.demand.get((r, c), 0) - work) / blend * winter * p.get("demand_multiplier", 1))
        # Use the existing aggregate exactly once. Military and government are its components.
        army = p["army"] + self.procurement.recruited[r]
        fleet = p["warships"] + self.procurement.commissioned[r]
        army_per_capita = army * 8 / max(1, p["population"])
        fleet_per_capita = fleet * 6500 / max(1, p["population"]) if c in {"refined", "steel"} else 0
        force_fraction = min(.9, self.force_share.get(c, 0) * (.62 + min(.65, (army_per_capita + fleet_per_capita) * 12)))
        mobilization = p["mobilization"] if p.get("mobilization_month", 1) <= month <= p.get("mobilization_end", self.periods) else 0
        forces = units(public * force_fraction * p.get("forces_multiplier", 1) * (1 + mobilization * .65))
        crown = units(public * self.crown_part(c) * (1 - force_fraction))
        if self.balanced and c in self.arms:
            crown = units(public * .05)
            forces = units(public * .95 * p.get("forces_multiplier", 1) * (1 + mobilization * .65) * arms.orders(self, r, c, month))
        if p["army"] and army != p["army"]:
            forces = units(forces * (1 + .55 * (army - p["army"]) / p["army"]))
        if c == "refined" and fleet != p["warships"]:
            forces += units((fleet - p["warships"]) * 35)
        if self.war:
            forces = units(war.order(self, r, c, forces))
        if self.balanced and c in self.arms:
            return 0, crown, forces
        return max(0, units((public * (1 - force_fraction) - crown) * change + work)), crown, forces

    def fuel_claim(self, key, month):
        planned = self.recipes[key]
        working = min(planned, max(planned * .32, month.intermediate[key] * .65 + self.recent_inputs[key] * .55))
        return sum(month.goods[key]["needs"]) + working

    def working_inputs(self,key):
        planned=self.recipes[key]
        if self.config.get('recovery_stage',0)>=2:
            return min(planned,max(planned*.75,self.recent_inputs[key]*1.45))
        return min(planned,max(planned*.40,self.recent_inputs[key]*1.35)) if self.config.get("stabilization_stage",0)>=2 else planned

    def reserve(self, r, c):
        profile = self.profiles[r]
        name = "food" if c in FOOD else "fuel" if c in FUEL else "other"
        reserve=profile["reserve_months"][name] * (self.demand.get((r, c), 0) + self.working_inputs((r,c)))
        if self.config.get('recovery_stage',0)>=2:
            # Working stocks are reserved for consumers with genuine demand, not idle plants twice.
            reserve=profile['reserve_months'][name]*(self.demand.get((r,c),0)+self.working_inputs((r,c))*.70)
        return reserve

    def monthly_output(self, month, number):
        for (r, c), rows in self.raw.items():
            def season(latitude):
                if c not in FARMS or c in {"fish", "livestock", "rubber"}:
                    return 1 + (.065 if c == "fish" else 0) * cos((number - 8) * pi / 6)
                return 1 + (.18 + .29 * abs(latitude)) * cos((number - (9 if latitude < 0 else 3)) * pi / 6)
            potential = units(sum(n * season(lat) for n, lat in rows) * self.profiles[r].get("production_multiplier", 1) * living.raw(self, r, c))
            qty = potential
            if self.balanced and c in EXPORT_FUELS:
                key = r, c
                mode = cargo(c)
                local = self.demand.get(key, 0) + max(.35 * self.recipes[key], self.recent_inputs[key] * 1.15)
                loading = sum(self.network.ports[k]["capacity"].get(mode, 0) for k in self.network.port_ids[r])
                throughput = max(loading, self.prior_exports[key] * 1.25)
                # Keep finite yard/tank room, including at producers using inland freight.
                storage = (2.8 * max(potential * .50, local + throughput) if c == "oil" else
                           2.4 * max(potential * .34, local + loading * .55 + self.prior_exports[key]))
                qty = min(qty, units(max(0, storage + local + throughput - self.stocks[key])))
            elif c in {"oil", "gas"}:
                local = max(self.demand.get((r, c), 0) + self.recipes[r, c], 1)
                loadout = (sum(p["monthly_tonnes"] for p in self.config.get("gas_corridors", []) if p["seller"] == r)
                           if c == "gas" else self.prior_exports[r, c] * 1.25 + sum(
                               self.network.ports[k]["capacity"].get("tanker", 0) for k in self.network.port_ids[r]) * .65)
                storage = (1.3 if c == "gas" else 2.8) * (local + loadout)
                qty = min(qty, units(max(0, storage + local + loadout - self.stocks[r, c])))
            elif c in FARMS - {"fish", "livestock"}:
                qty = units(qty * (.90 + .10 * self.prior_farm_access[r]))
            if self.campaign and c not in EXPORT_FUELS | {"gas"}:
                key = r, c
                monthly = self.demand.get(key, 0) + max(self.recent_inputs[key] * 1.15, self.recipes[key] * .35)
                room = (4.5 if self.config.get("recovery_stage",0)>=2 else 3.4) * max(potential * .42, monthly + self.prior_exports[key] * .9)
                qty = min(qty, units(max(0, room + monthly - self.stocks[key])))
            month.curtailed[r, c] += potential - qty
            self.stocks[r, c] += qty
            month.production[r, c] += qty
        for r, plants in self.plants.items():
            for i, stage in enumerate(STAGES):
                stage = stage | {c for c, v in GOODS.items() if v[4] == i and c in self.anchor} | {c for c, k in new_industries.STAGE.items() if k == i} | {c for c, k in luxuries.STAGE.items() if k == i} | (arms.GOODS.keys() if i == 2 else set())
                batch = [row for row in plants if row["commodity"] in stage]
                demand = Counter()
                ration = {}
                for row in batch:
                    for c, n in row["potential_inputs_tonnes_year"].items():
                        demand[c] += n / 12 * (market_response.run_rate(self, r, row) if self.react else 1)
                for c, n in demand.items():
                    protected = sum(self.needs(r, c, number)) * (1 if c in FOOD else .70)
                    if self.config.get('recovery_stage',0)>=2 and c not in FOOD:protected=sum(self.needs(r,c,number))*.45
                    if self.config.get('recovery_stage',0)>=3:protected+=self.development.reserved[r,c]
                    ration[c] = min(1, max(0, self.stocks[r, c] - protected) / n) if n else 1
                rubber_need = sum(row.get("optional_market_inputs", {}).get("rubber", 0) / 12 for row in batch
                                  if row.get("rubber_sensitive_output"))
                rubber_reserve = .65 * sum(self.needs(r, "rubber", number)) if rubber_need else 0
                rubber_cover = min(1, max(0, self.stocks[r, "rubber"] - rubber_reserve) / rubber_need) if rubber_need else 1
                output = Counter()
                for row in batch:
                    recipes = row["potential_inputs_tonnes_year"]
                    slow = real_uses.slow(self, row["commodity"])
                    input_factor = min((ration[c] for c, n in recipes.items() if n > 0 and c not in slow), default=1)
                    rubber_sensitive = row.get("rubber_sensitive_output", 0)
                    factor = input_factor * (1 - rubber_sensitive * (1 - rubber_cover))
                    if self.development:
                        factor *= self.profiles[r].get("industrial_operating_factor", 1)
                    if self.react:
                        factor *= market_response.run_rate(self, r, row) * real_uses.fitness(self, r, row) * living.works(self, r, row["commodity"]) * levers.at_work(self, r)
                    if self.campaign:
                        key = r, row["commodity"]
                        nominal = row["potential_output_tonnes_year"] / 12
                        use = self.demand.get(key, 0) + self.recent_inputs[key] * 1.08
                        if self.config.get('military_industrial_stage',0)>=5:use+=max(0,self.working_inputs(key)-self.recent_inputs[key])*.55+month.procurement_orders[key]+self.development.reserved[key]
                        room = 3.2 * max(nominal * .65, use + self.prior_exports[key] * .90)
                        factor = min(factor, max(0, (room + use - self.stocks[key] - output[row["commodity"]]) / nominal)) if nominal else 0
                    produced = units(row["potential_output_tonnes_year"] / 12 * factor * self.profiles[r].get("industrial_efficiency",1))
                    output[row["commodity"]] += produced
                    for c, annual in recipes.items():
                        if c in slow:
                            real_uses.draw(self, month, r, row, c, annual / 12 * factor, number)
                            continue
                        used = min(units(annual / 12 * factor), units(self.stocks[r, c]))
                        self.stocks[r, c] -= used
                        month.intermediate[r, c] += used
                    for c, annual in row.get("optional_market_inputs", {}).items():
                        if real_uses.active(self) and c in real_uses.table(self, "SMALL_INPUTS").get(row["commodity"], {}):
                            real_uses.draw(self, month, r, row, c, annual / 12 * factor, number)
                            continue
                        protected = rubber_reserve if c == "rubber" and rubber_sensitive else sum(self.needs(r, c, number))
                        used = min(units(annual / 12 * factor), units(max(0, self.stocks[r, c] - protected - (self.development.reserved[r,c] if self.config.get("recovery_stage",0)>=3 else 0))))
                        self.stocks[r, c] -= used
                        month.intermediate[r, c] += used
                    limited = [c for c in recipes if c not in slow and input_factor < .999 and abs(ration[c] - input_factor) < .00001]
                    if rubber_sensitive and rubber_cover < .999:
                        limited.append("rubber")
                    month.industry[row["id"]] = [produced, sorted(limited)]
                for c, n in output.items():
                    self.stocks[r, c] += n
                    month.production[r, c] += n

    def use_goods(self, month, number):
        for r in self.realms:
            public = {}
            for c in self.commodities:
                key = r, c
                wants = self.needs(r, c, number)
                # A shortage is visible by actor. Household staples take precedence.
                order = (2, 0, 1) if war.first(self, r) else (0, 1, 2) if c in FOOD or (self.config.get("stabilization_stage",0)>=2 and not self.profiles[r].get("mobilization",0) and c != "uranium" and c not in self.arms) else (2, 0, 1)
                used = [0., 0., 0.]
                for i in order:
                    available = units(max(0,self.stocks[key]-(self.development.reserved[key] if self.config.get("recovery_stage",0)>=3 else 0)))
                    used[i] = min(wants[i], available)
                    self.stocks[key] -= used[i]
                public[c] = wants, used
            alternatives = [("rice", "wheat", 1), ("wheat", "rice", 1)]
            if self.balanced:
                alternatives.extend([("wheat", "food", .76), ("rice", "food", .76),
                                     ("fish", "livestock", .80), ("livestock", "fish", .80),
                                     ("food", "canned_food", 1.2)])
            if self.config.get("stabilization_stage",0)>=4:
                alternatives.extend([("wheat","flour",1.10),("rice","milled_rice",1.08),("fish","canned_fish",1.0),("livestock","meat_dairy",1.0),("food","flour",.80),("food","milled_rice",.80),("food","meat_dairy",.95),("food","canned_fish",.95),("flour","wheat",.83),("milled_rice","rice",.84),("canned_fish","fish",.80),("meat_dairy","livestock",.80)])
            for wanted, alternate, equivalent in alternatives:
                if wanted not in public or alternate not in public:continue
                wants, used = public[wanted]
                alternate_key = r, alternate
                keep = (sum(public[alternate][0]) * (.85 if alternate == "food" else .42)
                        if self.balanced else .30 * self.reserve(r, alternate))
                excess = max(0, self.stocks[alternate_key] - keep - (self.development.reserved[alternate_key] if self.config.get("recovery_stage",0)>=3 else 0))
                for actor in (0, 1, 2):
                    gap = max(0, wants[actor] - used[actor] - month.substituted[r, wanted, actor])
                    fraction = .98 if self.balanced else .88 if actor == 0 else .95
                    consumed = units(min(excess, gap * fraction / equivalent))
                    fill = units(consumed * equivalent)
                    excess -= consumed
                    self.stocks[alternate_key] -= consumed
                    month.substituted[r, wanted, actor] += fill
                    month.substituted_stock[alternate_key] += consumed
                    month.substitution_source[r, alternate, actor] += consumed
            for c, (wants, used) in public.items():
                key = r, c
                open_stock = month.goods[key]["open"]
                replaced = [month.substituted[r, c, actor] for actor in range(3)]
                month.domestic[key] = sum(used) + month.substituted_stock[key]
                input_gap = max(0, self.recipes[key] - month.intermediate[key])
                final_gap = units(sum(wants) - sum(used) - sum(replaced))
                shortage = final_gap + units(input_gap)
                base = self.anchor[c] * (currency.import_cost(self, r, c) if self.floating else 1)
                target = self.reserve(r, c)
                scarcity = shortage
                if self.balanced and c in EXPORT_FUELS:
                    active_claim = min(self.recipes[key], max(self.recipes[key] * .32, self.recent_inputs[key] * 1.15))
                    scarcity = final_gap + max(0, active_claim - month.intermediate[key] - self.stocks[key])
                    target = self.profiles[r]["reserve_months"]["fuel"] * (sum(wants) + active_claim)
                shortage_ratio = scarcity / max(1, self.recipes[key] + sum(wants))
                slack = max(0, self.stocks[key] - target) / max(1, self.stocks[key])
                result = base * (1 + (.85 if c in LUXURY else .56) * min(1, shortage_ratio) - (.27 if c in LUXURY else .18) * slack + (.16*self.global_pressure[c] if self.config.get("stabilization_stage",0)>=2 else 0))
                self.prices[key] = round(self.prices[key] * .64 + result * .36, 3) if not reform.on(self, "prices") else free_market.new_price(self, month, r, c, wants, final_gap, target)
                month.goods[key] = {"open": open_stock, "produced": month.production[key], "arrived": month.imports[key],
                                    "use": used, "needs": wants, "input": month.intermediate[key], "substituted": replaced,
                                    "substitute_out": month.substituted_stock[key], "curtailed": month.curtailed[key],
                                    "input_need": round(self.recipes[key], 5), "shortage": shortage,
                                    "reserve": round(target, 2), "price": self.prices[key]}
                if self.balanced:
                    month.goods[key].update(final_shortage=final_gap, unused_factory_capacity=units(input_gap))

    def _active(self, number, kind):
        return tuple(row for row in self.config.get(kind, []) if self.diplomacy.applies(row, number))

    @lru_cache(maxsize=5500)
    def _port_pairs(self, exporter, importer, mode):
        pairs = []
        for src in self.network.port_ids[exporter]:
            for dst in self.network.port_ids[importer]:
                a, b = self.network.ports[src], self.network.ports[dst]
                if mode in a["nodes"] and mode in b["nodes"]:
                    x, y = a["point"], self.network.unwrap(a["point"], b["point"])
                    pairs.append((sqrt((x[0]-y[0])**2 + (x[1]-y[1])**2), src, dst))
        return sorted(pairs)

    def _feeder_id(self, path, port, c, out):
        key = f'{port}/{c}/{"out" if out else "in"}'
        self.feeders.setdefault(key, path)
        return key

    @lru_cache(maxsize=100000)
    def options(self, exporter, importer, c, closed_ports, closed_passages):
        mode = cargo(c)
        land = self.network.overland(exporter, importer, c)
        options = [(land, None, None)] if land else []
        if mode == "land":
            # This opening year has no mapped gas pipeline or dedicated marine carrier.
            allowed = any(row["seller"] == exporter and row["buyer"] == importer
                          for row in self.config.get("gas_corridors", []))
            return options if allowed else []
        used_sources, used_targets = set(), set()
        for _, src, dst in self._port_pairs(exporter, importer, mode):
            if src in closed_ports or dst in closed_ports:
                continue
            if self.campaign and len(options) >= 5 and src in used_sources and dst in used_targets and not closed_passages:
                continue
            origin = self.network.feeder(src, c, True)
            if origin is None:
                continue
            target = self.network.feeder(dst, c, False)
            if target is None:
                continue
            regular = self.network.sea(src, dst, mode)
            if regular:
                options.append((regular, origin, target))
                used_sources.add(src)
                used_targets.add(dst)
                if closed_passages:
                    alternative = self.network.sea(src, dst, mode, closed_passages)
                    if alternative and alternative["id"] != regular["id"]:
                        options.append((alternative, origin, target))
        if pacts.active(self):
            options.extend(pacts.options(self, exporter, importer, c, mode, closed_passages))
        return options

    def _quotations(self, exporter, importer, c, number, terms, closed_ports, closed_passages):
        asked = free_market.ask(self, exporter, c) * terms.get("surcharge", 1)
        supplier_total=sum(self.recent_suppliers[importer,c,q] for q in self.realms) if self.config.get("stabilization_stage",0)>=5 else 0
        for route, origin, target in levers.routes(self, exporter, importer, c, closed_ports, closed_passages):
            mode = route["mode"]
            inland = route.get("cost_km", 0) if origin is None else origin["cost_km"] + target["cost_km"]
            speed = SPEED.get(mode, 350)
            if mode == "land":
                freight = .006 * inland + .25
                days = max(1, ceil(inland / 300 + 1))
                handling = .35
            else:
                freight = route["km"] * {"tanker": .00107, "bulk": .00138, "general": .00202}[mode] + .0042 * inland + .18
                days = ceil(route["km"] / speed + 3 + inland / 340)
                handling = {"general": 1.35, "bulk": .78, "tanker": 1.04}[mode]
            price, freight = pacts.price(route, asked, freight)
            price += levers.toll(self, route, exporter, importer)
            fee, landing, _ = crowding.bill(self, route, exporter, importer, c)
            price += fee
            agreed = {**terms, "landing": landing} if landing else terms     # what the buyer pays its own crowded harbor
            premium = (price + freight) * insurance.rate(self, route, exporter, importer, terms["risk"])
            duty = price * terms["tariff"] + landing
            delivered = price + freight + handling + premium + duty
            priority = delivered * (1 + days * .0018 + terms["bias"]) * arms.loyalty(self, importer, exporter, c)
            if self.config.get("stabilization_stage",0)>=5:
                score=self.diplomacy.score(exporter,importer,number); share=self.recent_suppliers[importer,c,exporter]/max(1,supplier_total)
                if cool(self.diplomacy,exporter,importer,number) and c in ESSENTIAL | {"iron","steel","machinery","fertilizer","rubber"}:priority*=1+max(0,share-.35)*.25
                elif share>.65 and c in ESSENTIAL:priority*=1+(share-.65)*.10
            yield (priority, route["id"], exporter, route, origin, target, price, freight, handling, premium, duty, days, agreed)

    def border_capacity(self, key):
        """Tonnes a month that can cross the land border between two nations."""
        cap = self.config.get("border_tonnes_month", 148_000)
        if self.config.get('military_industrial_stage',0)>=6:cap*=1+min(self.development.data[x]['rail_gain'] for x in key)
        return (cap + getattr(self, "border_works", {}).get(key, 0)) * min(real_uses.effect(self, r, "transport") for r in key)

    def _capacity(self, month, importer, c, option, days_in_month):
        _, _, exporter, route, _, _, _, _, _, _, _, days, terms = option
        mode = route["mode"]
        quota = terms["quota"] - month.quota[exporter, importer, c]
        carrier = None
        limits = [(quota, "Trade quota")]
        if mode == "land":
            key = tuple(sorted((exporter, importer)))
            cap = self.border_capacity(key)
            if c == "gas":
                cap = next(row["monthly_tonnes"] for row in self.config["gas_corridors"] if row["seller"] == exporter and row["buyer"] == importer)
            limits.append((cap - month.corridor[key] - pacts.kept(self, key, cap, self.current_month, importer, c), "Land corridor capacity"))
        else:
            discharge = self._transit_month(days)
            for port, n in ((route["from_port"], self.current_month), (route["to_port"], discharge)):
                p = self.network.ports[port]
                kept = pacts.kept(self, port, p["monthly_tonnes"], n, importer, c)
                liners = new_industries.liner_room(self, port, p["monthly_tonnes"], n, c)
                limits.extend([(p["monthly_tonnes"] - self.port_commitments[n, port, "total"] - kept - liners, "Port handling capacity"),
                               (p["capacity"][mode] - self.port_commitments[n, port, mode] - kept - (liners if mode == "general" else 0), "Specialized berth capacity")])
                if n <= self.periods and any(port in row.get("close_ports", []) for row in self._active(n, "disruptions")):
                    limits.append((0, "Port closed on handling date"))
            for gate in route["passages"]:
                n = self._transit_month(ceil(days * route["passage_positions"][gate]))
                limits.append((self.network.gates[gate]["monthly_tonnes"] - self.gate_commitments[n, gate], "Passage capacity"))
                if n <= self.periods and any(gate in row.get("close_passages", []) for row in self._active(n, "disruptions")):
                    limits.append((0, "Passage closed on crossing date"))
            for zone, (first, last) in route.get("zones", {}).items():
                start = self._transit_month(floor(days * first))
                finish = self._transit_month(ceil(days * last))
                if any(any(row["id"] == zone for row in self._active(n, "zones")) for n in range(start, min(finish, self.periods) + 1)):
                    limits.append((0, "Restricted waters during voyage"))
            limits.extend(pacts.limits(self, month, route, importer, c))
            # Budget every voyage across both directions. Charterers need access to the service at an endpoint.
            carriers = {exporter, importer}
            carriers.update(r for r in self.config.get("charter_realms", []) if r in self.realms and all(
                self.diplomacy.stance(r, party, self.current_month) != "war" for party in (exporter, importer)))
            sail_days = ceil(route["km"] / SPEED[mode] * 2 + 6)
            # Carry outstanding ship-days into subsequent months and constrain every affected month's budget.
            periods = tuple(self._fleet_slices(sail_days, days_in_month))
            def merchant_capacity(r):
                payload = self.profiles[r]["merchant_payload"].get(mode, 0)
                return min((self._month_length(self.current_month + offset) * payload -
                            self.fleet_commitments[self.current_month + offset, r, mode]) / allocated
                           for offset, allocated in periods)
            carrier = max(sorted(carriers), key=merchant_capacity)
            limits.append((merchant_capacity(carrier), "Merchant fleet capacity"))
        if luxuries.mailed(self, c):
            limits = [row for row in limits if row[1] not in luxuries.CROWDED]
        cap, reason = min(limits)
        return cap, reason, carrier

    def _transit_month(self, days):
        return self._arrival_period(self.dispatch_date, days)

    @lru_cache(maxsize=2600)
    def _arrival_period(self, dispatch, days):
        when = dispatch + timedelta(days=days)
        return (when.year - self.year) * 12 + when.month

    @lru_cache(maxsize=300)
    def _month_length(self, n):
        yr = self.year + (n - 1) // 12
        m = (n - 1) % 12 + 1
        return ((date(yr, m, 28) + timedelta(days=4)).replace(day=1) - date(yr, m, 1)).days

    @lru_cache(maxsize=2600)
    def _fleet_months(self, number, remaining, days, dispatch_day):
        offset = 0
        free = days - dispatch_day + 1
        output = []
        while remaining > 0:
            allocated = min(remaining, free)
            output.append((offset, allocated))
            remaining -= allocated
            offset += 1
            free = self._month_length(number + offset)
        return tuple(output)

    def _fleet_slices(self, remaining, days):
        return self._fleet_months(self.current_month, remaining, days, self.dispatch_day)

    def _dispatch(self, month, importer, c, number, quantity, option, carrier, days_in_month):
        _, route_key, exporter, route, origin, target, quote, freight, handling, premium, duty, days, terms = option
        mode = route["mode"]
        dispatch = self.dispatch_date
        arrival_date = dispatch + timedelta(days=days)
        arrival = (arrival_date.year - self.year) * 12 + arrival_date.month
        carrier_realm = carrier or exporter
        load = 0 if luxuries.mailed(self, c) else quantity     # room taken in trains, ports and straits
        domestic_carriage = self.campaign and carrier_realm == importer
        insured = insurance.insured(self, route)     # the premium goes to an insurer abroad, whoever owns the ship
        foreign_carriage = (0 if domestic_carriage else freight) + (premium if insured or not domestic_carriage else 0)
        paid_out = money(quantity * (quote + handling / 2 + foreign_carriage))
        # Put the import tariff and domestic terminal fees through the local treasury, outside FX.
        # Tariffs and home carriage are paid in home money.
        local = 1 / self.rate[importer] if self.floating else 1
        dues = money(quantity * local * (duty + handling / 2 + (freight + (0 if insured else premium) if domestic_carriage else 0)))
        local_conversion = money(max(0, dues + .02 - self.cash[importer, "merchants"]))
        cost = paid_out + (0 if self.floating else local_conversion) + .03
        if self.cash[importer, "fx"] < cost:
            borrowed = money(cost - self.cash[importer, "fx"])
            actual = self.transfer(month, "credit_draw", BANK, (importer, "fx"), borrowed)
            self.debt[importer] = money(self.debt[importer] + actual)
        self.transfer(month, "trade_working_capital", (importer, "fx"), (importer, "merchants"), local_conversion)
        supplier = self.transfer(month, "cargo", (importer, "fx"), (exporter, "fx"), quantity * quote)
        carrier_origin = (importer, "merchants" if domestic_carriage else "fx")
        carrier_account = (carrier_realm, "estates_firms" if domestic_carriage else "merchants" if carrier_realm == importer else "fx")
        freight_paid = self.transfer(month, "freight", carrier_origin, carrier_account, quantity * (freight - pacts.freight_toll(route)) * (local if domestic_carriage else 1))
        if insured:
            insurance_paid = self.transfer(month, "insurance", (importer, "fx"), insurance.POOL, quantity * premium)
            insurance.account(self, importer, insurance_paid)
        else:
            insurance_paid = self.transfer(month, "insurance", carrier_origin, carrier_account, quantity * premium * (local if domestic_carriage else 1))
        origin_fee = self.transfer(month, "foreign_handling", (importer, "fx"), (exporter, "fx"), quantity * handling / 2)
        landing = terms.get("landing", 0)
        tariff = self.transfer(month, "import_tariff", (importer, "merchants"), (importer, "crown"), quantity * (duty - landing) * local)
        destination_fee = self.transfer(month, "domestic_handling", (importer, "merchants"), (importer, "estates_firms"), quantity * (handling / 2 + landing) * local)
        export_pool = (exporter, "estates_firms" if self.floating else "merchants" if self.campaign else "fx")
        earned = supplier / self.rate[exporter] if self.floating else supplier
        if not self.floating and self.config.get('recovery_stage',0)>=1:
            # Pay the local producer from realized export earnings; retain the rest as working FX.
            self.transfer(month,'export_currency_conversion',(exporter,'fx'),export_pool,supplier*.38)
        export_duty = self.transfer(month, "export_duty", export_pool, (exporter, "crown"), earned * terms["export_duty"])
        producer_settlement = self.transfer(month, "producer_export_settlement", export_pool, (exporter, "estates_firms"),
                                            supplier * (1 - terms["export_duty"]) * self.profiles[exporter]["export_conversion"])
        toll = pacts.settle(self, month, route, quantity)
        levers.pass_straits(self, month, route, exporter, importer, quantity)
        crowding.settle(self, month, route, exporter, importer, c, quantity)
        carried = freight_paid + (0 if insured else insurance_paid) + (toll if pacts.freight_toll(route) else 0)
        if abs(tariff + destination_fee + (carried if domestic_carriage else 0) - dues) > .031:
            raise ValueError("Unfunded local trade charges")
        if abs(supplier + origin_fee + (insurance_paid if insured else 0) + (0 if domestic_carriage else carried) - paid_out) > .031:
            raise ValueError("Unfunded foreign trade charges")
        if self.free:
            free_market.note_import(self, importer, c, quantity, option)
        self.stocks[exporter, c] -= quantity
        self.expected[importer, c] += quantity
        month.exports[exporter, c] += quantity
        if self.config.get("stabilization_stage",0)>=5:self.recent_suppliers[importer,c,exporter]+=quantity
        arms.deliver(self, importer, exporter, c, quantity)
        month.trade[importer, "ordered_tonnes"] += quantity
        month.trade[exporter, "exported_tonnes"] += quantity
        month.trade[importer, "delivered_cost"] += supplier + carried + (insurance_paid if insured else 0) + origin_fee + tariff + destination_fee
        month.quota[exporter, importer, c] += quantity
        if mode == "land":
            month.corridor[tuple(sorted((exporter, importer)))] += load
            pacts.book(self, importer, c, [(number, tuple(sorted((exporter, importer))))], quantity)
        else:
            for port, n in ((route["from_port"], number), (route["to_port"], arrival)):
                self.port_commitments[n, port, "total"] += load
                self.port_commitments[n, port, mode] += load
            new_industries.book_liner(self, c, [(number, route["from_port"]), (arrival, route["to_port"])], load)
            pacts.book(self, importer, c, [(number, route["from_port"]), (arrival, route["to_port"]), *((number, p) for p in route.get("pact", {}).get("pairs", ()))], quantity)
            for gate in route["passages"]:
                n = self._transit_month(ceil(days * route["passage_positions"][gate]))
                self.gate_commitments[n, gate] += load
            for offset, allocated in self._fleet_slices(ceil(route["km"] / SPEED[mode] * 2 + 6), days_in_month):
                self.fleet_commitments[number + offset, carrier, mode] += load * allocated
        self.network.routes[route_key] = route
        row = {"id": len(self.shipments), "from": exporter, "to": importer, "commodity": c, "route": route_key,
               "depart": dispatch.isoformat(), "eta": arrival_date.isoformat(), "departure_month": number, "arrival_month": arrival,
               "tonnes": quantity, "carrier": carrier or exporter, "supplier": supplier, "freight": freight_paid,
               "insurance": insurance_paid, "origin_fee": origin_fee, "destination_fee": destination_fee,
               "tariff": tariff, "export_duty": export_duty, "producer_settlement": producer_settlement, "policy": terms["label"]}
        if insured:
            row["freight_abroad"] = freight_paid / local if domestic_carriage else freight_paid
        if origin:
            row["origin"] = self._feeder_id(origin, route["from_port"] + ("/pact" if "pact" in route else ""), c, True)
            row["destination"] = self._feeder_id(target, route["to_port"] + ("/pact" if "pact" in route else ""), c, False)
            row["crossings"] = {g: self._transit_month(ceil(days * route["passage_positions"][g])) for g in route["passages"]}
        self.shipments.append(row)
        self.scheduled[arrival].append(row)
        month.shipments.append(row["id"])
        return paid_out + (0 if self.floating else local_conversion)

    def trade_goods(self, month, number):
        horizon = range(number, min(number + 2, self.periods) + 1)
        disruptions = [row for month_number in horizon for row in self._active(month_number, "disruptions")]
        closed_ports = ()  # Arrival or departure booking checks the actual date.
        closed_passages = {p for row in disruptions for p in row.get("close_passages", [])}
        configured_ports = {p for row in disruptions for p in row.get("close_ports", [])}
        if configured_ports - self.network.ports.keys() or closed_passages - self.network.gates.keys():
            raise ValueError("A scenario closure refers to an unknown port or passage")
        closed_passages.update(z["id"] for month_number in horizon for z in self._active(month_number, "zones"))
        closed_passages = tuple(sorted(closed_passages))
        days = self._month_length(number)
        self.dispatch_day = min(23, days - 3)
        self.dispatch_date = date(self.year + (number - 1) // 12, (number - 1) % 12 + 1, self.dispatch_day)
        orders = []
        offer = {}
        food_budget = Counter()
        for (r, c), row in month.goods.items():
            reserve = self.reserve(r, c)
            key = (r, c)
            # Markets procure against replenishment needs and the near-term pipeline.
            working_inputs=self.working_inputs(key)
            target = reserve + (.85 if self.config.get("recovery_stage",0)>=2 else .52) * (working_inputs + sum(row["needs"]))
            # Do not buy goods that are covered by the next routine domestic harvest/run.
            domestic = sum(n for n, _ in self.raw[key]) + sum(
                plant["potential_output_tonnes_year"] / 12 for plant in self.plants[r] if plant["commodity"] == c)
            expected_supply = min(domestic * .82, (working_inputs + sum(row["needs"])) * .87)
            if self.config.get("stabilization_stage",0)>=2 and self.current_month>1:
                expected_supply=min(expected_supply,row["produced"]*.90)
            ask = units(target + min(row["shortage"], sum(row["needs"]) + self.recipes[key]) * .35
                        - self.stocks[key] - self.expected[key] - expected_supply * .7)
            margin = .14 * (working_inputs + sum(row["needs"]))
            offer[key] = units(self.stocks[key] - reserve - margin)
            if self.config.get('recovery_stage',0)>=2:
                # Exportable surplus after near-term local needs; retain a seasonal staple cushion.
                local=sum(row['needs'])+working_inputs
                floor=max(local*.80,reserve*.60) if row['produced']>=local*.90 else reserve
                offer[key]=units(self.stocks[key]-floor-margin*.5)
                if self.config.get('military_industrial_stage',0)>=2 and row['produced']>=local*1.15 and c in FOOD|{'phosphates','sulfur','salt'}:
                    offer[key]=units(self.stocks[key]-max(local*.9,reserve*.45)-margin*.35)
            if self.config.get('recovery_stage',0)>=3:
                reserved=self.development.reserved[key];offer[key]=units(offer[key]-reserved);ask=units(ask+reserved)
            if self.balanced:
                working = sum(row["needs"]) + working_inputs + month.procurement_orders[key]
                if c in EXPORT_FUELS:
                    working = self.fuel_claim(key, month)
                    # Idle plant lines cannot claim the same stock as actual users and exporters.
                    reserve = working * .95
                    ask = units(working * 1.4 - self.stocks[key] - self.expected[key] - expected_supply * .76)
                    offer[key] = units(self.stocks[key] - max(working * 1.16, working * 1.4 - expected_supply * .76))
                    row["reserve"] = round(reserve, 2)
                    row["available_for_export"] = offer[key]
                elif c in FOOD:
                    available = self.stocks[key] + self.expected[key]
                    # Value the near-term physical gap, not the country's entire planned food reserve.
                    imminent = max(0, sum(row["needs"]) * 1.08 - available - row["produced"] * .76)
                    food_budget[r] += imminent * self.anchor[c] * 1.25
                elif month.procurement_orders[key]:
                    ask = units(ask + month.procurement_orders[key])
            if ask >= lot(c) and offer[key] >= lot(c):
                # Match the net monthly position of a national stock pool.
                if self.stocks[key] + self.expected[key] >= target and row["shortage"] < lot(c) and not (self.config.get("recovery_stage",0)>=3 and month.procurement_orders[key]):
                    ask = 0
                elif reform.on(self,'exports'):
                    ask,offer[key]=reform.net_position(self,month,key,ask,offer[key],lot(c))
                else:
                    offer[key] = 0
            if ask >= lot(c):
                priority = choice(c, self.catalog[c]["category"])
                if self.campaign:
                    if self.campaign.is_essential(c):
                        claim = self.fuel_claim(key, month) if c in EXPORT_FUELS else sum(row["needs"]) + self.recent_inputs[key]
                        if self.config.get("stabilization_stage",0)>=2: claim=sum(row["needs"])+min(self.recent_inputs[key],self.working_inputs(key))
                        gap = max(0, 1.38 * claim - self.stocks[key] - self.expected[key] * .85 - row["produced"] * .85)
                        month.economic[r]["essential_budget"] += min(ask, gap) * self.anchor[c] * 1.28
                    priority = self.campaign.priority(month, r, c, priority)
                elif self.balanced:
                    priority = 0 if c in FOOD else priority + 1
                urgency = row["shortage"] / max(1, sum(row["needs"]) + self.recipes[key])
                if self.config.get('recovery_stage',0)>=2 and priority==2:
                    urgency+=.55*min(1,max(0,working_inputs-month.intermediate[key])/max(1,working_inputs))
                    if c in ('steel','machinery','chemicals','fertilizer','rubber','textiles','cement'):urgency+=.18
                if war.first(self, r) and (c in self.arms or month.goods[key]["needs"][2] > .25 * sum(month.goods[key]["needs"])):
                    priority = min(priority, 1)
                if reform.on(self,'exports'):
                    if c in self.arms:priority=min(priority,2)
                    urgency+=reform.cargo_urgency(self,c)
                orders.append((priority, -urgency, (list(self.realms).index(r) + 11 * number) % len(self.realms), r, c, ask))
        if self.campaign:
            self.campaign.set_budgets(month)
            self.development.trade_services(month, number) if self.development else self.campaign.clear_services(month, number, BANK)
            if banks.active(self):
                pass  # nations no longer hand each other free foreign money
            elif self.development and self.config.get("stabilization_stage",0)>=1:
                self.campaign.stabilize_clearing(month,number,BANK)
                if self.config.get("recovery_stage",0)>=1:self.campaign.recover_settlement(month,number,BANK)
            elif self.development and self.config.get("clearing_reform"):
                self.campaign.clear_services(month, number, BANK)
        if reform.on(self, "sellers"):
            return free_market.sell(self, month, number, orders, offer, closed_ports, closed_passages, days)
        for _, _, _, importer, c, ask in sorted(orders):
            minimum = lot(c)
            available = [r for r in self.realms if r != importer and offer[r, c] >= minimum]
            why = month.reasons[importer, c]
            if not available:
                why["No uncommitted export surplus"] += ask
                continue
            if self.campaign:
                if self.config.get('recovery_stage',0)>=10 and self.config.get('military_industrial_stage',0)<2:self.campaign.fund_order(month,importer,c,ask,BANK)
                credit = self.campaign.trade_credit_available(importer,BANK) if self.campaign else min(self.cash[BANK], max(0, self.profiles[importer]["credit_limit"] - self.debt[importer]))
                budget, budget_reason = self.campaign.cap(month, importer, c, credit)
                if budget <= .15 and self.config.get('military_industrial_stage',0)<2:
                    why[budget_reason] += ask
                    continue
            quotations = []
            refusals = Counter()
            for exporter in available:
                terms = self.diplomacy.terms(exporter, importer, c, number, self.profiles)
                if not terms["blocked"]:
                    quotations.extend(self._quotations(exporter, importer, c, number, terms, closed_ports, closed_passages))
                else:
                    refusals[terms["reason"]] += 1
            quotes = sorted(quotations, key=lambda quote: quote[:3])
            lowest = []
            seen = set()
            for quote in quotes:
                if quote[2] not in seen:
                    lowest.append({"realm": quote[2], "landed": round(sum(quote[6:11]), 3), "days": quote[11]})
                    seen.add(quote[2])
                    if len(lowest) == 4:
                        break
            month.competition[importer, c] = {"offers": lowest, "refusals": dict(refusals), "possible_sellers": len(available)}
            if not quotations:
                reason = "No compatible connected transport" if cargo(c) != "land" else "No licensed gas corridor"
                if sum(refusals.values()) == len(available):
                    reason = refusals.most_common(1)[0][0]
                why[reason] += ask
                continue
            remaining = ask
            for option in quotes:
                _, _, exporter, route, _, _, price, freight, handling, premium, duty, _, _ = option
                supply = offer[exporter, c]
                if supply < minimum:
                    continue
                if c in LUXURY:
                    profile = self.profiles[importer]
                    wealth = profile["development"]
                    settled = self.cash[importer, "households"] / max(profile["services_value_month"], 1)
                    willingness = self.anchor[c] * (1.05 + .45 * wealth + .34 * min(1, settled)) * (self.rate[importer] if self.floating else 1)
                    if price + freight + handling + premium + duty > willingness:
                        why["Luxury bid below delivered price"] += remaining
                        continue
                credit = self.campaign.trade_credit_available(importer,BANK) if self.campaign else min(self.cash[BANK], max(0, self.profiles[importer]["credit_limit"] - self.debt[importer]))
                budget_reason = "Foreign exchange or credit"
                bankable = max(0, self.cash[importer, "fx"] + credit - .15)
                if self.campaign:
                    budget, budget_reason = self.campaign.cap(month, importer, c, credit)
                    bankable = max(0, budget - .15)
                    if not bankable and self.config.get('military_industrial_stage',0)<2:
                        why[budget_reason] += remaining
                        break
                elif self.balanced and c not in FOOD and food_budget[importer]:
                    protected = min(food_budget[importer], bankable * .85)
                    bankable -= protected
                cap, reason, carrier = self._capacity(month, importer, c, option, days)
                at_home = self.campaign and carrier == importer
                external = price + handling / 2 + (0 if at_home else freight) + (0 if at_home and not insurance.insured(self, route) else premium)
                if self.campaign and self.config.get('military_industrial_stage',0)>=2 and cap>=minimum:
                    self.campaign.fund_order(month,importer,c,min(remaining,supply,cap),BANK,unit_cost=(external+max(0,(price+handling+duty+freight+premium)-external)) if self.config.get('military_industrial_revision',0)>=2 else None)
                    credit=self.campaign.trade_credit_available(importer,BANK);budget,budget_reason=self.campaign.cap(month,importer,c,credit);bankable=max(0,budget-.15)
                fx = bankable / external
                local = (bankable + self.cash[importer, "merchants"]) / (price + handling + duty + freight + premium) if not self.floating else fx
                qty, constraint = min((remaining, "Order filled"), (supply, "Supplier stock"), (cap, reason),
                                       (fx, budget_reason), (local, "Trade working capital"))
                qty = units(qty)
                if qty >= minimum:
                    cost = self._dispatch(month, importer, c, number, qty, option, carrier, days)
                    if self.campaign:
                        self.campaign.pay_import(month, importer, c, cost)
                    elif self.balanced and c in FOOD:
                        food_budget[importer] = max(0, food_budget[importer] - qty * external)
                    remaining -= qty
                    offer[exporter, c] -= qty
                    if remaining < minimum:
                        break
                why[constraint] += max(minimum, remaining)
            if remaining >= minimum:
                cause = why.most_common(1)[0][0] if why else "Offers committed to other buyers"
                why.clear()
                why[cause] = units(remaining)
            else:
                why.clear()

    def domestic_cash(self, month):
        summaries = {}
        for r, profile in self.profiles.items():
            gross = sum(month.production[r, c] * self.prices[r, c] for c in self.commodities)
            intermediate = sum(month.intermediate[r, c] * self.prices[r, c] for c in self.commodities)
            services = profile["services_value_month"]
            gdp = gross - intermediate + services
            if self.campaign:
                self.campaign.domestic_distributions(month, r, gross, services)
            if self.config.get('recovery_stage',0)>=9:
                wages,rents,levy=self.campaign.settle_local(month,r,gross,intermediate,services)
            else:
                pay_order = (0, 2, 1) if self.balanced else (0, 1, 2)
                if self.balanced:
                    payroll = profile["army"] * 2.4 + profile["warships"] * 42_000
                    self.transfer(month, "standing_force_payroll", (r, "crown"), (r, "households"), payroll)
                for i in pay_order:
                    label = "households" if i == 0 else "crown"
                    consumption = sum(month.goods[r, c]["use"][i] * self.prices[r, c] for c in self.commodities)
                    consumption += sum(month.substitution_source[r, c, i] * self.prices[r, c] for c in self.commodities)
                    self.transfer(month, "local_household_goods" if i == 0 else "government_procurement" if i == 1 else "forces_procurement",
                                  (r, label), (r, "estates_firms"), consumption)
                self.transfer(month, "household_services", (r, "households"), (r, "merchants"), services * .62)
                self.transfer(month, "public_services", (r, "crown"), (r, "merchants"), services * .29)
                wages = self.transfer(month, "production_wages", (r, "estates_firms"), (r, "households"),
                                      max(0, gross - intermediate) * (.63 - profile["estate_share"] * .24))
                wages += self.transfer(month, "commercial_wages", (r, "merchants"), (r, "households"), services * .47)
                rents = self.transfer(month, "estate_and_private_income", (r, "estates_firms"), (r, "households"),
                                      max(0, gross - intermediate) * (.09 + profile["estate_share"] * .20))
                levy = self.transfer(month, "direct_tax", (r, "households"), (r, "crown"), (wages + rents) * profile["tax_rate"])
                self.transfer(month, "enterprise_tax", (r, "estates_firms"), (r, "crown"),
                              max(0, gross - intermediate - wages * .6) * profile["tax_rate"] * .38)
                self.transfer(month, "household_transfers", (r, "crown"), (r, "households"), levy * .34)
            if self.config.get('recovery_stage',0)>=8:self.campaign.circulate_domestic_income(month,r)
            rate = self.config.get("monthly_credit_interest", .004)
            if self.campaign:
                rate = self.campaign.interest_rate(month, r, rate)
            interest = self.transfer(month, "credit_interest", (r, "fx"), BANK, self.debt[r] * rate)
            if self.campaign:
                principal = self.campaign.close(month, r, BANK)
            else:
                principal = self.transfer(month, "credit_repayment", (r, "fx"), BANK,
                                          min(self.debt[r] * .20, max(0, self.cash[r, "fx"] - profile["opening_fx"] * .45)))
            self.debt[r] = money(self.debt[r] - principal)
            if self.config.get('recovery_stage',0)>=8:
                # Disposable household income includes realized labor pay/transfers/dividends, net of taxes;
                # not withdrawals, bank loans or accounting estimates. GDP remains value added.
                extra=sum(month.finance[r,k] for k in ('standing_force_payroll_received','war_payroll_received','expanded_force_payroll_received','household_transfers_received','retained_earnings_households_received','commercial_surplus_households_received','commercial_income_households_received','productive_dividend_received'))
                household_disposable=max(0,wages+rents+extra-levy)
            else:household_disposable=wages+rents
            summaries[r] = {"gdp": money(gdp),"household_disposable_income":money(household_disposable), "production_value": money(gross), "intermediate_value": money(intermediate),
                            "services_value": services, "household_income": money(wages + rents), "debt": self.debt[r],
                            "interest": interest, "incoming_money": money(month.external[r, "in"]),
                            "outgoing_money": money(month.external[r, "out"]), "foreign_reserves": self.cash[r, "fx"], "clearing_deposit":self.campaign.clearing_deposits[r] if self.campaign else 0,
                            "cash": {actor: self.cash[r, actor] for actor in ACTORS},
                            "ledger": {cat: money(n) for (realm, cat), n in month.finance.items() if realm == r and n},
                            **({"military_finance":month.military_finance.get(r,{})} if self.config.get("warfighting_reform_stage",0) else {}),
                            "ordered_tonnes": round(month.trade[r, "ordered_tonnes"], 2),
                            "exported_tonnes": round(month.trade[r, "exported_tonnes"], 2),
                            "delivered_cost": money(month.trade[r, "delivered_cost"])}
        return summaries

    def run(self, on_year=None, stop_after=None):
        self.fleet_commitments = Counter()
        self.port_commitments = Counter()
        self.gate_commitments = Counter()
        for number in range(1, min(self.periods,stop_after or self.periods) + 1):
            self.current_month = number
            if self.config.get("stabilization_stage",0)>=5:
                self.recent_suppliers=Counter({k:v*.70 for k,v in self.recent_suppliers.items() if v>1})
            arms.wear_out(self)
            month = Month()
            living.start_month(self, number)
            relations.start_month(self, number)
            dynasties.start_month(self, month, number)
            levers.start_month(self, month, number)
            rulers.start_month(self, number)
            if self.campaign:
                self.campaign.begin(month, number)
            if self.war:
                war.start_month(self, month, number)
            if self.development:
                self.development.begin(month, number)
                if self.react:
                    market_response.start_month(self, month, number)
                if self.config.get('warfighting_reform_stage',0):
                    from warfighting_reform import fund
                    if banks.active(self):banks.start_month(self,month,number)
                    elif reform.on(self,'foreign_bonds'):reform.foreign_bonds(self,month,number)
                    modern.start_month(self,month)
                    if reform.on(self,"war_debts"):new_1942.pay_debts(self,month,number)
                    for r in self.realms:
                        fund(self,month,r,number)
                        if self.war:war.finance(self,month,r)
            for r in self.realms:
                for c in self.commodities:
                    month.goods[r, c] = {"open": self.stocks[r, c]}
            for row in self.scheduled[number]:
                key = row["to"], row["commodity"]
                landed = insurance.arrive(self, row)
                self.stocks[key] += landed
                self.expected[key] -= row["tonnes"]
                month.imports[key] += landed
                month.arrivals.append(row["id"])
            if reform.on(self,'contracts'):reform.release_arsenal(self,month,number)
            levers.ship(self, month, number)
            if self.config.get('recovery_stage',0)>=3:self.development.reserve_materials(month,number)
            if self.config.get('military_industrial_stage',0)>=8:self.procurement.forecast(self,month,number)
            self.monthly_output(month, number)
            if self.config.get('recovery_stage',0)>=3:self.development.reserve_materials(month,number)
            self.use_goods(month, number)
            if self.config.get('recovery_stage',0)>=3:
                for key,q in self.development.reserved.items():self.stocks[key]-=q
            if self.campaign:
                self.campaign.advance_projects(month, number)
            if self.config.get('recovery_stage',0)>=3:
                programs = self.procurement.advance(self, month, number)
                if reform.on(self,'contracts'):reform.buy_arsenal(self,month,number)
                levers.fill_reserves(self, month, number)
                if reform.on(self,'gold'):modern.mint_gold(self,month)
                for key,q in self.development.reserved.items():self.stocks[key]+=q
                self.development.build(month, number)
            else:
                if self.development:self.development.build(month, number)
                programs = self.procurement.advance(self, month, number)
            self.trade_goods(month, number)
            if self.config.get("stabilization_stage",0)>=2:
                for c in self.commodities:
                    need=sum(sum(month.goods[r,c]["needs"])+self.working_inputs((r,c)) for r in self.realms); short=sum(month.goods[r,c]["final_shortage"]+max(0,self.working_inputs((r,c))-month.intermediate[r,c]) for r in self.realms)
                    self.global_pressure[c]=.7*self.global_pressure[c]+.3*min(1,short/max(1,need))
            for row in self.scheduled[number]:
                if row["departure_month"] != number:
                    continue
                r, c = row["to"], row["commodity"]
                landed = insurance.arrive(self, row)
                self.stocks[r, c] += landed
                self.expected[r, c] -= row["tonnes"]
                month.goods[r, c]["arrived"] += landed
                month.arrivals.append(row["id"])
            summaries = self.domestic_cash(month)
            if self.development:reform.close_month(self,month)
            if self.development:
                self.development.finish(month, number, summaries)
            if self.war:
                war.close_month(self, month, number, summaries)
            levers.close_month(self, month, number)
            if insurance.active(self):
                insurance.close_month(self, month, number)
            if self.floating:
                currency.close_month(self, month, summaries)
            if self.react:
                market_response.close_month(self, month, number)
            if self.free:
                free_market.close_month(self)
            if self.campaign:
                self.campaign.record_bank_income(month)
            for key, row in month.goods.items():
                loss_rate = {"fish": .014, "fruit": .022, "livestock": .009, "food": .006, "wheat": .003, "rice": .003}.get(key[1], 0)
                if self.config.get("stabilization_stage",0)>=4 and self.development and loss_rate:
                    d=self.development.data[key[0]]; loss_rate*=max(.60,1-.30*d['rail']-.15*max(0,d['farm']-1))
                    if self.config.get('military_industrial_stage',0)>=3:loss_rate/=d['storage_factor']
                loss = units(self.stocks[key] * loss_rate)
                self.stocks[key] -= loss
                row["storage_loss"] = loss
                row["departed"] = month.exports[key]
                row["close"] = self.stocks[key]
                if self.config.get('recovery_stage',0)>=3:
                    row['project_reserved']=self.development.reserved[key]
                    if self.development.reserved[key]>self.stocks[key]+.0001:raise ValueError(f'Reservation exceeds stock {number} {key}')
                row["in_transit"] = self.expected[key]
                procurement = month.procurement_used[key]
                investment = month.investment_used[key]
                if procurement:
                    row["procurement_used"] = procurement
                if investment:
                    row["investment_used"] = investment
                released = month.arsenal_release[key]
                if released:
                    row["arsenal_release"] = released
                calc = (row["open"] + row["produced"] + row["arrived"] + released - sum(row["use"]) - row["substitute_out"]
                        - row["input"] - procurement - investment - row["departed"] - loss)
                if row["close"] < -EPSILON or not fits(calc, row["close"]):
                    raise ValueError(f"Stock balance failed for {number} {key}")
                for field, quantity in tuple(row.items()):
                    if isinstance(quantity, float):
                        row[field] = round(quantity, 5)
                row["unfilled"] = dict(month.reasons[key])
                if key in month.competition:
                    row["competition"] = month.competition[key]
            self.prior_exports = month.exports.copy()
            if self.balanced:
                for key in month.goods:
                    self.recent_inputs[key] = .6 * month.intermediate[key] + .4 * self.recent_inputs[key]
            for realm in self.realms:
                fertilizer = month.goods[realm, "fertilizer"]
                cover = sum(fertilizer["use"]) / max(1, sum(fertilizer["needs"]))
                self.prior_farm_access[realm] = .75 * self.prior_farm_access[realm] + .25 * min(1, cover)
            for port, attrs in self.network.ports.items():
                for mode, cap in {"total": attrs["monthly_tonnes"], **attrs["capacity"]}.items():
                    if self.port_commitments[number, port, mode] > cap + EPSILON:
                        raise ValueError(f"Overbooked {port} {mode}")
            for gate, data in self.network.gates.items():
                if self.gate_commitments[number, gate] > data["monthly_tonnes"] + EPSILON:
                    raise ValueError(f"Overbooked {gate}")
            for (n, r, mode), quantity in self.fleet_commitments.items():
                # Ships sunk in a war had already been booked, so their owner's bookings can exceed what is left.
                if not (self.war and r in self.cargo_before) and quantity > self._month_length(n) * self.profiles[r]["merchant_payload"][mode] + .0001:
                    raise ValueError(f"Overbooked fleet {n} {r} {mode}")
            if self.floating:
                if not currency.check(self):
                    raise ValueError("Money conservation failed")
            elif not fits(self.opening_money, sum(self.cash.values())) or any(n < -EPSILON for n in self.cash.values()):
                raise ValueError("Money conservation failed")
            self.all_months.append({"month": number, "goods": {r: {c: month.goods[r, c] for c in self.commodities} for r in self.realms},
                                    "realms": summaries, "departures": month.shipments, "arrivals": month.arrivals,
                                    "ports": {p: {mode: round(self.port_commitments[number, p, mode], 5) for mode in ("total", *data["capacity"])}
                                              for p, data in self.network.ports.items() if self.port_commitments[number, p, "total"]},
                                    "passages": {g: round(self.gate_commitments[number, g], 5) for g in self.network.gates if self.gate_commitments[number, g]},
                                    "fleet": {r: {m: round(self.fleet_commitments[number, r, m], 2) for m in SPEED} for r in self.realms},
                                    "industries": month.industry, "bank_reserves": self.cash[BANK],
                                    **({"programs": programs} if programs else {}),
                                    **({"economic_controls": month.economic, "investments": month.investments} if self.campaign else {})})
            year, calendar_month = self.year + (number - 1) // 12, (number - 1) % 12 + 1
            print(f"{year}-{calendar_month:02d}  {len(month.shipments):,} departures  {len(month.arrivals):,} arrivals", flush=True)
            if on_year and number % 12 == 0:
                on_year(self, number)
                self.all_months.clear()
            self.scheduled.pop(number, None)
        if on_year:
            return None
        return {"version": 2, "year": self.year, "width": self.network.width, "height": self.network.height,
                "scenario": self.config.get("name", "1942 opening"), "profiles": self.profiles,
                "ports": self.network.public_ports(), "passages": list(self.network.gates.values()),
                "routes": list(self.network.routes.values()), "feeders": self.feeders,
                "shipments": self.shipments, "months": self.all_months, "opening_money": self.opening_money,
                "rules": {k: self.config.get(k, []) for k in ("relations", "policies", "disruptions", "zones")},
                "scenario_config": self.config, "readiness": readiness(self.economy, self.profiles, self.all_months),
                "in_transit_year_end": [row["id"] for row in self.shipments if row["arrival_month"] > 12]}
