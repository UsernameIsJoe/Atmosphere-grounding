"""Independent real-output checks: provenance, grouping bounds, order and overlap.
No inference session, source collection, PP scores or model training is run here.
"""
import argparse,binascii,collections,csv,hashlib,itertools,json
from pathlib import Path
import numpy as np
from pyproj import Transformer
from dynamic_regions import region
ROOT=Path(__file__).resolve().parents[2]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def csvrows(p):
    with p.open(newline='') as f:return list(csv.DictReader(f))
def validate(output,images,features,config,pixels,owner):
    cfg=json.loads(config.read_text());summary=json.loads((output/'summary.json').read_text());manifest=json.loads(images.read_text());descriptors=json.loads(features.read_text());data=json.loads((output/'nodes.json').read_text());nodes=data['records'];ids=[r['node_id'] for r in nodes];xy=np.array([[r['x'],r['y']] for r in nodes]);v=np.array([r['features'] for r in nodes]);lookup={r['node_id']:r for r in nodes};by_image={r['image_id']:r for r in descriptors['records']}
    assert descriptors['provider']=='CPUExecutionProvider' and descriptors['telemetry_disabled_before_import']
    assert len(manifest['images'])==len(by_image)==82 and len(ids)==len(set(ids))==81
    assert np.isfinite(v).all() and (v>=0).all() and np.allclose(v.sum(axis=1),1)
    seen_images=[]
    for r in manifest['images']:
        b=(pixels/(r['image_id']+'.jpg')).read_bytes();assert hashlib.sha256(b).hexdigest()==r['sha256']==by_image[r['image_id']]['image_sha256'];assert len(b)==int(r['image_bytes']) and binascii.crc32(b)&0xffffffff==int(r['zip_crc32'],16)
    for n in nodes:
        seen_images+=n['image_ids'];expected=np.mean([by_image[i]['features'] for i in n['image_ids']],axis=0);assert np.allclose(expected,n['features'])
    assert len(seen_images)==len(set(seen_images))==82
    anchorfile=ROOT/'archive/pre_milestone_2026-11-30/visuals of steps/step2_places_table.csv';p=Transformer.from_crs(4326,cfg['metric_crs'],always_xy=True);anchors={r['place_id']:p.transform(float(r['lng']),float(r['lat'])) for r in csvrows(anchorfile)}
    saved=json.loads((output/'fixed_initial_prototypes_memberships.json').read_text());groups=saved['regions'];cases=saved['seed_cases'];present=set();fringe_entries=0
    assert len(cases)==len({c['seed_id'] for c in cases})==43
    order=np.random.default_rng(824).permutation(len(ids));order_checks=0
    for g in groups:
        member=set(g['member_ids']);assert len(member)==len(g['member_ids']) and len(member)<=cfg['maximum_coordinates'];assert not g['training_admitted'] and not g['semantic_identity_verified']
        coords=np.array([[lookup[k]['x'],lookup[k]['y']] for k in member])
        assert max((np.linalg.norm(a-b) for a,b in itertools.combinations(coords,2)),default=0)<=cfg['maximum_diameter_m']+1e-6
        assert not member&{r['node_id'] for r in g['fringe']};fringe_entries+=len(g['fringe'])
        for seed in g['seed_ids']:
            present.add(seed);point=anchors[seed];assert max(np.linalg.norm(coords-point,axis=1))<=cfg['maximum_radius_m']+1e-6
            # Full grouping recomputed with permuted actual node order.
            rr=region(point,xy[order],v[order],[ids[i] for i in order],cfg)
            assert rr['member_ids']==g['member_ids'];order_checks+=1
            eligible={ids[i] for i in range(len(ids)) if np.linalg.norm(xy[i]-point)<=cfg['maximum_radius_m']+1e-8}
            # Exact-duplicate group seed provenance can have different fringe;
            # the representative seed's fringe is independently exhaustive.
            if seed==g['seed_id']:assert member|{r['node_id'] for r in g['fringe']}==eligible
    for case in cases:
        seed=anchors[case['seed_id']];member=set(case['member_ids']);eligible={ids[i] for i in range(len(ids)) if np.linalg.norm(xy[i]-seed)<=cfg['maximum_radius_m']+1e-8}
        assert not member&{r['node_id'] for r in case['fringe']}
        assert member|{r['node_id'] for r in case['fringe']}==eligible
        assert case['iterations']<=cfg['maximum_iterations']
        rr=region(seed,xy[order],v[order],[ids[i] for i in order],cfg)
        assert rr['member_ids']==case['member_ids']
    empty=set(json.loads((output/'fixed_initial_prototypes_memberships.json').read_text())['empty_seed_ids']);assert present|empty==set(anchors) and not present&empty
    # Independent source-overlap graph and coverage-screen recount.
    records=[g for g in groups if g['engineering_coverage_screen']];remaining=set(range(len(records)));components=0
    sources=[set(g['member_ids'])|{'review:'+k for k in g['review_anchor_ids']} for g in records]
    while remaining:
        todo=[min(remaining)];components+=1
        while todo:
            i=todo.pop()
            if i not in remaining:continue
            remaining.remove(i);todo.extend(j for j in remaining if sources[i]&sources[j])
    assert components==summary['methods']['fixed_initial_prototypes']['coverage_screen_shared_source_components']
    ref=ROOT/'project_plan/P4_reviews/evidence/review_abc_refinement_2026-12-29/reference_manifest.json';assert sha(owner)==json.loads(ref.read_text())['sha256']
    receipt=dict(passed=True,source_images_hash_crc_verified=82,coordinate_alias_groups=81,source_images_counted_once=82,seed_cases_accounted=43,real_order_invariance_checks=len(cases),canonical_seed_checks=order_checks,empty_initial_seed_cases=len(empty),coverage_screen_groups=len(records),coverage_screen_overlap_components=components,fringe_entries_preserved=fringe_entries,source_owner_reference_unchanged=True,CPU_only_provider=True,real_barrier_layer_verified=False,semantic_accuracy_established=False,PP_target_inputs=0,runpod_calls=0,checks=['image and descriptor provenance','coordinate-alias pooling','all seeded cases accounted','radius/diameter/coordinate/iteration rules','order-invariance on actual nodes','fringe does not silently delete or admit sources','overlap components independently traversed','owner reference byte hash'],validator_sha256=sha(Path(__file__)),output_hashes={p.name:sha(p) for p in output.iterdir() if p.suffix=='.json' and p.name!='validation.json'})
    (output/'validation.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--images',type=Path,required=True);p.add_argument('--features',type=Path,required=True);p.add_argument('--config',type=Path,required=True);p.add_argument('--pixels',type=Path,required=True);p.add_argument('--owner-reference',type=Path,required=True);a=p.parse_args();validate(a.output,a.images,a.features,a.config,a.pixels,a.owner_reference)
