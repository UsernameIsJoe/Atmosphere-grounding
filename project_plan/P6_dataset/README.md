# P6 — Matched pilot release

[Main plan](../README.md) · [Decisions](../DECISIONS.md)

**Current status (December 30, 2026):** Dataset not released. P1–P3 pilot protocols are frozen; execution of the [dataset-release requirements](../DATASET_RELEASE_BLOCKERS.md) and completion of P4/P5 remain necessary. Protocol closure does not imply source clearance or an independent benchmark.

## Current documents and evidence

- [Data definitions](../../docs/topics/DATA.md)

## Phase contract

### freeze a matched pilot release

**Dependencies:** frozen P1–P3 pilot contracts; original G1–G3 source/membership/target checks applied to the actual cohort; P4/P5 representation gates.

**Tasks:** join image/text/target tables; build leakage components from source reuse, near duplicates, overlap and geographic correlation; freeze train/development/test IDs; fit preprocessing on training data only. Create a dataset card with counts by independent component, city, location and dimension. Separate language/source/time coverage from target coverage. Calculate whether uncertainty at available sample size can resolve a meaningful improvement.

**Deliverables:** versioned matched manifest, partition hashes, tensor schema, data-quality report, smoke-batch loader and locked evaluation protocol.

**Checkpoint G6:** no orphan/duplicate IDs or cross-split source reuse; representations use compatible membership; missingness is preserved; baseline counts and uncertainty are reported. If there are too few independent groups for evaluation, authorize an engineering smoke test only and collect more suitable data. No universal sample-size threshold is asserted.

**Milestone MS6:** first frozen multimodal pilot dataset. This is the prerequisite for training claims, not completion of the project.

