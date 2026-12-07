# Method and research assumptions

[Overview](../../README.md) · [Milestone](../milestones/2026-11-30.md) · [Current status](../STATUS.md).

See the [location-grouping discussion and references](LOCATION_GROUPING.md) for the adaptive spatial-boundary proposal and algorithm candidates. No grouping method or radius is selected.

The [shared evidence/attribute design](SHARED_DIMENSIONS.md) retains the entity inventory and derives properties/amounts, relationships and overall structure through reusable operations on detected regions and entity sets. Geometry, optional depth and image appearance supply different measurements. Text evidence uses the same descriptor meanings, with stated conditions and missingness preserved. Individual dimensions and extractors remain to be validated.

## Unit and representations

The location is the association and learning unit. It contains review segments and available images. These collections need shared spatial meaning, without requiring every segment to match a particular photograph.

| Unit | Information to retain |
|---|---|
| Segment | Original span/context; evidence-category vector; perception vector; relevance/representativeness; eligibility, missingness and source traceability |
| Review | Membership of its segments, so segmentation does not create extra independent reviewers |
| Image | Descriptive attributes and their scene context; optionally a learned visual representation |
| Place | Representative profiles of its text and image collections, with evidence–emotion associations, coverage and disagreement retained |

The evidence-category vector replaces the earlier E/T representation. E/T is not an additional annotation axis or training requirement in the current method. Source traceability means retaining the original review, passage and offsets so an interpretation can be checked.

The evidence/attribute catalogue organizes the relationship between modalities. Its entries are not the six perception dimensions, confidence scores or causal contributions. Matching category names does not make text mention scores and visible measurements numerically interchangeable.

Representative profiles need not be one undifferentiated mean. The earlier category-conditioned profile proposal remains relevant, but exact weights, pooling and targets are unselected. Unmentioned perceptions stay missing; out-of-scope service appraisal can retain people metadata while contributing zero eligibility.

## Candidate learning routes

| Route | Place-level learning | Inference implications |
|---|---|---|
| Explicit attributes | Predict Place Pulse-grounded perception from representative location attributes; associated review evidence and emotion vectors are supporting training inputs, not ground-truth targets | Representative location attributes plus CLIP → location emotion vector without new reviews |
| CLIP image encoder | Encode available images and aggregate at location level, supplying complementary information alongside explicit attributes | Complementary input in the combined training/inference proposal; encoder training and fusion remain unselected |

CLIP is now favored as complementary visual information. Explicit attributes create the descriptive bridge to text evidence; they do not restrict all information the model may learn from images. No hybrid mechanism is selected. The retained proposal does not assign the full place target to every individual image and does not require strong image–review pairs.

If attributes are computed beforehand and fixed, training an attribute→perception model does not update CLIP. A trainable visual component would be needed. Place-level supervision also does not guarantee that every view contributes meaningfully or that individual-image predictions are valid.

Final intended inference uses a **representative location attribute vector together with a representative location CLIP vector**. Aggregate both before emotion prediction. Candidate C also uses individual-image training as a supporting objective. See the [current architecture discussion](MODEL_ARCHITECTURE.md). Review-derived emotions are supporting observations; they are not ground-truth emotion targets. Preserve meaningful local and cultural variation while testing robustness to image sampling.

## Role of Place Pulse

The six provisional outputs are safe, lively, beautiful, wealthy, boring and depressing. Treat them as separate perception dimensions. Human comparisons can be processed into statistical scores with uncertainty, or used directly for ranking-based learning/evaluation; precedents exist for both. For the current architecture discussion, assume a firm conversion to image emotion vectors; comparison processing is not the current design question.

The release's location IDs refer to street-view samples, and its place IDs refer to cities. Neither gives the intended local review/image grouping automatically. That grouping and a review crosswalk must be built. See the [verified release structure](../../evidence/placepulse/README.md).

The [December 7 preparation pilot](../../evidence/placepulse/pilot_2026-12-07/README.md) now exports 100 image vectors from a documented all-six human-vote replay, with uncertainty and missingness. It demonstrates a reproducible conversion, not a final choice of rating method or an independent benchmark. Location aggregation, rating robustness and split-aware fitting remain open.

Human comparisons, human-vote-derived statistical ratings and model-synthetic scores have different evidential roles. The independent evaluation reference must be traced to actual human judgments.

## What the experiments must establish

1. The constructed place collections share enough relevant information for cross-modal learning.
2. Genuine place associations and evidence categories add information beyond simple baselines and shuffled controls.
3. Review-supported learning improves review-free location predictions against geographically held-out Place Pulse-derived human targets.
4. Any claimed individual-image prediction is evaluated separately from predicting a place collection.
5. Any claim of stability across views/time is measured rather than inferred from aggregation alone.

Prevent the same local place, reused review-bearing establishment, duplicate coordinates or nearby correlated observations from appearing across evaluation splits. Use a city holdout when claiming geographic transfer. Do not interpret accuracy against the text pipeline as independent human validation.

## Scope of the contribution

The proposed contribution is learning visual perception from review-grounded place profiles through a shared evidence/attribute structure. Learning from weak collections has existing precedents. The combination and its usefulness in this setting remain research questions.

The project does not currently establish calibrated absolute emotion intensity or causal design effects. Existing pilots support component choices and expose failure modes; they do not validate the complete system.
