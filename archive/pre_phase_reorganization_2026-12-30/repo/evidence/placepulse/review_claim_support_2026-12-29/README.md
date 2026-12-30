# Substantive-support candidate and overfitting monitor — December 29

**Executed16 live calls. Do not promote this candidate.** The known target-attribution failure persists and regresses; revision-withheld reference agreement improves, partly from a punctuation-only alignment artifact. No reliable overall semantic-accuracy gain is established.

## Method and frozen evaluation

Candidate0.3.5 adds a source-backed claim_support record to each observation. Environmental descriptions require a supported physical feature, condition or presence, with support inside the observation and outside a proposed target name. Pure appraisal, name-only and unresolved support are held for descriptive admission. Standalone feelings, appraisals and uses remain separate. This is neither a noun/adjective blacklist nor descriptor mapping. Span checks verify structure; support categories remain unverified model decisions.

The method hash was frozen before inspecting the eight revision-withheld reviews. Selection used the first8 SHA256(revision-holdback-v1:review_id) values after excluding the known8 and the three prompt-example reviews. All16 texts were already approved. The additional8 were withheld only from this revision's design: every review has earlier development exposure. They are not an independent untouched test set.

After inspecting only their source text,26 assistant reference decisions were frozen before inference:10 units from7 known reviews,16 from8 revision-withheld reviews. The eighth known review, a genuine place comparison, is an in-prompt example and only a preservation control. The method, reference and evaluator stayed unchanged throughout inference. No human-labeling campaign, decision model, thinking-mode run or source expansion occurred.

Reference decisions concern binary setting eligibility. Mapping requires token-union coverage of each frozen source interval; whitespace gaps alone do not break coverage. Missing coverage is unmapped and counts against agreement, never as a correct negative. These are conservative assistant/codebook references, not verified ground truth. Partial-span alignment can affect the score without a semantic decision changing, so inspect gains/losses individually.

## Paired observations

| Subset | Cached control agreement | Candidate agreement | Gains | Regressions |
|---|---:|---:|---:|---:|
| Known repair,10 units/7 reviews | 9/10 | **8/10** | 0 | 1 |
| Revision-withheld,16 units/8 reviews | 12/16 | **14/16** | 2 | 0 |

Controls differ by subset: the known group uses the saved live0.3.4 results; revision-withheld uses saved sharper/off0.3.3 outputs. Compare each case only with its own cached control, not the rates between groups. This is not a contemporaneous randomized or hardware-controlled comparison. Do not pool the two rates into a headline accuracy score.

The withheld set has13 retain references and3 non-retain references; always retaining would agree on13/16. The candidate exceeds that simplistic count by only one unit. Its remaining two negative units are unmapped, not demonstrated successful classifications. There is no basis for calibrated accuracy, significance or generalization claims from these small correlated units.

## Confusion matrices

Rows are assistant reference decisions; columns are candidate predictions. Unmapped is kept explicit.

| Known references / candidate | Retain | Not retain | Unmapped |
|---|---:|---:|---:|
| Retain | 4 | 0 | 0 |
| Not retain | **2** | 4 | 0 |

The known control's last row was1,5,0: one previously held reference unit became incorrectly retained.

| Revision-withheld references / candidate | Retain | Not retain | Unmapped |
|---|---:|---:|---:|
| Retain | 13 | 0 | 0 |
| Not retain | 0 | 1 | **2** |

The withheld control's first row was11,1,1 and its last row0,1,2. Thus one gain is corrected routing and the other is coverage/alignment; the negative-unit coverage limitation remains.

## Inspecting what actually changed

- Known regression: the garbled review now merges the two questionable fragments into one atmosphere_appraisal associated with a proposed extra place. The model correctly marks its support appraisal_only, but appraisal eligibility bypasses the environmental-description guard. Both audit fragments become retained, compared with one in the prior live result. The original five-observation interface now yields four observations; no source text is lost, but the claimed identity is still unsupported.
- Withheld routing gain: a weekend-market statement changes from held/non-retained to retained market information and appraisal. This agrees with the frozen use/context reference.
- Withheld scoring artifact: the old public-park appraisal already had the same words, but omitted the terminal exclamation mark. The candidate includes it. The frozen token-coverage evaluator counts this as a gain; it is **not a semantic improvement**. The frozen score is preserved rather than silently recomputed.
- Unchanged coverage limitations: a bare business/address review yields no observations; the creatures/relaxation review yields narrower held/general clauses. Their long audit intervals remain unmapped. This is not counted as correct negative behavior or automatically described as a semantic misclassification.

## Overfitting and decision

The classic known-improves/withheld-worsens pattern is not observed: here known performance worsens while the revision-withheld proxy improves. That does **not** rule out overfitting. The corpus has repeatedly been exposed, examples influence some controls, references are assistant-authored, and subsets are tiny. The monitor therefore flags regressions and rejects promotion rather than declaring success from more valid JSON or a combined score.

The candidate has16/16 schema-valid outputs,15/16 complete local contracts, and one quarantined invalid vendor link. All16 original reviews are preserved. All9 narrow preservation controls still pass, but the principal ambiguous-target acceptance check fails. Validity and preservation are separate from semantic correctness.

Keep0.3.5 as an archived development candidate; do not silently replace defaults or call it full-batch-ready. Repair the punctuation-sensitive audit mapping in a future predeclared evaluation version; do not retune this run's labels/matcher to improve its score. The substantive comparison contains one corrected market-routing decision and one target-attribution regression, so it does not establish an overall accuracy gain. The next structural issue is **referent identity admission across claim kinds**, separate from classifying content as physical, evaluative or experiential. A target should not become established merely because a model changes a clause's claim kind. Preserve legitimate standalone place feelings/appraisals and genuine named-place comparisons. No further method change or inference arm was added after this run; do not reuse the revision-withheld group as if still withheld during the next design cycle.

## Reproducibility and resources

Pinned qwen3.8:27b digest aaee06c39dcf2437cde036998d960e1fc1494b8191be7cc9657d01e509097813, thinking off, temperature0, seed42, context16384, output cap4096. Same approved reviews/source partitions,16 classification calls, no retries or partition calls. H100 at$4.39/hour with20-minute automatic stop; slow model download dominated setup. Actual GPU estimate and termination times are in the cleanup receipt; no invoice or disk-charge figure is implied. GPU and overall run stayed within the$2/two-hour cap.

Uploaded31 files hash-verified;87 retrieved artifact hashes and archive SHA256 verify. Full frozen protocol matches. All16 raw outputs replay through compilation/admission/assembly with zero mismatches. Method/reference/evaluator freeze hashes verify. Owned pod terminated after verified retrieval; post-cleanup list empty. Nine support-boundary/fault tests and repository preservation checks pass. An audit behavior check verifies retain, context exclusion and missing-not-equal-correct-negative. Raw sources, prompts/examples, responses and paired cached controls remain private.

Receipts: [metrics](metrics.json), [frozen reference decisions](reference_receipt.json), [evaluation freeze](evaluation_freeze.json), [cached baseline](cached_reference_baseline.json), [protocol](protocol_receipt.json), [cleanup](cleanup_receipt.json), [code hashes](code_manifest.json). Tools: [support compiler](../../../tools/reviews/substantive_claim_support.py), [runner](../../../tools/reviews/run_claim_support_test.py), [evaluator](../../../tools/reviews/analyze_claim_support.py), [tests](../../../tools/reviews/test_substantive_claim_support.py). Reviews remain inputs, PP remains the adopted emotion reference; descriptors, embeddings and training were not run.
