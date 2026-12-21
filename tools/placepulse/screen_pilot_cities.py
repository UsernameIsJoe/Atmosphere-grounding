"""Rank the saved PP spacing census; this does not measure POI/review yield."""
from __future__ import annotations
import argparse
import csv
import json
from pathlib import Path

def rows_from_census(data):
    rows=[]
    for name,city in data['cities'].items():
        rows.append({
            'city':name,
            'unique_coordinates':city['unique_coordinates'],
            'median_nearest_m':city['nearest_m_quantiles']['p50'],
            'median_fifth_nearest_m':city['fifth_nearest_m_median'],
            'median_other_coordinates_250m':city['radii_m']['250']['median_other_coordinates'],
            'median_other_coordinates_500m':city['radii_m']['500']['median_other_coordinates'],
            'pct_with_at_least_4_other_coordinates_500m':city['radii_m']['500']['pct_with_at_least_4_other_coordinates'],
        })
    rows.sort(key=lambda r:(-r['pct_with_at_least_4_other_coordinates_500m'],r['median_fifth_nearest_m'],r['city']))
    return [dict(spacing_rank=i,**row) for i,row in enumerate(rows,1)]

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('census',type=Path)
    p.add_argument('output',type=Path)
    a=p.parse_args()
    data=json.loads(a.census.read_text())
    rows=rows_from_census(data)
    if not rows:raise ValueError('Empty city census')
    a.output.parent.mkdir(parents=True,exist_ok=True)
    with a.output.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader();w.writerows(rows)
    print(json.dumps({'cities':len(rows),'first_city':rows[0]['city'],'criterion':'at least four OTHER coordinates within 500m; descending percentage','input_coordinate_count':data['unique_coordinates'],'scope':'reanalysis of existing spacing census, not new data collection'}))
if __name__=='__main__':main()
