"""CPU-only, target-blind joint-location development test; no training admission.

Uses complete source review chunks, NOT validated P4 extracted statements.
Image coverage is the saved coarse proxy bank, NOT the full P5 attribute bank.
Run with ORT_DISABLE_TELEMETRY=1 python tools/locations/test_joint_pilot.py --model-cache PATH
"""
import os
os.environ['ORT_DISABLE_TELEMETRY']='1'
import argparse, collections, csv, hashlib, json, math, time
from pathlib import Path
import numpy as np
from pyproj import Transformer
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'project_plan/P2_locations/evidence/joint_cpu_2026-12-31'
OLD=ROOT/'project_plan/P2_locations/evidence/dynamic_cpu_2026-12-30/revised_v02/nodes.json'
PACKET=ROOT/'project_plan/P2_locations/evidence/cambridge_reuse_2026-12-30/development_packet.json'
REVIEWS=ROOT/'archive/pre_milestone_2026-11-30/data/processed/reviews.jsonl'
CONFIG=ROOT/'configs/locations/joint_development_v03.json'
def dump(p,v):p.write_text(json.dumps(v,indent=2,allow_nan=False)+'\n')
def unit(v):
 v=np.asarray(v,float);return v/max(np.linalg.norm(v),1e-12)
def distance(a,b):return float(np.linalg.norm(np.asarray(a['xy'])-b['xy']))
def weights(nodes,bin_m):
 # Coordinate/place IDs are already unique. Every occupied bin has equal mass.
 bins=collections.Counter((math.floor(n['xy'][0]/bin_m),math.floor(n['xy'][1]/bin_m)) for n in nodes)
 return np.array([1/(len(bins)*bins[(math.floor(n['xy'][0]/bin_m),math.floor(n['xy'][1]/bin_m))]) for n in nodes])
def profile(nodes,kind,cfg):
 ns=[n for n in nodes if n['kind']==kind and n['vector'] is not None]
 if not ns:return None
 w=weights(ns,cfg['balance_bin_m']);v=np.average([n['vector'] for n in ns],axis=0,weights=w)
 return unit(v) if kind=='review_place' else v

def compatibility(n,support,cfg,distribution):
 peers=[p for p in support if p['kind']==n['kind'] and p['vector'] is not None]
 if not peers or n['vector'] is None:return False,None
 aggregate=profile(peers,n['kind'],cfg);v=np.array(n['vector'])
 if n['kind']=='image':
  metric=lambda x:float(np.linalg.norm(np.sqrt(v)-np.sqrt(x))/np.sqrt(2))
  score=min([metric(aggregate)]+([metric(p['vector']) for p in peers] if distribution else []))
  return score<=cfg['image_hellinger_max'],score
 metric=lambda x:float(np.dot(unit(v),unit(x)))
 score=max([metric(aggregate)]+([metric(p['vector']) for p in peers] if distribution else []))
 return score>=cfg['text_cosine_min'],score

def region(seed,nodes,cfg,mode):
 pool=sorted({n['id']:n for n in nodes if distance(seed,n)<=cfg['maximum_radius_m']}.values(),key=lambda n:n['id'])
 initial=[n for n in pool if distance(seed,n)<=cfg['initial_radius_m'] and n['vector'] is not None]
 accepted={n['id']:n for n in initial};events=[]
 for step in range(cfg['maximum_iterations']):
  additions=[]
  for n in pool:
   if n['id'] in accepted or n['vector'] is None:continue
   if not accepted or min(distance(n,p) for p in accepted.values())>cfg['edge_gap_m']:continue
   if max(distance(n,p) for p in accepted.values())>cfg['maximum_diameter_m']:continue
   fixed,score=compatibility(n,initial,cfg,mode=='distribution')
   evolving,_=compatibility(n,list(accepted.values()),cfg,mode=='distribution')
   if mode=='geography' or (fixed and evolving):additions.append((n,score))
  if not additions:break
  # Canonical order and diameter checks also apply to simultaneous additions.
  for n,score in additions:
   if max(distance(n,p) for p in accepted.values())<=cfg['maximum_diameter_m']:
    accepted[n['id']]=n;events.append({'node':n['id'],'kind':n['kind'],'iteration':step+1,'reason':'geometry' if mode=='geography' else 'within_modality_similarity','score':score})
 fringe=[]
 for n in pool:
  if n['id'] in accepted:continue
  ok,score=compatibility(n,initial,cfg,mode=='distribution')
  reason='missing_representation' if n['vector'] is None else ('unconnected_or_diameter_bound' if ok else 'dissimilar_or_complementary_unresolved')
  fringe.append({'node':n['id'],'reason':reason,'initial_similarity':score})
 return {'seed':seed['id'],'initial':sorted(n['id'] for n in initial),'members':sorted(accepted),'additions':events,'fringe':fringe,'initial_weights':{k:{n['id']:float(w) for n,w in zip([p for p in initial if p['kind']==k],weights([p for p in initial if p['kind']==k],cfg['balance_bin_m']))} for k in ['image','review_place']},'initial_modality_missing':[k for k in ['image','review_place'] if not any(n['kind']==k for n in initial)]}

def source_frame():
 packet=json.loads(PACKET.read_text());wanted={(r['place_id'],r['review_index']):r['text_sha256'] for u in packet['units'] for r in u['source_reviews']};names={a['place_id']:a['name'] for u in packet['units'] for a in u['review_anchors']}
 rows=[json.loads(l) for l in REVIEWS.read_text().splitlines()];records=[];texts=[]
 for r in rows:
  key=(r['place_id'],r['review_index'])
  if key not in wanted:continue
  h=hashlib.sha256(r['text'].encode()).hexdigest();assert h==wanted[key]
  reason=None
  if r['place_id']=='ChIJ6ZPQHapw44kR0GWA414vJOI' and r['review_index']==2:reason='referent_unresolved_shopping_Time_square'
  if r['place_id']=='ChIJB6Xitahw44kR9i_MAEut2RE' and r['review_index']!=2:reason='language_pending' if r['language']!='en' else 'no_scoped_spatial_experience_for_this_test'
  rec={'place_id':key[0],'review_index':key[1],'source_sha256':h,'used':reason is None,'pending_reason':reason,'chunks':[]}
  if reason is None:
   # Exact contiguous source chunks: no paraphrase or synthetic review content.
   start=0
   while start<len(r['text']):
    end=min(start+450,len(r['text']))
    if end<len(r['text']):end=r['text'].rfind(' ',start+250,end)+1 or end
    rec['chunks'].append({'start':start,'end':end,'embedding_row':len(texts)});texts.append(r['text'][start:end]);start=end
  records.append(rec)
 assert len(records)==40
 return names,records,texts

def embed(texts,cache):
 provenance=json.loads((cache/'provenance.json').read_text())
 for filename,expected in provenance['files'].items():
  assert hashlib.sha256((cache/filename).read_bytes()).hexdigest()==expected, filename
 import onnxruntime as ort
 ort.disable_telemetry_events()
 from tokenizers import Tokenizer
 tok=Tokenizer.from_file(str(cache/'tokenizer.json'));tok.enable_truncation(max_length=256);tok.enable_padding(pad_id=0,pad_token='[PAD]')
 options=ort.SessionOptions();options.intra_op_num_threads=2
 session=ort.InferenceSession(str(cache/'model_quantized.onnx'),sess_options=options,providers=['CPUExecutionProvider']);assert session.get_providers()==['CPUExecutionProvider']
 result=[]
 for start in range(0,len(texts),8):
  batch=tok.encode_batch(texts[start:start+8]);values={'input_ids':np.array([b.ids for b in batch],dtype=np.int64),'attention_mask':np.array([b.attention_mask for b in batch],dtype=np.int64),'token_type_ids':np.array([b.type_ids for b in batch],dtype=np.int64)}
  mask=values['attention_mask'];hidden=session.run(None,{i.name:values[i.name] for i in session.get_inputs()})[0]
  assert hidden.ndim==3 and hidden.shape[-1]==384
  result.extend(unit(v) for v in (hidden*mask[:,:,None]).sum(1)/mask.sum(1)[:,None])
 return np.array(result),session.get_providers()

def main(cache):
 started=time.perf_counter();OUT.mkdir(parents=True,exist_ok=True);cfg=json.loads(CONFIG.read_text());names,records,texts=source_frame();emb,providers=embed(texts,cache)
 # Review -> establishment pooling removes review length / segment-count weight.
 byplace=collections.defaultdict(list)
 for r in records:
  if r['used']:byplace[r['place_id']].append(unit(np.mean([emb[c['embedding_row']] for c in r['chunks']],axis=0)))
 proj=Transformer.from_crs(4326,26986,always_xy=True);places=list(csv.DictReader((ROOT/'archive/pre_milestone_2026-11-30/visuals of steps/step2_places_table.csv').open()));seeds=[]
 for p in places:
  if p['place_id'] in names:
   seeds.append({'id':'r:'+p['place_id'],'kind':'review_place','name':p['name'],'xy':list(proj.transform(float(p['lng']),float(p['lat']))),'vector':unit(np.mean(byplace[p['place_id']],axis=0)).tolist() if byplace[p['place_id']] else None})
 images=[{'id':'i:'+n['node_id'],'kind':'image','xy':[n['x'],n['y']],'vector':n['features'],'image_ids':n['image_ids']} for n in json.loads(OLD.read_text())['records']]
 images=[n for n in images if any(distance(n,s)<=cfg['maximum_radius_m'] for s in seeds)];nodes=images+seeds;results={mode:[region(s,nodes,cfg,mode) for s in seeds] for mode in ['geography','mean','distribution']}
 checks={};checks['all_source_hashes_match']=True;checks['no_emotion_target_fields']=all(set(n)<= {'id','kind','xy','vector','image_ids','name'} for n in nodes)
 checks['all_initial_observations_retained']=all(set(g['initial'])<=set(g['members']) for groups in results.values() for g in groups)
 checks['modality_weight_sums']=all(abs(sum(w.values())-1)<1e-9 for groups in results.values() for g in groups for w in g['initial_weights'].values() if w)
 checks['order_invariance']=all(region(s,list(reversed(nodes)),cfg,'distribution')==g for s,g in zip(seeds,results['distribution']))
 index={n['id']:n for n in nodes};checks['bounds']=all(all(distance(index[x],s)<=cfg['maximum_radius_m']+1e-7 for x in g['members']) and all(distance(index[a],index[b])<=cfg['maximum_diameter_m']+1e-7 for a in g['members'] for b in g['members']) for s,g in zip(seeds,results['distribution']))
 checks['complete_fringe']=all(set(g['members'])|{f['node'] for f in g['fringe']}=={n['id'] for n in nodes if distance(n,s)<=cfg['maximum_radius_m']} for s,g in zip(seeds,results['distribution']))
 # Repeat actual records through source-ID deduplication, not synthetic language.
 checks['duplicate_node_invariance']=all(region(s,nodes+nodes,cfg,'distribution')==g for s,g in zip(seeds,results['distribution']))
 thresholds=[]
 for delta in [-0.05,0.05]:
  varied=dict(cfg,text_cosine_min=cfg['text_cosine_min']+delta,image_hellinger_max=cfg['image_hellinger_max']-delta)
  changed=sum(region(s,nodes,varied,'distribution')['members']!=g['members'] for s,g in zip(seeds,results['distribution']))
  thresholds.append({'text_cosine_min':varied['text_cosine_min'],'image_hellinger_max':varied['image_hellinger_max'],'changed_seed_memberships':changed})
 ablations=[]
 for kind in ['image','review_place']:
  selected=[n for n in nodes if n['kind']==kind]; replacement={a['id']:b['vector'] for a,b in zip(selected,reversed(selected))}
  shuffled=[dict(n,vector=replacement.get(n['id'],n['vector'])) for n in nodes]
  ablations.append({'permuted_channel':kind,'deterministic_permutation':'reverse channel vectors, fixed node geography','changed_seed_memberships':sum(region(s,shuffled,cfg,'distribution')['members']!=g['members'] for s,g in zip(seeds,results['distribution']))})
 sensitivity=[]
 for dx,dy in [(20,0),(-20,0),(0,20),(0,-20)]:
  for s,g in zip(seeds,results['distribution']):
   shifted=dict(s,xy=[s['xy'][0]+dx,s['xy'][1]+dy]);b=set(region(shifted,nodes,cfg,'distribution')['members']);a=set(g['members']);sensitivity.append({'seed':s['id'],'shift':[dx,dy],'jaccard':len(a&b)/len(a|b) if a|b else 1})
 summaries={}
 for mode,groups in results.items():
  summaries[mode]={'unique_groups':len({tuple(g['members']) for g in groups}),'expanded_seeds':sum(bool(g['additions']) for g in groups),'added_nodes_by_kind':dict(collections.Counter(e['kind'] for g in groups for e in g['additions'])),'fringe_assignments':sum(len(g['fringe']) for g in groups),'changed_vs_geography':sum(g['members']!=b['members'] for g,b in zip(groups,results['geography']))}
 summary={'status':'bounded development engineering test; not semantic accuracy or training admission','review_places':len(seeds),'source_reviews':len(records),'used_reviews':sum(r['used'] for r in records),'pending_reviews':sum(not r['used'] for r in records),'source_chunks':len(texts),'image_coordinates':len(images),'image_views':sum(len(n['image_ids']) for n in images),'providers':providers,'checks':checks,'methods':summaries,'jitter_mean_jaccard':float(np.mean([r['jaccard'] for r in sensitivity])),'jitter_min_jaccard':min(r['jaccard'] for r in sensitivity),'channel_permutations':ablations,'threshold_sensitivity':thresholds,'missing_initial_image_seeds':[s['name'] for s,g in zip(seeds,results['distribution']) if 'image' in g['initial_modality_missing']],'elapsed_seconds':time.perf_counter()-started,'semantic_accuracy':None,'training_admissions':0,'complementary_auto_join_enabled':False,'review_representation':'complete source context chunks; unvalidated assistant scope holds; not P4 extracted statement output','image_representation':'saved 11-category segmentation coverage proxies; not full attribute bank','threshold_selection':'predeclared engineering values; no optimization on this frame'}
 dump(OUT/'summary.json',summary);dump(OUT/'memberships.json',results);dump(OUT/'review_scope_manifest.json',records);dump(OUT/'sensitivity.json',sensitivity);dump(OUT/'nodes.json',nodes);dump(OUT/'text_model_provenance.json',json.loads((cache/'provenance.json').read_text()));dump(OUT/'source_provenance.json',{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [PACKET,REVIEWS,OLD,CONFIG]});print(json.dumps(summary,indent=2));assert all(checks.values())
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--model-cache',type=Path,required=True);main(parser.parse_args().model_cache)
