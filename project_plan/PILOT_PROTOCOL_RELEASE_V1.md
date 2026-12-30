# P1–P3 pilot protocols — release 1.0

**Scope clarification:** this release froze the fixed P2 baseline. The owner subsequently requested implementation of the intended dynamic method. [Dynamic-region-0.2](P2_locations/DYNAMIC_GROUPING_V0_2.md) is now implemented and CPU-tested, with validation active. This release's pinned contract/configuration files remain unchanged; it does not mark the broader dynamic method finished.

**Frozen December 30, 2026 by owner instruction. P1–P3 pilot protocol work is complete; P4 is active.**

| Phase | Frozen version | Completion |
|---|---|---|
| [P1 sources](P1_sources/SOURCE_PROTOCOL_V1.md) | source-pilot-1.0 | Complete for the existing bounded scope; source inventory and provenance fixed |
| [P2 locations](P2_locations/LOCATION_PROTOCOL_V1.md) | locations-square-1.0 | Complete: fixed-origin, non-overlapping 500 m-wide square baseline |
| [P3 targets](P3_targets/TARGET_PROTOCOL_V1.md) | targets-anchor-1.0 | Complete: training-only fit, frozen-anchor held-out references, coordinate-balanced aggregation and missing masks |

[Release manifest](pilot_protocol_release_v1.json) records protocol/configuration hashes and the frozen local development packet. [Dataset-release requirements](DATASET_RELEASE_BLOCKERS.md) retain the original source/benchmark gates. This is a **protocol release**, not a new permission grant, completed matched dataset, trained model or independent accuracy result.

The primary location baseline is an intentionally simple development choice. Prior circle, shifted-grid and smaller-cell results remain available; they do not need further tuning before P4. The current three-area square packet is for local engineering. Earlier Philadelphia circle target tables validate the target machinery; they are not silently reassigned to the square cells. New matched membership/target execution belongs to the subsequent dataset release.

Your 32-review/73-unit annotation reference, ABC codebook and frozen P4 baseline remain unchanged. No new reviews, labels, GPU/model calls or target values were created for this closure.

**Next:** execute the existing [P4 validation plan](P4_reviews/VALIDATION_PLAN.md) within its recorded authorization and run limits. Preserve the frozen inputs; report diagnostic agreement, invalidity, largest misses and exposure limits. Larger dataset source delivery and independent geography remain tracked separately.

Future changes to a frozen protocol/configuration require a new version and decision entry. Navigation/status pages may evolve; historical evidence and prior failures remain preserved.
