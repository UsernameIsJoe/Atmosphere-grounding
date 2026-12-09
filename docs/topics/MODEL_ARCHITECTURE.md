# Model architecture and training discussion

Updated December 8, 2026 · [Method](METHOD.md) · [Shared dimensions](SHARED_DIMENSIONS.md)

**Current proposal: C with visual attributes, complementary CLIP vectors and optional review vectors entering the shared MLP, candidate image/location output mappings, and image/location objectives supervised only by Place Pulse-derived emotion vectors.** Not implemented or empirically validated.

**Current combined proposal:** keep explicit attributes and add CLIP visual representations to C. Join their representative location vectors with linked review evidence/emotion inputs during location training. The shared MLP learns against Place Pulse targets only. Attributes make the descriptive connection to text inspectable; CLIP preserves additional visual information beyond the defined attribute catalogue. This is a proposed model, not an executed result.

For a first implementation, propose separate normalization/projection of attribute and CLIP vectors followed by concatenation into the MLP input. This is an implementation candidate, not a selected final fusion mechanism. Starting with a frozen CLIP encoder limits trainable parameters; later fine-tuning is a separate comparison. Fixed CLIP vectors do not update the encoder during MLP training.

This revision supersedes the earlier diagrams that directly trained an output against review-derived emotion vectors. Calling such a loss auxiliary or reducing its weight does not meet the project's ground-truth requirement.

## Scope and latest discussion

Read [review validation and expansion beyond human-annotated emotions](REVIEW_VALIDATION_AND_EMOTION_EXPANSION.md) before interpreting this page as the whole research program. This page specifies the initial six-dimensional C candidate. The larger ambition is to use a human-annotated foundation to learn and independently validate additional review-supported emotions. Extractor validation, separate-model comparisons and an expansion protocol remain proposals. The Place Pulse-only target rule below governs the existing candidate; it does not establish that future validated extensions are impossible.

## 1. Governing assumptions

- Assume a firm conversion from human Place Pulse comparisons into image emotion vectors. Comparison processing is not reopened here.
- Place Pulse human-derived emotion vectors are the only ground-truth source for the emotion task. They remain estimates with uncertainty and are image-conditioned.
- Review-derived emotion vectors are observations used as supporting inputs, not emotion labels or validation truth.
- Reviews and images are associated by membership in a constructed local location, not by individual segment–image pairing. Local boundaries remain unselected; Place Pulse city IDs are not these locations.
- Location representatives aggregate descriptive image attributes before prediction. Do not construct them by averaging predicted image emotions.
- Final intended inference uses representative location attributes plus a representative location CLIP vector to predict a location emotion vector, without requiring reviews. Individual-image training is supporting, not the final inference unit.
- CLIP is included as complementary visual input in the combined proposal below, including inference. Attribute-only models remain ablations. Encoder version, pooling, fusion and frozen-versus-trained status require specification and comparison.

## 2. Existing vectors and their use

| Established name | Source and meaning | Role in revised C |
|---|---|---|
| Image attribute vector | Measured descriptors of one image | Input to individual-image training |
| Image CLIP vector | CLIP encoding of one image | Complementary individual-image visual input |
| Representative location CLIP vector | Aggregated CLIP image vectors from the defined location | Complementary location visual input in training and inference |
| Representative location attribute vector | Aggregated image attribute vectors within one defined location | Visual input to location training |
| Representative location evidence vectors | Eligible review-segment evidence aggregated within a location, retaining stated conditions and associations | Supporting location input |
| Associated representative review-derived emotion vectors | Reported emotion observations associated with the evidence dimensions, retaining missingness and disagreement | Supporting location input, never the target |
| Place Pulse image emotion vector | Existing vector derived from human judgments of an identified image | Individual-image target |
| Representative location Place Pulse emotion vector | Explicit aggregation of Place Pulse image emotion vectors from the rated views representing that location | Location target, with coverage/uncertainty qualifications |

The image attributes follow the entity/region proposal: identify visible entities, then derive properties/amounts, relationships and overall structure. Candidate descriptors include coverage, size variation, distribution, clustering, alignment, pedestrian–vehicle separation, openness/enclosure and optional relative depth. Appearance measurements require image-region information. Undefined measurements remain missing.

Evidence vectors identify descriptive dimensions discussed in text; they are not numeric image measurements. Preserve stated conditions and their linked emotion observations when constructing the representative inputs. Separate evidence and emotion means would lose those links. Do not silently replace this information with two undifferentiated vectors.

A proposed numerical encoding is one record per supported descriptive dimension and stated condition, containing its associated six emotion entries and support/missingness information. Pooling across reviewers, condition encoding and disagreement handling need auditing. This is an input encoding proposal, not a new ground-truth source or a finalized aggregation.

## 3. Reference model — image and location training without reviews

For the matched combined-visual baseline, retain CLIP in both training levels below and omit review inputs. Attribute-only and CLIP-only versions are separate ablations. Train a shared MLP on both:
1. Individual image attribute vectors, predicting their Place Pulse image emotion vectors.
2. Representative location attribute vectors, predicting representative location Place Pulse emotion vectors.

This is the necessary comparison for revised C: it tests whether reviews add value beyond merely introducing location training. Also retain an image-only Place Pulse baseline.

The shared MLP requires compatible attribute and CLIP slots, units, normalization and validity handling at both levels. Location-only counts/variances cannot be appended without explicitly handling the image input schema.

## 4. Revised C — review vectors enter the shared MLP

The previous late-input design fed reviews only to the location output layers. Replace it with a shared MLP that receives visual attributes and optional review inputs together, with image-level and location-level emotion output mappings as candidates. Compare a shared output layer against separate image/location output layers; the distinction is spatial level, never review-derived versus human-derived ground truth. This is a testable proposal, not an established improvement.

### Location-level training

```mermaid
flowchart TD
 X["Representative location attribute vector"] --> J["Join visual and review inputs with masks"]
 C["Representative location CLIP vector"] --> J
 E["Representative location evidence vectors with stated conditions"] --> R["Arrange linked evidence and emotion values in fixed input slots"]
 T["Associated representative review-derived emotion vectors"] --> R
 R --> J
 J --> M["Shared MLP and location emotion output layers"]
 M --> P["Predicted location emotion vector"]
 P --> L["Compare with representative location Place Pulse emotion vector"]
 Y["Representative location Place Pulse emotion vector"] --> L
 L -. update MLP and output layer .-> M
```

### Individual-image training

```mermaid
flowchart TD
 X["Individual image attribute vector"] --> J["Same input layout"]
 C["CLIP vector of this image"] --> J
 R["Review slots unavailable with explicit masks"] --> J
 J --> M["Same shared MLP and image emotion output layers"]
 M --> P["Predicted image emotion vector"]
 P --> L["Compare with this image's Place Pulse emotion vector"]
 Y["Place Pulse emotion vector for this image"] --> L
 L -. update MLP and output layer .-> M
```

The input length is identical for image and location samples. Both include attribute and CLIP slots with validity indicators, review slots and validity indicators, and a review-availability indicator. For image training samples, and final location inference without reviews, review values use a neutral placeholder and their masks mark them unavailable; the placeholder is not interpreted as a measured zero emotion. Final inference uses representative location attribute and CLIP vectors.

### Exactly what arranging review inputs means

Use the existing representative location evidence vectors and associated emotion vectors. Arrange their linked values in fixed slots indexed by approved descriptive dimension and stated condition. Include observed emotion entries, evidence/support information and missingness indicators. For example, pedestrian–vehicle separation / separated routes / reported safety remains distinguishable from shared routes / reported safety.

A first implementation can flatten this fixed arrangement into numerical input slots; a separate learned review encoder is not necessary. The condition vocabulary, pooling and support encoding must be specified and audited before this layout is implementable. Do not invent exact numeric visual values from qualitative text or compute an outer product that attaches every emotion to every mentioned dimension.

### What learning it enables

Review inputs and measured visual attributes now enter the same hidden layers. The MLP can learn interactions between their values rather than combining reviews only after a visual representation is complete. Which interactions are useful is learned from Place Pulse prediction errors.

There is still no loss requiring a prediction to equal any review-derived emotion vector. Reviews are explanatory inputs, not verified explanations, causal effects or emotion labels. Putting them inside the MLP creates an opportunity for transfer, not a guarantee.

### Train explicitly with and without review inputs

Alternate:
1. Individual image samples with reviews unavailable, supervised by their image Place Pulse vectors.
2. Location samples with both attribute and review inputs, supervised by representative location Place Pulse vectors.
3. Location samples with all review inputs masked, supervised by those same location Place Pulse vectors.

The third case trains the shared model to predict at location level without relying on reviews. It uses a subset of location training batches; it does not create additional independent labels. Select the masking probability and relative image/location loss weights primarily using review-free location predictions against geographically held-out representative location Place Pulse emotion vectors, not review agreement. Image performance is a supporting diagnostic. Retain CLIP in both review-present and review-masked location batches. Normalize losses and batch sampling so duplicated image/location supervision does not silently dominate.

Do not mask the entire visual input in the initial experiment. Keep review inputs limited to the audited evidence/emotion representation and avoid raw place identifiers.

### Constructing the location target

Use a defined representative aggregation of existing Place Pulse image emotion vectors. Start with a fixed, auditable rule such as a mean on the assumed common scale, with missingness handled per emotion. This defines a target for the sampled views; it is not independently labeled ground truth for all experiences of the whole location.

For the first controlled experiment, construct the representative location attribute vector and the location Place Pulse target from the same rated image set. Retain the wider location image collection separately until a coverage-aware extension is specified. Do not combine an all-image visual representative with a tiny labeled subset without checking representativeness.

Choose aggregation weights without using review emotion values or prediction errors. Keep sparse coverage and target uncertainty explicit.

### Inference and acceptance

```mermaid
flowchart TD
 I["Images belonging to a new defined location"] --> X["Compute image attribute vectors"]
 I --> C["Compute CLIP image vectors"]
 X --> A["Representative location attribute vector"]
 C --> V["Representative location CLIP vector"]
 A --> J["Join visual inputs; mark review slots unavailable"]
 V --> J
 J --> M["Trained shared MLP and location output layers"]
 M --> Y["Predicted location emotion vector"]
```

The representative location attribute and CLIP vectors are the visual inference inputs. Missing-review slots/masks are internal input handling, not a requirement for new reviews. Do not describe this as single-image inference.

Aggregate attributes and CLIP vectors separately over the same selected location image set before fusion and emotion prediction. Keep sampling, coverage, disagreement and masks explicit. Location aggregation occurs before prediction. Never replace it with an average of individual predicted emotion vectors. Individual-image training remains a candidate way to learn from original Place Pulse image labels; its final benefit is judged by location predictions.

Accept review support only if review-free location predictions improve against comparable attribute-plus-CLIP location models without reviews. Include stability under changes in the input view sample, not only accuracy on one fixed representative.

### Image and location outputs: structural comparison

Use the same core MLP as a candidate while comparing shared versus separate image/location output layers. One fixed shared output is not a project requirement. Predicting from aggregated attributes need not equal averaging image predictions for a nonlinear model, and locations with equal attribute means can have different variability. Test central values against summaries preserving variation/co-occurrence rather than assuming that a mean is sufficient.

Separate output layers would both be trained exclusively against Place Pulse-derived emotion vectors. They do not reintroduce a review-emotion ground-truth branch. Location-only summary statistics may require an explicit location input adapter; do not force invalid single-image equivalents merely to retain a shared input layout.

### Local context and cultural variation

The intended robustness goal is reduced sensitivity to arbitrary image sampling while preserving genuine differences between places, including locally expressed meanings and cultural perceptions. Location-associated reviews may contribute contextual information not recoverable from one view. Do not describe all location sensitivity as nuisance or assume that reviewers are necessarily local residents.

This remains a hypothesis: review information must show geographically held-out benefit and its interpretation must be audited. Place Pulse remains the sole emotion target; agreement with it cannot independently establish correction of its cultural biases.

A structural open question is whether representative visual attributes contain enough information to retain cultural distinctions after reviews are removed at inference. Identical visual inputs cannot produce systematically different culture-specific predictions in a deterministic visual-only model. CLIP may retain information absent from the attribute catalogue, but it does not guarantee recovery of review-only context. Do not assume that training-time reviews resolve information absent from the final input. Investigate this before proposing any additional inference input.

## 5. Optional later route — validated location teacher and visual-only student

If direct joint-input C improves location predictions with reviews but not review-free location predictions, investigate a separate transfer method:

1. Train a model using representative location attributes, CLIP vectors and associated representative review evidence/emotion vectors to predict only the representative location Place Pulse target.
2. Verify that this review-assisted model beats the corresponding visual-only location model using attributes and CLIP on held-out geographic training folds.
3. Use out-of-fold teacher predictions as optional supporting targets for a visual-only location student, retaining direct Place Pulse supervision. The student shares its visual MLP with individual-image Place Pulse training.
4. Test the student's review-free location predictions against independent representative location Place Pulse targets; image prediction is a supporting diagnostic.

This is a proposed method for deriving checked model guidance from review inputs; raw review emotion vectors are still never targets. Teacher predictions are model estimates, not new ground truth. They can fail to help when the student cannot infer information available only in reviews.

Do not transfer a location teacher's emotion vector to every image in that location. Distillation stays at location level; individual-image targets remain their own Place Pulse vectors.

Generalized distillation provides a precedent for training-only additional information, not validation of this project-specific design. This route is optional and is not required for the first C experiment.

## 6. Treatment of A and B

A and B remain possible schedule/level comparisons, but their previous review-regression diagrams are superseded:
- A remains a sequential training comparison: learn a Place Pulse-supervised, review-assisted location model first, then adapt to review-free location prediction, optionally using the individual-image Place Pulse objective as additional support. Final inference remains representative-location based; parameter transfer alone is not guaranteed to transfer review information.
- B can train location-level attribute-only and review-assisted predictions against the same representative location Place Pulse target. It does not have a review-derived ground-truth output.
- C adds direct individual-image Place Pulse training to the shared visual MLP and is the current focus.

These are updated interpretations, not completed experiments or a claim that reviews have been validated.

## 7. Required comparisons and acceptance criteria

| Comparison | What it establishes |
|---|---|
| Image-only Place Pulse training, applied to location representatives as a transfer baseline | Whether explicit location training adds value; also report original image accuracy |
| Image + location Place Pulse training without reviews | Value of adding the location objective |
| Attributes + CLIP versus attributes alone and CLIP alone, with matched review handling | Whether complementary visual information adds value beyond either visual representation |
| Revised C with linked review evidence/emotion inputs | Added value of reviews to final review-free location predictions |
| C with shuffled location review associations | Whether correct geographic association matters |
| C with emotion-only review inputs, removing evidence links | Whether evidence structure adds value |
| C with disrupted within-location evidence–emotion associations | Whether the actual associations, rather than mere input size, add value |
| Location representatives from resampled/disjoint view subsets | Accuracy and sensitivity to view selection, preserving genuine between-location differences |
| Shared versus separate image/location output layers | Whether spatial levels need distinct output mappings |
| Teacher/student route, only if justified | Whether explicit transfer improves over joint C |

Use matched geographic splits, comparable capacity and tuning budgets. No deployment benefit is established merely by lower location error when reviews are available. Primary evaluation uses representative location attributes and CLIP vectors with reviews unavailable; image metrics are secondary.

Split geographic groups before aggregation, model fitting and calibration. Keep overlapping locations, repeated review-bearing establishments and near-duplicate imagery together. Converting comparison data into emotion vectors must not introduce held-out human-judgment leakage under the evaluation protocol.

The image and location targets reuse human annotations; they are not independent new labels. Balance and report both objectives accordingly. A location with reviews but no usable Place Pulse target cannot provide supervised location emotion training in this first design.

## 8. Open decisions

- Local boundary definition and usable image/review yield.
- Review evidence/emotion input encoding, including opposing conditions and missingness.
- Compatible representative location attributes and target aggregation.
- Loss normalization, relative weights, review masking, the fixed review input schema and model capacity.
- Whether reviews improve final review-free location predictions and preserve meaningful local/cultural variation.
- Shared versus separate image/location output mappings and sufficient location representatives.
- Optional validated teacher transfer; no teacher-generated target is treated as ground truth.
- Specify CLIP encoder/version, normalization, pooling and fusion; compare frozen and trained encoders. The combined proposal retains CLIP at inference, and its benefit remains unproven.

## References

- [Unifying distillation and privileged information](https://arxiv.org/abs/1511.03643) — training-only additional information and generalized distillation.
- [Learning from Aggregate Observations](https://proceedings.neurips.cc/paper_files/paper/2020/hash/5b0fa0e4c041548bb6289e15d865a696-Abstract.html) — aggregate supervision; not evidence that reviewed experience equals a visual location average.
- [Revisiting Deep Learning Models for Tabular Data](https://arxiv.org/abs/2106.11959) — neural and tree-based comparisons.
- [TabM](https://arxiv.org/abs/2410.24210) — later MLP-based model candidate.

All architectures here are proposals. No newly matched dataset, model training or performance validation is claimed.


## Research follow-up — R-ECoT and deferred lessons

[Fu et al., Evaluating urban street views through collective emotional perception from multimodal social media cityscape posts](https://doi.org/10.1016/j.landurbplan.2026.105822), online in 2026, volume dated 2027. [Authors' university summary and graphical abstract](https://sekilab.csis.u-tokyo.ac.jp/news/2026/6886).

Verified from the publisher abstract and authors' summary: 1,078 Facebook/Instagram cityscape posts and 20,546 associated comments were obtained through SOMAR. Comment-derived eight-dimensional Plutchik labels underwent human validation and robustness tests and were then used as weak supervision for a visual model predicting emotions and grounding maps. The authors report correlation 0.818 for comment-derived labels against an independent post-level human reference, versus 0.751 for an image-only estimate. This is not a verified per-comment annotation accuracy or proof that all review emotions are valid targets. Predictions on other street imagery were aggregated to 10 m road segments after image prediction, unlike our representative-attribute-before-prediction design.

Access limitation: full article methods and supplements were not retrieved. Annotator counts, annotation instructions, blinding, exact filtering/aggregation, LLM identity/prompt, split protocol and detailed robustness tests remain unverified. Do not reconstruct them from an abstract or claim a complete methodological audit.

Lessons proposed for this project: separately validate text extraction and agreement of aggregate emotions with an independent human reference; test sensitivity to which comments/reviews are sampled; assess whether alleged visual evidence actually affects prediction using controlled masking. These are our follow-up proposals, not verified descriptions of the paper's complete protocol. It uses comments associated with specific posts; our association is geographic membership of many reviews and images, which requires its own validation.

Detailed evidence–attribute bridge tests are recorded in [Shared dimensions, deferred validation](SHARED_DIMENSIONS.md#7-deferred-validation-of-the-evidenceattribute-bridge).
