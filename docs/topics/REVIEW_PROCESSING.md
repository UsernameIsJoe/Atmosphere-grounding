# Review processing definition — goals, method and validation basis

## December29 — current ABC eligibility refinement

[Owner-ABC v1](REVIEW_ABC_CODEBOOK_V1.md) supersedes older assistant eligibility rules in this page while retaining the method and original-plus-linked objective. A useful content/experience, B full-review support, C neither; only3 model labels. General staff experience can be A without being retyped as atmosphere; experience of an event is not automatically irrelevant. Another-place information can be B supporting the source-place comparison. Full context, multiple source units, qualifiers, source spans and optional descriptors remain. The ABC adapter does not replace claim/referent/link extraction or establish target truth. [Implementation receipt](../../evidence/placepulse/review_abc_refinement_2026-12-29/README.md).

Updated December 21, 2026 (America/New_York).

[Primary execution plan](<../../12-19 execution plan/README.md>) · [Current decisions](<../../12-19 execution plan/DECISIONS.md>) · [Execution register](<../../12-19 execution plan/EXECUTION_REGISTER.md>) · [Model architecture](MODEL_ARCHITECTURE.md) · [Shared attributes/evidence](SHARED_DIMENSIONS.md)

**Current stage, December 27: [codebook v0.2 has actual diagnostic test results](../../evidence/placepulse/review_v0_2_test_2026-12-27/README.md).** Mechanical checks pass; the initial live outputs expose scope and semantic failures, with a separate four-case scope-ID retest. This is not full-batch or semantic validation. The user asked to proceed after the processing direction was summarized. This page remains the methodological rationale and recommendations, not an empirically validated pipeline. The assistant-created [v0.1 codebook](REVIEW_CODEBOOK_V0_1.md), schema and prepared requests are provisional engineering artifacts; they do not settle the definition below. No Runpod, model, embedding or research test is started by this document.

## Latest working structural diagnostic, December28

[Statement-first v0.3.2 contract](REVIEW_STATEMENT_FIRST_V0_3.md) and [actual results](../../evidence/placepulse/review_statement_first_2026-12-28/README.md) refine the logical sequence below: preserve source, partition coherent context statements before relevance, extract multiple atomic observations/subjects within each, then route setting/context/unresolved material and preserve supported links. Mapping is a separate later stage, not a noun-list gate. Staff appraisal must not erase neighboring meeting use or become setting atmosphere. One parent statement can contain different places and multiple propositions. The review-processing goal remains original plus linked information; an original-only comparator does not resolve failures in that component. Targeted development fixes do not establish full-batch readiness.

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

For concrete scope boundaries and two complete review walkthroughs, see [the operational recommendations](#9-operational-boundary-recommendations-from-twelve-authentic-reviews) below.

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

The draft's extraction-dependent original-text selection, blanket unresolved-referent hold and coarse entity-only routing need review against this definition before codebook revision. No code, schema, prompt or diagnostic test is changed by this document. The method is now carried into the document-stage [codebook v0.2](REVIEW_CODEBOOK_V0_2.md); implementation and tests remain subsequent work.

## 9. Operational boundary recommendations from twelve authentic reviews

Definition work continued December 21, 2026. These are **assistant-authored interpretations for method discussion**, not extracted model results, human annotations, expected test labels or training targets. The twelve cases were chosen purposively from the sixty already inspected records to expose scope and representation choices; no population retention rate or semantic accuracy follows.

Source record prefixes below resolve uniquely in the [published inspection inventory](../../evidence/placepulse/review_source_feasibility_2026-12-21/review_inspection_inventory.csv). Original text stays in the local source copy; descriptions below are paraphrases.

### Recommended meaning of useful review content

A review can be useful when it reports a description, use, appraisal or experience **about a resolvable setting relevant to the constructed location**. It does not have to name a physical object, explain a feeling, contain an emotion word, or describe something visible in a sampled image.

A targeted place appraisal can be retained without inventing its explanation. An unresolvable remark or an event/service account with no place-related observation is different. This recommendation broadens the literal generic-praise restriction in gate v0.4 for standalone place appraisals; it does not overturn prior adjudications about employee praise, private-event logistics or unrelated recommendations. Target and context, rather than positivity or text length, determine the distinction. The gate policy needs this definition settled before it is rewritten.

| Authentic record | Material reported, paraphrased | Proposed treatment and boundary |
|---|---|---|
| Clark `01e2b485b130` | Peaceful atmosphere, good feeling about the place | Retain a standalone atmosphere/appraisal statement. No physical cause or personally felt calmness is established. |
| Clark `19774a2296ea` | Broadly favorable appraisal of the park and surroundings | Retain original targeted appraisal; keep targets distinct where supported. Do not translate broad praise into beautiful/safe/inviting scores or fabricate an environmental explanation. |
| Clark `0484eadbf6d6` | Recommended for visiting with children | Retain activity/use suitability. Do not invent equipment, accessibility, safety or proof that a visit occurred. |
| Clark `00b548ef93fc` | Childhood connection and returning with children | Retain explicitly reported relationship/use history. It can add experiential context without an image counterpart; infer no present residency, demographics or cultural category. |
| Clark `06d4da8d45c8` | Dogs and an early-evening condition | Retain the activity/context and time. An animal-related experience remains useful even when the core visual catalogue lacks an animal descriptor. |
| Clark `0aaf12445b5d` | Occasional performances at the park | Retain reported use and frequency. Do not reject a place-use observation simply because it involves an event. |
| Clark `11f0ae38da36` | Enjoyment of an event and its participants | Proposed hold from location features if no setting-related claim can be resolved. Event enjoyment alone does not establish the venue's atmosphere. |
| Clark `07af98ac492a` | Heat, relaxation wording and an unclear reference to creatures | Keep source for review; hold uncertain attribution. Do not turn an unresolved reference or the word relaxation into a calm-place observation. |
| Clark `147b61d13fab` | Relaxation suitability contrasted with uncertain recycling-bin availability | Retain both parts and the concession/uncertainty. Do not convert possible absence into a confirmed zero or manufacture a causal link. |
| Woodland `74af464955cb` | Child suitability contrasted with neighborhood gathering use | Retain the reviewer's use appraisal and contrast. Do not automatically infer danger or identify the people involved. |
| Woodland `b84fb24533c9` | Play/noise, court use, community activity and cooling inside a building | Retain the meaningful full context; separate targets and supported relations. Indoor comfort is not a measured outdoor attribute; court location is not proved by the word court. |
| Woodland `c7c82359f1b6` | Nighttime use compared with crowding at named Clark Park | Preserve both referents, time and comparison. Another listing is not automatically outside the constructed location; determine geographic membership later without transferring its claim to the source park. |

These recommendations allow useful standalone appraisals, non-emotional observations, first-person experience and unpictured context. They do not make every remark useful or give every retained record equal semantic credibility. No new confidence/importance weight is proposed.

### Source anchor, discussed setting and constructed location are separate

The source listing identifies where a review was collected. A discussed referent identifies what a particular statement is about. Constructed-location membership determines which resolved observations belong to our model's unit.

A named alternative park can be a different referent while still belonging to the same future constructed location. Conversely, a nearby interior or out-of-area recommendation can concern a different setting. Preserve identity and context first. Do not use the source/other-place distinction as a final geographical inclusion rule, and do not treat a named comparison as an additional independent review.

For future descriptor routing, attach a proposition to the descriptive dimension of the **correct resolved referent with eligible location membership**, not automatically to the source POI. The provisional implementation's source-anchor-only routing cannot settle this later location-level decision.

## 10. Two complete review walkthroughs

The following walkthroughs define what each route must retain; they are not JSON examples, codebook fields or executed embeddings.

### Relaxation and uncertain recycling facilities

Authentic Clark record `147b61d13fab` is a short review contrasting suitability for relaxation with uncertainty about how many recycling bins are available.

| Processing role | Required result |
|---|---|
| Relevant original language | Keep the complete unchanged review, including its contrast and uncertainty. Do not retain only the positive appraisal or only an amenity keyword. |
| Linked information | Preserve relaxation suitability and the uncertain facility description as separate propositions in the same context. The text does not establish a personal emotional state or that recycling provision causes relaxation. |
| Evidence/attribute bridge | Facility availability is discussed, with uncertain quantity/possible absence. This is qualitative evidence about amenities, not a verified image count. The relaxation appraisal remains useful even without its own visual descriptor. |
| Failure behavior | If the linked extraction cannot resolve the uncertainty faithfully, mark that structured content unavailable. Keep independently retained original text. Do not substitute neutral emotion, zero bins or a generated explanation. |
| Future numerical input | Original-text embedding; optional valid linked-statement embedding; descriptor membership plus retained condition/uncertainty where usable. Encoder and numerical sizes are not selected here. |

### Community use, noise and indoor heat relief

Authentic Woodland record `b84fb24533c9` combines several experiences in a short review.

| Processing role | Required result |
|---|---|
| Relevant original language | Retain the full meaningful account so play, noise, court use, community activity and the building reference remain interpretable together. |
| Linked information | Separate the reported play/noise association, use of facilities and indoor cooling/heat-relief account. Preserve the reviewer's stated explanation where present; do not connect every appraisal to every facility. |
| Evidence/attribute bridge | People/activity and facility propositions can retain descriptive membership. The indoor cooling account remains contextual text; it is not evidence of cooling visible in a street image. |
| Referent/visibility handling | Keep the building reference explicit. Do not assume every court/activity is outdoors. Whether this interior belongs to the constructed location's intended context remains a membership decision, not an emotion agreement check. |
| Future numerical input | The two text routes preserve the broader experience and its supported structure. Visually unmapped information is not discarded merely to fit the attribute catalogue. |

## 11. Definition review outcome and handoff

The desk review identifies four methodological recommendations to resolve before codebook work:

1. Retain targeted place appraisals without demanding a physical explanation. This changes how the historical generic-praise gate would be applied and must remain explicit.
2. Preserve the original-text route independently of relationship extraction. Retain standalone descriptive, experiential and emotional content without completing an unsupported chain.
3. Keep source identity, statement referent and constructed-location membership separate. Descriptor routing ultimately follows the appropriate eligible referent, not source identity alone.
4. Preserve stated conditions, contrasts and uncertainty at the proposition level. A descriptive bridge is membership plus meaning, not an object-presence list.

The definition is checked here for compatibility with real review content, the agreed location unit, the attribute catalogue and prior attribution failures. This is **methodological desk review, not empirical semantic validation**. No model, parser evaluation, new expected-label dataset, embedding or training run was performed. Records were not admitted/excluded from a production corpus.

When these boundaries are settled, the next codebook should translate them into operational decisions, examples and abstention rules. Only after that comes test design and execution. The old schema/prompt and prepared requests remain provisional; this work does not silently adopt or run them.
