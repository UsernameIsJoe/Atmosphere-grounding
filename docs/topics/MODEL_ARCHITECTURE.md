# Model architecture — images and reviews as final inputs

Updated December 19, 2026 (America/New_York).

Execution: [staged project plan](../../project_plan/ROADMAP.md), [data/codebook specification](../../project_plan/DATA_AND_CODEBOOK.md), [experiment protocol](../../project_plan/EXPERIMENT_PROTOCOL.md) and [long-term plug-in preparation](../../project_plan/LONG_TERM_EXTENSIONS.md). No new human annotation/validation campaign is planned; existing PP references remain usable.

[Today's development](../../references/design_history/2026-12-19.md) · [Review processing](REVIEW_PROCESSING.md) · [Diagrams](../project_explained/README.md) · [Method](METHOD.md) · [Status](../STATUS.md)

**Current premise:** predict a defined location's emotion vector using both visual information and its associated reviews during training and final inference. **Candidate 1 is the recommended starting model; candidate 2 is a proposed bridge experiment. Neither has been trained or selected as a final architecture.**

This supersedes the December 7–8 requirement to remove reviews at inference. Review masking, teacher–student transfer and an identical shared image/location MLP are no longer requirements. The [dated development note](../../references/design_history/2026-12-19.md) distinguishes the new premise from the earlier C proposal and preserves a link to its original revision.

## Inputs and targets

| Representation | Source | Role |
|---|---|---|
| Representative location CLIP vector | CLIP image encodings | Broad complementary visual information |
| Representative location attribute vector | Measured entities, properties/amounts, relationships and overall structure | Explicit environmental descriptions and the bridge to review evidence |
| Original-review embeddings | Pretrained text encoding of original relevant review wording | Context and information beyond the extraction schema |
| Linked-statement embeddings | Encoding supported evidence–activity/experience–atmosphere/emotion records | Preserve what each description and experience refers to, including stated conditions |
| Descriptor membership, where needed | Defined descriptive tags attached to linked statements | Candidate 2 routes statements to corresponding attribute groups |
| Location Place Pulse emotion vector | Defined aggregation of human-derived image ratings for the selected rated views | Supervised location target, with coverage, uncertainty and missingness |

There are two proposed text representations, not separate compulsory experience and emotion embeddings. Reviews can contain emotional information beyond the six output categories; that information is an input, not automatically an additional supervised output. Review-derived scores are not ground truth.

Local location membership supplies weak association. No individual review–image pair is assumed, and similarity of descriptive meanings does not make text and image values numerically equal. Construct visual representatives before predicting location emotion; do not average individual predicted image emotions as the final route. The [location boundaries](LOCATION_GROUPING.md) and representative-profile algorithms remain open.

## Candidate 1 — compact fusion MLP

**Recommended first model, not an adopted final choice.** Separately normalize/project the visual and review blocks, concatenate their features, and predict the six dimensions with a compact location MLP.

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

Begin with frozen CLIP and text encoders, and train small projections/output layers. This is a data-conscious starting proposal, not a claim that frozen encoders are optimal. Both the original and processed review routes stay available at inference. Test whether linked statements add value beyond the original text rather than assuming that a second embedding is beneficial.

Simple fusion may learn useful interactions, but an accuracy gain alone does not demonstrate the intended attribute/evidence bridge.

## Candidate 2 — attribute-conditioned fusion

**Proposed stronger test of the bridge.** Use descriptor-linked review statements to condition corresponding visual attribute features before final fusion. Keep CLIP, original review text and the broader linked-statement representation as complementary routes.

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

A small FiLM-style module is one possible implementation: review information determines learned scaling/shifting of visual attribute features. It does not change the stored physical measurements or establish causal effects. For example, court-related statements can address amenities, and children-playing statements can address people/activity, with the associated lively-scene appraisal retained.

Preserve descriptor membership outside the embeddings; one undifferentiated vector does not guarantee correct routing. Activity or sensory information without a validated visual counterpart can remain in the broader review route. Do not force every statement into the attribute catalogue or require agreement between genuinely different observations.

The exact conditioning operation, mappings, parameter budget and treatment of conflicting statements are open. This is an adaptation of an established mechanism, not a demonstrated project result.

## Training direction

1. **Optional visual foundation, recommended for investigation:** use individual Place Pulse images and their own human-derived emotion vectors to train compact visual components. The 100-image processing pilot is not the full available image corpus.
2. **Location learning:** transfer compatible visual features into a location predictor, add the review inputs, and train against human-derived location targets. A separate location output mapping is permitted. The image and location input summaries need not share an identical schema.
3. **Independent assessment:** use geographically separated held-out human references and a split-aware rating-fitting protocol. Keep overlapping locations, shared establishments/reviews, duplicate imagery and correlated nearby observations together across splits.

Image-level and location-level learning remain relevant; the proposal no longer insists that every stage use the same MLP or output layers. Supporting joint image/location training can be compared later if justified. Never assign a location target to every image or treat the two training levels as independent new labels.

For both candidates, Place Pulse supplies proposed training supervision and separately held-out evaluation. Use six separate regression outputs in the fixed order **safe, lively, beautiful, wealthy, boring, depressing**; no six-class softmax. Mask missing target dimensions and specify training-only normalization and target uncertainty handling. Exact regression loss and weights remain open; no LLM-confidence weighting is adopted.

Frozen encoders do not receive gradient updates. Trainable projections, interaction modules and MLP/output layers do receive updates from the prediction loss. The dashed diagram edges summarize updates; they do not imply that only the illustrated layer is trainable.

At final inference, supply the same visual and review input types and omit the target/loss. Missing-review fallback may be a robustness comparison, but it is not the current primary deployment objective. Neither a review-emotion regression loss nor a standard individual-pair CLIP contrastive objective is required.

## What projection means

A projection is a learned conversion from one numerical vector to another, often reducing dimensions and adapting pretrained features to the task. For example, converting 4,096 values to 128 values illustrates the operation; those sizes are not selected. Use separate normalization for numerically different blocks. Exact dimensions, pooling, nonlinearities and regularization need a matched-data protocol.

## Evaluation needed to choose the direction

| Comparison | Question |
|---|---|
| Visual-only versus review-only versus compact fusion | Does combining sources add useful information? |
| Original-review embeddings versus original plus linked statements | Does explicit processing add value? |
| Compact fusion versus attribute-conditioned fusion | Does an explicit interaction mechanism help? |
| Matched versus shuffled review/location associations | Does correct weak association matter beyond generic text cues? |
| Preserved versus disrupted evidence–experience/emotion links | Do actual relationships help beyond feature quantity and marginal values? |
| Attributes/CLIP ablations and descriptor-family interventions | Do explicit descriptors contribute alongside CLIP, and does the proposed bridge affect predictions? |
| Resampled image/review inputs and geographic holdouts | How sensitive is prediction to source selection, and does it transfer? |

These comparisons have not been executed. Retain comparable capacity/tuning budgets and report uncertainty at the level of independent locations, not number of segments. Higher multimodal accuracy is not proof of cross-modal reasoning or causal design knowledge.

## Data and scope limits

The repository contains 214 authentic review records across 43 places and a 100-image target-preparation pilot with 86 complete and 14 partial vectors. No newly matched location–review cohort, operational descriptor pipeline, CLIP/text input extraction for this architecture or trained model exists. Independent matched location count, not the much larger raw vote count or repeated LLM calls, limits location-level model fitting.

The target summarizes human judgments of sampled views. Successful prediction against it does not independently validate night-time fear, belonging or the whole lived experience of a location. Additional output emotions remain part of the [longer-term research ambition](../../references/P11_P12/REVIEW_VALIDATION_AND_EMOTION_EXPANSION.md), requiring their own learning signal and independent validation.

Known attribution errors, uncalibrated native probabilities and representativeness limitations in [T04–T10](../../references/EXPERIMENT_CATALOG.md) remain relevant. Do not restart those studies or present their mechanics as newly validated features.

## Research basis and limits

- [Tang et al., Bag of Tricks for Multimodal AutoML, 2024](https://arxiv.org/abs/2412.16243): 22-dataset image/text/tabular study; supports considering pretrained-encoder MLP fusion alongside more complex alternatives. It does not establish our frozen-encoder configuration or our weak spatial associations as optimal.
- [Perez et al., FiLM, 2018](https://arxiv.org/abs/1709.07871): language-conditioned feature modulation; visual-reasoning results support a mechanism, not the validity of our descriptor mappings or review interpretations.
- [Hessel and Lee, 2020](https://aclanthology.org/2020.emnlp-main.62/): high multimodal performance can occur without a useful cross-modal interaction; motivates separate-source and interaction controls.
- [Yuksekgonul et al., Post-hoc Concept Bottleneck Models, 2023](https://arxiv.org/abs/2205.15480): hybrid concept and unrestricted representation routes provide a precedent for retaining broad features alongside explicit concepts. This project is not an implementation of PCBM, and complementary attribute benefit remains untested.
- [Hessel, Lee and Mimno, 2019](https://aclanthology.org/D19-1210/): collection-level image/text association can support learning without known individual pairs in studied document settings. Geographic location collections require their own validation.

The [review-processing page](REVIEW_PROCESSING.md#research-basis) records the extraction/embedding literature. No cited study validates the complete proposed system.

## Earlier social-media precedent

The [December 8 record](../../references/P11_P12/REVIEW_VALIDATION_AND_EMOTION_EXPANSION.md) and its [original architecture revision](https://github.com/UsernameIsJoe/Atmosphere-grounding/blob/e15e64515361cf542b7be5c3564d330f49751966/docs/topics/MODEL_ARCHITECTURE.md#research-follow-up--r-ecot-and-deferred-lessons) retain the R-ECoT discussion. The verified author summary described human-validated comment-derived weak labels; full methods/supplements were not retrieved. Do not infer unverified annotation procedures or treat that study as validation of our LLM-derived reviews.

