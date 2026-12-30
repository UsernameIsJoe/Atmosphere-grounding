# Current execution register

[Main plan](README.md). Updated December 30, 2026. The previous dated register is preserved in the [snapshot](../archive/pre_phase_reorganization_2026-12-30/repo/12-19%20execution%20plan/EXECUTION_REGISTER.md).

**Current task: P4 review validation.** [P1–P3 pilot protocols are complete and frozen](PILOT_PROTOCOL_RELEASE_V1.md). [Dataset-release requirements](DATASET_RELEASE_BLOCKERS.md) remain tracked for expanded use and P6/P7.

**Active: [P4 review processing](P4_reviews/README.md).** Owner audit: 32 reviews, 73 source units (47 A / 17 B / 9 C). Owner ABC v1 is implemented with 22 local checks and 32 label-free requests prepared. These are development-exposed labels, not independent test accuracy. No live ABC baseline has been recorded.

Next: run the frozen ABC baseline, report label confusion and source preservation, inspect the largest misses, then evaluate stability and untouched/generalization data before scaling. Keep codebook changes separate from evaluation exposure. A decision model remains deferred.

P1–P3 protocol design is closed for pilot release 1.0. The matched dataset, independent geographic partitions and final-cohort target tables are not released; original source-use limits remain enforced. P6 dataset freeze and P7 model training have not happened. No further source/correspondence exploration is a default prerequisite for the approved P4 baseline.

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
