"""Funded abstract recruiting and shipyard programs for the fictional Atlas."""

from collections import Counter, defaultdict
from math import floor, isfinite

import arms
import new_industries


# Program units represent aggregate yard work and public procurement. The
# scenario can institute a budget or redefine quantities without altering the map.
NAVAL = {
    "escort": {"months": 7, "tier": 2, "monthly_cost": 950_000,
               "monthly_goods": {"steel": 260, "machinery": 36, "textiles": 7, "refined": 50}},
    "capital": {"months": 39, "tier": 5, "monthly_cost": 3_300_000,
                "monthly_goods": {"steel": 1450, "machinery": 130, "textiles": 18, "refined": 170}},
}
TRAINING_MONTHS = 3
RECRUIT_COST = 185
RECRUIT_GOODS = {"food": .075, "textiles": .012, "military": .022, "refined": .015}


class Procurement:
    def __init__(self, config, realms, plants, periods=12):
        self.yards = defaultdict(list)
        for p in plants:
            if p["commodity"] == "shipyard":
                self.yards[p["realm_id"]].append((p["capacity_tier"], p["city"], p["id"]))
        for yards in self.yards.values():
            yards.sort(reverse=True)
        self.orders = defaultdict(list)
        seen = set()
        for row in config.get("procurement_programs", []):
            identifier, realm, kind = row.get("id"), row.get("realm"), row.get("kind")
            if not identifier or identifier in seen or realm not in realms or kind not in {"army", *NAVAL}:
                raise ValueError(f"Invalid procurement order {row}")
            seen.add(identifier)
            quantity, month, budget = row.get("quantity"), row.get("first_month", 1), row.get("monthly_budget")
            if (not isinstance(quantity, int) or not 0 < quantity <= (2000000 if kind == "army" else 100)
                    or not isinstance(month, int) or not 1 <= month <= periods or not isinstance(budget, (int, float))
                    or not isfinite(budget) or budget <= 0):
                raise ValueError(f"Invalid procurement quantities or appropriation for {identifier}")
            self.orders[realm].append({**row, "first_month": month, "completed": 0, "funded": 0,
                                      "work_months": 0, "spent": 0.0, "training": [], "yard": None})
        self.recruited = Counter()
        self.commissioned = Counter()
        self.yard_productivity = {}

    def forecast(self, market, month, number):
        """Cash-backed prospective requirements, no free procurement or automatic commissioning."""
        from warfighting_reform import arsenal_wants,berths,on,plan_programs
        if on(market,'contracts'):plan_programs(market,number,NAVAL)
        elif (number-1)%12==0:
            for r,p in market.profiles.items():
                policy=market.config.get('industrial_policy',{}).get(r)
                if policy not in ('naval','continental'):continue
                active=[o for o in self.orders[r] if o['completed']<o['quantity']]
                if active:continue
                kind='escort' if policy=='naval' else 'army'
                if kind=='escort' and not any(y[0]>=2 for y in self.yards[r]):continue
                budget=min(max(0,market.cash[r,'crown']-p['services_value_month']*.25)*.12,p['services_value_month']*.05)
                if budget<(NAVAL['escort']['monthly_cost']*1.4 if kind=='escort' else RECRUIT_COST*200):continue
                self.orders[r].append(dict(id=f'AUTO-{r}-{number}',name='Autonomous funded strategic program',realm=r,kind=kind,quantity=1 if kind=='escort' else 2000,first_month=number,monthly_budget=budget,completed=0,funded=0,work_months=0,spent=0.,training=[],yard=None))
        demand=Counter()
        for r,orders in self.orders.items():
            for o in orders:
                if o['completed']>=o['quantity'] or number<o['first_month']:continue
                budget=min(o['monthly_budget'],max(0,market.cash[r,'crown']-market.profiles[r]['services_value_month']*.035))
                kind=o['kind']
                spec=NAVAL.get(kind)
                if spec:
                    if not any(y[0]>=spec['tier'] for y in self.yards[r]):continue
                    if on(market,'contracts') and o['yard'] is None and sum(y[0]>=spec['tier'] for y in berths(market,r))<=sum(bool(q['yard']) for q in orders):continue
                    goods,other=arms.hull(market,spec)
                    if budget>=other+sum(n*market.prices[r,c] for c,n in goods.items()):
                        demand.update({(r,c):n for c,n in goods.items()})
                elif kind=='army':
                    kit=arms.swap(market,RECRUIT_GOODS,arms.RECRUIT)
                    qty=min(2000,o['quantity']-o['funded'],int(budget/(RECRUIT_COST+sum(n*market.prices[r,c] for c,n in kit.items()))))
                    demand.update({(r,c):qty*n for c,n in kit.items()})
        if on(market,'contracts'):
            for r in market.realms:demand.update({(r,c):q for c,q in arsenal_wants(market,r).items()})
        month.procurement_orders.update(demand)

    @staticmethod
    def _stock(market, realm, commodity):
        public = market.demand.get((realm, commodity), 0)
        # A standing minimum of staple goods protects civilian supply first.
        reserve = public * (.66 if commodity in {"food", "wheat", "rice"} else .30)
        return max(0, market.stocks[realm, commodity] - reserve)

    def _fund(self, market, month, realm, goods, payable):
        paid = market.transfer(month, "program_procurement", (realm, "crown"), (realm, "estates_firms"), payable)
        if abs(paid - payable) > .011:
            raise ValueError("Program exceeded the appropriated cash")
        for c, n in goods.items():
            market.stocks[realm, c] -= n
            month.procurement_used[realm, c] += n
        return paid

    def advance(self, market, month, number):
        reports = {}
        for realm, orders in self.orders.items():
            p = market.profiles[realm]
            crown = realm, "crown"
            # Ongoing wages are paid separately from new construction and training.
            new_upkeep = self.recruited[realm] * 2.4 + self.commissioned[realm] * 42_000
            paid_upkeep = market.transfer(month, "expanded_force_payroll", crown, (realm, "households"), new_upkeep)
            from warfighting_reform import berths, outlay_reserve as protected_reserve
            if market.config.get("warfighting_reform_stage",0):
                month.military_finance.setdefault(realm,{}).update(expanded_payroll_settled=True,expanded_payroll_due=new_upkeep,expanded_payroll_paid=paid_upkeep)
            reserve = protected_reserve(market,realm,number,month)
            used_yards = set()
            # Projects already assigned to a yard retain it until their current hull is finished.
            assigned = {o["yard"] for o in orders if o["yard"] and o["completed"] < o["quantity"]}
            rows = []
            trained_this_month = 0
            for order in orders:
                reason = None
                paid = 0
                kind = order["kind"]
                if kind == "army":
                    graduated = sum(qty for due, qty in order["training"] if due <= number)
                    order["training"] = [(due, qty) for due, qty in order["training"] if due > number]
                    order["completed"] += graduated
                    self.recruited[realm] += graduated
                if number < order["first_month"]:
                    reason = "Awaiting start month"
                elif order["completed"] >= order["quantity"]:
                    reason = "Complete"
                else:
                    budget = min(order["monthly_budget"], max(0, market.cash[crown] - reserve))
                    if kind == "army":
                        slots = max(0, floor(650 + p["army"] * .012 + p["population"] * .000025) - trained_this_month)
                        target = min(slots, order["quantity"] - order["funded"])
                        if target <= 0:
                            reason = "Training in progress" if order["training"] else "Training capacity"
                        else:
                            goods = arms.swap(market, RECRUIT_GOODS, arms.RECRUIT)
                            price = RECRUIT_COST + sum(n * market.prices[realm, c] for c, n in goods.items())
                            limits = [(target, None), (floor(budget / price), "Treasury or appropriation")]
                            for c, n in goods.items():
                                capable = floor(self._stock(market, realm, c) / n)
                                limits.append((capable, c))
                                month.procurement_orders[realm, c] += min(target, floor(budget / price)) * n
                            qty, reason = min(limits, key=lambda row: row[0])
                            if qty > 0:
                                paid = self._fund(market, month, realm, {c: round(n * qty, 5) for c, n in goods.items()}, round(price * qty, 2))
                                order["funded"] += qty
                                trained_this_month += qty
                                order["training"].append((number + TRAINING_MONTHS, qty))
                    else:
                        spec = NAVAL[kind]
                        if not order["yard"]:
                            eligible = [y for y in berths(market, realm) if y[0] >= spec["tier"] and y[2] not in assigned | used_yards]
                            if eligible:
                                _, order["yard_city"], order["yard"] = eligible[0]
                                assigned.add(order["yard"])
                        if not order["yard"] or order["yard"] in used_yards:
                            reason = "Eligible yard capacity"
                        else:
                            used_yards.add(order["yard"])
                            goods, other = dict(spec["monthly_goods"]), spec["monthly_cost"]
                            if market.config.get('military_industrial_stage',0)>=8:goods,other=arms.hull(market,spec)
                            wanted, pace = goods, 1
                            if new_industries.active(market):goods,pace=new_industries.make_do(market,goods,lambda c:self._stock(market,realm,c))
                            price = round(other + sum(n * market.prices[realm, c] for c, n in goods.items()), 2)
                            if price > budget:
                                reason = "Treasury or appropriation"
                            else:
                                for c,n in wanted.items():month.procurement_orders[realm,c]=max(month.procurement_orders[realm,c],n)
                                reason = next((c for c, n in goods.items() if self._stock(market, realm, c) < n), None)
                                if reason is None:
                                    paid = self._fund(market, month, realm, goods, price)
                                    order["work_months"] = round(order["work_months"] + pace * self.yard_productivity.get(order["yard"].split("#")[0], 1), 4)
                                    if order["work_months"] >= spec["months"]:
                                        order["completed"] += 1
                                        self.commissioned[realm] += 1
                                        order["work_months"] = 0
                                        assigned.remove(order["yard"])
                                        order["yard"] = None
                order["spent"] = round(order["spent"] + paid, 2)
                rows.append({k: order[k] for k in ("id", "name", "kind", "quantity", "completed", "funded", "spent",
                                                   "work_months", "monthly_budget", "first_month")} |
                            {"monthly_spent": paid, "limit": reason, "yard": order.get("yard_city"),
                             "required_work_months": NAVAL[kind]["months"] if kind in NAVAL else TRAINING_MONTHS,
                             "in_training": sum(qty for _, qty in order["training"])})
            reports[realm] = {"orders": rows, "trained_additions": self.recruited[realm],
                              "commissioned_additions": self.commissioned[realm], "upkeep_due": round(new_upkeep, 2),
                              "upkeep_paid": paid_upkeep}
        return reports
