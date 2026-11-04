"""Reproduce existing classifications and add conservative river attribution.
Run from project root with rasterio, scipy, shapely, pyproj, matplotlib and numpy.
"""
import json, glob, csv, hashlib
from pathlib import Path
import numpy as np
import rasterio
from rasterio.features import rasterize, shapes
from shapely.geometry import shape, LineString, box, mapping
from shapely.ops import transform
from pyproj import Transformer
from scipy.ndimage import label
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch, Rectangle

root=Path(__file__).resolve().parents[1]
base=root/'data'
out=root/'reproduced'; out.mkdir(exist_ok=True)
tr=Transformer.from_crs(4326,32646,always_xy=True).transform
p=transform(tr,shape(json.loads((base/'osm/Sivasagar.json').read_text())[0]['geojson']))
ch=transform(tr,shape(json.loads((base/'osm/Charaideo.json').read_text())[0]['geojson']))
els=json.loads((base/'osm/rivers.json').read_text())['elements']
a={}; provenance=[]
for k,date in zip('ABCD',['2025-12-28','2026-07-03','2026-07-15','2026-07-27']):
 f=next((root/'data/raw').glob(date+'*.tiff'))
 with rasterio.open(f) as r:
  a[k]=r.read(1)
  if k=='A': T=r.transform; profile=r.profile.copy(); bounds=r.bounds
  assert r.transform==T and r.shape==a['A'].shape and r.crs.to_epsg()==32646
  provenance.append({'scene':k,'file':f.name,'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'outside_district_export_ha':p.difference(box(*r.bounds)).area/1e4})
inside=rasterize([(p,1)],out_shape=a['A'].shape,transform=T).astype(bool)
ha=abs(T.a*T.e)/1e4
water=(a['A']>0)&(a['A']<10**(-17/10))
labels,n=label(water,structure=np.ones((3,3)))
masks={}
for name in ['Dikhou','Brahmaputra']:
 with rasterio.open(base/f'masks/{name}_mask.tif') as r:
  assert r.transform==T
  masks[name]=r.read(1)==1
old=masks['Dikhou']|masks['Brahmaputra']
stats={}; guides={}
for name,way in [('Disang',225961181),('Burhi Dihing',229034221)]:
 e=next(e for e in els if e['type']=='way' and e['id']==way)
 line=transform(tr,LineString([(v['lon'],v['lat']) for v in e['geometry']])).intersection(box(*bounds))
 guides[name]=line
 seed=rasterize([(line,1)],out_shape=water.shape,transform=T,all_touched=True).astype(bool)
 ids=np.unique(labels[seed&water]);ids=ids[ids>0]
 traced=np.isin(labels,ids)&water&inside
 # Preserve original river names at confluences. New attribution is only the
 # extension beyond the already attributed union; this avoids naming the
 # connected Brahmaputra component as either tributary.
 mask=traced&~old
 assert not (mask&~water).any()
 masks[name]=mask
 stats[name]={'osm_way':way,'guide_km_inside_district':line.intersection(p).length/1000,'pixels':int(mask.sum()),'ha':float(mask.sum()*ha),'traced_including_existing_ha':float(traced.sum()*ha),'overlap_old_ha':float((traced&old).sum()*ha),'outside_A_water_pixels':int((mask&~water).sum()),'components_seeded_full_export':len(ids)}
 prof=profile.copy();prof.update(dtype='uint8',count=1,nodata=255,compress='deflate')
 with rasterio.open(out/(name.replace(' ','_')+'_mask.tif'),'w',**prof) as r:r.write(np.where(inside,mask,255).astype('uint8'),1)
 fs=[{'type':'Feature','properties':{'river':name,'osm_way':way,'threshold_db':-17,'partial_attribution':True},'geometry':g} for g,v in shapes(mask.astype('uint8'),mask=mask,transform=T) if v==1]
 (out/(name.replace(' ','_')+'_mask_UTM46N.geojson')).write_text(json.dumps({'type':'FeatureCollection','crs':{'type':'name','properties':{'name':'urn:ogc:def:crs:EPSG::32646'}},'features':fs}))
union=np.logical_or.reduce(list(masks.values()))
ext=[T.c/1000,(T.c+water.shape[1]*T.a)/1000,(T.f+water.shape[0]*T.e)/1000,T.f/1000]
def edges(ax,poly=p):
 x,y=poly.exterior.xy;ax.plot(np.array(x)/1000,np.array(y)/1000,color='#344659',lw=.7)
 ax.set_aspect('equal');ax.set_xlabel('Easting, km');ax.set_ylabel('Northing, km')
def save(fig,name):
 fig.savefig(out/(name+'.png'),dpi=180,bbox_inches='tight');fig.savefig(out/(name+'.svg'),bbox_inches='tight');plt.close(fig)
plt.rcParams.update({'font.size':10,'svg.fonttype':'none'})
db=np.full(water.shape,np.nan);db[a['A']>0]=10*np.log10(a['A'][a['A']>0])
fig,axs=plt.subplots(1,2,figsize=(12,5),layout='constrained')
for ax,(name,mask) in zip(axs,[(n,masks[n]) for n in ['Disang','Burhi Dihing']]):
 ax.imshow(db,cmap='gray',vmin=-25,vmax=-5,extent=ext,interpolation='nearest')
 rgba=np.zeros((*mask.shape,4));rgba[mask]=[1,.15,.1,1]
 ax.imshow(rgba,extent=ext,interpolation='nearest'); edges(ax)
 for g in getattr(guides[name],'geoms',[guides[name]]):
  if g.geom_type=='LineString':x,y=g.xy;ax.plot(np.array(x)/1000,np.array(y)/1000,color='#00cde0',lw=.5)
 b=guides[name].intersection(p).bounds
 ax.set_xlim(b[0]/1000-1,b[2]/1000+1);ax.set_ylim(b[1]/1000-1,b[3]/1000+1)
 ax.set_title(f'{name}: {stats[name]["ha"]:,.2f} ha newly attributed')
fig.suptitle('Added river labels from December water like pixels')
fig.legend(handles=[Patch(color='#ff2620',label='Selected December pixels'),Patch(color='#00cde0',label='OSM river guide')],loc='outside lower center',ncol=2)
save(fig,'new_river_review')
results={}
colors=['white','#dddddd','#222222','#2960ac','#e6b94e','#df383b','#61b9bf']
for k in ['C','D']:
 valid=inside&(a['A']>0)&(a['B']>0)&(a[k]>0)
 w={z:(a[z]>0)&(a[z]<10**(-17/10)) for z in ['A','B',k]}
 def classify(river):
  river=river&valid
  perm=valid&~river&w['A']&w[k];season=valid&~river&w['B']&~w['A'];flood=valid&~river&w[k]&~w['A']&~w['B']
  other=valid&~perm&~season&~flood
  return {'no_data':inside&~valid,'permanent':perm,'seasonal':season,'flood_increase':flood,'other_non_flood':other}
 prev=classify(old);now=classify(union)
 assert np.array_equal(prev['flood_increase'],now['flood_increase'])
 assert np.array_equal(prev['seasonal'],now['seasonal'])
 assert sum(int(v.sum()) for v in now.values())==int(inside.sum())
 results[k]={'old':{n:{'pixels':int(v.sum()),'ha':float(v.sum()*ha)} for n,v in prev.items()},'new':{n:{'pixels':int(v.sum()),'ha':float(v.sum()*ha)} for n,v in now.items()},'river_ha':float((union&valid).sum()*ha),'added_river_ha':float((union&~old&valid).sum()*ha)}
 cat=np.zeros(inside.shape,dtype='uint8');cat[inside]=1
 for i,n in enumerate(['no_data','permanent','seasonal','flood_increase'],2):cat[now[n]]=i
 cat[union&valid]=6
 prof=profile.copy();prof.update(dtype='uint8',count=1,nodata=0,compress='deflate')
 with rasterio.open(out/f'{k}_classification.tif','w',**prof) as r:r.write(cat,1)
 csvpath=root/'results/grids'/f'{k}_500m_cells.csv'
 cells=list(csv.DictReader(csvpath.open()))
 flagged=[c for c in cells if c.get('flagged')=='Y']
 results[k]['flagged_cells']=len(flagged)
 fig,axs=plt.subplots(1,2,figsize=(12,8),layout='constrained')
 for ax in axs:
  ax.imshow(cat,cmap=ListedColormap(colors),vmin=0,vmax=6,extent=ext,interpolation='nearest');edges(ax)
 for c in flagged:
  ex,ny=[int(x[1:]) for x in c['cell_id'].split('_')];axs[1].add_patch(Rectangle((ex/1000,ny/1000),.5,.5,fill=False,edgecolor='black',lw=.45))
 axs[0].set_title('Each pixel assigned one category');axs[1].set_title('Black outlines: places to investigate')
 fig.suptitle(f'{"15" if k=="C" else "27"} July 2026: possible new water beyond December and 3 July\nFour partial river attribution masks, threshold below −17 dB')
 names=['Other classified ground','Missing a required reading','Water like in December and this date','Already water like on 3 July, outside December','Possible new water on this date','December water linked to rivers']
 fig.legend(handles=[Patch(color=co,label=na) for co,na in zip(colors[1:],names)],loc='outside lower center',ncol=2,fontsize=9)
 save(fig,f'{k}_classification')
 # Vector layers allow GIS editing without reconstructing the raster map.
 fs=[{'type':'Feature','properties':{'class_code':int(v),'class_name':names[int(v)-1]},'geometry':g} for g,v in shapes(cat,mask=inside,transform=T)]
 (out/f'{k}_classification_UTM46N.geojson').write_text(json.dumps({'type':'FeatureCollection','crs':{'type':'name','properties':{'name':'urn:ogc:def:crs:EPSG::32646'}},'features':fs}))

# Correct the obsolete coverage diagnostic using the later, complete exports.
fig,ax=plt.subplots(figsize=(6,5),layout='constrained')
for poly,col,name in [(ch,'#ddc5ba','Charaideo, excluded'),(p,'#bdd4e3','Sivasagar, included')]:
 x,y=poly.exterior.xy;ax.fill(np.array(x)/1000,np.array(y)/1000,color=col,label=name);edges(ax,poly)
x,y=box(*bounds).exterior.xy;ax.plot(np.array(x)/1000,np.array(y)/1000,'--',color='#146fb4',label='Current four image export extent')
ax.legend(loc='lower left',fontsize=8);ax.set_title('Current exports cover the district outline\nMissing readings still remain inside the images')
save(fig,'coverage_current')

# Histogram computed on current D export, not the older clipped export.
v=10*np.log10(a['D'][inside&(a['D']>0)])
histstats=[]
for nb in [256,512,1024]:
 h,e=np.histogram(v,bins=nb);m=(e[:-1]+e[1:])/2;w=np.cumsum(h);z=h.sum()-w;a0=np.cumsum(h*m);a1=(h*m).sum()-a0
 score=w*z*(np.divide(a0,w,out=np.zeros_like(a0),where=w>0)-np.divide(a1,z,out=np.zeros_like(a1),where=z>0))**2
 otsu=float(e[np.argmax(score)+1]);cand=np.where((m>=-19)&(m<=-15))[0];valley=float(m[cand[np.argmin(h[cand])]])
 histstats.append({'bins':nb,'min_db':float(e[0]),'max_db':float(e[-1]),'width_db':float((e[-1]-e[0])/nb),'otsu_db':otsu,'local_minimum_in_minus19_to_minus15_db':valley})
 if nb==512:
  fig,ax=plt.subplots(figsize=(7,4.3),layout='constrained');ax.stairs(h,e,color='#244967');ax.axvline(-17,color='#1c807e',label='Main rule: −17 dB');ax.axvline(otsu,color='#b93240',label=f'Automatic Otsu suggestion: {otsu:.2f} dB')
  ax.set_xlim(-35,10);ax.set_xlabel('Radar return strength (backscatter), dB');ax.set_ylabel('Pixels in each small value group');ax.set_title('27 July radar values, current district coverage');ax.legend(fontsize=8)
  save(fig,'histogram_current')
  with (out/'histogram_512.csv').open('w') as f:
   cw=csv.writer(f);cw.writerow(['lower_db','upper_db','centre_db','pixel_count']);cw.writerows(zip(e[:-1],e[1:],m,h))
summary={'input_files':provenance,'pixel_area_ha':ha,'district_raster_ha':float(inside.sum()*ha),'district_polygon_ha':p.area/1e4,'new_masks':stats,'new_masks_overlap_ha':float((masks['Disang']&masks['Burhi Dihing']).sum()*ha),'results':results,'histograms':histstats,'method':'New masks: full-export eight-neighbour December connectivity seeded by retained OSM ways, then clipped to district. Old masks unchanged. No buffer, dilation or gap filling.'}
rr,cc=np.where(inside);xs=T.c+(cc+.5)*T.a;ys=T.f+(rr+.5)*T.e
keys=np.floor(xs/500).astype('int64')*100000+np.floor(ys/500).astype('int64');uk,inv=np.unique(keys,return_inverse=True)
cell_rows=list(csv.DictReader((root/'results/grids/D_500m_cells.csv').open()))
allowed={tuple(int(x[1:]) for x in c['cell_id'].split('_')):c['eligible']=='True' and c['dropped_missing']=='False' for c in cell_rows}
eligible=np.array([allowed.get((int(k//100000)*500,int(k%100000)*500),False) for k in uk])
valid=inside&(a['A']>0)&(a['B']>0)&(a['D']>0);vc=np.bincount(inv,weights=valid[inside]);summary['sensitivity']=[]
for th in [-18,-17,-16,-15,histstats[1]['otsu_db']]:
 w={k:(a[k]>0)&(a[k]<10**(th/10)) for k in 'ABD'}
 f=valid&~union&w['D']&~w['A']&~w['B'];fc=np.bincount(inv,weights=f[inside]);count=int((eligible&(vc>0)&(fc>vc*.5)).sum())
 summary['sensitivity'].append({'threshold_db':th,'candidate_ha':float(f.sum()*ha),'flagged_cells':count,'flagged_ha':count*25})
(out/'update_summary.json').write_text(json.dumps(summary,indent=2))
(out/'update_summary.json').write_text(json.dumps(summary,indent=2))
# Native slide map inputs, preserving classified pixel edges and river vectors.
slides={'boundary':mapping(p),'charaideo':mapping(ch),'extent':mapping(box(*bounds)),'bounds':list(p.bounds),'rivers':{},'flags':{}}
for name,mask in masks.items():
 slides['rivers'][name]=[g for g,v in shapes(mask.astype('uint8'),mask=mask,transform=T) if v==1]
for k in ['C','D']:
 cp=root/'results/grids'/f'{k}_500m_cells.csv'
 slides['flags'][k]=[[int(x[1:]) for x in c['cell_id'].split('_')] for c in csv.DictReader(cp.open()) if c.get('flagged')=='Y']
(out/'slide_vectors.json').write_text(json.dumps(slides))
print(json.dumps(summary,indent=2))
