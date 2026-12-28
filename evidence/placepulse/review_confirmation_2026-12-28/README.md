# Frozen additional-review confirmation — December 28, 2026

**The confirmation ran to completion. It does not establish revised-prompt semantic superiority. Close this bounded repair cycle with a narrow-use decision instead of tuning on the confirmation set.**

[Metrics](metrics.json) · [Source inspection](source_inspection.json) · [Replay](replay_receipt.json) · [Execution/decision receipt](receipt.json) · [Runtime](runtime.json) · [Frozen payload hashes](protocol_hashes.json) · [Cleanup](cleanup_receipt.json)

## What actually ran

The user explicitly approved sending the sixteen additional review texts to a temporary Runpod container. That superseded the previous transfer blocker for this specific set. Executed only `run-fresh`: **16 additional reviews under both prompts,32 review-arm records,63 live calls** (32 scope,31 linked), zero repeated prior-regression cases and zero automatic inference retries. Old and revised prompts, model, schema and options were frozen before execution. Arm order alternated by case on the same GPU. No prompt/schema/guard modification followed inspection of these outputs.

The sample is eight reviews per original source anchor, selected deterministically by source-hash ordering outside the recent sixteen test IDs. Exact text duplicates and overlap with that sixteen are zero. All sixty original source records had earlier mechanical inspection and possible fixture exposure; this is additional-case confirmation, not independently human-labeled gold. Reviews are short:23–141 characters, versus up to290 in the preceding diagnostic. Two source anchors and sixteen short reviews cannot establish broad transfer or reliable semantic accuracy.

The model digest remains aaee06c39dcf2437cde036998d960e1fc1494b8191be7cc9657d01e509097813 (previously verified27.3B Q4_K_M qwen35 bundle, tagged qwen3.8:27b). Temperature0, seed42, context16,384, thinking false. Both arms ran on the same rented RTX6000 Ada; do not compare its timings directly with prior A6000 runs. The first baseline call includes cold loading; alternating order does not erase that load cost.

## Engineering and yield results

| Result | Old prompt | Revised prompt |
|---|---:|---:|
| Scope full contracts | 16/16 | 16/16 |
| Scope retain/exclude | 16/0 | 15/1 |
| Linked full contracts | 15/16 | 14/15 |
| On the same15 retained reviews: linked full contracts | 14/15 | 14/15 |
| Partial linked records | 1 | 1 |
| Reviews with some linked text | 15 | 14 |
| Claims before/after admission checks | 35/35 | 31/31 |
| Descriptor candidates before/after admission checks | 10/5 | 7/4 |
| Transport failures/truncations | 0/0 | 0/0 |

Both partial records have one link whose quote does not cover both endpoint quotes. The validator quarantines that link while preserving independent content. The partial records are different cases in the two arms. A full contract does not establish correct subject, emotion attribution, completeness or descriptor meaning; a valid no-supported-claim response can also pass. Neither structural success nor reduced output volume is semantic accuracy.

All63 raw response bodies validate against their supplied JSON schemas. Offline replay reproduces all32 scopes,31 linked records,31 unguarded candidate inputs and31 guarded candidate inputs, with zero mismatches. Original fallback is identical before/after the checks for all31 linked attempts. Frozen source and executed inference-code hashes match the pre-run record. Scope disagreement is recorded explicitly rather than silently selecting a restrictive result.

## What the confirmation exposed

Assistant inspection of source/output pairs found substantive limits, recorded as diagnostics rather than a new independent semantic reference:

- **Staff praise remains misattributed.** Both prompts turn “a great staff” into atmosphere_appraisal of the setting. The revised output removes the people descriptor proposal but retains the incorrect target/kind. Current narrow event/slogan checks do not catch it.
- **The revised scope can discard useful mixed content.** It excludes a whole review reporting attendance at a community meeting and friendly staff. Current codebook rules support retaining meaningful place-use information separately from staff praise; the exclusion must not be counted as automatically correct.
- **The lexical admission check withholds legitimate expressions.** It removes the amenities mapping for “play structure” and the people mapping for explicit “vendors” because those expressions are absent from the list. Text and conditions survive, but this is a real coverage limitation, not a correct category repair.
- **Some abstentions remain ambiguous.** “Packed” is withheld as a people mapping; the narrow lexical check cannot resolve contextual crowding reliably.
- **Membership must preserve modality.** Child/adult capability or suitability language is proposed as people/presence. Its complete wording is retained, but it is not an observed count/presence measurement and must not lose that qualification.

Useful material survives: quiet/clean paths, child suitability, childhood enjoyment/intensity, market/vendor weekends, named-park use and picnic/game recommendations. This is not an independently measured recall score. Compared with the known-case4→1→0 result, the additional cases demonstrate why a few fixed examples cannot establish general semantic correctness.

No dictionary expansion, staff-specific patch or revised scope rule was fitted to this confirmation and re-reported as a pass. These sixteen cases are now exposed development evidence if reused; they must not be called untouched in a later iteration.

## Stop/go decision and the larger project

**Narrow use; stop the prompt/model-search loop for this round.** Freeze v0.2.2 as a diagnostic candidate, not validated semantic labels. Source-traceable conversion, independent fallback, missingness and local error isolation are useful implemented engineering. Typed semantic attribution and descriptor routing remain provisional and are not promoted automatically.

The prepared [original-review research-baseline profile](../../../configs/reviews/original_review_baseline_profile.json) enables the original-text comparator and holds structured semantic inputs/routing off for that comparator. It preserves source/hash/association provenance and scope disagreements. A private candidate manifest records all16 sources, their arm-specific availability and pending admission. No source is silently relabeled, no missing mapping becomes zero, and no review becomes an emotion target.

This is the **original-review-only comparator already required by the project**, not a permanent replacement of the proposed original-plus-linked model. Keep all raw linked statements, conditions, relationships and mappings for a later original-only versus original-plus-linked ablation. Descriptor semantics need a separately defensible catalogue/routing procedure; the current word list is not that validation.

**Next project work:** original-review/location association and feature-baseline preparation under the existing source/membership/cohort gates, alongside the visual/Place Pulse work. Do not wait for a perfect optional descriptor extractor before preparing the original-text baseline. No extra prompt iteration, model-capacity sweep, full-sixty extraction, new annotation campaign, embeddings or predictor training was executed or commissioned here. P4 semantic quality and the matched cohort are not falsely marked complete.

## Artifacts, budget and cleanup

All228 remote artifact hashes match locally after retrieval and before pod deletion. Private raw prompts, source texts, response bodies, compiled records, executed code snapshot and replay outputs are saved separately from this public aggregate report. Original historical experiments remain unchanged.

RTX A6000 was unavailable and an A40 allocation failed without renting an instance. The created **RTX6000 Ada cost$1.09/hour**. Provider auto-stop was set at creation for21:12 UTC, with the experiment deadline21:02 UTC; both are below the user limits of two hours/$2. The pod was created19:40:59 UTC and cleanup verified19:48:13 UTC, approximately7.2 minutes. **Elapsed GPU estimate$0.1313**, not an itemized invoice; disk/rounding not separately measured. The owned pod was deleted (204), and the subsequent pod list was empty. No GPU or persistent storage remains.
