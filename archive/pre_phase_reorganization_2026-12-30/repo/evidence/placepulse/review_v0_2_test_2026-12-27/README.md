# Review codebook v0.2 — actual test results, December 27, 2026

[Codebook](../../../docs/topics/REVIEW_CODEBOOK_V0_2.md) · [Test specification](../../../docs/experiments/REVIEW_V0_2_TEST_PLAN.md) · [Primary plan](<../../../12-19 execution plan/README.md>) · [Execution register](<../../../12-19 execution plan/EXECUTION_REGISTER.md>)

**The codebook is now tested on actual model outputs, but is not ready for the full sixty-review batch.** Mechanical checks pass; the first live run exposed scope-span and semantic-attribution/mapping problems. One scope-interface correction passed a four-case retrospective retest. No semantic-accuracy percentage, full-pipeline readiness or trained emotion predictor is claimed.

## What ran

- **36 mechanical checks:** the original 30 v0.2 checks plus 6 for the scope-ID amendment; all passed. These are new v0.2 checks, not v0.1's twenty recycled as new evidence. Fixtures and fault injections use authentic source text and are not new natural reviews or semantic gold.
- **16 authentic reviews:** nine Clark and seven Woodland, purposively chosen from the existing sixty. Prior discussion/fixture overlap is explicit; these are diagnostic cases, not an independent test sample.
- **Initial frozen two-stage model test:** 16 scope calls, followed by 14 linked calls on only mechanically retained passages. Two linked calls were explicitly skipped because no valid retained scope remained.
- **Bounded amendment/retest:** 4 additional scope-only calls on known initial failures. Total **34 live calls**, with no automatic inference retries, transport failures or output truncations. No full-sixty expansion occurred.

[Run plan](run_plan.json) was written before inference; [call ledger](call_ledger.csv) accounts for every attempt. [Scope](scope_manifest.json) and [linked](linked_manifest.json) manifests pin the original prompt/schema payload hashes. The [interface amendment](scope_selector_amendment.json) was recorded after observing initial failures and before the four retest calls. Original results were not overwritten.

## Initial results — do not confuse JSON with source fidelity

| Check | Scope | Linked |
|---|---:|---:|
| Actual calls | 16 | 14 |
| JSON/schema-valid response bodies | 16 | 14 |
| Fully contract-valid responses | 5 | 8 |
| Partial responses with quarantined components | 11 | 6 |
| Transport/truncation failures | 0 | 0 |

Across all sixteen source reviews, **14 retained some original text and 9 produced some candidate linked text**. Only **3 reviews fully passed both initial contracts**. Those counts say nothing about semantic accuracy. The linked-stage denominator is fourteen, and its inputs sometimes cover only a fraction of the original review because the scope pass lost other passages. A downstream valid record must not be described as complete extraction of the entire review.

[Metrics](metrics.json) · [Per-review outcomes](review_outcomes.csv) · [Scope receipts](scope_receipts.json) · [Linked receipts](linked_receipts.json).

## What failed

The scope model often used occurrence values as passage numbering rather than occurrences of the same exact quote. Strict checks recorded eleven invalid-occurrence errors, one nonexact quote, two overlapping passage records from one source, and eleven source-coverage warnings. Some coverage warnings concern punctuation; others reflect substantial lost content. They are not all equivalent errors.

The linked pass produced unsupported referent-name quotes, including names supplied in source metadata but absent from original language. Parent referent failures then created dangling dependent claims. Other failures include invalid experiencer fields and a link crossing claim namespaces. The validator quarantined these components and preserved independently retained original text; it did not silently repair them.

More seriously, source-based inspection found examples that were structurally valid but do not meet the intended meanings: dog-related text assigned to people presence; discarded material used as people evidence; a dirty-condition phrase labeled as negation; event enjoyment and an unclear referent treated as source-setting feelings. [Qualitative findings](qualitative_findings.json) document these as assistant diagnostic observations, not a new independent gold-label dataset. They demonstrate why structural success cannot establish semantic readiness.

No emotion scores or review-derived targets were trained. Descriptor mentions remain pending candidates with no approved catalogue reference or final location admission. Even plausible text observations are not measured image attributes.

## Scope-ID correction and its limits

The tested amendment removes source copying/occurrence counting from the scope model. The host supplies immutable source passage IDs; the model returns retention/hold/exclusion decisions over them. For these four short-review diagnostics, there was one whole-review candidate each. The host reconstructs exact original spans; unknown or duplicate IDs and modified candidates are rejected.

All **4/4 retest responses passed the amended scope contract** with exact source text preserved: three retained decisions and one unrelated-material exclusion. [Retest receipt](scope_selector_receipt.json) · [Six adapter checks](selector_mechanical_receipt.json). The [selector schema](../../../configs/reviews/review_v0_2_scope_selector.schema.json), [selector prompt](../../../prompts/reviews/review_v0_2_scope_selector.txt) and [frozen retest preparer](../../../tools/reviews/prepare_scope_selector_retest_v0_2.py) preserve this amendment separately. This supports the interface change on these four cases only. They were selected because the initial attempt failed; this is neither an independent improvement estimate nor evidence that every decision is semantically right. Granular candidate construction for longer/mixed reviews and the linked stage under the amended scope were not tested.

The original 5/16 scope and 8/14 linked figures remain the first frozen test results. Do not replace them with the retrospective scope result or report the amended end-to-end pipeline as passing.

## Model, resources and cleanup

Qwen3 8B Q4_K_M, digest `500a1f067a9f782620b40bee6f7b0c89e17ae61f686b92c24933e4ca4b2b8b41`; Ollama **0.40.26**. Temperature 0, seed 42, context 16,384, thinking false. Actual prompt token ranges were 755–815 for initial scope and 1,719–1,815 for linked; all returned without truncation. The image tag was `ollama/ollama:latest`; measured runtime version and binary SHA are pinned in [runtime evidence](runtime.json), not falsely represented as an immutable container-image digest.

A secure A40 was created at **$0.59/hour**, terminated after roughly eleven minutes, and the post-termination pod list was empty. The elapsed-time GPU estimate is approximately **$0.11**, not an itemized invoice; storage/rounding were not separately measured. [Cleanup receipt](cleanup_receipt.json). No GPU, endpoint or paid storage was intentionally retained.

All three raw response files were retrieved and SHA-256 verified against the pod before termination: [hashes](remote_raw_hashes.json). Raw source texts, complete model responses, payloads and compiled records are retained in a private run archive rather than republished as a public corpus. Public receipts contain counts, source hashes, bounded error descriptions and model/runtime provenance.

## Reproduce and remaining work

Implementation files are versioned outside the immutable archive:

- [Scope/linked schemas and components](../../../configs/reviews/review_v0_2_components.json), [scope schema](../../../configs/reviews/review_v0_2_scope.schema.json), [linked schema](../../../configs/reviews/review_v0_2_linked.schema.json).
- [Scope prompt](../../../prompts/reviews/review_v0_2_scope.txt), [linked prompt](../../../prompts/reviews/review_v0_2_linked.txt).
- [Validator/assembler and selector adapter](../../../tools/reviews/linked_review_v0_2.py), [preparation/ingestion runner](../../../tools/reviews/run_review_v0_2.py), [bounded transport](../../../tools/reviews/ollama_v02_transport.py).
- [Thirty contract checks](../../../tools/reviews/test_linked_review_v0_2.py) and [six selector checks](../../../tools/reviews/test_scope_selector_v0_2.py). Python standard library plus jsonschema is required locally; the pod transport uses only Python's standard library and Ollama.

Use the private run's exact source file to reproduce mechanical checks:

```bash
python tools/reviews/test_linked_review_v0_2.py --sample /path/to/selected_for_inspection.json --receipt /tmp/contract_receipt.json
python tools/reviews/test_scope_selector_v0_2.py --sample /path/to/selected_for_inspection.json --receipt /tmp/selector_receipt.json
```

A live rerun also needs the saved request/payload files and the pinned model/runtime; it is not executed by these commands. Unit results do not require a new paid GPU.

**Next:** retain the source-ID scope direction, remove unsupported metadata-name quote generation from the linked interface, tighten descriptive/qualifier mapping, then run a fresh bounded end-to-end diagnostic with explicit untouched-versus-reused case accounting. Do not automatically expand to sixty or start predictor training. A stronger model is not assumed to solve the attribution problems; earlier capacity/context findings still apply.

[Code hashes](code_manifest.json) and [offline replay evidence](replay_receipt.json) pin the final implementation and confirm that it reproduces the original summaries from unchanged raw responses. The requested testing is complete and its negative findings are preserved. P4 is partially exercised, not semantically validated or closed; the matched cohort, final location/target protocol and multimodal prediction milestones remain open.
