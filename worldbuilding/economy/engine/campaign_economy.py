"""Import budgets, amortization and funded infrastructure in a continuing Atlas market."""

from collections import Counter, defaultdict
from math import isfinite

import banks
import market_response
import war
import modern_economy as modern


IMPORT_MODES = {"essentials", "industry", "open"}
REPAYMENT_RATES = {"reserves": 0, "steady": .045, "accelerated": .085, "restructured": .018}
ESSENTIAL = set("wheat rice fish livestock food coal oil refined gas".split())
INDUSTRIAL = set("rubber copper iron steel machinery textiles fertilizer chemicals salt timber".split())
PROJECTS = {
    "factory": {"months": 5, "cost": 425_000, "goods": {"steel": 110, "machinery": 18, "cement": 160}, "gain": .22},
    "port": {"months": 4, "cost": 335_000, "goods": {"steel": 78, "machinery": 10, "cement": 165}, "gain": .22},
    "yard": {"months": 6, "cost": 730_000, "goods": {"steel": 190, "machinery": 30, "cement": 190}, "gain": .18},
}


class CampaignEconomy:
    def __init__(self, market):
        self.market = market
        self.policies = defaultdict(list)
        self.projects = defaultdict(list)
        self.capacity_added = Counter()
        self.receipts = Counter()
        self.bank_income = 0
        self.opening_credit = {r:p["credit_limit"] for r,p in market.profiles.items()}
        self.clearing_deposits = Counter()
        self.import_history = Counter()
        self.earnings_history = Counter()
        self.essential_history = Counter()
        self.clearing_funds = Counter()
        self.bank_clearing_claims = Counter()
        self.defaults = market.config.get("economic_defaults", {})
        if (self.defaults.get("imports", "industry") not in IMPORT_MODES
                or self.defaults.get("repayment", "steady") not in REPAYMENT_RATES):
            raise ValueError("Invalid campaign economy defaults")
        for row in market.config.get("economic_policies", []):
            realm = row.get("realm")
            start = row.get("first_month", 1)
            finish = row.get("last_month", market.periods)
            if (realm not in market.realms or not isinstance(start, int) or not isinstance(finish, int)
                    or not 1 <= start <= finish <= market.periods or row.get("imports") not in IMPORT_MODES
                    or row.get("repayment") not in REPAYMENT_RATES):
                raise ValueError(f"Invalid economic policy {row}")
            self.policies[realm].append((start, finish, row["imports"], row["repayment"]))
        identifiers = set()
        for row in market.config.get("investment_programs", []):
            realm, kind, site = row.get("realm"), row.get("kind"), row.get("site")
            start, budget = row.get("first_month", 1), row.get("monthly_budget", 0)
            identifier = row.get("id")
            if (realm not in market.realms or kind not in PROJECTS or not identifier or identifier in identifiers
                    or not isinstance(start, int) or not 1 <= start <= market.periods
                    or not isinstance(budget, (int, float)) or not isfinite(budget) or budget <= 0):
                raise ValueError(f"Invalid investment program {row}")
            target = self.target(realm, kind, site)
            identifiers.add(identifier)
            self.projects[realm].append({**row, "first_month": start, "target": target, "spent": 0,
                                         "work_months": 0, "completion_month": None})

    def target(self, realm, kind, site):
        m = self.market
        if kind == "port":
            rows = [(port, m.network.ports[port]["name"]) for port in m.network.port_ids[realm]]
        elif kind == "yard":
            rows = [(identifier, city) for _, city, identifier in m.procurement.yards[realm]]
        else:
            rows = [(plant["id"], plant["city"]) for plant in sorted(m.plants[realm],
                    key=lambda row: -row["potential_output_tonnes_year"]) if plant["commodity"] == "machinery"]
        for identifier, city in rows:
            if site in (identifier, city):
                return identifier
        raise ValueError(f"Unknown {kind} investment site {site} in {realm}")

    def begin(self, month, number):
        m = self.market
        for realm in m.realms:
            mode, repayment = self.defaults.get("imports", "industry"), self.defaults.get("repayment", "steady")
            for start, finish, imports, plan in self.policies[realm]:
                if start <= number <= finish:
                    mode, repayment = imports, plan
            if m.config.get("stabilization_stage",0)>=1 and number>1:
                p=m.profiles[realm]; monthly=max(self.import_history[realm],self.receipts[realm],self.opening_credit[realm]/2.2); annual_income=p["services_value_month"]*12
                # A rolling, income-bounded working-capital line, never negative or retroactively confiscated.
                p["credit_limit"]=round(max(m.debt[realm],self.opening_credit[realm],min(monthly*4.0,annual_income*.16)))
                if m.config.get("recovery_stage",0)>=1:
                    # Underwrite a stable line from earned receipts, seasonal essential needs and opening commerce.
                    earnings=max(self.earnings_history[realm],self.opening_credit[realm]/3)
                    sustainable=min(annual_income*.24, earnings*7+min(self.essential_history[realm]*2,annual_income*.06))
                    p["credit_limit"]=round(max(m.debt[realm],self.opening_credit[realm],sustainable))
            month.economic[realm] = {"imports": mode, "repayment": repayment, "essential_budget": 0,
                                     "essential_spending": 0, "discretionary_spending": 0, "principal": 0,
                                     "industrial_spending": 0, "opening_credit": m.debt[realm], "opening_fx": m.cash[realm, "fx"]}
        for realm, projects in self.projects.items():
            for order in projects:
                if order["completion_month"] == number - 1:
                    self.install(realm, order)

    def install(self, realm, order):
        m = self.market
        target, kind = order["target"], order["kind"]
        growth = PROJECTS[kind]["gain"] if m.config.get("development_enabled") else min(PROJECTS[kind]["gain"], .40 - self.capacity_added[kind, target])
        factor = 1 + growth / (1 + self.capacity_added[kind, target])
        self.capacity_added[kind, target] += growth
        if kind == "port":
            port = m.network.ports[target]
            port["monthly_tonnes"] = round(port["monthly_tonnes"] * factor)
            port["capacity"] = {cargo: round(qty * factor) for cargo, qty in port["capacity"].items()}
        elif kind == "yard":
            m.procurement.yard_productivity[target] = 1 + self.capacity_added[kind, target]
        else:
            plant = next(p for p in m.plants[realm] if p["id"] == target)
            plant["potential_output_tonnes_year"] *= factor
            for group in ("potential_inputs_tonnes_year", "optional_market_inputs"):
                for commodity, amount in plant.get(group, {}).items():
                    plant[group][commodity] = amount * factor
                    m.recipes[realm, commodity] += amount * (factor - 1) / 12

    def advance_projects(self, month, number):
        m = self.market
        for realm, projects in self.projects.items():
            used_sites = set()
            for order in projects:
                spec = PROJECTS[order["kind"]]
                goods = spec["goods"]
                target = order["target"]
                paid = 0
                reason = "Complete" if order["completion_month"] else "Awaiting start month"
                if not order["completion_month"] and number >= order["first_month"]:
                    if (not m.config.get("development_enabled") and self.capacity_added[order["kind"], target] >= .40) or target in used_sites:
                        reason = "Site capacity occupied"
                    else:
                        used_sites.add(target)
                        due = round(spec["cost"] + sum(qty * m.prices[realm, c] for c, qty in goods.items()), 2)
                        from warfighting_reform import outlay_reserve as protected_reserve
                        room = max(0, m.cash[realm, "crown"] - protected_reserve(m,realm,number,month))
                        reason = "Treasury or appropriation" if due > min(room, order["monthly_budget"]) else None
                        if reason is None:
                            redirects = {}
                            for c, qty in goods.items():
                                month.procurement_orders[realm, c] += qty
                                reserve = m.demand.get((realm, c), 0) * .16
                                spare = max(0, m.stocks[realm, c] - reserve)
                                redirect = max(0, qty - spare)
                                if redirect > month.goods[realm, c]["use"][1] * .16:
                                    reason = reason or c
                                redirects[c] = redirect
                        if reason is None:
                            paid = m.transfer(month, "infrastructure_investment", (realm, "crown"), (realm, "estates_firms"), due)
                            if paid != due:
                                raise ValueError("Investment exceeded approved treasury spending")
                            for c, qty in goods.items():
                                # Appropriations can replace ordinary civil purchases with capital work.
                                if redirected := redirects[c]:
                                    goods_row = month.goods[realm, c]
                                    goods_row["use"][1] -= redirected
                                    goods_row["shortage"] += redirected
                                    goods_row["final_shortage"] += redirected
                                    month.domestic[realm, c] -= redirected
                                    m.stocks[realm, c] += redirected
                                m.stocks[realm, c] -= qty
                                month.investment_used[realm, c] += qty
                            order["work_months"] += 1
                            order["spent"] = round(order["spent"] + paid, 2)
                            if order["work_months"] == spec["months"]:
                                order["completion_month"] = number
                                reason = "Complete"
                month.investments.setdefault(realm, []).append({**order, "monthly_spent": paid, "limit": reason,
                                                                 "required_work_months": spec["months"]})

    def is_essential(self,commodity):
        return commodity in ESSENTIAL or (self.market.config.get("stabilization_stage",0)>=4 and commodity in {"flour","milled_rice","canned_fish","meat_dairy","canned_food"})

    def is_industrial(self,month,realm,commodity):
        m=self.market
        return commodity in INDUSTRIAL or bool(month.procurement_orders[realm,commodity]) or (m.config.get("stabilization_stage",0)>=2 and (m.recipes[realm,commodity]>0 or commodity in {"fabricated_steel","industrial_chemicals","rubber_products","electrical_equipment","refined_copper","machine_tools","petrochemicals","rail_equipment","farm_equipment","marine_engines","lubricants","cement","lumber","pulp","packaging","motor_vehicles","explosives","pharmaceuticals","alloy_steel"}))

    def priority(self, month, realm, commodity, order):
        if self.is_essential(commodity):
            return 0 if order == 0 else 1
        if self.is_industrial(month,realm,commodity):
            return 2
        return max(3, order + 1)

    def set_budgets(self, month):
        for realm, plan in month.economic.items():
            share = {"essentials": .10, "industry": .26, "open": .65}[plan["imports"]]
            plan["optional_limit"] = round(max(0, plan["opening_fx"] - plan["essential_budget"]) * share
                                           + .35 * self.receipts[realm] * share, 2)

    def pay_import(self, month, realm, commodity, amount):
        plan = month.economic[realm]
        bucket = ("essential_spending" if self.is_essential(commodity) else "industrial_spending"
                  if self.is_industrial(month,realm,commodity) else "discretionary_spending")
        plan[bucket] += amount

    def clear_services(self, month, number, bank):
        """Clear part of the existing services economy in foreign currency."""
        m = self.market
        sellers = {}
        donors = []
        for realm, p in m.profiles.items():
            fx = m.cash[realm, "fx"]
            reserve = max(month.economic[realm]["essential_budget"], .43 * p["opening_fx"])
            services = p["services_value_month"]
            gap = max(0, max(reserve, .45 * services) - fx)
            sellers[realm] = min(gap * .72, services * .28)
            if m.debt[realm] < p["credit_limit"] * .25 and fx > reserve * 1.15:
                surplus = fx - reserve
                donors.append((realm, min(surplus * .16, services * .17 + surplus * .10)))
        for buyer, budget in donors:
            eligible = {seller: quantity for seller, quantity in sellers.items() if quantity > .01 and seller != buyer
                        and m.diplomacy.stance(buyer, seller, number) != "war"}
            total = sum(eligible.values())
            if not total:
                continue
            for seller, capacity in eligible.items():
                received = m.transfer(month, "international_services", (buyer, "fx"), (seller, "fx"),
                                      min(capacity, budget * capacity / total))
                sellers[seller] -= received
        # Distribute a portion of last month's interest to the clearing union's members.
        if self.bank_income:
            pool = min(m.cash[bank], self.bank_income * .68)
            shares = sum(p["credit_limit"] for p in m.profiles.values())
            for realm, p in m.profiles.items():
                m.transfer(month, "clearing_dividend", bank, (realm, "fx"), pool * p["credit_limit"] / shares)

    def stabilize_clearing(self,month,number,bank):
        """Fund multilateral short-term working balances with real creditor deposits.
        Deposits are creditor assets; the clearing union does not mint currency.
        Legacy negotiated service settlement restores commercially negotiated circulation.
        """
        m=self.market
        # Restore the broad commercial settlement market; named services remain separately priced.
        self.clear_services(month,number,bank)
        for r,p in m.profiles.items():
            floor=max(p["opening_fx"]*.85,3*self.import_history[r],1.8*month.economic[r]["essential_budget"])
            cash=m.cash[r,"fx"]
            if cash<floor*.55 and self.clearing_deposits[r]>0:
                withdrawal=m.transfer(month,"clearing_deposit_withdrawal",bank,(r,"fx"),min(max(0,self.clearing_deposits[r]-self.bank_clearing_claims[r]),max(0,floor*.75-cash),m.cash[bank]*.15))
                self.clearing_deposits[r]-=withdrawal
            if m.debt[r]<p["credit_limit"]*.15 and cash>floor*1.15:
                deposit=m.transfer(month,"clearing_reserve_deposit",(r,"fx"),bank,(cash-floor)*(.04 if m.config.get("recovery_stage",0)>=1 else .11))
                self.clearing_deposits[r]+=deposit
        # Distribute actually collected interest up to half to depositors; no fictitious earnings.
        total=sum(self.clearing_deposits.values())
        if total and self.bank_income:
            pool=min(m.cash[bank]*.003,self.bank_income*.25)
            for r,d in self.clearing_deposits.items():
                if d>0:
                    income=pool*d/total
                    if m.config.get('recovery_stage',0)>=10:
                        bank_income=income*self.bank_clearing_claims[r]/d
                        m.transfer(month,'bank_clearing_income',bank,(r,'bank'),bank_income);income-=bank_income
                    m.transfer(month,'clearing_depositor_income',bank,(r,'fx'),income)

    def recover_settlement(self, month, number, bank):
        """Common-CU funded clearing: repatriate actual surplus domestic cash, not minted FX.
        Export payment is cash-settled, not fictional invoice netting. Member claims are
        redeemable subject to cash liquidity; no claim is also counted as liquid reserves.
        """
        m=self.market
        claims=sum(self.clearing_deposits.values())
        for r,p in m.profiles.items():
            plan=month.economic[r]; essentials=plan['essential_budget']
            target=max(.65*p['opening_fx'],1.40*essentials,1.3*self.import_history[r])
            gap=max(0,target-m.cash[r,'fx'])
            if gap and self.clearing_deposits[r]:
                q=m.transfer(month,'clearing_claim_redemption',bank,(r,'fx'),min(gap,max(0,self.clearing_deposits[r]-self.bank_clearing_claims[r]),max(0,m.cash[bank]-.12*claims)))
                self.clearing_deposits[r]-=q;gap-=q;claims-=q
            # All wallets use the same unit of account. Fund conversion from actual merchant and firm cash.
            # Preserve payroll/working balances and never convert household deposits or tax receipts automatically.
            base=p['services_value_month'];
            for actor,floor,rate in () if m.floating else (('merchants',.20,.45),('estates_firms',.65,.16)):
                amount=min(max(0,gap),max(0,m.cash[r,actor]-floor*base)*rate)
                q=m.transfer(month,'funded_trade_conversion',(r,actor),(r,'fx'),amount);gap-=q
            # Surplus hard-currency balance is still deposited only through the existing funded pool.
            self.clearing_funds[r]=min(target,m.cash[r,'fx'])
            if m.config.get('recovery_stage',0)>=8 and m.debt[r]<.15*p['credit_limit']:
                # Commercial savings can fund the international clearing institution directly.
                # Contributions remain backed by real local common-unit cash and recorded claims.
                merchant=(r,'merchants');firm=(r,'estates_firms');
                for actor,floor,rate in ((merchant,.95,.09),(firm,1.8,.035)):
                    excess=max(0,m.cash[actor]-floor*base)
                    q=m.transfer(month,'commercial_clearing_subscription',actor,bank,excess*rate)
                    self.clearing_deposits[r]+=q;claims+=q
            if m.config.get('recovery_stage',0)>=10:self.invest_bank_surplus(month,r,bank)

    def fund_order(self,month,realm,commodity,quantity,bank,unit_cost=None):
        """Fund a compatible real order from cash, own claims and domestic working loans before foreign credit."""
        m=self.market;p=m.profiles[realm];dev=m.development;plan=month.economic[realm]
        essential=self.is_essential(commodity);industrial=self.is_industrial(month,realm,commodity)
        if not essential and not industrial:return
        if not essential and plan['imports']=='essentials':return
        base=p['services_value_month'];target=quantity*(unit_cost if unit_cost is not None else m.anchor[commodity]*1.22)
        reform=m.config.get('military_industrial_stage',0)>=2
        if reform and not essential:target+=min(m.cash[realm,'fx']*.40,max(0,plan['essential_budget']-plan['essential_spending']))
        # Orders are quoted against available suppliers; conversion creates no currency or claim.
        gap=max(0,target-m.cash[realm,'fx'])
        for actor,floor in () if m.floating else (('merchants',.22),('estates_firms',.55)):
            q=m.transfer(month,'order_cash_conversion',(realm,actor),(realm,'fx'),min(gap,max(0,m.cash[realm,actor]-base*floor)));gap-=q
        if gap:
            liquid=max(0,self.clearing_deposits[realm]-self.bank_clearing_claims[realm]);q=m.transfer(month,'order_claim_redemption',bank,(realm,'fx'),min(gap,liquid,max(0,m.cash[bank]-.12*sum(self.clearing_deposits.values()))));self.clearing_deposits[realm]-=q;gap-=q
        # Domestic deposits support working capital, not foreign borrowing; the real firm repays.
        if gap and dev and not m.floating:
            local=(realm,'bank'); firm=(realm,'estates_firms');limit=max(base*1.25, self.earnings_history[realm]*1.5)
            reserve=max(.25*dev.deposits[realm],base*.10)
            if reform and self.bank_clearing_claims[realm] and m.cash[local]<reserve+gap:
                q=m.transfer(month,'working_claim_redemption',bank,local,min(gap,self.bank_clearing_claims[realm],max(0,m.cash[bank]-.16*sum(self.clearing_deposits.values()))));self.bank_clearing_claims[realm]-=q;self.clearing_deposits[realm]-=q
            q=m.transfer(month,'domestic_working_credit',local,firm,min(gap,max(0,m.cash[local]-reserve),max(0,limit-dev.working_loans[realm])))
            dev.working_loans[realm]+=q;m.transfer(month,'funded_working_conversion',firm,(realm,'fx'),q)

    def invest_bank_surplus(self,month,realm,bank):
        """An invested domestic savings claim is a bank asset, not free foreign reserves."""
        m=self.market;d=m.development;p=m.profiles[realm];local=(realm,'bank');base=p['services_value_month']; reserve=max(.35*d.deposits[realm],base*.15)
        if m.cash[local]<reserve*.65 and self.bank_clearing_claims[realm]:
            q=m.transfer(month,'bank_claim_redemption',bank,local,min(reserve-m.cash[local],self.bank_clearing_claims[realm],max(0,m.cash[bank]-.12*sum(self.clearing_deposits.values()))));self.bank_clearing_claims[realm]-=q;self.clearing_deposits[realm]-=q
        elif m.debt[realm]<.25*p['credit_limit'] and m.cash[local]>reserve*1.2:
            q=m.transfer(month,'bank_clearing_subscription',local,bank,max(0,m.cash[local]-reserve)*.06);self.bank_clearing_claims[realm]+=q;self.clearing_deposits[realm]+=q

    def trade_credit_available(self,realm,bank):
        m=self.market
        if banks.active(m):return 0  # banks lend before the month's trade, not order by order
        cash=m.cash[bank]
        if m.config.get('recovery_stage',0)>=1:
            cash=max(0,cash-.16*sum(self.clearing_deposits.values()))
        return min(cash,max(0,m.profiles[realm]['credit_limit']-m.debt[realm]))

    def domestic_distributions(self, month, realm, gross, services):
        m = self.market
        firms = realm, "estates_firms"
        if modern.on(m, "payrolls"):
            modern.release_payrolls(m, month, realm)
        # Firms maintain a working balance, then pay out part of retained income.
        excess = max(0, m.cash[firms] - (1.25 * services + .34 * gross)) * .48
        for actor, fraction in (("households", .56), ("merchants", .29), ("crown", .15)):
            m.transfer(month, "retained_earnings_"+actor if m.config.get("recovery_stage",0)>=8 else "retained_earnings_distribution", firms, (realm, actor), excess * fraction)

    def settle_local(self,month,realm,gross,intermediate,services):
        """Settle the same month's real obligations over multiple funded passes.
        No wage, tax or purchase is booked twice; cash can circulate intra-month.
        """
        m=self.market;p=m.profiles[realm];hh=(realm,'households');firm=(realm,'estates_firms');mer=(realm,'merchants');crown=(realm,'crown')
        va=max(0,gross-intermediate)
        if m.config.get('military_industrial_revision',0)>=2:
            d=m.development;local=(realm,'bank');base=p['services_value_month']
            # Finance real one-month payroll against earned output, not a fictitious demand for loans.
            wages_due=va*market_response.wage_share(m,realm)
            gap=max(0,wages_due*.55-m.cash[firm])
            reserve=max(.30*d.deposits[realm],base*.08)
            limit=min(base*.65,max(wages_due*2,base*.15))
            if gap>0:
                amount=m.transfer(month,'domestic_working_credit',local,firm,min(gap,max(0,m.cash[local]-reserve),max(0,limit-d.working_loans[realm])))
                d.working_loans[realm]+=amount
        obligations=[]
        def add(label,src,dst,due):obligations.append([label,src,dst,max(0,due),max(0,due)])
        add('production_wages',firm,hh,va*market_response.wage_share(m,realm))
        add('commercial_wages',mer,hh,services*.47)
        add('estate_and_private_income',firm,hh,va*(.09+p['estate_share']*.20))
        for i,label in ((0,'local_household_goods'),(1,'government_procurement'),(2,'forces_procurement')):
            cost=sum((month.goods[realm,c]['use'][i]+month.substitution_source[realm,c,i])*m.prices[realm,c] for c in m.commodities)
            add(label,hh if i==0 else crown,firm,cost)
        add('household_services',hh,mer,services*.62);add('public_services',crown,mer,services*.29)
        add('standing_force_payroll',crown,hh,p['army']*2.4+p['warships']*42000)
        if m.war and m.called[realm]:add('war_payroll',crown,hh,war.pay(m,realm))
        if m.config.get('warfighting_reform_stage',0):
            from warfighting_reform import settle
            return settle(m,month,realm,va,services,obligations)
        wage=rents=levy=0.; enterprise_due=va*p['tax_rate']*.38; enterprise_paid=0.
        for k in range(8):
            earned=0.
            for o in obligations:
                label,src,dst,total,remaining=o
                # Divide the original obligations over four rounds; later rounds settle any arrears.
                due=min(remaining,max(0,total*min(1,(k+1)/4)-(total-remaining)))
                actual=m.transfer(month,label,src,dst,due);o[4]=max(0,remaining-actual)
                if label in ('production_wages','commercial_wages'):wage+=actual;earned+=actual
                elif label=='estate_and_private_income':rents+=actual;earned+=actual
            tax=m.transfer(month,'direct_tax',hh,crown,earned*p['tax_rate']);levy+=tax
            m.transfer(month,'household_transfers',crown,hh,tax*.34)
            # Keep enterprise tax on actual value added, after the modeled wage deduction.
            due=max(0,(va-wage*.6)*p['tax_rate']*.38)*min(1,(k+1)/4)
            enterprise_paid+=m.transfer(month,'enterprise_tax',firm,crown,max(0,due-enterprise_paid))
        return wage,rents,levy

    def circulate_domestic_income(self,month,realm):
        """Distribute realized commercial cash in excess of operating needs; no GDP created by transfers."""
        m=self.market;p=m.profiles[realm];base=p['services_value_month'];merchant=(realm,'merchants')
        # Maintain a meaningful payroll and freight cash buffer. Existing wages have been paid first.
        surplus=max(0,m.cash[merchant]-.80*base)
        if surplus:
            budget=surplus*.32
            for actor,share in (('households',.60),('crown',.22),('estates_firms',.18)):
                m.transfer(month,'commercial_surplus_'+actor,merchant,(realm,actor),budget*share)
        # Mobilize actual surplus firm cash remaining after wages, taxes and material purchases.
        firm=(realm,'estates_firms');available=max(0,m.cash[firm]-1.65*base)*.12
        if available:
            m.transfer(month,'productive_dividend',firm,(realm,'households'),available*.72)
            m.transfer(month,'enterprise_surplus_tax',firm,(realm,'crown'),available*.28)

    def cap(self, month, realm, commodity, credit):
        m = self.market
        plan = month.economic[realm]
        cash = m.cash[realm, "fx"]
        if self.is_essential(commodity):
            if modern.on(m, "lifeline"):
                credit += modern.lifeline(m, realm, credit)
            return cash + credit, "Foreign exchange or credit"
        if m.config.get('recovery_stage',0)>=8 and commodity in ('fertilizer','chemicals','farm_equipment','phosphates','industrial_chemicals') and plan['imports']!='essentials':
            protected=max(0,plan['essential_budget']-plan['essential_spending']);protected=min(protected,cash*.40) if m.config.get('recovery_stage',0)>=10 else protected;return max(0,cash+credit-protected)*.90,'Agricultural working capital'
        if m.config.get('recovery_stage',0)>=1 and self.is_industrial(month,realm,commodity):
            # Protect imminent civilian needs, not a duplicated reserve for already-funded purchases.
            protected=max(0,plan['essential_budget']-plan['essential_spending'])
            if m.config.get('recovery_stage',0)>=10:protected=min(protected,cash*.40)
            # Industrial working credit remains available against the same funded line.
            room=max(0,cash-protected)
            if plan['imports']=='essentials':return room*.35,'Industrial import budget'
            return min(cash+credit,room+max(0,credit-max(0,protected-cash))*.80),'Industrial import budget' 
        protected = max(0, plan["essential_budget"] - plan["essential_spending"])
        room = max(0, cash - protected)
        mode = plan["imports"]
        if self.is_industrial(month,realm,commodity):
            allowed = min(room, max(0, room - m.debt[realm] * REPAYMENT_RATES[plan["repayment"]] * .65))
            # Short working loans are available when the essential budget is covered.
            if protected <= cash and mode != "essentials":
                allowed += credit * (.55 if mode == "open" else .22)
            return min(cash + credit, allowed), "Industrial import budget"
        # Optional orders cannot draw trade credit or consume the essential reserve.
        allowance = max(0, plan["optional_limit"] - plan["discretionary_spending"])
        if modern.on(m, "licensing"):
            allowance = max(0, plan["optional_limit"] * modern.optional_imports(m, realm) - plan["discretionary_spending"])
        return min(room * (1 if mode == "open" else .80), allowance), "Discretionary import budget"

    def close(self, month, realm, bank):
        m = self.market
        plan = month.economic[realm]
        cash, debt = m.cash[realm, "fx"], m.debt[realm]
        remaining = max(0, plan["essential_budget"] - plan["essential_spending"])
        # Maintain at least part of the next essential order cycle after current cargo is paid.
        floor = max(remaining, .34 * plan["essential_spending"])
        spare = max(0, cash - floor)
        rate = REPAYMENT_RATES[plan["repayment"]]
        payment = min(debt * rate, spare * (.60 if plan["repayment"] == "accelerated" else .38))
        if m.config.get('recovery_stage',0)>=1:
            # Amortize from surplus and earned FX, with a liquidity cushion for next month.
            floor=max(floor,.65*self.import_history[realm]);spare=max(0,cash-floor)
            payment=min(debt*rate,spare*.55,.22*max(self.earnings_history[realm],self.receipts[realm]))
        if month.finance[realm, "credit_draw_received"] and cash <= plan["opening_fx"]:
            payment = 0
        principal = m.transfer(month, "credit_repayment", (realm, "fx"), bank, payment)
        plan.update(principal=principal, protected_fx=round(floor, 2), closing_fx=m.cash[realm, "fx"],
                    closing_credit=round(debt - principal, 2))
        actual = month.finance[realm, "cargo_received"] + month.finance[realm, "freight_received"] * .65 + month.finance[realm, "insurance_profit_received"]
        self.receipts[realm] = .75 * self.receipts[realm] + .25 * actual
        self.import_history[realm]=.75*self.import_history[realm]+.25*(plan["essential_spending"]+plan["industrial_spending"]+plan["discretionary_spending"])
        self.earnings_history[realm]=.92*self.earnings_history[realm]+.08*actual
        self.essential_history[realm]=.90*self.essential_history[realm]+.10*plan['essential_budget']
        return principal

    def interest_rate(self, month, realm, base):
        return base + (.0012 if month.economic[realm]["repayment"] == "restructured" else 0)

    def record_bank_income(self, month):
        self.bank_income = sum(month.finance[r, "credit_interest_paid"] for r in self.market.realms)
