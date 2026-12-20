"""Terrain-aware planning regions for Pacific Command. Native terrain renderer not assumed.
Grid is 5 map units = 25 km at the source scale. Regions are masks traced into rings.
No roads, ownership, or existing map features are modified.
"""
import json,sys,math,base64,hashlib,collections
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter, label
from scipy.spatial import cKDTree
from matplotlib.path import Path as MPath
from matplotlib import pyplot as plt
P=Path(__file__).parent
src=Path(sys.argv[1]) if len(sys.argv)>1 else P.parent/'upload/Pacific Command - 1942.atlas (10).json'
atlas=json.loads(src.read_text()); w=atlas['frames'][0]['world']
econ=json.loads((P/'ECONOMIC_ATLAS_1942.json').read_text())
C=econ['catalog']; S=5; W=768; H=560
ys,xs=np.meshgrid((np.arange(H)+.5)*S,(np.arange(W)+.5)*S,indexing='ij')
province={p['id']:p for p in w['provinces']}; ids={p:i+1 for i,p in enumerate(province)}
im=Image.new('I',(W,H));draw=ImageDraw.Draw(im)
for p in w['pieces']:
 if not p.get('poly'):continue
 value=ids.get(p.get('prov'),-1)
 for k,ring in enumerate(p['poly']):
  draw.polygon([(x/S-.5,y/S-.5) for x,y in ring],fill=value if k==0 else 0)
owner=np.asarray(im).copy(); land=owner!=0
def masklines(pts,radius=0):
 img=Image.new('L',(W,H));D=ImageDraw.Draw(img);p=[(x/S-.5,y/S-.5) for x,y in pts]
 if len(p)>1:D.line(p,fill=1,width=1)
 if p:
  for x,y in p:D.point((round(x),round(y)),fill=1)
 m=np.asarray(img)>0
 if radius:return edt(~m)*S<=radius
 return m
def wrapdist(m): # true horizontal wrap; vertical bounds do not wrap
 wide=np.concatenate((m,m,m),axis=1);return edt(~wide)[:,W:2*W]*S
coast=wrapdist(~land); sea_distance=wrapdist(land)
river=np.zeros((H,W),bool)
for f in w['features']:
 if f['kind']=='water':river|=masklines(f['pts'])
rdis=wrapdist(river)
city=np.zeros_like(land)
for f in w['features']:
 if f['kind']=='city':
  x,y=f['pts'][0];city[min(H-1,int(y/S)),min(W-1,int(x/S))]=1
cdis=wrapdist(city)
# approximate relief, reconstructed from actual stroke types, not a native elevation raster.
rng=np.random.default_rng(w['seed']); noise=gaussian_filter(rng.normal(size=(H,W)),6);noise=noise/noise.std()
height=np.maximum(15,75+coast*1.4+noise*65)
override=np.full((H,W),'',dtype='<U24')
for t in w['terrain']:
 pts=t.get('pts',[]);r=t.get('radius',0);typ=t['type'];a=t.get('amount',0)
 if not pts or not r:continue
 # local clipping to avoid full world distance transforms for each brush
 xa=max(int((min(x for x,y in pts)-r)/S)-2,0);xb=min(int((max(x for x,y in pts)+r)/S)+3,W)
 ya=max(int((min(y for x,y in pts)-r)/S)-2,0);yb=min(int((max(y for x,y in pts)+r)/S)+3,H)
 if xa>=xb or ya>=yb:continue
 img=Image.new('L',(xb-xa,yb-ya)); d=ImageDraw.Draw(img);p=[(x/S-.5-xa,y/S-.5-ya) for x,y in pts]
 if len(p)>1:d.line(p,fill=1,width=1)
 for x,y in p:d.point((round(x),round(y)),fill=1)
 m=np.asarray(img)>0
 if not m.any():continue
 f=np.maximum(0,1-edt(~m)*S/r)**.65; sub=height[ya:yb,xa:xb]
 if typ=='biome':override[ya:yb,xa:xb][f>.25]=t.get('biome','');continue
 if typ=='level':sub[:]=sub*(1-f)+a*f
 elif typ=='lower':sub[:]-=a*f
 elif typ in ('raise','hills','ridge','mountains'):sub[:]+=a*f*(.8 if typ=='hills' else 1)
height=np.clip(height,10,6500)
# Rivers favour existing low corridors; no artificial tunneling through ridges.
height-=np.minimum(height*.34,140)*np.exp(-rdis/18)
height=np.maximum(height,10)
gy,gx=np.gradient(gaussian_filter(height,0.65));relief=np.hypot(gx,gy)
# The compressed climate stream visibly has a 427-cell row cadence and 3-byte cells.
# Channel 1 has latitude-correlated warmth. Channel 2 is used only as a moisture proxy.
# Native decoding and absolute temperatures remain unverified; blended latitude assumption.
vals=[];coords=[]
for start,s in w['regionalClimate']['normals']:
 a=np.frombuffer(base64.b64decode(s),dtype=np.uint8).reshape(-1,3);ix=np.arange(start,start+len(a))
 coords.extend(np.column_stack(((ix%427+.5)*9,(ix//427+.5)*9)));vals.extend(a)
tree=cKDTree(coords);ds,ii=tree.query(np.column_stack((xs.ravel(),ys.ravel())))
v=np.array(vals)[ii].reshape(H,W,3)/255; ds=ds.reshape(H,W)
latitude=np.abs(ys-1400)/1400
warm_lat=np.clip(1-latitude*.90,0,1)
warm=np.clip(.58*v[:,:,0]+.42*warm_lat-np.maximum(height-500,0)/10000,0,1)
moist=np.clip(.75*v[:,:,1]+.25*np.exp(-rdis/90),0,1)
# Beyond available samples, prefer latitude and conservative moisture estimate.
warm=np.where(ds<45,warm,np.clip(warm_lat-height/12000,0,1));moist=np.where(ds<45,moist,.43)
rainforest=override=='Rainforest';cloud=override=='Cloud forest';savanna=override=='Savanna'
warm=np.where(rainforest,np.maximum(warm,.74),warm);moist=np.where(rainforest|cloud,np.maximum(moist,.74),moist);moist=np.where(savanna,np.clip(moist,.35,.56),moist)
# Climate / landforms are qualitative. Classification used in suitability, not replacing native biomes.
biome=np.full((H,W),'Mixed forest',dtype='<U24')
biome[moist<.34]='Steppe';biome[moist<.23]='Dryland';biome[(warm>.72)&(moist>.60)]='Tropical woodland'
biome[(warm>.72)&(moist>.72)]='Rainforest';biome[(warm<.43)&(moist>.35)]='Cool forest'
biome[warm<.27]='Cold terrain';biome[height>2200]='Highland';biome[(rdis<15)&(height<450)&(relief<80)]='River floodplain'
biome[override!='']=override[override!='']
def bell(x,mid,span):return np.exp(-((x-mid)/span)**2)
rivernear=np.exp(-rdis/42);flat=np.exp(-relief/100);low=np.exp(-height/1100);urban=np.clip(cdis/8,0,1);access=np.exp(-cdis/280)
hill=bell(height,1050,900);mount=1-low;wet=moist;dry=1-moist
# all crop masks reject high peaks and steep relief; coffee/tea favour moist slopes rather than high summits.
field=(height<1300)&(relief<115)&(cdis>4)
upland=(height<2100)&(relief<180)&(cdis>4)
tropical=(warm>=.57)&(moist>=.35); temperate=(warm>=.27)&(warm<.82)
ag={
 'wheat':(field&(warm>.29)&(moist>.20),.32*rivernear+.23*flat+.22*bell(warm,.52,.25)+.13*moist+.10*access,180),
 'rice':(field&(height<850)&(warm>.49)&(moist>.34),.40*rivernear+.23*flat+.22*warm+.15*moist,280),
 'cotton':(field&(warm>.45)&(moist>.22),.34*rivernear+.22*flat+.25*warm+.19*moist,90),
 'sugar':(field&(warm>.55)&(moist>.30),.34*rivernear+.21*flat+.25*warm+.20*moist,1800),
 'fruit':(field&(warm>.37),.27*rivernear+.18*flat+.25*bell(warm,.62,.30)+.17*moist+.13*access,500),
 'olives':(upland&temperate&(moist<.72),.36*bell(warm,.59,.20)+.24*dry+.20*flat+.20*access,120),
 'wine':(upland&temperate&(moist<.78),.30*bell(warm,.53,.22)+.23*bell(height,380,650)+.24*flat+.23*access,260),
 'tobacco':(field&(warm>.49)&(moist>.28),.30*rivernear+.28*warm+.22*flat+.20*moist,110),
 'rubber':(field&tropical&(warm>.64)&(moist>.47),.42*warm+.36*moist+.16*flat+.06*access,100),
 'cocoa':(field&tropical&(warm>.64)&(moist>.45),.42*warm+.40*moist+.10*flat+.08*access,35),
 'tea':(upland&(warm>.35)&(moist>.37),.32*bell(height,900,800)+.33*moist+.22*bell(warm,.62,.27)+.13*access,70),
 'coffee':(upland&(warm>.47)&(moist>.36),.34*bell(height,950,800)+.26*moist+.27*bell(warm,.67,.22)+.13*flat,65),
 'spices':(upland&tropical,.38*warm+.35*moist+.15*hill+.12*access,30),
 'silk':(field&(warm>.40)&(moist>.27),.30*warm+.27*moist+.23*rivernear+.20*access,3),
 'livestock':(upland&(warm>.23),.35*bell(moist,.43,.29)+.30*flat+.20*access+.15*bell(warm,.55,.40),12),
 'wool':(upland&(warm>.22)&(warm<.85),.38*bell(warm,.43,.25)+.30*bell(moist,.39,.27)+.22*flat+.10*hill,3),
 'timber':((moist>.32)&(height<2700)&(cdis>8),.38*moist+.28*bell(warm,.52,.32)+.20*hill+.14*access,45),
 'hardwood':(tropical&(moist>.44)&(height<1900)&(cdis>8),.44*warm+.40*moist+.10*flat+.06*access,22),
 'furs':((warm<.65)&(moist>.25)&(cdis>10),.45*(1-warm)+.35*moist+.20*(1-access),.035),
 'incense':((warm>.43)&(moist<.65)&(height<1800),.42*warm+.32*dry+.15*hill+.11*access,1)
}
# native biome overrides prohibit incompatible agricultural land use in rain/cloud forest unless appropriate crop.
for k in ('wheat','wine','olives','wool'):
 a,b,c=ag[k];ag[k]=(a&~rainforest&~cloud,b,c)
# mineral belts based on relief, continuity and province-approved geological endowment (not derived solely from terrain)
metal={'iron','copper','tin','gold','silver','gems','tungsten','nickel','uranium','marble'}
# draw stable continent-scale geological province prospectivity; lowland oil and coal differ
smooth=gaussian_filter(rng.random((H,W)),9);smooth=(smooth-smooth.min())/(smooth.max()-smooth.min())
coastal=np.exp(-coast/80)
geologic={
 'oil':((height<1900)&(relief<200),.34*low+.26*flat+.24*smooth+.16*coastal),
 'gas':((height<1900)&(relief<200),.34*low+.26*flat+.24*smooth+.16*coastal),
 'coal':((height<2200)&(relief<220),.35*bell(height,420,950)+.24*flat+.26*smooth+.15*hill),
 'bauxite':((warm>.51)&(height<1600)&(relief<170),.33*warm+.28*moist+.23*bell(height,350,700)+.16*smooth),
 'salt':((height<950)&(relief<120),.55*coastal+.25*dry+.20*flat),
 'phosphates':((height<1600)&(relief<180),.38*coastal+.30*smooth+.20*low+.12*dry),
 'sulfur':((height<3500),.30*hill+.34*smooth+.20*mount+.16*flat)
}
for k in metal:geologic[k]=((height<4200),.36*hill+.30*mount+.26*smooth+.08*access)
# ocean districts near coast; assign each ocean cell to nearest land cell's province, with wrap.
wide=np.concatenate((land,land,land),axis=1);_,indices=edt(~wide,return_indices=True);oi=indices[:, :, W:2*W];near_owner=owner[oi[0],oi[1]%W]
marine={'fish':((~land)&(sea_distance<60),.58*np.exp(-sea_distance/30)+.24*bell(warm,.50,.45)+.18*smooth),'pearls':((~land)&(sea_distance<25)&(warm>.60),.50*np.exp(-sea_distance/12)+.35*warm+.15*smooth)}
# choose connected resource regions by grow from terrain-ranked seeds. Fields compete for land within cell mask.
occupied=np.zeros_like(land,dtype=np.uint8)
cropkeys=set(ag)-{'livestock','wool','timber','hardwood','furs','incense'}
cell_km2=(S*atlas['km'])**2
regions=[];review=[];site_points=[]
def ringdata(m):
 # Contour is at half-cell boundary; even-odd preserves holes. pad so border cells survive.
 if not m.any():return []
 rr,cc=np.where(m);a=max(rr.min()-1,0);b=min(rr.max()+2,H);l=max(cc.min()-1,0);u=min(cc.max()+2,W)
 z=np.pad(m[a:b,l:u].astype(float),1)
 xx=(np.arange(z.shape[1])+l-.5)*S; yy=(np.arange(z.shape[0])+a-.5)*S
 fig,ax=plt.subplots();cont=ax.contour(xx,yy,z,levels=[.5]);out=[]
 for p in cont.allsegs[0]:
  if len(p)>=4:out.append(np.round(p,2).tolist())
 plt.close(fig);return out
def grow(mask,score,n):
 # deterministic contiguous expansion of highest-suitability district; use connected candidates and
 # local score around best seed, allowing several components on island groups.
 inds=np.flatnonzero(mask)
 if not len(inds):return np.zeros_like(mask)
 best=inds[np.argmax(score.flat[inds])];by,bx=np.unravel_index(best,mask.shape)
 local=score-.14*np.hypot(xs-xs[by,bx],ys-ys[by,bx])/120
 out=np.zeros_like(mask);k=min(n,len(inds));bestinds=inds[np.argpartition(local.flat[inds],-k)[-k:]]
 out.flat[bestinds]=True
 # remove isolated singleton cells if enough candidates; retained cells represent actual mask
 lab,nc=label(out);hist=np.bincount(lab.ravel());hist[0]=0
 if out.sum()>10:out=(lab>0)&(hist[lab]>1)
 return out
for s in sorted(econ['sites'],key=lambda s:(s['commodity'] not in cropkeys,-s['abundance'],s['id'])):
 code=s['commodity'];pid=s['province_id'];pidx=ids[pid];pm=owner==pidx
 if code in ag:
  hard,score,yield_per=ag[code];mask=pm&hard
  if code in cropkeys:mask &= occupied==0
  mode='agriculture' if code not in ('timber','hardwood','furs','incense') else 'forestry'
  # cap each crop footprint at 28% of province; macro districts, not exact cultivated acreage
  request=max(1,min(int(math.ceil(s['production_tonnes_year']/yield_per/cell_km2)),max(1,int(pm.sum()*.28))))
 elif code in marine:
  hard,score=marine[code];mask=hard&(near_owner==pidx);mode='marine';request=max(1,int((pm.sum()*.12+3)*(.5+s['abundance']/5)))
 elif code in geologic:
  hard,score=geologic[code];mask=pm&hard;mode='geological';request=max(2,int(pm.sum()*(.035+.026*s['abundance'])))
 else:
  review.append({'site_id':s['id'],'reason':'no suitability rule'});continue
 if not mask.any():
  review.append({'site_id':s['id'],'commodity':code,'province':s['province'],'realm':s['realm'],'reason':'No eligible grid cell under terrain/climate/land-use constraints; no marker or output invented','production_tonnes_year':s['production_tonnes_year']});continue
 selected=grow(mask,score,request)
 if not selected.any():selected.flat[np.argmax(np.where(mask,score,-1))]=True
 if code in cropkeys:occupied[selected]=1
 ys1,xs1=np.where(selected); best=np.argmax(score[selected]);y,x=ys1[best],xs1[best]
 pts=[float(xs[y,x]),float(ys[y,x])]
 # record native geometry coordinates and actual suitability evidence, score relative not physical
 region={**s,'id':'REG-'+s['id'],'source_site_id':s['id'],'kind':'resource-region','geometry_type':'multi-ring','rings':ringdata(selected),'anchor':pts,'x':pts[0],'y':pts[1],'region_class':mode,'area_km2':int(selected.sum()*cell_km2),'requested_cells':request,'actual_cells':int(selected.sum()),'estimated_relief_index':round(float(np.median(relief[selected])),1),'estimated_elevation_m_proxy':round(float(np.median(height[selected])),1) if mode!='marine' else None,'warmth_index':round(float(np.median(warm[selected])),3),'moisture_index':round(float(np.median(moist[selected])),3),'nearest_river_map_units':round(float(rdis[y,x]),1),'nearest_city_map_units':round(float(cdis[y,x]),1),'dominant_biome_proxy':collections.Counter(biome[selected]).most_common(1)[0][0] if mode!='marine' else 'Coastal waters','placement_status':'provisional terrain-screened district','area_limit_warning':bool(selected.sum()<request)}
 # Extraction/produce point: keep only geology; marine anchor itself is region. developed points not new reserve.
 if mode=='geological' and s['status']!='undeveloped':
  site_points.append({'id':'LOC-'+s['id'],'region_id':region['id'],'kind':'resource-site','commodity':code,'province_id':pid,'realm_id':s['realm_id'],'x':pts[0],'y':pts[1],'status':s['status'],'production_tonnes_year':s['production_tonnes_year']})
 if not region['rings']:raise ValueError(region['id'])
 if mode=='marine':assert not land[selected].any()
 else:assert np.all(owner[selected]==pidx)
 if code in cropkeys:assert np.all(hard[selected])
 regions.append(region)
# catalog extension stored under world; no assumptions that current app supports unknown property.
ext={'schema':'pacific-command-economic-regions/v1','source_atlas':src.name,'source_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'coordinate_system':{'map_width':3840,'map_height':2800,'horizontal_wrap':True,'grid_map_units':S,'km_per_map_unit':atlas['km']},'status':'provisional geographic placement; native editor schema not verified','methodology':{'terrain':'proxy reconstructed from source brush strokes, coastline, river distance, deterministic noise','climate':'427-cell run cadence inferred; normalized first and second climate bytes blended with latitude and river proximity; native decoding unverified','biomes':'explicit overrides respected, other biomes are qualitative proxies','regions':'polygon rings representing selected 25km grid cells, not surveyed land; output quantities unchanged, area limits flagged','geology':'approved producer province and topographic preference; actual geology must be authored independently','agriculture':'hard terrain constraints and separate crop footprints; no exact cadastral farmland','fisheries':'marine cells near coast allocated to nearest mapped province; no sovereignty implied'},'catalog':C,'regions':regions,'extraction_sites':site_points,'industries':econ['industries'],'unplaced_review':review,'legacy_unplaced_candidates':econ.get('unplaced_candidates',[]),'balances':econ['balances'],'trade_flows':econ['trade_flows']}
w['economicAtlas']=ext
output=P.parent/'Pacific Command - 1942 - Resource Regions.atlas.json'
output.write_text(json.dumps(atlas,ensure_ascii=False,separators=(',',':')))
(P/'RESOURCE_REGIONS_1942.json').write_text(json.dumps(ext,ensure_ascii=False,separators=(',',':')))
# visual QA using macro raster; actual editor remains unchanged.
import csv
with (P/'SPATIAL_REVIEW_1942.csv').open('w',newline='') as f:
 keys=list(dict.fromkeys(k for r in review for k in r)); dw=csv.DictWriter(f,keys);dw.writeheader();dw.writerows(review)
print('Regions:',len(regions),'recheck:',len(review),'site points',len(site_points),'industries',len(econ['industries']))
print('classes',collections.Counter(r['region_class'] for r in regions),'unplaced',collections.Counter(r.get('commodity','unknown') for r in review))
print('limit flags',sum(r['area_limit_warning'] for r in regions),'size',output.stat().st_size)
