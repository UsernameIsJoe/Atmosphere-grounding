# Review refinement — 2026-12-29

Status: deterministic evidence grouping tested; commercial typing is an unvalidated candidate. No new model calls or GPU spend in this refinement.

A codebook specifies intended meanings but cannot establish model compliance or generalization. Pair it with source-span validation, explicit referents and modalities, conservative routing, and evaluation whose development exposure is disclosed. Reviews remain inputs, never emotion targets; descriptor mapping remains not_run.

## Implemented and checked

`tools/reviews/review_evidence_units.py` merges only identical compiled observations, records aliases and rewrites links. Different referents, claim kinds, polarity, modalities and qualifiers stay separate. Exact shared source spans get evidence-unit metadata. This metadata does not set pooling weights or establish semantic correctness.

Replayed all 32 previously approved atomic outputs: zero compiler mismatches, zero candidate mismatches, zero original-passage changes. All 86 observations remain. There were zero exact duplicates to remove and three shared-span groups: two across targets and one across roles. Preserving these groups avoids falsely treating different meanings as duplicates. The downstream consumer must respect this provenance before any pooling claim is made.

13 new mechanical tests pass, including explicitly injected duplicate/link faults using saved real records. Existing 6 atomic and 15 statement tests also pass. These 34 tests are engineering checks, not 34 independent semantic examples. Repository preservation checks pass.

## Commercial candidate — not yet model tested

`commercial_review_refinement.py` adds `commercial_information` for non-spatial transaction, value and product information, routed to preserved context. Physical business frontage, paths, presence and use remain eligible under the existing rules. Opening/access hours remain operational use information. No word blacklist or whole-review rejection is added.

Example boundary: “good prices” should be retained as commercial context; a play structure remains a setting candidate even without a descriptor mapping. The new schema and routing support this distinction, but no new model output proves it works yet. Existing commercial errors remain unresolved in the recorded model results.

## Bounded next experiment

Freeze this candidate before inference. Reuse the same 32 approved reviews and unchanged partitions with the pinned qwen3.8:27b digest recorded in the previous run, temperature 0, seed 42, context 16384, thinking disabled. At most 32 classification calls, no repartitioning or automatic retry, within the existing $2 / two-hour cap. Compare commercial typing and preservation of staff/activity separation, vendor presence, multiple-place targets, negation, capability and opening hours against saved controls. Preserve raw responses and per-record errors. Retrieve and verify artifacts, then terminate owned compute.

All 32 reviews have development exposure. This experiment can demonstrate regression behavior, not unbiased semantic accuracy. Do not promote the candidate on schema validity or familiar-case success alone, start a larger model search, expand source egress, or admit these outputs to training automatically.

Metrics: [replay_metrics.json](replay_metrics.json). Prior model results: [statement-first report](../review_statement_first_2026-12-28/README.md).
