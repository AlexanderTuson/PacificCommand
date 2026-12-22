"""Military-industrial update: cumulative independent screens and final campaign."""
from pathlib import Path
from collections import Counter
from copy import deepcopy
import json, sys
from run_recovery import P,config,run,network_setup
from build_trade_atlas import read_json
from build_campaign_atlas import render_years
SOURCE=P.parent/'outputs'/'Pacific Command - 1942 Targeted Resources v2.atlas.json'
POLICIES={'01A':'commerce','01B':'agriculture','01C':'resources','02A':'heavy_industry','02B':'heavy_industry','02C':'naval','03A':'technology','03B':'agriculture','03C':'resources','04A':'resources','04B':'heavy_industry','04C':'commerce','05A':'commerce','05B':'resources','05C':'heavy_industry','06A':'naval','06C':'naval','07A':'continental','07B':'agriculture','07C':'agriculture','08A':'commerce','08B':'agriculture','08C':'naval','09A':'continental','09B':'heavy_industry','09C':'commerce','10A':'continental','10B':'commerce','10C':'agriculture','11A':'commerce','11B':'agriculture','11C':'resources','12A':'naval','12B':'resources','12C':'commerce','13A':'technology','13B':'resources','13C':'agriculture'}
def scenario(stage,years):
 c=config(10,years);c.update(name=f'Military-Industrial Development, stage {stage}',military_industrial_stage=stage,industrial_policy=POLICIES,food_policy={r:'self_sufficiency' if v=='agriculture' else 'strategic_reserve' if v in ('naval','continental') else 'market' for r,v in POLICIES.items()})
 return c
def source(stage):
 p=read_json(SOURCE); e=p['frames'][0]['world']['economy']
 if stage>=4:
  # Reconfigure only existing fertilizer plants. Alternative lines use the same total installed capacity.
  localgas={x['realm_id'] for x in e['sites'] if x.get('products_tonnes_year',{}).get('gas',0)>0}
  coal={x['realm_id'] for x in e['sites'] if x.get('products_tonnes_year',{}).get('coal',0)>0}
  extras=[]
  for row in e['industries']:
   if row['commodity']!='fertilizer':continue
   r=row['realm_id'];fraction=.35 if r in localgas else .20 if r in coal else .12
   cap=row['potential_output_tonnes_year'];actual=row['output_tonnes_year'];new=deepcopy(row);new['id']='ALT-'+row['id'];new['potential_output_tonnes_year']=cap*fraction;new['output_tonnes_year']=actual*fraction
   recipe=({'gas':.55,'chemicals':.18,'coal':.12} if r in localgas else {'coal':.70,'chemicals':.30} if r in coal else {'phosphates':.42,'chemicals':.40,'coal':.20})
   new['potential_inputs_tonnes_year']={k:v*cap*fraction for k,v in recipe.items()};new['inputs_tonnes_year']={k:v*actual*fraction for k,v in recipe.items()};new['fertilizer_method']='nitrogen-gas' if r in localgas else 'nitrogen-coal' if r in coal else 'mixed';extras.append(new)
   for key in ('potential_output_tonnes_year','output_tonnes_year'):row[key]*=1-fraction
   for key in ('inputs_tonnes_year','potential_inputs_tonnes_year'):row[key]={k:v*(1-fraction) for k,v in row[key].items()}
   row['fertilizer_method']='phosphate'
  e['industries']+=extras
 path=P/f'Military Industrial Stage {stage}.atlas.json';path.write_text(json.dumps(p,ensure_ascii=False,separators=(',',':')),encoding='utf8');return path
def main():
 mode=sys.argv[1] if len(sys.argv)>1 else 'final'; stages=[(int(mode),1)] if mode.isdigit() else [(8,10)]; revision=2 if mode=='revised' else 1
 net=network_setup()
 for stage,years in stages:
  src=source(stage); c=scenario(stage,years); c['military_industrial_revision']=revision;folder=P/('Military Industrial Revised Campaign' if revision==2 else 'Military Industrial Campaign' if years==10 else f'Military Industrial Stage {stage} Test');(folder).mkdir(exist_ok=True)
  (folder/'Scenario.json').write_text(json.dumps(c,ensure_ascii=False,indent=2),encoding='utf8')
  result=run(10,years,folder,net,c,src)
  if years==10:
   import development_report as rep
   rep.OUT=folder;rep.SUM=folder/'Campaign Summary.json';rep.main();render_years(src,folder)
if __name__=='__main__':main()
