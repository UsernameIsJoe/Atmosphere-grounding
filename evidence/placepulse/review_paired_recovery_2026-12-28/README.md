# Paired review extraction — completed December 28, 2026

**The corrected comparison ran to completion. The 27B model improves source-fidelity/engineering outcomes substantially, but still makes semantic attribution and descriptor errors. This is not full-batch readiness.**

[Metrics](metrics.json) · [Protocol](protocol.json) · [Runtime](runtime.json) · [Replay](replay_receipt.json) · [Source inspection](qualitative_findings.json) · [Execution receipt](receipt.json) · [Cleanup](cleanup_receipt.json)

## Same frozen pipeline, same 16 reused reviews

Both models received identical corrected prompts, schema definitions, host-owned passage/reference interfaces and options: temperature 0, seed 42, context 16,384, thinking false. Scope uses the immutable whole-review p0 ID; source referent r0 is supplied by the host rather than copied from metadata into a claimed source quote. Other referents require source support. Original text remains independently available when linked extraction fails. All sixteen cases are development cases reused from December 27; zero untouched cases or new independent semantic labels.

| Actual corrected result | Qwen3 8B | Previously used qwen3.8:27b |
|---|---:|---:|
| Scope calls / fully contract-valid | 16 / 16 | 16 / 16 |
| Linked calls / fully contract-valid | 15 / 1 | 13 / 11 |
| Partial linked responses | 14 | 2 |
| Linked skips after scope | 1 | 3 |
| Reviews retaining original text | 15 | 13 |
| Reviews with some eligible linked text | 2 | 13 |
| On the same 13 mutually retained reviews: full linked contracts | 1/13 | 11/13 |
| Median scope call seconds | 0.894 | 1.738 |
| Median linked call seconds | 3.957 | 3.804 |
| Transport failures / truncations | 0 / 0 | 0 / 0 |

There were **60 corrected calls**: 32 scope and 28 linked. The different linked denominators reflect scope choices, not dropped failed calls. Both held/excluded the auto-repair-only review; 27B additionally held the ambiguous creatures/relaxation reference and excluded commercial descriptions. The latter exclusion is not automatically correct: distinct commercial referents can be meaningful under the codebook. Contract-valid scope means valid selection structure and exact source reconstruction, not correct relevance judgment. Full linked contract status can also include a no-supported-claim response; it is not complete semantic extraction. Availability means some text survives, not an independently correct or complete representation.

27B produced no nonexact-quote, quote-occurrence or dangling-referent errors in this corrected run. Its three validator errors were two experiencer fields on non-feeling claims and one link whose quote did not cover both endpoints. 8B retained 10 occurrence errors, 10 nonexact/missing quote errors, 27 dangling claim references, one experiencer error and two dangling/self links. Error counts may overlap within a response.

The original December 27 8B baseline (scope 5/16, linked 8/14) remains unchanged. The corrected 8B linked result is worse than that earlier result; different contracts and prompts prevent a clean before/after improvement claim. The useful paired contrast here is between both models under the same new freeze, including 1/13 versus 11/13 on mutual retention.

## Remaining semantic failures

Assistant inspection of actual sources and outputs found examples that pass structural checks but violate the intended meanings: dogs mapped to people; isolated event praise assigned to source-setting atmosphere; a general humanity/love slogan assigned as source-targeted personal feeling; and an unspecified field mapped to vegetation condition. No independent semantic accuracy score is inferred. The named-alternative case is handled more faithfully by 27B, preserving the other park and source setting separately. Dirty-condition/discarded-material text stays unmapped rather than being forced into a descriptor group. Full observations and claim limits are in the source-inspection receipt.

**Decision:** keep 27B as the better candidate for the next targeted diagnostic; do not treat its output as truth or launch the sixty-review batch. Address descriptor category membership and event/general-feeling target attribution with explicit abstention/quarantine, preserve original fallback, and account for reused versus untouched cases in any follow-up. No predictor training, review-derived emotion targets or scientific P4 completion is claimed.

## Exact models and interpretation limits

Both model digests matched the earlier receipts. 8B is Qwen3 8.2B Q4_K_M, architecture qwen3. The previously recorded tag qwen3.8:27b reports **27.3B Q4_K_M, architecture qwen35**, parent tag qwen3.8:27b-q4_K_M. They are different model bundles/architectures, not an isolated parameter-count ablation. Templates and model metadata are retained privately; runtime.json records model details, inherited parameter settings and template hashes. Ollama is 0.40.26, binary hash pinned. The container was ollama/ollama:latest, not falsely pinned to an immutable image digest.

Median linked latency is similar in this small run. Total call seconds include unequal load costs (8B was warm after the failed attempt; 27B loaded cold), so they are not a controlled speed or per-model cost comparison. Both used the same rented A6000.

## Failed attempt and scheduling accountability

The original overnight automation existed: it started at 00:01:31 EST and ended at 00:02:55 without running the experiment; no runtime blocker was established. The later claim that the automation was missing was incorrect. An initial interactive recovery was separately blocked by automatic review of the private-data transfer, with no data uploaded and its GPU terminated. The user then explicitly approved sending the sixteen review texts and extraction code to a temporary Runpod container.

During this approved run, the first implementation omitted the schema field definitions from model instructions while enforcing its JSON grammar. That 8B-only attempt made **31 calls**, was stopped before 27B inference, and remains separately preserved as an aborted implementation diagnostic. The runner was corrected to include the complete schema text and remove an inconsistent local-reference instruction. A new payload was frozen before rerunning **both** models; neither prompt nor codebook was tuned between the corrected models. The local bounded amendment permits at most 31 failed-attempt calls plus 64 corrected calls, without expanding beyond the same sixteen reviews or the two-hour/$2 user cap. Actual total: **91 live calls**, no automatic inference retries. No failed outputs were overwritten or counted as the valid paired comparison.

## Verification, cost and cleanup

Thirty prior linked checks, six prior selector checks and six reference/schema-delivery checks pass: **42 mechanical checks** total, not 42 new independent cases. The new regression check detects omission of model-visible schema definitions. Offline replay reproduces all 32 corrected scope records, all 28 linked records and all 28 candidate input records with zero mismatches. All sixty corrected response bodies pass their JSON schemas.

The output archive was retrieved before deletion and all **144 remote artifact hashes** match locally. Private raw prompts, review texts, responses, compiled outputs, runtime metadata and the failed attempt are saved separately from public aggregate receipts. The Library archive ID is libfile_a56192d6adf48191a78ff84825e7b40c.

The A40 allocation failed twice due to unavailable capacity; neither failed create rented a pod. A secure **RTX A6000 at $0.69/hour** ran from 18:09:53 UTC until deletion verified at 18:22:22 UTC (about 12.5 minutes). Provider auto-stop was set at creation for 19:58 UTC, before the two-hour deadline. **Estimated elapsed GPU charge: $0.1436**, not an itemized invoice; disk/rounding were not separately measured. The previous preapproval recovery estimate was at most $0.035. The owned pod was deleted, and the final pod list was empty. No GPU or persistent storage was retained.
