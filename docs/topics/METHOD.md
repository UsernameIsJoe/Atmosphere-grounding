# Method and research assumptions

Updated December 19, 2026 (America/New_York).

[Today's development](../../references/design_history/2026-12-19.md) · [Status](../STATUS.md) · [Architecture](MODEL_ARCHITECTURE.md) · [Review processing](REVIEW_PROCESSING.md)

## Unit and association

The association and final prediction unit is a constructed local location containing multiple images and reviews. It is not a Place Pulse city ID, a single image record or automatically one Google establishment. Geography constrains membership; descriptive image attributes/text evidence can assess coherence. The [boundary algorithm and radius](LOCATION_GROUPING.md) remain open. Do not use emotion labels or prediction agreement to construct favorable boundaries.

No individual segment–image pair is assumed. Keep review/image identities, source membership and overlap so correlated observations do not become apparently independent examples.

## Current input premise

**Images and reviews remain available during training and final inference.** This supersedes the December 7–8 requirement to remove reviews after training.

| Representation | Meaning |
|---|---|
| Image attribute vector | Measured entities/content, properties/amounts, relationships and overall structure; geometry, optional depth and appearance are distinct sources |
| Location attribute and CLIP representatives | Descriptive and broad learned visual information formed before emotion prediction |
| Original-review embeddings | Original relevant wording with context retained |
| Linked-statement embeddings | Supported environmental evidence, activity/experience, atmosphere/personal emotion and their stated relationships/conditions |
| Descriptor membership where needed | Explicit correspondence to attribute groups for the conditioned candidate, not inferred from one undifferentiated embedding |

The two text representations are proposals. Original wording protects information omitted by the schema; linked statements make selected relationships more explicit. Neither guarantees predictive benefit or correct interpretation. Fixed six-emotion scores, element counts and emotion-observation flags are not mandatory inputs. Real measurement/input missingness still needs explicit handling.

The [shared descriptor catalogue](SHARED_DIMENSIONS.md) organizes a bridge, not an exhaustive information bottleneck. Matching meanings do not make text claims and image measurements numerically interchangeable. Preserve statements such as absence, uncertainty and conditional experience without converting unmentioned information to measured zero.

## Emotion and evidence roles

A scene described as lively is not proof that the reviewer feels happy. Personal feelings, perceived atmosphere and descriptions of environmental conditions are distinguishable. Keep only relationships supported by the text; explicitly stated causes are reported explanations, not established causal effects.

Reviews and LLM outputs are predictive observations. Place Pulse human comparisons or ratings traced to those votes remain the only adopted emotion targets. More emotional language can be used as input without declaring it ground truth or adding automatically validated outputs.

Earlier E/T is historical. Existing gate/extraction/probability/embedding experiments are component evidence, not validation of the new representation. Source offsets, quotes and original review context remain important for auditing.

## Training candidates

1. **Compact fusion MLP:** normalize/project the visual and two review representations, concatenate, and train a small location predictor. Recommended first candidate.
2. **Attribute-conditioned fusion:** add explicit interaction between descriptor-linked statements and corresponding visual attribute features, retaining CLIP and broader review inputs. Proposed bridge experiment.

Start with frozen pretrained encoders and small trainable modules as a data-conscious proposal. Individual-image Place Pulse learning can initialize visual features before location learning. Image and location output mappings need not be identical; do not force incompatible summaries into a shared schema. Detailed choices remain open in the [architecture](MODEL_ARCHITECTURE.md).

A projection is a trainable numerical vector conversion. A fixed precomputed CLIP/text vector does not train its encoder; it can still feed trainable projections/MLPs.

## Place Pulse and validation

The initial output order is safe, lively, beautiful, wealthy, boring and depressing. These are separate comparative perception dimensions, not six exclusive classes or absolute intensity probabilities. Missing dimensions stay masked.

Assume a workable conversion from human comparisons to image vectors for the architecture discussion. The [100-image preparation pilot](../../project_plan/P3_targets/evidence/pilot_2026-12-07/README.md) demonstrates reproducible processing with uncertainty/missingness, not a final split benchmark or matched location cohort. Rating robustness, split-aware fitting and location target construction remain open.

Place Pulse supplies proposed training supervision and independent held-out evaluation partitions. A location target summarizes the selected rated views; it does not validate every lived experience or all conditions described in reviews. Never give a whole-location target to each constituent image.

Keep overlapping locations, shared review-bearing establishments, duplicates and correlated nearby observations together across splits. Claim geographic transfer only with suitable geographic holdouts. Prevent held-out human judgments from influencing training target fitting or model selection under the chosen protocol.

## What the research must establish

- The image/review collections share enough relevant spatial meaning for learning.
- Reviews improve on matched visual-only and review-only comparisons.
- Linked statements add value beyond original-review embeddings where retained.
- Attribute-conditioned interactions and actual evidence–experience links contribute beyond marginal information or extra model capacity.
- Performance and stability transfer across held-out places and source selections, while preserving genuine local variation.

The larger [human-grounded emotion-expansion ambition](../../references/P11_P12/REVIEW_VALIDATION_AND_EMOTION_EXPANSION.md) remains. New output emotions need their own learning signal and independent reference; accuracy on six dimensions cannot validate a seventh. No causal environmental effects, calibrated absolute intensity or successful end-to-end model are currently established.
