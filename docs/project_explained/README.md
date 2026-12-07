# Current project diagrams

Updated December 7, 2026. [Reading guide](../README.md) · [Model specification](../topics/MODEL_ARCHITECTURE.md) · [Vector definitions](../topics/SHARED_DIMENSIONS.md)

These diagrams describe the combined C proposal, not a trained model. Local boundaries, exact vector schemas, pooling, CLIP configuration and losses remain to be specified.

## Location association and representations

A defined local location contains many images and many reviews. Membership supplies weak association; no individual review–image pairing is manufactured. Place Pulse city IDs do not define these local locations.

| Representation | Comes from | Meaning and role |
|---|---|---|
| Image attribute vector | Entities/regions, then measured properties/amounts, relationships and overall structure | Explicit descriptive visual information |
| CLIP image vector | CLIP image encoder | Complementary visual information beyond the attribute catalogue |
| Representative location attribute vector | Aggregate image attributes within the location | Descriptive location input; preserve variation, coverage and masks |
| Representative location CLIP vector | Aggregate CLIP vectors of the same selected images | Complementary location input |
| Review evidence vector | LLM interpretation of eligible passages | Descriptive dimensions discussed, with stated conditions and source spans retained |
| Review emotion vector | LLM interpretation of reported perceptions | Supporting observations linked to the relevant evidence and conditions; never an adopted target |
| Place Pulse image emotion vector | Statistical processing of human comparisons | Image training target, with uncertainty and missingness |
| Representative location Place Pulse emotion vector | Defined aggregation of rated views in the location | Location target for those views; does not establish every experience of the whole place |

Attributes and evidence share descriptive meanings, not necessarily numeric scales. Preserve review membership and which emotion proposition accompanies which stated condition. Do not form every possible evidence–emotion combination. Attributes are a bridge to reviews, not a restriction on everything the visual model learns.

## Location training with complementary CLIP information

```mermaid
flowchart TD
 I["Location image collection"] --> A["Image attributes"]
 I --> C["CLIP image vectors"]
 A --> AR["Representative location attributes"]
 C --> CR["Representative location CLIP vector"]
 R["Location reviews"] --> T["Linked evidence, conditions and emotion observations"]
 T --> TR["Representative review inputs with masks"]
 AR --> J["Join visual and optional review inputs"]
 CR --> J
 TR --> J
 J --> M["Shared MLP and location output layers"]
 M --> P["Predicted location emotion vector"]
 H["Human Place Pulse comparisons"] --> Y["Image ratings then location target aggregation"]
 P --> L["Emotion loss against Place Pulse target only"]
 Y --> L
 L -. update trainable components .-> M
```

Train location batches both with review inputs and with those inputs masked. Both use the same human-derived location targets. Masking trains the intended review-free prediction route; it does not guarantee that review information transfers. Compare against the same attribute-plus-CLIP model trained without reviews.

Concatenation after separate normalization/projection is a first fusion candidate. A frozen CLIP encoder is a first implementation candidate; fine-tuning requires an explicit gradient path and a separate comparison. No ordinary CLIP contrastive loss or exact image–review pairing is assumed here.

## Supporting image training

```mermaid
flowchart TD
 I["One Place Pulse image"] --> A["Image attribute vector"]
 I --> C["CLIP vector of this image"]
 A --> J["Compatible visual slots; review slots masked"]
 C --> J
 J --> M["Same shared MLP; candidate image output layers"]
 M --> P["Predicted image emotion vector"]
 Y["This image's human-derived Place Pulse vector"] --> L["Masked image emotion loss"]
 P --> L
 L -. update shared MLP and image output layers .-> M
```

Image training is supporting; final inference remains location-based. Image labels belong to their own images. Never copy the whole location target onto every image. Compatible schemas or explicit adapters are needed for image and location inputs; output-layer sharing remains a comparison. Image and location losses reuse human annotations and must not be counted as independent labels.

## Intended location inference

```mermaid
flowchart TD
 I["Images of a new defined location"] --> A["Compute image attributes"]
 I --> C["Compute CLIP image vectors"]
 A --> AR["Representative location attribute vector"]
 C --> CR["Representative location CLIP vector"]
 AR --> J["Join visual inputs; review slots masked"]
 CR --> J
 J --> M["Trained MLP and location output layers"]
 M --> Y["Location emotion vector"]
```

Construct location representatives before emotion prediction. Averaging predicted image emotions is not this inference route. No new reviews are required. Outputs are safe, lively, beautiful, wealthy, boring and depressing: six separate dimensions, not probabilities summing to one.

## Evaluation and present progress

Evaluate review-free location predictions against geographically held-out human-derived targets. Keep overlapping locations, shared establishments and nearby correlated images together across splits. Compare attributes alone, CLIP alone, combined visual inputs, and added linked review inputs. Shuffle location associations and disrupt evidence–emotion links to test whether the intended bridge helps. Measure sensitivity to sampled views while preserving meaningful local differences.

The [100-image rating preparation pilot](../../evidence/placepulse/pilot_2026-12-07/README.md) is complete: 86 fully observed and 14 partial vectors. Local review/image cohorts, attribute/CLIP extraction and end-to-end model training have not been executed. The [completed LLM experiments](../experiments/README.md) remain relevant evidence; they do not validate this combined architecture.
