# Data contracts and review codebook establishment

**Current pilot contract:** [P1–P3 release 1.0](PILOT_PROTOCOL_RELEASE_V1.md) freezes the bounded sources, fixed-origin 500 m-wide square baseline and training-only-anchor target protocol. Actual dataset release remains pending; [source/benchmark requirements](DATASET_RELEASE_BLOCKERS.md) remain enforced.

## December29 — current gate definition is owner-ABC v1

[Codebook](../docs/topics/REVIEW_ABC_CODEBOOK_V1.md) now owns eligibility semantics, refined by32 owner-reviewed development records/73 units and explicit final clarifications. A clearly useful information/experience, B supporting full-review context, C neither. No extra gate labels. This supersedes earlier assistant eligibility assumptions while preserving all raw provenance, context, observation/claim tools and original-plus-linked goals. Human labels are gate references only, not per-review emotion targets or full target-identity gold. [Implementation/next validation](P4_reviews/evidence/review_abc_refinement_2026-12-29/README.md).

Established December 19, 2026. [Roadmap](ROADMAP.md) · [Protocol](EXPERIMENT_PROTOCOL.md) · [Register](EXECUTION_REGISTER.md)

This specifies what to build and verify in P0–P6. Table names and fields below are logical contracts, not proof that the full dataset exists. The [linked-review v0.1 machine contract](../archive/superseded/P4/REVIEW_CODEBOOK_V0_1.md) is now implemented; other tables remain proposed. Freeze exact machine-readable schemas during execution. Definitions follow [review processing](../docs/topics/REVIEW_PROCESSING.md), [attributes](../docs/topics/SHARED_DIMENSIONS.md), [location grouping](../docs/topics/LOCATION_GROUPING.md) and [data](../docs/topics/DATA.md).

**December 21 execution instruction:** [owner authorization](DECISIONS.md) permits the bounded pilot to proceed on the stated small-scale nonprofit school-research basis. Record this separately from third-party permission and do not repeatedly ask the owner for an agreement/API key. [Contract engineering receipt](../references/P4/linked_review_contract_2026-12-21/README.md) documents resumed WP03; it does not mark the complete corpus or benchmark ready.

**Current stage, December 27:** [v0.2 actual tests](../references/P4/review_v0_2_test_2026-12-27/README.md) are complete: 36 passed mechanical checks and 34 model calls, with substantial initial span/attribution/mapping failures. A separate four-case source-ID scope retest passed; corrected end-to-end semantics remain unvalidated. Next targeted repair and bounded retest, not full-sixty expansion. [Latest decision](DECISIONS.md#d-2026-12-27-02--complete-bounded-v02-testing-and-preserve-negative-findings).

## 1. Source and artifact register

For each source record: source name/version and URL, access date, acquisition mechanism, applicable reuse basis, intended train/test/storage/redistribution uses, unresolved restrictions, local availability, content hash and retention policy. Record review/image permissions separately. Existing pilot access is not evidence of permission for future ML use. The [official Maps Platform terms](https://cloud.google.com/maps-platform/terms) and the [repo release audit](../references/P3/PLACE_PULSE_RELEASE_AUDIT_2026-11-30.md) are starting points; determine which agreement actually applies before acquisition. No new acquisition is authorized by a planning artifact alone.

Inventory completed T01–T12 and point to their exact reports. Keep original source/config/results unchanged. New schema versions live outside the historical snapshot. A repaired segmenter does not update previously saved embedding results until rerun and re-versioned.

## 2. Required logical tables

| Table | Minimum fields | Integrity rule |
|---|---|---|
| images | image_id, source_id/hash, coordinates, city, available date/capture metadata, dimensions, duplicate group, permission record | Coordinates validated; missing capture time stays missing; duplicate coordinates are not presumed distinct viewpoints |
| reviews | review_id, establishment/source IDs, raw text/hash, language, date, spatial anchor, duplicate group, permission record | Preserve original text; reviewer identity is not a prediction feature; no invented residence/demographics |
| passages | passage_id, review_id, start/end, original text/hash, context IDs, processing version | Original text slice must equal passage; normalization needs an offset map |
| location membership | location_version/id, observation type/ID, inclusion rule, weight, source setting, exclusion reason | Many-to-many membership traceable; geography and descriptive coherence only |
| comparison ledger | vote_id, image endpoints, dimension, outcome/tie, source, partition, exclusion reason | Valid endpoints/dimension/outcome; no hidden cross-split supervision |
| image targets | image_id, dimension, estimate, observed mask, counts, uncertainty, fitting version/partition | Unobserved is not neutral; original score provenance retained |
| location targets | location_id/version, dimension, estimate/mask, rated image IDs/weights, uncertainty/coverage | No review-derived weights; view selection explicitly recorded |
| linked statements | statement_id, review/passage IDs, source spans, subject, description, activity, atmosphere, personal emotion, qualifiers, relation type, descriptor tags, extraction version | Supported link and exact provenance; no all-to-all co-occurrence pairing |
| visual descriptors | image_id, descriptor_id/value/unit, validity, extractor/version, regions, visibility/source confidence | Undefined quantities remain invalid; count versus coverage distinguished |
| feature caches | observation IDs, block name, encoder/revision, preprocessing/instruction, shape, hash, validity | No target-dependent preprocessing; rebuild on upstream hash change |
| partitions | source/leakage component IDs, location IDs, geography, split, dataset version | Shared observations and near duplicates cannot straddle splits |

Derived arrays must include stable ID ordering and schema/dimension order. Check joins in both directions: no unlabeled target accidentally attached to a different row, no silently dropped modality. Keep coverage tables before and after every exclusion.

## 3. Location procedure and the circular-dependency issue

1. Use geographic sampling and coarse fixed neighborhoods to create the feasibility frame without needing a completed attribute pipeline.
2. Reserve broad geographic envelopes with a buffer, and prohibit later growth across them.
3. Apply the frozen fixed-square baseline. Descriptive-feature/adaptive refinements are optional later versioned experiments; do not require them before the approved P4 baseline.
4. Record maximum extent, barriers, modality coverage minima, stopping rules, duplicates and legitimate heterogeneity. Values are selected from development feasibility, not an assumed 500 m optimum.
5. Build a graph joining locations that reuse a source or have other predefined leakage relationships. Use connected components as a minimum split unit. Recheck after every grouping change.
6. At P6 freeze actual cohort membership and splits under the already fixed pilot configuration. A different grouping method needs a new version; sensitivity remains explicit rather than an invisible benchmark change.

Minimum image/review counts, buffer distance and maximum extent must be chosen and reported in the P2 protocol. The [December 21 scoped batch](P2_locations/PILOT_SCOPE_AND_CITY_SELECTION.md) of 20 candidates is a yield diagnostic only; its 250/500 m versions and review caps are not claims of adequate training size. Report distributions of independent coordinates, establishments, reviews, area/diameter and target observations, not a single average. Do not enlarge every sparse location until it passes if this combines unrelated settings.

## 4. Codebook v1 specification to implement

A codebook release must contain scope, operational field definitions, allowed relation types, exclusions, source-grounding requirements, examples and counterexamples, ambiguity/abstention rules, serialization rules and a changelog. The machine schema and prompt must identify the codebook version.

| Field | Definition / permissible state |
|---|---|
| Scope | Relevant place/environment experience, unrelated service/private event, mixed, or unresolved |
| Subject/target | Entity, activity, scene or location being described; explicit versus resolved referent marked |
| Environmental description | What the reviewer claims about surroundings; not an established physical measurement |
| Activity/use | What is done or what use is assessed; distinguish occurrence from possibility/recommendation |
| Atmosphere | Characterization of the setting, such as lively or peaceful |
| Personal emotion | A feeling reported for a stated experiencer; unknown is permissible |
| Qualifiers | Time, weather, crowding, activity, negation, comparison, hypothetical language and attribution |
| Relation | Explicit stated explanation, direct descriptive association, unresolved link, or no link; co-occurrence alone is insufficient |
| Descriptor membership | Approved environmental group/dimension, optional/unmapped where unsupported |
| Evidence | Exact spans and original context supporting each populated claim and relation |

Do not force all fields to be populated. Preserve reported uncertainty and multiple or conflicting propositions. Do not turn low crowding into calmness, bags into cleanliness, safety into traffic separation, a lively scene into personal happiness, or logistical stress into place atmosphere. Explicit reviewer explanations remain reported associations, not causal evidence.

**Scope handling:** retain full-review gate v0.4 as an existing pilot starting point, with known false positives. A KEEP review can contain irrelevant passages. The gate anchor is diagnostic, not the sole allowed evidence. Route unresolved statements to abstention, preserve original text for the separate original-input route and report how much was excluded. Apply equivalent scope policy to both branches so an ablation does not merely compare different corpora.

**Inference:** the initial linked branch should prioritize source-supported statements. Any optional inferred-emotion field is separately tagged and disabled in the first encoding. Do not infer demographics or local residency. Do not use PP scores or downstream prediction correctness in the extractor prompt.

## 5. Prompt and extraction pipeline

1. Input full review/context plus clearly delimited target passage where used; treat review content as data, never instructions.
2. Ask for schema-constrained linked records using the codebook; return an empty statement list or abstention when appropriate.
3. Validate parse/schema, ID references, exact source spans, allowed values, field lengths, null handling and relation endpoints.
4. Quarantine invalid outputs with a bounded retry policy; record original attempts and reasons. Mechanical validity cannot establish semantic correctness.
5. Serialize valid records deterministically while retaining target, description and related experience/qualifiers together. Avoid repeated missing-field prose becoming a spurious feature.
6. Cache raw response, parsed records and validation separately. Never overwrite a response after a prompt/model change.

Start with an already investigated model under a recorded configuration. Existing findings do not select an independently validated winner; do not run a fresh broad model search. Use real existing review examples for smoke/regression checks. Synthetic minimal edits may test invariants and must be labeled diagnostic transformations, never new independent natural reviews or semantic gold.

## 6. No-new-annotation quality assessment

| Check | Evidence it supplies | What it cannot supply |
|---|---|---|
| Exact spans, schema and IDs | Traceability and engineering correctness | Correct emotion attribution |
| Negation/qualifier retention checks | Whether specified text transformations survive processing | General semantic precision |
| Context-window and serialization perturbations | Stability or sensitivity | Proof that the stable interpretation is right |
| Existing disputed cases and prior adjudications | Regression against already recorded decisions | A new independent test benchmark |
| Different model/prompt comparisons, if narrowly justified | Disagreement diagnosis | Ground truth by majority vote |
| Original-only versus added linked-input PP performance | Downstream predictive usefulness | Accuracy of every extracted statement |

Require 100% mechanical validity for records admitted to the cache; this is an admission rule, not a requirement that every review yield a record. Report invalid/abstained/retained fractions and missingness by source/location. Semantic accuracy remains unmeasured without an appropriate independent reference. Do not install an automatic judge as gold or optimize the codebook against final-test PP scores.

The no-new-annotation constraint also supersedes earlier proposed human-supervised extractor fine-tuning. Such adaptation is not in the active execution path. Existing annotated data may be reused only with a compatible meaning, provenance and permitted use.

## 7. Text encoding and aggregation contract

Encode original relevant language and linked statements separately. Qwen3-Embedding is the provisional existing main candidate, MPNet the previous robustness check; neither existing representativeness result establishes emotional fidelity. Pin encoder revisions and instructions, tokenizer length handling, normalization and truncation/chunking policy. Report token overflow and discarded content; do not silently truncate.

Use a simple review-balanced aggregation initially: passage/statement representations first summarize a review, then reviews summarize the location. Keep modality/descriptor availability and source coverage alongside the representative. Avoid giving verbose reviews extra independent votes. Begin with uniform contribution rather than unvalidated LLM-confidence or topic-similarity weights. Save unpooled features so richer disagreement/variation summaries can be compared later.

The model-input result is two text feature blocks, not compulsory six-score vectors. For candidate 2, retain descriptor tags/conditions explicitly outside pooled embeddings. Emotional language outside the initial six remains available in source and feature caches for future extension.

## 8. Visual descriptor and CLIP contract

For each approved descriptor: entity reference, region/instance input, exact formula, units/range, minimum observations, normalization, missingness, perspective/depth caveats, extractor and text-readable counterpart. Retain the existing inventory; select meaningful entity-operation combinations instead of a Cartesian explosion.

Use a small first bank with concrete rationale, such as visible vegetation coverage, building/sky enclosure proxies and amenity/people presence where extractors support them. This is a proposed shortlist, not frozen definitions or a replacement of the agreed inventory. Instance counts require instances; merged vegetation masks cannot count trees. Lighting remains outside the core catalogue. Appearance needs pixels; depth is optional relative structure, not metric truth.

Check geometry with known fixtures, resize transformations and normalized-coordinate invariants where appropriate. Check real-image extraction stability under relevant perturbations without labeling those checks detector accuracy. Keep raw measurements plus validity so zeros cannot mean both absent and unknown.

For CLIP: choose and pin checkpoint, image preprocessing/resolution, embedding layer, normalization, cache precision and pooling. Keep frozen features for the first model; compare preprocessing/encoder adaptation later only for a documented failure. Original raw features must remain accessible before task projection. Do not directly compare Qwen text and CLIP image cosine as though they shared a trained embedding space.
