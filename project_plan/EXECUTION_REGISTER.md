# Current execution register

[Main plan](README.md). Updated December 31, 2026. The previous dated register is preserved in the [snapshot](../archive/pre_phase_reorganization_2026-12-30/repo/12-19%20execution%20plan/EXECUTION_REGISTER.md).

**Current tasks: [P2 dynamic validation — main method, flowchart, maps and results](P2_locations/README.md) and P4 review validation.** [P1–P3 pilot protocols are complete and frozen](PILOT_PROTOCOL_RELEASE_V1.md). [Dataset-release requirements](DATASET_RELEASE_BLOCKERS.md) remain tracked for expanded use and P6/P7.

**Active: [P4 review processing](P4_reviews/README.md).** Owner audit: 32 reviews, 73 source units (47 A / 17 B / 9 C). Owner ABC v1 is implemented with 22 local checks and 32 label-free requests prepared. These are development-exposed labels, not independent test accuracy. No live ABC baseline has been recorded.

Next: run the frozen ABC baseline, report label confusion and source preservation, inspect the largest misses, then evaluate stability and untouched/generalization data before scaling. Keep codebook changes separate from evaluation exposure. A decision model remains deferred.

P1–P3 protocol design is closed for pilot release 1.0. The matched dataset, independent geographic partitions and final-cohort target tables are not released; original source-use limits remain enforced. P6 dataset freeze and P7 model training have not happened. The owner-requested dynamic P2 work now runs alongside the approved P4 baseline.

## P1–P3 closure work — December 30

[Source inventory](P1_sources/evidence/bounded_source_inventory_2026-12-30/README.md), [geographic baseline/admission ledger](P2_locations/evidence/closure_2026-12-30/README.md) and [split-aware target preparation](P3_targets/evidence/split_targets_2026-12-30/README.md) are executed. No GPU, new review collection or predictor training. Raw PP recount: 1,555,561 rows; zero conservative internal evaluation comparisons; 1,160 reserved comparisons produce 25/30 fixed-reference evaluation location/dimension entries without changing training references. All 15 setting memberships remain unverified; only 2/15 sites have inspected reviews. P1–P3 benchmark gates remain open; do not claim the numeric preparation closes the matched dataset.

Next bounded prerequisite packet: coherent review/image correspondence at legitimate candidate settings, source delivery for those settings, and adequate separate evaluation geography. Retain the implemented pipeline and rerun it when membership changes; do not resume broad model or prompt search to solve this data problem. P4 development can continue alongside it.

## Source/setting follow-up — December 30

Executed [Philadelphia setting audit](P2_locations/evidence/setting_correspondence_2026-12-30/README.md): read all 60 existing reviews and 15 images (six new source views). Source-compatible reports are not new ABC labels or verified identity. Explicit business referents, ambiguous subjects and comparisons remain locally flagged without deleting source or rejecting complementary event/interior experience. Schuylkill footprint-nearest images include two outside the frozen 500 m candidate; no old membership or PP target was changed.

Executed [Cambridge reuse diagnostic](P2_locations/evidence/cambridge_reuse_2026-12-30/README.md): all 43 existing anchors have ≥3 PP coordinates within 500 m, but shared images connect them into one component. Four geometry-only nonoverlap variants are retained. The 500 m-wide variants each have three raw-coverage-screen cells with different source membership; smaller 350 m cells have none. These are development comparisons, not a final radius, city switch or independent confirmation.

The fixed-origin three-area packet contains 40 existing reviews and 10 unique PP images; every selected source was inspected. It is ready as a local weak-association engineering packet, not admitted training data. A retail/named-other-area review under Killian Court and one source-language pt case are recorded without a new automatic filter or ABC relabeling. Near-repeated cameras and strong boundary sensitivity remain visible. Owner ABC reference hash is unchanged. Six fault tests and source/pixel/membership checks pass; no new reviews, human labels, GPU/model calls or PP target changes.

Next: use the finite development packet to refine area membership/coverage and the intended source-delivery plan; do not endlessly re-read the same examples, count overlapping anchors as independent locations or enlarge a GPU run to solve the cohort problem. Any final grouping change requires versioned P2 membership and P3 target/split regeneration. Benchmark G1–G3 remain open.

## Pilot protocol freeze — owner-approved closure

[Release 1.0](PILOT_PROTOCOL_RELEASE_V1.md) closes P1, P2 and P3 for the bounded pilot. P2 selects fixed-origin 500 m-wide squares as the transparent baseline; alternatives remain references. P3 selects frozen training anchors with explicit missing masks. Missing target dimensions do not reopen the phase. Previous entries saying G1–G3 remain open refer to dataset/source execution limits, not the now-complete pilot specification.

P4 is the active next task: use its already prepared 32-review packet, existing owner labels and recorded run bounds. Do not silently expand to the separate Cambridge packet or restart boundary/model searches. This closure itself runs no model, changes no target values and establishes no new source rights or independent accuracy.

## Dynamic P2 implementation — CPU-only owner request

The owner clarified that the intended dynamic method was still pending and explicitly requested implementation/testing without Runpod. [dynamic-region-0.2](P2_locations/DYNAMIC_GROUPING_V0_2.md) and [executed results](P2_locations/evidence/dynamic_cpu_2026-12-30/README.md) now provide the bounded prototype: 43 anchors, 82 PP image records/81 coordinates, local physical-descriptor inference, graph growth/pruning, fixed initial profiles, optional barrier interface, overlap/source trace and all-seed fringe retention. Fourteen numerical controls and real-source checks pass. No PP emotions or raw review sentiment drive grouping; text-descriptor integration remains pending validated P4 evidence.

The same-pool comparison yields 11 raw-coverage-screen dynamic groups in six shared-source components; these are not six proven independent areas. Only 4/43 seed memberships differ from the geometry-only control. Internal descriptor coherence is circular selection evidence, not independent quality. Mean 20 m jitter Jaccard is 0.962 but some cases change completely. All 39 nonempty seeded runs converge; four remain without initial evidence. No real barrier layer was supplied. Retain the square baseline; do not promote the prototype as semantically better.

The initial run is preserved. Inspection of descriptor-sensitive exclusions showed potentially complementary green/sports/building-edge context. v0.2 retains these as auditable fringe rather than deleting source or adding wrong-place/ABC rules; core membership is unchanged. An initial local-runtime telemetry request was blocked by automatic review; disabling telemetry before process/import and session initialization allowed completion. No Runpod/GPU call, raw-review upload, owner-label change, PP-target change or predictor training occurred.

Next: integrate validated descriptive text and real setting/barrier cues, then evaluate unchanged rules on separate geography. Do not select thresholds for better in-sample coherence or restart a larger-model search. The fixed release remains a historical baseline completion; P2 dynamic validation is active rather than silently marked complete.

## Joint P2 development test — December 31

Executed [mixed image/review-node CPU test](P2_locations/evidence/joint_cpu_2026-12-31/README.md): eight establishments, 40 source reviews (35 represented; five temporary scope/language holds), 31 saved image views/30 coordinates. Real local MiniLM embeddings are complete contextual chunks, not validated P4 extraction; image coverage remains coarse proxies. Both node types join growth. Eight engineering checks pass. Mean/distribution variants have identical membership here; six of eight results differ from geography. Twenty-metre seed jitter has mean Jaccard 0.928, minimum 0.400; tighter thresholds change three seeds. This is no accuracy or overfitting verdict. HST exposes missing-initial-image/complementary-evidence limitations. Automatic complementary joining and real barrier/shrink tests remain pending. No Runpod, target/owner-label edits, frozen-release changes or training admission.

## P2 reporting and navigation correction — December 31

The P2 phase README now owns the current method, implemented-versus-proposed table, process flowchart, actual-coordinate source map, geography-versus-similarity case maps, per-seed stability figures, code links and bounded next actions. The root README, plan, technical topic and agent instructions point there first. Dated evidence remains unchanged for reproduction and historical comparisons. A new plotting script builds the figures from saved results without inference. This correction runs no grouping model, changes no memberships or targets and preserves frozen contracts.

## P1, P3 and P4 report audit — December 31

Replaced link-only/completion notices with main phase reports: [P1 source coverage and handoff](P1_sources/README.md), [P3 frozen-anchor process and actual target-support masks](P3_targets/README.md), and [P4 owner ABC definitions, implemented process and unrun live baseline](P4_reviews/README.md). Each includes a flowchart, source-based figures, scripts, limitations and concrete next action. Clarified protocol closure versus dataset delivery, older Philadelphia targets versus current Cambridge membership, and reference/mechanical checks versus model performance. Synchronized main-plan status and agent navigation; corrected its stale P2 prose as well. Recounted the P1 60-record/two-site inventory and reran seven P3 contract tests successfully. P4 private-reference tests and model calls were not rerun. Existing evidence, owner labels and all frozen contracts remain unchanged; new figures are derived from public saved receipts.
