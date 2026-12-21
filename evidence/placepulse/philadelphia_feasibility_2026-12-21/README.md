# Philadelphia local feasibility — December 21, 2026

[Primary execution plan](<../../../12-19 execution plan/README.md>) · [Pilot scope](<../../../12-19 execution plan/PILOT_SCOPE_AND_CITY_SELECTION.md>) · [Experiment guide](../../../docs/experiments/README.md)

**Receipt state: engineering-only; location/source and benchmark gates remain open.** Philadelphia remains the first city worth investigating, but citywide density has not established a usable image–review cohort. This run tested actual PP metadata, human comparison coverage, official park footprints, neighborhood overlap and nine diagnostic image views. No review corpus was acquired, matched or scored; no model was trained; no human annotation campaign was conducted.

## Executed protocol and sources

The existing range-fetch tool obtained metadata and the archive image index without downloading the full 2.6 GB archive. Its metadata fetch transferred 97,990,063 bytes; later diagnostic image fetching incurred additional central-directory/range traffic, which was not separately metered. The metadata manifest's `image_pixels_downloaded: false` describes that first metadata fetch only. Nine original images were subsequently fetched to transient local scratch for inspection and verified against ZIP CRC and lengths; image hashes/IDs are recorded, pixels are not committed.

- [PP source manifest](pp_metadata_source.json): source URL, table sizes and SHA-256 hashes. Raw votes/voter identifiers are not committed.
- [Official City PPR properties](https://opendataphilly.org/datasets/ppr-properties/): [API provenance](ppr_source.json), 507 returned geometries, explicit `outSR=4326`, no reported transfer-limit truncation. This is a city-property inventory, not all possible review-bearing places and not an authoritative review footprint.
- Projected coordinates use EPSG:26918 (UTM18N). Geometries are made valid when necessary; distance to polygon includes its boundary.
- Two provisional 2 × 2 km windows are centered on the official polygon centroids of Rittenhouse Square and Clarence H Clark Park. A site's centroid determines its inclusion; its footprint/neighborhood may extend beyond the window. These windows are not frozen evaluation boundaries.
- Candidate frame: non-nested PARK/MANAGED_SITE/PATHWAY properties, at most 30 acres; exclude PPR use OPERATIONS. Stable source-ID hash ordering selects at most ten per window, without looking at PP density or emotions. The final frame contains ten Center City and five West Philadelphia properties; all fifteen were retained. An earlier diagnostic included the managed PPR office; it was removed using its OPERATIONS use field before this receipt. No unsuccessful candidate was suppressed based on results.
- Neighborhoods are centroid circles at 250/500 m for comparison, **not adopted final location membership**. Counts distinguish records from distinct coordinates. Exact footprint and 50 m proximity are separate diagnostics; the latter checks all available Philadelphia coordinates and is not restricted to a centroid circle.
- Vote exclusions match the earlier release recount: unknown study/choice/location, self-comparison, or either endpoint missing from the image archive. All six dimensions are retained. An observed coordinate below requires at least one image at that coordinate with votes in every specified dimension; observations are not ratings or evidence of adequate precision.

## Results

Philadelphia has **2,790 location records, 2,782 archived images and 2,684 distinct coordinates**. The vote recount reproduced T12's **1,546,009 accepted global comparisons**, excluding 9,552 rows.

| Diagnostic | 250 m | 500 m |
|---|---:|---:|
| Candidate groups with at least 3 distinct PP coordinates | 8 / 15 | 15 / 15 |
| With at least 3 coordinates observed on all six dimensions | 7 / 15 | 15 / 15 |
| Connected components through shared PP images | 12 | 3 |
| Largest connected component, candidate groups | 2 | 9 |
| Shared-image pairs across the two windows | 0 | 0 |

The components are a **minimum grouping constraint for avoiding shared-image leakage**, not a count of statistically independent samples: nearby disjoint groups can remain spatially correlated. The 500 m groups connect into components of nine, one and five candidate sites. These cannot be shuffled as fifteen independent train/test examples. Coordinate-overlap checks found no additional pairs beyond the shared-image pairs.

**All fifteen official footprints contain zero PP camera coordinates; fourteen have fewer than three distinct coordinates within 50 m of the footprint.** This does not prove no park is visible: a street camera can see into a park. It does show why a listing-centroid radius cannot establish visual coverage of the place discussed by a review.

| Candidate | Distinct coordinates, 250 m | Distinct coordinates, 500 m | Within 50 m of footprint |
|---|---:|---:|---:|
| Daniel Michaux Coxe Park | 5 | 20 | 0 |
| Rittenhouse Square | 4 | 13 | 0 |
| Hawthorne Park | 1 | 11 | 1 |
| Schuylkill River Park | 3 | 14 | 1 |
| Fitler Square | 4 | 19 | 0 |
| June 5th Memorial Park | 2 | 12 | 1 |
| Marian Anderson Recreation Center | 4 | 9 | 0 |
| Schuylkill Banks | 1 | 14 | 3 |
| Julian Abele Park | 2 | 9 | 2 |
| 22nd and Catharine Park | 3 | 9 | 0 |
| Kingsessing Recreation Center | 5 | 12 | 1 |
| 48th and Woodland Playground | 0 | 8 | 0 |
| Garden Court | 3 | 10 | 0 |
| Clarence H Clark Park | 2 | 13 | 1 |
| Grays Ferry Crescent | 0 | 7 | 0 |

Detailed [candidate coverage](candidate_coverage.csv), [image membership](candidate_membership.csv) and [summary including overlap graph](summary.json) preserve the full failures and counts.

## What the images add

The [diagnostic image manifest](image_check_manifest.json) records the three nearest image records to each of three predefined park footprints. This purposive nine-image inspection is neither a representative visibility study nor a new ground-truth dataset.

- **Rittenhouse Square:** nearest sampled coordinates are approximately 97, 125 and 140 m from the footprint. All three views show surrounding streets rather than an evident view into the square.
- **Fitler Square:** approximately 100, 136 and 181 m. The images principally show streets; the middle view includes a green/open edge. The identity and extent of that visible space were not independently verified.
- **Clark Park:** approximately 6, 63 and 124 m. The closest view shows a park-like edge alongside the street; the farther images emphasize residential streets/a tram corridor. No claim of complete park representation follows.

The visible Google copyright year is not an authenticated image-capture date. Temporal alignment with reviews remains unmeasured. These qualitative observations are agent diagnostics, not commissioned human annotations, emotion labels, or measured classifier accuracy.

## Human comparison coverage and target limits

| PP dimension | Images with accepted observations | Median appearances per available image | Within-Philadelphia comparisons | Cross-city comparisons involving Philadelphia |
|---|---:|---:|---:|---:|
| safe | 2781 | 9 | 315 | 24752 |
| lively | 2778 | 6 | 246 | 17859 |
| beautiful | 2763 | 4 | 133 | 10521 |
| wealthy | 2689 | 3 | 107 | 8510 |
| boring | 2658 | 2 | 86 | 6913 |
| depressing | 2635 | 2 | 94 | 7285 |

Most Philadelphia-involving comparisons are against another city. Fitting ratings on Philadelphia-only comparisons would discard most human evidence. Conversely, globally replaying all votes before splitting can reuse held-out outcomes. A split-aware comparison graph/target protocol must therefore be resolved before a benchmark claim; this receipt fits no new ratings or location emotion vectors. Sparse per-image observations, especially for boring/depressing/wealthy, require uncertainty/missingness treatment rather than assuming six precise targets.

## Verification and limits

[Verification receipt](verification.json): all 30 candidate/radius memberships were independently recomputed with WGS84 ellipsoidal geodesic distances; there were zero membership disagreements with projected-circle calculations. Exact-coordinate sharing added no overlooked overlapping candidate pairs. This checks the distance implementation, not the scientific adequacy of circles or footprints. Geometry software: Shapely 2.2.0, pyproj 3.8.0.

Not established: review-source permission, review availability/English eligibility, review-to-scene relevance, actual capture/review date compatibility, the 20-candidate target, independent sample adequacy, final geographic partitions, target uncertainty, or multimodal model performance. No inference from PPR-only coverage to all Philadelphia POIs is justified. Source-use and scene correspondence remain stop conditions for acquisition/modeling, not reasons to force emotion agreement.

## Decision and next bounded packet

1. Keep Philadelphia as a **provisional** front-runner. It passes a raw-coordinate availability check, not the matched-location gate. Do not scale to 600 reviews yet.
2. Retain the constructed multi-image/multi-review location concept. Use actual image context plus descriptive attributes/evidence to assess whether streets and review passages concern a coherent setting. Park listings are discovery anchors, not the definition of the training unit; no image–review pair is manufactured.
3. Next, assess permitted review-source access and candidate-level setting correspondence, starting with Clark Park/Schuylkill Banks and a street-oriented setting. Log rejection and temporal mismatch. Revise discovery windows or add legitimate non-PPR anchors if necessary to reach the agreed 20 candidates, without selecting on emotions.
4. Carry shared-source components into split design and apply spatial buffers. Keep the two windows provisional until image/review membership is known. If permissible coherent yield remains poor, run the same local audit in Portland before accepting a city.
5. Resolve split-aware PP target fitting using the actual cross-city comparison graph. This is a separate benchmark task; neither target counts nor this image check complete it.

## Reproduce

From the repository root, with Python, numpy, shapely>=2 and pyproj installed:

```bash
python tools/placepulse/fetch_metadata.py /tmp/pp_metadata
python tools/placepulse/fetch_philadelphia_parks.py /tmp/philadelphia_feasibility
python tools/placepulse/validate_philadelphia_feasibility.py --metadata /tmp/pp_metadata --parks /tmp/philadelphia_feasibility/ppr_properties.geojson --output /tmp/philadelphia_feasibility
```

The analysis writes coverage, membership, summary and independent-distance verification files. The live City API may change; compare its response hash with the archived provenance before expecting identical results. The nine-image diagnostic manifest records the separate purposive inspection; the analysis command does not fetch image pixels or reproduce qualitative judgments. No paid API, GPU or LLM inference was used; software installation, public-source HTTP and local CPU operations were used.
