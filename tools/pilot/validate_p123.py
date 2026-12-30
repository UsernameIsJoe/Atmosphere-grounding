"""Independently recount private ledgers and verify masks, joins and source isolation."""
import argparse,collections,csv,json,math,hashlib
from pathlib import Path

def records(path):
    with path.open() as f:
        for line in f:yield json.loads(line)
def csvrows(path):
    with path.open(newline='') as f:return list(csv.DictReader(f))
def check(output):
    manifest=json.loads((output/'manifest.json').read_text());summary=json.loads((output/'summary.json').read_text());parts={};counts={};total=0;seen=bytearray(summary['source_rows']+1)
    focus={r['image_id'] for r in csvrows(output/'candidate_split_membership.csv')};focus_counts=collections.Counter()
    for role in ['train','evaluation','excluded']:
        path=output/f'{role}_votes.jsonl';h=hashlib.sha256()
        with path.open('rb') as f:
            for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
        assert h.hexdigest()==manifest['private_ledgers'][role]['sha256']
        c=collections.Counter();endpoints=set();last=0
        for row in records(path):
            assert row['source_row']>last;last=row['source_row'];assert 0<last<=summary['source_rows'];assert not seen[last];seen[last]=1;total+=1;c[row['dimension']]+=1
            if role!='excluded':
                assert not row['reasons'];assert row['choice'] in ['left','right','equal'];assert row['left']!=row['right'];endpoints.update([row['left'],row['right']])
                for iid in [row['left'],row['right']]:
                    if iid in focus:focus_counts[role,iid,row['dimension']]+=1
        assert sum(c.values())==manifest['private_ledgers'][role]['rows'];parts[role]=endpoints;counts[role]=c
    assert total==summary['source_rows']
    assert not parts['train']&parts['evaluation']
    for emotion,routes in summary['vote_routes'].items():
        for role,n in routes.items():assert n==counts[role][emotion]
    aliases=collections.defaultdict(set)
    member=csvrows(output/'candidate_split_membership.csv')
    for row in member:aliases[row['latitude'],row['longitude']].add(row['partition'])
    assert all(len(v)==1 for v in aliases.values())
    image=csvrows(output/'image_targets.csv');assert len({(r['image_id'],r['dimension']) for r in image})==len(image)
    for r in image:
        assert int(r['vote_count'])==focus_counts[r['partition'],r['image_id'],r['dimension']]
        assert (int(r['vote_count'])>0)==(r['observed']=='True')
        if r['observed']=='True':assert math.isfinite(float(r['score'])) and float(r['std'])>0 and r['component']
        else:assert not r['score'] and not r['std'] and not r['component']
    targets=csvrows(output/'location_targets.csv');assert len(targets)==6*summary['candidate_sites']
    for r in targets:
        assert r['training_admitted']=='False' and r['setting_verified']=='False'
        if r['status']=='observed':assert r['coordinate_count']==r['observed_coordinates'] and int(r['component_count'])==1 and math.isfinite(float(r['score']))
        else:assert not r['score']
    if 'anchor_diagnostic' in summary:
        anchor_rows=list(records(output/'anchored_evaluation_votes.jsonl'))
        assert len(anchor_rows)==manifest['anchored_evaluation_ledger']['rows']==summary['anchor_diagnostic']['retained_comparisons']
        assert hashlib.sha256((output/'anchored_evaluation_votes.jsonl').read_bytes()).hexdigest()==manifest['anchored_evaluation_ledger']['sha256']
        member_role={r['image_id']:r['partition'] for r in member}
        appearances=collections.Counter()
        for r in anchor_rows:
            l,rr=r['left'],r['right']
            # The evaluation endpoint is geographically held out, its opponent
            # appeared only in the independently recounted training vote ledger.
            held=l if member_role.get(l)=='evaluation' else rr
            anchor=rr if held==l else l
            assert member_role.get(held)=='evaluation'
            assert held not in parts['train'] and anchor in parts['train']
            appearances[held,r['dimension']]+=1
        anchored=csvrows(output/'anchored_evaluation_image_targets.csv')
        for r in anchored:
            assert int(r['vote_count'])==appearances[r['image_id'],r['dimension']]
            assert bool(int(r['vote_count']))==(r['observed']=='True')
            if r['observed']=='True':assert math.isfinite(float(r['score'])) and float(r['std'])>0
            else:assert not r['score'] and not r['std']
        assert summary['anchor_diagnostic']['training_states_unchanged']
        for r in csvrows(output/'anchored_evaluation_location_targets.csv'):
            assert r['setting_verified']=='False' and r['training_admitted']=='False'
            if r['status']=='observed':assert r['coordinate_count']==r['observed_coordinates'] and r['score']
            else:assert not r['score']
    for name,sha in manifest['output_sha256'].items():assert hashlib.sha256((output/name).read_bytes()).hexdigest()==sha
    receipt=dict(passed=True,source_rows_reconciled=total,train_evaluation_shared_endpoints=0,coordinate_aliases_crossing_partitions=0,image_dimension_rows=len(image),location_dimension_rows=len(targets),anchor_comparisons_checked=len(anchor_rows) if 'anchor_diagnostic' in summary else 0,checks=['partition-ledger row recount and hashes','no train/evaluation shared vote endpoints','coordinate aliases do not cross partitions','image targets missingness and finite uncertainty','no location target across disconnected rating scales','all provisional locations excluded from training','output hashes'],not_established=['setting correspondence','external source reuse rights','independent benchmark adequacy','perception model accuracy'])
    (output/'validation.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();check(a.output)
