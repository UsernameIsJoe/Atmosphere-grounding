# P11 — Category expansion simulation

[Main plan](../README.md) · [Decisions](../DECISIONS.md)

**Current status (December 30, 2026):** Optional future branch using existing references.

## Current documents and evidence

- [Long-term extensions](../LONG_TERM_EXTENSIONS.md)
- [Historical proposals](../../references/P11_P12/REVIEW_VALIDATION_AND_EMOTION_EXPANSION.md)

## Phase contract

### simulate category expansion with existing references

**Dependencies:** reusable foundation, clean base checkpoints and a specified expansion learning signal. Can run independently of P10.

**Tasks:** retrain from a clean base with one PP dimension's supervision withheld; learn its candidate score using review-derived weak information and/or an emotion-description module; compare against the same pretrained foundation without PP grounding and review-only weak learning. Repeat across dimensions as resources allow.

**Checkpoint G11:** assess held-out-category ranks against untouched existing PP judgments and retention of trained categories. Match weak information and tuning budgets. The six-supervised checkpoint cannot count as never having seen the withheld dimension. Existing PP labels used to select a method cannot also be the final untouched evaluation of it.

**Milestone MS11:** evidence for or against human-grounded extension under a known-label simulation. Success is not automatic validation of a truly new category.

