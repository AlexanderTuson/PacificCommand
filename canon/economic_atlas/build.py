import json,csv,math,random,hashlib,collections,sys
from pathlib import Path
import numpy as np
from matplotlib.path import Path as MPath
ROOT=Path(__file__).parent
source=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT.parent/'upload/Pacific Command - 1942.atlas (9).json'
atlas=json.loads(source.read_text());w=atlas['frames'][0]['world']; nations={n['id']:n for n in w['nations']}; provinces={p['id']:p for p in w['provinces']}; byname={(p['owner'],p['name']):p for p in provinces.values()}
force={r[0]:{'pop_m':float(r[2]),'army':int(r[3].replace(',','')),'warships':int(r[13])} for r in json.loads((ROOT/'populations.json').read_text())}
assert set(force)==set(nations)
# Group, display name, annual civilian consumption kg/head (scenario assumptions, not historical statistics), relative reference value per tonne.
catalog={}
def add(group, data):
 for line in data.split(';'):
  key,label,kg,price=line.split('|');catalog[key]={'id':key,'name':label,'category':group,'kg_per_person_year':float(kg),'reference_value_per_tonne':float(price),'unit':'metric tonnes/year'}
add('Strategic','iron|Iron ore|1|12;coal|Coal|140|16;oil|Crude oil|0|32;gas|Natural gas|22|25;copper|Copper|0.7|280;tin|Tin|0.08|850;nickel|Nickel|0.07|450;bauxite|Bauxite|0|15;tungsten|Tungsten|0.007|1200;sulfur|Sulfur|0.5|55;uranium|Uranium ore concentrate|0.00001|3000;rubber|Natural rubber|0.7|250;phosphates|Phosphate rock|0|25')
add('Agriculture','wheat|Wheat|93|35;rice|Rice|83|45;fish|Fish|19|100;livestock|Livestock products|24|140;timber|Timber|45|24;hardwood|Hardwood|2.6|95;salt|Salt|6|20;cotton|Cotton|0.1|160;wool|Wool|0.15|240;sugar|Sugar|14|65;olives|Olives|2|110;fruit|Fruit|20|75')
add('Luxury','gold|Gold|0.00006|900000;silver|Silver|0.0004|22000;gems|Gems and amber|0.000012|2000000;pearls|Pearls|0.000002|3000000;tea|Tea|0.5|350;coffee|Coffee|0.8|330;cocoa|Cocoa|0.36|280;spices|Spices|0.14|650;tobacco|Tobacco|0.65|270;wine|Wine|2.2|125;silk|Silk|0.008|2100;furs|Furs|0.003|2800;incense|Incense|0.013|1100;marble|Marble|0.6|80;ivory|Historical ivory stocks|0|0')
add('Manufactured','steel|Steel|17|100;refined|Refined fuel|47|72;aluminum|Aluminum|0.4|470;machinery|Machinery|3.1|350;chemicals|Chemicals|3.8|160;fertilizer|Fertilizer|7|75;textiles|Textiles|5|300;food|Processed food|36|130;paper|Paper|4|105;cement|Cement|36|38;consumer|Consumer goods|3.3|350;luxury|Luxury goods|0.12|1800;ceramics|Porcelain and ceramics|0.6|230;military|Military equipment|0|600')
catalog['ivory'].update({'status':'historical stocks only; no modeled extraction or trade'})
catalog['gas']['transport']='local pipeline only; no ocean trade'
recipes={
 'steel':{'iron':1.6,'coal':0.75},'refined':{'oil':1.12},'aluminum':{'bauxite':3.8,'coal':1.3},
 'machinery':{'steel':0.76,'copper':0.06,'rubber':0.04,'nickel':0.018,'tungsten':0.004},
 'chemicals':{'oil':0.22,'sulfur':0.19,'salt':0.3,'coal':0.24},
 'fertilizer':{'phosphates':0.7,'chemicals':0.32,'coal':0.12},
 'textiles':{'cotton':0.7,'wool':0.22,'silk':0.006,'chemicals':0.05},
 'food':{'wheat':0.33,'rice':0.25,'livestock':0.13,'fish':0.12,'sugar':0.10,'fruit':0.12,'salt':0.015},
 'paper':{'timber':2.3,'chemicals':0.08},'cement':{'coal':0.16},
 'consumer':{'steel':0.22,'aluminum':0.07,'textiles':0.3,'chemicals':0.1,'paper':0.12,'rubber':0.045,'tin':0.008,'copper':0.035,'hardwood':0.13},
 'luxury':{'silk':0.05,'hardwood':0.25,'textiles':0.19,'gold':0.0001,'silver':0.002,'gems':0.00005,'pearls':0.00002,'furs':0.01},
 'ceramics':{'coal':0.23,'chemicals':0.04},'military':{'steel':0.65,'machinery':0.23,'aluminum':0.09,'copper':0.05,'rubber':0.04,'tungsten':0.003,'nickel':0.018},
}
for c,r in recipes.items():catalog[c]['inputs_tonnes_per_output_tonne']=r
# Shipyard is capacity in annual aggregate dockwork, not a physical commodity; actual ship construction remains unset.
catalog['shipyard']={'id':'shipyard','name':'Shipyard and dockwork','category':'Infrastructure','unit':'relative capacity','reference_value_per_tonne':0}
rank={0:0,1:1,2:3,3:6,4:12,5:24}
development_by_realm={'01A':.65,'01B':.63,'01C':.78,'02A':.82,'02B':.76,'02C':.70,'03A':.83,'03B':.48,'03C':.61,'04A':.58,'04B':.72,'04C':.65,'05A':.74,'05B':.15,'05C':.51,'06A':.86,'06C':.82,'07A':.81,'07B':.69,'07C':.56,'08A':.87,'08B':.52,'08C':.86,'09A':.45,'09B':.72,'09C':.70,'10A':.49,'10B':.80,'10C':.43,'11A':.80,'11B':.72,'11C':.48,'12A':.88,'12B':.64,'12C':.63,'13A':.85,'13B':.42,'13C':.55}
# Piece geometry; map-derived containment only, not a simulated geological survey.
pieces=collections.defaultdict(list); path_by_piece=[]
def area(poly):return abs(sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(poly,poly[1:]+poly[:1])))/2
for p in w['pieces']:
 if not p.get('poly') or p.get('prov') not in provinces:continue
 rings=p['poly'];outer=MPath(rings[0]);holes=[MPath(r) for r in rings[1:]];item=(p,outer,holes,area(rings[0]));pieces[p['prov']].append(item);path_by_piece.append(item)
def inside(item,point):return item[1].contains_point(point) and not any(h.contains_point(point) for h in item[2])
bounds=[(pp,pp[1].get_extents().bounds) for pp in path_by_piece]
riverpts=np.array([pt for f in w['features'] if f['kind']=='water' for pt in f['pts']])
def random_point(pid,code):
 items=sorted(pieces[pid],key=lambda a:a[3],reverse=True);i=items[0];rnd=random.Random(hashlib.sha256((pid+code).encode()).hexdigest());a=np.array(i[0]['poly'][0]);lo=a.min(axis=0);hi=a.max(axis=0)
 # choose inland anchor, jitter within province. A cartographic placement, not survey of exact deposit.
 candidates=[]
 for _ in range(200):
  pt=(rnd.uniform(lo[0],hi[0]),rnd.uniform(lo[1],hi[1]))
  if inside(i,pt):candidates.append(pt)
 if not candidates:raise RuntimeError(pid)
 # For river-dependent cultivation, favour river corridors where available.
 if code in ('rice','wheat','cotton','sugar','fruit','tea','coffee','cocoa'):
  ca=np.array(candidates);d=((ca[:,None,:]-riverpts[None,:,:])**2).sum(axis=2).min(axis=1)
  chosen=ca[np.argsort(d)[min(len(ca)-1,max(0,len(ca)//8))]]
 elif code in ('fish','pearls','salt'):
  # Prefer land near a shoreline. Test outward samples from candidate to detect water.
  ca=np.array(candidates);near=[]
  for pt in ca:
   around=[(pt[0]+8*math.cos(a),pt[1]+8*math.sin(a)) for a in np.arange(0,2*math.pi,math.pi/4)]
   if any(not any(inside(pp,q) for pp,(x,y,ww,hh) in bounds if x<=q[0]<=x+ww and y<=q[1]<=y+hh) for q in around):
    near.append(pt)
  if near:chosen=near[len(near)//2]
  else:chosen=ca[len(ca)//2]
 else:chosen=candidates[len(candidates)//2]
 return [round(float(v),4) for v in chosen]
cities={};province_cities=collections.defaultdict(list)
for f in w['features']:
 if f['kind']!='city':continue
 pt=f['pts'][0]; hit=next((p for p in path_by_piece if inside(p,pt)),None)
 if hit:
  c={'id':f['id'],'name':f['name'],'province_id':hit[0]['prov'],'realm_id':hit[0]['owner'],'xy':pt};cities[(c['realm_id'],c['name'])]=c;province_cities[c['province_id']].append(c)
sites=[];seen=set();unplaced=[]
for line in (ROOT/'placements.txt').read_text().splitlines():
 rid,rest=line.split('|',1)
 for segment in rest.split(';'):
  name,items=segment.split(':');p=byname[rid,name];pid=p['id'];assert pid not in seen;seen.add(pid)
  for item in items.split():
   code,tier=item[:-1],int(item[-1]);assert code in catalog
   dev=development_by_realm[rid]; dev=min(.96,dev+(tier-3)*.045)
   if rid=='05B':
    dev={'Tazranuq':.35,'Tamarvik':.48,'Koruq Plateau':.02,'Siku':.12,'Auqta Nui':.15}[name]
    if code in ('oil','gas') and name in ('Koruq Plateau','Siku'):dev=0
    if code=='uranium':dev=0
   if code=='uranium' and rid!='05B':dev=.06
   if not pieces[pid]:
    unplaced.append({'realm_id':rid,'province_id':pid,'province':name,'commodity':code,'abundance':tier,'reason':'No polygon assigned in supplied atlas; excluded from production and map.'});continue
   xy=random_point(pid,code)
   sites.append({'id':f'R-{len(sites)+1:04}','realm_id':rid,'realm':nations[rid]['name'],'province_id':pid,'province':name,'commodity':code,'abundance':tier,'development':round(dev,3),'status':'undeveloped' if dev<=.02 else 'operating','x':xy[0],'y':xy[1],'site_type':{'Agriculture':'productive district','Luxury':'specialty district','Strategic':'deposit'}[catalog[code]['category']],'location_quality':'approximate in-province planning marker','production_tonnes_year':0,'site_name':f"{name} {catalog[code]['name']} district"})
missing=set(provinces)-seen
assert not missing,[(p,provinces[p]['name']) for p in missing]
industries=[]
for line in (ROOT/'industry.txt').read_text().splitlines():
 rid,rest=line.split('|',1)
 for segment in rest.split(';'):
  name,items=segment.split(':');c=cities.get((rid,name))
  if not c:raise ValueError((rid,name))
  for item in items.split():
   code,tier=item[:-1],int(item[-1]);assert code in recipes or code=='shipyard'
   pid=c['province_id'];industries.append({'id':f'I-{len(industries)+1:04}','realm_id':rid,'realm':nations[rid]['name'],'province_id':pid,'province':provinces[pid]['name'],'city_id':c['id'],'city':name,'commodity':code,'capacity_tier':tier,'development':round(development_by_realm[rid],3),'x':round(c['xy'][0],4),'y':round(c['xy'][1],4),'output_tonnes_year':0 if code!='shipyard' else None,'inputs_tonnes_year':{},'capacity_index':rank[tier]})
# Demand balances: actual model estimates, not historical observed statistics. Use a simple recursive recipe DAG
# and scale capacity allocations by demand, preserve geography; domestic consumption not all trade.
dem=collections.defaultdict(float);prod=collections.defaultdict(float);finaldem=collections.defaultdict(float)
for rid,f in force.items():
 pop=f['pop_m']*1e6; dev=development_by_realm[rid]
 for code,c in catalog.items():
  if code=='shipyard':continue
  kg=c['kg_per_person_year'];factor=1
  if c['category'] in ('Manufactured','Strategic'):factor=.45+dev*.8
  if c['category']=='Luxury':factor=.45+dev*.9
  # rice vs wheat shifts by planted mix, not absolute consumption zero outside producing regions
  if code in ('wheat','rice'):
   a=sum(rank[s['abundance']] for s in sites if s['realm_id']==rid and s['commodity']=='wheat')
   b=sum(rank[s['abundance']] for s in sites if s['realm_id']==rid and s['commodity']=='rice')
   share=(a+5)/(a+b+10);kg=176*(share if code=='wheat' else 1-share)
  val=kg*pop*factor/1000
  if code=='refined':val+=f['warships']*1400+f['army']*.15
  if code=='military':val=f['army']*.075
  dem[rid,code]=val;finaldem[rid,code]=val
# Order from final goods toward intermediate goods.
order=['military','consumer','luxury','ceramics','fertilizer','food','textiles','paper','cement','machinery','aluminum','steel','chemicals','refined']
for code in order:
 group=[i for i in industries if i['commodity']==code];assert group,code
 total=sum(dem[rid,code] for rid in nations)*1.035
 denom=sum(i['capacity_index']*i['development'] for i in group)
 for i in group:
  out=total*i['capacity_index']*i['development']/denom
  i['output_tonnes_year']=round(out,3);prod[i['realm_id'],code]+=out
  for raw,qty in recipes[code].items():
   v=out*qty;i['inputs_tonnes_year'][raw]=round(v,3);dem[i['realm_id'],raw]+=v
oilshares={'05B':.24,'01C':.27,'02C':.22,'06C':.08,'08A':.06,'07A':.05,'03C':.03}
reserves={'05B':.35,'01C':.24,'02C':.18,'06C':.06,'08A':.04,'07A':.04,'03C':.03}
for code,c in catalog.items():
 if c['category'] not in ('Strategic','Agriculture','Luxury'):continue
 group=[s for s in sites if s['commodity']==code]
 if not group:
  assert code=='ivory';continue
 total=sum(dem[rid,code] for rid in nations)*1.045
 # calibrated national shares (oil, Vairao iron) with relative tiers for remaining producers.
 custom=oilshares if code=='oil' else {'13A':.09} if code=='iron' else {}
 for rid in nations:
  local=[s for s in group if s['realm_id']==rid and s['status']=='operating']
  if not local:continue
  weight=lambda s:rank[s['abundance']]*s['development']
  if rid in custom:amount=total*custom[rid]
  else:
   denominator=sum(weight(s) for s in group if s['realm_id'] not in custom and s['status']=='operating')
   amount=total*(1-sum(custom.values()))*sum(map(weight,local))/denominator
  for s in local:
   v=amount*weight(s)/sum(map(weight,local));s['production_tonnes_year']=round(v,3);prod[rid,code]+=v
 if code=='oil':
  for s in group:
   rid=s['realm_id'];local=[x for x in group if x['realm_id']==rid];weight=lambda a:rank[a['abundance']]
   share=reserves[rid]*weight(s)/sum(map(weight,local)) if rid in reserves else (1-sum(reserves.values()))*weight(s)/sum(weight(x) for x in group if x['realm_id'] not in reserves)
   s['world_reserve_share_pct']=round(share*100,6)
# Natural gas restricted to local economies: estimate tradeable production limited by local demand plus regional potential;
# no international routes modeled for gas. No automatic balancing of local shortfalls.
balances=[]
for rid in nations:
 for code,c in catalog.items():
  if code in ('shipyard','ivory'):continue
  p,d=prod[rid,code],dem[rid,code];balances.append({'realm_id':rid,'realm':nations[rid]['name'],'commodity':code,'production_tonnes_year':round(p,3),'civilian_and_public_demand_tonnes_year':round(finaldem[rid,code],3),'industrial_input_demand_tonnes_year':round(d-finaldem[rid,code],3),'total_demand_tonnes_year':round(d,3),'surplus_tonnes_year':round(p-d,3),'indicative_exports_tonnes_year':0,'indicative_imports_tonnes_year':0,'unserved_tonnes_year':0,'remaining_surplus_tonnes_year':0})
# Country anchors from largest province polygon. Flows are suggestions, not navigable paths.
anchor={}
for rid in nations:
 p=max([x for x in path_by_piece if x[0]['owner']==rid],key=lambda x:x[3])
 anchor[rid]=random_point(p[0]['prov'],'trade-anchor')
width=4000 # approximate wrap period for distance ranking, no navigational claim
def dist(a,b):
 x,y=anchor[a];u,v=anchor[b];dx=abs(x-u);return math.hypot(min(dx,width-dx),y-v)
flows=[];idx={(b['realm_id'],b['commodity']):b for b in balances}
for code in catalog:
 if code in ('gas','shipyard','ivory','uranium'):continue
 sellers={r:max(0,prod[r,code]-dem[r,code]) for r in nations};buyers={r:max(0,dem[r,code]-prod[r,code]) for r in nations}
 # shortest qualifying country pair first; no invented contracts; cap by actual net surplus/demand
 for a,b in sorted(((a,b) for a in nations for b in nations if sellers[a]>0 and buyers[b]>0),key=lambda x:dist(*x)):
  val=min(sellers[a],buyers[b])
  if val<.00001:continue
  sellers[a]-=val;buyers[b]-=val
  idx[a,code]['indicative_exports_tonnes_year']+=val;idx[b,code]['indicative_imports_tonnes_year']+=val
  flows.append({'commodity':code,'exporter_id':a,'exporter':nations[a]['name'],'importer_id':b,'importer':nations[b]['name'],'tonnes_year':round(val,5),'reference_value_units_year':round(val*catalog[code]['reference_value_per_tonne'],2),'mode':'land transit required' if '09A' in (a,b) else 'corridor to assess','status':'indicative balance, no signed contract or routed sea lane'})
for b in balances:
 b['unserved_tonnes_year']=round(max(0,-b['surplus_tonnes_year']-b['indicative_imports_tonnes_year']),3)
 b['remaining_surplus_tonnes_year']=round(max(0,b['surplus_tonnes_year']-b['indicative_exports_tonnes_year']),3)
 for k in ('indicative_exports_tonnes_year','indicative_imports_tonnes_year'):b[k]=round(b[k],5)
# Check no resources outside polygon, ownership consistent, unique rows, exact production shares.
assert len(seen)==214 and len(nations)==38
assert len({(s['province_id'],s['commodity']) for s in sites})==len(sites)
for s in sites:
 assert provinces[s['province_id']]['owner']==s['realm_id'] and any(inside(p,(s['x'],s['y'])) for p in pieces[s['province_id']])
oil_total=sum(prod[r,'oil'] for r in nations)
for rid,share in oilshares.items():assert abs(prod[rid,'oil']/oil_total-share)<1e-10
assert abs(sum(s.get('world_reserve_share_pct',0) for s in sites)-100)<.0001
for b in balances:
 assert b['indicative_exports_tonnes_year']<=max(0,b['surplus_tonnes_year'])+.001 and b['indicative_imports_tonnes_year']<=max(0,-b['surplus_tonnes_year'])+.001
profiles=[]
for rid in nations:
 rr=[b for b in balances if b['realm_id']==rid]
 flows_out=[f for f in flows if f['exporter_id']==rid];flows_in=[f for f in flows if f['importer_id']==rid]
 prof={'realm_id':rid,'realm':nations[rid]['name'],'population_million':force[rid]['pop_m'],'development_index':development_by_realm[rid],
 'resource_sites':sum(s['realm_id']==rid for s in sites),'industrial_establishments':sum(i['realm_id']==rid for i in industries),
 'indicative_export_tonnes_year':round(sum(f['tonnes_year'] for f in flows_out),3),'indicative_import_tonnes_year':round(sum(f['tonnes_year'] for f in flows_in),3),
 'export_reference_value_units':round(sum(f['reference_value_units_year'] for f in flows_out),2),'import_reference_value_units':round(sum(f['reference_value_units_year'] for f in flows_in),2),
 'leading_exports':[catalog[f['commodity']]['name'] for f in sorted(rr,key=lambda b:b['indicative_exports_tonnes_year']*catalog[b['commodity']]['reference_value_per_tonne'],reverse=True)[:5] if f['indicative_exports_tonnes_year']>0],
 'leading_imports':[catalog[f['commodity']]['name'] for f in sorted(rr,key=lambda b:b['indicative_imports_tonnes_year']*catalog[b['commodity']]['reference_value_per_tonne'],reverse=True)[:5] if f['indicative_imports_tonnes_year']>0]}
 profiles.append(prof)
data={'status':'Working economic atlas, 1942 opening scenario; synthetic estimates for review, not live gameplay','source_atlas':source.name,'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'catalog':catalog,'nations':[{**n,**force[n['id']],'development_index':development_by_realm[n['id']],'trade_anchor':anchor[n['id']]} for n in nations.values()],'provinces':[{k:p.get(k) for k in ('id','name','owner','term','note')} for p in provinces.values()],'unplaced_candidates':unplaced,'sites':sites,'industries':industries,'balances':balances,'trade_flows':flows,'national_profiles':profiles}
def savecsv(name,rows):
 fields=list(dict.fromkeys(k for r in rows for k in r));f=(ROOT/name).open('w',newline='');writer=csv.DictWriter(f,fields);writer.writeheader()
 for r in rows:writer.writerow({k:json.dumps(v,ensure_ascii=False,separators=(',',':')) if isinstance(v,(dict,list)) else v for k,v in r.items()})
 f.close()
savecsv('NATIONAL_PROFILES_1942.csv',profiles);savecsv('UNPLACED_CANDIDATES.csv',unplaced);savecsv('RESOURCE_REGISTER_1942.csv',sites);savecsv('INDUSTRIAL_REGISTER_1942.csv',industries);savecsv('NATIONAL_BALANCES_1942.csv',balances);savecsv('INDICATIVE_TRADE_1942.csv',flows)
(ROOT/'COMMODITY_CATALOG.json').write_text(json.dumps(catalog,indent=2,ensure_ascii=False))
(ROOT/'ECONOMIC_ATLAS_1942.json').write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')))
# Minimal map geometry for review viewer. No edits to original atlas.
geom={'pieces':[{'province_id':p.get('prov'),'owner':p['owner'],'poly':[[[round(x,2),round(y,2)] for x,y in ring] for ring in p['poly']]} for p in w['pieces'] if p.get('poly')],'rivers':[{'name':f['name'],'pts':f['pts']} for f in w['features'] if f['kind']=='water'],'cities':list(cities.values())}
(ROOT/'geometry.json').write_text(json.dumps(geom,separators=(',',':'),ensure_ascii=False))
print('Validation:',len(sites),'sites',len(industries),'industries',len(balances),'balances',len(flows),'trade rows;',len(seen),'provinces',len(nations),'realms;',len(catalog),'catalog entries')
print('Global oil tonnes/year',round(oil_total),'; Tamaruq',round(prod['05B','oil']))
print('Unmapped cities',sum(f['kind']=='city' for f in w['features'])-len(cities))
