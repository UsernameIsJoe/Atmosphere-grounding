"""Recount the reused-source crosswalk, nonoverlap memberships and frozen packet."""
import argparse,binascii,collections,csv,hashlib,json,math
from pathlib import Path
from pyproj import Geod,Transformer
ROOT=Path(__file__).resolve().parents[2]
def csvrows(p):
    with p.open(newline='') as f:return list(csv.DictReader(f))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def validate(output,metadata,pixels=None):
    summary=json.loads((output/'summary.json').read_text());manifest=json.loads((output/'manifest.json').read_text())
    for name,expected in manifest['output_sha256'].items():assert sha(output/name)==expected
    assert sha(ROOT/'tools/pilot/cambridge_reuse_crosswalk.py')==manifest['code_sha256']
    coverage=csvrows(output/'anchor_coverage.csv');members=csvrows(output/'anchor_membership.csv');cells=csvrows(output/'neighborhood_cells.csv');cell_members=csvrows(output/'cell_source_membership.csv')
    assert len(coverage)==len({r['place_id'] for r in coverage})==43
    reviews=[json.loads(s) for s in (ROOT/'archive/pre_milestone_2026-11-30/data/processed/reviews.jsonl').read_text().splitlines()];by_place=collections.Counter(r['place_id'] for r in reviews);lookup={(r['place_id'],r['review_index']):r for r in reviews}
    assert sum(by_place.values())==sum(int(r['existing_reviews']) for r in coverage)==214
    for r in coverage:assert by_place[r['place_id']]==int(r['existing_reviews']) and r['training_admitted']=='False' and r['setting_verified']=='False'
    images={r['image_id']:r for r in csvrows(metadata/'image_index.csv')};by_anchor={r['place_id']:r for r in coverage};geo=Geod(ellps='WGS84')
    seen=set();grouped=collections.defaultdict(set)
    for r in members:
        key=r['place_id'],int(r['radius_m']),r['image_id'];assert key not in seen;seen.add(key)
        a=by_anchor[r['place_id']];im=images[r['image_id']];distance=geo.inv(float(a['longitude']),float(a['latitude']),float(im['longitude']),float(im['latitude']))[2]
        assert abs(distance-float(r['distance_m']))<.02 and distance<=int(r['radius_m'])+.02
        grouped[r['place_id'],r['radius_m']].add(r['image_id'])
    for radius in ['250','500']:
        for r in coverage:
            ids=grouped[r['place_id'],radius]
            assert len(ids)==int(r[f'image_records_{radius}m'])
            coords={(round(float(images[i]['latitude']),7),round(float(images[i]['longitude']),7)) for i in ids}
            assert len(coords)==int(r[f'distinct_coordinates_{radius}m'])
        # Independent graph traversal on shared coordinate IDs.
        coordsets={r['place_id']:{(round(float(images[i]['latitude']),7),round(float(images[i]['longitude']),7)) for i in grouped[r['place_id'],radius]} for r in coverage}
        remaining={k for k,v in coordsets.items() if v};components=[]
        while remaining:
            todo=[min(remaining)];component=set()
            while todo:
                a=todo.pop()
                if a not in remaining:continue
                remaining.remove(a);component.add(a);todo.extend(k for k in remaining if coordsets[a]&coordsets[k])
            components.append(component)
        assert len(components)==summary['radii'][radius]['shared_image_components']
    cells_by={r['cell_id']:r for r in cells};source_cells={};coord_cells={};groups=collections.defaultdict(list);projection=Transformer.from_crs(4326,26986,always_xy=True)
    for r in cell_members:
        cell=cells_by[r['cell_id']];key=r['grid'],r['source_kind'],r['source_id'];assert key not in source_cells;source_cells[key]=r['cell_id'];groups[r['cell_id']].append(r)
        if r['source_kind']=='PP_image':
            im=images[r['source_id']];lon,lat=float(im['longitude']),float(im['latitude']);ck=r['grid'],round(lat,7),round(lon,7)
            assert ck not in coord_cells or coord_cells[ck]==r['cell_id'];coord_cells[ck]=r['cell_id']
        else:a=by_anchor[r['source_id']];lon,lat=float(a['longitude']),float(a['latitude'])
        width=float(cell['side_m']);shift=width/2 if r['grid'].endswith('halfcell') else 0;x,y=projection.transform(lon,lat)
        assert r['cell_id']==f'{r["grid"]}:{math.floor((x-shift)/width)}:{math.floor((y-shift)/width)}'
    for cell in cells:
        records=groups[cell['cell_id']];anchor_ids={r['source_id'] for r in records if r['source_kind']=='review_anchor'};pp={r['source_id'] for r in records if r['source_kind']=='PP_image'}
        nc=len({(round(float(images[i]['latitude']),7),round(float(images[i]['longitude']),7)) for i in pp});n=sum(by_place[k] for k in anchor_ids)
        assert len(anchor_ids)==int(cell['review_anchors']) and len(pp)==int(cell['pp_image_records']) and nc==int(cell['pp_distinct_coordinates']) and n==int(cell['existing_review_records'])
        assert (nc>=3 and len(anchor_ids)>=2 and n>=10)==(cell['coverage_screen_pass']=='True')
        assert cell['setting_verified']=='False' and cell['training_admitted']=='False'
    packet=json.loads((output/'development_packet.json').read_text());wanted={r['cell_id'] for r in cells if r['grid']=='w500_origin0' and r['coverage_screen_pass']=='True'}
    assert {r['cell_id'] for r in packet['units']}==wanted
    image_ids=[];review_keys=[]
    for unit in packet['units']:
        assert not unit['training_admitted'] and not unit['independent_test_case']
        assert set(unit['pp_image_ids'])=={r['source_id'] for r in groups[unit['cell_id']] if r['source_kind']=='PP_image'};image_ids+=unit['pp_image_ids']
        for r in unit['source_reviews']:
            key=r['place_id'],r['review_index'];review_keys.append(key);assert hashlib.sha256(lookup[key]['text'].encode()).hexdigest()==r['text_sha256']
    assert len(image_ids)==len(set(image_ids))==10 and len(review_keys)==len(set(review_keys))==40
    issues_path=output/'development_review_issues.json'
    if issues_path.exists():
        for r in json.loads(issues_path.read_text())['records']:
            original=lookup[r['place_id'],r['review_index']]
            assert hashlib.sha256(original['text'].encode()).hexdigest()==r['text_sha256']
            assert not r['ABC_label_assigned'] and not r['automatic_filter_rule_added']
    pixels_checked=0
    if pixels is not None:
        fetched=json.loads((output/'image_manifest.json').read_text());observations=json.loads((output/'development_image_observations.json').read_text())['records'];inspection=json.loads((output/'development_inspection.json').read_text())
        assert fetched['status']=='pixels_verified' and fetched['selection_packet_sha256']==sha(output/'development_packet.json')
        assert {r['image_id'] for r in fetched['images']}==set(image_ids)=={r['image_id'] for r in observations}
        for r in fetched['images']:
            b=(pixels/(r['image_id']+'.jpg')).read_bytes()
            assert hashlib.sha256(b).hexdigest()==r['sha256'] and len(b)==int(r['image_bytes']) and binascii.crc32(b)&0xffffffff==int(r['zip_crc32'],16)
            pixels_checked+=1
        for r in observations:
            assert r['image_id'] in {x['source_id'] for x in groups[r['cell_id']] if x['source_kind']=='PP_image'}
            assert r['geographic_membership_verified'] and not r['source_place_identity_verified'] and not r['training_admitted']
        assert inspection['reviews_read']==40 and inspection['source_images_inspected']==pixels_checked==10
    receipt=dict(passed=True,source_anchors=43,source_reviews=214,radius_membership_rows_checked=len(members),grid_membership_rows_checked=len(cell_members),geographic_cells_checked=len(cells),source_reuse_within_each_grid=0,development_units=3,development_PP_image_ids=10,development_review_records=40,source_pixels_hash_crc_checked=pixels_checked,independent_test_units_claimed=0,PP_targets_changed=False,checks=['source counts and source-row joins','radius distances and membership counts','overlap graph independently traversed','nonoverlap cell-coordinate assignments','image-coordinate aliases kept together','development packet hashes and no reused source IDs','no training admission'],validator_sha256=sha(Path(__file__)))
    (output/'validation.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--metadata',type=Path,required=True);p.add_argument('--pixels',type=Path);a=p.parse_args();validate(a.output,a.metadata,a.pixels)
