# Dynamic location grouping: CPU-only pilot — December 30, 2026

[Current P2](../../README.md) · [Prototype rules](../../DYNAMIC_GROUPING_V0_2.md) · [Revised results](revised_v02/summary.json) · [Validation](revised_v02/validation.json) · [Source descriptors](descriptors.json) · [Checks](checks.json)

**Implemented and tested; semantic superiority is not established. No Runpod was used.** The data are the existing 43 Cambridge source anchors, 214 existing review records and 82 PP image records at 81 camera coordinates. This is a development experiment; no fresh review acquisition, owner relabeling, PP target fitting or predictor training occurred.

## Main comparison on the same coordinate pool

The engineering screen is ≥3 PP coordinates, ≥2 review anchors and ≥10 raw reviews. It does not measure eligible review yield or semantic correctness.

| Method | Unique membership groups | Pass raw-coverage screen | Shared-source components among passing groups | Coordinates covered |
|---|---:|---:|---:|---:|
| Frozen 500 m-wide square method | 20 | 3 | 3 | 45 / 81 |
| 500 m circles | 42 | 41 | 1 | 81 / 81 |
| Bounded geography-only graph | 25 | 12 | 7 | 51 / 81 |
| Anchored dynamic descriptor rule | 25 | 11 | 6 | 49 / 81 |

The square control uses exactly the same cached coordinate pool here; its 20 nonempty cells are not the earlier 22 review-bearing cells, which included empty-view cells. Exact duplicates retain all source seeds. Source-overlap components remain geographically correlated and are not proven independent evaluation units.

The dynamic rule expands beyond the initial 250 m support at **22/43 anchors**, prunes initial support at **7/43**, and leaves four without an initial camera observation. The same seven pruning cases also occur in the geometry-only control; they are not evidence of descriptor-derived semantic boundaries. All 39 nonempty seeded runs converge. Radius, camera-diameter, coordinate-cap, connectivity and stopping invariants pass. The method therefore runs and changes point support; these counts do not establish better location meaning.

## Descriptor contribution and stability

- Compared with the matched geography-only graph, descriptor checks change **4/43 seed memberships**. Much of the result is driven by spatial support and graph connectivity.
- Mean within-group descriptor distance changes from 0.292 to 0.276. This is **in-sample**: the method selects using those same descriptors, so this is not independent coherence or model-accuracy improvement.
- With threshold 0.35, seven seed memberships change and average Jaccard is 0.932; with 0.45, one changes and average Jaccard is 0.992. No threshold is selected for a better-looking metric.
- Moving anchors by 20 m gives average Jaccard 0.962 (0.958 excluding empty/empty cases), but the minimum is zero. The report retains all five low-overlap perturbation cases rather than hiding them behind the average. This is a fixed-candidate-pool development test, not exhaustive coverage of newly reachable views beyond that pool.
- Three shuffled-descriptor controls change 7, 14 and 15 seed memberships, with average Jaccard 0.921, 0.847 and 0.829. These show the feature input can affect selection; they do not validate its semantics or rule out overfitting.

## Rule correction after inspecting exclusions

The three unique descriptor-sensitive exclusions show a green roadside median, a street by sports grounds, and a building-entry/courtyard-like frontage. [Observation notes](excluded_view_diagnostics.json) are assistant diagnostics, not human gold. None independently proves a different place. Appearance homogeneity can remove legitimate complementary area character.

**v0.2 therefore retains a reasoned fringe for every seed and preserves all source data.** It does not add a wrong-location or ABC reject rule. Core membership is unchanged from the first anchored run; the revision improves provenance and handling of uncertainty rather than claiming a semantic accuracy gain. It also fixes the initial report's before/after-dedup count labels. [Initial v0.1 run](initial_v01/summary.json) remains unchanged; [its exact execution code](https://github.com/UsernameIsJoe/Atmosphere-grounding/tree/0ec602ba0c3a1eb08181e3480426ce6a0265c04e/tools/locations) is preserved in Git history.

![Coordinate-support comparison for an MIT-area diagnostic](membership_example.png)

The plotted case illustrates the four-vs-five-coordinate decision. Circles are the initial/maximum search envelopes, not authoritative boundaries. No source photograph is embedded, and the orange fringe is not independently labeled wrong.

## What is implemented and what remains

Implemented: CPU physical-descriptor adapter, initial-core pruning, seeded growth, fixed-profile drift control, bounded extent, optional barrier interface, overlap/dedup source trace, all-seed fringe, geometry/feature controls and perturbation diagnostics.

Still unvalidated: full P5 descriptors, validated P4 text-descriptor integration, real barrier/setting correspondence and performance on a separate geography. The barrier interface passes numerical controls, but **no real barrier layer was supplied**. Raw review sentiment/stars and PP emotion references do not drive boundaries. Keep the frozen square baseline for comparison; do not promote the prototype or silently regenerate P3 targets.

## Verification, runtime and provenance

Fourteen focused numerical/geometry controls pass; they are engineering fault cases, not synthetic natural-language reviews. Validation checks all 82 image hashes/CRCs, 81 alias-pooled nodes, all 43 seed cases, actual input-order invariance, membership bounds, source overlaps and the unchanged owner-reference hash. Current PP targets and frozen protocol hashes remain intact.

Grouping plus sensitivity/controls takes under one second on this run. The successful CPU descriptor run took 14.14 seconds **with 53 cached image outputs**; cold full-frame runtime is not claimed. [Model provenance](model_provenance.json) pins the ONNX model/revision/checksum; weights and source pixels are not committed. [Image acquisition](image_acquisition_manifest.json) reused ten cached views and fetched 72 geometry-selected source views, transferring 30,435,848 range bytes including ZIP directory traffic. No new reviews were downloaded.

An initial local-runtime telemetry attempt was blocked by automatic review because the payload was unverified. The corrected execution disables telemetry before process/import and session initialization and completed with `CPUExecutionProvider`. This does not retrospectively identify the blocked payload. See the [official telemetry API](https://onnxruntime.ai/docs/api/python/api_summary.html#telemetry-events) and [runtime privacy documentation](https://github.com/microsoft/onnxruntime/blob/main/docs/Privacy.md). No Runpod or GPU call was made. Reproduction commands are in the [tools guide](../../../../tools/locations/README.md).
