# P2 — Location association and geographic split

[Main plan](../README.md) · [Decisions](../DECISIONS.md)

**Current status (December 30, 2026):** Setting/source follow-up executed: 100 existing reviews and 25 PP images inspected across the Philadelphia and Cambridge packets; three Cambridge neighborhood development cases prepared. Benchmark membership and geographic independence remain open.

## Current documents and evidence

- [Setting correspondence protocol](SETTING_CORRESPONDENCE_PROTOCOL.md)
- [Executed Philadelphia setting audit](evidence/setting_correspondence_2026-12-30/README.md)
- [Cambridge existing-source crosswalk and three-area development packet](evidence/cambridge_reuse_2026-12-30/README.md)

- [Geometry/split closure and admission ledger](evidence/closure_2026-12-30/README.md)

- [Location definition and grouping methods](../../docs/topics/LOCATION_GROUPING.md)
- [Pilot scope and city selection](PILOT_SCOPE_AND_CITY_SELECTION.md)
- [Philadelphia feasibility](evidence/philadelphia_feasibility_2026-12-21/README.md)
- [Image density screen](evidence/image_density/README.md)

## Phase contract

### location association and geographic split design

**Dependencies:** G1; lightweight descriptive features from P4/P5 may refine the pilot.

**Tasks:** define candidate association distance separately from final location extent; produce a source-membership table; compare fixed neighborhoods with one geographically constrained adaptive method. Use descriptive features only, never emotion targets, to refine boundaries. Record barriers, interiors versus streets, distinct coordinates, review-bearing establishments, repeated observations and spatial extents.

The December 21 agreed [scope](PILOT_SCOPE_AND_CITY_SELECTION.md) starts with **20 candidate locations in one city across two separated districts**, with an initial 600-raw-review inspection cap. These are engineering cases, not a statistically adequate training set. Include sparse, heterogeneous and ambiguous cases rather than selecting only easy examples. A later attempt at city transfer needs independent cities, not merely two districts.

**Deliverables:** candidate-boundary configurations, membership/overlap graph, coverage distributions and a rejection report; provisional geographic train/development/test envelopes. Reserve evaluation regions before descriptor/prompt/model tuning. Freeze final membership and leakage components at P6, rebuilding partitions if newly discovered overlap requires it.

**Checkpoint G2:** every retained observation has traceable membership; no cross-envelope reused source or unresolved overlap; candidate groups have defensible shared setting and reported coverage. A few nearby images are not proof of complete location coverage. If overlap chains collapse most data into one component, revise grouping or sampling; do not split that component to inflate sample count.

**Milestone MS2:** executable location-definition protocol and feasible association yield. Choose the initial method by setting coherence, coverage and bounded complexity; reserve downstream model comparison for development data.

