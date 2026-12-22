"""Strategic acceptance report, driven by completed ledgers, not scenario targets."""
import json,gzip,csv,sys
from pathlib import Path
from collections import Counter
from run_stabilization import BASE_CATALOG
P=Path(__file__).resolve().parent
FOLDER=P/(sys.argv[1] if len(sys.argv)>1 else 'Military Industrial Campaign')
BASE=P/'Recovery Banking Campaign'
STRATEGIC=('wheat','rice','fertilizer','phosphates','gas','steel','fabricated_steel','refined_copper','machinery','machine_tools','marine_engines','military','refined','oil')
def read(p):return json.loads(p.read_text(encoding='utf8'))
def collect(folder):
 s=read(folder/'Campaign Summary.json'); series=[]
 for y in s['years']:
  with gzip.open(folder/str(y['year'])/'Market ledger.json.gz','rt',encoding='utf8') as f:l=json.load(f)
  q=Counter();o=Counter();projects=Counter();loans=0;bad_assets=0;min_assets=float('inf')
  for m in l['months']:
   for r,g in m['goods'].items():
    for c,x in g.items():
     o[c]+=x['produced'];q['goods_va']+=(x['produced']-x['input'])*BASE_CATALOG[c]['reference_value_per_tonne']
     if c in ('wheat','rice','fish','livestock','food'):
      q['food_need']+=x['needs'][0];q['food_short']+=max(0,x['needs'][0]-x['use'][0]-x['substituted'][0]);q['food_output']+=x['produced']
     if c in ('coal','oil','refined','gas'):
      q['energy_need']+=sum(x['needs']);q['energy_short']+=x['final_shortage']
    a=m['realms'][r];q['services']+=a['services_value'];q['working_credit_issued']+=a['ledger'].get('domestic_working_credit_received',0)
    b=a['bank']; assets=b['cash']+b['loans']+b.get('clearing_claims',0)+a['development']['public_debt']-b['deposits'];min_assets=min(min_assets,assets);bad_assets+=assets<-.05
  for r,v in y['realms'].items():
   q['population']+=v['population'];q['debt']+=v['debt']+v['development'].get('foreign_debt',0);q['domestic_debt']+=v['development'].get('public_debt',0)+v['development'].get('private_debt',0);q['credit_stressed']+=v['debt']>=.95*v['credit_limit'];q['working_loans']+=v['bank'].get('working_loans',0)
   q['merchant_payload']+=sum(l['profiles'][r]['merchant_payload'].values()); q['research_pop']+=v['development']['research']*v['population']
   projects.update(x['kind'] for x in v['growth_projects'])
  for r,v in y['readiness'].items():
   q['public_revenue']+=v['public_revenue'];q['naval_budget']+=v['naval_budget_estimate'];q['heavy_slips']+=v['heavy_slips'];q['hulls_low']+=v['standard_hulls_year'][0];q['hulls_high']+=v['standard_hulls_year'][1];q['recruitment']+=v['annual_induction']
  q['gdp']=q['goods_va']+q['services'];q['food_gap']=q['food_short']/max(1,q['food_need']);q['energy_gap']=q['energy_short']/max(1,q['energy_need']);q['gdp_pc']=q['gdp']/q['population'];q['debt_gdp']=q['debt']/q['gdp'];q['research_index']=q['research_pop']/q['population'];q['bank_deficits']=bad_assets;q['min_bank_assets']=min_assets
  series.append(dict(year=y['year'],**q,output=dict(o),projects=dict(projects)))
 return series
def main():
 new=collect(FOLDER);old=collect(BASE);a,b=new[0],new[-1];prior=old[len(new)-1];years=b['year']-a['year'];cagr=lambda k:(b[k]/max(1,a[k]))**(1/max(1,years))-1
 full=len(new)==10; lines=['# Military-Industrial Development — simulation results','',f'{len(new)} completed annual campaigns (1942–{b["year"]}); {"full ten-year candidate" if full else "interim observations, not a completed ten-year verdict"}. Fictional CU and modeled capacity; no historical events or fleet-register changes are canon.','', '| Indicator | 1942 new | Latest new | Prior rules, same year |','|---|---:|---:|---:|']
 fmt=lambda n:f'{n:,.0f}'
 for k,label,format in [('gdp','Real GDP (B CU)',lambda x:f'{x/1e9:.3f}'),('goods_va','Physical goods value added (B CU)',lambda x:f'{x/1e9:.3f}'),('gdp_pc','Real GDP/person',lambda x:f'{x:.2f}'),('population','Population',fmt),('food_gap','Unfilled staple demand',lambda x:f'{x:.2%}'),('energy_gap','Unfilled fuel demand',lambda x:f'{x:.2%}'),('public_revenue','Nominal tax and customs revenue (B CU)',lambda x:f'{x/1e9:.3f}'),('naval_budget','Estimated naval budget (B CU)',lambda x:f'{x/1e9:.3f}'),('heavy_slips','Heavy slips',fmt),('hulls_low','Annual hull capacity, lower',fmt),('hulls_high','Annual hull capacity, upper',fmt),('recruitment','Annual induction estimate',fmt),('merchant_payload','Merchant payload (tonnes)',fmt),('debt_gdp','External debt / GDP',lambda x:f'{x:.2%}'),('credit_stressed','Realms at 95% credit limit',fmt),('working_loans','Outstanding domestic working loans (CU)',fmt)]:lines.append(f'| {label} | {format(a[k])} | {format(b[k])} | {format(prior[k])} |')
 lines+=['','## Annual growth and acceptance','',f'GDP CAGR {cagr("gdp"):.2%}; goods value-added CAGR {cagr("goods_va"):.2%}; population CAGR {cagr("population"):.2%}; gross food output CAGR {cagr("food_output"):.2%}. The annual figures compare year totals over {years} intervals.','', '| Year | GDP B CU | Goods VA B CU | Food gap | Credit stressed | Heavy slips | Hulls/year | Working credit issued CU |','|---|---:|---:|---:|---:|---:|---:|---:|']
 for y in new:lines.append(f'| {y["year"]} | {y["gdp"]/1e9:.3f} | {y["goods_va"]/1e9:.3f} | {y["food_gap"]:.2%} | {y["credit_stressed"]} | {y["heavy_slips"]} | {y["hulls_low"]}–{y["hulls_high"]} | {y["working_credit_issued"]:,.0f} |')
 lines+=['','## Strategic output (tonnes/year)','','| Resource | Opening | Latest | Prior rules latest |','|---|---:|---:|---:|']
 for c in STRATEGIC:lines.append(f'| {c} | {a["output"].get(c,0):,.0f} | {b["output"].get(c,0):,.0f} | {prior["output"].get(c,0):,.0f} |')
 projects=Counter();[projects.update(y['projects']) for y in new]
 lines+=['','Completed projects: '+', '.join(f'{k}: {v}' for k,v in projects.most_common())+'.',f'Domestic bank accounting: {sum(y["bank_deficits"] for y in new)} realm-months below asset coverage tolerance; minimum margin {min(y["min_bank_assets"] for y in new):,.2f} CU.','', 'Household income and quality of life remain in the underlying ledger as secondary diagnostics. Naval capacity and induction are economic game estimates, not actual hulls commissioned. Nominal tax receipts are not deflated.']
 out=P.parent/'outputs';out.mkdir(exist_ok=True)
 (out/'Military Industrial Results.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
 (out/'Military Industrial Annual Metrics.json').write_text(json.dumps(dict(new=new,prior=old),indent=2),encoding='utf8')
 print('\n'.join(lines[:26]),flush=True)
if __name__=='__main__':main()
