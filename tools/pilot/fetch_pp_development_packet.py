"""Fetch at most 12 preselected PP views for a development-only area packet.

Uses existing release bytes and ZIP CRCs. No reviews or image pixels are published.
"""
import argparse,csv,hashlib,json,sys,zipfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from setting_image_sample import BoundedZip,ARCHIVE_URL

def fetch(packet,index_path,output):
    data=json.loads(packet.read_text());ids=sorted({i for u in data['units'] for i in u['pp_image_ids']})
    if not 0<len(ids)<=12:raise ValueError('Packet must contain 1–12 distinct source images')
    with index_path.open() as f:index={r['image_id']:r for r in csv.DictReader(f) if r['image_id'] in ids}
    if set(index)!=set(ids):raise ValueError('Image absent from verified source index')
    output.mkdir(parents=True,exist_ok=True);rows=[];state=dict(status='selection_only',source_url=ARCHIVE_URL,selection_packet_sha256=hashlib.sha256(packet.read_bytes()).hexdigest(),image_index_sha256=hashlib.sha256(index_path.read_bytes()).hexdigest(),selected_image_ids=ids,images=rows,pixels_published=False)
    remote=None
    try:
        remote=BoundedZip(ARCHIVE_URL)
        with zipfile.ZipFile(remote) as archive:
            for iid in ids:
                row=dict(index[iid]);info=archive.getinfo(row['archive_path'])
                if info.file_size!=int(row['image_bytes']) or info.CRC!=int(row['zip_crc32'],16):raise ValueError('Source archive index changed')
                dest=output/(iid+'.jpg');b=dest.read_bytes() if dest.exists() else archive.read(info)
                import binascii
                if len(b)!=info.file_size or binascii.crc32(b)&0xffffffff!=info.CRC:raise ValueError('Image size/CRC mismatch')
                dest.write_bytes(b);row['sha256']=hashlib.sha256(b).hexdigest();rows.append(row)
        state['status']='pixels_verified'
    except Exception as exc:state['status']='fetch_incomplete';state['error']=type(exc).__name__+': '+str(exc)
    state['range_bytes_downloaded']=remote.bytes_downloaded if remote else None
    state['code_sha256']=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    (output/'image_manifest.json').write_text(json.dumps(state,indent=2)+'\n')
    print(json.dumps(dict(status=state['status'],selected=len(ids),verified=len(rows),range_bytes_downloaded=state['range_bytes_downloaded']),indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--packet',type=Path,required=True);p.add_argument('--image-index',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();fetch(a.packet,a.image_index,a.output)
