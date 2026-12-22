import gzip,json,time,copy,sys,math
from pathlib import Path
from collections import Counter,defaultdict
from atlas_resource_terrain import sample_terrain
from build_trade_atlas import BASE,read_json
from build_campaign_atlas import CampaignRecorder,render_years
from trade_economy import Market,BANK
from trade_network import FreightNetwork
P=Path(__file__).resolve().parent
OLD=P.parent/'Pacific Command Development'/'Development Campaign'
BASE_CATALOG=json.loads((P/'Development Resources.atlas.json').read_text(encoding='utf8'))['frames'][0]['world']['economy']['catalog']
def audit(folder, full=True):
 c=read_json(folder/'Campaign Summary.json'); prev=None; initial={}; years=[]
 for entry in c['years']:
  year=entry['year']
  with gzip.open(folder/str(year)/'Market ledger.json.gz','rt',encoding='utf8') as f:l=json.load(f)
  totals=Counter();out=Counter(); reasons=Counter(); realm_food=defaultdict(Counter)
  for m in l['months']:
   for r,gg in m['goods'].items():
    for k,g in gg.items():
     value=BASE_CATALOG[k]['reference_value_per_tonne']
     totals['goods_va']+=(g['produced']-g['input'])*value;out[k]+=g['produced']
     calc=g['open']+g['produced']+g['arrived']+g.get('arsenal_release',0)-sum(g['use'])-g['substitute_out']-g['input']-g.get('procurement_used',0)-g.get('investment_used',0)-g['departed']-g['storage_loss']
     assert g['close']>=-.0001 and math.isclose(calc,g['close'],abs_tol=.0002,rel_tol=1e-8),(folder,year,r,k,calc,g['close'])
     if prev:assert math.isclose(g['open'],prev['goods'][r][k]['close'],abs_tol=.0001,rel_tol=1e-8)
     for why,v in g['unfilled'].items():reasons[why]+=v*value
     if k in ('wheat','rice','fish','livestock','food'):
      realm_food[r]['need']+=g['needs'][0];realm_food[r]['short']+=max(0,g['needs'][0]-g['use'][0]-g['substituted'][0]);totals['food_import']+=g['arrived']
    a=m['realms'][r];d=a['development'];assert d['population']>0 and min(a['cash'].values())>=-.01 and a['debt']>=-.01
    if r not in initial:initial[r]=d['population']-d['births']+d['deaths']-d['migration']
    assert d['population']==initial[r]+d['births']-d['deaths']+d['migration']
    totals['services']+=a['services_value'];totals['gdp']+=a['real_gdp']
   assert sum(a['development']['migration'] for a in m['realms'].values())==0
   claims=sum(a.get('clearing_deposit',0) for a in m['realms'].values());assert claims<=m['bank_reserves']+sum(a['debt'] for a in m['realms'].values())+1
   prev=m
  fx=sorted([v['foreign_reserves'] for v in m['realms'].values()],reverse=True)
  assets=sorted([v['foreign_reserves']+v.get('clearing_deposit',0) for v in m['realms'].values()],reverse=True)
  rows=entry['realms'];y={'year':year,'real_gdp':totals['gdp'],'common_price_gdp':totals['goods_va']+totals['services'],'goods_va':totals['goods_va'],'services':totals['services'],'population':sum(v['population'] for v in rows.values()),'food_gap':sum(v['short'] for v in realm_food.values())/sum(v['need'] for v in realm_food.values()),'food_import':totals['food_import'],'worst_food':sorted([(c['realms'][r],v['short']/max(1,v['need'])) for r,v in realm_food.items()],key=lambda z:-z[1])[:5],'loans':sum(v['debt'] for v in rows.values()),'credit_stressed':sum(v['debt']>=.95*v['credit_limit'] for v in rows.values()),'fx_top5':sum(fx[:5])/max(1,sum(fx)),'fx_asset_top5':sum(assets[:5])/max(1,sum(assets)),'clearing_deposits':claims,'departures':entry['departures'],'projects':sum(len(v['growth_projects']) for v in rows.values()),'projects_by_kind':dict(Counter(o['kind'] for v in rows.values() for o in v['growth_projects'])),'investment':sum(v['development']['investment'] for v in rows.values()),'unfilled_reasons':dict(reasons),'output':dict(out)}
  years.append(y)
  print(folder.name,year,'common-price GDP',round(y['common_price_gdp']/1e9,3),'food',round(y['food_gap']*100,2),'credit stressed',y['credit_stressed'],'FX top5',round(y['fx_top5']*100,1),'projects',y['projects'],flush=True)
 (folder/'Audit.json').write_text(json.dumps({'months':12*len(years),'checks':'All commodity stock identities, month/year continuity, nonnegative cash/debt, population identities, migration conservation and clearing deposit coverage; engine also verified money and freight capacities.','years':years},indent=2,ensure_ascii=False),encoding='utf8')
 return years
def one(src,cfg,folder,network):
 project=read_json(src);conf=read_json(cfg);world=project['frames'][0]['world']
 # Geometric network is unchanged; restore all opening endpoints/ports before each independent run.
 network.world=world;network.config=conf;network.routes={}
 network.origins=defaultdict(list);network.destinations=defaultdict(list);network.cities=defaultdict(list);network._build_endpoints()
 network.ports=copy.deepcopy(network.opening_ports);network.port_ids=copy.deepcopy(network.opening_port_ids)
 network.feeder.cache_clear();network.overland.cache_clear();Market.options.cache_clear();Market._port_pairs.cache_clear()
 market=Market(world,network,conf);print('START',folder.name,flush=True);market.run(CampaignRecorder(folder,world))
 # Purge cached market instance references and keep physical geometry cache for next controlled test.
 Market.options.cache_clear();Market._port_pairs.cache_clear();Market._arrival_period.cache_clear();Market._month_length.cache_clear();Market._fleet_months.cache_clear()
 return audit(folder)
def finish():
 import development_report as rep
 rep.OUT=P/'Stabilization Campaign';rep.SUM=rep.OUT/'Campaign Summary.json';rep.main()
 render_years(P/'Stabilization Resources.atlas.json',P/'Stabilization Campaign')
 print('Final report and ten yearly maps rendered',flush=True)
def main():
 # Stage 1 must finish first; do not overlap scenario changes or compare partial data as a full test.
 for _ in range(450):
  try:
   if len(read_json(P/'Stage 1 Test'/'Campaign Summary.json')['years'])==3:break
  except (OSError,ValueError):pass
  time.sleep(2)
 else:raise RuntimeError('Stage 1 did not finish within 900 seconds')
 saved=read_json(P/'Stage Results.json') if (P/'Stage Results.json').exists() else {}
 results={'previous':audit(OLD) if (OLD/'Campaign Summary.json').is_file() else saved['previous'],'stage_1':audit(P/'Stage 1 Test')}
 results.update({k:v for k,v in saved.items() if k.startswith('stage_') or k=='final'})
 project=read_json(P/'Stage 2 Resources.atlas.json');config=read_json(P/'Stage 2 Scenario.json');terrain=sample_terrain(BASE,project);world=project['frames'][0]['world']
 network=FreightNetwork(world,terrain,project['km'],config)
 network.opening_ports=copy.deepcopy(network.ports);network.opening_port_ids=copy.deepcopy(network.port_ids)
 # Reuse only previously terrain-validated normal sea routes with unchanged port coordinates and route endpoints.
 seed={}
 for folder in (OLD,P/'Stage 1 Test'):
  for file in sorted(folder.glob('*/Market ledger.json.gz')):
   with gzip.open(file,'rt',encoding='utf8') as f: old=json.load(f)
   ports={p['id']:p for p in old['ports']}
   for route in old['routes']:
    a,b,mode=route.get('from_port'),route.get('to_port'),route.get('mode')
    if a in network.ports and b in network.ports and route['id']==f'{a}/{b}/{mode}' and a in ports and b in ports and ports[a]['point']==network.ports[a]['point'] and ports[b]['point']==network.ports[b]['point']:seed[a,b,mode]=route
   del old
 original=network.sea
 def sea(a,b,mode,closed=()):
  return seed[a,b,mode] if not closed and (a,b,mode) in seed else original(a,b,mode,closed)
 network.sea=sea
 print('Seeded',len(seed),'previous terrain-checked routes',flush=True)
 for stage in range(2,7):
  if f'stage_{stage}' in results and len(results[f'stage_{stage}'])==1:
   print('Resume: completed stage',stage,flush=True);continue
  results[f'stage_{stage}']=one(P/f'Stage {stage} Resources.atlas.json',P/f'Stage {stage} Scenario.json',P/f'Stage {stage} Test',network)
  (P/'Stage Results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf8')
  # Final test compares each stage on same first-year horizon while stage 1 is extended to 36 months.
 if len(results.get('final',[]))!=10:
  results['final']=one(P/'Stabilization Resources.atlas.json',P/'Stabilization Scenario.json',P/'Stabilization Campaign',network)
 (P/'Stage Results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf8')
 finish()
if __name__=='__main__':main()
