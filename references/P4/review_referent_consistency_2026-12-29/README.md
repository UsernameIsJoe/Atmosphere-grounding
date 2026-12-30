# Canonical referents and name-only admission guard — December 29

Implemented and tested offline using all69 cached responses from the [prompt comparison](../review_prompt_comparison_2026-12-29/README.md). Zero new inference calls or GPU spend. This is a deterministic adapter/compiler replay, not a test that the model follows the new schema.

## Changes

The new observation schema omits relation_to_source. The compiler derives it from referent_id and the referent table; a null target stays unresolved unless explicitly not_setting. Unknown/invalid referents are not silently assigned to the source setting. This establishes consistency, not correctness of the referent table.

A retained environmental description whose entire evidence is inside its proposed other-place name span is held unresolved: a name alone does not assert a feature/condition. No word blacklist, place whitelist or case-ID rule is used. All source text and observations remain available. Links incident on held observations lose setting eligibility.

The guard is deliberately narrow. It does not verify place identity, repair damaged source text or detect every invented association. A wrong target paired with a longer descriptive clause can still pass. Context-supported elliptical statements may be conservatively held; semantic recall/generalization have not been measured.

## Results

| Cached arm | Full contracts before | After canonical compilation | Name-only observations held |
|---|---:|---:|---:|
| Sharper/examples off | 29/29 | 29/29 | 2 |
| Commercial-only | 29/32 | 31/32 | 3 |
| Sharper/examples on | 5/8 | 5/8 | 0 |

On the preferred sharper/off arm, exactly two routes change: the two name-only fragments in the garbled Dollar-stroll review now go from retain_setting_candidate to hold_unresolved. Its five observations and full source remain; none is now eligible as setting evidence. All seven applicable preservation checks still pass. Commercial controls preserve the explicitly compared park's play-area description and nighttime qualifier. The commercial event-attribution error and opening-hours kind error remain; this fix does not address them. Thinking is still not adopted.

Nine tests cover the known miss, source/observation preservation, a genuine named-place feature, no noun blacklist, canonical relation derivation, nonmutation, rejection of the redundant model field, unknown targets and held-link propagation. Repository checks pass. Public aggregate metrics include every route change; private replay outputs are reproducible from the previously saved raw comparison archive.

## Next and decision-model question

Use this compiler/schema as the next development interface; no silent default rollout or full-batch readiness claim. The model's ability to follow the reduced schema still needs a small frozen inference check. Do not rerun partitioning or the prior69-call experiment.

A separate decision model could be a narrow verifier of whether a source clause supports a proposed target. The extractor already makes classification decisions; another model is an additional component, not inherently a truth reference. It must be tested for incremental catches and mistaken vetoes, with unresolved outcomes preserved. No model selection, voting, probability weighting or new decider run is adopted here; the older five-candidate study remains paused.

Tools: [compiler](../../../tools/reviews/referent_consistency.py), [cached replay](../../../tools/reviews/replay_referent_consistency.py), [tests](../../../tools/reviews/test_referent_consistency.py). [Metrics](metrics.json). Reviews remain inputs, PP remains the adopted emotion reference, descriptor mapping remains not_run. All cases are development-exposed; no semantic accuracy is estimated.
