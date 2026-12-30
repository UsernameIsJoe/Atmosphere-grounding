# Place Pulse image spacing

Measured November 30, 2026. [Release audit](../../../../references/P3/PLACE_PULSE_RELEASE_AUDIT_2026-11-30.md) · [Full results by city](density_results.json).

## Answer for the proposed dataset

The images are moderately spaced street samples, not a dense sequence of views at every local place. Across the available imagery, the median nearest distinct coordinate is **163 m** away; the middle half is **100–237 m**, and 90% have a nearest neighbour within **314 m**. The median fifth-nearest coordinate is **444 m** away.

| Radius around an image coordinate | Coordinates with at least one other sample inside radius | Median number of other coordinates |
|---|---:|---:|
| 50 m | 8.8% | 0 |
| 100 m | 24.9% | 0 |
| 200 m | 63.3% | 1 |
| 250 m | 78.3% | 1 |
| 500 m | 99.3% | 6 |

These are image-centred counts, excluding the anchor, after collapsing identical coordinates. They are not measurements centred on Google review-bearing places. For example, the 500 m median means six other sample coordinates plus the anchor—not six independent views of one establishment.

City-level median nearest spacing ranges from about 122 m (Philadelphia) to 188 m (Cape Town). Boston is 183 m, New York 176 m and Taipei 171 m. The full table includes all 56 city labels.

## What this means for associating reviews

- A 50–100 m definition will usually supply few distinct nearby image samples. Whether a review-bearing place exists inside that radius remains unmeasured.
- One review-bearing place can be within the chosen radius of several image coordinates. This is increasingly plausible at 200–500 m. It can also happen at smaller radii: two image-centred radius-r disks can overlap when their centres are at most 2r apart. Image-centred counts therefore cannot directly estimate the percentage of review locations shared by multiple samples.
- Reusing a review-bearing place across image samples does not create independent text observations. Membership and evaluation splits need to track that shared identity.
- Increasing radius improves potential image grouping but can include different streets, interiors or places. Proximity alone does not establish that a review describes the photographed setting.

**Conclusion:** spacing alone does not rule out the weakly associated dataset. Overlap is a real possibility rather than every image requiring a unique review location. Suitable review availability and spatial relevance still require an actual place-association pilot. No radius is selected by this check.

## Data and reproducibility

Used the existing release ZIP image-directory census joined to locations.tsv: **110,988 available image records**, reduced to **108,438 unique coordinates**. Excluded the 402 metadata records without images. No images, reviews or new POIs were downloaded for this analysis.

Spherical straight-line distances use Earth radius 6,371,008.8 m and a 3D unit-sphere cKDTree. Radius counts exclude self and exact duplicate coordinates. Global percentages weight each distinct coordinate equally. Verified 100 seeded nearest distances independently against brute-force haversine calculations (agreement within 0.00001 m). These are not walking distances or an assessment of view direction, capture time or scene content.

The input CSV has columns latitude, longitude and city, with one row per available image from the ZIP census. Its SHA-256 is recorded in the results. It is an index of the release, not a new review dataset. It is not committed here; reproduce that census from the release using the image-ID/filename join described in the release audit.

```bash
python -m pip install -r tools/placepulse/requirements-audit.txt
python tools/placepulse/measure_density.py /path/to/image_manifest.csv --output /tmp/density_results.json
```

[Measurement script](../../../../tools/placepulse/measure_density.py). These results use the same NumPy/SciPy audit runtime pins. The measurement does not estimate how many eligible reviews are available around an image or how close review locations are to one another.

## December 21 city-selection follow-up

The [pilot city report](../../PILOT_SCOPE_AND_CITY_SELECTION.md) re-ranks the existing 56-city census without changing these measurements. [Full city comparison](city_screening_2026-12-21.csv) and [reproduction script](../../../../tools/placepulse/screen_pilot_cities.py). Philadelphia leads the stated 500 m neighbor-coverage metric; review yield and local matching remain unmeasured.
