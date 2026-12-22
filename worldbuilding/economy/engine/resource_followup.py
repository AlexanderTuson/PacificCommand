from pathlib import Path
from copy import deepcopy
from collections import Counter, defaultdict
import json,csv,math,sys
import numpy as np
from shapely import contains_xy
from shapely.geometry import Point
from atlas_resource_terrain import sample_terrain
from resource_geography import Geography,region_geometry
from resource_profiles import PROFILES,score_profile,Profile
from redistribute_resources import Allocation,geometric_audit
from rebalance_world import WET_GRAIN,COOL_GRAIN,MANAGED_PASTURE
from build_economic_atlas import embed_project
P=Path(__file__).resolve().parent; OUT=P.parent/'outputs';OUT.mkdir(exist_ok=True)
src=OUT/'Pacific Command - 1942 Targeted Resources.atlas.json'; project=json.loads(src.read_text(encoding='utf8'));w=project['frames'][0]['world']; e=w['economy']; base=P/'Atlas - Pacific Command Revised Resources.html'
print('Sampling original map terrain...',flush=True)
raster=sample_terrain(base,project);g=Geography(w,raster,project['km']);a=Allocation(g,e); print('Terrain and province ownership ready',g.cell_area,flush=True)
for row in e['sites']:
 if row['region_class'] not in ('agriculture','forestry'):continue
 shape=region_geometry(row);pid=row['province_id']
 if shape.is_empty or pid not in g.province_cells:continue
 y,x=g.province_cells[pid];px,py=g.xy(y,x);taken=contains_xy(shape,px,py);a.used[y[taken],x[taken]]=True;a.land_allocations[pid].append(shape)
byname={v['name']:k for k,v in g.provinces.items()};names={n['id']:n['name'] for n in e['nations']}; scores={}; changes=[]; added=Counter(); old_count=len(e['sites']);old_extract=len(e['extraction_sites']);before=Counter()
for row in e['sites']:
 if row['status']=='operating':before.update(row['products_tonnes_year'])
def record(row,c,b,delta,reason):
 changes.append(dict(realm=row['realm'],province=row['province'],resource=c,site=row['id'],river=row.get('terrain_evidence',{}).get('river') or '',before=round(b,3),added=round(delta,3),after=round(b+delta,3),reason=reason));added[c]+=delta
def farm(provinces,commodity,cells,reason,river=None,scale=1.,north=False,target=None,marginal=False):
 # Candidate locations are chosen from free, suitable land, not existing crop districts.
 total=0; riverid=next((i for i,f in enumerate(g.rivers) if f['name']==river),None)
 for name in provinces:
  pid=byname[name]; y,x=g.province_cells[pid];px,py=g.xy(y,x);prov=g.provinces[pid];access=g.access[y,x].copy()
  if prov.get('seatAnchor'):
   sx,sy=prov['seatAnchor'];access=np.maximum(access,.68*np.exp(-np.hypot(px-sx,py-sy)*g.km/230))
  profiles=[p for p in PROFILES if p.commodity==commodity]
  if marginal:
   profiles=[Profile('rubber','Low-output temperate rubber estates (fictional crop adaptation)',(10,24),(600,2700),(0,700),650,('Temperate rainforest','Temperate forest','Deciduous forest','Floodplain','Fertile plains','Grassland','Monsoon forest'),'plantation',.22,13)]
  if commodity=='wheat':profiles.extend([WET_GRAIN,COOL_GRAIN])
  if commodity=='livestock':profiles.append(MANAGED_PASTURE)
  candidates={}
  for pr in profiles:
   if pr not in scores:scores[pr]=score_profile(g,pr)
   v=scores[pr][y,x];selected=(v>=.40)&(access>=.12)&~a.used[y,x]&g.land[y,x]
   if riverid is not None:selected&=(g.river_id[y,x]==riverid)&(g.river_distance[y,x]<=65)
   if north:selected&=(py<=735)
   if commodity=='rubber':selected&=(g.annual[y,x]>=(10 if marginal else 18))&(g.rain[y,x]>=(650 if marginal else 950))
   for j in np.flatnonzero(selected):
    cell=(int(y[j]),int(x[j]));merit=.75*float(v[j])+.20*float(access[j])+.05*float(g.valley[cell])
    if merit>candidates.get(cell,(0,))[0]:candidates[cell]=(merit,pr,float(v[j]))
  patches=a.append_district(pid,commodity,candidates,cells,minimum=3,parts=3,local=True)
  for row in patches:
   row['id']='FOLLOWUP-DEC21-'+row['id'];row['placement_reason']+=' '+reason
   if river:row['terrain_evidence']['requested_river']=river
   if target is not None:
    # Scale planted footprint, not yield or site geometry; keep additions modest.
    left=max(0,target-total);factor=min(scale,left/max(1,row['production_tonnes_year']))
   else:factor=scale
   if factor<=0:
    continue
   row['production_basis']['worked_hectares']=round(row['production_basis']['worked_hectares']*factor,2);row['development']=round(row['development']*factor,4);row['production_tonnes_year']=round(row['production_tonnes_year']*factor,3);row['products_tonnes_year']={commodity:row['production_tonnes_year']}
   e['sites'].append(row);total+=row['production_tonnes_year'];record(row,commodity,0,row['production_tonnes_year'],reason)
   if target and total>=target:break
  if target and total>=target:break
 print('Farm',commodity,provinces,river,round(total),flush=True);return total
def deposit(name,commodity,qty,reason,coastal=False):
 pid=byname[name];prov=g.provinces[pid];y,x=g.province_cells[pid];px,py=g.xy(y,x);sx,sy=prov['seatAnchor'];distance=np.hypot(px-sx,py-sy)
 suitable=g.land[y,x]&(g.relief[y,x]<880)
 if coastal:suitable&=(g.coast_distance[y,x]<100)&(g.elevation[y,x]<400)
 existing=[r for r in e['sites'] if r['region_class']=='geological']
 eligible=np.flatnonzero(suitable)
 for j in eligible[np.argsort(distance[eligible])]:
  point=[float(px[j]),float(py[j])]
  if g.province_shapes[pid].covers(Point(point)) and all(math.dist(point,row['anchor'])>=1.1 for row in existing):break
 else:raise ValueError('No distinct workable deposit '+name)
 id='FOLLOWUP-DEC21-MINE-'+str(len(e['extraction_sites'])-old_extract+1).zfill(2);realm=prov['owner']
 site=dict(id=id,kind='resource-site',province_id=pid,province=name,realm_id=realm,realm=names[realm],commodity=commodity,x=point[0],y=point[1],anchor=point,rings=[],geometry_type='point',site_name=name+' - '+e['catalog'][commodity]['name']+' working',region_class='geological',status='operating',abundance=3,development=.55,production_tonnes_year=qty,products_tonnes_year={commodity:qty},profile='New opening resource working',placement_reason=reason,production_basis={'method':'Fictional opening capacity estimate, user-requested deposit','location_basis':reason})
 e['sites'].append(site);e['extraction_sites'].append({k:site[k] for k in ['kind','commodity','province_id','realm_id','x','y','status','production_tonnes_year','products_tonnes_year']}|{'id':'EX-'+id,'region_id':id});record(site,commodity,0,qty,reason);print('Deposit',name,commodity,qty,flush=True)
def expand(realm,commodity,rate,only=None):
 for row in e['sites']:
  if row['realm']!=realm or row['commodity']!=commodity or (only and row['province']!=only) or row['status']!='operating':continue
  val=row['products_tonnes_year'][commodity];delta=round(val*rate,3);row['products_tonnes_year'][commodity]=round(val+delta,3);row.setdefault('production_basis',{})['incremental_capacity_factor']=round(row['production_basis'].get('incremental_capacity_factor',1)*(1+rate),4);row['production_tonnes_year']=round(row['production_tonnes_year']*(1+rate),3)
  record(row,commodity,val,delta,'Existing estates/pastures: modest capacity improvement, no new footprint')
# Extend only the specifically requested fields and districts.
def add_oil(site_id,delta):
 row=next(r for r in e['sites'] if r['id']==site_id)
 assert row['commodity']=='oil' and row['status']=='operating'
 val=row['products_tonnes_year']['oil']
 row['products_tonnes_year']['oil']=val+delta
 row['production_tonnes_year']+=delta
 matches=[r for r in e['extraction_sites'] if r.get('region_id')==site_id]
 assert len(matches)==1,(site_id,matches)
 matches[0]['products_tonnes_year']['oil']=val+delta
 matches[0]['production_tonnes_year']=row['production_tonnes_year']
 record(row,'oil',val,delta,'Incremental development of existing oil field, retaining minor producer status')
 print('Oil',row['realm'],row['province'],val+delta,flush=True)
add_oil('USER-DEC21-MINE-05',200000)
add_oil('BAL-MINE-16',95000)
add_oil('BAL-MINE-17',55000)
rubber=farm(['Balikesar'],'rubber',20,'Small Seyakaran rubber plantation',scale=.35,target=17000)
if rubber<5000:
 farm(['Balikesar'],'rubber',20,'Small Seyakaran plantation, low-yield fictional temperate crop adaptation',scale=.20,target=17000-rubber,marginal=True)
expand('Taluyr','livestock',.10)
farm(['Mehravela','Kirilava','Minuvera','Denuwara'],'cotton',25,'Small Navirayan cotton districts',scale=.7,target=55000)
# Validate all new land markers, geometry, and sites. Existing geography and industry remain unchanged.
new=[r for r in e['sites'] if r['id'].startswith('FOLLOWUP-DEC21-')]
assert set(added)=={'oil','rubber','livestock','cotton'},added
assert {r['realm'] for r in changes}=={'Walim','Rakhthai','Seyakara','Taluyr','Naviraya'},changes
assert len(set(r['id'] for r in e['sites']))==len(e['sites'])
audit=geometric_audit(e['sites'],g);print('geometry audit',audit,flush=True)
baseline=json.loads(src.read_text(encoding='utf8'))['frames'][0]['world']['economy'];old_audit=geometric_audit(baseline['sites'],g)
assert all(audit[k]<=old_audit[k]+(.001 if k=='maximum_area_difference_km2' else 0) for k in audit), (audit,old_audit)
after=Counter()
for row in e['sites']:
 if row['status']=='operating':after.update(row['products_tonnes_year'])
for c,q in added.items():assert abs(after[c]-before[c]-q)<.1,(c,q,after[c]-before[c])
# Refresh opening indicative raw balances for changed commodities, leaving actual industries and
# pre-existing demand assumptions alone, and allocate static residual trade to nearest source.
realms={n['id']:n for n in e['nations']};byrealm=defaultdict(Counter)
for row in e['sites']:
 if row['status']=='operating':byrealm[row['realm_id']].update(row['products_tonnes_year'])
pairs=sorted(((a,b) for a in realms for b in realms if a!=b),key=lambda ab:(math.dist(realms[ab[0]]['trade_anchor'],realms[ab[1]]['trade_anchor']),ab))
e['trade_flows']=[f for f in e['trade_flows'] if f['commodity'] not in added]
for c in added:
 rows={b['realm_id']:b for b in e['balances'] if b['commodity']==c}
 if len(rows)!=len(realms):continue
 vals={r:round(byrealm[r][c],3) for r in rows}
 # Preserve existing demand and prioritize local needs; static estimate, not actual shipping.
 surplus={r:max(0,vals[r]-b['total_demand_tonnes_year']) for r,b in rows.items()};need={r:max(0,b['total_demand_tonnes_year']-vals[r]) for r,b in rows.items()};imp=Counter();exp=Counter()
 for s,t in pairs:
  q=round(min(surplus[s],need[t]),3)
  if q<=0:continue
  surplus[s]-=q;need[t]-=q;exp[s]+=q;imp[t]+=q;e['trade_flows'].append(dict(commodity=c,exporter_id=s,importer_id=t,exporter=realms[s]['name'],importer=realms[t]['name'],tonnes_year=q,mode='indicative nearest supply',status='Opening allocation estimate; not simulated trade'))
 for r,b in rows.items():b.update(production_tonnes_year=vals[r],surplus_tonnes_year=round(vals[r]-b['total_demand_tonnes_year'],3),indicative_exports_tonnes_year=round(exp[r],3),indicative_imports_tonnes_year=round(imp[r],3),unserved_tonnes_year=round(max(0,need[r]),3),remaining_surplus_tonnes_year=round(max(0,surplus[r]),3))
e['revision']='recovery-targeted-resource-followup-2026-12-21'; e['targeted_resource_followup']={'baseline':src.name,'changes':changes,'new_sites':len(new),'geometry_audit':audit,'annual_capacity_delta':dict(added),'notes':'Opening 1942 geography and recovery rules, all existing industry preserved. No new commodities. Indicative raw balances updated, no campaign rerun.'}
out=OUT/'Pacific Command - 1942 Targeted Resources v2.atlas.json';out.write_text(json.dumps(project,ensure_ascii=False,separators=(',',':'),allow_nan=False),encoding='utf8')
page=base.read_text(encoding='utf-8-sig').replace('revisedresources.1942.v1.','targetedresources.1942.dec21.v2.').replace('Atlas.view.revisedresources.v1','Atlas.view.targetedresources.dec21.v2').replace('Pacific Command Revised Resources','Pacific Command Targeted Resources v2')
(OUT/'Atlas - Pacific Command Targeted Resources v2.html').write_text(embed_project(page,json.dumps(project,ensure_ascii=False,separators=(',',':'),allow_nan=False)),encoding='utf8')
with (OUT/'Targeted Resource Followup Changes.csv').open('w',newline='',encoding='utf-8-sig') as f:
 wr=csv.DictWriter(f,fieldnames=list(changes[0]));wr.writeheader();wr.writerows(changes)
lines=['# Pacific Command - Targeted resource follow-up','', 'Opening 1942 capacity, relative to the preceding targeted-resource atlas. No new commodities, borders, industry or military changes. The existing saved recovery run is unmodified.','', '| Resource | Before (tonnes/year) | Added | After | Change |','|---|---:|---:|---:|---:|']
for c,q in added.items():lines.append(f'| {c} | {before[c]:,.0f} | {q:,.0f} | {after[c]:,.0f} | {q/max(1,before[c]):.2%} |')
lines+=['','## Changes by realm and province','','| Realm | Province | Commodity | Added t/yr | River or reason |','|---|---|---|---:|---|']
for row in changes:lines.append(f'| {row["realm"]} | {row["province"]} | {row["resource"]} | {row["added"]:,.0f} | {row["river"] or row["reason"]} |')
lines+=['',f'New sites: {len(new)}; new extraction sites: {len(e["extraction_sites"])-old_extract}. Geometry audit: {audit}.','', 'Names follow the atlas canon. Ramang Islands and Arabia are unchanged. New crop sites use suitable available terrain; any fictional temperate rubber adaptation is explicitly listed above. Oil additions expand existing workings without creating new major oil producers.']
(OUT/'Targeted Resource Followup.md').write_text('\n'.join(lines)+'\n',encoding='utf8')
print('Totals',dict(added),flush=True);print('Saved',out,flush=True)
