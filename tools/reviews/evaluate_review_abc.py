#!/usr/bin/env python3
"""Versioned, fixed-source-unit A/B/C reference agreement. No quote matching."""
import argparse,collections,json
from pathlib import Path
from review_abc import VERSION,audit_fingerprint,units_from_audit,compile_labels

def evaluate(audit,predictions):
    if audit.get('processing_codebook_version')!=VERSION:raise ValueError('reference_codebook_version_mismatch')
    if predictions.get('codebook_version')!=VERSION:raise ValueError('prediction_codebook_version_mismatch')
    fingerprint=audit_fingerprint(audit)
    if predictions.get('reference_fingerprint')!=fingerprint:raise ValueError('reference_fingerprint_mismatch')
    raw=predictions.get('predictions')
    if not isinstance(raw,list):raise ValueError('invalid_prediction_pack')
    known={r['review_id'] for r in audit['records']};counts=collections.Counter(x.get('review_id') for x in raw if isinstance(x,dict) and isinstance(x.get('review_id'),str));lookup={x['review_id']:x for x in raw if isinstance(x,dict) and isinstance(x.get('review_id'),str) and counts[x['review_id']]==1};matrix=[[0]*4 for _ in range(3)];rows=[];pack_errors=[]
    for rid,count in counts.items():
        if rid not in known or count!=1:pack_errors.append(dict(review_id=rid,reason='unknown_or_duplicate_review_prediction'))
    for r in audit['records']:
        units=units_from_audit(r);pred=lookup.get(r['review_id']);body=pred.get('output') if pred else None;c=compile_labels(r,units,body);truth={o['segment_id']:o['human_label'] for o in r['human_audited_segments']}
        for u in c['units']:
            expected=truth[u['unit_id']];label=u['label'];matrix['ABC'.index(expected)]['ABC'.index(label) if label else 3]+=1;rows.append(dict(review_id=r['review_id'],unit_id=u['unit_id'],reference=expected,prediction=label,correct=label==expected))
    total=len(rows);correct=sum(x['correct'] for x in rows);a_pred=sum(row[0] for row in matrix);a_ref=sum(matrix[0]);b_ref=sum(matrix[1]);c_ref=sum(matrix[2])
    return dict(codebook_version=VERSION,reference_fingerprint=fingerprint,reference_scope='Single-owner, development-exposed human audit; not untouched independent test accuracy',reviews=len(audit['records']),source_units=total,human_reference_agreement=dict(correct=correct,total=total,rate=correct/total if total else None),matrix_rows=['A','B','C'],matrix_columns=['A','B','C','TECHNICAL_PENDING'],confusion_matrix=matrix,A_precision=matrix[0][0]/a_pred if a_pred else None,A_recall=matrix[0][0]/a_ref if a_ref else None,B_recall=matrix[1][1]/b_ref if b_ref else None,C_recall=matrix[2][2]/c_ref if c_ref else None,technical_pending=sum(row[3] for row in matrix),pack_errors=pack_errors,details=rows,claim_limits='Gate eligibility only, with fixed human units. Not unit-discovery, referent-identity, emotion or downstream-model accuracy. C is not a semantic-entailment negative. Missing labels remain technical pending; do not convert to C. Final punctuation never needs model-side reproduction because exact host unit IDs are scored.')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--reference',type=Path,required=True);p.add_argument('--predictions',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();result=evaluate(json.loads(a.reference.read_text()),json.loads(a.predictions.read_text()));a.output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k!='details'},indent=2))
