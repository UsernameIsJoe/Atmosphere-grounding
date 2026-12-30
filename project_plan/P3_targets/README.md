# P3 — Place Pulse target preparation

[Main plan](../README.md) · [Decisions](../DECISIONS.md)

**Current status (December 30, 2026):** Split-aware preparation executed: 1,160 held-out comparisons yield 25/30 evaluation target entries with frozen training references; benchmark gate remains open.

## Current documents and evidence

- [Executed target protocol v1](TARGET_PROTOCOL_V1.md)

- [Executed split-aware target preparation](evidence/split_targets_2026-12-30/README.md)

- [Target preparation pilot](evidence/pilot_2026-12-07/README.md)
- [Reusable release audit](../../references/P3/PLACE_PULSE_RELEASE_AUDIT_2026-11-30.md)

## Phase contract

### split-aware Place Pulse target preparation

**Dependencies:** G2. Reuse the audited vote-processing implementation and T12 outputs as development evidence.

**Tasks:** verify image/vote/study joins, ties and exclusions; define rating fitting using only permitted training judgments; retain per-dimension observations, missingness and rating uncertainty. Define location targets from selected rated views using a fixed review-independent rule. Start with per-dimension mean ratings as a transparent candidate only where scale comparability is justified.

**Deliverables:** partitioned vote ledgers, image target table, location target table, scale/normalization specification and independent recount report. See [evaluation protocol](../EXPERIMENT_PROTOCOL.md) for cross-boundary comparisons and separately fitted rating scales.

**Checkpoint G3:** exact ID/order checks pass; masks/counts reconcile; zero-vote entries remain unknown; training fitting cannot consume held-out human judgments. Target uncertainty and sparse views are visible. Do not treat all-vote pilot scores as untouched test targets.

**Milestone MS3:** a benchmark-ready target protocol. If rating scales cannot be compared across partitions, prioritize held-out pairwise ordering and within-partition rank metrics over cross-partition raw-score error.

