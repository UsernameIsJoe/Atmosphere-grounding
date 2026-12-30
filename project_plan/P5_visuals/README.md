# P5 — CLIP and attributes

[Main plan](../README.md) · [Decisions](../DECISIONS.md)

**Current status (December 30, 2026):** Design documented; measured descriptor bank and frozen visual cache remain open.

A [coarse CPU semantic-coverage adapter](../P2_locations/evidence/dynamic_cpu_2026-12-30/README.md) was added for the P2 prototype. It is not the full validated entity/property/relationship bank or a completed CLIP cache.

## Current documents and evidence

- [Shared dimensions](../../docs/topics/SHARED_DIMENSIONS.md)

## Phase contract

### CLIP and attribute preparation

**Dependencies:** source feasibility and split envelopes; use the agreed entity/descriptor design.

**Tasks:** cache frozen CLIP image features; define a small first descriptor bank across entities, amounts and relationships/structure; reuse supported extractors where possible. Record units, applicability, visibility, perspective and missingness. Add optional depth/appearance only for a concrete measured need. Build location representatives from the same selected visual set used for target construction initially. Keep additional imagery separately identifiable.

**Deliverables:** descriptor dictionary, extractor/version inventory, image and location feature tables, geometry/visibility diagnostics, CLIP preprocessing/cache manifest, pooling configurations.

**Checkpoint G5:** image identifiers and features align; engineered fixture/invariance tests pass where mathematically expected; no invalid measurements become zeros; CLIP features have finite expected shapes; no raw masks/coordinates/depth are pooled across unrelated viewpoints. Without new annotations, detector accuracy remains inherited/unknown rather than newly measured. Use source confidence only as an extractor diagnostic, not a calibrated truth probability.

**Milestone MS5:** runnable complementary visual routes. Do not wait for a complete ontology: retain a small defensible descriptor subset and document omissions. Test each route's predictive contribution in P8.

