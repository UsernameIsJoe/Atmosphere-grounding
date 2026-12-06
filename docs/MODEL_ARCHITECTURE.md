# Model architecture and training discussion

December 6, 2026 · [Method](METHOD.md) · [Shared dimensions](SHARED_DIMENSIONS.md)

**Current proposal: reworked C with image-level and location-level training, both supervised only by Place Pulse-derived emotion vectors.** Not implemented or empirically validated.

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

## 4. Revised C — review vectors as supporting location inputs

### C image-level training

```mermaid
flowchart TD
 X["Individual image attribute vector"] --> M["Shared MLP"]
 M --> H["Image emotion output layers"]
 H --> P["Predicted image emotion vector"]
 P --> L["Compare with this image's Place Pulse emotion vector"]
 Y["Place Pulse emotion vector for this image"] --> L
 L -. update MLP and image output layers .-> M
```

### C location-level training

```mermaid
flowchart TD
 X["Representative location attribute vector"] --> M["Same shared MLP"]
 M --> H["Location emotion output layers"]
 E["Representative location evidence vectors with stated conditions"] --> R["Encode linked review evidence and emotion inputs"]
 T["Associated representative review-derived emotion vectors"] --> R
 R --> H
 H --> P["Predicted location emotion vector"]
 P --> L["Compare with representative location Place Pulse emotion vector"]
 Y["Representative location Place Pulse emotion vector"] --> L
 L -. update MLP, review input encoder and location output layers .-> M
```

Both losses update all their participating trainable components; the update arrow is shorthand. Location and individual-image batches alternate. Balance normalized image/location losses using held-out Place Pulse performance, not agreement with reviews.

**What changed:** the old review-derived targets move to the input side. There is no loss requiring a prediction to equal a review-derived emotion vector.

**How support can work:** evidence dimensions organize which review observations enter the location predictor, alongside the visual representation. The model must learn from Place Pulse whether and how those observations are useful. Matching dimension names does not justify equating their numeric values or fixing an attribute–emotion effect.

For example, review-derived safety observations associated with pedestrian separation enter as data. If they systematically disagree with Place Pulse, the predictor is not rewarded for copying them; it is rewarded for predicting the Place Pulse target. This is not a guarantee against overfitting or bias.

### Constructing the location target

Use a defined representative aggregation of existing Place Pulse image emotion vectors. Start with a fixed, auditable rule such as a mean on the assumed common scale, with missingness handled per emotion. This defines a target for the sampled views; it is not independently labeled ground truth for all experiences of the whole location.

For the first controlled experiment, construct the representative location attribute vector and the location Place Pulse target from the same rated image set. Retain the wider location image collection separately until a coverage-aware extension is specified. Do not combine an all-image visual representative with a tiny labeled subset without checking representativeness.

Choose aggregation weights without using review emotion values or prediction errors. Keep sparse coverage and target uncertainty explicit.

### Inference

Use the trained shared MLP and image emotion output layers:
new image attribute vector → predicted image emotion vector.

Remove the review input encoder and the location output layers. Their only intended benefit to deployed predictions is what they helped the shared MLP learn. Review-assisted location accuracy alone does not demonstrate that benefit.

### Main failure mode and first mitigation

The location predictor may rely on the review inputs and barely use the visual MLP. Start with a small review encoder and randomly mask the entire review input on some training batches, supplying an explicit availability flag. Tune that probability on Place Pulse validation. This encourages visual use but does not guarantee useful transfer.

Do not feed location IDs, Place Pulse targets, target-derived quantities or validation/test reviews into training. Missing review observations are not zero emotion.

## 5. Optional later route — validated location teacher and visual-only student

If the joint design improves location predictions but not image predictions, investigate a separate transfer method:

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
- Loss normalization, relative weights, review masking and model capacity.
- Whether reviews improve the final visual-only image predictions.
- Optional validated teacher transfer; no teacher-generated target is treated as ground truth.
- CLIP remains optional and should be added only for an independently motivated comparison.

## References

- [Unifying distillation and privileged information](https://arxiv.org/abs/1511.03643) — training-only additional information and generalized distillation.
- [Learning from Aggregate Observations](https://proceedings.neurips.cc/paper_files/paper/2020/hash/5b0fa0e4c041548bb6289e15d865a696-Abstract.html) — aggregate supervision; not evidence that reviewed experience equals a visual location average.
- [Revisiting Deep Learning Models for Tabular Data](https://arxiv.org/abs/2106.11959) — neural and tree-based comparisons.
- [TabM](https://arxiv.org/abs/2410.24210) — later MLP-based model candidate.

All architectures here are proposals. No newly matched dataset, model training or performance validation is claimed.
