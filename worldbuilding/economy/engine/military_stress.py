"""Independent monthly stage checks and six-month shock screens; no changes to canon."""
import json,copy,gzip
from pathlib import Path
from collections import defaultdict
from run_military_industrial import source,scenario,P
from run_recovery import network_setup
from run_stress_tests import summarize
from build_trade_atlas import read_json
from trade_economy import Market
def test(net,p,c,months):
 w=p['frames'][0]['world'];net.world=w;net.config=c;net.routes={};net.origins=defaultdict(list);net.destinations=defaultdict(list);net.cities=defaultdict(list);net._build_endpoints();net.ports=copy.deepcopy(net.opening_ports);net.port_ids=copy.deepcopy(net.opening_port_ids);net.feeder.cache_clear();net.overland.cache_clear();Market.options.cache_clear();Market._port_pairs.cache_clear()
 r=Market(w,net,c).run(stop_after=months)
 result=summarize(r['months'],{x['id']:x['name'] for x in w['economy']['nations']})
 for f in (Market.options,Market._port_pairs,Market._arrival_period,Market._month_length,Market._fleet_months):f.cache_clear()
 return result
def main():
 net=network_setup();results={};out=P.parent/'outputs'/'Military Industrial Stress Results.json';p=read_json(source(8))
 # Same opening revised geography and policies; independent restarts for each switch.
 for stage in (1,2,3,4,5,6,7,8):
  c=scenario(stage,1);c['military_industrial_revision']=2 if stage>=2 else 0
  print('Stage screen',stage,flush=True);results['stage_'+str(stage)]=test(net,read_json(source(stage)),c,2);out.write_text(json.dumps(results,indent=2),encoding='utf8')
 c=scenario(8,1);c['military_industrial_revision']=2
 for name in ('baseline','Indravati Harvest','Mazheran Petroleum','Sarn Passage','Maravia Credit'):
  print('Stress',name,flush=True);cc=copy.deepcopy(c);pp=copy.deepcopy(p)
  if name!='baseline':
   shock=read_json(P/'Stress Scenarios'/f'{name}.json')
   for k in ('relations','policies','disruptions','economic_policies','zones'):cc[k]=shock.get(k,[])
   if name=='Indravati Harvest':
    for site in pp['frames'][0]['world']['economy']['sites']:
     if site['realm_id']=='07B':
      for commodity in ('wheat','rice'):
       if commodity in site['products_tonnes_year']:site['products_tonnes_year'][commodity]*=.65
  results[name]=test(net,pp,cc,6);out.write_text(json.dumps(results,indent=2),encoding='utf8')
if __name__=='__main__':main()
