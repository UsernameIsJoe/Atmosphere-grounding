# Review processing definition — goals, method and validation basis

Updated December 21, 2026 (America/New_York).

[Primary execution plan](<../../12-19 execution plan/README.md>) · [Current decisions](<../../12-19 execution plan/DECISIONS.md>) · [Execution register](<../../12-19 execution plan/EXECUTION_REGISTER.md>) · [Model architecture](MODEL_ARCHITECTURE.md) · [Shared attributes/evidence](SHARED_DIMENSIONS.md)

**Current stage: review the processing definition first, then develop the codebook, then design and execute tests.** This page is the proposed method for discussion, not an adopted extraction specification or a validated pipeline. The assistant-created [v0.1 codebook](REVIEW_CODEBOOK_V0_1.md), schema and prepared requests are provisional engineering artifacts; they do not settle the definition below. No Runpod, model, embedding or research test is started by this document.

## 1. Goal

Preserve what people report about a setting, how they use or experience it, and how descriptions relate to appraisals or feelings, so the location predictor can combine this information with visual attributes and CLIP.

The processing is not intended to turn each review into an emotion vector, validate the review as objective truth, or make the review agree with Place Pulse. Reviews remain inputs during training and final inference. The existing PP human reference and its predictor output dimensions are separate from the review-content types discussed here.

There are three distinct intended contributions:

| Contribution | Information to retain | Why it might help |
|---|---|---|
| Descriptive bridge | Environmental propositions, their subject, condition and shared-descriptor membership | Relate text evidence to image attributes without pretending their numbers are equal |
| Lived experience and context | Activities, sensory experience, access/use, time, comparisons and explicitly reported perspective | Add information not necessarily present in a sampled street image |
| Connected appraisal | What a perceived atmosphere or personal feeling refers to, including a reviewer-stated explanation where present | Preserve relationships that disappear in a single sentiment/emotion score |

These are hypotheses about useful inputs. A clear representation can still fail to improve the predictor.

## 2. What a review can contribute

These are **information types, not a closed set of emotion categories**. A review need not contain all of them, or any emotional expression.

| Information | Preserve | Do not manufacture |
|---|---|---|
| Environmental description | What is said about entities, amounts, condition, arrangement or overall setting | Verified physical measurements from an opinion |
| Activity/use | Actual use, possible use and recommendations, distinguished where stated | An activity merely because a facility exists |
| Sensory experience | Reported noise, shade, heat, smell or comfort | A visual counterpart where the image cannot support one |
| Atmosphere/appraisal | How the setting is described, in the original vocabulary | A compulsory mapping into six emotion labels |
| Personal feeling | Stated experiencer, feeling and target/context where available | A feeling inferred from a lively scene or sparse crowds |
| Conditions/perspective | Negation, time, crowding, weather, uncertainty, comparisons, reported history | Demographics, residence, culture or exact dates inferred from language |
| Relationship | A description and its associated experience/appraisal; an explicitly stated explanation | Causation or all-to-all links from co-occurring words |

Retain ordinary descriptions and experiences even without emotion words. Retain emotional language even without a supported environmental explanation. Do not force every observation into a complete evidence–emotion chain.

## 3. Recommended processing sequence

The following are logical steps, not a commitment to one LLM call per step.

### A. Preserve and inventory the source

Keep the unchanged original text, source identity, review membership, language, date as actually supplied, and a content hash. Deduplicate conservatively while retaining the source joins. Different opinions remain different records; duplicated copies are not additional independent experiences.

Use only necessary technical normalization with traceable offsets. Do not feed stop-word-stripped or lemmatized bag-of-words text into the contextual encoder as a replacement for the source. Negation, pronouns, punctuation, comparisons and temporal wording can carry the meaning we need. A relative date remains relative/unknown unless its reference time is reliably recorded.

### B. Decide scope and discussed setting

Read the full review to decide what it describes. A place's listing coordinate provides candidate association, not proof that every statement concerns the source place or the final constructed location.

Distinguish environmental/use experience from an unrelated private transaction, isolated service event, or another setting. A temporary market or one-time visit can still reveal a meaningful condition. An interior or service discussion needs a relevance decision; it is not automatically a street-scene attribute and not automatically worthless context.

Retain separately: source anchor, discussed referent, eligible passages and unresolved scope/setting. An uncertain reference is not proof of a mismatch. Neither agreement with PP emotions nor resemblance to an available image may decide eligibility.

Existing full-review gate v0.4 is a baseline with documented failures, not the final scope definition for this direction. Its broad establishment-service policy must be reconciled with the location/environment goal before reuse as a final gate.

### C. Keep context-preserving original passages

Keep short relevant reviews intact. For mixed or long reviews, retain coherent original passages with enough surrounding context to resolve pronouns, negation, contrast and comparisons. Do not split mechanically at every clause or strip a description away from its qualifying experience.

**The original-text route must not depend on successful linked-statement extraction.** Store scope-selected original passages independently. If relation extraction misses a claim or fails structurally, the original text remains available wherever scope was already established. Scope selection can itself be wrong; independence here prevents a second information bottleneck, not all preprocessing error.

This corrects the provisional serializer, which derived both routes only from accepted extracted statements. That design could remove exactly the information the original route is meant to preserve.

### D. Extract supported statements and relationships

An LLM may organize the scope-selected language while seeing the full review for interpretation. Populated claims and relationships must point back to original wording; context is not permission to attach evidence outside the stated passage without recording the actual supporting span.

Preserve the described subject, environmental proposition, activity/experience, atmosphere or personal feeling, qualifiers and supported links. Distinguish a reviewer-stated explanation from a looser descriptive association. Allow standalone descriptions and standalone appraisals. Ambiguous links remain unresolved rather than being completed by the model.

A failed or incomplete linked branch produces missing structured information. It does not erase independently retained original text or create a neutral-emotion observation. Do not discard an otherwise relevant passage merely because one subsidiary referent is unresolved; separate clear content from uncertain attribution where possible.

### E. Retain the bridge as explicit metadata

The evidence vector represents **which approved descriptive dimensions are discussed**, together with the source proposition, its stated condition and its supported experiential/appraisal links.

Entity tags alone are too coarse to define the full bridge. For example, the vegetation entity is the same for aligned trees and scattered trees, but their arrangement propositions differ. Preserve the entity plus the discussed property/amount/relationship/structure where supported; exact descriptor IDs and formulas belong to the later codebook/attribute specification. Do not generate a Cartesian list of every entity-operation combination.

Unmentioned is unknown. Mentioned absence is evidence about a dimension, not an absent mention. Qualitative text does not become a measured image count, coverage or clustering statistic. Sensory, experiential and emotional content without a visual descriptor remains in the broader text route.

### F. Encode original and linked language separately

After the processing definition and codebook are settled, a pinned text encoder can produce:

| Model-bound material | Construction | Intended role |
|---|---|---|
| Original-text embeddings | Encode independently retained relevant original passages | Preserve context and information omitted by the structured extraction |
| Linked-statement embeddings | Encode supported description–experience/appraisal records with conditions and referents retained | Make selected relationships explicit |
| Descriptor membership and stated conditions | Keep explicit alongside text features where attribute-conditioned routing needs them | Provide the descriptive bridge; not a separate emotion target |

Raw text/JSON is not directly an MLP numerical input. No third compulsory emotion embedding, six-score review vector, confidence weight or emotion-intensity target is required. The exact serialization, encoder, dimensions and pooling remain later decisions. Review-balanced pooling is already the proposed starting point; this definition does not redesign location aggregation.

## 4. Authentic cases that constrain the method

The [bounded source/setting inspection](../../evidence/placepulse/review_source_feasibility_2026-12-21/README.md) supplies these diagnostic examples. They are source-based illustrations, not a new semantic benchmark.

| Observed case, paraphrased | Processing implication |
|---|---|
| Clark Park: maintenance, seating and a peaceful atmosphere | Retain both description and appraisal; co-occurrence does not prove seating causes peacefulness |
| Clark Park: a weekend market | Keep activity and time together; a street image without stalls does not disprove the experience |
| Woodland: community activity and relief from heat inside a building | Preserve the indoor referent and experience; do not represent indoor cooling as a visible street attribute |
| Woodland: nighttime use compared with Clark Park crowding | Preserve both targets and the comparison; do not transfer the other park's condition to the source |
| Woodland: an auto-repair address within a playground listing | Flag the referent/scope problem rather than force a playground description |

The [earlier authentic review-68 illustration](../../archive/pre_milestone_2026-11-30/research_audit/embedding_representativeness_2026-11-24/selected_reviews.jsonl) likewise connects facilities, children playing and a lively appraisal. It supports discussing the representation; its interpretation is not new ground truth.

## 5. Validation basis: what is supported now

Existing work supports pursuing this direction while limiting the claims.

| Evidence already available | Consequence for this definition |
|---|---|
| T01–T02: generic emotion inference and aspect-selected text lost/recovered information unevenly | Keep original language; an extraction bottleneck must earn its place |
| T04–T05: context/capacity and valid quotes did not eliminate attribution errors | Require explicit subject/relationship boundaries; exact quotes alone cannot validate meaning |
| T06: a KEEP decision could have an inappropriate anchor; private-event false positives persisted | Separate scope from anchor/relationship selection; do not validate a whole pipeline with one quoted phrase |
| T07–T09: repeatability/probability behavior did not establish calibration | No automatic LLM-confidence/importance weighting |
| T10: segment similarity reflected length/position as well as topic | No automatic interpretation of representativeness as emotional importance |
| T13–T14: geographic proximity did not guarantee shared setting | Keep setting correspondence distinct from textual plausibility and visual agreement |

These findings are indexed in [completed experiments](../experiments/README.md). Reusing their lessons does not require rerunning their broad model comparisons.

### Research basis

External primary research also supports the questions, not this exact pipeline's effectiveness:

- [Campagnano et al., SRL4E, 2022](https://aclanthology.org/2022.acl-long.314.pdf): structures distinguish experiencers, targets and causes, including multiple emotional events. Its annotated benchmarks do not validate our unannotated review extraction.
- [Oberländer et al., 2020](https://aclanthology.org/2020.peoples-1.12.pdf): controlled masking across five datasets studies which semantic roles carry information; benefits depend on data/domain and experiencers can be confounders. This motivates target/experience preservation without adding reviewer identity as a feature.
- [Singh et al., 2024](https://aclanthology.org/2024.naacl-short.51.pdf): emotion-prediction behavior can differ from reliance on annotated emotion triggers. Good output scores do not establish that the intended supporting relationships are used.
- [Hessel and Lee, 2020](https://aclanthology.org/2020.emnlp-main.62.pdf): multimodal gains need not arise from cross-modal interaction. Image/text baselines and relationship-specific controls are necessary before claiming an evidence–attribute bridge.

**Assessment:** the method is well motivated and worth defining. Its extraction correctness, embedding fidelity, predictive increment and bridge behavior remain empirical questions.

## 6. What later validation must establish

This is a statement of required evidence; test cases, thresholds, model choices and execution come after the codebook.

| Question | Suitable evidence later | Limit |
|---|---|---|
| Is every retained statement traceable? | Exact spans, identity/offset checks, explicit source support | Mechanical validity cannot establish correct attribution |
| Are meaning and conditions preserved? | Existing disputed examples; controlled negation/target/time perturbations with explicit expected behavior | Diagnostics and model agreement are not population semantic accuracy |
| Does structuring preserve the fallback? | Coverage/missingness accounting; confirm failed extraction does not remove independently scoped original text | A successful fallback is engineering evidence, not prediction gain |
| Does linked information help? | Original text versus original+linked inputs on the same review IDs/locations, encoder and controlled capacity/budget | Changing the admitted corpus would confound the comparison |
| Do relationships matter? | Disturb links while retaining content/coverage as far as possible; compare against structured content without the links | Artificial control artifacts must not become the explanation |
| Does the visual bridge contribute? | Visual-only, text-only and combined models; descriptor/routing controls | Better PP scores alone do not prove grounded cross-modal reasoning |
| Is it stable and proportionate? | Source resampling, missing-modality/qualifier diagnostics, coverage and cost accounting | Stability can preserve the same systematic error |

With no new human annotation campaign, we cannot honestly report independent semantic precision/recall for this extractor unless a compatible existing reference is found. Existing adjudications remain regression evidence; an LLM judge is not gold. Held-out PP evaluates the predictor's sampled-view task, not the truth of every review or whether all lived experiences are captured.

## 7. Recommendations to settle before writing the next codebook

| Choice | Recommended starting position | Why it remains a definition decision |
|---|---|---|
| Scope of useful content | Broad environmental/use/experience content, not only visually verifiable or emotional statements | Prevents shrinking the review contribution to image captions or emotion scores |
| Original-text protection | Scope-selected original text survives missing/failed relationship extraction | Preserves the complementary purpose of the original branch |
| Emotional language | Preserve source vocabulary and stated relations; no obligatory closed emotion mapping | Review representation and output-category expansion are separate questions |
| Relation strength | Source-supported association/explanation, with explicit ambiguity and standalone claims allowed | Avoids manufacturing causation or filling every slot |
| Unresolved referents | Withhold uncertain source-specific routing; keep clear relevant content and context where possible | Avoids both false assignment and blanket loss of useful reviews |
| Descriptor bridge | Dimension membership plus stated property/condition, not just entity-name presence | Matches the agreed attribute structure without inventing image statistics |

These are proposed positions for discussion. They are not silently adopted because a schema already exists. Establish what should be retained/excluded and what each relationship means first; then translate that definition into the codebook; then specify and execute the tests. No implementation or model run is authorized merely by this draft's publication.

## 8. Implementation status and next step

The existing [v0.1 implementation receipt](../../evidence/placepulse/linked_review_contract_2026-12-21/README.md) records twenty mechanical checks and sixty prepared requests. Those engineering facts remain true, but neither constitutes acceptance of the processing definition or independent scientific validation.

The draft's extraction-dependent original-text selection, blanket unresolved-referent hold and coarse entity-only routing need review against this definition before codebook revision. No code, schema, prompt or diagnostic test is changed by this document. Current next step is discussion of this processing definition.