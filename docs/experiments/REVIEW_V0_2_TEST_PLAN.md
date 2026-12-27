# Review codebook v0.2 test specification — December 27, 2026

**Executed:** [results, failures and the separate scope-interface retest](../../evidence/placepulse/review_v0_2_test_2026-12-27/README.md) are recorded. The original plan below is retained; the amendment is explicitly post-initial-test. Testing completed, full-batch readiness did not.

[Codebook](../topics/REVIEW_CODEBOOK_V0_2.md) · [Processing definition](../topics/REVIEW_PROCESSING.md) · [Execution plan](<../../12-19 execution plan/README.md>)

The user explicitly requested proceeding until v0.2 is tested. This packet implements the v0.2 contract and exercises actual extraction on authentic reviews; it is not a multimodal predictor experiment, model-capacity search or human-annotation campaign.

## Questions and scope

1. Can the software preserve original text independently when linking fails?
2. Can it quarantine an invalid claim/link locally while retaining clear content?
3. Does one frozen, previously used Qwen3 8B model return source-grounded scope and linked records under this contract?
4. What attribution, qualifier or descriptor errors remain on these diagnostic cases?

Existing context: v0.1's twenty checks do not test v0.2; prior quote validity/stability did not prove attribution correctness. No new semantic gold or calibrated-confidence claim is introduced.

## Frozen source and model protocol

Sixteen purposive authentic records from the previously inspected sixty, chosen before inference: nine Clark Park and seven Woodland. They include standalone appraisals, reported history/use, a performance/event-only distinction, uncertain references, uncertain facilities, unrelated auto-repair/retail wording, hazards, indoor/contextual content and a named-place comparison. Several were previously discussed or illustrated; this is not an independent held-out sample.

Two calls at most per review:

- **Scope pass:** preserve coherent original spans; retain/exclude/hold with a recorded basis. Trace every non-whitespace source character, reporting any uncovered region rather than silently dropping it.
- **Linked pass:** only for mechanically retained passages, with original wording already stored. Identify referents/claims, local qualifiers, descriptive mentions and supported links. Scope is not recomputed from linked success. A scope hold/exclusion leads to an explicit linked-call skip.

Model: `qwen3:8b`, pinned to its retrieved model digest before the first call. Temperature 0, seed 42, context 16,384, thinking false; maximum generated tokens 1,536 for scope and 4,096 for linked output. Schema supplied as the output grammar and in the system instruction. No expected fixture responses, previous decisions, PP targets, star ratings or reviewer attributes are sent to the model. Source-anchor metadata is context, not verified final location membership.

No automatic inference retries. Maximum 34 calls and two transport-only retries if required; record all attempts. Stop on systematic transport/protocol failure or resource cap. No full-sixty expansion, model ranking, parameter tuning or encoder training. GPU cap $2 and 45 minutes, then terminate after retrieving results. Raw reviews/responses remain local; public receipts use hashes, numeric outcomes, error types and bounded diagnostic paraphrases.

## Mechanical checks

Thirty checks on authentic-source structural fixtures and explicit fault injection cover schema validity, identity/hash joins, original fallback, local quote/reference errors, missing/overlapping scope, conditional attachment, contrast preservation, unresolved/other referents, pending descriptor mapping, ID normalization and exclusion of unapproved emotion-score fields. Fixtures and transformations are engineering probes, not natural-review additions or semantic gold.

The original route must be unchanged when a linked response is missing or rejected. An unknown referent can withhold that claim without deleting independently valid source text or clear neighboring claims. Descriptor candidates remain pending, with no numerical image values or automatic geographic admission.

## Reporting and completion criteria

Report scheduled/completed/skipped calls, transport failures, JSON/schema validity, contract-valid/partial/quarantined counts, quote/reference errors, observed prompt/output token ranges, raw-response hashes, original/linked availability and actual cleanup. Count every attempted review, including failures; a linked skip is not a successful extraction.

Completion requires an accounted execution ledger, retained raw outputs, passing mechanical checks, actual model-output inspection and explicit limitations. It does not require forcing all model responses to pass. Separate the following conclusions:

- **Software checks pass:** the specified engineering behavior survived these probes.
- **Model smoke test completed:** a pinned extractor was actually exercised on these authentic cases.
- **Ready for further use:** assess observed errors; valid JSON does not settle this.
- **Semantic accuracy validated:** unavailable without an appropriate independent reference; do not claim it from assistant inspection, agreement or PP scores.

Qualitative output inspection should focus on actual targets, claims unsupported by quotes, invented causes, local time/negation/uncertainty, and confusion between source POI and constructed location. Record examples and consequences without turning inspection into an unreported gold-label campaign. If failures are found, keep the original attempt before any bounded correction or later retest.
