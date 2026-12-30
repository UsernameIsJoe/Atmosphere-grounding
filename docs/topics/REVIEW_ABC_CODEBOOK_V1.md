# Owner-refined review eligibility codebook — ABC v1

Version: `owner-abc-1.0`. December29,2026. This refines the existing source-first review pipeline; it does not replace its source preservation, observation units, full context or downstream linked-information objective.

The owner annotated32 development-exposed reviews/73 source units:47 A,17 B,9 C, with notes and clarifications. All labels remain unchanged. This is a single-owner human **development reference**, not an untouched, independently adjudicated test set. Raw sources and notes stay in the private saved reference; public examples below are short diagnostic excerpts.

## Definitions and tie-breaker

| Label | Definition | Host behavior |
|---|---|---|
| A | The segment itself clearly qualifies as useful information or experience about the source place. Clear means fit to this definition, not understandable English. | Admit as useful content; preserve exact original passage. |
| B | Insufficient as A itself, but helps interpret/support the full review. | Preserve as supporting context, available with A and the complete review. |
| C | Neither useful A content nor supporting B context. | Do not select as useful/supporting content; retain unchanged original source and audit history. |

First ask whether this proposition contributes identifiable desired information/experience. If yes,A. Otherwise ask whether it helps understand the full review. If yes,B; otherwise,C. Read full review context for interpretation, pronouns and contrasts, but do not copy a neighboring claim's informative content into an otherwise vague segment. There is no fourth model label, confidence score or required extra target/support category at this gate.

“On its own” concerns the unit's informative contribution, not context-free interpretation. Source context remains available. In the owner's14a/14b example, childhood play is B supporting the following enjoyment A. Keep that dependency and the full review; do not detach the latter statement and automatically reject it.

## Inclusion boundaries refined by the owner

| Boundary | Current interpretation | Development anchors |
|---|---|---|
| Use versus sensation | Use, capability and suitability can be A without being sensory experience or measured counts. | 3c,13b/13c,19a,24a |
| General staff experience | General experience of staff can be A. Appraisal of one particular staff member is B when helpful context. Do not extend this to a ban on all individual-person observations. | 1b/2b A; specific-person B rule supplied, no matched negative case annotated yet |
| Other places | Descriptive information about another place is B when supporting the current-place comparison/context. | 5c/26b B |
| Vague attachment/approval | Unsupported attachment or generic approval is not automatically A; B if helpful context, otherwise C. | 13a/15a/25a B;32a C |
| Weak atmosphere information | Weak but interpretable atmosphere wording can be A. The owner retains lovely cases as borderline; this is not a lexical whitelist or an objective scale measurement. | 17a/26a A |
| Phrase-level information | Interpret combinations, not individual positive words. Great and public together were judged borderline sufficient; neither-word-alone was not the clarified rule. | 28b A |
| Actual event experience | Event praise/participation/people's experience can qualify. Event/day specificity alone is not a reason to exclude useful information. | 8a/8b A;27b/27c A with explicit hesitation retained |
| Historical/autobiographical context | Bare historical status or autobiographical language is not automatically A. Preserve useful context as B. | 7a/7b/14a/28a B;14a supports14b A |
| Particular commercial details | Specific business/value/product content may support the full review as B, without independently qualifying as source-place A. Not all shopping/use language is excluded. | 22a–22e B;30a A;18a C |
| Rating/UI commentary | Follow semantic focus. Emotional wording about the review system is not automatically place experience. | 9b B;32b C |
| Garbled/mixed reviews | Keep useful units even when neighboring text cannot contribute. Do not reject the entire review or invent proper-name identities to repair it. | 29a–29c C,29d A |

These anchors refine criteria; they are not hardcoded phrase rules. Existing notes, borderline judgments and original labels stay intact. No silent recoding to make a rule appear consistent.

## C, uncertainty and technical failure

The earlier assistant definition C=unclear-only is superseded. The owner defines C by lack of useful contribution. Some C examples were unreadable to the annotator; that reason remains in private notes. It does not establish objective semantic irrelevance, language fluency failure or entailment contradiction. Do not build a generic “nonregular English” rejection filter. Informal/typo-containing17a was explicitly A.

Model/API/schema failure is **not C**. Internally keep missing decisions technically pending and expose them in diagnostics. That state is processing metadata, not another human/model eligibility label.

## Relationship to earlier work

Preserve original hashes/offsets; source-complete context partitions; multiple observation units within mixed statements; qualifier/modality handling; conservative evidence grouping; missingness; cached raw outputs; and the original-plus-linked input architecture. Descriptors remain optional/later, never an eligibility vocabulary requirement. Reviews remain inputs; PP remains the adopted emotion reference.

Older hardcoded staff/event/other-place routing expresses an older assistant codebook and must not override new ABC decisions. Earlier tests/results remain historical evidence, not rewritten failures/successes. In particular, retire “no A anywhere in the garbled review” as a semantic acceptance test: the human explicitly admits29d while excluding29a–29c. Gate A does not certify a proposed place identity or validate downstream links. The human audit did not independently annotate a complete referent/relationship gold layer.

No deep extractor rewrite is required to implement the gate. The adapter accepts existing exact-source observation units, retains their metadata without using old categories to force new eligibility, and returns A/B/C plus full source/context to the later extractor. The historical implementation is unchanged; this version is a new explicit interface, not a silent default rollout.

## Interface and evaluation

[Schema](../../configs/reviews/review_abc_v1.schema.json) and [prompt](../../prompts/reviews/review_abc_v1.txt): each host unit_id receives exactly one A/B/C. The model never regenerates offsets/quotes. Classification units must already represent separable propositions; do not reinstate one decision for an entire mixed parent statement. Fixed human units test gate classification; automatically discovering those units remains a separate task.

[Compiler](../../tools/reviews/review_abc.py) validates source hashes, exact codepoint spans, unit IDs and prediction completeness. Unknown/duplicate/missing decisions are quarantined locally; successful sibling decisions survive. B remains explicit downstream context. C never deletes the source. Existing relationship extraction is not run or declared correct by this adapter.

[Evaluator](../../tools/reviews/evaluate_review_abc.py) requires the matching codebook version and reference fingerprint. It scores fixed source IDs, so punctuation reproduction cannot create fake improvements. A/B/C confusion matrices, A precision/recall, B/C recall and technical pending counts are separate from contracts and source preservation. These are human development-reference agreement measures, not independent model or referent accuracy.

See [local implementation receipt](../../project_plan/P4_reviews/evidence/review_abc_refinement_2026-12-29/README.md) and [next validation plan](../../project_plan/P4_reviews/VALIDATION_PLAN.md). No new model call or GPU rental is implied by this revision.
