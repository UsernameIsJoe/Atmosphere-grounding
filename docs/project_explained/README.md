# Current project diagrams

Updated December 19, 2026 (America/New_York).

[Today's development](../../references/design_history/2026-12-19.md) · [Model specification](../topics/MODEL_ARCHITECTURE.md) · [Review processing](../topics/REVIEW_PROCESSING.md) · [Vector definitions](../topics/SHARED_DIMENSIONS.md)

**New premise: images and reviews remain inputs during training and final inference.** These diagrams show two research candidates, not a trained model or a final architecture selection. The earlier review-free C diagrams are superseded.

## Inputs and their meaning

| Input | Meaning |
|---|---|
| Location CLIP vector | Representative broad visual information |
| Location attribute vector | Representative measured environmental descriptors; a bridge to evidence, not an exhaustive visual bottleneck |
| Original-review embeddings | Numerical representations of original relevant review wording and context |
| Linked-statement embeddings | Numerical representations preserving supported evidence–activity/experience–atmosphere/emotion relationships |
| Descriptor membership | Explicit statement tags for candidate 2; retained alongside embeddings |
| Location Place Pulse emotion vector | Human-derived target for the selected rated views, with uncertainty and missingness |

Location is our constructed local association unit; there is no manufactured individual review–image pair. Form representative visual information before location emotion prediction. The original and linked text routes are two embeddings, not separate compulsory experience and emotion embeddings.

## Candidate 1 — compact fusion MLP

Recommended starting model; not yet selected or tested.

```mermaid
flowchart TD
    C["Location CLIP vector"] --> V["Visual projection"]
    A["Location attribute vector"] --> V
    O["Original-review embeddings"] --> R["Review projection"]
    S["Linked-statement embeddings"] --> R
    V --> F["Concatenate features"]
    R --> F
    F --> M["Location MLP"]
    M --> P["Predicted location emotion vector"]
    P --> L["Place Pulse prediction loss"]
    G["Location Place Pulse emotion vector"] --> L
    L -. "Update trainable modules" .-> M
```

## Candidate 2 — attribute-conditioned fusion

Proposed test of whether explicit evidence–attribute interaction adds value beyond simple fusion.

```mermaid
flowchart TD
    A["Location attribute vector"] --> B["Attribute-review interaction module"]
    S["Linked statements and descriptor membership"] --> B
    C["Location CLIP vector"] --> V["Visual projection"]
    O["Original-review embeddings"] --> R["Review projection"]
    S --> R
    B --> F["Concatenate features"]
    V --> F
    R --> F
    F --> M["Location MLP"]
    M --> P["Predicted location emotion vector"]
    P --> L["Place Pulse prediction loss"]
    G["Location Place Pulse emotion vector"] --> L
    L -. "Update trainable modules" .-> B
    L -. "Update trainable modules" .-> M
```

Court-related statements can address amenities; children-playing statements can address people/activity, with the associated liveliness appraisal preserved. The module conditions visual features rather than rewriting the measured attributes. Keep unmatched sensory/contextual information in the broader review route.

## Training and final prediction

A visual branch can first learn from individual Place Pulse images using each image's own human target, then transfer compatible visual features into the location model. Separate image/location output mappings are allowed; identical shared MLP layouts are not required. Never copy a location target to every image.

Initially freeze the CLIP and text encoders. Train the projections, interaction module where present, and MLP/output layers against Place Pulse-derived targets. Dashed edges summarize learning, not an exhaustive list of trainable layers.

At inference, use the same input paths and omit the target/loss nodes. Reviews remain available. A missing-review fallback is optional, not the main objective.

A **projection** is a learned numerical vector conversion, often to fewer dimensions. Example dimensions such as 4,096 to 128 are illustrative, not selected model sizes.

Outputs are **safe, lively, beautiful, wealthy, boring and depressing** as separate dimensions, not a softmax. Reviews can express broader emotions as inputs without those becoming automatically validated new outputs.

## Current evidence and next comparisons

Compare visual-only, review-only, compact fusion and conditioned fusion, then test original versus additional linked text and disrupted associations. Evaluate on geographically held-out human references, preserving overlap/reused-source boundaries and target missingness.

The existing 214-review corpus and 100-image target pilot are not a matched cohort. No new extraction or model training was executed by this diagram update. See [status](../STATUS.md) and the [completed studies](../../references/EXPERIMENT_CATALOG.md).

