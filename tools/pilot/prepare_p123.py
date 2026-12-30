"""Close the executable part of the bounded P1–P3 pilot without inventing a cohort.

Only local PP metadata and existing public diagnostic tables are read. No review
text, voter identity, network, GPU, new annotation or perception-model fitting.
"""
from __future__ import annotations
import argparse,collections,csv,hashlib,json,math,sys
from pathlib import Path
import numpy as np
from pyproj import Transformer

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tools/placepulse'))
from build_rating_pilot import ORDER,QUESTIONS,rows,digest
from trueskill_original import trueskill

class Components:
    def __init__(self):self.parent={}
    def root(self,x):
        self.parent.setdefault(x,x)
        if self.parent[x]!=x:self.parent[x]=self.root(self.parent[x])
        return self.parent[x]
    def join(self,a,b):
        a,b=self.root(a),self.root(b)
        if a!=b:self.parent[max(a,b)]=min(a,b)
    def groups(self):
        out=collections.defaultdict(list)
        for x in sorted(self.parent):out[self.root(x)].append(x)
        return list(out.values())

def csvrows(path):
    with path.open(newline='') as f:return list(csv.DictReader(f))
def dump(path,data):path.write_text(json.dumps(data,indent=2,allow_nan=False)+'\n')
def csvwrite(path,records,fields=None):
    if not fields:fields=list(records[0])
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(records)
def classify(distance,radius,guard):
    return 'evaluation' if distance<=radius+1e-6 else ('guard' if distance<=radius+guard+1e-6 else 'train')
def route_vote(left,right):return left if left==right and left in ('train','evaluation') else 'excluded'
def location_value(coordinates,values):
    """No zeros for missing dimensions, no mean across unlinked score scales."""
    if not coordinates:return None,'no_images'
    if set(values)!=set(coordinates):return None,'missing_coordinate_targets'
    if len({v[1] for v in values.values()})!=1:return None,'incomparable_components'
    return sum(v[0] for v in values.values())/len(coordinates),'observed'

def prepare(metadata,output,config):
    output.mkdir(parents=True,exist_ok=True)
    if any(output.iterdir()):raise ValueError('Output directory must be empty; never mix runs')
    cfg=json.loads(config.read_text());old=ROOT/'project_plan/P2_locations/evidence/philadelphia_feasibility_2026-12-21'
    sites=csvrows(old/'candidate_coverage.csv');members=csvrows(old/'candidate_membership.csv')
    locs={r['_id']:r for r in rows(metadata,'locations.tsv')}
    images=csvrows(metadata/'image_index.csv');available={r['image_id'] for r in images}
    if len(available)!=len(images):raise ValueError('Duplicate image IDs')
    expected=json.loads((old/'pp_metadata_source.json').read_text())
    # Verify actual cached bytes against their original acquisition manifest.
    manifest=json.loads((metadata/'fetch_manifest.json').read_text())
    source_checks=[]
    for rec in manifest['files']:
        p=metadata/rec['name'];actual=digest(p)
        if actual!=rec['sha256'] or p.stat().st_size!=rec['bytes']:raise ValueError('Source hash mismatch: '+rec['name'])
        source_checks.append(dict(path=rec['name'],bytes=p.stat().st_size,sha256=actual))
    if expected.get('files') and expected['files']!=manifest['files']:raise ValueError('Acquisition provenance differs')
    if not available<=locs.keys():raise ValueError('Unknown available image metadata')
    decimals=cfg['coordinate_rounding_decimals']
    coord=lambda iid:(round(float(locs[iid]['loc.0']),decimals),round(float(locs[iid]['loc.1']),decimals))
    # Include all image IDs at the same camera coordinate in a membership group.
    by_coord=collections.defaultdict(set)
    for iid in available:by_coord[coord(iid)].add(iid)
    topology={};expanded={}
    for radius in cfg['candidate_radii_m']:
        groups={r['ppr_site_id']:set() for r in sites}
        for r in members:
            if int(r['radius_m'])==radius:
                iid=r['image_id']
                if iid not in available:raise ValueError('Membership references missing image')
                groups[r['ppr_site_id']].update(by_coord[coord(iid)])
        cc=Components()
        for sid in groups:cc.root(sid)
        for s,ids in groups.items():
            for t,jds in groups.items():
                if s<t and ids&jds:cc.join(s,t)
        comps=cc.groups();site_role={r['ppr_site_id']:cfg['window_roles'][r['window']] for r in sites}
        if any(len({site_role[s] for s in c})>1 for c in comps):raise ValueError('Shared-source component crosses envelopes')
        topology[str(radius)]=dict(component_count=len(comps),components=comps,largest_component_size=max(map(len,comps)),distinct_image_coordinates={s:len({coord(i) for i in v}) for s,v in groups.items()})
        expanded[radius]=groups
    radius=cfg['primary_diagnostic_radius_m'];groups=expanded[radius]
    evalsites=[r for r in sites if cfg['window_roles'][r['window']]=='evaluation']
    project=Transformer.from_crs(4326,26918,always_xy=True)
    xy=np.array(project.transform([float(locs[i]['loc.1']) for i in sorted(available)],[float(locs[i]['loc.0']) for i in sorted(available)])).T
    centers=np.array(project.transform([float(r['longitude']) for r in evalsites],[float(r['latitude']) for r in evalsites])).T
    minimum=np.min(np.linalg.norm(xy[:,None,:]-centers[None,:,:],axis=2),axis=1)
    assignments={i:classify(float(d),radius,cfg['evaluation_guard_m']) for i,d in zip(sorted(available),minimum)}
    # Coordinate aliases share the most conservative held-out role.
    priority={'train':0,'guard':1,'evaluation':2}
    for ids in by_coord.values():
        role=max((assignments[i] for i in ids),key=priority.get)
        for iid in ids:assignments[iid]=role
    role_by_site={r['ppr_site_id']:cfg['window_roles'][r['window']] for r in sites}
    for sid,ids in groups.items():
        if any(assignments[i]!=role_by_site[sid] for i in ids):raise ValueError('Candidate crosses guard/evaluation envelope')
    focus=set().union(*groups.values())
    # Public ledger contains only bounded candidate-image IDs, not all raw metadata.
    splitrows=[dict(ppr_site_id=sid,image_id=i,latitude=coord(i)[0],longitude=coord(i)[1],partition=assignments[i],radius_m=radius,semantic_membership='unverified') for sid in sorted(groups) for i in sorted(groups[sid])]
    csvwrite(output/'candidate_split_membership.csv',splitrows)
    studies={r['_id']:QUESTIONS[r['study_question']] for r in rows(metadata,'studies.tsv')}
    accepted=collections.Counter();excluded=collections.Counter();ledger_counts=collections.Counter();states=collections.defaultdict(dict);counts=collections.Counter();graphs=collections.defaultdict(Components)
    # Full ledgers are private local outputs. Public artifacts use row counts/hashes only.
    handles={role:(output/f'{role}_votes.jsonl').open('w') for role in ['train','evaluation','excluded']}
    count=0
    try:
        for count,r in enumerate(rows(metadata,'votes.tsv'),1):
            sid,l,rr,ch=r['study_id'],r['left'],r['right'],r['choice'];reason=[]
            if sid not in studies:reason.append('unknown_study')
            if ch not in ('left','right','equal'):reason.append('invalid_choice')
            if l not in locs or rr not in locs:reason.append('unknown_location')
            if l==rr:reason.append('self_comparison')
            if l not in available or rr not in available:reason.append('missing_archived_image')
            emotion=studies.get(sid)
            if reason:route='excluded';excluded.update(reason)
            else:
                accepted[emotion]+=1;route=route_vote(assignments[l],assignments[rr])
                if route=='excluded':reason=['guard_or_cross_partition'];excluded.update(reason)
            ledger_counts[route,emotion]+=1
            # No voter ID, author, owner or raw timestamps copied to this ledger.
            handles[route].write(json.dumps(dict(source_row=count,dimension=emotion,left=l,right=rr,choice=ch,reasons=reason))+'\n')
            if route!='excluded':
                k=route,emotion;graph=graphs[k];graph.join(l,rr)
                current=states[k];winner,loser=(rr,l) if ch=='right' else (l,rr)
                current[winner],current[loser]=trueskill.update_rating(current.get(winner,(trueskill.mu0,trueskill.std0)),current.get(loser,(trueskill.mu0,trueskill.std0)),ch=='equal')
                counts[route,emotion,l]+=1;counts[route,emotion,rr]+=1
    finally:
        for h in handles.values():h.close()
    # Secondary diagnostic: held-out references anchored to training-only scales.
    # Freeze all training states first; only the held-out endpoint may update.
    dominant={e:max(graphs['train',e].groups(),key=lambda c:(len(c),c[0])) for e in ORDER}
    dominant_ids={e:set(c) for e,c in dominant.items()}
    anchored=collections.defaultdict(dict);anchor_counts=collections.Counter();anchor_skips=collections.Counter()
    anchor_ledger=output/'anchored_evaluation_votes.jsonl'
    before=hashlib.sha256(json.dumps({e:sorted(states['train',e].items()) for e in ORDER}).encode()).hexdigest()
    with (output/'excluded_votes.jsonl').open() as src,anchor_ledger.open('w') as dst:
        for line in src:
            r=json.loads(line)
            if r['reasons']!=['guard_or_cross_partition']:continue
            l,rr,e,ch=r['left'],r['right'],r['dimension'],r['choice']
            if {assignments[l],assignments[rr]}!={'train','evaluation'}:continue
            held,anchor=(l,rr) if assignments[l]=='evaluation' else (rr,l)
            if anchor not in dominant_ids[e]:anchor_skips[e]+=1;continue
            prior=anchored[e].get(held,(trueskill.mu0,trueskill.std0));fixed=states['train',e][anchor]
            held_wins=(held==l and ch=='left') or (held==rr and ch=='right')
            if held_wins or ch=='equal':updated,_=trueskill.update_rating(prior,fixed,ch=='equal')
            else:_,updated=trueskill.update_rating(fixed,prior,False)
            anchored[e][held]=updated;anchor_counts[held,e]+=1
            dst.write(json.dumps(r)+'\n')
    after=hashlib.sha256(json.dumps({e:sorted(states['train',e].items()) for e in ORDER}).encode()).hexdigest()
    if before!=after:raise ValueError('Held-out judgments changed training reference states')
    anchor_ratings=[]
    for iid in sorted(focus):
        if assignments[iid]!='evaluation':continue
        for e in ORDER:
            mu,sd=anchored[e].get(iid,(None,None));n=anchor_counts[iid,e]
            anchor_ratings.append(dict(image_id=iid,dimension=e,score=mu,std=sd,vote_count=n,observed=bool(n),training_component=dominant[e][0] if n else None))
    csvwrite(output/'anchored_evaluation_image_targets.csv',anchor_ratings)
    anchored_lookup={(r['image_id'],r['dimension']):r for r in anchor_ratings}
    anchored_locations=[]
    for site in sites:
        sid=site['ppr_site_id']
        if role_by_site[sid]!='evaluation':continue
        ids=groups[sid];coordinates={coord(i) for i in ids}
        for e in ORDER:
            values=collections.defaultdict(list)
            for iid in ids:
                row=anchored_lookup[iid,e]
                if row['observed']:values[coord(iid)].append(row['score'])
            collapsed={c:(sum(v)/len(v),dominant[e][0]) for c,v in values.items()}
            mean,status=location_value(coordinates,collapsed)
            anchored_locations.append(dict(ppr_site_id=sid,site_name=site['site_name'],dimension=e,score=mean,status=status,coordinate_count=len(coordinates),observed_coordinates=len(values),training_component=dominant[e][0],setting_verified=False,training_admitted=False,aggregate_uncertainty='not_estimated_correlated_ratings'))
    csvwrite(output/'anchored_evaluation_location_targets.csv',anchored_locations)
    ratings=[]
    for iid in sorted(focus):
        role=assignments[iid]
        for emotion in ORDER:
            k=role,emotion;mu,sd=states[k].get(iid,(None,None));n=counts[role,emotion,iid]
            ratings.append(dict(image_id=iid,partition=role,dimension=emotion,score=mu,std=sd,vote_count=n,observed=bool(n),component=graphs[k].root(iid) if n else None))
    csvwrite(output/'image_targets.csv',ratings)
    lookup={(r['image_id'],r['dimension']):r for r in ratings};targets=[]
    for site in sites:
        sid=site['ppr_site_id'];ids=groups[sid];coordinates={coord(i) for i in ids}
        for emotion in ORDER:
            values=collections.defaultdict(list)
            for iid in ids:
                row=lookup[iid,emotion]
                if row['observed']:values[coord(iid)].append((row['score'],row['component']))
            collapsed={}
            for c,v in values.items():
                if len({x[1] for x in v})==1:collapsed[c]=(sum(x[0] for x in v)/len(v),v[0][1])
            mean,status=location_value(coordinates,collapsed)
            targets.append(dict(ppr_site_id=sid,site_name=site['site_name'],partition=role_by_site[sid],dimension=emotion,score=mean,status=status,coordinate_count=len(coordinates),observed_coordinates=len(values),component_count=len({x[1] for x in collapsed.values()}),setting_verified=False,training_admitted=False))
    csvwrite(output/'location_targets.csv',targets)
    dimensions={e:{role:ledger_counts[role,e] for role in ['train','evaluation','excluded']} for e in ORDER}
    summary=dict(version=cfg['version'],status='engineering-only; G1-G3 not passed',source_rows=count,accepted_before_partition=sum(accepted.values()),excluded_invalid_rows=count-sum(accepted.values()),vote_routes=dimensions,image_assignment_counts=dict(collections.Counter(assignments.values())),candidate_sites=len(sites),candidate_image_ids=len(focus),candidate_coordinates=len({coord(i) for i in focus}),topology=topology,geographic_windows=2,independent_test_set=False,normalization_fitted=False,anchor_diagnostic=dict(training_states_unchanged=before==after,training_state_sha256=before,retained_comparisons=sum(anchor_counts.values()),skipped_non_dominant_anchor_comparisons=dict(anchor_skips),observed_image_dimensions=sum(r['observed'] for r in anchor_ratings),observed_location_dimensions=sum(r['status']=='observed' for r in anchored_locations),possible_location_dimensions=len(anchored_locations),target_states=dict(collections.Counter(r['status'] for r in anchored_locations)),scale='training anchors frozen; evaluation endpoint updated only',independent_test_set=False),location_target_states=dict(collections.Counter(t['status'] for t in targets)),location_observed_by_partition={role:sum(t['status']=='observed' and t['partition']==role for t in targets) for role in ['train','evaluation']},all_candidate_setting_memberships='unverified',benchmark_ready=False,perception_predictor_trained=False)
    dump(output/'summary.json',summary)
    dump(output/'manifest.json',dict(config=cfg,config_sha256=digest(config),source_files=source_checks,image_index_sha256=digest(metadata/'image_index.csv'),candidate_membership_sha256=digest(old/'candidate_membership.csv'),candidate_coverage_sha256=digest(old/'candidate_coverage.csv'),code_sha256=digest(Path(__file__)),rating_implementation_sha256=digest(ROOT/'tools/placepulse/trueskill_original.py'),anchored_evaluation_ledger=dict(sha256=digest(anchor_ledger),rows=sum(anchor_counts.values())),private_ledgers={role:dict(file=f'{role}_votes.jsonl',sha256=digest(output/f'{role}_votes.jsonl'),rows=sum(v for (p,_),v in ledger_counts.items() if p==role)) for role in ['train','evaluation','excluded']},output_sha256={p.name:digest(p) for p in output.iterdir() if p.name in ['candidate_split_membership.csv','image_targets.csv','location_targets.csv','anchored_evaluation_image_targets.csv','anchored_evaluation_location_targets.csv','summary.json']}))
    print(json.dumps(summary,indent=2))

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--metadata',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);ap.add_argument('--config',type=Path,default=ROOT/'configs/placepulse/pilot_closure_v1.json');a=ap.parse_args();prepare(a.metadata,a.output,a.config)
