# ABC v1 validation sequence

Codebook: [owner-abc-1.0](../topics/REVIEW_ABC_CODEBOOK_V1.md). This version refines existing work. No inference is recorded by this plan.

## Packet1 — local contracts and reference preparation

Completed in the [implementation receipt](../../evidence/placepulse/review_abc_refinement_2026-12-29/README.md):32 human-reviewed development records,73 fixed source units/47 A/17 B/9 C; source/span and unchanged-label checks;22 gate/scorer/transport fault/preservation tests. Human-label routing roundtrip verifies wiring only, never semantic accuracy. Historical raw outputs and old codebooks remain unchanged.

## Packet2 — frozen gate-only live baseline

Before renting, prepare all source units, full contexts, hashes, prompt/schema versions, reference fingerprint, scoring script and run manifest locally. The model receives quotes/IDs and source context, never human labels/notes. Default prompt has no source-specific answer examples. If few-shot examples are later used, declare them and exclude their reviews from scored evaluation; current73 units are all development-exposed regardless.

Use the existing pinned27B candidate, thinking off, constrained schema, low temperature and fixed runtime options. No separate decision model, vote or support-category field. Up to32 review-classification calls, one per review with all observation units; optionally stage8 smoke calls then24 unchanged continuation calls. Stop for transport/schema integration faults, preserve artifacts and do not silently retry/tune between groups. No partition calls in this gate-only test. It does not measure automatic segmentation/discovery.

Prefer a cheaper GPU fitting the pinned model, verify live price/stock before renting and minimize download/load idle time. Prepare/evaluate/report on CPU. Preserve the existing$2/two-hour maximum; retrieve/hash-verify before terminating owned compute and verify cleanup. No GPU is rented just because this plan exists.

First establish the ABC baseline: no older outputs implement these confirmed labels, and an old retained/context/held-to-ABC mapping is not a valid new-codebook baseline. Version mismatches must fail rather than create spurious improvement claims. Report every reference unit, including pending predictions, with a full A/B/C/pending matrix and review-level breakdown. Do not report human-label replay as a model test.

Provisional engineering advancement targets: all sources preserved; no fabricated C on technical failure;100% prediction completeness/schema contract; A precision/recall at least90%, B recall at least85%, and no known mixed-review/context-loss failure. These are explicit development triage targets, not scientific validity or a reason to optimize endlessly on73 units. If missed, inspect error clusters and revise only one justified component in a new version rather than search models/prompts blindly. Borderline owner cases remain scored as supplied, with their notes disclosed. A passing small score does not establish full-batch readiness.

## Packet3 — stability and end-to-end coverage

In a separate frozen packet, repeat a small preselected set and change only input presentation (source unchanged). Report per-unit label flips and whether they affect A or B, not just response validity. Do not manufacture review content or claim stable output is correct. CPU-only fault tests cover timeout/malformed/unknown/duplicate/missing responses; no need to rent a GPU to repeat them.

Then use the preserved source partition/observation machinery on actual reviews and measure missed/merged useful units, source coverage, qualifiers, scope and supported relationships separately. A fixed-unit ABC score is not extraction/referent accuracy. Preserve original-text availability even when linked extraction fails. A/B/C need not become an extra source of emotion targets or compulsory descriptor values.

## Packet4 — broader development and independent evaluation

The current32 reviews refine definitions and are a regression/calibration set. No retrospective split makes them untouched. A fresh reserved sample needs its reference decisions fixed before predictions are inspected and must not be reused for tuning without retirement as a test. Keep genuine edge cases separate from representative sampling; report denominators/dependence by review/place. No new bulk human campaign is required now; the owner's volunteered32-case audit supersedes the earlier no-new-annotation assumption only for this authorized work.

Increases in development agreement must be accompanied by false-admission, useful-content loss, B-context retention and coverage checks. Known-case improvement plus reserved-case regression is a warning, not success. Uncertainty/borderline notes are retained; do not recode them or manipulate punctuation/units after seeing outputs. Model unit-ID outputs avoid the previous punctuation artifact; any future end-to-end alignment method gets its own prospective version.

Independent semantic accuracy, downstream utility and eventual location-model improvement remain unestablished. Later compare original-text and original-plus-linked location inputs using the same PP-based target/splits; don't replace the agreed architecture simply because one extraction diagnostic fails.
