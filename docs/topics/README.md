# Current working topics

## Current review eligibility, December29

[Owner-ABC v1](REVIEW_ABC_CODEBOOK_V1.md) refines source-first review processing with the32-review human audit. [Local implementation receipt](../../evidence/placepulse/review_abc_refinement_2026-12-29/README.md) and [next validation](../experiments/REVIEW_ABC_VALIDATION_PLAN.md). Older claim/descriptor topics remain separate; no new emotion target or architecture replacement.

Updated December 19, 2026 (America/New_York). [Today's development](../milestones/2026-12-19.md) · [Reading guide](../README.md) · [Status](../STATUS.md) · [Checklist](../CHECKLIST.md)

Execution order and milestone gates: [project plan](<../../12-19 execution plan/README.md>) · [live register](<../../12-19 execution plan/EXECUTION_REGISTER.md>). Definitions below remain authoritative for their topics.

| Topic | Owns | Current work | Existing evidence to read |
|---|---|---|---|
| [Review processing](REVIEW_PROCESSING.md) | Original and linked-statement text representations | Preserve evidence–experience/emotion relationships and explain embeddings/projections; proposed, not run | [Directional and embedding studies T05/T10](../experiments/README.md) |
| [Review validation and emotion expansion](REVIEW_VALIDATION_AND_EMOTION_EXPANSION.md) | Larger research ambition and the roles of the two emotion sources | Clarify validation, separate-model comparison and expansion protocols; proposed, not executed | [Prior LLM findings](../experiments/README.md) |
| [Method](METHOD.md) | Units, information roles and evaluation principles | Maintain consistent project constraints | [Experiment guide](../experiments/README.md) |
| [Attributes and evidence vectors](SHARED_DIMENSIONS.md) | Entity inventory, descriptor meanings, text conditions and bridge validation | Define operations and validate cross-modal meanings; T3/I1 | [Directional and embedding studies T05/T10](../experiments/README.md) |
| [Model architecture](MODEL_ARCHITECTURE.md) | Compact fusion and attribute-conditioned fusion with reviews retained at inference | Select and validate small-model candidates and image-to-location transfer; A1/A2/M1/M2 | [Completed LLM studies T04–T10](../experiments/README.md) |
| [Location grouping](LOCATION_GROUPING.md) | Local boundaries and geographic association | Define and inspect usable local groups; L1/D1 | [Measured image density](../../evidence/placepulse/DENSITY.md) |
| [Data and human targets](DATA.md) | Available corpora, processing tools, provenance and missingness | Split-aware targets and location aggregation; P1/V1 | [Rating pilot T12](../../evidence/placepulse/pilot_2026-12-07/README.md) |

These documents own the current design. A completed component test does not validate the full system. Full protocols and raw results remain in their original preserved locations, linked by the experiment index.

## Implemented review contract

[Review codebook v0.2](REVIEW_CODEBOOK_V0_2.md) has an implemented contract and [actual diagnostic test results](../../evidence/placepulse/review_v0_2_test_2026-12-27/README.md). Mechanical checks pass, but scope/attribution/mapping failures prevent full-batch readiness. Next is targeted repair and bounded end-to-end retest. [V0.1](REVIEW_CODEBOOK_V0_1.md) remains the earlier engineering prototype, not an implementation or validation of v0.2.
