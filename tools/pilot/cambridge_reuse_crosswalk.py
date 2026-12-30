"""Audit existing review anchors against existing PP coverage; no new collection.

Only coordinates and review-record hashes/counts are emitted. A source anchor is
not a verified training location or an individual image–review pair.
"""
from __future__ import annotations
import argparse,collections,csv,hashlib,json,sys
from pathlib import Path
import numpy as np
from pyproj import Geod,Transformer
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'tools/pilot'))
from prepare_p123 import Components

def csvrows(path,delimiter=','):
    with path.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f,delimiter=delimiter))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def writecsv(p,records):
    with p.open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(records[0]));w.writeheader();w.writerows(records)
def build(metadata,output):
    output.mkdir(parents=True,exist_ok=True)
    p=ROOT/'archive/pre_milestone_2026-11-30/visuals of steps/step2_places_table.csv';rv=ROOT/'archive/pre_milestone_2026-11-30/data/processed/reviews.jsonl'
    places=csvrows(p);reviews=[json.loads(x) for x in rv.read_text().splitlines() if x.strip()]
    if len(places)!=43 or len({r['place_id'] for r in places})!=43:raise ValueError('Unexpected or duplicate source frame')
    grouped=collections.defaultdict(list)
    for r in reviews:grouped[r['place_id']].append(r)
    if len(reviews)!=214 or set(grouped)!={r['place_id'] for r in places}:raise ValueError('Review/place join does not reconcile')
    cities=csvrows(metadata/'places.tsv','\t');boston=next(r['_id'] for r in cities if r['place_name']=='Boston')
    locations={r['_id']:r for r in csvrows(metadata/'locations.tsv','\t')}
    images=[r for r in csvrows(metadata/'image_index.csv') if locations[r['image_id']]['place_id']==boston]
    image_map={r['image_id']:r for r in images};lons=np.array([float(locations[r['image_id']]['loc.1']) for r in images]);lats=np.array([float(locations[r['image_id']]['loc.0']) for r in images]);geo=Geod(ellps='WGS84')
    coord=lambda iid:(round(float(locations[iid]['loc.0']),7),round(float(locations[iid]['loc.1']),7))
    # All cached image IDs sharing a Boston coordinate remain traceable.
    summaries=[];members=[];sets={radius:{} for radius in [250,500]}
    for place in places:
        rs=grouped[place['place_id']]
        if len(rs)!=int(place['n_reviews_collected']):raise ValueError('Collected count differs from source')
        if len({(r['review_index'],r['publish_time']) for r in rs})!=len(rs):raise ValueError('Duplicate source-review keys')
        ds=geo.inv(np.full(len(images),float(place['lng'])),np.full(len(images),float(place['lat'])),lons,lats)[2]
        closest=min(range(len(images)),key=lambda i:(ds[i],images[i]['image_id']))
        row=dict(place_id=place['place_id'],place_name=place['name'],latitude=float(place['lat']),longitude=float(place['lng']),existing_reviews=len(rs),nearest_pp_image_id=images[closest]['image_id'],nearest_pp_coordinate_m=float(ds[closest]),setting_verified=False,training_admitted=False)
        for radius in [250,500]:
            chosen={images[i]['image_id'] for i in range(len(images)) if ds[i]<=radius}
            sets[radius][place['place_id']]=chosen;row[f'image_records_{radius}m']=len(chosen);row[f'distinct_coordinates_{radius}m']=len({coord(i) for i in chosen})
            for i,d in zip(images,ds):
                if i['image_id'] in chosen:members.append(dict(place_id=place['place_id'],radius_m=radius,image_id=i['image_id'],latitude=coord(i['image_id'])[0],longitude=coord(i['image_id'])[1],distance_m=float(d),setting_membership='unverified'))
        summaries.append(row)
    components={}
    for radius,groups in sets.items():
        cc=Components()
        for key in groups:cc.root(key)
        for a,ids in groups.items():
            ca={coord(i) for i in ids}
            for b,jds in groups.items():
                if a<b and ca&{coord(i) for i in jds}:cc.join(a,b)
        nonempty=[c for c in cc.groups() if any(groups[x] for x in c)]
        components[str(radius)]=dict(nonempty_source_groups=sum(bool(v) for v in groups.values()),at_least3_distinct_coordinates=sum(len({coord(i) for i in v})>=3 for v in groups.values()),shared_image_components=len(nonempty),largest_component_sites=max(map(len,nonempty)),component_site_ids=nonempty,distinct_pp_image_ids=len(set().union(*groups.values())),distinct_pp_coordinates=len({coord(i) for i in set().union(*groups.values())}))
    # A geometry-only alternative addresses the transitive overlap problem.
    # 350 m squares bound any within-cell anchor/image distance below 500 m.
    # The previously discussed 500 m-wide square is a separate area-centered
    # sensitivity (354 m center-to-corner, up to 707 m across-cell extent).
    # These interpretations are distinct; neither is silently adopted.
    # No old component is shuffled into
    # train/test; this changes membership and remains an unadopted diagnostic.
    projection=Transformer.from_crs(4326,26986,always_xy=True)
    cell_rows=[];cell_members=[];grid_summary={}
    for grid,width,shift in [('w350_origin0',350.,0.),('w350_halfcell',350.,175.),('w500_origin0',500.,0.),('w500_halfcell',500.,250.)]:
        cells=collections.defaultdict(lambda:dict(places=[],images=[]))
        def key(lon,lat):
            x,y=projection.transform(lon,lat)
            return int(np.floor((x-shift)/width)),int(np.floor((y-shift)/width))
        for r in places:cells[key(float(r['lng']),float(r['lat']))]['places'].append(r)
        for r in images:
            loc=locations[r['image_id']];k=key(float(loc['loc.1']),float(loc['loc.0']))
            if k in cells:cells[k]['images'].append(r)
        viable=[]
        for (ix,iy),c in sorted(cells.items()):
            cell=f'{grid}:{ix}:{iy}';pp={r['image_id'] for r in c['images']};anchors=c['places'];n=sum(len(grouped[r['place_id']]) for r in anchors);nc=len({coord(i) for i in pp})
            passes=nc>=3 and len(anchors)>=2 and n>=10
            if passes:viable.append(cell)
            cell_rows.append(dict(grid=grid,cell_id=cell,side_m=width,review_anchors=len(anchors),existing_review_records=n,pp_image_records=len(pp),pp_distinct_coordinates=nc,coverage_screen_pass=passes,setting_verified=False,training_admitted=False))
            for r in anchors:cell_members.append(dict(grid=grid,cell_id=cell,source_kind='review_anchor',source_id=r['place_id']))
            for iid in sorted(pp):cell_members.append(dict(grid=grid,cell_id=cell,source_kind='PP_image',source_id=iid))
        grid_summary[grid]=dict(review_bearing_cells=len(cells),coverage_screen_cells=len(viable),coverage_screen_cell_ids=viable,within_grid_source_reuse=0,minimum_independent_geographic_regions=1,adopted_as_final_membership=False)
    writecsv(output/'neighborhood_cells.csv',cell_rows);writecsv(output/'cell_source_membership.csv',cell_members)
    # Freeze every passing cell in the named development variant, never a
    # favorable subset of its reviews or target scores.
    source_places={r['place_id']:r for r in places};units=[]
    for c in cell_rows:
        if c['grid']!='w500_origin0' or not c['coverage_screen_pass']:continue
        ms=[r for r in cell_members if r['cell_id']==c['cell_id']];ids={r['source_id'] for r in ms if r['source_kind']=='review_anchor'}
        rs=[r for r in reviews if r['place_id'] in ids]
        units.append(dict(cell_id=c['cell_id'],side_m=500,review_anchors=[dict(place_id=i,name=source_places[i]['name']) for i in sorted(ids)],source_reviews=[dict(place_id=r['place_id'],review_index=r['review_index'],text_sha256=hashlib.sha256(r['text'].encode()).hexdigest()) for r in rs],pp_image_ids=sorted(r['source_id'] for r in ms if r['source_kind']=='PP_image'),training_admitted=False,independent_test_case=False))
    packet=dict(status='bounded development inspection only; not a city switch or final grouping',selection='all three coverage-screen cells in the previously discussed 500 m-wide square diagnostic at fixed origin; no PP score or review semantic selection',grid_boundary_selection='development-exposed; 350 m alternatives and shifted origins retained, none adopted',units=units)
    packet_bytes=(json.dumps(packet,indent=2)+'\n').encode()
    if (output/'development_packet.json').exists() and (output/'development_packet.json').read_bytes()!=packet_bytes:raise ValueError('Existing development packet changed; use a new output/version')
    (output/'development_packet.json').write_bytes(packet_bytes)
    text_counts=collections.Counter(hashlib.sha256(r['text'].encode()).hexdigest() for r in reviews)
    summary=dict(status='existing-source geographic reuse diagnostic only',source_anchors=43,source_reviews=214,source_language_metadata=dict(collections.Counter(r.get('language','unknown') for r in reviews)),nonoverlap_grid_diagnostic=grid_summary,PP_Boston_available_images=len(images),radii=components,review_publish_fields_present=sum(bool(r.get('publish_time')) for r in reviews),exact_text_duplicate_groups=sum(n>1 for n in text_counts.values()),training_admitted_locations=0,individual_image_review_pairs_created=0,source_rights_newly_established=False,independent_benchmark=False,new_reviews_acquired=0,new_pixels_acquired=0,gpu_calls=0,interpretation='geographic coverage improves reuse feasibility; anchors are not independent locations and setting membership remains unverified')
    writecsv(output/'anchor_coverage.csv',summaries);writecsv(output/'anchor_membership.csv',members)
    (output/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    (output/'manifest.json').write_text(json.dumps(dict(code_sha256=sha(Path(__file__)),source_files={str(p.relative_to(ROOT)):sha(p),str(rv.relative_to(ROOT)):sha(rv),'PP_image_index':sha(metadata/'image_index.csv'),'PP_locations':sha(metadata/'locations.tsv'),'PP_places':sha(metadata/'places.tsv')},output_sha256={p.name:sha(p) for p in output.iterdir() if p.name in ['anchor_coverage.csv','anchor_membership.csv','neighborhood_cells.csv','cell_source_membership.csv','development_packet.json','summary.json']},limits=['no pixel inspection in this crosswalk','no review semantic/eligibility relabeling','no emotion-target or model fit','overlap components are minimum leakage constraints, not independent sample counts']),indent=2)+'\n')
    print(json.dumps({k:v for k,v in summary.items() if k!='radii'},indent=2))
    print(json.dumps({r:{k:v for k,v in x.items() if k!='component_site_ids'} for r,x in components.items()},indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--metadata',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();build(a.metadata,a.output)
