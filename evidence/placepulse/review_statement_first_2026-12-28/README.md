# Statement-first review repair — December28,2026

**The demonstrated staff/mixed-review, vendor and multi-place failures now work in the final development test. This is a structural repair, not proof of broad semantic accuracy or a completed descriptor mapper.** The user explicitly asked to continue fixing linked extraction; an original-only baseline is a comparator, not a substitute for resolving this component.

[Metrics for all arms](metrics.json) · [Concrete source inspection](source_inspection.json) · [Replay](replay_receipt.json) · [Executed scope/limits](receipt.json) · [Code hashes](code_manifest.json) · [Cleanup](cleanup_receipt.json) · [Statement-first contract](../../../docs/topics/REVIEW_STATEMENT_FIRST_V0_3.md)

## What changed

The old workflow decided relevance for a whole review and combined subject interpretation, claim type and descriptor mapping. That could discard meeting-use information because another clause praised staff, or force an entire mixed clause into one target/type.

The new diagnostic separates these operations:

1. **Source partition:** the host numbers source tokens. The model partitions all tokens, in order, into coherent context statements before relevance decisions. Host reconstruction preserves exact original wording; no model-authored quotes or offsets.
2. **Atomic observations:** a context statement may contain multiple propositions and targets. Each observation selects an exact subspan within its parent, then records its subject, claim kind, discussed setting, attribution basis, modality, polarity and qualifiers. One parent no longer forces one dominant category. Source anchor, staff/service and other named places remain distinct.
3. **Local routing:** setting/use candidates, service/event/general context and unresolved material remain separate. A failed observation or link does not erase valid neighbors or the source review. Context is stored rather than deleted. Source-preserved does not mean correctly eligible or admitted to a location.
4. **Relationships:** optional links use observation IDs and exact evidence covering both endpoints. Link failure is quarantined locally. Reviewer-stated explanations are not established causality.
5. **Descriptor mapping later:** no descriptor mapper or noun whitelist runs in this test. Useful statements survive without a mapping. Not_run/unknown never becomes a zero count or zero emotion. Preserving play-structure/vendor wording does not establish correct catalogue membership.

The current implementation is [atomic observations](../../../tools/reviews/atomic_statement_observations.py), [bounded runner](../../../tools/reviews/run_atomic_statement_review.py), [source partition](../../../tools/reviews/statement_first_review.py), with versioned [partition schema](../../../configs/reviews/review_v0_3_partition.schema.json), [atomic schema](../../../configs/reviews/review_v0_3_atomic.schema.json) and [prompts](../../../prompts/reviews/review_v0_3_atomic.txt). The old implementations/results remain unchanged.

## Actual examples from final outputs

| Source | Final behavior |
|---|---|
| Plenty of activities and a great staff | Activities retained; staff appraisal stored as staff_service context rather than place atmosphere |
| Attended a Community meeting here. The staff is friendly. | Attendance retained as activity/use; staff appraisal separate; no whole-review rejection |
| A play structure a child can use, plus swings | Physical structure, child capability and swings retained separately without a noun-list rejection |
| Walks, weekend vendors and which is nice | Walk use, vendor presence/time and appraisal have separate observations, despite sharing a parent statement |
| Playground compared with Clark park | Clark park's play areas/crowding use r1; source playground and this-one appraisal use r0; nighttime condition retained |

These are inspected development outcomes, not newly collected human labels. The named evaluator checks are source-specific regression checks outside the model prompt; the model did not receive fixture answers.

## All attempts and the reason for each

All32 source reviews were previously explicitly approved and development-exposed. Sixteen diagnostic cases were followed by the remaining sixteen. The latter are not independently labeled or truly untouched. Same verified27B bundle, temperature0, seed42, context16,384 and thinking false. No model-capacity search.

| Recorded development arm | Calls | Source partitions | Named checks passed | Full local subject contracts |
|---|---:|---|---:|---:|
| Initial v0.3: one decision per parent statement | 64 | 32 new; all source-complete | 8/11 | 30/32 |
| v0.3.1: explicit general claim-kind definitions | 32 | Same32 reused unchanged | 9/11 | 32/32 |
| v0.3.2: multiple atomic observations per parent | 32 | Same32 reused unchanged | 11/11 | 30/32 |

**128 live calls total.** No transport failures, truncations or automatic inference retries. Initial prompts were frozen before execution. Later arms were explicitly recorded after observing failures: the first separated staff but called attendance an event appraisal; general kind definitions corrected attendance; one-label-per-parent still lost vendor presence and another-place detail. The final schema fixes that cardinality bottleneck. Prior outputs and unsuccessful checks remain intact; neither retest is falsely called independent confirmation or a retroactive pass for the first run.

All32 original source partitions were preserved byte-for-byte between arms. Different hardware was used for the last arm (A40 first, RTX4090 last), so these development results are not a pure hardware-independent causal or latency comparison. The observed correct final examples are concrete outputs; their generalization remains unestablished.

The 11 named checks cover activities next to staff, staff isolation, meeting use, meeting staff isolation, play-structure retention, vendor retention, isolated event appraisal, a general slogan, other-place separation, nighttime condition and capability distinction. **11/11 is not semantic accuracy.** The 21 mechanical/fault-injection checks comprise15 source/routing tests and6 atomic-cardinality/local-failure tests using authentic source text, not21 independent reviews.

Full contracts are deliberately reported separately from these observations: the intermediate arm had32/32 contracts while still failing two important meanings. The final arm has30/32 contracts, yet fixes the named semantic regressions. One final record has an invalid link; another has three observations missing valid setting referents, with corresponding parent-status warnings. They are quarantined locally; valid observations and original source are preserved.

## What remains unresolved

- Some commercial price/quality language is still typed as environmental_description. Retain source/context, but do not call it a validated physical attribute.
- Overlapping/duplicated observations can occur across referents or information types. The original-text route unions overlapping admitted spans, but structured pooling/deduplication still needs a defined treatment; no extra independent reviews are created.
- Some ambiguous names, subjects, qualifiers or kinds remain model interpretations. Exact spans and valid IDs cannot establish their truth.
- Descriptor mapping was not executed. This repair removes its ability to invalidate useful statements; it does not validate the eventual descriptor catalogue.
- Source preservation, correct scope, geographic membership, semantic interpretation and predictive value remain separate questions. No matched training cohort, embeddings, predictor fit, review-derived emotion targets or full-sixty extraction occurred.

**Decision:** keep statement-first/atomic observations as the working repair candidate and keep review processing active. Do not revert to a baseline-only pivot or claim the linked component is resolved simply because source contracts pass. The demonstrated structural failures are repaired on these cases; full-batch readiness remains open. Freeze these outputs for comparison and evaluate the remaining issues separately rather than overwrite the failures. Original-only remains the required comparator alongside the proposed original-plus-linked model, not its automatic replacement.

## Verification, private record and cleanup

All128 response bodies pass the relevant JSON schemas. Offline replay reproduces32 partitions,96 classification outputs and96 candidate-input records exactly, with zero mismatches. All96 source-preservation checks pass. The initial completed artifacts remained unchanged. Retrieved file hashes match for175 first-pod artifacts and108 final-arm artifacts; all32 reused partition hashes match across machines.

Raw source, prompts, responses, executed code snapshots, all three arms and their amendments are saved privately rather than republished as a public review corpus. Public files contain implementation, aggregate results and bounded diagnostic examples. Both owned pods were terminated with204 responses and empty subsequent pod lists. Provider auto-stop was configured at creation. A stalled dependency installation on the second machine was resolved using bounded IPv4/HTTPS package fetching before inference, with no extra model calls.

A40 rate$0.59/hour; RTX4090 rate$0.89/hour. **Combined elapsed GPU estimate$0.2694**, not an invoice; disk/rounding not separately measured. The two-hour/$2 limits were not exceeded. No GPU or persistent storage remains.

## Offline reproduction

The private checkpoint is `Atmosphere_Grounding_Statement_First_2026-12-28.zip` in the saved project files (version1). It preserves initial/definition outputs under `initial_and_definition/`, final outputs under `atomic/`, and analysis/tests. Restore it privately; do not publish its review corpus. The repository remains the main implementation/decision record.

```bash
python tools/reviews/test_statement_first_review.py --requests /private/checkpoint/initial_and_definition/all_requests.jsonl
python tools/reviews/test_atomic_statement_observations.py --requests /private/checkpoint/initial_and_definition/all_requests.jsonl
python tools/reviews/analyze_statement_first_review.py --run /private/checkpoint/atomic/atomic_run --requests /private/checkpoint/initial_and_definition/all_requests.jsonl --output /private/replay_analysis
```

These commands do not rent compute or perform inference. Live runs are separate bounded diagnostic commands and must retain original partitions, protocol versions, source exposure and failure records.
