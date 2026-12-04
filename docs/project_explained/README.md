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

### 3B — How do we decide which images and reviews belong to the same location?

The input is the nearby Place Pulse images and eligible Google reviews collected in 3A. We need to decide how large each training location should be and which data belong inside it.

```mermaid
flowchart TB
 C["Nearby Place Pulse images and Google reviews"] --> F["Option 1: Group within a fixed radius"]
 C --> S["Option 2: Start with a radius around a map point"]
 C --> K["Option 3: Divide the area into groups of neighbouring points"]
 S --> R["Compare physical qualities of nearby places"]
 D["Text evidence and image attribute vectors"] --> R
 R --> A["Expand, shrink or split the area"]
 F --> Q["Check for enough images and reviews from a coherent local setting"]
 A --> Q
 K --> Q
 Q --> L["Defined location with its own image and review collections"]
```

For example, start with a 500 m radius. If it includes both a quiet park and a busy commercial street, descriptive differences may suggest splitting it. If similar streets continue beyond the radius, consider expanding it. Boundaries may be irregular or overlapping. Respect physical barriers and a maximum extent.

| Candidate method | What it does |
|---|---|
| Fixed distance | Uses a constant radius around a map point |
| Seeded region growing | Starts at a map point and expands toward nearby areas with similar physical qualities; pruning or splitting is a proposed adaptation |
| SKATER | Divides neighbouring points into groups with similar descriptive attributes |
| Max-p | Forms neighbouring groups with enough data while favoring similar descriptive attributes |

The 500 m radius is illustrative. No method has been selected.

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

### 4A — Text extraction

```mermaid
flowchart TB
 R["Reviews"] --> S["Segments + context"] --> G["Eligibility gate"]
 G --> E["Evidence vector"]
 G --> P["Perception vector"]
 G --> W["Relevance / representativeness"]
```

Text retains source spans and stated conditions. Relevance is a candidate weighting signal, not proof of visual correspondence.

### 4B — Image attribute construction

```mermaid
flowchart TD
 A["Original image"] --> B["Content acquisition"]
 B --> C["Object classes + bounding boxes + masks"]
 A --> D["Optional depth estimation"]
 D --> E["Spatial information"]
 C --> E
 E --> F["Properties and amounts"]
 F --> G["Relationships"]
 F --> H["Overall spatial structure"]
 F --> I["Image attribute vector"]
 G --> I
 H --> I
```

Identify objects and regions first, then measure their properties and amounts. These measurements support relationship and overall spatial structure analysis. All three descriptor families contribute to the final attribute vector.

| Descriptor family | Examples |
|---|---|
| Properties and amounts | Count, coverage, apparent size, size variation, shape |
| Relationships | Distribution, clustering, cluster count, spacing, alignment, relative depth |
| Overall spatial structure | Openness, enclosure, continuity, spatial balance |

Object identities are retained as the references for entity-specific attributes and content dimensions. Reuse analytical operations across object classes rather than inventing separate procedures for each. Depth is optional and supports approximate spatial relationships, not necessarily metric distances. The diagram expresses the conceptual dependency between descriptor families; individual formulas and extractors remain open.

See [shared evidence and attribute design](../SHARED_DIMENSIONS.md) for details.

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
 subgraph Support["Optional support / backup route"]
 CI["Place image collection"] --> CL["CLIP image encoder"] --> CP["Aggregated CLIP embeddings"] --> CM["CLIP-based perception model"]
 CM --> CY["Predicted place perception"]
 end
 CY -. compare with review-derived target .-> T
 CM -. candidate support or alternative .-> M
 classDef optional fill:#e8e8e8,stroke:#888,stroke-dasharray:5 4,color:#333
 class CI,CL,CP,CM,CY optional
```

The explicit-attribute route remains the main illustrated approach. The dashed CLIP branch is a candidate support or backup: encode images, aggregate embeddings by location and learn from the same review-derived perception supervision. Its predictions can be compared with the main route. The dashed connection denotes a possible supporting role, not an established fusion mechanism or transfer of parameters. No hybrid architecture has been selected. Training uses place-level supervision; transfer to individual images must be tested separately. No new review is required at intended inference.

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

