"""Recount the frozen bounded source inventory without reading review text."""
from pathlib import Path
import argparse,collections,csv,hashlib,json
ROOT=Path(__file__).resolve().parents[2]
def build(output):
    src=ROOT/'project_plan/P1_sources/evidence/review_source_feasibility_2026-12-21'
    with (src/'review_inspection_inventory.csv').open() as f:reviews=list(csv.DictReader(f))
    receipt=json.loads((src/'mechanical_receipt.json').read_text())
    assert len(reviews)==receipt['selected_reviews']==60
    assert len({r['source_record_hash'] for r in reviews})==60
    assert all(r['admitted_to_training']=='False' for r in reviews)
    sites=collections.Counter(r['ppr_site_id'] for r in reviews)
    result=dict(date='2026-12-30',scope='existing owner-authorized bounded pilot; no new acquisition or inferred legal clearance',owner_authorization='retained; no repeated approval requested',inventory_verified=True,existing_review_records=60,review_candidate_counts=dict(sites),exact_dates=0,relative_only_dates=sum(r['date_kind']=='relative_only' for r in reviews),scene_verified_records=0,training_admitted_records=0,pilot_candidate_sites=15,candidates_with_review_inspection=len(sites),remaining_candidates_without_inspected_reviews=15-len(sites),independent_benchmark=False,p1_bounded_inventory='complete',G1_benchmark_source_gate='open: intended-scale source route and coherent matched yield not established',sources=[dict(source='PP release',role='image metadata and human comparisons',availability='cached metadata verified by P2/P3 run',pixel_cache='nine prior diagnostic images only; no full pixel cache',new_downloads=0),dict(source='published Philadelphia research review sample',role='review processing diagnostic inputs',available_records=60,retained_private=True,source_use_state='existing source matrix unresolved for new training corpus'),dict(source='existing Cambridge reviews',role='historical experiments; different geography',available_records=214,places=43,adopted_for_Philadelphia_benchmark=False)],provenance={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in [src/'review_inspection_inventory.csv',src/'mechanical_receipt.json',src/'source_use_matrix.json']},new_review_acquisition=0,gpu_spend=0)
    output.mkdir(parents=True,exist_ok=True);(output/'inventory.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(dict(records=60,sites=len(sites),passed=True)))
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,required=True);a=ap.parse_args();build(a.output)
