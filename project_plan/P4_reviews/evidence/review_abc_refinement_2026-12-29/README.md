# Human-refined ABC codebook and process — December29,2026

**Implemented and locally tested; no new LLM/GPU run.** This is a refinement of existing work using the owner's32-review/73-unit audit, not an erasure or wholesale pipeline replacement. Current gate definition: [owner-abc-1.0](../../../../docs/topics/REVIEW_ABC_CODEBOOK_V1.md).

## Owner definitions and unchanged reference

- A: the segment itself clearly qualifies as useful place information/experience. Clear means fitting A, not English fluency.
- B: insufficient as A itself, but helps interpret/support the full review.
- C: does neither. This replaces the assistant's old unclear-only C definition.

All73 explicit labels remain unchanged:47 A,17 B,9 C. Notes, exact source spans/hashes, borderline judgments, the great+public clarification and14a→14b support are retained in the private canonical human reference. All32 reviews were previously development-exposed; this is a single-owner development reference, not untouched test accuracy or complete target-identity gold. Existing assistant-authored reference sets and model results remain historical.

Important refinements: general staff experience can be A; another-place description can be B supporting a comparison; use need not be sensory; event experience or day-specific useful content is not automatically excluded. Vague attachment/generic approval is not automatically A. Weak atmospheric information can qualify without a word whitelist. Unreadable C notes are not confirmed semantic negatives. The owner explicitly asked for only A/B/C at this gate; no additional human/model target, support-kind, confidence or vote fields were added.

Retire the old check requiring no A anywhere in the garbled review: the owner assigns29a–29c C but29d A. Do not erase those useful words to make the old test pass. A is usefulness, not a claim that invented place identities are verified.

## What is retained

Exact original text, source hashes/codepoint offsets, source-complete context partitions, multiple observation units in mixed statements, qualifier/modality handling, conservative evidence grouping, cached outputs, raw provenance and the original-plus-linked architecture remain. Existing claim kinds/referents can be retained as metadata for downstream work; their older category-based routes do not override the new gate.

New [gate/compiler](../../../../tools/reviews/review_abc.py) accepts existing observation units or fixed human units, classifies A/B/C, preserves B for interpretation and leaves all original source available. It does not regenerate claims, create causal links, verify target identity, map descriptors, train a predictor or replace the linked extractor. Technical failures are pending metadata, not fabricated C labels. Pending is not a fourth model label.

The original useful-text route is assembled directly from A, independently of later linked-extraction success. The downstream adapter includes A units, B support units and full review context with scope restrictions: context may explain A, not silently promote B/C. No all-to-all B links are invented. C is not selected but never irreversibly deleted from the source.

## Evaluation and tests

The new [evaluator](../../../../tools/reviews/evaluate_review_abc.py) requires matching codebook version and reference fingerprint, then scores fixed host unit IDs. No model-regenerated quote matching means terminal punctuation cannot create apparent accuracy gains. A/B/C confusion matrices, A precision/recall, B/C recall and technical pending counts remain separate from JSON validity and source preservation. Missing/duplicate decisions are visible. Old codebook predictions are rejected as incompatible; a context/held-to-B/C mapping is not a new semantic baseline.

22 tests pass: reference/source roundtrip, general staff A, comparison B, B→A contextual availability, C/source retention, no technical-failure-to-C conversion, duplicate/unknown/missing IDs, tampered source/quotes, original double spaces, no label leakage in model inputs, legacy metadata preservation, overlapping evidence union, scorer failure/version/fingerprint behavior, request preparation and simulated runner/timeout paths. Simulated fixed-C responses test transport wiring, not correctness. Human-label routing roundtrip tests serialization, not73/73 model accuracy.

[Local validation](local_validation.json):32 original reviews and73 exact units verified; zero labels changed;32 label-free requests prepared on CPU. No actual ABC-model predictions exist yet. Automatic unit discovery, referent accuracy, stability, independent accuracy and downstream usefulness remain untested for this revision.

## Frozen next packet and cost

[Preparer](../../../../tools/reviews/prepare_review_abc.py) freezes exact requests, source-unit manifest, codebook/reference/prompt/schema and runtime options. The packet contains source context and unit IDs/quotes, not human answers or notes. [Runner](../../../../tools/reviews/run_review_abc.py) reuses the existing Ollama transport/pinned27B model, thinking off, and writes raw outputs plus pending-safe decisions. It performs no pod rental. It refuses existing output directories, validates frozen request/manifest hashes, stops after transport failure without retry, and checks the first8 schema outcomes before continuation. All source-preserving checks and scoring remain CPU-side.

The next authorized research packet, when actually executed, is at most32 fixed-unit review calls, optionally8 smoke then24 unchanged continuation, not a repeat of old69-call experiments. Prefer a cheaper fitting GPU, prepare everything locally, minimize download/load time, retrieve/hash-verify and terminate. Existing$2/two-hour maximum remains. Nothing was rented in this implementation task.

[Validation plan](../../VALIDATION_PLAN.md) sets provisional advancement targets and separates gate classification from discovery, stability and genuinely reserved evaluation. The current32 cannot be made untouched through a retrospective split. Freeze a new protocol for later comparisons, preserve regressions and do not broaden model search or add a decision model automatically.

## Usage

Prepare locally with the saved canonical human reference:

```sh
python tools/reviews/prepare_review_abc.py --reference /private/Atmosphere_Human_ABC_Reference_v1.json --prompt prompts/reviews/review_abc_v1.txt --output /private/abc_packet
```

When a bounded, configured Ollama runtime is actually available, run the prepared packet using an absolute deadline that reserves retrieval time. This command does not allocate compute:

```sh
python tools/reviews/run_review_abc.py --packet /private/abc_packet --output /private/abc_run --deadline UNIX_DEADLINE
```

Evaluate the resulting prediction pack locally:

```sh
python tools/reviews/evaluate_review_abc.py --reference /private/Atmosphere_Human_ABC_Reference_v1.json --predictions /private/abc_run/predictions.json --output /private/abc_agreement.json
```

Public receipts: [reference identity/fingerprint](reference_manifest.json), [local validation](local_validation.json), [code hashes](code_manifest.json). Private reference/notes are saved separately; no raw review corpus or human notes are committed publicly. Reviews remain inputs and PP remains the adopted emotion reference. Descriptor mapping stays not_run, unknown is not zero, and no full-batch/model-training gate is passed here.


## Documentation migration — December 30

This human-audit and implementation record belongs to P4, not Place Pulse. The reference manifest remains byte-identical. Its original codebook hash identifies the exact pre-migration document preserved in the [snapshot](../../../../archive/pre_phase_reorganization_2026-12-30/repo/docs/topics/REVIEW_ABC_CODEBOOK_V1.md). The active codebook has navigation-only link relocation; labels, definitions, prompts and implementation are unchanged. See the [migration record](../../../REORGANIZATION_2026-12-30.json). Raw human sources and notes remain private.

The preserved `code_manifest.json` also records the original validation-plan path/hash. Resolve such historical paths using the migration map or the immutable source commit; it is a run-provenance record, not a manifest regenerated by this cleanup.
