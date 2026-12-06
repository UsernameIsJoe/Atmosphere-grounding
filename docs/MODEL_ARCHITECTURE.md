# Model architecture and training discussion

December 6, 2026 · [Method](METHOD.md) · [Visual guide](project_explained/README.md)

**Status: candidate architectures, not selected or tested.** The proposed new role for Place Pulse is to participate in training as well as independent evaluation.

## 1. Established project requirements

- Review-based training unit: location, not individual image.
- Construct representative location attribute vectors before prediction.
- Preserve representative text evidence–emotion associations in supervision.
- Intended inference: a new image attribute vector → trained model → six-dimensional emotion vector (safe, lively, beautiful, wealthy, boring, depressing).
- No manufactured image–review pairs. Individual-image inference requires separate evaluation.

## 2. Model architecture candidates

| Model | Advantage | Limitation | Proposed role |
|---|---|---|---|
| Ridge regression | Transparent linear attribute–emotion relationships | Limited nonlinear interactions | Baseline |
| GAM / EBM | Interpretable nonlinear relationships | Less flexible joint supervision | Interpretability candidate |
| CatBoost / XGBoost | Strong structured-data performance | Less flexible custom training architecture | Performance baseline |
| MLP (Multilayer Perceptron) | Nonlinear interactions, six outputs, flexible training objectives | Requires regularization | Primary candidate |
| Residual MLP / TabM | More expressive tabular neural architecture | Additional complexity | Secondary candidate |

MLP is the proposed first neural model because it supports custom objectives for both sources of supervision. The actual performance ranking is unknown.

## 3. Training architecture candidates

All options aggregate image attributes before review-based training. Arrows from supervision to a model denote training constraints, not additional inference inputs.

### A — Sequential training

```mermaid
flowchart TD
 A["Representative location attribute vectors"] --> M["MLP"]
 T["Representative text evidence and emotion vectors"] --> M
 M --> B["Text-trained model"]
 H["Place Pulse human annotations"] --> F["Fine-tuning"]
 I["Corresponding image attribute vectors"] --> F
 B --> F
 F --> O["Final model"]
```

First learn attribute–emotion relationships from text, then refine using human judgments. Risk: fine-tuning may overwrite useful text-learned relationships.

### B — Joint training at location level

```mermaid
flowchart TD
 A["Representative location attribute vectors"] --> M["MLP"]
 T["Representative text evidence and emotion vectors"] --> S["Combined training supervision"]
 H["Place Pulse human annotations"] --> G["Representative location human perception vectors"]
 G --> S
 S --> M
 M --> O["Trained model"]
```

Both supervision sources operate at location level. Constructing a representative human perception vector requires an explicit aggregation method and uncertainty handling. Risk: loss of individual-image information and conflation of visually judged perception with experienced place character.

### C — Joint training at two levels

```mermaid
flowchart TD
 subgraph T["Location-level training"]
 A["Representative location attribute vectors"] --> M["Shared MLP"]
 E["Representative text evidence and emotion vectors"] --> M
 end
 subgraph H["Image-level human supervision"]
 B["Individual image attribute vectors"] --> M
 C["Place Pulse human annotations"] --> M
 end
 M --> O["Trained model"]
```

Text teaches through representative location vectors; Place Pulse independently teaches the same model using individual-image attributes and human comparisons. Risk: the two spatial levels and targets may conflict; relative training weights and score scales need investigation. This does not aggregate individual predicted emotion vectors to construct the review-based training sample.

## 4. Comparison and shortlist

| Criterion | A — Sequential | B — Location joint | C — Two-level joint |
|---|---|---|---|
| Preserves location-based text training | Yes | Yes | Yes |
| Human supervision | Fine-tuning | Throughout | Throughout |
| Retains individual human judgments | Yes | Partially | Yes |
| Relative complexity | Low | Medium | High |
| Proposed priority | High | High | Very high |

Investigate MLP + A as the simple implementation, MLP + B as the closest to the existing location-based framework, and MLP + C as the candidate combining both spatial levels. Compare against Ridge and tree-based baselines, including Place Pulse-only and text-only supervision, to isolate the value added by reviews.

## 5. Intended inference (all options)

```mermaid
flowchart LR
 A["New image attribute vector"] --> M["Trained model"] --> E["Emotion vector"]
```

No new review is required. Location-trained predictions do not automatically establish valid individual-image prediction.

## 6. Open decisions

- How representative text evidence vectors guide attribute-specific emotion learning, beyond supplying emotion targets.
- How to reconcile text-derived emotion scales and human pairwise judgments; whether to use direct comparisons or vote-derived scores.
- For B, how to construct location-level human targets; for C, how to balance the two training objectives.
- Handling missing attributes and emotion dimensions, aggregation and uncertainty.
- Geographic holdouts and observation reuse: keep independent human evaluation data outside training and model selection.
- CLIP remains a separate potential supporting or alternative route; no integration is selected.

## 7. Research precedents

- [Deep Learning the City: Quantifying Urban Perception at a Global Scale (2016)](https://arxiv.org/abs/1608.01769) — Place Pulse pairwise judgments and visual perception learning.
- [Revisiting Deep Learning Models for Tabular Data (2021)](https://arxiv.org/abs/2106.11959) — tabular neural-network and tree-based comparisons.
- [TabM: Advancing Tabular Deep Learning with Parameter-Efficient Ensembling](https://arxiv.org/abs/2410.24210) — advanced MLP-based tabular candidate.

These precedents motivate candidates, not a demonstrated performance advantage on our dataset. No architecture, loss, or aggregation method is finalized.
