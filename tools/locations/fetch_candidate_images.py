"""Fetch only the geography-selected Cambridge PP candidate views, with bounded ranges.
No source reviews, votes or model inputs are uploaded. Existing cached JPEGs are
verified; at most 96 image IDs and four concurrent reads are allowed per run.
"""
import argparse,binascii,concurrent.futures,csv,hashlib,json,struct,sys,time,urllib.request,zipfile,zlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'tools/pilot'))
from setting_image_sample import BoundedZip,ARCHIVE_URL

def fetch(membership,image_index,output,caches):
    output.mkdir(parents=True,exist_ok=True)
    with membership.open() as f:ids=sorted({r['image_id'] for r in csv.DictReader(f) if r['radius_m']=='500'})
    if not 1<=len(ids)<=96:raise ValueError('Bounded candidate frame must have 1–96 image IDs')
    with image_index.open() as f:rows={r['image_id']:r for r in csv.DictReader(f) if r['image_id'] in ids}
    if set(rows)!=set(ids):raise ValueError('Unknown image IDs')
    def verify(b,r):return len(b)==int(r['image_bytes']) and binascii.crc32(b)&0xffffffff==int(r['zip_crc32'],16)
    ready={};missing=[]
    for iid in ids:
        r=rows[iid];p=next((d/(iid+'.jpg') for d in [output,*caches] if (d/(iid+'.jpg')).exists()),None)
        if p:
            b=p.read_bytes()
            if not verify(b,r):raise ValueError('Cached source image changed')
            (output/(iid+'.jpg')).write_bytes(b);ready[iid]=dict(r,sha256=hashlib.sha256(b).hexdigest(),cache_reused=True)
        else:missing.append(iid)
    directory_bytes=0;offsets={};errors=[]
    if missing:
        remote=BoundedZip(ARCHIVE_URL)
        with zipfile.ZipFile(remote) as archive:
            for iid in missing:
                info=archive.getinfo(rows[iid]['archive_path'])
                if info.file_size!=int(rows[iid]['image_bytes']) or info.CRC!=int(rows[iid]['zip_crc32'],16):raise ValueError('Source archive index mismatch')
                offsets[iid]=dict(offset=info.header_offset,compressed=info.compress_size,method=info.compress_type)
        directory_bytes=remote.bytes_downloaded
        def one(iid):
            r=rows[iid];z=offsets[iid];start=z['offset'];stop=start+z['compressed']+2048
            req=urllib.request.Request(ARCHIVE_URL,headers={'Range':f'bytes={start}-{stop-1}'})
            with urllib.request.urlopen(req,timeout=25) as response:
                if response.status!=206 or not response.headers.get('Content-Range','').startswith(f'bytes {start}-{stop-1}/'):raise ValueError('Unexpected ZIP range')
                raw=response.read(stop-start+1)
            if len(raw)>stop-start:raise ValueError('Oversized image range')
            h=struct.unpack('<IHHHHHIIIHH',raw[:30])
            if h[0]!=0x04034b50:raise ValueError('Invalid ZIP local header')
            p=30+h[-2]+h[-1];encoded=raw[p:p+z['compressed']]
            if z['method'] not in (0,8):raise ValueError('Unsupported ZIP compression')
            b=zlib.decompress(encoded,-15) if z['method']==8 else encoded
            if not verify(b,r):raise ValueError('Image CRC/size mismatch')
            (output/(iid+'.jpg')).write_bytes(b)
            return iid,dict(r,sha256=hashlib.sha256(b).hexdigest(),cache_reused=False,range_bytes=len(raw))
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
            jobs={pool.submit(one,i):i for i in missing}
            for job in concurrent.futures.as_completed(jobs):
                try:iid,row=job.result();ready[iid]=row
                except Exception as e:errors.append(dict(image_id=jobs[job],error=type(e).__name__+': '+str(e)))
                if len(ready)%10==0:print('Verified',len(ready),'/',len(ids),'source views',flush=True)
    manifest=dict(status='complete' if len(ready)==len(ids) else 'partial',source_url=ARCHIVE_URL,selection='all PP image IDs in existing Cambridge 500 m source-anchor crosswalk; no emotion-score selection',candidate_ids=len(ids),verified_images=len(ready),cached_images=sum(r['cache_reused'] for r in ready.values()),new_images=sum(not r['cache_reused'] for r in ready.values()),range_bytes_downloaded=directory_bytes+sum(r.get('range_bytes',0) for r in ready.values()),images=[ready[i] for i in sorted(ready)],errors=errors,code_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),review_uploads=0,runpod_calls=0,source_pixels_published=False)
    (output/'image_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');print(json.dumps({k:v for k,v in manifest.items() if k not in ('images','errors')},indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--membership',type=Path,required=True);p.add_argument('--image-index',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--cache',nargs='*',type=Path,default=[]);a=p.parse_args();fetch(a.membership,a.image_index,a.output,a.cache)
