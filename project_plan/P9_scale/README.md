# P9 — Evidence-led scale-up

[Main plan](../README.md) · [Decisions](../DECISIONS.md)

**Current status (December 30, 2026):** Conditional on measured pilot bottlenecks.

## Current documents and evidence

- [Execution register](../EXECUTION_REGISTER.md)

## Phase contract

### scale only the demonstrated bottleneck

**Dependencies:** G8, or a documented P6 data-adequacy failure.

**Tasks:** collect additional independent locations if learning curves/intervals indicate scarcity; diversify geography/coverage; improve a defective preprocessing component only with a new diagnostic hypothesis. Consider encoder adaptation only after frozen-feature baselines. Re-estimate resource needs using measured acquisition and inference costs.

**Deliverables:** expanded dataset version, new evaluation release where necessary, scaling report and model card. A viewed test set becomes historical evidence; further tuning needs new untouched evaluation data or an explicitly exploratory claim.

**Checkpoint G9:** show a learning/robustness benefit or stop scaling. Do not count overlapping sites, additional segments or repeat calls as independent sample growth.

**Milestone MS9:** reusable multimodal foundation with known limits, data provenance and stable interfaces. This checkpoint licenses investigation of the two ambitions, not promises of success.

