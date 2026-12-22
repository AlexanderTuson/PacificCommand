"""Independent short controlled stress screens; run only after the peaceful ten-year campaign."""
import json,gzip,copy,sys
from pathlib import Path
from collections import Counter,defaultdict
from atlas_resource_terrain import sample_terrain
from build_trade_atlas import BASE,read_json
from trade_economy import Market
from trade_network import FreightNetwork
P=Path(__file__).resolve().parent
def summarize(months,names):
 stats=defaultdict(Counter)
 for m in months:
  for r,v in m['realms'].items():
   stats[r]['real_gdp']+=v['real_gdp'];stats[r]['end_debt']=v['debt'];stats[r]['end_fx']=v['foreign_reserves']
   for c in ['wheat','rice','fish','livestock','food']:
    g=m['goods'][r][c];stats[r]['food_need']+=g['needs'][0];stats[r]['food_short']+=max(0,g['needs'][0]-g['use'][0]-g['substituted'][0])
  for c in ('oil','refined','steel','machinery','wheat','rice'):
   for r,goods in m['goods'].items():stats[r][c+'_import']+=goods[c]['arrived']
 world=Counter()
 for r,x in stats.items():world.update(x)
 return {'months':len(months),'world':dict(world),'realms':{names[r]:dict(x) for r,x in stats.items()}}
def main():
 final=P/'Stabilization Campaign'
 assert len(read_json(final/'Campaign Summary.json')['years'])==10,'Complete main campaign before stress screens'
 proj=read_json(P/'Stabilization Resources.atlas.json');conf=read_json(P/'Stabilization Scenario.json');terrain=sample_terrain(BASE,proj)
 with gzip.open(final/'1942'/'Market ledger.json.gz','rt',encoding='utf8') as f:baseline=json.load(f)
 names=read_json(final/'Campaign Summary.json')['realms']
 result={'baseline':summarize(baseline['months'][:6],names)}
 for path in sorted((P/'Stress Scenarios').glob('*.json')):
  if path.name.endswith('.atlas.json'):continue
  src=path.with_suffix('.atlas.json') if path.stem=='Indravati Harvest' else P/'Stabilization Resources.atlas.json'
  p=read_json(src);cfg=read_json(path);w=p['frames'][0]['world'];network=FreightNetwork(w,terrain,p['km'],cfg);market=Market(w,network,cfg)
  print('START stress',path.stem,flush=True);run=market.run(stop_after=6);result[path.stem]=summarize(run['months'],names)
  (P/'Stress Results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
  Market.options.cache_clear();Market._port_pairs.cache_clear();Market._arrival_period.cache_clear();Market._month_length.cache_clear();Market._fleet_months.cache_clear()
  for f in (network.sea,network.feeder,network.overland,network._ground_cached,network._sea_graph,network._sea_search,network._land_graph,network._land_search):f.cache_clear()
  del market,network,run
  print('FINISHED stress',path.stem,flush=True)
if __name__=='__main__':main()
