# Dynamic location prototype — dynamic-region-0.2

[Current P2](README.md) · [Original proposal and references](../../docs/topics/LOCATION_GROUPING.md) · [Executed test](evidence/dynamic_cpu_2026-12-30/README.md) · [Configuration](../../configs/locations/dynamic_prototype_v02.json)

**Implemented and CPU-tested; not promoted over the fixed baseline.** This implements the anchor-based growth/shrinking component of the owner's proposal. Validated text descriptors and a real barrier layer remain integration/validation work. The frozen square baseline is a comparator, not a replacement for the intended dynamic method.

## Executed rules

1. Use the same 43 existing Cambridge review anchors and all PP views in their prior 500 m crosswalk. The 82 image records form 81 camera-coordinate nodes; aliases are pooled before grouping. PP emotion scores, human comparison outcomes, review star ratings and review sentiment do not enter grouping.
2. Initialize at observed camera coordinates within 250 m of each anchor. Four anchors have none and remain explicitly pending; do not force an unrelated view into a group to meet coverage counts.
3. Build a graph with a 250 m maximum observation gap. A gap is missing spatial support, not proof of a road/river barrier. Optional supplied barrier geometry blocks intersecting edges; no real barrier dataset was supplied in this run.
4. Select up to two representative descriptor profiles from the initial connected core, retaining heterogeneous core patterns. Prune disconnected/outlying initial camera support while retaining its provenance. The 11 descriptor dimensions are disjoint pretrained semantic-region coverage fractions; they are coarse unvalidated physical proxies, not the full P5 bank or identity truth.
5. Grow along the graph only when a new view resembles a fixed initial profile under Hellinger distance ≤0.40. Do not rely only on resemblance to the newest accepted neighbor: gradual chains can drift away from the starting setting. Stop at convergence or 12 rounds, with a 500 m anchor-radius bound, 750 m camera-node diameter and 128-coordinate cap. The camera-diameter rule is distinct from the maximum full extent of all associated review anchors.
6. Record overlapping memberships and source reuse. Exact image-and-review membership duplicates merge only with all seed provenance retained. Near duplicates are flagged; overlap components are minimum leakage constraints, not proven statistically independent areas.
7. Associate review anchors geographically with the resulting camera support; report raw review counts, not ABC-eligible yield. Preserve original/full-review context and explicit alternate referents. No individual image–review pair, new ABC gate, emotion target or automatic training admission is created.
8. **v0.2 fringe rule:** keep every geographically eligible unselected coordinate and its reason for every seed, including empty/duplicate seed cases. Descriptor disagreement is not proof of another place. A green edge, sports field, indoor experience or other complementary component must not be silently deleted or assigned a wrong-location label.

Region output is coordinate membership plus source/iteration trace and fringe. It is not an authoritative cadastral polygon. Source pixels remain local; only derived descriptors, memberships, provenance and plots are published.

## CPU descriptor adapter and limitations

A pinned ONNX SegFormer-B0 ADE model computes vegetation/water/building/path/amenity/people/vehicle coverage plus road/sky/ground/residual categories on CPU. This matches part of the shared entity inventory but does not implement validated instance counts, arrangement, relationships, depth or semantic identity. Text-descriptor integration requires source-linked descriptive evidence from P4; raw affective review embeddings are not substituted for it.

The runtime explicitly sets `ORT_DISABLE_TELEMETRY=1` before native import and calls `disable_telemetry_events()` before session creation. An earlier telemetry attempt was stopped by automatic review; the corrected local run completed. No Runpod tool/API, GPU execution provider or external image-inference upload is used. Pretrained weight download is separate from local image inference.

## What can be concluded

All boundedness, source-provenance, alias, order and stopping checks pass. The method truly changes support, with 22 seeds expanding and seven pruning initial support. However, descriptors alter only 4/43 memberships compared with the equivalent geography-only graph. Lower within-group descriptor distance is an in-sample selection effect, not proof of semantic improvement. Independent location accuracy is unknown.

The default 0.40 threshold is retained as a provisional development setting; 0.35/0.45 are sensitivity checks, not a search for an attractive score. Average 20 m anchor-jitter overlap is about 96%, with complete changes in some cases. Four uninitialized cases, close camera viewpoints, shared sources and absent real barriers remain explicit.

Next: verify descriptive text/feature and real setting/barrier cues before considering promotion, then test unchanged rules on a separate geography. Do not expand parameter/model searches or claim the current 11 raw-coverage-screen groups are 11 independent training examples. P1/P3 contracts and all previous target values remain unchanged.
