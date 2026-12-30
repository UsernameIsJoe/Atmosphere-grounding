# P4 — Review processing

[Main plan](../README.md) · [Decisions](../DECISIONS.md)

**Current status (December 30, 2026):** Active: owner ABC v1 and local pipeline checks are implemented. Live ABC baseline and independent evaluation remain open.

[P1–P3 pilot protocols are complete](../PILOT_PROTOCOL_RELEASE_V1.md). Proceed with the existing prepared 32-review validation packet; benchmark dataset requirements do not reopen the bounded source/geometry design work. No additional transfer or model run is included in this documentation freeze.

## Current documents and evidence

- [Current owner ABC codebook](../../docs/topics/REVIEW_ABC_CODEBOOK_V1.md)
- [Review processing method](../../docs/topics/REVIEW_PROCESSING.md)
- [Human audit summary](human_audit/README.md)
- [Human audit and current implementation receipts](evidence/review_abc_refinement_2026-12-29/README.md)
- [Validation plan](VALIDATION_PLAN.md)
- [Review tools](../../tools/reviews/README.md)
- [Prior experiments and lessons](../../references/P4/README.md)

## Phase contract

### review codebook, extraction and encodings

**Dependencies:** source feasibility and provisional split envelopes. Adapt accepted components; do not restart model-capacity/probability studies.

**Tasks:** establish the [codebook contract](../DATA_AND_CODEBOOK.md); scope/gate reviews; preserve original wording; extract target-linked evidence, activities, atmosphere, personal emotion, qualifiers and supported relationships. Record explicit statements separately from optional inference. Encode original text and a stable serialization of linked statements. Preserve descriptor membership for candidate 2.

**Deliverables:** versioned codebook, prompt, schema, examples with provenance, abstention rules, raw responses and validation report; original/linked embedding caches with encoder revisions; deterministic serialization/pooling configuration.

**Checkpoint G4:** all admitted records satisfy schema and exact quote-offset checks; failures are quarantined, never silently repaired into evidence. Report abstention, retention, invalidity and transformation consistency. The owner development reference supports diagnostic agreement checks; it does not establish independent or generalizable semantic accuracy. Deterministic checks and multiple LLMs cannot establish that accuracy. If interpretation is unstable or misattribution persists, keep original text as the baseline and simplify/disable the linked branch rather than endlessly enlarging models.

**Milestone MS4:** traceable review-input pipeline with measured engineering reliability and explicitly unknown semantic accuracy.

