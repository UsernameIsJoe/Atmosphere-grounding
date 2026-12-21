#!/usr/bin/env python3
"""Philadelphia engineering feasibility, not review matching or model validation.

Requires numpy, shapely >=2 and pyproj. Source metadata comes from fetch_metadata.py.
See evidence/placepulse/philadelphia_feasibility_2026-12-21/README.md.
"""
from pathlib import Path
import csv,json,hashlib,collections,itertools,argparse
import numpy as np
import shapely
from shapely.geometry import shape,Point
from shapely.ops import transform
from pyproj import Transformer,Geod
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--metadata',type=Path,required=True)
parser.add_argument('--parks',type=Path,required=True)
parser.add_argument('--output',type=Path,required=True)
args=parser.parse_args()
RAW=args.metadata;OUT=args.output;OUT.mkdir(parents=True,exist_ok=True)
def tsv(name):
 with (RAW/name).open(encoding='utf-8-sig',newline='') as f:yield from csv.DictReader(f,delimiter='\t')
loc={r['_id']:r for r in tsv('locations.tsv')}
city=next(r['_id'] for r in tsv('places.tsv') if r['place_name']=='Philadelphia')
allcity=[r for r in loc.values() if r['place_id']==city]
# Image availability must be confirmed from the release index, not inferred from metadata.
with (RAW/'image_index.csv').open() as f:image_index={r['image_id']:r for r in csv.DictReader(f)}
images=sorted([r for r in allcity if r['_id'] in image_index],key=lambda r:r['_id'])
proj=Transformer.from_crs(4326,26918,always_xy=True)
coords=np.array([[float(r['loc.1']),float(r['loc.0'])] for r in images]);xx,yy=proj.transform(coords[:,0],coords[:,1]);points=shapely.points(xx,yy)
geom=json.loads(args.parks.read_text())
parks=[]
for feature in geom['features']:
 if feature['geometry'] is None:continue
 g=transform(proj.transform,shape(feature['geometry']))
 if not g.is_valid:g=shapely.make_valid(g)
 if g.is_empty:continue
 p=feature['properties'];parks.append((p,g,g.centroid))
centers={}
for window,match in [('Center_City','Rittenhouse Square'),('West_Philadelphia','Clarence H Clark Park')]:
 center=next(c for p,g,c in parks if p.get('site_name')==match)
 centers[window]=center
base=[]
for p,g,c in parks:
 window=next((w for w,cen in centers.items() if abs(c.x-cen.x)<=1000 and abs(c.y-cen.y)<=1000),None)
 if not window or p.get('nested')!='N':continue
 if p.get('property_classification') not in ['PARK','MANAGED_SITE','PATHWAY']:continue
 if p.get('ppr_use')=='OPERATIONS':continue
 if (p.get('acreage') or 0)>30:continue
 # Sample is chosen by stable source ID hash, never emotion scores or PP yield.
 base.append((window,p,g,c))
sample=[]
for w in centers:
 candidates=[x for x in base if x[0]==w]
 candidates.sort(key=lambda x:hashlib.sha256(('philly-feasibility-v1:'+str(x[1]['ppr_site_id'])).encode()).hexdigest())
 sample.extend(candidates[:10])
ORDER=['safe','lively','beautiful','wealthy','boring','depressing']
QUESTIONS={'safer':'safe','livelier':'lively','more beautiful':'beautiful','wealthier':'wealthy','more boring':'boring','more depressing':'depressing'}
study={r['_id']:QUESTIONS[r['study_question']] for r in tsv('studies.tsv')}
counts=collections.Counter();accepted=collections.Counter();within=collections.Counter();cross=collections.Counter();excluded=collections.Counter()
for r in tsv('votes.tsv'):
 l,rt,sid,ch=r['left'],r['right'],r['study_id'],r['choice']
 if sid not in study or ch not in ['left','right','equal'] or l==rt or l not in loc or rt not in loc or l not in image_index or rt not in image_index:
  excluded['invalid_or_missing_image']+=1;continue
 e=study[sid];accepted[e]+=1
 lp=loc[l]['place_id']==city;rp=loc[rt]['place_id']==city
 if lp:counts[l,e]+=1
 if rp:counts[rt,e]+=1
 if lp and rp:within[e]+=1
 elif lp or rp:cross[e]+=1
members={};rows=[]
for w,p,g,c in sample:
 d=np.sqrt((xx-c.x)**2+(yy-c.y)**2)
 dist=shapely.distance(points,g)
 row={'window':w,'ppr_site_id':p['ppr_site_id'],'site_name':p['site_name'],'classification':p.get('property_classification'),'use':p.get('ppr_use'),'acres':p.get('acreage')}
 lon,lat=Transformer.from_crs(26918,4326,always_xy=True).transform(c.x,c.y);row.update(latitude=lat,longitude=lon)
 for radius in [250,500]:
  idx=np.flatnonzero(d<=radius).tolist();ids=[images[i]['_id'] for i in idx]
  unique={(images[i]['loc.0'],images[i]['loc.1']) for i in idx}
  row[f'coordinates_{radius}m']=len(unique)
  row[f'images_{radius}m']=len(ids)
  row[f'primary3_observed_coordinates_{radius}m']=len({(loc[i]['loc.0'],loc[i]['loc.1']) for i in ids if all(counts[i,e]>0 for e in ORDER[:3])})
  row[f'all6_observed_coordinates_{radius}m']=len({(loc[i]['loc.0'],loc[i]['loc.1']) for i in ids if all(counts[i,e]>0 for e in ORDER)})
  members[p['ppr_site_id'],radius]=set(ids)
 row['nearest_coordinate_to_footprint_m']=float(np.min(dist))
 row['nearest_coordinate_to_centroid_m']=float(np.min(d))
 row['coordinates_inside_footprint']=len({(images[i]['loc.0'],images[i]['loc.1']) for i in np.flatnonzero(shapely.covers(g,points))})
 row['coordinates_within_50m_of_footprint']=len({(images[i]['loc.0'],images[i]['loc.1']) for i in np.flatnonzero(dist<=50)})
 for e in ORDER:row[f'accepted_vote_appearances_{e}_500m']=sum(counts[i,e] for i in members[p['ppr_site_id'],500])
 rows.append(row)
with (OUT/'candidate_coverage.csv').open('w',newline='') as f:
 wr=csv.DictWriter(f,fieldnames=list(rows[0]));wr.writeheader();wr.writerows(rows)
with (OUT/'candidate_membership.csv').open('w',newline='') as f:
 wr=csv.writer(f);wr.writerow(['ppr_site_id','radius_m','image_id','latitude','longitude'])
 for (site,radius),ids in sorted(members.items()):
  for iid in sorted(ids):wr.writerow([site,radius,iid,loc[iid]['loc.0'],loc[iid]['loc.1']])
# Connected components from shared images; cross-window sharing is an explicit failure.
def components(radius):
 adj={r['ppr_site_id']:set() for r in rows};shared=[]
 for a,b in itertools.combinations(rows,2):
  n=len(members[a['ppr_site_id'],radius]&members[b['ppr_site_id'],radius])
  if n:adj[a['ppr_site_id']].add(b['ppr_site_id']);adj[b['ppr_site_id']].add(a['ppr_site_id']);shared.append({'a':a['ppr_site_id'],'b':b['ppr_site_id'],'shared_images':n,'cross_window':a['window']!=b['window']})
 seen=set();groups=[]
 for start in adj:
  if start in seen:continue
  stack=[start];group=[];seen.add(start)
  while stack:
   a=stack.pop();group.append(a)
   for b in adj[a]-seen:seen.add(b);stack.append(b)
  groups.append(sorted(group))
 return {'components':groups,'component_count':len(groups),'largest_component_size':max(map(len,groups)),'pairs':shared,'cross_window_pairs':sum(p['cross_window'] for p in shared)}
coverage={}
for e in ORDER:
 arr=[counts[r['_id'],e] for r in images]
 coverage[e]={'images_observed':sum(n>0 for n in arr),'median_appearances':float(np.median(arr)),'within_city_comparisons':within[e],'cross_city_comparisons_involving_city':cross[e]}
summary={'status':'coordinate/footprint/vote-coverage feasibility only; no reviews or perception validation','city':'Philadelphia','metadata_records':len(allcity),'available_images':len(images),'distinct_coordinates':len(set(map(tuple,coords))),'candidate_frame_size':len(base),'candidate_count':len(rows),'per_window':dict(collections.Counter(r['window'] for r in rows)),'sampling':'top 10 stable ID hashes per window, no emotion or image-yield selection','window_size_m':2000,'window_center_sources':{'Center_City':'Rittenhouse Square','West_Philadelphia':'Clarence H Clark Park'},'vote_coverage':coverage,'accepted_global_comparisons':dict(accepted),'excluded_global_comparisons':dict(excluded),'overlap':{str(r):components(r) for r in [250,500]},'candidate_counts':{str(rad):{'at_least3_coordinates':sum(r[f'coordinates_{rad}m']>=3 for r in rows),'at_least3_all6_observed_coordinates':sum(r[f'all6_observed_coordinates_{rad}m']>=3 for r in rows)} for rad in [250,500]},'footprint':{'zero_coordinates_inside':sum(r['coordinates_inside_footprint']==0 for r in rows),'fewer_than3_coordinates_within50m':sum(r['coordinates_within_50m_of_footprint']<3 for r in rows)},'geometry_runtime':{'shapely':shapely.__version__,'projected_crs':'EPSG:26918'},'limitations':['PPR boundary is not a Google review footprint','coordinate proximity does not show camera direction/visible park','metadata capture dates unknown','observed vote count does not establish precise target','no final split or benchmark ratings fitted','no review eligibility, rights, language or yield measured']}
(OUT/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps({k:v for k,v in summary.items() if k not in ['overlap','vote_coverage']},indent=2));print('OVERLAP',[(r,summary['overlap'][str(r)]['component_count'],summary['overlap'][str(r)]['largest_component_size']) for r in [250,500]])
print('CANDIDATES',[(r['site_name'],r['coordinates_250m'],r['coordinates_500m'],r['coordinates_within_50m_of_footprint']) for r in rows])

# Independent ellipsoidal distances verify every projected circle membership.
geod=Geod(ellps='WGS84');mismatches=[]
for row in rows:
 for radius in [250,500]:
  expected={image['_id'] for image in images if geod.inv(row['longitude'],row['latitude'],float(image['loc.1']),float(image['loc.0']))[2]<=radius}
  actual=members[row['ppr_site_id'],radius]
  if expected!=actual:mismatches.append({'site':row['ppr_site_id'],'radius':radius,'symmetric_difference':len(expected^actual)})
extra={}
for radius in [250,500]:
 coordsets={r['ppr_site_id']:{(float(loc[i]['loc.0']),float(loc[i]['loc.1'])) for i in members[r['ppr_site_id'],radius]} for r in rows}
 extra[str(radius)]=sum(bool(coordsets[a]&coordsets[b]) and not bool(members[a,radius]&members[b,radius]) for a,b in itertools.combinations(coordsets,2))
verification={'independent_geodesic_membership_checks':len(rows)*2,'mismatches':mismatches,'coordinate_overlap_extra_pairs':extra}
(OUT/'verification.json').write_text(json.dumps(verification,indent=2)+'\n')
if mismatches:raise ValueError('Projected versus geodesic membership disagreement: review before reporting')
