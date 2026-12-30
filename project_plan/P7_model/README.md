# P7 — First model

[Main plan](../README.md) · [Decisions](../DECISIONS.md)

**Current status (December 30, 2026):** No trained multimodal pilot model yet.

## Current documents and evidence

- [Model architecture](../../docs/topics/MODEL_ARCHITECTURE.md)
- [Project diagrams](../../docs/project_explained/README.md)

## Phase contract

### train the first model

**Dependencies:** G6.

**Tasks, in order:** constant/regularized linear baselines; compact visual-only and review-only predictors; original-review multimodal fusion; then add linked statements and the measured descriptor bank. Keep frozen encoders initially. Expose pre-output features and save modules separately. Run tiny-batch fitting and masked-loss checks on training data before real comparison.

**Deliverables:** model configs, training curves, predictions, artifacts and cost ledger; initial development report; a callable inference interface accepting images and reviews of the defined location. The first full model follows candidate 1; diagnostic reduced-input models establish its contribution, not a change to its deployment premise.

**Checkpoint G7:** reproducible finite training, correct masks/gradients, inverse normalization and inference without labels. Demonstrate loader/metric correctness before interpreting performance. No requirement to beat every baseline to establish engineering completion; if learning fails, return to data/targets/capacity before adding complexity.

**Milestone MS7:** first reproducible end-to-end multimodal model, with performance status explicitly provisional.

