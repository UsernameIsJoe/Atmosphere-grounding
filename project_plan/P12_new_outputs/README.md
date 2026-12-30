# P12 — New emotion outputs

[Main plan](../README.md) · [Decisions](../DECISIONS.md)

**Current status (December 30, 2026):** Research branch; no validated new targets claimed.

## Current documents and evidence

- [Long-term extensions](../LONG_TERM_EXTENSIONS.md)

## Phase contract

### investigate genuinely new emotion outputs

**Dependencies:** G11 or a written exploratory alternative, reusable natural-language inputs and an operational target definition.

**Tasks:** identify review-supported categories with enough independently authored reports and distinguishable definitions; define whether the output predicts an expressed atmosphere appraisal, reported personal feeling or another observation. Specify weak targets and missingness; add a small output module without losing six-dimensional performance. Keep input reviews separate from reference reviews.

**Checkpoint G12:** test geographically held-out prediction of independently authored explicit reports, paraphrase robustness, negative controls, and original-six retention. Report selection bias and automatic extraction uncertainty. No-new-annotation diagnostics can support review-expression prediction; they do not establish calibrated emotional intensity or population-wide feelings. If an independent reference cannot be operationalized, label outputs exploratory semantic scores and do not claim validated emotion measurement.

**Milestone MS12:** a bounded extension result and model card, including unsuccessful categories. The image-only and category-expansion branches may be combined later only after their separate evidence requirements are met.

## Execution cadence and resources

Use stage-gated work packets rather than a fabricated calendar. First complete P0/P1, then the P2 feasibility packet; P4/P5 can run in parallel on authorized material. At each milestone record outputs, unresolved questions, cost and the next dependency. Estimate duration only after measured throughput and matched-data yield exist.

Roles are responsibilities, not promises of a staffed team: data engineering maintains sources/joins; ML engineering maintains features/models; research review maintains definitions/claims and signed decision records. One contributor may fill all roles. This plan does not commission human labeling.

Before any paid run: record sample size, maximum calls/tokens/GPU hours, unit price, estimated total, retry cap, stop condition and cleanup. Cache by complete input/model/config hash. Stop at the recorded budget, record partial results, terminate unused compute, and never infer permission for unlimited resource use from this documentation request.

## Immediate work queue

1. Verify the inventory/source-use matrix and known PP processing artifacts (P0/P1).
2. Define the location pilot sampling frame, candidate extent bounds and geographic holdout envelope (P2).
3. Draft the codebook/schema and minimum descriptor dictionary from the existing real corpus (P4/P5), retaining original-text baselines.
4. Freeze the pilot protocol and budgets before collection/extraction; produce milestone receipts instead of silently declaring gates passed.

The current request establishes and publishes this documentation. Collection, paid inference, training and validation results remain future work.
