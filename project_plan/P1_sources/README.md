# P1 — Usable data sources

[Main plan](../README.md) · [Decisions](../DECISIONS.md)

**Current status (December 30, 2026):** Existing Philadelphia source inventory verified; the original 214 Cambridge reviews at 43 anchors now have a direct PP geographic crosswalk. No new reviews collected; benchmark source-use/delivery gate remains open.

## Current documents and evidence

- [Existing Cambridge source reuse and PP crosswalk](../P2_locations/evidence/cambridge_reuse_2026-12-30/README.md)

- [Bounded inventory closure](evidence/bounded_source_inventory_2026-12-30/README.md)

- [Source feasibility](evidence/review_source_feasibility_2026-12-21/README.md)

## Phase contract

### establish usable data sources

**Dependencies:** G0.

**Tasks:** distinguish release availability from local bytes and permitted reuse; inventory Place Pulse image pixels/metadata/votes; verify intended use and storage for each review/image source; build acquisition manifests and a small deterministic sample; record languages, dates and missing capture-time metadata. Search PP-dense areas rather than assuming Cambridge is adequate.

**Deliverables:** source-use matrix, sample manifests, acquisition/caching plan, exclusions and cost-per-usable-example estimate.

**Checkpoint G1:** at least one feasible permitted image-and-review source combination is documented. The repo already flags Google Maps Platform restrictions; existing access or public visibility is not sufficient evidence of permitted ML use. Consult the applicable agreement rather than presuming the old pilot authorizes a new training corpus. If unavailable, pursue licensed/reusable reviews or change the data scope; do not silently scrape a substitute.

**Milestone MS1:** usable data access path. No bulk collection or model fitting before this gate for the affected source.

