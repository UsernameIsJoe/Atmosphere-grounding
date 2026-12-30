# Evidence guide

[Overview](../README.md) · [Key experiments](../references/EXPERIMENT_CATALOG.md) · [Current status](../docs/STATUS.md).

The figures below are original outputs copied unchanged from the preserved experiments. They are selected for reading the project; all protocols, raw bundles and result tables remain in the complete archive.

## Place Pulse structure and human labels

[Verified release report](../references/P3/PLACE_PULSE_RELEASE_AUDIT_2026-11-30.md) · [Machine-readable audit](placepulse/audit_summary.json) · [Reproduction tool](../tools/placepulse/README.md).

The score-replay agreement measures provenance, not prediction accuracy.

## Native probability repeatability and mapping

![Mapping differences and repeated-request ranges](figures/probability_repeatability.png)

[Full protocol, numbers and raw archive](../archive/pre_milestone_2026-11-30/research_audit/stage1a_probability_repeatability_12_2026-11-23/README.md). Repeating the same computation and changing the semantic presentation are distinct tests.

![Cache control and Gemma logits](figures/cache_and_logits.png)

The cold-cache result is specific to the tested setup. Undoing Gemma soft-capping did not produce softer preferences.

## Response-format sensitivity

![Qwen response-format diagnostics](figures/qwen_response_formats.png)

[Full report and Gemma follow-up](../archive/pre_milestone_2026-11-30/research_audit/stage1a_probability_formats_12_2026-11-23/README.md). Format improvements did not establish semantic correctness or calibrated probabilities.

## Five retained model candidates

![Five-model verdicts shaded by winning probability](figures/five_model_verdict_probabilities.png)

[Result tables, limitations and source artifacts](../archive/pre_milestone_2026-11-30/research_audit/stage1a_three_decision_models_12_2026-11-24/README.md). Hue indicates the chosen state; darkness indicates the model's own winning probability. Cross-model scales are not calibrated, and the chart is not an accuracy ranking.

## Segment representativeness

![Embedding representativeness diagnostics](figures/embedding_diagnostics.png)

[Full report, qualitative audit and CSV outputs](../archive/pre_milestone_2026-11-30/research_audit/embedding_representativeness_2026-11-24/README.md). These are the original 100-review results, before the subsequent abbreviation-aware segmentation repair. They measure topic representativeness, not emotion validity.
