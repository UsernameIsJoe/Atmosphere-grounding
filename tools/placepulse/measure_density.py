import argparse,csv,json,hashlib
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
R=6371008.8
parser=argparse.ArgumentParser(description='Measure spacing of available Place Pulse image coordinates.')
parser.add_argument('image_manifest',type=Path,help='CSV columns: latitude, longitude, city; one row per available image')
parser.add_argument('--output',type=Path,required=True)
args=parser.parse_args()
source=args.image_manifest
rows=list(csv.DictReader(source.open()))
xy=np.array([(float(r['latitude']),float(r['longitude'])) for r in rows])
coords,idx=np.unique(xy,axis=0,return_index=True)
cities=np.array([rows[i]['city'] for i in idx])
def sphere(x):
 a,b=np.deg2rad(x).T
 return np.column_stack([np.cos(a)*np.cos(b),np.cos(a)*np.sin(b),np.sin(a)])
xyz=sphere(coords); tree=cKDTree(xyz)
d,ind=tree.query(xyz,k=6)
metres=2*R*np.arcsin(np.minimum(d/2,1)); nn=metres[:,1]
radii=[50,100,200,250,500]
counts={r:tree.query_ball_point(xyz,2*np.sin(r/(2*R)),return_length=True)-1 for r in radii}
# Independent great-circle nearest-distance verification on 100 sampled anchors.
for i in np.random.default_rng(0).choice(len(coords),100,replace=False):
 a,b=np.deg2rad(coords).T; a0,b0=np.deg2rad(coords[i])
 h=np.sin((a-a0)/2)**2+np.cos(a)*np.cos(a0)*np.sin((b-b0)/2)**2
 dist=2*R*np.arcsin(np.sqrt(np.clip(h,0,1)));dist[i]=np.inf
 assert abs(dist.min()-nn[i])<1e-5

def stats(mask):
 n=nn[mask]
 return {'unique_coordinates':int(mask.sum()),'nearest_m_quantiles':dict(zip(['p10','p25','p50','p75','p90','p95'],map(float,np.quantile(n,[.1,.25,.5,.75,.9,.95])))),
 'fifth_nearest_m_median':float(np.median(metres[mask,5])),
 'radii_m':{r:{'pct_with_other_coordinate':float(np.mean(counts[r][mask]>=1)*100),'pct_with_at_least_4_other_coordinates':float(np.mean(counts[r][mask]>=4)*100),'median_other_coordinates':float(np.median(counts[r][mask])),'mean_other_coordinates':float(np.mean(counts[r][mask])),'p90_other_coordinates':float(np.quantile(counts[r][mask],.9))} for r in radii}}
out={'input':'ZIP image-index manifest joined to release metadata; available image records only','input_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'images':len(rows),'unique_coordinates':len(coords),'method':'Spherical straight-line distances, Earth radius 6371008.8m; exact duplicate coordinates collapsed. Radius counts exclude the anchor. Global summary is coordinate-weighted. 100 nearest distances independently checked with haversine. Not a POI/review coverage survey.','global':stats(np.ones(len(coords),dtype=bool)),'cities':{c:stats(cities==c) for c in sorted(set(cities))}}
args.output.write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({k:v for k,v in out.items() if k!='cities'},indent=2))
for c,s in out['cities'].items():
 print(c,s['unique_coordinates'],round(s['nearest_m_quantiles']['p50'],1),round(s['radii_m'][100]['pct_with_other_coordinate'],1),round(s['radii_m'][250]['median_other_coordinates'],1))
