# P8 — Contribution tests

[Main plan](../README.md) · [Decisions](../DECISIONS.md)

**Current status (December 30, 2026):** Not run; depends on P7.

## Current documents and evidence

- [Experiment protocol](../EXPERIMENT_PROTOCOL.md)

## Phase contract

### establish what contributes

**Dependencies:** G7. Use the [experiment matrix](../EXPERIMENT_PROTOCOL.md).

**Tasks:** isolate CLIP, attributes, original text and linked statements; compare candidate 2 against compact fusion; test shuffled associations and disrupted evidence–experience links; test source subsampling, location-definition sensitivity and optional image-level visual initialization. Keep matched data, seeds and tuning budgets.

**Deliverables:** ablation report, paired uncertainty intervals, learning curves and robustness/cost tables; documented keep/drop decisions for each component. For grouping variants, use common geographic evaluation envelopes and compatible source cohorts; distinguish target changes from model gains.

**Checkpoint G8:** select the simplest model supported by development evidence. Record a practical effect threshold before comparisons. A confidence interval spanning zero means unresolved benefit, not proof of equivalence. Run a frozen final test after selection; do not tune on its results. Bridge claims require interaction-specific evidence, not multimodal accuracy alone.

**Milestone MS8:** evidence-backed foundation or a documented negative result. If attributes/linked text/conditioning fail to help, retain the finding and narrow the architecture. The project does not depend on every proposed branch succeeding.

