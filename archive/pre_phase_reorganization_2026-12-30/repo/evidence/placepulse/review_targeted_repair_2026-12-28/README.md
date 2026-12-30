# Targeted review repair — December 28, 2026

**Implemented and tested on known cases; the additional-review confirmation test remains blocked by data-transfer approval.** Keep the big picture: reviews are original-text plus linked-statement inputs, never emotion targets. Descriptor perfection must not prevent preparation of the original-text baseline, membership records and explicit missingness; the project's separate source/cohort gates still apply before training.

[Metrics](metrics.json) · [Replay](replay_receipt.json) · [Prompt manifest](prompt_manifest.json) · [Execution/next-test receipt](receipt.json) · [Guard amendment](guard_revision_amendment.json) · [Cleanup](cleanup_receipt.json)

## Bounded change

Kept the previously verified **qwen3.8:27b** model/digest, JSON schemas, temperature0, seed42, context16,384 and thinking false. No model search or full-sixty expansion. Existing archived outputs and the prior paired comparison remain unchanged.

The revised prompt separates two decisions: first extract supported statements/targets/qualifiers/links, then optionally propose explicit-entity descriptor membership. These remain one model call; there is no claim that a second mapping model was trained or run. Unmapped subjects stay useful text. Event-only praise and broad slogans must not become setting atmosphere/feelings; comparisons and meaningful commercial/other-place descriptions are not rejected merely for referring to another listing.

A separate host-side admission stage quarantines only the questionable descriptor, claim or dependent link. It never replaces a category with a guess, edits source wording or changes scope. Necessary lexical entity anchors constrain the seven provisional groups; unknown/unlisted wording is unmapped, not an observed zero. Isolated event-appraisal and general-slogan checks are deliberately narrow. These rules are **not a general semantic validator**: synonyms may be withheld, subject/property relations may remain wrong, and unsupported claims can still escape. Candidate maps remain pending; none are routed to a final location or admitted as measured image attributes.

## Smart test and actual results

Before inference, selected eight known development cases (four failure examples plus four preservation cases) and sixteen additional reviews from the existing pool. Additional selection was deterministic, eight per source anchor, excluding prior sixteen IDs; no exact-text duplicates or overlap. All sixty had earlier mechanical inspection and some may have fixture exposure, so additional does not mean independent human gold.

The intended ablation separates old versus revised prompts and unguarded versus guarded outputs. Additional-case prompts were frozen before new outputs; same model/schema/options in both arms and fixed alternating arm order. That additional comparison was **not executed**. The executed comparison uses cached baseline outputs and new revised-prompt outputs for the eight approved known cases. Cached baseline is not an equal-runtime or statistical generalization comparison.

| Known-case diagnostic | Old prompt | Old prompt + checks | Revised prompt | Revised prompt + checks |
|---|---:|---:|---:|---:|
| Four tracked failure types still appearing | 4 | 0 | 1 | 0 |
| Retained claims | 22 | 20 | 20 | 20 |
| Descriptor candidates | 6 | 4 | 5 | 4 |
| Reviews with some linked text | 8 | 7 | 7 | 7 |
| Reviews retaining original text | 8 | 8 | 7 | 7 |

The revised scope excludes the isolated event-praise review, accounting for its one fewer retained original review; host admission checks themselves preserve original fallback exactly. Counts alone do not establish complete information preservation. Inspection confirms that dogs and evening qualifiers remain as text without a people mapping; general slogan removal does not discard neighboring park-history/use statements; the source playground and named alternative remain separate; direct place appraisal, recycling-bin uncertainty, explicit grass/absent-facility mappings and dirty-condition text remain useful. The lower claim count partly reflects merged statements and removal of irrelevant claims, not an independently measured recall score.

**Prompt-only result:** three known failure types no longer appear: animal-to-people mapping, isolated event-as-place appraisal and general slogan-as-place feeling. The unspecified field still gets proposed as vegetation. **Combined result:** that mapping is quarantined while the field description remains. Four tracked failures absent from admitted output is a known-case regression result, not100% semantic accuracy. The tracked detectors are related to the checks being tested; they are not an independent evaluator. New errors, omissions and generalization remain unestablished.

**Actual live execution:** eight scope calls and seven linked calls, **15 total**, on eight previously approved reviews. Scope contracts8/8; linked contracts7/7; zero transport failures or truncations. Baseline linked full contracts for these same eight were7/8. Do not conflate that engineering change with semantic accuracy. All fifteen response schemas validate. Offline replay exactly reproduces eight scopes, seven linked records, seven unguarded candidate records and seven guarded candidate records, with zero mismatches.

## A preservation failure was caught and corrected

The first admission rule was too broad: an event word without a place noun in the individual quote would also remove a valid contextual statement about a building being a popular choice for community events. Replay on a **known prior baseline case**, not an additional review, exposed this. Admission revision2 narrows the rule to isolated evaluative event phrases. The valid contextual statement now survives, while isolated event praise remains quarantined. The thirteen regression/fault-injection checks include this counterexample, positive people/grass/facility checks, uncertainty, another-place identity, original fallback, input nonmutation and model-visible schema delivery.

No model prompt was changed after live output inspection. The remote snapshot records admission revision1; current code contains revision2, replayed on identical raw outputs. They produce the same candidate outputs on these eight live cases. Both versions and the amendment are preserved privately, so the offline correction is not misrepresented as the code version originally executed remotely. Thirteen new mechanical checks pass; they are not thirteen independent semantic references.

## Approval boundary and completion decision

Automatic approval review rejected the attempted bundle transfer because it included **sixteen additional review texts beyond the originally approved sixteen**. No additional source text was uploaded. The work was narrowed to eight reviews entirely inside that explicitly approved original set; this safer subset transferred and ran. The additional source selection, paired prompts and executable are prepared locally/private, with no fabricated results.

**Next and final confirmation for this repair cycle:** obtain explicit permission to send those sixteen additional review texts to temporary Runpod, then run only the frozen paired additional-case comparison using `run-fresh` (at most64 calls). Do not repeat the completed eight regressions, tune prompts on that additional test, or start another capacity search. Keep the existing two-hour/$2 limits and provider auto-stop. Report prompt-only effects, guard-only effects, information retained/withheld, original fallback and remaining source/target errors separately. If the check does not support broad linked extraction, narrow the admitted components and retain original-review input rather than restart an open-ended prompt loop. It does not waive source/membership/training gates or validate all optional fields.

No new human annotation campaign, text embeddings, matched cohort, predictor training, review-derived emotion targets or full-sixty run occurred. P4 engineering is more robust on known cases; semantic validation and the additional-case confirmation remain open.

## Provenance and cleanup

The model digest matches prior evidence: aaee06c39dcf2437cde036998d960e1fc1494b8191be7cc9657d01e509097813. Ollama/runtime metadata and raw responses are retained privately. The model tag remains the same27.3B Q4_K_M qwen35 bundle previously verified, not a newly introduced model.

All **57 remote artifact hashes** matched after retrieval and before deletion. The owned RTX A6000 pod was terminated; subsequent list_pods returned empty. Provider auto-stop was configured before work. GPU rate$0.69/hour; conservative elapsed-time GPU estimate **$0.0638**, not an invoice; disk/rounding were not separately measured. No GPU or persistent storage was retained. The private archive, including the blocked additional-test inputs and frozen setup, is Library ID libfile_d4b4b65b4d988191b0ed8a15f68c0951. Raw reviews/model outputs are not republished as a public corpus.
