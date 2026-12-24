"""Development edition: explicit manufacturing, transferable finance and persistent human capital.
All quantities are scenario estimates in the original Atlas units, not historical data.
"""
import csv, json, math
from collections import Counter, defaultdict
from copy import deepcopy
from pathlib import Path
import currency
import market_response
import war
import careful_growth
import real_uses
import modern_world
import new_industries
import levers

# output: label, parent sector, price multiplier, input tonnes per output tonne, stage
GOODS = {
 'flour':('Flour and milled grain','food',1.13,{'wheat':1.22},0),
 'milled_rice':('Milled rice','food',1.12,{'rice':1.19},0),
 'canned_fish':('Canned fish','food',1.6,{'fish':1.20,'salt':.035,'steel':.025},1),
 'meat_dairy':('Meat and dairy products','food',1.65,{'livestock':1.25,'salt':.025},0),
 'preserves':('Fruit preserves','food',1.5,{'fruit':1.2,'sugar':.16},0),
 'refined_sugar':('Refined sugar','food',1.3,{'sugar':1.1,'coal':.06},0),
 'roasted_coffee':('Roasted coffee','food',2.1,{'coffee':1.18,'coal':.04},0),
 'packed_tea':('Packaged tea','food',1.7,{'tea':1.03,'paper':.04},1),
 'edible_oils':('Edible oils','food',1.55,{'olives':1.8},0),
 'lumber':('Sawn construction lumber','paper',.62,{'timber':1.65,'coal':.035},0),
 'pulp':('Wood pulp','paper',.68,{'timber':1.85,'chemicals':.065},1),
 'packaging':('Printing and packaging','paper',1.4,{'paper':.8,'chemicals':.06},2),
 'furniture':('Furniture and joinery','consumer',.95,{'lumber':.94,'hardwood':.25,'steel':.04},2),
 'ore_concentrate':('Iron concentrate','steel',.42,{'iron':1.65,'coal':.10},0),
 'fabricated_steel':('Fabricated steel','steel',1.38,{'steel':1.05,'coal':.08},1),
 'refined_copper':('Refined copper','machinery',1.7,{'copper':1.22,'coal':.15},0),
 'industrial_chemicals':('Industrial chemical products','chemicals',1.35,{'chemicals':.8,'salt':.18},1),
 'petrochemicals':('Petrochemical feedstocks','chemicals',1.45,{'oil':1.12,'coal':.12},0),
 'pharmaceuticals':('Pharmaceuticals','chemicals',3.8,{'industrial_chemicals':.5,'paper':.08},2),
 'explosives':('Industrial explosives','chemicals',2.0,{'chemicals':.8,'fertilizer':.22},2),
 'rubber_products':('Rubber products','consumer',1.1,{'rubber':.72,'chemicals':.12},1),
 'plastics':('Early synthetic materials','consumer',1.2,{'petrochemicals':.82,'chemicals':.17},2),
 'lubricants':('Industrial lubricants','refined',1.7,{'oil':1.13,'chemicals':.04},0),
 'machine_tools':('Machine tools','machinery',1.5,{'machinery':.54,'steel':.39,'refined_copper':.06},2),
 'farm_equipment':('Agricultural equipment','machinery',1.25,{'machinery':.60,'steel':.32,'rubber_products':.07},2),
 'electrical_equipment':('Electrical equipment','machinery',1.6,{'machinery':.48,'refined_copper':.26,'rubber_products':.1},2),
 'rail_equipment':('Railway equipment','machinery',1.3,{'fabricated_steel':.72,'machinery':.24},2),
 'marine_engines':('Marine engines','machinery',1.55,{'machinery':.68,'fabricated_steel':.25},2),
 'motor_vehicles':('Motor vehicles','machinery',1.4,{'machinery':.52,'fabricated_steel':.38,'rubber_products':.12},2),
 'precision_instruments':('Precision instruments','machinery',2.2,{'machinery':.50,'refined_copper':.12,'aluminum':.16},2),
 'clothing':('Finished clothing','textiles',1.55,{'textiles':.91,'chemicals':.035},2),
 'leather':('Leather products','consumer',1.1,{'livestock':1.35,'chemicals':.12},1),
}
SERVICES={'retail':.23,'freight':.10,'port_services':.045,'banking':.075,'clearing':.025,'insurance':.025,'professional':.09,'telecom':.055,'education':.115,'healthcare':.105,'construction':.105,'hospitality':.035}
FOOD_SPECIAL={k for k,v in GOODS.items() if v[1]=='food'}
PROJECT_MATERIALS={
 'farm':{'fertilizer':.075,'machinery':.035},'education':{'paper':.035,'lumber':.035},
 'health':{'paper':.025,'chemicals':.035},'sanitation':{'cement':.08,'steel':.045},
 'research':{'paper':.025,'machinery':.035},'service_cap':{'paper':.015,'lumber':.025},
 'power':{'steel':.11,'cement':.14,'machinery':.10},'rail':{'steel':.18,'cement':.10,'machinery':.10},
 'housing':{'lumber':.10,'cement':.12},'factory':{'steel':.12,'cement':.12,'machinery':.10},
 'port':{'steel':.12,'cement':.17,'machinery':.07},'storage':{'lumber':.07,'cement':.07},
 'merchant':{'steel':.12,'machinery':.10},'yard':{'steel':.15,'cement':.13,'machinery':.10},
 'bulk_terminal':{'steel':.16,'cement':.2,'machinery':.10},'oil_terminal':{'steel':.19,'cement':.12,'machinery':.12},'extraction':{'steel':.13,'machinery':.14,'cement':.07},'yard_expansion':{'steel':.25,'cement':.20,'machinery':.12},'heavy_slip':{'steel':.27,'cement':.25,'machinery':.13},'repair_yard':{'steel':.15,'cement':.12,'machinery':.16},'irrigation':{'cement':.14,'steel':.08,'machinery':.07}}

SPECIALTIES={
'01A':'banking clearing professional food paper','01B':'food preserves refined_sugar packed_tea port_services','01C':'refined petrochemicals chemicals fertilizer paper','02A':'machinery machine_tools electrical_equipment rail_equipment cement','02B':'steel machinery fabricated_steel machine_tools','02C':'refined petrochemicals lubricants machinery banking','03A':'precision_instruments machinery ceramics marine_engines','03B':'food flour milled_rice fertilizer textiles','03C':'fertilizer industrial_chemicals textiles chemicals','04A':'lumber pulp paper ore_concentrate','04B':'steel machinery electrical_equipment textiles','04C':'ceramics cement edible_oils port_services professional','05A':'insurance freight port_services food','05B':'refined petrochemicals lubricants healthcare education','05C':'ore_concentrate steel refined_copper fabricated_steel farm_equipment','06A':'machinery clothing textiles marine_engines','06C':'steel machinery marine_engines fabricated_steel','07A':'steel machinery rail_equipment farm_equipment','07B':'textiles clothing consumer refined_sugar','07C':'food flour cement freight','08A':'rubber_products clothing freight banking textiles','08B':'food roasted_coffee lumber canned_fish port_services','08C':'aluminum marine_engines machinery fabricated_steel','09A':'ore_concentrate refined_copper rail_equipment meat_dairy','09B':'paper pulp aluminum marine_engines','09C':'port_services insurance freight clearing','10A':'freight rail_equipment food machinery','10B':'banking clearing rail_equipment machinery chemicals','10C':'preserves food lumber milling ore_concentrate','11A':'banking professional food fabricated_steel','11B':'food flour meat_dairy farm_equipment cement','11C':'cement preserves refined_copper food','12A':'marine_engines precision_instruments machinery steel','12B':'food preserves port_services industrial_chemicals','12C':'lumber canned_fish packed_tea paper','13A':'precision_instruments port_services insurance refined_copper','13B':'paper lumber refined_sugar marine_engines','13C':'clothing textiles refined_sugar food'}

def prepare(project, config, directory):
    e=project['frames'][0]['world']['economy']; cat=e['catalog']; names={n['name']:n['id'] for n in e['nations']}
    with open(directory/'1942 Relationship Scores.csv',encoding='utf-8-sig',newline='') as f: rows=list(csv.DictReader(f))
    scores={(names[row['Realm']],names[k]):int(v) for row in rows for k,v in row.items() if k in names and v}
    for rel in config['relations']:
        rel['score']=scores.get((rel['a'],rel['b']),0)
        if {rel['a'],rel['b']}=={'05C','12A'}: rel.update(score=4,stance='trade',basis='Approved commercial rapprochement',public_note='Nonexclusive iron, fuel and industrial trade; not a military alliance.')
    config['relationship_scale']={'min':-10,'max':10,'neutral':0,'symmetric':True,'status_separate':True}
    config['name']='1942–1951 Development Economy'; config['development_enabled']=True
    config['campaign_years']=10
    # Allocate small opening market shares to new lines; these are not extra free base output.
    groups=defaultdict(list)
    for k,(label,parent,mult,recipe,stage) in GOODS.items():
        groups[parent].append(k)
        cat[k]={'id':k,'name':label,'category':'Manufactured','reference_value_per_tonne':round(cat[parent]['reference_value_per_tonne']*mult,3),'kg_per_person_year':0,'unit':'metric tonnes/year','inputs_tonnes_per_output_tonne':recipe}
    if config.get("stabilization_stage",0)>=2:
        for _ in range(3):
            for k,(_,parent,mult,recipe,stage) in GOODS.items():
                raw=sum(cat[c]['reference_value_per_tonne']*q for c,q in recipe.items())
                margin=.22 if stage==0 else .30 if stage==1 else .38
                cat[k]['reference_value_per_tonne']=round(max(raw/(1-margin),cat[parent]['reference_value_per_tonne']*mult*.80),3)
    old_bal=list(e['balances']); e['balances']=[]
    for row in old_bal:
        parent=row['commodity']; keys=groups.get(parent,[])
        if keys:
            # 12% of original final demand moves to specific output lines, by value.
            qty=row['civilian_and_public_demand_tonnes_year']; ratio=.035 if config.get("stabilization_stage",0)>=2 else .12
            row['civilian_and_public_demand_tonnes_year']=qty*(1-ratio)
            for k in keys:
                d=qty*ratio*cat[parent]['reference_value_per_tonne']/cat[k]['reference_value_per_tonne']/len(keys)
                e['balances'].append({**row,'commodity':k,'production_tonnes_year':0,'civilian_and_public_demand_tonnes_year':d,'industrial_input_demand_tonnes_year':0,'total_demand_tonnes_year':d,'surplus_tonnes_year':-d,'indicative_exports_tonnes_year':0,'indicative_imports_tonnes_year':d*.35,'unserved_tonnes_year':d,'remaining_surplus_tonnes_year':0})
        e['balances'].append(row)
    initial=list(e['industries']); additions=[]
    for r in names.values():
        realm=[p for p in initial if p['realm_id']==r]; priorities=SPECIALTIES.get(r,'').split()
        for p in realm:
            choices=[k for k in groups.get(p['commodity'],[]) if k in priorities]
            if not choices and p['commodity'] in groups:
                # Match material inputs to the preexisting facility's specialization.
                choices=sorted(groups[p['commodity']],key=lambda k:-len(set(GOODS[k][3])&set(p['potential_inputs_tonnes_year'])))[:1]
            if not choices: continue
            k=choices[0]; share=(.055 if k in priorities else .025) if config.get("stabilization_stage",0)>=2 else .10; cap=p['potential_output_tonnes_year']*share*cat[p['commodity']]['reference_value_per_tonne']/cat[k]['reference_value_per_tonne'];
            if cap<1: continue
            for field in ('output_tonnes_year','potential_output_tonnes_year'): p[field]*=1-share
            for field in ('inputs_tonnes_year','potential_inputs_tonnes_year'):
                p[field]={c:n*(1-share) for c,n in p[field].items()}
            ins={c:cap*n for c,n in GOODS[k][3].items()}; new={**p,'id':'D-'+p['id'],'commodity':k,'output_tonnes_year':cap,'potential_output_tonnes_year':cap,'inputs_tonnes_year':ins,'potential_inputs_tonnes_year':ins,'market_recipe_revision':'balanced','development_project':True}; additions.append(new)
    e['industries']+=additions; e['development_services']=SERVICES; e['development_specialties']=SPECIALTIES
    return project,config

POLICY_SECTORS={'naval':{'yard','yard_expansion','heavy_slip','repair_yard','merchant','marine_engines','fabricated_steel','steel','machinery'},'continental':{'military','tanks','artillery','ammunition','small_arms','motor_vehicles','rail','rail_equipment','steel'},'agriculture':{'farm','irrigation','fertilizer','farm_equipment','storage','food'},'heavy_industry':{'steel','machine_tools','power','machinery','fabricated_steel'},'commerce':{'port','bulk_terminal','oil_terminal','merchant','storage','service_cap'},'resources':{'extraction','oil_terminal','bulk_terminal','refined','petrochemicals','chemicals','fertilizer'},'technology':{'research','precision_instruments','machine_tools','education'},'self_sufficiency':set()}

class Development:
    def __init__(self,m):
        self.m=m; self.base={r:p['population'] for r,p in m.profiles.items()}; self.base_services={r:p['services_value_month'] for r,p in m.profiles.items()}; self.base_demand=m.demand.copy(); self.base_raw={k:list(v) for k,v in m.raw.items()}; self.data={}; self.projects=defaultdict(list); self.deposits=Counter(); self.loans=Counter(); self.foreign_loans=Counter(); self.completed=defaultdict(list); self.public_loans=Counter(); self.new_id=0; self.last={}; self.history=defaultdict(list); self.service_exports=Counter(); self.goods_use=Counter(); self.initial_capital={}; self.cs=defaultdict(Counter); self.last_output={}; self.opening_fx_credit={r:p['credit_limit'] for r,p in m.profiles.items()}; self.reserved=Counter(); self.working_loans=Counter(); self.initial_demand=self.base_demand.copy(); self.last_real_income={}; self.initial_health={}; self.revenue=Counter(); self.foreign_bonds=Counter()
        for r,p in m.profiles.items():
            dev=p['development']; pop=p['population']; cap=sum(x['potential_output_tonnes_year']*m.anchor[x['commodity']] for x in m.plants[r]); self.initial_capital[r]=max(cap,1)
            self.data[r]={'population':pop,'urban':p['urban_share'],'education':.18+.62*dev,'health':.3+.53*dev,'sanitation':.24+.62*dev,'research':.05+.38*dev,'power':.25+.64*dev,'rail':.2+.56*dev,'housing':.38+.5*dev,'farm':1.,'productivity':1.,'service_cap':1.,'capital':cap,'births':0,'deaths':0,'migration':0,'investment':0.,'maintenance':0.,'foreign_debt':0.,'public_debt':0.,'private_debt':0.,'agronomy':1.,'real_household_income_per_capita':0.,'living_standard':0.}
            m.cash[r,'bank']=0; self.initial_health[r]=dict(self.data[r])
            d=self.data[r];d.update(cultivated_hectares=0.,potential_hectares=0.,irrigation=1.,storage_factor=1.,rail_gain=0.,repair_capacity=1.,extraction_factor=1.)
            for site in m.economy['sites']:
                if site['realm_id']==r and site.get('region_class')=='agriculture':
                    worked=site.get('production_basis',{}).get('worked_hectares',0);d['cultivated_hectares']+=worked;d['potential_hectares']+=worked/max(.25,min(1,site.get('development',.75)))
            self.initial_health[r]=dict(d)
        # Model the opening service estimate as separate capacities, not additional GDP.
        self.weights={}
        for r,p in m.profiles.items():
            pref=SPECIALTIES.get(r,'').split(); shares={s:v*(1.5 if s in pref else 1) for s,v in SERVICES.items()}; total=sum(shares.values()); self.weights[r]={s:v/total for s,v in shares.items()}
        for row in m.config.get('development_orders',[]):
            r=row.get('realm'); kind=row.get('kind'); c=row.get('commodity'); start=int(row.get('first_month',1)); budget=float(row.get('budget',0)); months=int(row.get('months',6))
            if r not in m.realms or kind not in (set(PROJECT_MATERIALS) if m.config.get('military_industrial_stage',0)>=3 else {'education','health','sanitation','research','power','rail','housing','farm','service_cap','port','storage','merchant','yard','factory'}) or not 1<=start<=m.periods or budget<=0 or not math.isfinite(budget) or not 1<=months<=36 or (kind=='factory' and c not in GOODS and c not in {x['commodity'] for x in m.plants[r]}):raise ValueError('Invalid development order '+str(row))
            self.new_id+=1;self.projects[r].append({'id':f'M{self.new_id:04d}','kind':kind,'commodity':c,'start':start,'remaining':months,'months':months,'budget':budget,'spent':0.,'site':None,'state':'queued','bond_finance':bool(row.get('bond_finance'))})

    def finance(self,month,r):
        m=self.m; bank=(r,'bank'); hh=(r,'households'); firm=(r,'estates_firms'); crown=(r,'crown'); base=m.profiles[r]['services_value_month'];
        # Savings are transfers from cash, not newly created purchasing power.
        deposit=m.transfer(month,'bank_deposit',hh,bank,max(0,m.cash[hh]-.65*base)*(.012 if m.config.get('recovery_stage',0)>=10 else .025)); self.deposits[r]+=deposit
        payment=m.transfer(month,'bank_principal',firm,bank,min(self.loans[r]*.012,max(0,m.cash[firm]-base)*.035)); self.loans[r]-=payment
        m.transfer(month,'bank_interest',firm,bank,min(self.loans[r]*.004,m.cash[firm]*.005))
        withdrawal=m.transfer(month,'bank_withdrawal',bank,hh,min(self.deposits[r]*(.03 if m.config.get('recovery_stage',0)>=10 else .004),max(0,(.65 if m.config.get('recovery_stage',0)>=10 else .40)*base-m.cash[hh]),m.cash[bank]*(.10 if m.config.get('recovery_stage',0)>=10 else .04))); self.deposits[r]-=withdrawal
        if self.deposits[r]>0:
            interest_cap=self.deposits[r]*.001
            if m.config.get('recovery_stage',0)>=10:interest_cap=min(interest_cap,month.finance[r,'bank_interest_received']*.60)
            m.transfer(month,'deposit_interest',bank,hh,min(interest_cap,max(0,m.cash[bank]-.18*self.deposits[r])))
        # External project lending only from surplus FX; explicit borrower liability and principal repayment.
        for (lender,borrower),balance in list(self.foreign_loans.items()):
            if borrower!=r or balance<=0: continue
            room=max(0,m.cash[r,'fx']-.6*m.profiles[r]['opening_fx']); interest=m.transfer(month,'development_interest',(r,'fx'),(lender,'fx'),min(balance*.0035,room*.08)); pay=m.transfer(month,'development_principal',(r,'fx'),(lender,'fx'),min(balance*.008,max(0,room-interest)*.12)); self.foreign_loans[lender,r]-=pay
        public_payment=m.transfer(month,'sovereign_bond_principal',crown,bank,min(self.public_loans[r]*.008,max(0,m.cash[crown]-base)*.025)); self.public_loans[r]-=public_payment
        m.transfer(month,'sovereign_bond_interest',crown,bank,min(self.public_loans[r]*.003,m.cash[crown]*.004)); self.data[r]['public_debt']=self.public_loans[r]
        if m.config.get('recovery_stage',0)>=10:
            repayment=m.transfer(month,'domestic_working_principal',firm,bank,min(self.working_loans[r]*.055,max(0,m.cash[firm]-.6*base)*.16));self.working_loans[r]-=repayment
            m.transfer(month,'domestic_working_interest',firm,bank,min(self.working_loans[r]*.0035,max(0,m.cash[firm]-.35*base)*.04))
        self.data[r]['private_debt']=self.loans[r]+self.working_loans[r]; self.data[r]['foreign_debt']=sum(v for (a,b),v in self.foreign_loans.items() if b==r)

    def begin(self,month,n):
        m=self.m
        for r,d in self.data.items():
            p=m.profiles[r]; pop=d['population']; p['population']=pop; p['urban_share']=d['urban']; p['rural_population']=round(pop*(1-d['urban'])); p['development']=min(.99,(d['education']+d['health']+d['sanitation']+d['power']+d['research'])/4.5)
            labor=.48*pop; p['labor_force']=round(labor); p['skilled_workers']=round(labor*(.12+.43*d['education'])); p['urban_workers']=round(labor*d['urban']); p['development_stats']={k:round(v,5) for k,v in d.items()}
            # Local electricity provision and industrial labor constrain operations; calibrated to opening industry.
            workforce=.48*pop; industry_workers=workforce*(.12+.17*d['urban'])*d.get('joined',1)*war.factory_hands(m,r); skilled=workforce*(.12+.43*d['education']); labor_need=self.initial_capital[r]/max(1,self.base_services[r]*12)*self.base[r]*.10 + max(0,d['capital']-self.initial_capital[r])/max(1,self.base_services[r]*12)*self.base[r]*.10; electricity_need=max(1,d['capital']*.00008); power_supply=max(1,self.initial_capital[r]*.00008*(.87+.25*d['power'])*d['productivity']); p['electricity_mwh_month']={'capacity':power_supply,'demand':electricity_need}; p['employment']={'agriculture':round(workforce*(1-d['urban'])*.68),'industry':round(min(industry_workers,labor_need)),'skilled':round(skilled),'military':p['army']+m.procurement.recruited[r]}; p['industrial_operating_factor']=min(1,industry_workers/max(1,labor_need),power_supply/electricity_need)
            p['factory_jobs'],p['factory_workers']=labor_need,industry_workers
            if m.config.get('stabilization_stage',0)>=4:p['industrial_efficiency']=1+min(.04,max(0,d['productivity']-1)*.25)
            if m.config.get('recovery_stage',0)>=5:
                p['industrial_efficiency']=1+min(.18,max(0,d['productivity']-1)*.75)
                # Additional installed generating capacity depends on completed power projects.
                power_supply*=1+max(0,d['power']-self.initial_health[r]['power'])*2.5
                if m.config.get('warfighting_reform_stage',0)>=2:power_supply+=d.get('installed_power_mwh',0)
                p['electricity_mwh_month']['capacity']=power_supply
                p['industrial_operating_factor']=min(1,industry_workers/max(1,labor_need),power_supply/electricity_need)
            p['industrial_operating_factor']*=real_uses.effect(m,r,'power')*war.fed(m,r)
            for c in m.commodities:
                growth=max(0,d['productivity']-1)*(.25 if c in ('wheat','rice','fish','food','livestock') else .65)
                if m.config.get('recovery_stage',0)>=5 and r in self.last_real_income and c not in ('wheat','rice','fish','food','livestock','coal','oil','refined','gas'):
                    growth=max(0,min(.35,.65*(self.last_real_income[r][1]/max(1,self.last_real_income[r][0])-1)))
                m.demand[r,c]=self.base_demand.get((r,c),0)*pop/self.base[r]*(1+growth)
                if m.floating and not market_response.on(m,'families'):m.demand[r,c]*=currency.appetite(m,r,c)
            if new_industries.active(m):
                m.plain_growth.pop(r,None); m.plain_growth[r]=real_uses.growth(m,r); new_industries.richer(m,r,m.plain_growth[r]*self.base[r]/pop-1)
            if m.config.get('recovery_stage',0)>=4:
                staple=sum(self.base_demand.get((r,c),0) for c in ('wheat','rice','fish','livestock','food'))
                raw=sum(q for c in ('wheat','rice','fish','livestock','food') for q,_ in self.base_raw.get((r,c),[]))
                # Import-dependent nations build attainable buffers through actual purchases, not free stock.
                p['reserve_months']['food']=min(3.0,1.6+1.2*max(0,1-raw/max(1,staple)))
                if m.config.get('military_industrial_stage',0)>=3:
                    policy=m.config.get('food_policy',{}).get(r,'market');p['reserve_months']['food']={'market':1.3,'strategic_reserve':3.,'self_sufficiency':2.0,'export':1.25,'rationing':2.5}[policy]*d['storage_factor']
                    if policy=='rationing':
                        for c in ('wheat','rice','fish','livestock','food'):m.demand[r,c]*=.95
            if market_response.on(m,'families'):market_response.family_demand(m,r,n)
            # Model output of each service from labor, productive capacity and institutions.
            scale=(pop/self.base[r])*((.20+.80*d['productivity']) if m.config.get('recovery_stage',0)>=5 else (.65+.35*d['productivity']))*d['service_cap']; vals={s:self.base_services[r]*v*scale for s,v in self.weights[r].items()};
            for s,key in [('education','education'),('healthcare','health'),('professional','education'),('telecom','power'),('freight','rail'),('port_services','rail'),('banking','education'),('insurance','research'),('clearing','education')]:
                orig=.18+.62*m.realms[r]['development_index'] if key=='education' else max(.05,self.history[r][0].get(key,d[key]) if self.history[r] else d[key]); vals[s]*=(.7+.3*d[key]/max(.05,orig))
            if m.config.get('stabilization_stage',0)>=3 and r in self.last_output:
                activity=self.last_output[r]; ratio=min(1.3,max(.25,activity))
                for sector in ('retail','freight','port_services','banking','clearing','insurance','professional','construction','hospitality'):
                    vals[sector]*=(.67+.33*ratio) if m.config.get('recovery_stage',0)>=5 else (.55+.45*ratio)
            if real_uses.active(m):real_uses.services(m,r,vals)
            if m.war:vals={s:v*war.at_work(m,r) for s,v in vals.items()}
            p['service_sectors']={s:round(v,2) for s,v in vals.items()}; p['services_value_month']=round(sum(vals.values()),2)
            self.finance(month,r)
        if (n-1)%(3 if m.config.get('recovery_stage',0)>=3 else 12)==0: self.plan(month,n)

    def plan(self,month,n):
        m=self.m
        from warfighting_reform import investment_case,on,plan_yards,YARD_MINIMUM
        if on(m,'yards'):plan_yards(m,n)
        for r,d in self.data.items():
            reform=m.config.get('stabilization_stage',0)>=3
            active=[o for o in self.projects[r] if o['remaining']>0 and o['start']<=n and o.get('state')!='cancelled' and not o.get('private')]
            if reform:
                # Stop indefinitely stalled appropriations; allow fresh investment while preserving completed work and expenditure.
                for o in active:
                    if o.get('stalled',0)>=(9 if m.config.get('recovery_stage',0)>=3 else 6) and o['id'].startswith('G'):o['state']='cancelled'
                active=[o for o in active if o['state']!='cancelled']
                if len(active)>=3:continue
            elif active:continue
            p=m.profiles[r]; available=max(0,m.cash[r,'crown']-.4*p['services_value_month'])+max(0,m.cash[r,'estates_firms']-p['services_value_month']); pref=modern_world.goods_names(m,SPECIALTIES.get(r,'').split()); last=self.last.get(r,{})
            # Recurring appropriations sized by productive income; public and private priorities compete for a limited purse.
            annual_budget=max(.004*self.base_services[r]*12,min(.045*self.base_services[r]*12,available*.27)); candidates=[]
            if reform:annual_budget=max(.005*self.base_services[r]*12,min(.085*self.base_services[r]*12,available*.55+p['services_value_month']*.20))
            if m.config.get('recovery_stage',0)>=3:
                # Quarterly, smaller modular projects; no commitment without a plausible cash balance.
                annual_budget=min(.025*self.base_services[r]*12,available*.32+p['services_value_month']*.12)
            stage=m.config.get('military_industrial_stage',0); policy=m.config.get('industrial_policy',{}).get(r,'self_sufficiency'); favored=set(modern_world.goods_names(m,POLICY_SECTORS.get(policy,set()))) if stage>=7 else set()
            kinds=['education','health','sanitation','research','power','rail','housing','farm','service_cap','port','storage','merchant','yard']
            if stage>=3:kinds+=['irrigation']
            if stage>=5:kinds+=['extraction']
            if stage>=6:kinds+=['bulk_terminal','oil_terminal','yard_expansion','heavy_slip','repair_yard']
            for k in kinds:
                v=d.get(k,.6); need=(1-v) if k not in ('farm','service_cap') else .35; need=max(.06,need)
                if k=='port':
                    ports=m.network.port_ids[r]; need=max((last.get('ports',{}).get(q,0) for q in ports),default=0)*.85 if ports else 0
                if k=='merchant': need=.36 if any(ports for ports in m.network.port_ids[r]) else 0
                if m.config.get('stabilization_stage',0)>=5 and k in ('merchant','port','service_cap') and any(x in ('freight','port_services','clearing','insurance','banking') for x in pref):need+=.18 if k=='service_cap' or m.network.port_ids[r] else 0
                if k=='yard': need=.26 if m.procurement.yards[r] else 0
                if stage>=3 and k in ('farm','irrigation'):
                    room=max(0,d['potential_hectares']-d['cultivated_hectares']);need=(.55+last.get('food_gap',0)*5) if d['cultivated_hectares'] and (k=='irrigation' or room>1) else 0
                if k=='extraction':need=.66 if any(owner==r and c not in ('wheat','rice','fish','livestock','fruit','cotton','sugar','tea','coffee','rubber','wool','olives','timber','hardwood') and rows for (owner,c),rows in self.base_raw.items()) else 0
                if k in ('bulk_terminal','oil_terminal'):
                    mode='bulk' if k=='bulk_terminal' else 'tanker';need=.6 if any(mode in m.network.ports[q]['capacity'] for q in m.network.port_ids[r]) else 0
                    if need and m.config.get('military_industrial_revision',0)>=2:
                        pressure=max(last.get('ports',{}).values(),default=0);need+=min(.75,pressure*.65+last.get('food_gap',0)*4) if mode=='bulk' else pressure*.15
                if k in ('yard_expansion','heavy_slip','repair_yard'):need=.75 if m.procurement.yards[r] and (k!='heavy_slip' or max(y[0] for y in m.procurement.yards[r])>=3) else 0
                if k=='storage': need=.2+last.get('food_gap',0)*4
                if k=='farm':
                    ag=sum(q for (owner,c),rows in self.base_raw.items() if owner==r and c in ('wheat','rice','fish','livestock') for q,_ in rows)
                    need=.35+last.get('food_gap',0)*6
                    if reform and stage<3:need=(.65+last.get('food_gap',0)*8+min(.35,ag/max(1,p['population'])*12)) if ag else 0
                if k=='service_cap': need=.55 if any(x in SERVICES for x in pref) else .32
                if k=='education' and 'education' in pref: need+=.5
                if m.config.get('stabilization_stage',0)>=5 and k=='farm' and any(c in pref for c in ('food','flour','milled_rice','meat_dairy','farm_equipment')):need+=.12
                if k=='health' and 'healthcare' in pref: need+=.5
                if m.config.get('recovery_stage',0)>=6:
                    # Realm specialization remains data-driven; prioritize routes and utilities only where useful.
                    if k=='power':
                        need+=.45*max(0,1-p.get('industrial_operating_factor',1))
                        if m.config.get('warfighting_reform_stage',0)>=2:
                            grid=p['electricity_mwh_month']; ratio=grid['capacity']/max(1,grid['demand'])
                            need+=max(0,1.12-ratio)*4
                    if k=='rail' and not m.network.port_ids[r]:need+=.18
                    if k=='service_cap' and any(x in SERVICES for x in pref):need+=.20
                    if k=='farm' and last.get('food_gap',0)>.03:need+=.22
                if reform:
                    mats=modern_world.shares(m,PROJECT_MATERIALS[k]); cover=sum(1-min(1,last.get('gaps',{}).get(c,.15)) for c in mats)/len(mats)
                    need=.8*need+.2*cover if need>0 else 0
                if m.config.get('military_industrial_revision',0)>=2 and k in ('farm','irrigation','storage') and need>0:need+=min(.85,last.get('food_gap',0)*12)
                if stage>=5:
                    if k in ('service_cap','housing','health','sanitation'):need*=.70
                    if k in ('power','rail','research','port','storage','merchant','yard','farm','irrigation','extraction'):need*=1.12
                    if k in favored:need*=1.42
                if on(m,'yards') and k in YARD_MINIMUM:
                    need=0  # shipyards have their own programme in warfighting_reform.plan_yards
                candidates.append((need*1.15,k,None))
            for c in market_response.arsenals(m,r) if market_response.on(m,'investors') else sorted(set(pref)|set(k for k,v in last.get('gaps',{}).items() if v>.15)|favored):
                if c not in m.anchor or c not in GOODS and c not in {x['commodity'] for x in m.plants[r]} and not (stage>=5 and m.catalog[c].get('inputs_tonnes_per_output_tonne')): continue
                # Assess shortage, existing exports and an adjacent sector, not just raw prices.
                gap=last.get('gaps',{}).get(c,.1); exported=last.get('exports',{}).get(c,0); demand=m.demand.get((r,c),0)*12
                if c in GOODS:
                    inputs=modern_world.recipe(m,c,GOODS[c][3]); input_security=sum(1-last.get('gaps',{}).get(k,.15) for k in inputs)/max(1,len(inputs))
                else: input_security=.78
                score=(.44+min(.6,gap)+min(.22,exported/max(1,demand)) + (.18 if c in pref else 0))*input_security
                if reform:
                    # Evaluate actual demand, industrial inputs, exports and input security rather than scarcity alone.
                    revenue=(demand+exported*12)*m.anchor[c]; size=min(1,revenue/max(1,p['services_value_month']*1.8))
                    score=(.35*size+.30*min(1,gap)+.20*input_security+.15*(c in pref))*(.30+.70*input_security)
                if m.config.get('recovery_stage',0)>=3:
                    # Reward demonstrated demand and inputs, not merely shortage. Expansion of existing viable lines wins over greenfield complexity.
                    existing=any(x['commodity']==c for x in m.plants[r]); adjacent=existing or (c in pref and input_security>=.70)
                    if not adjacent:continue
                    score*=1.42 if existing else 1.10
                    if c in ('steel','machinery','chemicals','fertilizer','cement','textiles','fabricated_steel','machine_tools'):score+=.18*input_security
                    if m.config.get('recovery_stage',0)>=8 and existing and c in ('fertilizer','chemicals','machinery','steel','cement','rail_equipment','farm_equipment'):score+=.22*input_security
                if stage>=5 and c in ('military','tanks','artillery','ammunition','small_arms','marine_engines','machine_tools','fabricated_steel','steel','machinery','fertilizer','chemicals','refined_copper'):score+=.28*input_security
                if c in favored:score*=1.45
                if m.config.get('military_industrial_revision',0)>=2 and c in ('fertilizer','chemicals','farm_equipment','marine_engines','military','tanks','artillery','ammunition','small_arms','machine_tools'):score+=.15*input_security
                candidates.append((investment_case(m,r,c,score),'factory',c))
            # Two to three coexisting projects, with different sectors and so no one-time scripted finish.
            candidates.sort(reverse=True,key=lambda q:(q[0],q[1],q[2] or '')); chosen=[]
            for score,kind,c in candidates:
                if len(chosen)>=3-len(active) if reform else len(chosen)>=3: break
                if reform and (any(o['kind']==kind and o['commodity']==c for o in active) or score<=0):continue
                if kind in [v[1] for v in chosen] and kind!='factory':continue
                if kind=='factory' and sum(v[1]=='factory' for v in chosen)>=1: continue
                chosen.append((score,kind,c))
            # A balanced portfolio reserves an opportunity for a viable productive industrial project.
            if m.config.get('recovery_stage',0)>=3 and chosen and not any(o['kind']=='factory' for o in active) and not any(q[1]=='factory' for q in chosen):
                factories=[q for q in candidates if q[1]=='factory' and q[0]>.42]
                if factories:chosen[-1]=max(factories,key=lambda q:q[0])
            # Public human capital normally receives one slot even for industrial powers.
            if chosen and (m.config.get('recovery_stage',0)<3 or len(chosen)>1 and not any(q[1]=='factory' for q in chosen)) and not any(q[1] in ('education','health','sanitation','research','farm') for q in chosen): chosen[-1]=max((q for q in candidates if q[1] in ('education','health','sanitation','research')),key=lambda q:q[0])
            for _,kind,c in chosen:
                self.new_id+=1; budget=annual_budget/len(chosen); months=6 if kind in ('factory','rail','power','yard','port') else 4
                if stage>=6 and kind in ('heavy_slip','yard_expansion','repair_yard'):
                    months=12 if kind=='heavy_slip' else 8
                    minimum={'heavy_slip':20000000,'yard_expansion':8000000,'repair_yard':4000000}[kind]
                    if m.config.get('military_industrial_revision',0)>=2 and kind=='heavy_slip' and available>minimum*2:budget=max(budget,minimum)
                    if budget < minimum:continue
                if budget<=0:continue
                self.projects[r].append({'id':f'G{self.new_id:04d}','kind':kind,'commodity':c,'start':n,'remaining':months,'months':months,'budget':budget,'spent':0.,'site':None,'state':'queued','bond_finance':reform,'stalled':0})
            # Optional bilateral credit for a financially constrained realm, prioritizing positive relations.
            if m.cash[r,'fx'] < .45*p['opening_fx']:
                partners=sorted((m.diplomacy.score(k,r,n),m.cash[k,'fx'],k) for k in m.realms if k!=r and m.diplomacy.stance(k,r,n)!='war')
                if partners:
                    score,fx,k=partners[-1]; spare=max(0,fx-1.4*m.profiles[k]['opening_fx']); amount=min(spare*.06,p['opening_fx']*.15)
                    if score>=2 and amount>0:
                        paid=m.transfer(month,'development_loan',(k,'fx'),(r,'fx'),amount); self.foreign_loans[k,r]+=paid

    def project_bill(self,o):
        cost=o['budget']/o['months'];return {c:cost*w/max(1,self.m.anchor[c]) for c,w in modern_world.shares(self.m,PROJECT_MATERIALS[o['kind']]).items()}

    def reserve_materials(self,month,n):
        m=self.m;target=Counter()
        for r,orders in self.projects.items():
            for o in orders:
                if o['remaining']<=0 or o['start']>n or o.get('state')=='cancelled':continue
                payer=(r,'estates_firms' if o['kind'] in ('factory','service_cap','merchant','extraction') or o.get('dock') else 'crown')
                # Only reserve amounts for projects whose next stage is funded or close to funded.
                if m.cash[payer]<o['budget']/o['months']*.55:continue
                for c,q in self.project_bill(o).items():target[r,c]+=q
        for key in set(target)|set(self.reserved):
            r,c=key; stock=m.stocks[key]; old=min(stock,self.reserved[key],target[key]);
            # Existing reservations survive arrivals and monthly production. Reserve new units only
            # above basic local operating requirements, with no claim on household food.
            floor=(sum(m.needs(r,c,n))*.35+m.working_inputs(key)*.35)
            self.reserved[key]=max(0,min(target[key],stock,max(old,stock-floor)))
        # The order planner buys missing physical requirements; no claim of ownership until delivered.
        for key,q in target.items():month.procurement_orders[key]=max(month.procurement_orders[key],max(0,q-self.reserved[key]))

    def build_recovery(self,month,n):
        m=self.m
        for r,orders in self.projects.items():
            d=self.data[r];p=m.profiles[r];bank=(r,'bank')
            for o in orders:
                if o['remaining']<=0 or o['start']>n or o.get('state')=='cancelled':continue
                kind=o['kind'];private=kind in ('factory','service_cap','merchant','extraction') or bool(o.get('dock'));payer=(r,'estates_firms' if private else 'crown');cost=o['budget']/o['months'];goods=self.project_bill(o)
                due=cost+sum(q*(m.prices[r,c]-m.anchor[c]) for c,q in goods.items());due=max(cost*.55,due)
                if any(self.reserved[r,c]+1e-6<q for c,q in goods.items()):
                    o['state']='materials';o['stalled']=o.get('stalled',0)+1;continue
                loans=self.loans if private else self.public_loans
                from warfighting_reform import outlay_reserve as reserve
                buffer=p['services_value_month']*.035 if private else reserve(m,r,n,month)
                if m.cash[payer]<due+buffer and (private or o.get('bond_finance')) and loans[r]<p['services_value_month']*1.1:
                    credit=min(due,max(0,m.cash[bank]-.25*self.deposits[r]))
                    if m.config.get('warfighting_reform_stage',0):
                        credit=min(credit,max(0,p['services_value_month']*1.1-loans[r]),max(0,m.cash[bank]-max(.35*self.deposits[r],.12*p['services_value_month'])),max(0,due+buffer-m.cash[payer]))
                        if not private and m.cash[payer]<buffer:credit=0
                    q=m.transfer(month,'capital_loan' if private else 'sovereign_bond_issue',bank,payer,credit);loans[r]+=q
                if m.cash[payer]<due+buffer:o['state']='funding';o['stalled']=o.get('stalled',0)+1;continue
                paid=m.transfer(month,'development_investment',payer,(r,'merchants' if private else 'estates_firms'),due)
                for c,q in goods.items():
                    m.stocks[r,c]-=q;self.reserved[r,c]=max(0,self.reserved[r,c]-q);month.investment_used[r,c]+=q
                o['spent']+=paid;o['remaining']-=1;o['state']='building';o['stalled']=0;d['investment']+=paid
                if not o['remaining']:self.install(r,o,n)
            maint=min(p['services_value_month']*.02,d['capital']*.00020);paid=m.transfer(month,'capital_maintenance',(r,'estates_firms'),(r,'merchants'),maint);d['maintenance']+=paid
            if paid<maint*.95:d['productivity']*=.9995

    def build(self,month,n):
        if self.m.config.get("recovery_stage",0)>=3:return self.build_recovery(month,n)
        m=self.m
        for r,orders in self.projects.items():
            d=self.data[r]; p=m.profiles[r]
            for o in orders:
                if o['remaining']<=0 or o['start']>n or o.get('state')=='cancelled':continue
                kind=o['kind']; private=kind in ('factory','service_cap','merchant'); payer=(r,'estates_firms' if private else 'crown'); cost=o['budget']/o['months']; bank=(r,'bank')
                if private and m.cash[payer]<cost+p['services_value_month']*.5 and self.loans[r]<p['services_value_month']*1.2:
                    q=m.transfer(month,'capital_loan',bank,payer,min(cost,max(0,m.cash[bank]-.22*self.deposits[r]))); self.loans[r]+=q
                if not private and o.get('bond_finance') and m.cash[payer]<cost+p['services_value_month']*.05 and self.public_loans[r]<p['services_value_month']*.8:
                    q=m.transfer(month,'sovereign_bond_issue',bank,payer,min(cost,max(0,m.cash[bank]-.25*self.deposits[r])));self.public_loans[r]+=q
                # Physical construction goods are removed from the same stock ledger as trade/use.
                material_share=.16 if kind in ('education','health','sanitation','research','service_cap') else .42
                weights={'steel':.35,'cement':.40,'machinery':.25}; goods={c:cost*material_share*w/max(1,m.prices[r,c]) for c,w in weights.items()}
                reform=m.config.get('stabilization_stage',0)>=3
                if reform:goods={c:cost*w/max(1,m.prices[r,c]) for c,w in modern_world.shares(m,PROJECT_MATERIALS[kind]).items()}
                # A funded development program may procure a small part of current non-household civilian purchases.
                redirects={}
                if reform:
                    for c,q in goods.items():
                        spare=max(0,m.stocks[r,c]-m.demand.get((r,c),0)*.06)
                        redirects[c]=max(0,q-spare)

                if (any(redirects[c]>month.goods[r,c]['use'][1]*.25 for c in goods) if reform else any(m.stocks[r,c]-m.demand.get((r,c),0)*.20<q for c,q in goods.items())):
                    for c,q in goods.items():month.procurement_orders[r,c]+=q
                    o['state']='materials'; o['stalled']=o.get('stalled',0)+1; continue
                if m.cash[payer]<cost+p['services_value_month']*.035: o['state']='funding';o['stalled']=o.get('stalled',0)+1;continue
                paid=m.transfer(month,'development_investment',payer,(r,'merchants' if private else 'estates_firms'),cost); 
                for c,q in goods.items():
                    if redirects.get(c,0):
                        redirect=redirects[c];g=month.goods[r,c];g['use'][1]-=redirect;g['shortage']+=redirect;g['final_shortage']+=redirect;month.domestic[r,c]-=redirect;m.stocks[r,c]+=redirect
                    m.stocks[r,c]-=q;month.investment_used[r,c]+=q
                o['spent']+=paid; o['remaining']-=1; o['state']='building'; o['stalled']=0;d['investment']+=paid
                if not o['remaining']:self.install(r,o,n)
            # Ongoing upkeep finances repair services. Output decay occurs only if upkeep unaffordable.
            maint=min(p['services_value_month']*.02,d['capital']*.00020); paid=m.transfer(month,'capital_maintenance',(r,'estates_firms'),(r,'merchants'),maint); d['maintenance']+=paid
            if paid<maint*.95: d['productivity']*=.9995

    def install(self,r,o,n):
        from warfighting_reform import factory_growth,on
        m=self.m;d=self.data[r];k=o['kind']; c=o['commodity']; p=m.profiles[r]; real_spent=o['budget'] if m.config.get('recovery_stage',0)>=3 else o['spent']; scale=real_spent/max(1,self.base_services[r]*12); gain=min(.10,.022+scale*1.8);
        if m.config.get('military_industrial_stage',0)>=6 and k in ('port','bulk_terminal','oil_terminal','merchant','storage','yard_expansion','heavy_slip','repair_yard'):gain/=1+.12*sum(x['kind']==k for x in self.completed[r])
        o['completion_month']=n; o['state']='complete'
        if k=='factory':
            existing=[x for x in m.plants[r] if x['commodity']==c]; base=max(existing,key=lambda x:x['potential_output_tonnes_year'],default=None)
            if base:
                delta=factory_growth(m,r,c,base['potential_output_tonnes_year'],real_spent*.6/max(1,m.anchor[c])); ratio=delta/base['potential_output_tonnes_year']; base['potential_output_tonnes_year']+=delta
                for group in ('potential_inputs_tonnes_year','optional_market_inputs'):
                    for a,q in base.get(group,{}).items():base[group][a]+=q*ratio; m.recipes[r,a]+=q*ratio/12
                o['site']=base['city']; o['capacity_added']=delta
            elif (c in GOODS or (m.config.get('military_industrial_stage',0)>=5 and m.catalog[c].get('inputs_tonnes_per_output_tonne'))) and m.plants[r]:
                template=max(m.plants[r],key=lambda x:x['potential_output_tonnes_year']*m.anchor[x['commodity']]); delta=real_spent*.6/max(1,m.anchor[c]); recipe={a:delta*v for a,v in (modern_world.recipe(m,c,GOODS[c][3]) if c in GOODS else m.catalog[c]['inputs_tonnes_per_output_tonne']).items()}; base={**template,'id':'NEW-'+o['id'],'commodity':c,'potential_output_tonnes_year':delta,'output_tonnes_year':delta,'potential_inputs_tonnes_year':recipe,'inputs_tonnes_year':recipe,'optional_market_inputs':{},'rubber_sensitive_output':0}; m.plants[r].append(base); m.economy['industries'].append(base); o['site']=base['city'];o['capacity_added']=delta
                if real_uses.active(m):real_uses.add_small_inputs(m,base)
                for a,q in recipe.items():m.recipes[r,a]+=q/12
                # Domestic production can now be connected to real terrain-checked routes.
                point=(base['x'],base['y']); m.network.origins[r,c].append((delta,base['city'],point))
                for a,q in recipe.items():m.network.destinations[r,a].append((q,base['city'],point))
                m.options.cache_clear();m.network.feeder.cache_clear();m.network.overland.cache_clear()
            d['capital']+=real_spent
            if o.get('private'):market_response.installed(m,r,o,base)
        elif o.get('dock'):careful_growth.open_dock(m,r,o)
        elif k=='port' and m.network.port_ids[r]:
            q=max(m.network.port_ids[r],key=lambda q:self.last.get(r,{}).get('ports',{}).get(q,0)); port=m.network.ports[q]; factor=1+gain; port['monthly_tonnes']=round(port['monthly_tonnes']*factor);port['capacity']={a:round(v*factor) for a,v in port['capacity'].items()};o['site']=port['name'];o['capacity_added']=gain
        elif k=='merchant': p['merchant_payload']={a:round(v*(1+gain)) for a,v in p['merchant_payload'].items()};o['capacity_added']=gain
        elif k=='storage':p['reserve_months']={a:v*(1+gain) for a,v in p['reserve_months'].items()};d['storage_factor']*=1+gain;o['capacity_added']=gain
        elif m.config.get('military_industrial_stage',0)>=6 and k in ('bulk_terminal','oil_terminal'):
            mode='bulk' if k=='bulk_terminal' else 'tanker';ports=[q for q in m.network.port_ids[r] if mode in m.network.ports[q]['capacity']]
            if ports:
                q=max(ports,key=lambda q:m.network.ports[q]['capacity'][mode]);port=m.network.ports[q];port['capacity'][mode]=round(port['capacity'][mode]*(1+gain*2));port['monthly_tonnes']=round(port['monthly_tonnes']*(1+gain*.5));o['site']=port['name'];o['capacity_added']=gain*2
        elif m.config.get('military_industrial_stage',0)>=6 and k in ('yard_expansion','heavy_slip','repair_yard') and m.procurement.yards[r]:
            tier,city,q=max(m.procurement.yards[r]);plant=next(x for x in m.economy['industries'] if x['id']==q);o['site']=city
            if k=='repair_yard':d['repair_capacity']+=gain;o['capacity_added']=gain
            elif k=='heavy_slip' and on(m,'yards'):
                # Deepen the best yard that is not yet heavy; otherwise lay a further slip beside a heavy yard.
                lesser=[y for y in m.procurement.yards[r] if 3<=y[0]<5]
                if lesser:
                    tier,city,q=max(lesser);plant=next(x for x in m.economy['industries'] if x['id']==q)
                    m.procurement.yards[r].remove((tier,city,q));plant['capacity_tier']=tier+1;plant['capacity_index']+=2
                    m.procurement.yards[r].append((tier+1,city,q));o['capacity_added']=1
                else:
                    new={**plant,'id':'SLIP-'+o['id'],'capacity_tier':5,'capacity_index':5};m.economy['industries'].append(new);m.procurement.yards[r].append((5,city,new['id']));o['capacity_added']=1
                o['site']=city;m.procurement.yards[r].sort(reverse=True)
            elif k=='heavy_slip':
                # Separate costed construction; only a tier-5 installation qualifies.
                plant['capacity_tier']=min(5,tier+1);m.procurement.yards[r].remove((tier,city,q));m.procurement.yards[r].append((plant['capacity_tier'],city,q));o['capacity_added']=plant['capacity_tier']-tier
            else:
                new={**plant,'id':'YARD-'+o['id'],'capacity_tier':min(3,tier),'capacity_index':max(1,plant['capacity_index']*(.20 if on(m,'yards') else .35))};m.economy['industries'].append(new);m.procurement.yards[r].append((new['capacity_tier'],city,new['id']));o['capacity_added']=new['capacity_index']
        elif m.config.get('military_industrial_stage',0)>=5 and k=='extraction':
            d['extraction_factor']*=1+gain; o['capacity_added']=gain
        elif m.config.get('military_industrial_stage',0)>=3 and k=='farm':
            hectares=min(max(0,d['potential_hectares']-d['cultivated_hectares']),d['cultivated_hectares']*gain);d['cultivated_hectares']+=hectares;d['farm']=d['cultivated_hectares']/max(1,self.initial_health[r]['cultivated_hectares']);o['capacity_added']=hectares
        elif k=='power' and m.config.get('warfighting_reform_stage',0)>=2:
            # Installed capacity is costed and independent of the bounded development score.
            added=real_spent*.00008;d['installed_power_mwh']=d.get('installed_power_mwh',0)+added;d['power']=min(1,d['power']+gain*(1-d['power']));o['capacity_added']=added; o['capacity_unit']='MWh/month'
        elif k=='irrigation':d['irrigation']*=1+gain*.4;o['capacity_added']=gain*.4
        elif k=='rail' and m.config.get('military_industrial_stage',0)>=6:d['rail_gain']+=gain;d['rail']=min(1,d['rail']+gain*(1-d['rail']));o['capacity_added']=gain
        elif k=='yard' and m.procurement.yards[r]:
            _,city,q=max(m.procurement.yards[r]);m.procurement.yard_productivity[q]=m.procurement.yard_productivity.get(q,1)+gain;o['site']=city;o['capacity_added']=gain
        else:
            if k in ('farm','service_cap'):d[k]*=1+gain
            elif k in d:d[k]=min(1,d[k]+gain*(1-d[k])+.004)
            o['capacity_added']=gain
        self.completed[r].append(dict(o))

    def finish(self,month,n,summaries):
        from warfighting_reform import line_use
        m=self.m; mig=Counter(); living={}
        for r,d in self.data.items():
            p=m.profiles[r]; g={c:month.goods[r,c] for c in m.commodities}; food=['wheat','rice','fish','livestock','food']; need=sum(g[c]['needs'][0] for c in food); short=sum(max(0,g[c]['needs'][0]-g[c]['use'][0]-g[c]['substituted'][0]) for c in food)/max(1,need); fuel=sum(g[c]['final_shortage'] for c in ('coal','oil','refined','gas'))/max(1,sum(sum(g[c]['needs']) for c in ('coal','oil','refined','gas'))); living[r]=d['health']*.35+d['education']*.25+min(.60,summaries[r]['household_income']*12/max(1,d['population'])/120)-short
            birth=max(.012,.036-.016*d['education']-.006*d['urban']); death=max(.005,.025-.017*d['health']-.006*d['sanitation']+short*.06); births=round(d['population']*birth/12); deaths=round(d['population']*death/12); d['population']+=births-deaths;d['births']+=births;d['deaths']+=deaths
            d['urban']=min(.83,d['urban']+max(0,.0011*(d['education']+d['power'])*d['housing'])*(max(.3,min(2,m.wage[r]**3)) if market_response.on(m,'wages') else 1)); d['productivity']*=1+max(-.002,(.003+.011*d['education']+.009*d['research']+.006*d['power']-.014*short-.008*fuel)/12)
            # Farm and industrial productivity improve with physical investment, bounded by workforce/material availability.
            if m.config.get('recovery_stage',0)>=4:
                # Existing knowledge diffusion and actual fertilizer consumption increase attainable yields; no guaranteed GDP growth.
                fertilizer=g['fertilizer'];access=min(1,sum(fertilizer['use'])/max(1,sum(fertilizer['needs'])))
                annual_yield=(.003+.010*d['education']+.009*d['research'])*(.35+.65*access)
                if m.config.get('military_industrial_stage',0)>=3:
                    machine=g['farm_equipment' if 'farm_equipment' in g else 'machinery'];fuel=g['refined'];cover=lambda x:min(1,sum(x['use'])/max(1,sum(x['needs'])));annual_yield=min(.015,(.005+.010*d['education']+.007*d['research'])*(.40+.35*access+.15*cover(machine)+.10*cover(fuel)))
                d['agronomy']*=1+annual_yield/12
                d['agronomy']=min(1.30,d['agronomy'])
            if m.config.get('recovery_stage',0)>=5:
                # Deflate actual household wages and rents with a fixed-quantity domestic household basket.
                nominal=sum(g[c]['needs'][0]*m.prices[r,c] for c in m.commodities);real=sum(g[c]['needs'][0]*m.anchor[c] for c in m.commodities)
                real_income=summaries[r].get('household_disposable_income',summaries[r]['household_income'])*12/max(1,d['population'])/max(.25,nominal/max(1,real))
                old=self.last_real_income.get(r,(max(1,real_income),real_income));smoothed=.8*old[1]+.2*real_income;self.last_real_income[r]=(old[0],smoothed)
                d['real_household_income_per_capita']=real_income
                d['living_standard']=max(0,min(1,.35*min(1,real_income/120)+.25*(1-short)+.15*(d['health']+d['sanitation'])/2+.10*d['education']+.10*d['housing']+.05*(1-min(1,sum(g[c]['final_shortage'] for c in ('textiles','clothing','consumer','furniture') if c in g)/max(1,sum(sum(g[c]['needs']) for c in ('textiles','clothing','consumer','furniture') if c in g))))))
                living[r]=d['living_standard']
            for key,rows in self.base_raw.items():
                if key[0]==r:
                    factor=(d['farm'] if key[1] in ('wheat','rice','fish','livestock','fruit','cotton','sugar','tea','coffee','rubber') else 1+.25*(d['productivity']-1));
                    if m.config.get('stabilization_stage',0)>=4 and key[1] in ('wheat','rice','fish','livestock','fruit','cotton','sugar','tea','coffee','rubber','wool','olives'):
                        # Underlying knowledge changes yield, bounded when food/inputs are scarce.
                        factor*=1+min(.15,max(0,d['productivity']-1)*(.35+.45*m.prior_farm_access[r]))
                        if m.config.get('recovery_stage',0)>=4:factor*=d['agronomy']
                        if m.config.get('military_industrial_stage',0)>=3 and key[1] not in ('fish','livestock'):factor*=d['irrigation']
                    elif m.config.get('military_industrial_stage',0)>=5 and key[1] in ('oil','gas','coal','iron','copper','tin','nickel','bauxite','sulfur','phosphates','salt','uranium','gold','silver','gems','diamonds','colored_gems','jade','amber','marble','tungsten'):factor*=d['extraction_factor']
                    if real_uses.active(m):factor*=real_uses.output_effect(m,r,key[1])
                    m.raw[key]=[(q*factor,lat) for q,lat in rows]
            goods_va=sum((month.production[r,c]-month.intermediate[r,c])*m.anchor[c] for c in m.commodities)
            if not hasattr(self,'opening_goods_va'):self.opening_goods_va={}
            if r not in self.opening_goods_va:self.opening_goods_va[r]=max(1,goods_va)
            self.last_output[r]=goods_va/self.opening_goods_va[r]
            summaries[r]['real_gdp']=round(goods_va+p['services_value_month'],2)
            d['private_debt']=self.loans[r]+self.working_loans[r];d['public_debt']=self.public_loans[r]
            summaries[r]['development']=dict(d);summaries[r]['service_sectors']=p['service_sectors'];summaries[r]['bank']={'cash':m.cash[r,'bank'],'deposits':self.deposits[r],'loans':self.loans[r]+self.working_loans[r],'working_loans':self.working_loans[r],'clearing_claims':m.campaign.bank_clearing_claims[r],'foreign_project_debt':d['foreign_debt']}; summaries[r]['growth_projects']=[dict(o) for o in self.projects[r] if o['remaining']>0 or o.get('completion_month',0)==n]
            gaps={c:g[c]['shortage']/max(1,g[c]['input_need']+sum(g[c]['needs'])) for c in g}; ports={q:m.port_commitments[n,q,'total']/max(1,m.network.ports[q]['monthly_tonnes']) for q in m.network.port_ids[r]}; self.last[r]={'gaps':gaps,'exports':{c:g[c].get('departed',month.exports[r,c]) for c in g},'ports':ports,'food_gap':short,'use':line_use(m,month,r)};
            if n%12==0:self.history[r].append(dict(d))
        # Bilateral net migration is conserved globally; relative prosperity and geographic neighbors determine flows.
        for r,d in self.data.items():
            partners=[q for q in m.network.neighbors.get(r,[]) if q in living and living[q]>living[r]+.09 and m.diplomacy.stance(r,q,n)!='war']
            if partners:
                q=max(partners,key=lambda x:living[x]); flow=round(min(d['population']*.00010,d['population']*(living[q]-living[r])*.00016));mig[r]-=flow;mig[q]+=flow
        for r,v in mig.items():self.data[r]['population']+=v;self.data[r]['migration']+=v;summaries[r]['development']=dict(self.data[r])
    def trade_services(self,month,n):
        m=self.m
        # Trade actual bounded service capacity in named sectors; no free reserve redistribution.
        sectors=('banking','clearing','insurance','professional','freight','port_services','telecom','hospitality')
        for sector in sectors:
            remaining={r:p['service_sectors'][sector]*.15 for r,p in m.profiles.items()}
            for buyer,p in m.profiles.items():
                room=max(0,m.cash[buyer,'fx']-month.economic[buyer]['essential_budget']-.45*p['opening_fx']); budget=min(room*.008,p['service_sectors'][sector]*.025)
                if budget<1:continue
                eligible=[r for r in m.realms if r!=buyer and remaining[r]>1 and m.diplomacy.stance(buyer,r,n)!='war' and not levers.shut(m,buyer,r)]
                if not eligible:continue
                seller=max(eligible,key=lambda r:(m.profiles[r]['development']+.045*m.diplomacy.score(buyer,r,n)+(.18 if sector in SPECIALTIES.get(r,'').split() else 0),r)); paid=m.transfer(month,'service_'+sector,(buyer,'fx'),(seller,'fx'),min(budget,remaining[seller]));remaining[seller]-=paid

