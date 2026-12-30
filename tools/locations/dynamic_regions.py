"""Bounded seeded growth/pruning on physical descriptors; target-blind and CPU-only.

Membership, not a claimed cadastral polygon, defines a prototype region. Shared
sources are explicit; no individual image–review training pairs are constructed.
"""
from __future__ import annotations
import itertools
import numpy as np
from shapely.geometry import LineString

def validate_features(x):
    x=np.asarray(x,dtype=float)
    if x.ndim!=2 or x.shape[1]<1 or not np.isfinite(x).all() or (x<0).any() or (x.sum(axis=1)<=0).any():raise ValueError('Invalid/missing descriptor vectors; never replace with zero')
    if not np.allclose(x.sum(axis=1),1,atol=1e-5):raise ValueError('Coverage descriptors must sum to one')
    return x

def hellinger(a,b):return np.linalg.norm(np.sqrt(a)-np.sqrt(b),axis=-1)/np.sqrt(2)
def blocked(a,b,barriers):return any(LineString([a,b]).intersects(g) for g in barriers)
def medoids(indices,features,ids,maximum):
    indices=sorted(indices,key=lambda i:ids[i])
    if len(indices)<=maximum:return indices
    count=min(maximum,len(indices));best=None
    for selected in itertools.combinations(indices,count):
        loss=float(np.min(np.stack([hellinger(features[indices],features[i]) for i in selected]),axis=0).sum())
        key=round(loss,12),tuple(ids[i] for i in selected)
        if best is None or key<best[0]:best=key,list(selected)
    return best[1]

def connected(root,indices,neighbors):
    seen=set();todo=[root];allowed=set(indices)
    while todo:
        i=todo.pop()
        if i in seen or i not in allowed:continue
        seen.add(i);todo.extend(j for j in neighbors[i] if j in allowed and j not in seen)
    return seen

def region(seed,xy,features,ids,config,barriers=(),mode=None):
    """Return deterministic membership and trace. No review text/ratings/PP labels."""
    cfg=config;mode=mode or cfg['growth_rule'];xy=np.asarray(xy,dtype=float);features=validate_features(features);seed=np.asarray(seed,dtype=float)
    if len(ids)!=len(set(ids)) or len(ids)!=len(xy) or len(xy)!=len(features):raise ValueError('Node IDs and matrices do not align')
    if xy.shape!=(len(ids),2) or seed.shape!=(2,) or not np.isfinite(xy).all() or not np.isfinite(seed).all():raise ValueError('Invalid coordinates')
    if mode not in ('local_edge','fixed_initial_prototypes','geometry_only'):raise ValueError('Unknown growth rule')
    for key in ['initial_radius_m','maximum_radius_m','adjacency_m','maximum_diameter_m','descriptor_distance_limit']:
        if cfg[key]<=0:raise ValueError('Nonpositive bound')
    for key in ['maximum_iterations','maximum_coordinates','maximum_prototypes']:
        if not isinstance(cfg[key],int) or cfg[key]<1:raise ValueError('Invalid iteration/coordinate/prototype cap')
    if cfg['initial_radius_m']>cfg['maximum_radius_m']:raise ValueError('Initial radius exceeds maximum')
    distances=np.linalg.norm(xy-seed,axis=1);eligible=[i for i,d in enumerate(distances) if d<=cfg['maximum_radius_m']+1e-8]
    core=[i for i in eligible if distances[i]<=cfg['initial_radius_m']+1e-8 and not blocked(seed,xy[i],barriers)]
    if not core:return dict(member_ids=[],initial_ids=[],initial_geographic_ids=[],initial_pruned_ids=[],pruned_ids=[],added_ids=[],regrown_core_ids=[],prototype_ids=[],iterations=0,stop='no_initial_observed_coordinate',fringe=[dict(node_id=ids[i],reason='no_initial_observed_coordinate') for i in sorted(eligible,key=lambda i:ids[i])],trace=[])
    root=min(core,key=lambda i:(distances[i],ids[i]));neighbors={i:[] for i in eligible}
    for i,j in itertools.combinations(eligible,2):
        if np.linalg.norm(xy[i]-xy[j])<=cfg['adjacency_m']+1e-8 and not blocked(xy[i],xy[j],barriers):neighbors[i].append(j);neighbors[j].append(i)
    spatial_core=connected(root,core,neighbors)
    prototypes=medoids(spatial_core,features,ids,cfg['maximum_prototypes'])
    admitted=set(spatial_core)
    if mode!='geometry_only':
        admitted={i for i in spatial_core if i==root or min(float(hellinger(features[i],features[j])) for j in prototypes)<=cfg['descriptor_distance_limit']+1e-12}
        admitted=connected(root,admitted,neighbors)
        prototypes=medoids(admitted,features,ids,cfg['maximum_prototypes'])
    # Initial membership must satisfy the same diameter bound as added nodes.
    initial=set()
    for i in sorted(admitted,key=lambda i:(distances[i],ids[i])):
        if len(initial)<cfg['maximum_coordinates'] and (not initial or max(np.linalg.norm(xy[i]-xy[j]) for j in initial)<=cfg['maximum_diameter_m']+1e-8):initial.add(i)
    admitted=connected(root,initial,neighbors);prototypes=medoids(admitted,features,ids,cfg['maximum_prototypes']);initial=set(admitted)
    trace=[];stop='iteration_limit';ordered=sorted(eligible,key=lambda i:(distances[i],ids[i]))
    for step in range(1,cfg['maximum_iterations']+1):
        before=set(admitted);added=[]
        # A round expands from its previous frontier, avoiding order-dependent
        # unlimited chains inside one nominal iteration.
        for i in ordered:
            if i in admitted:continue
            adjacent=[j for j in neighbors[i] if j in before]
            if not adjacent:continue
            if len(admitted)>=cfg['maximum_coordinates']:stop='coordinate_cap';continue
            if max(np.linalg.norm(xy[i]-xy[j]) for j in admitted)>cfg['maximum_diameter_m']+1e-8:continue
            compare=adjacent if mode=='local_edge' else prototypes
            if mode!='geometry_only' and min(float(hellinger(features[i],features[j])) for j in compare)>cfg['descriptor_distance_limit']+1e-12:continue
            admitted.add(i);added.append(ids[i])
        trace.append(dict(iteration=step,added=sorted(added)))
        if admitted==before:
            if stop!='coordinate_cap':stop='converged'
            break
    members=sorted(ids[i] for i in admitted);initial_ids=sorted(ids[i] for i in initial)
    fringe=[]
    for i in sorted(set(eligible)-admitted,key=lambda i:ids[i]):
        adjacent=[j for j in neighbors[i] if j in admitted]
        if not adjacent:reason='spatial_gap_or_supplied_barrier'
        elif len(admitted)>=cfg['maximum_coordinates']:reason='coordinate_cap'
        elif max(np.linalg.norm(xy[i]-xy[j]) for j in admitted)>cfg['maximum_diameter_m']+1e-8:reason='camera_diameter_cap'
        else:reason='descriptor_disagreement_not_identity_proof'
        fringe.append(dict(node_id=ids[i],reason=reason,source_retained=True))
    return dict(member_ids=members,initial_ids=initial_ids,initial_geographic_ids=sorted(ids[i] for i in core),initial_pruned_ids=sorted(ids[i] for i in core if i not in initial),pruned_ids=sorted(ids[i] for i in core if i not in admitted),added_ids=sorted(ids[i] for i in admitted if i not in core),regrown_core_ids=sorted(ids[i] for i in admitted if i in core and i not in initial),prototype_ids=sorted(ids[i] for i in prototypes),iterations=len(trace),stop=stop,fringe=fringe,trace=trace)
