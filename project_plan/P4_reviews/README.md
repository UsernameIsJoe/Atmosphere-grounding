# P4 — Preserve and process useful review information

[Project plan](../README.md) · [ABC definitions](#the-owner-defined-abc-gate) · [Process](#the-process) · [Results](#what-has-actually-been-tested) · [Next test](#the-next-meaningful-test) · [Code](#code-and-evidence)

**Main P4 report — updated December 31, 2026.** Owner ABC v1, a source-preserving compiler, a request preparer, a bounded runner and an evaluator are implemented. The recorded local receipt has **22 mechanical checks and 32 prepared requests**. **No live ABC v1 model baseline, confusion matrix or independent semantic accuracy exists yet.** Earlier model runs used different rules and cannot substitute for this baseline.

## Purpose and handoff

P4 turns reviews into traceable model inputs without replacing the source with unsupported interpretations. Retain useful place information, activities/experience, atmosphere, explicit emotions, qualifiers and supported relationships. The intended architecture keeps **original-text and linked-statement representations**; it is not a requirement to convert every review into six emotion scores.

Reviews remain input evidence. Place Pulse supplies the adopted emotion targets in P3. P4 usefulness is separate from identity, location membership and visual correspondence: an A unit can still have an unresolved referent. Missing extraction or descriptor mapping does not become an emotion target, zero-valued attribute or C label.

## The owner-defined ABC gate

| Label | Definition | What happens to it |
|---|---|---|
| **A** | The unit itself clearly qualifies as useful place information or experience | Retain as useful evidence and as original source passages |
| **B** | Insufficient as A on its own, but helps interpret or support the full review | Keep available with A and full context; do not invent support links |
| **C** | Neither qualifies as A nor contributes as B | Not selected for useful extraction; original source still preserved |
| Technical pending | Missing, invalid, duplicate, unknown-ID or transport-failed prediction | Processing metadata only; **not a fourth model label and never fabricated C** |

“Clear” means fitting the A definition, not merely understandable English. General staff experience, use and event experience can be useful; no staff/event keyword blacklist applies. A comparison to another place may provide B context. Vague attachment or generic praise does not automatically qualify as A. Consult the [current codebook](../../docs/topics/REVIEW_ABC_CODEBOOK_V1.md) for actual boundaries and tie-breakers; owner notes remain preserved in the private reference.

## The process

This flowchart covers the implemented ABC path. The next live baseline uses **fixed owner-audited units**, so automatic segmentation and linked extraction are not included in its score.

```mermaid
flowchart TD
    S["Original review, hash, anchor and full context"] --> V["Exact source units and quote-offset checks"]
    V --> Q["Frozen label-free request: unit IDs and quotes"]
    Q --> M["ABC model call — live baseline pending"]
    M --> C{"Valid, unique known-unit decision?"}
    C -->|No| P["Technical pending; preserve source and raw output"]
    C -->|A| A["Useful units and exact original passages"]
    C -->|B| B["Support context retained"]
    C -->|C| N["Not selected; original retained"]
    A --> D["Scoped downstream extraction payload"]
    B --> D
    S --> D
    D --> L["Later linked extraction and encodings — not validated by gate test"]
    M --> E["CPU evaluator: ABC plus pending matrix"]
```

The compiler independently preserves A passages even when later linked extraction fails. The downstream payload includes A, B and full context, with instructions that context may explain A rather than silently promote B/C or manufacture causal links. It does not verify place identity or generate a validated linked representation by itself.

### Implemented versus still to validate

| Component | Current state | What its checks do not establish |
|---|---|---|
| Owner codebook and audit | 32 reviews / 73 exact units, labels and notes retained | Untouched gold or universal agreement |
| Source-unit adapter and compiler | Hash/span/ID checks; A/B/C routing; pending-safe failures; original preservation | Automatic unit discovery or model interpretation quality |
| Frozen request preparation | Source contexts, units, prompt/schema, hashes and runtime configuration prepared without answers/notes | Successful live inference |
| Runner | Existing Ollama transport; bounded calls/deadline; no pod allocation; raw outputs retained | A model run having occurred |
| Evaluator | Fixed unit IDs; version/fingerprint checks; ABC plus technical-pending columns; precision/recall | A measured confusion matrix before actual predictions exist |
| Linked claims, referents and relations | Earlier machinery retained; ABC-scoped downstream payload implemented | End-to-end correctness under the current codebook |
| Original/linked embeddings and descriptors | Architecture and routes documented | A validated full cache or compulsory attribute assignment; descriptor mapping remains not_run in the receipt |

## What has actually been tested

![Owner reference label distribution: forty-seven A, seventeen B and nine C, with no model-performance claim](figures/human_reference.svg)

| Evidence | Recorded result | Correct interpretation |
|---|---:|---|
| Owner audit | **32 reviews / 73 units: 47 A, 17 B, 9 C** | Single-owner, development-exposed reference |
| Exact source/unit checks | **32 reviews / 73 units verified; 73 labels unchanged** | Source preservation, not model agreement |
| Local gate/scorer/transport fault checks | **22 pass in the saved receipt** | Mechanical implementation behavior |
| Label-free request preparation | **32 requests / 73 units** | Packet preparation, not inference |
| Simulated transport outputs | Fixed-C responses and a timeout fault | Wiring only; not semantic results |
| Live ABC v1 predictions | **Not run** | No current-codebook accuracy or confusion matrix |
| Automatic unit discovery, stability and independent evaluation | **Not run for this revision** | Not yet ready for an unrestricted full batch |

The current documentation audit checks the implementation and public receipts; it does **not** reread the private human reference or rerun those 22 reference-dependent tests. Their recorded result remains dated evidence. No labels or notes were changed.

### What a future result must show

The evaluator already supports rows A/B/C and columns A/B/C/technical-pending, plus A precision/recall, B/C recall, prediction completeness and per-review errors. Publish that matrix **after** a genuine baseline; do not fill one with human-label replay or convert old gate outputs to claim improvement.

A fixed-unit gate score does not measure missed useful statements, merged units, referent accuracy, qualifier preservation, embedding quality or downstream location-model usefulness. Stable predictions can still be consistently wrong. The existing 32 reviews cannot become an untouched holdout through a retrospective split.

## The next meaningful test

The [validation plan](VALIDATION_PLAN.md) governs the bounded sequence. P1/P3 protocol closure is sufficient to proceed with the existing P4 packet; the separate Cambridge 40-review location experiment is not silently added to an external inference run.

1. **Frozen live gate baseline:** prepare locally, verify model/prompt/schema/reference versions and run at most 32 review-classification calls with all fixed units. The existing plan allows eight smoke calls followed by 24 unchanged continuation calls. The model sees source context and quotes, never human answers or notes. Stop and preserve faults; do not tune between groups.
2. **Report the actual mistakes:** ABC/pending matrix, A precision/recall, B/C recall, useful-content loss, false admissions, completeness and the largest error clusters by review. Existing provisional triage targets are 100% completeness/schema preservation, A precision/recall ≥90%, B recall ≥85% and no known context-loss failure. These are development checks, not scientific proof or permission for endless tuning.
3. **Separate stability and end-to-end packet:** preselect repeats/presentation changes; measure label flips, discovery coverage, scope, qualifiers and supported relations separately. Keep original-text access when the linked branch fails.
4. **Reserved evaluation before scaling:** use a prospectively reserved sample with declared reference decisions and review/place dependence. Do not automatically start a new bulk labeling campaign or resume the paused decision-model search.

This documentation task allocates no compute and makes no external model calls. The existing bounded plan retains its $2/two-hour ceiling and cleanup requirements; it does not require another permission request merely to restate prior authorization. The owner's no-Runpod constraint for the P2 location task remains separate and unchanged. Costs and deployment are governed by the actual authorized run scope, not by a phase-page edit.

## Code and evidence

| Purpose | Direct link |
|---|---|
| Current definitions and boundaries | [REVIEW_ABC_CODEBOOK_V1.md](../../docs/topics/REVIEW_ABC_CODEBOOK_V1.md) |
| Broader source/linked processing method | [REVIEW_PROCESSING.md](../../docs/topics/REVIEW_PROCESSING.md) |
| Source-preserving ABC compiler and downstream adapter | [review_abc.py](../../tools/reviews/review_abc.py) |
| Freeze label-free requests | [prepare_review_abc.py](../../tools/reviews/prepare_review_abc.py) |
| Execute prepared requests, without allocating compute | [run_review_abc.py](../../tools/reviews/run_review_abc.py) |
| Score actual predictions against fixed units | [evaluate_review_abc.py](../../tools/reviews/evaluate_review_abc.py) |
| Current reference-dependent contract tests | [test_review_abc.py](../../tools/reviews/test_review_abc.py) |
| Prompt | [review_abc_v1.txt](../../prompts/reviews/review_abc_v1.txt) |
| Human audit and provenance | [audit summary](human_audit/README.md) · [public reference manifest](evidence/review_abc_refinement_2026-12-29/reference_manifest.json) |
| Recorded implementation/test results | [dated receipt](evidence/review_abc_refinement_2026-12-29/README.md) · [local_validation.json](evidence/review_abc_refinement_2026-12-29/local_validation.json) |
| Validation sequence and budgets | [VALIDATION_PLAN.md](VALIDATION_PLAN.md) |
| Rebuild this reference-distribution figure | [plot_phase_reports.py](../../tools/reporting/plot_phase_reports.py) · [figure provenance](figures/human_reference_provenance.json) |

Reproduction commands are in the dated receipt and require the authorized private reference in its existing storage. Do not commit its raw texts/notes or infer access from the public manifest. [Review tools](../../tools/reviews/README.md) and [prior experiments](../../references/P4/README.md) preserve earlier methods and failures without making their labels current.

**Phase milestone:** a traceable review-input pipeline with measured engineering reliability and explicitly bounded semantic claims. It has not yet reached live-baseline or full-batch readiness.
