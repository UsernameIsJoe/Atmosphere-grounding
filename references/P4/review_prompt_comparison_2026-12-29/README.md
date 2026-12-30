# Codebook, examples and thinking comparison — December 29, 2026

**Executed: 69 calls, pinned 27B model, 32 previously approved/development-exposed reviews, unchanged source partitions.** Sharper definitions plus examples improve mechanical consistency; thinking mode is not adopted. Semantic reliability and full-batch readiness remain open.

## Fair comparisons

Three authentic reviews supplied six illustrative decisions about staff/activity, commercial/use, and other-place/time distinctions. They were excluded from the sharper arm's evaluation. Their labels are assistant-authored development illustrations, not independent gold. Full review context, JSON schema, low temperature and source checks were held in place. No prompt changed after inference started.

| Arm on the same 29 non-example reviews | Complete local contracts | Applicable known development checks |
|---|---:|---:|
| Saved atomic control | 27/29 | 7/7 |
| Commercial-boundary prompt | 26/29 | 5/7 |
| Sharper definitions + examples, thinking off | 29/29 | 7/7 |

The commercial arm also processed all 32 reviews: 29 complete and three partial contracts, 9/11 old named checks. Prices and specials moved to preserved commercial context, but the play-structure case lost observations to invalid target fields and event enjoyment acquired setting eligibility. The known price example still duplicated associations across both stores, typed opening hours as environmental description, and mixed product praise into a use observation. Do not adopt this arm by itself.

The sharper arm combined inclusion/exclusion rules, tie-breakers, an explicit decision order and examples. This test does not identify their separate contributions. Its 29/29 contracts and 7/7 narrow checks do not establish complete extraction or semantic accuracy. Example reviews were not re-evaluated in this arm; commercial generalization beyond the demonstrated example is not established.

| Paired subset: same 8 reviews and same sharper prompt | Thinking off | Thinking on |
|---|---:|---:|
| Complete contracts | 8/8 | 5/8 |
| Known development checks | 7/7 | 6/7 |
| Median call time | 8.00 s | 28.56 s |
| Total call time | 66.93 s | 283.91 s |

Thinking was actually returned in all eight enabled responses. It increased median runtime about 3.57 times and total runtime about 4.24 times, while producing three partial contracts and assigning event-related enjoyment to a setting. Keep thinking off for the next development candidate. These are engineering/development outcomes, not a general claim that thinking is inferior.

## Concrete observations and remaining weakness

- Successful boundary: price/special praise is preserved as commercial context rather than physical-setting evidence. Opening hours and vendor presence are not removed with it, although hours typing remains wrong in that arm.
- Successful regression repair: sharper rules/examples preserve the play structure, community-meeting attendance, vendor presence, and capability, with staff evaluation separate. Optional descriptor mapping cannot gate these observations.
- Thinking failure: in the isolated event review, the enabled arm retains enjoyment as a setting-feeling candidate. The disabled sharper arm preserves the event appraisal as context and holds the unsupported feeling target.
- Semantic limit despite valid JSON: the garbled Dollar-stroll review receives questionable additional-place referents in the sharper arm. Some ambiguous claims are correctly held, but complete contracts do not prove those extra referents are justified.

No numeric accuracy score, independent semantic validation, new human annotation, voting, fine-tuning, source expansion, embeddings, descriptors or predictor training is claimed. Reviews remain inputs; Place Pulse remains the adopted emotion reference. Missing descriptor mapping stays not_run, never zero.

## Decision and next bounded repair

Retain sharper definitions/examples with thinking off as the **preferred development candidate**, with the frozen example/evaluation separation preserved. Do not silently replace the current default extractor or mark the full-batch gate passed. The next repair should address referent identity and redundant target-field consistency at the schema/compiler boundary, with unresolved targets held and cached preservation controls replayed. Stop accumulating prompt variants or increasing model size without evidence. Any new inference gets a fresh frozen protocol; no further arms were added to this run.

This supports the process change: codebook = specification; constrained output/source checks = engineering guarantees; separate evaluation = evidence about semantic performance. The first two cannot substitute for the third.

## Reproducibility and resources

69/69 responses satisfy the JSON schema; local contract validity is separately reported above. All original review text is preserved. All 69 outputs replay with zero compiled, normalization-audit or candidate mismatches. Forty-one uploaded source/code files and 332 retrieved artifact hashes verify, and the full frozen protocol is unchanged. The original source partitions were reused; zero partition calls or inference retries occurred.

Model: `qwen3.8:27b`, digest `aaee06c39dcf2437cde036998d960e1fc1494b8191be7cc9657d01e509097813`; Ollama 0.40.26. Temperature 0, seed 42, context 16384, output caps 4096 off / 8192 on. Thinking on also changes its output budget, so the comparison is of these operational configurations. One A40 at $0.59/hour after a 4090 allocation failed for capacity. The cold first commercial call took 146 seconds; paired thinking timings use warm calls on the same GPU. Owned pod terminated after verified retrieval; post-cleanup pod list empty. GPU estimate is recorded in the cleanup receipt, not an invoice. Disk charges are not included in that GPU estimate. Both $2/two-hour bounds were respected.

Four new cached-response runner tests pass: evaluation/example separation, 69-call replay through all arms, transport stop without retry/source loss, and refusal to repeat a started run. The preceding 34 source/atomic/evidence tests also pass; these are mechanical checks, not semantic labels. Repository preservation checks pass.

Public receipts: [metrics](metrics.json), [frozen protocol](protocol_receipt.json), [cleanup](cleanup_receipt.json), [code hashes](code_manifest.json). Full source, examples, raw model responses and runtime metadata are retained in the private reproducibility archive; no raw corpus is published here.

Tools: [runner](../../../tools/reviews/review_prompt_refinement.py), [analyzer](../../../tools/reviews/analyze_prompt_refinement.py), [runner tests](../../../tools/reviews/test_prompt_refinement.py). Prior [atomic result](../review_statement_first_2026-12-28/README.md) and [deterministic grouping refinement](../review_refinement_2026-12-29/README.md) remain preserved.
