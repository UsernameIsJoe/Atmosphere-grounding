# Project explained

[Repository overview](../../README.md) · [Technical method](../METHOD.md) · [Shared dimensions](../SHARED_DIMENSIONS.md)

A visual introduction to the proposed research system. The end-to-end dataset and model are not yet built or validated. Diagrams show intended relationships, not completed implementation.

## 00 — System overview

```mermaid
flowchart TB
 R["Google reviews"] --> G["Geographic grouping"]
 I["Place Pulse images + coordinates"] --> G
 G --> T["Text processing"]
 G --> V["Image processing"]
 T --> TP["Place text profile"]
 V --> VP["Place visual profile"]
 TP --> M["Place-level learning"]
 VP --> M
 M --> O["Visual perception prediction"]
 H["Place Pulse human judgments"] --> E["Human-reference evaluation"]
 O --> E
```

## 01 — Research concept

```mermaid
flowchart LR
 A["Urban image"] --> B["Visible qualities"] --> C["Learned model"] --> D["Predicted perceptions"]
 T["Reported experiences"] -. training supervision .-> C
```

Can visible urban qualities predict how people perceive a place? The intended outputs are safe, lively, beautiful, wealthy, boring and depressing, treated as separate dimensions.

## 02 — Data sources

```mermaid
flowchart TB
 G["Google Places"] --> R["Review text"]
 G --> X["Place coordinates"]
 P["MIT Place Pulse"] --> I["Street-view images"]
 P --> Y["Image coordinates"]
 P --> H["Human pairwise judgments"]
 X --> L["Geographic association"]
 Y --> L
 H --> V["Human perception reference"]
```

Place Pulse provides imagery and a human reference; Google reviews provide reported experiences. Human comparisons are not review labels.

## 03 — Geographic association and weak pairing

### 3A — Find candidate observations

```mermaid
flowchart LR
 P["Place Pulse image density"] --> A["Identify promising areas"]
 G["Google review-bearing places"] --> B["Find nearby eligible reviews"]
 A --> B
 B --> C["Candidate images and reviews"]
```

Start with image-rich areas and search for nearby review-bearing places. The search distance is not necessarily the final training-location boundary.

### 3B — Define the training location

```mermaid
flowchart TB
 C["Candidate observations"] --> F["Fixed-distance grouping"]
 C --> S["Initial neighbourhood around a seed"]
 D["Descriptive evidence and attribute vectors"] --> R["Assess spatial coherence"]
 S --> R
 R --> A["Expand, shrink or split boundary"]
 C --> K["Spatial regionalization"]
 F --> Q["Check coverage and geographic coherence"]
 A --> Q
 K --> Q
 Q --> L["Local image and review collections"]
```

Fixed distance is the baseline. Adaptive grouping starts with a provisional radius (e.g. 500 m), then adjusts the boundary using geography and descriptive similarity. Boundaries may be irregular or overlapping. Respect physical barriers and maximum extent; insufficient data need not force expansion.

| Candidate | How it defines a location |
|---|---|
| Fixed distance | Collect observations within a specified radius |
| Seeded region growing | Expand from anchors toward adjacent, descriptively coherent observations; adapt with pruning or splitting |
| SKATER | Partition a spatial connectivity graph into relatively homogeneous regions |
| Max-p | Form contiguous regions that satisfy minimum coverage while favoring homogeneity |

### 3C — Weak pairing remains many-to-many

```mermaid
flowchart LR
 R1["Review A"] --> L["Constructed local area"]
 R2["Review B"] --> L
 R3["Review C"] --> L
 I1["View 1"] --> L
 I2["View 2"] --> L
 I3["View 3"] --> L
 L --> T["One location-level association"]
```

Regardless of grouping method, no exact review–image pair is assumed. Use descriptive features, not emotion vectors or Place Pulse ratings, to define boundaries. Check image and eligible-review coverage separately; overlapping groups must not leak across evaluation splits.

No algorithm, radius, similarity metric or coverage threshold has been selected. See [location-grouping discussion](../LOCATION_GROUPING.md) for the full proposals and references.

## 04 — Parallel information extraction

```mermaid
flowchart TB
 R["Reviews"] --> S["Segments + context"] --> G["Eligibility gate"]
 G --> E["Evidence vector"]
 G --> P["Perception vector"]
 G --> W["Relevance / representativeness"]
 I["Images"] --> O["Entities and regions"]
 O --> A["Properties and amounts"]
 O --> B["Spatial relationships"]
 O --> C["Overall structure"]
 A --> V["Attribute vector"]
 B --> V
 C --> V
 O --> V
```

Image descriptors reuse operations across entities: coverage, size variation, distribution, clustering and relative depth where valid. Text retains source spans and stated conditions. Relevance is a candidate weighting signal, not proof of visual correspondence.

## 05 — Shared vectors and place profiles

### 5A — Shared vector dimensions

```mermaid
flowchart LR
 T["Review: Rows of trees make this street beautiful"] --> E["Evidence: linear tree arrangement"]
 T --> P["Perception: beauty"]
 I["Street-view image"] --> A["Attribute: measured tree alignment"]
 E -. same descriptive dimension .- A
```

Text and images describe the same physical qualities using different measurements. Only the text branch extracts reported perceptions.

| Shared dimension | Text evidence | Image attribute |
|---|---|---|
| Vegetation amount | Trees present; amount unspecified | 35% visible coverage |
| Vegetation alignment | Linear arrangement | High alignment |
| People density | Unknown | Low density |

Illustrative example, not measured data. Shared dimensions do not imply identical numerical scales; unmentioned attributes remain unknown.

### 5B — Representative location profiles

```mermaid
flowchart TB
 subgraph L["One geographic location"]
 direction TB
 R1["Review 1"] --> T["Text aggregation"]
 R2["Review 2"] --> T
 R3["Review 3"] --> T
 I1["Image 1"] --> V["Image aggregation"]
 I2["Image 2"] --> V
 I3["Image 3"] --> V
 T --> E["Representative evidence and perception profile"]
 V --> A["Representative visual attribute profile"]
 E --> S["One location-level training sample"]
 A --> S
 end
```

Combine review segments and image attributes separately within the same location. Text aggregation can use segment relevance while preserving evidence–perception associations. Both profiles retain coverage, uncertainty and missingness. The exact aggregation method remains open; no individual review–image pair is required.

## 06 — Learning and prediction

```mermaid
flowchart TB
 subgraph Train["Training across locations"]
 A["Place visual profile"] --> M["Attribute-to-perception model"] --> Y["Predicted place perception"]
 T["Review-derived place perception"] --> Loss["Training objective"]
 Y --> Loss
 Loss -. model update .-> M
 end
 subgraph Infer["Intended inference"]
 I["New image"] --> V["Attribute vector"] --> F["Trained model"] --> O["Six perception predictions"]
 end
 M -. learned parameters .-> F
```

The explicit-attribute route is a candidate, with CLIP-based place aggregation retained as an alternative. Training uses place-level supervision; transfer to individual images must be tested separately. No new review is required at intended inference.

## 07 — Place Pulse validation and contribution

```mermaid
flowchart TB
 I["Held-out Place Pulse images"] --> M["Trained model"] --> P["Predicted perceptions"]
 H["Human pairwise judgments"] --> R["Human reference rankings or scores"]
 P --> C["Compare predictions with human reference"]
 R --> C
 C --> Q["Assess visual perception transfer"]
 B["Baselines and shuffled place links"] --> Q
```

Hold out geographically distinct locations and prevent overlap or review leakage. Human-vote-derived scores or comparisons are possible references; the final protocol is open. Image judgments do not establish the enduring character of an entire place. Test whether weak geographic links and shared evidence add value beyond baselines.

