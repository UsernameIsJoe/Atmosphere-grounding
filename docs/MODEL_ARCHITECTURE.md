# Model architecture and training discussion

December 6, 2026 · [Method](METHOD.md) · [Visual guide](project_explained/README.md)

**Status: revised candidate designs, not implemented or empirically validated.** A is the first transfer experiment, B is a location-level diagnostic comparison, and C is the preferred full candidate. These are proposals, not a finalized method.

## 1. Project vectors and location representatives

| Project term | Meaning in these diagrams |
|---|---|
| Image attribute vector | Measured descriptive dimensions of one image: entity/content, properties/amounts, relationships and overall structure. Validity is retained separately from measured values. |
| Segment evidence vector | Which shared descriptive dimensions the segment discusses. Keep stated conditions/values and the related emotion propositions attached; mention is not a measured environmental value. |
| Segment emotion vector | The six reported perceptions, with unsupported entries missing: safe, lively, beautiful, wealthy, boring, depressing. This is also called the perception vector in the method. |
| Representative location attribute vector | An aggregation of the image attribute vectors belonging to one constructed location, before any emotion prediction. Preserve coverage, missingness and variation. The aggregation formula remains open. |
| Representative location evidence–emotion profile | Linked evidence and emotion information aggregated from eligible segments in that location, retaining stated conditions, review membership, representativeness, disagreement and coverage. Not two independently averaged vectors. |
| Human image comparison | A Place Pulse judgment about which of two identified images expresses more of one perception dimension. It is not an absolute six-dimensional emotion vector. |
| Representative location human emotion vector | A B-only proposed target, constructed from human-vote-derived image ratings within a location. It needs an explicit rating, aggregation and uncertainty method. |
| Learned internal vector | Intermediate numbers computed by the MLP from an attribute vector. Unlike image attributes and text evidence, these dimensions have no predefined descriptive meanings. |

A representative profile may contain several vectors and metadata. Calling it a profile avoids implying that all source information has already been flattened into one vector.

### Shared preparation — before A, B or C

```mermaid
flowchart TD
 subgraph V["Image branch within one defined location"]
 I["Images assigned to this location"] --> X["One image attribute vector per image"]
 X --> A["Construct representative location attribute vector"]
 end
 subgraph T["Text branch within the same location"]
 R["Eligible review segments with review membership"] --> E["Segment evidence vectors with stated conditions"]
 R --> Y["Segment emotion vectors"]
 E --> P["Construct representative location evidence–emotion profile"]
 Y --> P
 W["Segment representativeness and eligibility"] --> P
 end
 A --> S["One location-level training sample"]
 P --> S
```

Evidence–emotion links must be preserved from extraction into aggregation. An emotion must not be assigned to every descriptive dimension merely because they occur in the same segment. Weighting must respect review membership so splitting a review does not create additional independent reviewers.

No individual review–image pair is manufactured. No individual predicted emotion vectors are averaged to construct the location attribute vector.

## 2. Common text-training branch

This branch makes the evidence vector operational rather than reducing the location text profile to six overall scores.

```mermaid
flowchart TD
 A["Representative location attribute vector with validity information"] --> M["MLP computes learned internal vector"]
 M --> H["Text prediction layers"]
 D["Shared descriptive dimension being queried"] --> H
 H --> P["Predicted location emotion vector for this descriptive dimension"]
 T["Representative location evidence–emotion profile"] --> S["Select supported emotion targets for this descriptive dimension"]
 P --> L["Compare predicted and text-derived emotion entries"]
 S --> L
 L -. update parameters .-> M
 L -. update parameters .-> H
```

**Proposed first target:** for each approved descriptive dimension, aggregate only emotion propositions explicitly associated with evidence about that dimension. The target is a category-conditioned six-dimensional emotion vector with missing entries retained. Pooling and reliability weighting still need specification. Descriptive dimensions refer to entries such as vegetation alignment or pedestrian–vehicle separation, not merely a broad object label such as trees.

The dimension query is a fixed schema identifier, not new review content at inference. The final human image prediction branch does not require it.

The MLP receives the full visual attribute vector so interactions between attributes remain learnable. An evidence mask selects supported text targets; it does not automatically zero every unmentioned visual attribute or establish which feature caused an emotion.

**Stated conditions remain attached.** The first category-conditioned emotion target does not fully encode distinctions such as abundant versus sparse vegetation. Do not present it as complete use of the text evidence. Condition-specific targets or an auxiliary condition-prediction objective are further candidates, requiring audited mappings between qualitative text and visual measurements. Never directly regress a numeric image measurement onto a text mention score. Audit whether opposing conditions are being pooled before forming each representative target.

## 3. A — Sequential training with transfer

```mermaid
flowchart TD
 subgraph S1["Stage 1: learn from location representatives"]
 A["Representative location attribute vectors"] --> M["MLP and text prediction layers"]
 M --> P["Predicted location emotion vectors by descriptive dimension"]
 T["Representative location evidence–emotion profiles"] --> L["Compare supported text targets with predictions"]
 P --> L
 L -. update .-> M
 end
 M -. copy learned MLP parameters .-> N
 subgraph S2["Stage 2: learn from individual human comparisons"]
 I["Image attribute vectors for Place Pulse images A and B"] --> N["Transferred MLP with new human prediction layers"]
 N --> Q["Predicted six-dimensional image emotion vectors for A and B"]
 Q --> C["Compare score difference with human preference"]
 H["Human comparison for images A and B on one emotion"] --> C
 C -. update .-> N
 end
```

Transfer the learned MLP parameters, not the location attribute vectors or the text targets. The human prediction layers are new. Initially freeze the transferred MLP and train those layers; permit fine-tuning only if validation supports it. Text training ends in pure A; continuing it produces the joint design C.

**Why retain A:** a simple test of whether text-trained attribute relationships improve human image prediction over the same MLP trained from scratch.

**Limitation:** location-to-image transfer remains an assumption to test. Human fine-tuning may erase text-learned information.

## 4. B — Separate text and human objectives at location level

```mermaid
flowchart TD
 A["Representative location attribute vector"] --> M["Shared MLP computes learned internal vector"]
 M --> T["Text prediction layers"]
 T --> TP["Predicted location emotion vectors by descriptive dimension"]
 TP --> TL["Compare supported text targets with predictions"]
 E["Representative location evidence–emotion profile"] --> TL
 M --> H["Human prediction layers"]
 H --> HP["Predicted location human emotion vector"]
 P["Human comparisons among training images"] --> R["Estimate human image ratings with uncertainty"]
 R --> V["Construct representative location human emotion vector"]
 V --> HL["Compare location human target with prediction"]
 HP --> HL
 TL -. weighted update .-> M
 HL -. weighted update .-> M
```

Each loss also updates its own prediction layers. Do not merge text emotion targets and human ratings into one averaged target.

Estimate human-derived image ratings using training judgments only, on a defensible common scale; then aggregate rated images within the constructed locations. Sparse or disconnected comparison coverage may prevent a reliable location target. Do not average pairwise win counts as though all opponents were equally difficult.

**Why retain B:** tests whether the same location attribute representative supports both reported place experience and aggregated visual judgment.

**Limitation:** aggregation loses individual-view information. A human rating representative describes the available rated views, not automatically the enduring character of the place. B alone does not establish individual-image prediction.

## 5. C — Shared MLP with location text and individual-image human training

```mermaid
flowchart TD
 A["Representative location attribute vectors"] --> M["Shared MLP computes learned internal vectors"]
 I["Individual image attribute vectors for Place Pulse images A and B"] --> M
 M --> T["Text prediction layers on location samples"]
 T --> TP["Predicted location emotion vectors by descriptive dimension"]
 TP --> TL["Compare supported text targets with predictions"]
 E["Representative location evidence–emotion profiles"] --> TL
 M --> H["Human prediction layers on individual-image samples"]
 H --> HP["Predicted six-dimensional image emotion vectors for A and B"]
 HP --> HL["Compare score difference with human preference"]
 P["Human comparison for images A and B on one emotion"] --> HL
 TL -. weighted update .-> M
 HL -. weighted update .-> M
```

Only location samples enter the text prediction branch; only individual-image samples enter the human prediction branch. Both use the same MLP parameters. Each comparison also updates its own prediction layers. The text profile is supervision, not an additional visual inference input.

Start with A's text pretraining, then alternate location-text batches and human-comparison batches while continuing both objectives. Tune their relative weights on geographically separated validation data. A Place Pulse pair may span different locations; retain the original comparison rather than requiring a matched review or same-location pair.

**Why prefer C:** it preserves location-based review learning, retains original human image comparisons and gives each source its own output mapping. Human comparisons directly train the intended individual-image prediction branch.

**Limitations:** separate prediction layers do not guarantee useful transfer or prevent conflicting gradients. Category-conditioned text can still reflect what reviewers choose to mention. Compare against Place Pulse-only training and monitor both objectives.

### Required compatibility between location and image inputs

The shared MLP needs the same input schema and numerical meanings in both branches. Use descriptor-wise representative values in the same units as the corresponding individual-image attributes, with the same normalization fitted on training data. Do not append location-only variances or sample counts to the shared input without defining corresponding image inputs or an explicit adapter.

Retain location variation, image coverage and uncertainty in the profile for eligibility and loss weighting. This compatibility requirement narrows the proposed aggregation but does not prove that representative locations and single images have identical distributions. Validate that difference.

## 6. Inference

### A and C — intended individual-image route

```mermaid
flowchart TD
 I["New image attribute vector with validity information"] --> M["Trained MLP"]
 M --> V["Learned internal vector"]
 V --> H["Trained human prediction layers"]
 H --> E["Six-dimensional predicted image emotion vector"]
```

No review, evidence vector or location representative is required at inference. Pairwise human training gives relative perception scores, not calibrated absolute emotion intensity.

B uses its human layers on a representative location attribute vector. Applying B directly to an individual image is an additional transfer experiment, not an established inference route.

## 7. Model options and experiments

| Model | Proposed role | Main consideration |
|---|---|---|
| Ridge regression | Linear baseline | Limited interactions |
| GAM / EBM | Interpretable nonlinear baseline | Joint training requires a separate formulation |
| CatBoost / XGBoost | Structured-data performance baseline | Do not assume the neural transfer design applies unchanged |
| MLP | First neural candidate for A/B/C | Flexible objectives; needs regularization and validation |
| Residual MLP / TabM | Later neural comparison | Additional complexity must improve results |

| Design | Research purpose | Proposed priority |
|---|---|---|
| A | Test transfer from location text training to human image prediction | First implementation |
| B | Test both sources at location level | Diagnostic comparison |
| C | Jointly preserve text learning and human image grounding | Preferred full candidate |

Required comparisons include human-only training with the same visual inputs and model capacity, A versus C, text-only prediction as a separate transfer test, removal of evidence conditioning, and shuffled location links. A/B/C must use consistent geographic splits and comparable training/tuning budgets.

Keep geographically held-out human evaluation outside rating construction, training and model selection. A human comparison is eligible for training only when both endpoint images are in the training partition. Prevent overlapping locations, reused review-bearing establishments and near-duplicate images from leaking across splits.

## 8. Open decisions

- Definition and auditing of each descriptive dimension and its text conditions.
- Construction of representative image attributes and category-conditioned text emotion targets.
- Handling contradictory conditions, review dependence, missingness, coverage and uncertainty.
- Loss functions and weights, including treatment of ties or conflicting human votes.
- B's human rating estimation and location aggregation.
- Whether text-conditioned learning improves human predictions on unseen geographic areas.
- Whether internal feature sharing helps despite the difference between location and image inputs.
- CLIP remains a separate potential supporting or alternative route; no integration is selected.

## 9. Research precedents

- [Deep Learning the City: Quantifying Urban Perception at a Global Scale](https://arxiv.org/abs/1608.01769) — urban perception and human comparisons.
- [Learning to Rank using Gradient Descent](https://www.microsoft.com/en-us/research/publication/learning-to-rank-using-gradient-descent/) — pairwise neural ranking.
- [Learning from Aggregate Observations](https://proceedings.neurips.cc/paper_files/paper/2020/hash/5b0fa0e4c041548bb6289e15d865a696-Abstract.html) — aggregate supervision and individual prediction; does not validate our review/image association.
- [Revisiting Deep Learning Models for Tabular Data](https://arxiv.org/abs/2106.11959) — neural and tree-based comparisons.
- [TabM: Advancing Tabular Deep Learning with Parameter-Efficient Ensembling](https://arxiv.org/abs/2410.24210) — MLP-based tabular candidate.

These precedents motivate components. None validates the proposed cross-source mapping, category-conditioned targets or location-to-image transfer on this project.
