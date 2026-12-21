import urllib.request,urllib.parse,json,hashlib
from pathlib import Path
import argparse
parser=argparse.ArgumentParser(description="Fetch official Philadelphia PPR property footprints")
parser.add_argument("output",type=Path)
args=parser.parse_args()
base='https://services.arcgis.com/fLeGjb7u4uXqeF9q/arcgis/rest/services/PPR_Properties/FeatureServer/0/query'
params={'where':'1=1','outFields':'objectid,site_name,park_name,label,property_classification,ppr_use,acreage,nested,ppr_site_id','returnGeometry':'true','outSR':'4326','f':'geojson','resultRecordCount':2000}
url=base+'?'+urllib.parse.urlencode(params)
with urllib.request.urlopen(url,timeout=45) as r: raw=r.read()
d=json.loads(raw)
if 'features' not in d:raise ValueError(d)
if d.get('exceededTransferLimit'):raise ValueError('Truncated source')
p=args.output
p.mkdir(parents=True,exist_ok=True)
(p/'ppr_properties.geojson').write_bytes(raw)
(p/'ppr_source.json').write_text(json.dumps({'url':url,'sha256':hashlib.sha256(raw).hexdigest(),'features':len(d['features'])},indent=2))
print('PPR features',len(d['features']),'bytes',len(raw),flush=True)
print([(x['properties']['site_name'],x['properties']['acreage']) for x in d['features'] if any(y in (x['properties'].get('site_name') or '').lower() for y in ['rittenhouse','clark park','fitler','dickinson','columbus','franklin square'])])
