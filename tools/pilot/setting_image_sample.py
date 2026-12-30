"""Bounded setting diagnostic: deterministic nearest-footprint image selection.

Default writes an inspect-only plan. --fetch retrieves only the six selected
original PP JPEGs with verified ZIP headers, sizes and CRCs; never the full ZIP.
No review acquisition, PP outcome selection, GPU or model inference.
"""
from __future__ import annotations
import argparse,binascii,csv,hashlib,json,struct,sys,urllib.request,zipfile,zlib
from pathlib import Path
import numpy as np
import shapely
from shapely.geometry import shape
from shapely.ops import transform
from pyproj import Transformer
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'tools/placepulse'))
from fetch_metadata import RangeZip,ARCHIVE_URL
SITES=['48th and Woodland Playground','Schuylkill Banks']
class BoundedZip(RangeZip):
    def request(self,value):
        response=urllib.request.urlopen(urllib.request.Request(self.url,headers={'Range':value}),timeout=20)
        if response.status!=206:
            response.close();raise ValueError('Range request ignored; refusing full ZIP')
        length=int(response.headers.get('Content-Length','0'))
        if not 0<length<=32*1024*1024:
            response.close();raise ValueError('Range length unavailable or over bound')
        return response

def plan(metadata,parks,output,fetch=False):
    output.mkdir(parents=True,exist_ok=True)
    with (metadata/'image_index.csv').open() as f:images=[r for r in csv.DictReader(f) if r['city_filename']=='Philadelphia']
    proj=Transformer.from_crs(4326,26918,always_xy=True)
    x,y=proj.transform([float(r['longitude']) for r in images],[float(r['latitude']) for r in images]);points=shapely.points(x,y)
    geometries=json.loads(parks.read_text())['features'];chosen=[]
    for name in SITES:
        source=next(f for f in geometries if f['properties']['site_name']==name)
        geom=transform(proj.transform,shape(source['geometry']))
        if not geom.is_valid:geom=shapely.make_valid(geom)
        dist=shapely.distance(points,geom);ordered=sorted(range(len(images)),key=lambda i:(dist[i],images[i]['image_id']))
        seen=set()
        for i in ordered:
            row=images[i];coord=round(float(row['latitude']),7),round(float(row['longitude']),7)
            if coord in seen:continue
            seen.add(coord);chosen.append(dict(site_name=name,distance_to_footprint_m=float(dist[i]),**row))
            if len(seen)==3:break
    state=dict(status='selection_only',selection='three nearest distinct coordinates to each of two predeclared named footprints; diagnostic, not representative',sites=SITES,images=chosen,source_url=ARCHIVE_URL,source_geometries_sha256=hashlib.sha256(parks.read_bytes()).hexdigest(),image_index_sha256=hashlib.sha256((metadata/'image_index.csv').read_bytes()).hexdigest(),pixels_published=False)
    target=output/'image_sample_manifest.json';target.write_text(json.dumps(state,indent=2)+'\n')
    if fetch:
        remote=None
        try:
            remote=BoundedZip(ARCHIVE_URL)
            with zipfile.ZipFile(remote) as archive:
                index={i.filename:i for i in archive.infolist()}
                for row in chosen:
                    info=index[row['archive_path']];dest=output/(row['image_id']+'.jpg')
                    if info.file_size!=int(row['image_bytes']) or info.CRC!=int(row['zip_crc32'],16):raise ValueError('ZIP index differs from source manifest')
                    if not dest.exists():
                        start=info.header_offset;end=start+info.compress_size+2048
                        with remote.request(f'bytes={start}-{end-1}') as response:
                            if not response.headers.get('Content-Range','').startswith(f'bytes {start}-{end-1}/'):raise ValueError('Unexpected content range')
                            raw=response.read(end-start+1)
                        if len(raw)>end-start:raise ValueError('Oversized range response')
                        remote.bytes_downloaded+=len(raw)
                        header=struct.unpack('<IHHHHHIIIHH',raw[:30])
                        if header[0]!=0x04034b50:raise ValueError('ZIP local header missing')
                        offset=30+header[-2]+header[-1];encoded=raw[offset:offset+info.compress_size]
                        if info.compress_type not in (0,8):raise ValueError('Unsupported compression')
                        data=zlib.decompress(encoded,-15) if info.compress_type==8 else encoded
                        if len(data)!=info.file_size or binascii.crc32(data)&0xffffffff!=info.CRC:raise ValueError('Image CRC/size mismatch')
                        dest.write_bytes(data)
                    data=dest.read_bytes()
                    if len(data)!=int(row['image_bytes']) or binascii.crc32(data)&0xffffffff!=int(row['zip_crc32'],16):raise ValueError('Cached image mismatch')
                    row['sha256']=hashlib.sha256(data).hexdigest();row['local_file']=dest.name
            state['status']='pixels_verified'
        except Exception as exc:
            state['status']='fetch_incomplete';state['fetch_error']=type(exc).__name__+': '+str(exc)
        state['range_bytes_downloaded']=remote.bytes_downloaded if remote else None
        target.write_text(json.dumps(state,indent=2)+'\n')
    print(json.dumps(dict(status=state['status'],selected_images=len(chosen),verified_images=sum('sha256' in r for r in chosen),nearest_distances={name:[round(r['distance_to_footprint_m'],2) for r in chosen if r['site_name']==name] for name in SITES}),indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--metadata',type=Path,required=True);p.add_argument('--parks',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--fetch',action='store_true');a=p.parse_args();plan(a.metadata,a.parks,a.output,a.fetch)
