# Cambridge existing-corpus reuse — December 30, 2026

[Current P2](../../README.md) · [Correspondence protocol](../../SETTING_CORRESPONDENCE_PROTOCOL.md) · [Summary](summary.json) · [Validation](validation.json) · [Provenance](manifest.json)

**New executed crosswalk, reusing the original 214 reviews at 43 anchors.** The earlier city-density screen did not join these actual anchors to PP images. No reviews were newly collected, no city switch is adopted, and no training or independent evaluation claim follows.

All 43 original source IDs reconcile with their collected review counts. The corpus has 213 source-language `en` records and one `pt` record; language metadata is not new eligibility gold. Exact text duplicates were not found. Existing publication-time fields are retained, but PP capture dates remain unknown.

## Radius and overlap result

| Diagnostic neighborhood | Anchors with PP coverage | Anchors with ≥3 distinct PP coordinates | Shared-image components |
|---|---:|---:|---:|
| 250 m | 39 / 43 | 4 / 43 | 21 |
| 500 m | 43 / 43 | 43 / 43 | 1 |

The 500 m union contains 82 image IDs at 81 coordinates. **These are 43 source anchors, not 43 independent training locations.** All 43 connect through shared PP images, so randomly assigning the anchors to train/test would leak source content. [Anchor coverage](anchor_coverage.csv) and [anchor membership](anchor_membership.csv) retain all anchors, including failures at 250 m.

## Non-overlap area diagnostic

The [cell table](neighborhood_cells.csv) and [source membership](cell_source_membership.csv) test simple geometry without looking at PP emotion scores or favorable review semantics:

| Square width | Origin | Review-bearing cells | Cells passing the raw-coverage screen |
|---|---|---:|---:|
| 350 m | Fixed | 28 | 0 |
| 350 m | Shifted half a cell | 32 | 0 |
| 500 m | Fixed | 22 | 3 |
| 500 m | Shifted half a cell | 20 | 3 |

The screen requires ≥3 distinct PP coordinates, ≥2 existing review anchors and ≥10 raw reviews. Raw coverage is not eligible-review yield. All cells are preserved, not only the passing ones.

A 350 m square's diagonal is below 500 m, bounding any within-cell anchor/image separation. The previously discussed **500 m-wide square** is a separate area-centered interpretation: its corners are about 354 m from its center, while opposite members can be about 707 m apart. These are distinct association/extent choices, neither silently adopted as the final unit. The 500 m-width diagnostic was examined after the smaller-cell failure; these are development comparisons, not independent confirmations.

No source ID or camera-coordinate alias repeats between cells **within one grid**. Different grid variants reuse the source data and cannot be pooled as independent examples. Adjacent cells are spatially dependent. Although the count stays at three under the 500 m shift, the selected places change; this is boundary sensitivity, not proof of stable membership or a city-transfer benchmark.

## Frozen development inspection packet

[Development packet](development_packet.json) includes all three passing fixed-origin 500 m-wide cells, with 10 unique PP images and 40 original reviews from eight anchors:

- Sennott Park / Robert Paine Square area: 3 PP coordinates and 10 raw reviews.
- Greene-Rose / Clement Morgan / Shallow Playground area: 3 PP coordinates and 15 raw reviews.
- MIT-area anchors: 4 PP coordinates and 15 raw reviews.

This packet is a local development aid with source hashes and explicit uncertainty, not a final grouping or an automatically admitted training set. No new human labeling or model run is implied. [Observed review issues](development_review_issues.json) retain a retail/named-other-area passage filed under Killian Court and the source-language `pt` case. The entire source reviews remain unchanged; no hardcoded reject rule or replacement ABC label is added. Classrooms, interiors and outdoor experiences can be legitimate complementary area inputs.

All **40 reviews and all 10 selected PP images have now been inspected**. [Inspection receipt](development_inspection.json), [source-image manifest](image_manifest.json) and [visual observations](development_image_observations.json) preserve the result. Image bytes, sizes and ZIP CRCs verify. The views predominantly sample neighborhood streets, building frontage and campus edges; they do not depict every park or interior experience. This does not by itself invalidate a neighborhood unit, and it does not establish full visual coverage. Two MIT-area cameras are only about 24 m apart, so distinct coordinates are not automatically independent visual evidence.

[Boundary sensitivity](boundary_sensitivity.json) makes the instability explicit: best review-anchor Jaccard overlap with the shifted passing units is 0, 0.5 and 0 for the three fixed-origin candidates. No final boundary is chosen from these results. The packet is ready for local engineering work under weak area association, while benchmark training-admission remains false. No review text is sent to a new external model and no new annotation campaign is started.

The current PP targets remain unchanged because these memberships have not been adopted. A final location decision would require new versioned memberships, setting/coverage checks, a leakage-safe evaluation geography and target preparation. Existing source-use/delivery uncertainty remains explicit; a geographic crosswalk is not external reuse permission.

## Reproduce

```bash
python tools/pilot/cambridge_reuse_crosswalk.py --metadata /path/to/pp_metadata --output /tmp/cambridge_reuse
python tools/pilot/validate_cambridge_reuse.py --output project_plan/P2_locations/evidence/cambridge_reuse_2026-12-30 --metadata /path/to/pp_metadata
```

The builder emits geographic tables and manifests. The checked-in development packet freezes the selected inspection cases; raw review texts remain in the original preserved corpus. Validation independently recounts source joins, distances, overlap traversal, cell assignments, coordinate aliases and packet hashes. No individual image–review training pairs or emotion labels are generated.
