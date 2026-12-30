"""Target-blind CPU dynamic-location development experiment on existing sources.

Loads geography, semantic coverage and review counts only. PP ratings and raw
review text/sentiment are not supplied to the grouping algorithm. The same
coordinate pool and anchors are used for all controls.
"""
from __future__ import annotations
import argparse,collections,csv,hashlib,itertools,json,math,time
from pathlib import Path
import numpy as np
from pyproj import Transformer
from shapely.geometry import shape,LineString
from shapely.ops import transform
from dynamic_regions import region,hellinger,validate_features
ROOT=Path(__file__).resolve().parents[2]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def csvrows(p):
    with p.open(newline='') as f:return list(csv.DictReader(f))
def dump(p,x):p.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def jaccard(a,b):
    a,b=set(a),set(b)
    return len(a&b)/len(a|b) if a|b else 1.
def aggregate_nodes(manifest,features,projection):
    expected=json.loads((ROOT/'configs/locations/cpu_descriptor_v1.json').read_text());allowed=list(expected['categories'])
    if features['feature_order']!=allowed:raise ValueError('Grouping feature bank must contain only the declared physical descriptors')
    by_image={r['image_id']:r for r in features['records']}
    if len(by_image)!=len(features['records']):raise ValueError('Duplicate source image features')
    bins=collections.defaultdict(list)
    for row in manifest['images']:
        if row['image_id'] not in by_image:continue
        desc=by_image[row['image_id']]
        if desc['image_sha256']!=row['sha256'] or desc.get('emotion_inputs_used'):raise ValueError('Feature provenance/target leak')
        bins[round(float(row['latitude']),7),round(float(row['longitude']),7)].append((row,desc))
    nodes=[]
    for (lat,lon),rows in sorted(bins.items()):
        x,y=projection.transform(lon,lat);v=np.mean([r[1]['features'] for r in rows],axis=0)
        nodes.append(dict(node_id=f'{lat:.7f},{lon:.7f}',latitude=lat,longitude=lon,x=x,y=y,image_ids=sorted(r[0]['image_id'] for r in rows),features=v.tolist()))
    validate_features([r['features'] for r in nodes]);return nodes

def connected_components(groups):
    sets={i:({'i:'+x for x in g['member_ids']}|{'r:'+x for x in g['review_anchor_ids']}) for i,g in enumerate(groups)}
    todo=set(sets);out=[]
    while todo:
        queue=[min(todo)];component=[]
        while queue:
            i=queue.pop()
            if i not in todo:continue
            todo.remove(i);component.append(i);queue.extend(j for j in todo if sets[i]&sets[j])
        out.append(component)
    return out

def enrich(results,seeds,nodes,cfg,barriers):
    by_id={r['node_id']:r for r in nodes};out=[]
    for seed,raw in zip(seeds,results):
        if not raw['member_ids']:continue
        coords=np.array([[by_id[k]['x'],by_id[k]['y']] for k in raw['member_ids']]);anchor_ids=[]
        for candidate in seeds:
            point=np.array([candidate['x'],candidate['y']])
            if np.linalg.norm(point-[seed['x'],seed['y']])<=cfg['maximum_radius_m']+1e-8 and min(np.linalg.norm(coords-point,axis=1))<=cfg['review_association_gap_m']+1e-8:
                if not any(LineString([[seed['x'],seed['y']],point]).intersects(g) for g in barriers):anchor_ids.append(candidate['place_id'])
        if seed['place_id'] not in anchor_ids:anchor_ids.append(seed['place_id'])
        g=dict(raw,seed_id=seed['place_id'],seed_ids=[seed['place_id']],review_anchor_ids=sorted(anchor_ids),raw_review_count=sum(r['review_count'] for r in seeds if r['place_id'] in anchor_ids))
        g['image_ids']=sorted(i for k in raw['member_ids'] for i in by_id[k]['image_ids']);g['distinct_coordinates']=len(raw['member_ids']);g['maximum_anchor_distance_m']=float(max(np.linalg.norm(coords-[seed['x'],seed['y']],axis=1)));g['maximum_pair_distance_m']=float(max((np.linalg.norm(a-b) for a,b in itertools.combinations(coords,2)),default=0));g['engineering_coverage_screen']=g['distinct_coordinates']>=3 and len(anchor_ids)>=2 and g['raw_review_count']>=10;g['training_admitted']=False;g['semantic_identity_verified']=False
        out.append(g)
    return out

def summarize(groups,by_id,seeds,total,raw_results=None):
    # Collapse only exact image AND review membership duplicates. Preserve all
    # seed provenance. Near duplicates are reported, never silently discarded.
    raw_group_count=len(groups)
    unique={}
    for g in groups:
        key=tuple(g['member_ids']),tuple(g['review_anchor_ids'])
        if key not in unique:unique[key]=g
        else:unique[key]['seed_ids']=sorted(set(unique[key]['seed_ids']+g['seed_ids']))
    groups=list(unique.values());components=connected_components(groups);near=0
    for a,b in itertools.combinations(groups,2):
        if jaccard(a['member_ids'],b['member_ids'])>=.8:near+=1
    covered=set(k for g in groups for k in g['member_ids']);diam=[];within=[]
    for g in groups:
        coords=np.array([[by_id[k]['x'],by_id[k]['y']] for k in g['member_ids']]);diam.append(float(max((np.linalg.norm(a-b) for a,b in itertools.combinations(coords,2)),default=0)))
        v=np.array([by_id[k]['features'] for k in g['member_ids']]);within.extend(float(hellinger(a,b)) for a,b in itertools.combinations(v,2))
    summary=dict(nonempty_candidate_results_before_dedup=raw_group_count,nonempty_seed_results=None if raw_results is None else sum(bool(r['member_ids']) for r in raw_results),unique_membership_groups=len(groups),coverage_screen_groups=sum(g['engineering_coverage_screen'] for g in groups),shared_source_components=len(components),coverage_screen_shared_source_components=len(connected_components([g for g in groups if g['engineering_coverage_screen']])),largest_component_groups=max(map(len,components),default=0),near_duplicate_pairs=near,covered_coordinates=len(covered),available_coordinates=total,maximum_group_diameter_m=max(diam,default=0),mean_within_group_descriptor_distance=float(np.mean(within)) if within else None,descriptor_distance_is_in_sample=True,independent_accuracy_claimed=False,training_admitted_groups=0)
    if raw_results is not None:summary.update(seeds_with_true_expansion=sum(bool(r['added_ids']) for r in raw_results),seeds_with_true_pruning=sum(bool(r['pruned_ids']) for r in raw_results),initially_pruned_then_regrown_seeds=sum(bool(r['regrown_core_ids']) for r in raw_results),no_initial_feature_seeds=sum(r['stop']=='no_initial_observed_coordinate' for r in raw_results),stops=dict(collections.Counter(r['stop'] for r in raw_results)))
    return summary,groups

def run(manifest_path,features_path,output,config,barrier_file=None):
    t=time.perf_counter();output.mkdir(parents=True,exist_ok=True);cfg=json.loads(config.read_text());manifest=json.loads(manifest_path.read_text());features=json.loads(features_path.read_text());projection=Transformer.from_crs(4326,cfg['metric_crs'],always_xy=True);inverse=Transformer.from_crs(cfg['metric_crs'],4326,always_xy=True)
    nodes=aggregate_nodes(manifest,features,projection);ids=[r['node_id'] for r in nodes];xy=np.array([[r['x'],r['y']] for r in nodes]);vectors=np.array([r['features'] for r in nodes]);by_id={r['node_id']:r for r in nodes}
    places=csvrows(ROOT/'archive/pre_milestone_2026-11-30/visuals of steps/step2_places_table.csv');reviewfile=ROOT/'archive/pre_milestone_2026-11-30/data/processed/reviews.jsonl';counts=collections.Counter(json.loads(line)['place_id'] for line in reviewfile.read_text().splitlines());seeds=[]
    for p in sorted(places,key=lambda p:p['place_id']):
        x,y=projection.transform(float(p['lng']),float(p['lat']));seeds.append(dict(place_id=p['place_id'],x=x,y=y,review_count=counts[p['place_id']]))
    barriers=[]
    if barrier_file:
        barriers=[transform(projection.transform,shape(f['geometry'])) for f in json.loads(barrier_file.read_text())['features']]
    modes=['geometry_only','local_edge','fixed_initial_prototypes'];summaries={};results={};raws={}
    for mode in modes:
        raw=[region([s['x'],s['y']],xy,vectors,ids,cfg,barriers,mode) for s in seeds];raws[mode]=raw
        groups=enrich(raw,seeds,nodes,cfg,barriers);summaries[mode],results[mode]=summarize(groups,by_id,seeds,len(nodes),raw)
        dump(output/(mode+'_memberships.json'),dict(method=mode,config=cfg,regions=results[mode],seed_cases=[dict(seed_id=s['place_id'],**r) for s,r in zip(seeds,raw)],empty_seed_ids=[s['place_id'] for s,r in zip(seeds,raw) if not r['member_ids']],membership_geometry='coordinate support; no authoritative boundary polygon or individual review-image pairs'))
    for radius in [250,500]:
        raw=[dict(member_ids=sorted(ids[i] for i in range(len(ids)) if np.linalg.norm(xy[i]-[s['x'],s['y']])<=radius),initial_ids=[],added_ids=[],pruned_ids=[]) for s in seeds]
        groups=enrich(raw,seeds,nodes,dict(cfg,maximum_radius_m=radius),barriers);summaries['circle_'+str(radius)],_=summarize(groups,by_id,seeds,len(nodes))
    # Same descriptor/anchor/coordinate pool, selected frozen square method.
    squares=collections.defaultdict(lambda:dict(seeds=[],members=[]))
    for s in seeds:squares[math.floor(s['x']/500),math.floor(s['y']/500)]['seeds'].append(s)
    for n in nodes:
        key=math.floor(n['x']/500),math.floor(n['y']/500)
        if key in squares:squares[key]['members'].append(n['node_id'])
    grid=[]
    for key,v in sorted(squares.items()):
        if not v['members']:continue
        anchorids=sorted(s['place_id'] for s in v['seeds']);m=sorted(v['members']);grid.append(dict(seed_ids=anchorids,review_anchor_ids=anchorids,raw_review_count=sum(s['review_count'] for s in v['seeds']),member_ids=m,engineering_coverage_screen=len(m)>=3 and len(anchorids)>=2 and sum(s['review_count'] for s in v['seeds'])>=10))
    summaries['square_500_same_pool'],_=summarize(grid,by_id,seeds,len(nodes))
    baseline=raws['fixed_initial_prototypes'];sensitivity={}
    for threshold in [.35,.45]:
        changed=dict(cfg,descriptor_distance_limit=threshold);rr=[region([s['x'],s['y']],xy,vectors,ids,changed,barriers) for s in seeds];sensitivity[str(threshold)]=dict(mean_membership_jaccard=float(np.mean([jaccard(a['member_ids'],b['member_ids']) for a,b in zip(baseline,rr)])),changed_seed_memberships=sum(a['member_ids']!=b['member_ids'] for a,b in zip(baseline,rr)))
    jitter=[];nonempty_jitter=[];jitter_cases=[]
    for dx,dy in [(20,0),(-20,0),(0,20),(0,-20)]:
        rr=[region([s['x']+dx,s['y']+dy],xy,vectors,ids,cfg,barriers) for s in seeds]
        for source,a,b in zip(seeds,baseline,rr):
            score=jaccard(a['member_ids'],b['member_ids']);jitter.append(score)
            if a['member_ids'] or b['member_ids']:nonempty_jitter.append(score)
            if score<.5:jitter_cases.append(dict(seed_id=source['place_id'],dx=dx,dy=dy,membership_jaccard=score,baseline_coordinates=len(a['member_ids']),jittered_coordinates=len(b['member_ids'])))
    shuffled=[]
    for seed in [11,22,33]:
        vf=vectors[np.random.default_rng(seed).permutation(len(vectors))];rr=[region([s['x'],s['y']],xy,vf,ids,cfg,barriers) for s in seeds];shuffled.append(dict(permutation_seed=seed,changed_seed_memberships=sum(a['member_ids']!=b['member_ids'] for a,b in zip(baseline,rr)),mean_membership_jaccard=float(np.mean([jaccard(a['member_ids'],b['member_ids']) for a,b in zip(baseline,rr)]))))
    changed_local=sum(a['member_ids']!=b['member_ids'] for a,b in zip(raws['local_edge'],baseline));changed_geom=sum(a['member_ids']!=b['member_ids'] for a,b in zip(raws['geometry_only'],baseline))
    verification=dict(radius_violations=0,diameter_violations=0,iteration_limit_violations=0,disconnected_groups=0)
    for raw,s in zip(baseline,seeds):
        ix=[ids.index(k) for k in raw['member_ids']]
        verification['radius_violations']+=sum(np.linalg.norm(xy[i]-[s['x'],s['y']])>cfg['maximum_radius_m']+1e-6 for i in ix)
        verification['diameter_violations']+=sum(np.linalg.norm(xy[i]-xy[j])>cfg['maximum_diameter_m']+1e-6 for i,j in itertools.combinations(ix,2))
        verification['iteration_limit_violations']+=raw['iterations']>cfg['maximum_iterations']
        if ix:
            remaining=set(ix);todo=[ix[0]]
            while todo:
                i=todo.pop()
                if i not in remaining:continue
                remaining.remove(i);todo.extend(j for j in remaining if np.linalg.norm(xy[i]-xy[j])<=cfg['adjacency_m']+1e-8 and not any(LineString([xy[i],xy[j]]).intersects(g) for g in barriers))
            verification['disconnected_groups']+=bool(remaining)
    verification={k:int(v) for k,v in verification.items()}
    if any(verification.values()):raise ValueError('Hard grouping invariant failed: '+str(verification))
    summary=dict(version=cfg['version'],scope='development engineering test, not semantic or model accuracy',source_anchors=len(seeds),raw_source_reviews=sum(counts.values()),source_image_ids=len(manifest['images']),distinct_camera_coordinates=len(nodes),methods=summaries,descriptor_sensitive_vs_geometry_seeds=changed_geom,local_edge_vs_fixed_anchor_changed_seeds=changed_local,threshold_sensitivity=sensitivity,anchor_jitter_20m=dict(mean_membership_jaccard=float(np.mean(jitter)),minimum_membership_jaccard=float(min(jitter)),mean_excluding_empty_empty_cases=float(np.mean(nonempty_jitter)),low_overlap_cases=jitter_cases),shuffled_descriptor_controls=shuffled,hard_invariants=verification,barrier_layer='supplied' if barriers else 'not supplied; no real-world barrier validation claimed',text_descriptors_used=False,text_limitation='validated source-linked descriptive text measurements pending P4; review sentiment/ratings not supplied to grouping',semantic_validity_established=False,independent_accuracy_claimed=False,PP_emotion_or_target_inputs=0,runpod_calls=0,GPU_calls=0,raw_pixel_uploads=0,predictor_trained=False,elapsed_seconds=time.perf_counter()-t)
    dump(output/'summary.json',summary);dump(output/'nodes.json',dict(feature_order=features['feature_order'],records=nodes))
    dump(output/'manifest.json',dict(config_sha256=sha(config),features_sha256=sha(features_path),image_acquisition_manifest_sha256=sha(manifest_path),model_id=features['model_id'],model_revision=features['model_revision'],CPU_provider=features['provider'],code_sha256={str(p.relative_to(ROOT)):sha(p) for p in [Path(__file__),ROOT/'tools/locations/dynamic_regions.py',ROOT/'tools/locations/cpu_descriptors.py']},source_anchor_table_sha256=sha(ROOT/'archive/pre_milestone_2026-11-30/visuals of steps/step2_places_table.csv'),source_review_file_sha256=sha(reviewfile),no_PP_target_file_read=True))
    print(json.dumps(summary,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--images',type=Path,required=True);p.add_argument('--features',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--config',type=Path,default=ROOT/'configs/locations/dynamic_prototype_v02.json');p.add_argument('--barriers',type=Path);a=p.parse_args();run(a.images,a.features,a.output,a.config,a.barriers)
