"""Independent welfare, debt service, productive output and stock audit for recovery."""
from pathlib import Path
from collections import Counter,defaultdict
import json,gzip,math,csv
P=Path(__file__).resolve().parent
FOOD=('wheat','rice','fish','livestock','food')
def assess(folder):
 summary=json.loads((folder/'Campaign Summary.json').read_text(encoding='utf8'));names=summary['realms'];rows=[];national=[]
 for y in summary['years']:
  with gzip.open(folder/str(y['year'])/'Market ledger.json.gz','rt',encoding='utf8') as f:l=json.load(f)
  realms=defaultdict(Counter);curtailed=Counter();limits=Counter();completion=Counter();missing=Counter()
  for m in l['months']:
   for r,v in m['realms'].items():
    d=v['development'];x=realms[r];x['income_real_pc']+=d.get('real_household_income_per_capita',0)/12;x['living']+=d.get('living_standard',0)/12;x['income_weighted']+=d.get('real_household_income_per_capita',0)*d['population']/12;x['population_average']+=d['population']/12;x['gdp']+=v['real_gdp'];x['debt']=v['debt']+d.get('foreign_debt',0);x['domestic_debt']=d.get('public_debt',0)+d.get('private_debt',0);x['fx']=v['foreign_reserves'];x['population']=d['population'];le=v['ledger'];x['debt_service']+=sum(le.get(k,0) for k in ('credit_interest_paid','credit_repayment_paid','development_interest_paid','development_principal_paid'));x['foreign_earnings']+=sum(le.get(k,0) for k in ('cargo_received','foreign_handling_received','international_services_received'))+le.get('freight_received',0)*.65+sum(w for k,w in le.items() if k.startswith('service_') and k.endswith('_received'));x['gross_food_gap']+=sum(max(0,m['goods'][r][c]['needs'][0]-m['goods'][r][c]['use'][0]-m['goods'][r][c]['substituted'][0]) for c in FOOD);x['food_need']+=sum(m['goods'][r][c]['needs'][0] for c in FOOD)
    for c,g in m['goods'][r].items():
     curtailed[c]+=g.get('curtailed',0);reserved=g.get('project_reserved',0);assert 0<=reserved<=g['close']+.0002
     missing.update({k:v for k,v in g['unfilled'].items()})
   for v in m['industries'].values():limits.update(v[1])
  for r,v in y['realms'].items():
   completion.update(o['kind'] for o in v['growth_projects']); x=realms[r];x['credit_utilization']=v['debt']/max(1,v['credit_limit']);x['debt_gdp']=x['debt']/max(1,x['gdp']);x['debt_service_earnings']=x['debt_service']/max(1,x['foreign_earnings']);x['food_gap']=x['gross_food_gap']/max(1,x['food_need']);national.append({'year':y['year'],'realm':names[r],**x})
  total=Counter()
  for x in realms.values():total.update(x)
  rows.append({'year':y['year'],'food_gap':total['gross_food_gap']/total['food_need'],'real_household_income_pc':total['income_weighted']/max(1,total['population_average']),'living_index':sum(x['living']*x['population_average'] for x in realms.values())/max(1,total['population_average']),'external_debt':total['debt'],'debt_gdp':total['debt']/total['gdp'],'debt_service_earnings':total['debt_service']/max(1,total['foreign_earnings']),'domestic_debt':total['domestic_debt'],'countries_debt_service_above_25pct':sum(x['debt_service_earnings']>.25 for x in realms.values()),'countries_credit_above_90pct':sum(x['credit_utilization']>.9 for x in realms.values()),'countries_food_gap_above_3pct':sum(x['food_gap']>.03 for x in realms.values()),'projects':dict(completion),'curtailed':dict(curtailed),'industry_limits':dict(limits)})
 (folder/'Health Audit.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf8')
 with (folder/'Annual Realm Health.csv').open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(national[0]));w.writeheader();w.writerows(national)
 return rows
if __name__=='__main__':
 import sys
 folder=P/(sys.argv[1] if len(sys.argv)>1 else 'Recovery Campaign');rows=assess(folder)
 for r in rows:print(r['year'],round(r['real_household_income_pc'],2),round(r['living_index'],3),round(r['debt_gdp']*100,2),r['countries_credit_above_90pct'],r['projects'])
