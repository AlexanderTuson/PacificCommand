"""Controlled cumulative recovery runs, original geography retained."""
import copy,gzip,json,sys
from pathlib import Path
from collections import defaultdict
from atlas_resource_terrain import sample_terrain
from build_trade_atlas import BASE,read_json
from build_campaign_atlas import CampaignRecorder,render_years
from trade_economy import Market
from trade_network import FreightNetwork,rounded
from run_stabilization import audit
P=Path(__file__).resolve().parent; PRIOR=P.parent/'Pacific Command Stabilization'
SRC=P/'Stabilization Resources.atlas.json'; BASECONF=P/'Stabilization Scenario.json'
def config(stage,years):
 c=read_json(BASECONF); end=years*12;c.update(recovery_stage=stage,campaign_years=years,name=f'Recovery stage {stage} ({years} years)')
 for k in ('relations','policies','disruptions','zones','economic_policies'):
  c[k]=[{**x,**({'last_month':min(end,x['last_month'])} if 'last_month' in x else {})} for x in c.get(k,[]) if x.get('first_month',1)<=end]
 for k in ('investment_programs','procurement_programs','development_orders'):
  if k in c:c[k]=[x for x in c[k] if x.get('first_month',1)<=end]
 return c
def network_setup():
 p=read_json(SRC);w=p['frames'][0]['world'];c=config(1,10); net=FreightNetwork(w,sample_terrain(BASE,p),p['km'],c);net.opening_ports=copy.deepcopy(net.ports);net.opening_port_ids=copy.deepcopy(net.port_ids)
 seed={}
 for folder in (PRIOR/'Stabilization Campaign',PRIOR/'Stage 6 Test',P/'Recovery Campaign',P/'Recovery Stage 8 Test',P/'Recovery Stage 10 Test',P/'Recovery Banking Campaign'):
  for path in sorted(folder.glob('*/Market ledger.json.gz')):
   with gzip.open(path,'rt',encoding='utf8') as f:old=json.load(f)
   ports={x['id']:x for x in old['ports']}
   for q in old['routes']:
    a,b,mode=q.get('from_port'),q.get('to_port'),q.get('mode')
    if a in net.ports and b in net.ports and a in ports and b in ports and q['id']==f'{a}/{b}/{mode}' and ports[a]['point']==list(rounded(net.ports[a]['point'])) and ports[b]['point']==list(rounded(net.ports[b]['point'])):seed[a,b,mode]=q
   del old
 original=net.sea
 def sea(a,b,mode,closed=()):return seed[a,b,mode] if not closed and (a,b,mode) in seed else original(a,b,mode,closed)
 net.sea=sea;print('Reusing',len(seed),'terrain-validated routes',flush=True);return net
def run(stage,years,folder,network,conf=None,src=SRC):
 p=read_json(src);w=p['frames'][0]['world'];c=conf or config(stage,years);network.world=w;network.config=c;network.routes={};network.origins=defaultdict(list);network.destinations=defaultdict(list);network.cities=defaultdict(list);network._build_endpoints();network.ports=copy.deepcopy(network.opening_ports);network.port_ids=copy.deepcopy(network.opening_port_ids);network.feeder.cache_clear();network.overland.cache_clear();Market.options.cache_clear();Market._port_pairs.cache_clear()
 print('START',folder.name,flush=True);Market(w,network,c).run(CampaignRecorder(folder,w))
 for f in (Market.options,Market._port_pairs,Market._arrival_period,Market._month_length,Market._fleet_months):f.cache_clear()
 return audit(folder)
def main():
 mode=sys.argv[1] if len(sys.argv)>1 else 'all';stages={'finance':[(1,3)],'tune':[(8,3)],'tuned-final':[(8,10)],'settlement-test':[(9,3)],'settlement-final':[(9,10)],'bank-test':[(10,3)],'bank-final':[(10,10)]}.get(mode,[(2,3),(3,3),(4,3),(5,3),(6,3),(7,10)])
 results_path=P/'Recovery Results.json';results=read_json(results_path) if results_path.exists() else {'previous':read_json(PRIOR/'Stage Results.json')['final']}
 net=network_setup()
 for stage,years in stages:
  key='final' if stage==7 else 'tuned_final' if stage==8 and years==10 else 'settlement_final' if stage==9 and years==10 else 'bank_final' if stage==10 and years==10 else f'stage_{stage}';folder=P/('Recovery Campaign' if stage==7 else 'Recovery Tuned Campaign' if stage==8 and years==10 else 'Recovery Settlement Campaign' if stage==9 and years==10 else 'Recovery Banking Campaign' if stage==10 and years==10 else f'Recovery Stage {stage} Test')
  if len(results.get(key,[]))==years:continue
  c=config(stage,years);(P/f'Recovery Stage {stage} {years}yr Scenario.json').write_text(json.dumps(c,ensure_ascii=False,indent=2),encoding='utf8');results[key]=run(stage,years,folder,net,c);results_path.write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf8')
 if mode in ('all','tuned-final','settlement-final','bank-final') and ('final' in results or 'tuned_final' in results):
  import development_report as rep
  rep.OUT=P/('Recovery Banking Campaign' if mode=='bank-final' else 'Recovery Settlement Campaign' if mode=='settlement-final' else 'Recovery Tuned Campaign' if mode=='tuned-final' else 'Recovery Campaign');rep.SUM=rep.OUT/'Campaign Summary.json';rep.main();render_years(SRC,rep.OUT)
if __name__=='__main__':main()
