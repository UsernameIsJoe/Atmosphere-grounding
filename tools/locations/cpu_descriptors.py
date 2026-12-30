"""Compute disjoint semantic-region coverage on CPU; no PP emotion inputs.

Weights are separately supplied/pinned, never committed. No raw pixels are sent
to any inference service. This is a coarse P2 adapter, not a validated P5 bank.
"""
from __future__ import annotations
import argparse,hashlib,json,time,os
# Set the documented process opt-out before loading the native runtime.
os.environ["ORT_DISABLE_TELEMETRY"]="1"
from pathlib import Path
import numpy as np
from PIL import Image
import onnxruntime as ort
# Disable runtime telemetry before any session or image inference.
ort.disable_telemetry_events()
ROOT=Path(__file__).resolve().parents[2]
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def extract(manifest,pixels,model,output,cache,config):
    t=time.perf_counter();cfg=json.loads(config.read_text());source=json.loads(manifest.read_text());rows=source['images'];output.parent.mkdir(parents=True,exist_ok=True);cache.mkdir(parents=True,exist_ok=True)
    if sha(model/'model.onnx')!=cfg['model_file_sha256']:raise ValueError('Unexpected model weights')
    labels=json.loads((model/'config.json').read_text())['id2label'];pre=json.loads((model/'preprocessor_config.json').read_text());names=list(cfg['categories']);lookup={}
    for category,classes in cfg['categories'].items():
        for name in classes:
            if name in lookup:raise ValueError('Overlapping descriptor classes')
            lookup[name]=names.index(category)
    mapped=np.array([lookup.get(labels[str(i)].strip(),names.index('other')) for i in range(len(labels))])
    opt=ort.SessionOptions();opt.intra_op_num_threads=2;opt.inter_op_num_threads=1
    session=ort.InferenceSession(str(model/'model.onnx'),sess_options=opt,providers=['CPUExecutionProvider'])
    if session.get_providers()!=['CPUExecutionProvider']:raise ValueError('CPU-only provider required')
    records=[];hits=0
    for n,row in enumerate(rows,1):
        iid=row['image_id'];path=pixels/(iid+'.jpg');image_sha=sha(path)
        if image_sha!=row['sha256']:raise ValueError('Image differs from verified acquisition')
        dest=cache/(iid+'.json');record=None
        if dest.exists():
            old=json.loads(dest.read_text())
            if old['image_sha256']==image_sha and old['adapter_config_sha256']==sha(config):record=old;hits+=1
        if record is None:
            with Image.open(path) as image:
                x=np.asarray(image.convert('RGB').resize((pre['size']['width'],pre['size']['height']),Image.Resampling.BILINEAR),dtype=np.float32)*pre.get('rescale_factor',1/255)
            x=(x-np.array(pre['image_mean'],dtype=np.float32))/np.array(pre['image_std'],dtype=np.float32);x=x.transpose(2,0,1)[None]
            logits=session.run(None,{session.get_inputs()[0].name:x})[0]
            if logits.shape[1]!=len(labels) or not np.isfinite(logits).all():raise ValueError('Invalid segmentation output')
            classes=logits[0].argmax(axis=0);counts=np.bincount(mapped[classes].ravel(),minlength=len(names));vector=counts/counts.sum()
            probs=np.exp(logits[0]-logits[0].max(axis=0,keepdims=True));probs/=probs.sum(axis=0,keepdims=True)
            record=dict(image_id=iid,image_sha256=image_sha,adapter_config_sha256=sha(config),feature_order=names,features=vector.tolist(),output_cells=int(classes.size),mean_max_softmax_uncalibrated=float(probs.max(axis=0).mean()),semantic_validity='unvalidated proxy',emotion_inputs_used=False)
            dest.write_text(json.dumps(record)+'\n')
        records.append(record)
        if n%10==0:print('CPU descriptors',n,'/',len(rows),flush=True)
    output.write_text(json.dumps(dict(version=cfg['version'],model_id=cfg['model_id'],model_revision=cfg['model_revision'],model_sha256=cfg['model_file_sha256'],provider='CPUExecutionProvider',telemetry_disabled_before_import=True,feature_order=names,records=records,code_sha256=sha(Path(__file__)),config_sha256=sha(config),image_manifest_sha256=sha(manifest),elapsed_seconds=time.perf_counter()-t,cache_hits=hits,runpod_calls=0,raw_pixel_uploads=0,PP_emotion_inputs=0),indent=2)+'\n')
    print(json.dumps(dict(records=len(records),cache_hits=hits,elapsed_seconds=round(time.perf_counter()-t,2),provider='CPUExecutionProvider')))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--manifest',type=Path,required=True);p.add_argument('--pixels',type=Path,required=True);p.add_argument('--model',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--cache',type=Path,required=True);p.add_argument('--config',type=Path,default=ROOT/'configs/locations/cpu_descriptor_v1.json');a=p.parse_args();extract(a.manifest,a.pixels,a.model,a.output,a.cache,a.config)
