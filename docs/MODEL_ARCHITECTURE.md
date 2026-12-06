# Model architecture and training discussion

December 6, 2026 · [Method](METHOD.md) · [Shared dimensions](SHARED_DIMENSIONS.md)

**Current proposal: C with visual attributes and optional review vectors entering the shared MLP, one shared emotion output, and image/location objectives supervised only by Place Pulse-derived emotion vectors.** Not implemented or empirically validated.

This revision supersedes the earlier diagrams that directly trained an output against review-derived emotion vectors. Calling such a loss auxiliary or reducing its weight does not meet the project's ground-truth requirement.

## 1. Governing assumptions

- Assume a firm conversion from human Place Pulse comparisons into image emotion vectors. Comparison processing is not reopened here.
- Place Pulse human-derived emotion vectors are the only ground-truth source for the emotion task. They remain estimates with uncertainty and are image-conditioned.
- Review-derived emotion vectors are observations used as supporting inputs, not emotion labels or validation truth.
- Reviews and images are associated by membership in a constructed local location, not by individual segment–image pairing. Local boundaries remain unselected; Place Pulse city IDs are not these locations.
- Location representatives aggregate descriptive image attributes before prediction. Do not construct them by averaging predicted image emotions.
- Final intended inference uses image attributes without requiring reviews.
- CLIP is optional and is not included in the initial proposed architecture.

## 2. Existing vectors and their use

| Established name | Source and meaning | Role in revised C |
|---|---|---|
| Image attribute vector | Measured descriptors of one image | Input to individual-image training |
| Representative location attribute vector | Aggregated image attribute vectors within one defined location | Visual input to location training |
| Representative location evidence vectors | Eligible review-segment evidence aggregated within a location, retaining stated conditions and associations | Supporting location input |
| Associated representative review-derived emotion vectors | Reported emotion observations associated with the evidence dimensions, retaining missingness and disagreement | Supporting location input, never the target |
| Place Pulse image emotion vector | Existing vector derived from human judgments of an identified image | Individual-image target |
| Representative location Place Pulse emotion vector | Explicit aggregation of Place Pulse image emotion vectors from the rated views representing that location | Location target, with coverage/uncertainty qualifications |

The image attributes follow the entity/region proposal: identify visible entities, then derive properties/amounts, relationships and overall structure. Candidate descriptors include coverage, size variation, distribution, clustering, alignment, pedestrian–vehicle separation, openness/enclosure and optional relative depth. Appearance measurements require image-region information. Undefined measurements remain missing.

Evidence vectors identify descriptive dimensions discussed in text; they are not numeric image measurements. Preserve stated conditions and their linked emotion observations when constructing the representative inputs. Separate evidence and emotion means would lose those links. Do not silently replace this information with two undifferentiated vectors.

A proposed numerical encoding is one record per supported descriptive dimension and stated condition, containing its associated six emotion entries and support/missingness information. Pooling across reviewers, condition encoding and disagreement handling need auditing. This is an input encoding proposal, not a new ground-truth source or a finalized aggregation.

## 3. Reference model — image and location training without reviews

Train a shared MLP on both:
1. Individual image attribute vectors, predicting their Place Pulse image emotion vectors.
2. Representative location attribute vectors, predicting representative location Place Pulse emotion vectors.

This is the necessary comparison for revised C: it tests whether reviews add value beyond merely introducing location training. Also retain an image-only Place Pulse baseline.

The shared MLP requires compatible attribute slots, units, normalization and validity handling at both levels. Location-only counts/variances cannot be appended without explicitly handling the image input schema.

## 4. Revised C — review vectors enter the shared MLP

The previous late-input design fed reviews only to the location output layers. Replace it with a shared MLP that receives visual attributes and optional review inputs together, followed by one shared six-emotion output layer. This is a testable proposal, not an established improvement.

### Location-level training

```mermaid
flowchart TD
 X["Representative location attribute vector"] --> J["Join attribute and review input slots with validity masks"]
 E["Representative location evidence vectors with stated conditions"] --> R["Arrange linked evidence and emotion values in fixed input slots"]
 T["Associated representative review-derived emotion vectors"] --> R
 R --> J
 J --> M["Shared MLP and six-emotion output layer"]
 M --> P["Predicted location emotion vector"]
 P --> L["Compare with representative location Place Pulse emotion vector"]
 Y["Representative location Place Pulse emotion vector"] --> L
 L -. update MLP and output layer .-> M
```

### Individual-image training

```mermaid
flowchart TD
 X["Individual image attribute vector"] --> J["Same input layout"]
 R["Review slots unavailable with explicit masks"] --> J
 J --> M["Same shared MLP and six-emotion output layer"]
 M --> P["Predicted image emotion vector"]
 P --> L["Compare with this image's Place Pulse emotion vector"]
 Y["Place Pulse emotion vector for this image"] --> L
 L -. update MLP and output layer .-> M
```

The input length is identical for image and location samples. Both include visual attribute slots and validity indicators, review slots and validity indicators, and a review-availability indicator. For image samples and final image inference, review values use a neutral placeholder and their masks mark them unavailable; the placeholder is not interpreted as a measured zero emotion.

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

The third case trains the shared model to predict at location level without relying on reviews. It uses a subset of location training batches; it does not create additional independent labels. Select the masking probability and relative image/location loss weights using review-free Place Pulse validation performance, not review agreement. Normalize losses and batch sampling so duplicated image/location supervision does not silently dominate.

Do not mask the entire visual input in the initial experiment. Keep review inputs limited to the audited evidence/emotion representation and avoid raw place identifiers.

### Constructing the location target

Use a defined representative aggregation of existing Place Pulse image emotion vectors. Start with a fixed, auditable rule such as a mean on the assumed common scale, with missingness handled per emotion. This defines a target for the sampled views; it is not independently labeled ground truth for all experiences of the whole location.

For the first controlled experiment, construct the representative location attribute vector and the location Place Pulse target from the same rated image set. Retain the wider location image collection separately until a coverage-aware extension is specified. Do not combine an all-image visual representative with a tiny labeled subset without checking representativeness.

Choose aggregation weights without using review emotion values or prediction errors. Keep sparse coverage and target uncertainty explicit.

### Inference and acceptance

New image attributes + unavailable review slots/masks → trained shared MLP and shared output layer → six-dimensional predicted image emotion vector.

The model is not given reviews at final image inference. Do not remove its review input slots or change its dimensions; mark them unavailable exactly as in image training.

Shared parameters, joint inputs and review masking do not guarantee improvement. Accept review support only if final review-free image predictions improve against both an image-only baseline and the same image/location model trained without reviews.

## 5. Optional later route — validated location teacher and visual-only student

If direct joint-input C improves location predictions with reviews but not review-free image predictions, investigate a separate transfer method:

1. Train a model using representative location attributes and associated representative review evidence/emotion vectors to predict only the representative location Place Pulse target.
2. Verify that this review-assisted model beats the corresponding attribute-only location model on held-out geographic training folds.
3. Use out-of-fold teacher predictions as optional supporting targets for a visual-only location student, retaining direct Place Pulse supervision. The student shares its visual MLP with individual-image Place Pulse training.
4. Test the student's individual-image predictions on independent Place Pulse data.

This is a proposed method for deriving checked model guidance from review inputs; raw review emotion vectors are still never targets. Teacher predictions are model estimates, not new ground truth. They can fail to help when the student cannot infer information available only in reviews.

Do not transfer a location teacher's emotion vector to every image in that location. Distillation stays at location level; individual-image targets remain their own Place Pulse vectors.

Generalized distillation provides a precedent for training-only additional information, not validation of this project-specific design. This route is optional and is not required for the first C experiment.

## 6. Treatment of A and B

A and B remain possible schedule/level comparisons, but their previous review-regression diagrams are superseded:
- A can transfer representations learned by a Place Pulse-supervised, review-assisted location model, then adapt to image Place Pulse prediction. Reusing representation weights alone is not guaranteed to transfer review information.
- B can train location-level attribute-only and review-assisted predictions against the same representative location Place Pulse target. It does not have a review-derived ground-truth output.
- C adds direct individual-image Place Pulse training to the shared visual MLP and is the current focus.

These are updated interpretations, not completed experiments or a claim that reviews have been validated.

## 7. Required comparisons and acceptance criteria

| Comparison | What it establishes |
|---|---|
| Image-only Place Pulse baseline | Reference individual-image performance |
| Image + location Place Pulse training without reviews | Value of adding the location objective |
| Revised C with linked review evidence/emotion inputs | Added value of reviews to final individual-image predictions |
| C with shuffled location review associations | Whether correct geographic association matters |
| C with emotion-only review inputs, removing evidence links | Whether evidence structure adds value |
| Teacher/student route, only if justified | Whether explicit transfer improves over joint C |

Use matched geographic splits, comparable capacity and tuning budgets. No benefit is established merely by lower location error when reviews are available.

Split geographic groups before aggregation, model fitting and calibration. Keep overlapping locations, repeated review-bearing establishments and near-duplicate imagery together. Converting comparison data into emotion vectors must not introduce held-out human-judgment leakage under the evaluation protocol.

The image and location targets reuse human annotations; they are not independent new labels. Balance and report both objectives accordingly. A location with reviews but no usable Place Pulse target cannot provide supervised location emotion training in this first design.

## 8. Open decisions

- Local boundary definition and usable image/review yield.
- Review evidence/emotion input encoding, including opposing conditions and missingness.
- Compatible representative location attributes and target aggregation.
- Loss normalization, relative weights, review masking, the fixed review input schema and model capacity.
- Whether reviews improve the final visual-only image predictions.
- Optional validated teacher transfer; no teacher-generated target is treated as ground truth.
- CLIP remains optional and should be added only for an independently motivated comparison.

## References

- [Unifying distillation and privileged information](https://arxiv.org/abs/1511.03643) — training-only additional information and generalized distillation.
- [Learning from Aggregate Observations](https://proceedings.neurips.cc/paper_files/paper/2020/hash/5b0fa0e4c041548bb6289e15d865a696-Abstract.html) — aggregate supervision; not evidence that reviewed experience equals a visual location average.
- [Revisiting Deep Learning Models for Tabular Data](https://arxiv.org/abs/2106.11959) — neural and tree-based comparisons.
- [TabM](https://arxiv.org/abs/2410.24210) — later MLP-based model candidate.

All architectures here are proposals. No newly matched dataset, model training or performance validation is claimed.
