# Joint location development test — December 31, 2026

[Phase P2](../../README.md) · [Previous image-led experiment](../dynamic_cpu_2026-12-30/README.md)

**Executed locally on CPU. This tests mixed-node growth with real review embeddings and saved coarse image proxies. It does not validate the full proposed cross-modal location method.** No Runpod, paid GPU, predictor training, PP emotion-target input or new human labels. Frozen release 1.0 and the earlier experiments remain unchanged.

## Scope and representations

The frozen three-area Cambridge development packet determines the eight review establishments and 40 source reviews. The image pool is all saved image coordinates within 500 m of those eight establishments: **31 views at 30 distinct coordinates**. This differs from the earlier 43-anchor frame; do not compare their group totals as an improvement metric. These overlapping development seeds are not eight independent test locations.

Review text is encoded locally with quantized all-MiniLM-L6-v2 (384 dimensions), an inexpensive engineering encoder, not a selection/replacement of the project's intended main encoder. Exact contiguous source chunks are pooled into reviews, then equally into establishments. **These are complete contextual source chunks, not validated P4 descriptive/linked-statement extraction.** They can contain names, appraisal and emotions; semantic similarity therefore does not establish spatial similarity. The source text is never sent to a remote embedding service. Model revision and file hashes are in [model provenance](text_model_provenance.json).

Five reviews are held from these temporary features: the unresolved shopping/“Time square” referent under Killian Court, three HST reviews without scoped spatial experience for this experiment, and one Portuguese review pending language handling. Thirty-five reviews yield 37 chunks. These are assistant development scope decisions, not owner ABC labels, generic rejection rules, identity proof or source deletion. The clean-bathroom experience remains included. Every original review remains in the historical source. [Scope manifest](review_scope_manifest.json) records exact offsets and source hashes without publishing another full-text copy.

Images use the previous model-derived 11-category pixel-coverage descriptors. They are measurements of a coarse segmentation model's predictions, **not validated image attributes or the full P5 entity/property/relationship/structure bank**. No pixels were newly inferred in this run. Text cosine similarity and image Hellinger distance are evaluated within their own channels; their vector spaces are never directly compared.

## Rules actually implemented

- Initial radius 250 m; every represented image-coordinate and review-establishment node inside contributes. No random representative selection or two-medoid sampling.
- Within each modality, occupied 100 m bins have equal total profile weight; nodes inside each bin share that weight. Text first pools chunks into reviews and reviews into establishments. This prevents chunk count and dense sampling from simply becoming extra votes. It retains minority observations rather than choosing a single majority category.
- Initial nodes connect through a virtual seed center. This is bounded neighborhood support, not proof of traversability; no actual barrier layer was available. Later nodes need an edge of at most 250 m to accepted support.
- Both node types can join growth. Radius is capped at 500 m and pairwise node diameter at 750 m. All initial nodes remain; semantic disagreement alone does not prune sources. At most 12 growth rounds, canonical order.
- Image candidates need Hellinger distance ≤0.30; review-place candidates need cosine ≥0.45, against both initial and current same-modality support. The mean control uses aggregate profiles; the distribution variant also allows matching a retained individual profile. These are declared engineering thresholds, not learned/calibrated values.
- Missing initial modality cannot bootstrap itself through similarity. Unrepresented or incompatible candidates remain in complete per-seed fringe. Complementary/dissimilar evidence is **unresolved**, not classified as irrelevant or automatically accepted.
- PP scores are not loaded. Only source geography, saved image coverage and source review text enter this experiment. Review emotions may remain in source context; no review or PP emotion vector is a grouping target.

This is **two separate representation channels coupled by the same spatial graph**, not learned image–text alignment or a proven joint semantic score. Automatic complementary joining, validated descriptive features, shared attributes and real barriers remain untested. Shrink decisions from real setting/barrier evidence were not tested.

## Executed comparisons

All three controls use exactly the same eight seeds and 38 nodes. Counts of additions/fringe are assignments across seeds, so a source can appear more than once.

| Method | Unique memberships | Seeds that expand | Image additions | Review-place additions | Changed vs geography |
|---|---:|---:|---:|---:|---:|
| Geography only | 5 | 8/8 | 26 | 13 | — |
| Same-modality mean similarity | 6 | 7/8 | 15 | 8 | 6/8 |
| Retained-distribution similarity | 6 | 7/8 | 15 | 8 | 6/8 |

Both image and review-place nodes actually entered growth. Reversing image feature assignments while keeping geography fixed changes 4/8 seed results; reversing review-place vectors changes 5/8. This shows both channels affect the algorithm; it is not a quality test or a statistical permutation test. The distribution extension changes **zero** memberships versus the mean control here; no benefit demonstrated.

Eight engineering checks pass: source hashes; allowed node fields without PP targets; initial observation retention; modality weight sums; input order invariance; radius/diameter bounds; complete fringe; duplicate-node invariance. Duplicate-node testing does not validate duplicate-review detection or all extraction behavior. See [machine-readable summary](summary.json), [memberships](memberships.json) and [source provenance](source_provenance.json).

There are 32 seed-position perturbations: ±20 m on each axis, with source nodes fixed. Mean membership Jaccard **0.928**, minimum **0.400**. Loosening text/image thresholds to 0.40/0.35 changes 0/8 results; tightening to 0.50/0.25 changes **3/8**. This is limited local sensitivity, not evidence against overfitting or generalization error. The full local test/inference takes approximately **1.3 seconds**, excluding environment/model installation and downloads; it reuses image features and is not full-pipeline throughput.

## Concrete behavior and biggest gap

Sennott's neighborhood starts with two represented nodes. Geography admits eight nodes; both similarity variants admit five, including the Clement Morgan review-place node. This demonstrates real review-place participation and a feature-dependent boundary, **not that five is the correct boundary**.

HST has no image coordinate inside its initial radius. It starts with two review-place nodes; geography reaches six nodes, while similarity remains at two. A clean indoor-bathroom report is legitimate experience but does not supply an image descriptor. Automatically rejecting it as a mismatch would be wrong; automatically adding nearby street images would also lack corroboration. It stays documented with missing modality and fringe. This exposes the most concrete current failure mode: **sparse or complementary modalities cannot be resolved by same-channel similarity alone**.

Next work should define and test missing-modality/complementary association on explicit source examples, connect validated P4 evidence and the intended P5 attributes, and use a separate geographic holdout before threshold selection. Do not optimize these eight seeds or call added groups an accuracy gain. No accuracy/confusion matrix exists for location boundaries because no independently audited boundary labels exist. Training admissions remain zero.

## Reproduction

Use Python 3.12, numpy 2.3.5, onnxruntime 1.32.0, tokenizers 0.21.4 and pyproj 3.8.0. The first attempt encountered an API mismatch with tokenizers 1.0.1 before inference; pinning 0.21.4 fixed it. Weights and tokenizer stay outside the repo. Download the files in the model provenance from the exact revision of [the ONNX model repository](https://huggingface.co/Xenova/all-MiniLM-L6-v2); save that provenance as `provenance.json` in the same local cache. Hashes are checked before loading. The original [model card](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) describes the sentence representation; the conversion card specifies mean pooling and normalization.

From repository root:

```bash
ORT_DISABLE_TELEMETRY=1 python tools/locations/test_joint_pilot.py --model-cache /absolute/local/model/cache
python tools/check_repository.py
```

The adapter also disables ONNX telemetry before session creation and asserts CPUExecutionProvider only. The versioned [configuration](../../../../configs/locations/joint_development_v03.json) and [implementation](../../../../tools/locations/test_joint_pilot.py) are separate from frozen release 1.0. [Artifact hashes](artifact_manifest.json) cover the executed evidence, code and configuration.
