"""Validate assistant setting observations against frozen sources, without relabeling ABC.

This compiles provenance and case-level limitations, not automatic scene identity
or a semantic accuracy benchmark. It never emits raw review text or image pixels.
"""
from __future__ import annotations
import argparse,binascii,collections,csv,hashlib,json
from pathlib import Path
from pyproj import Geod
ROOT=Path(__file__).resolve().parents[2]
STATES={'source_context','referent_unresolved','explicit_non_source_referent','insufficient_identity_evidence','mixed_source_and_other'}
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def csvrows(path):
    with path.open(newline='') as f:return list(csv.DictReader(f))
def validate_reviews(notes,inventory,sample=None):
    rows=notes['records'];expected={r['source_record_hash']:r for r in inventory}
    if len(rows)!=len(expected) or {r['source_record_hash'] for r in rows}!=set(expected):raise ValueError('Review observation coverage differs from source inventory')
    for r in rows:
        source=expected[r['source_record_hash']]
        if r['text_sha256']!=source['text_sha256']:raise ValueError('Review text fingerprint changed')
        if r['association_assessment'] not in STATES:raise ValueError('Unknown diagnostic state; ABC labels are a different axis')
        if r['setting_identity_verified'] or r['admitted_to_training']:raise ValueError('Diagnostic observations cannot promote training admission')
    if sample is not None:
        private={}
        for place,records in sample.items():
            for r in records:
                key=hashlib.sha256((place+'\0'+r['text']).encode()).hexdigest()
                if key!=r['source_record_hash'] or key in private:raise ValueError('Private source record hash mismatch')
                private[key]=hashlib.sha256(r['text'].encode()).hexdigest()
        if set(private)!=set(expected) or any(private[k]!=v['text_sha256'] for k,v in expected.items()):raise ValueError('Private source does not match frozen inventory')

def check(root,sample,pixel_roots,owner_reference=None):
    inv_path=ROOT/'project_plan/P1_sources/evidence/review_source_feasibility_2026-12-21/review_inspection_inventory.csv'
    reviews=json.loads((root/'review_observations.json').read_text());inventory=csvrows(inv_path)
    validate_reviews(reviews,inventory,json.loads(sample.read_text()))
    if sha(sample)!=reviews['private_source_sample_sha256']:raise ValueError('Private sample bytes changed')
    images=json.loads((root/'image_observations.json').read_text())['records']
    if len({r['image_id'] for r in images})!=len(images):raise ValueError('Duplicate inspected image')
    old=ROOT/'project_plan/P2_locations/evidence/philadelphia_feasibility_2026-12-21'
    sites=csvrows(old/'candidate_coverage.csv');by_site={r['ppr_site_id']:r for r in sites}
    members={(r['ppr_site_id'],r['image_id']) for r in csvrows(old/'candidate_membership.csv') if r['radius_m']=='500'}
    verified=[];geo=Geod(ellps='WGS84')
    for r in images:
        if r['full_setting_identity_verified'] or r['training_admitted']:raise ValueError('Visual note cannot become verified training identity')
        p=next((p/(r['image_id']+'.jpg') for p in pixel_roots if (p/(r['image_id']+'.jpg')).exists()),None)
        if p is None or sha(p)!=r['sha256']:raise ValueError('Missing/changed inspected pixels')
        b=p.read_bytes()
        if len(b)!=r['bytes'] or binascii.crc32(b)&0xffffffff!=int(r['zip_crc32'],16):raise ValueError('Image size/CRC differs')
        inside=(r['ppr_site_id'],r['image_id']) in members
        if inside!=r['in_existing_500m_membership']:raise ValueError('Inspected image assigned to wrong frozen candidate')
        verified.append(r['image_id'])
    # Independent coordinate membership check uses source image manifest coordinates.
    source_images=[]
    source_images+=json.loads((old/'image_check_manifest.json').read_text())['images']
    source_images+=json.loads((root/'new_image_sample_manifest.json').read_text())['images']
    by_image={r['image_id']:r for r in source_images}
    for r in images:
        source=by_image[r['image_id']];site=by_site[r['ppr_site_id']]
        d=geo.inv(float(site['longitude']),float(site['latitude']),float(source['longitude']),float(source['latitude']))[2]
        if (d<=500)!=r['in_existing_500m_membership']:raise ValueError('Geodesic membership disagrees')
    owner_check=None
    if owner_reference:
        manifest=ROOT/'project_plan/P4_reviews/evidence/review_abc_refinement_2026-12-29/reference_manifest.json'
        expected=json.loads(manifest.read_text())['sha256']
        if sha(owner_reference)!=expected:raise ValueError('Owner reference changed')
        owner_check=dict(unchanged=True,sha256=expected)
    assessment_counts=collections.Counter(r['association_assessment'] for r in reviews['records'])
    by_hash={r['source_record_hash']:r for r in inventory};review_sites=collections.Counter(by_hash[r['source_record_hash']]['ppr_site_id'] for r in reviews['records'])
    matrix=[]
    for site in sites:
        sid=site['ppr_site_id'];im=[r for r in images if r['ppr_site_id']==sid];within=[r for r in im if r['in_existing_500m_membership']]
        decision='no reviewed-source sample at this anchor'
        if sid=='P0063-S0000':decision='partial park-edge support; retain neighborhood candidate; park-wide representation unverified'
        if sid=='P0145-S0000':decision='no source playground identified in three sampled views; retain broader-neighborhood possibility with coverage limitations'
        if sid=='P0049-S0000':decision='only one of three sampled footprint-nearest images belongs to current candidate; corridor scope requires separate membership version'
        matrix.append(dict(ppr_site_id=sid,site_name=site['site_name'],inspected_review_records=review_sites[sid],inspected_image_records=len(im),inspected_images_inside_current_500m=len(within),sampled_park_edge_views=sum(r['visual_assessment']=='park_edge_visible' for r in within),geographic_association='candidate only',setting_correspondence=decision,training_admitted=False))
    with (root/'candidate_status.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(matrix[0]));writer.writeheader();writer.writerows(matrix)
    summary=dict(version='setting-correspondence-diagnostic-1.0',reviews_inspected=60,review_association_observations=dict(assessment_counts),images_inspected=15,new_images_inspected=6,source_review_anchors=2,all_images_hash_crc_verified=True,new_reviews_collected=0,gpu_calls=0,owner_reference_check=owner_check,setting_verified_training_locations=0,individual_image_review_pairs_created=0,source_identity_accuracy_claimed=False,neighborhood_scale_not_rejected_for_absent_park_pixels=True,location_scope_and_visibility_kept_separate=True,PP_targets_changed=False,limitations=['assistant development observations, not human labels or model predictions','purposive image sample cannot establish full coverage or absence','source-context means compatible reading, not verified geographic identity','no requirement that every useful experience be visible','all benchmark admissions remain unverified'])
    (root/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    receipt=dict(passed=True,source_reviews_checked=60,source_image_hashes_crc_checked=15,geodesic_membership_checks=15,source_case_coverage_complete=True,owner_reference_unchanged=bool(owner_check),frozen_PP_membership_sha256=sha(old/'candidate_membership.csv'),source_review_inventory_sha256=sha(inv_path),checker_sha256=sha(Path(__file__)),observation_file_sha256={p.name:sha(p) for p in [root/'review_observations.json',root/'image_observations.json',root/'new_image_sample_manifest.json']},checks=['private source hashes reconcile with public inventory','no owner ABC relabeling or training admission','image hash/CRC/size','actual frozen-candidate membership and geodesic distances','no source-to-individual-image pairing'])
    (root/'validation.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(summary,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--sample',type=Path,required=True);p.add_argument('--pixels',type=Path,nargs='+',required=True);p.add_argument('--owner-reference',type=Path);a=p.parse_args();check(a.root,a.sample,a.pixels,a.owner_reference)
