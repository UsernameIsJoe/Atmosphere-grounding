# Shared evidence and image attributes — entities and derived descriptors

Updated December 19, 2026 (America/New_York). [Overview](../../README.md) · [Method](METHOD.md) · [Checklist](../../references/PROJECT_CHECKLIST_2026-12-29.md).

**December 19 development:** [reviews remain final inputs](../../references/design_history/2026-12-19.md). The [review-processing proposal](REVIEW_PROCESSING.md) uses original-text and linked-statement embeddings; this catalogue retains descriptor membership and stated conditions for an explicit bridge. Fixed counts and six-emotion slots are not mandatory review inputs. The descriptor inventory below remains a measurement proposal, not a newly validated extractor.

**Current design direction:** identify the visible entities and regions first, then apply reusable descriptive operations to their geometry, arrangement and appearance. The retained entity inventory is below. Properties/amounts, relationships and overall structure are derived from this common representation. Individual dimensions, formulas, thresholds and extractors still need definition and validation; no new pipeline is implemented by this document.

Execution and validation: [P5 descriptor preparation](../../project_plan/ROADMAP.md#p5--clip-and-attribute-preparation) and [data contracts](../../project_plan/DATA_AND_CODEBOOK.md). No new human-labeling campaign is required; earlier references below to human-checked audits apply only to already available compatible references or historical proposals. Automated geometry/stability checks do not establish semantic detection accuracy.

## 1. Retained entity and content inventory

| Entity/content dimension | Image-side observation | Qualifying text evidence |
|---|---|---|
| Vegetation presence | Visible vegetation | Trees, grass, planting mentioned |
| Water presence | Visible water body or feature | River, pond, fountain mentioned |
| Buildings/frontage | Visible buildings and façades | Buildings, façades, storefronts discussed |
| Pedestrian infrastructure | Paths, sidewalks, crossings | Walking routes or crossings discussed |
| Furnishings/amenities | Seating, playgrounds, facilities | Benches, equipment or facilities discussed |
| People presence | Visible people | People or groups mentioned |
| Vehicles presence | Visible vehicles | Cars, buses or bicycles mentioned |

These are semantic groups, not a claim that every group is one countable object class. Instance detections and semantic regions must remain distinguishable: a connected vegetation mask is not necessarily one tree. Retain finer labels, such as bench versus playground equipment, where the extractor supports them.

Whole-scene measurements also need background regions such as sky, ground and road alongside the inventory. Their role and final label mapping must be specified before extraction. Lighting remains outside the proposed core catalogue.

## 2. Common image representation

For each detected instance or labelled region, retain:

- Image ID, entity class and instance/region ID.
- Bounding box and segmentation mask where available.
- Detection/segmentation confidence and visibility limitations.
- Optional depth information and its validity.
- The original image region for appearance measurements such as material or condition.

Normalize image-plane coordinates and areas when comparing images. Retain the original measurements and image dimensions so normalization is auditable. Boxes contain background; masks are preferable for visible coverage and shape. Overlapping boxes must not be summed as though they were disjoint object areas.

## 3. Reusable descriptor bank

The four upper categories remain **entities/content**, **properties/amounts**, **relationships**, and **overall structure**. They organize a computation: entities supply the observations; reusable operations derive the other categories. In this design, relationships includes within-set distribution/grouping as well as relations between different entities.

| Upper category | Descriptor family | Candidate operations | Input level |
|---|---|---|---|
| Properties/amounts | Amount | Detected count; total visible mask coverage | Entity set |
| Properties/amounts | Size and shape | Apparent area; elongation; orientation | Individual region |
| Properties/amounts | Variation | Variation in apparent sizes, shapes and orientations | Entity set |
| Properties/amounts | Appearance | Material composition; texture; visible condition | Image pixels within regions; requires appearance extraction |
| Relationships | Distribution | Spread; concentration; alignment; edge-versus-centre placement | Entity set in image/scene context |
| Relationships | Grouping | Clustering tendency; cluster count; cluster sizes and separation | Entity set |
| Relationships | Spatial arrangement | Adjacency; separation; overlap; relative depth | Regions or pairs of entity sets |
| Overall structure | Scene configuration | Openness/enclosure proxies; continuity; spatial balance; dominant orientation; depth arrangement | Multiple entity/background sets across the scene |

The same operation can be applied to vegetation, buildings or other suitable sets without inventing an unrelated procedure for each entity. Every retained dimension still needs its entity reference: vegetation clustering and vehicle clustering are different dimensions even if they reuse a calculation. Selected cross-class and whole-scene descriptors provide additional context.

Choose meaningful entity–operation combinations. Do not automatically create every possible combination or assume that every image supports every operation. Geometry does not determine material or condition by itself. A geometric overlap does not automatically establish a physical or functional relationship.

### Optional depth

Depth estimates may support coarse near/middle/far arrangement, relative separation and structural layout. Define their normalization and uncertainty before comparing images. Relative depth does not automatically provide metric distances, actual building heights or perspective-corrected object sizes. Apparent size variation may reflect distance or occlusion rather than different physical sizes.

Compute region/set descriptors **within each image first**. Do not pool raw box coordinates, masks or uncalibrated depth values across photographs as though they shared one viewpoint. Representative location profiles aggregate the resulting descriptors later; their pooling method remains open.

## 4. Text evidence uses the same descriptive vocabulary

For each retained dimension, specify both an image measurement and a text-readable proposition. The LLM asks whether a passage provides evidence about that dimension and, if so, what condition it describes. It need not reconstruct a numerical image statistic from ordinary language.

| Shared dimension example | Image attribute candidate | Text evidence example |
|---|---|---|
| Vegetation amount | Visible vegetation coverage | Abundant, sparse, absent vegetation |
| Vegetation grouping | Defined clustering measures | Trees grouped in clusters or scattered |
| Vegetation alignment | Arrangement relative to a street/path | Two rows of trees line the avenue |
| Building size variation | Variation in apparent building-region sizes | A mixture of small buildings and towers |
| Pedestrian–vehicle separation | Arrangement of pedestrian/vehicle regions and relevant barriers | Separated routes, shared space or obstruction |

Examples are illustrative, not corpus excerpts or validated measurement definitions. “Several clusters” can support grouping and an approximate quantity without establishing an exact cluster count or clustering score. “Two rows of trees” requires identifying alignment relative to the street, not just counting trees. Tree alignment may require separate instances; it cannot always be recovered from one merged vegetation mask.

The evidence vector records **which dimensions are discussed**. Keep the stated condition/value attached to each dimension, together with its source span, review context and related emotion proposition. Membership alone would collapse scattered trees and continuous rows into identical records.

Shared dimension meanings do not make text and image values numerically interchangeable. Define whether text supports a qualitative state, direction, approximate amount or exact quantity; preserve unknowns instead of inventing precision.

### Interpretation rules

- Mention differs from value: “no trees” supplies vegetation evidence while describing absence.
- Unmentioned text attributes remain unknown. Detection failure or out-of-frame content is not confirmed place-level absence.
- Emotion is not descriptive evidence: “peaceful” does not establish low crowding, and “safe” does not establish traffic separation.
- Preserve which emotional proposition accompanies which description; do not attach every emotion to every mentioned dimension.
- Existing place-experience eligibility rules still apply. Service appraisal does not become eligible merely because its subject has an entity label.
- E/T remains superseded; it is not an additional current field.

## 5. Applicability and missingness

| Observation state | Meaning for derived outputs |
|---|---|
| No detected instances | Detected count is zero; spacing, size variation and grouping structure are not thereby observed. Absence still depends on detection and visibility quality. |
| One instance | Apparent size/shape may be measurable; between-instance size variation and spacing are undefined. |
| Multiple instances | Variation, distribution and grouping can be considered, subject to sufficient observations and defined algorithms. |
| A merged semantic region | Coverage and region geometry may be measurable; instance count and instance-size variation may not be. |
| Poor visibility or uncertain depth | Keep uncertainty/invalidity rather than converting it to a physical measurement. |
| No relevant text mention | Evidence about that dimension is unobserved; do not assign a zero environmental value. |

A fixed schema can retain a slot for each approved descriptor while its validity mask records whether a measurement exists. Statistics with insufficient observations must not silently become zero.

## 6. Next specification task

For each proposed dimension, record: entity reference, operation, input representation, formula/scale, minimum observations, validity rules, perspective/depth limitations, text proposition and permissible text conditions. Then audit a small set of real images and passages for both measurement quality and cross-modal meaning.

The design structure is recorded; individual dimensions are not frozen. Checklist items **T3** and **I1** remain open. No new inference, training, final model selection or location-aggregation rule is claimed.

## 7. Deferred validation of the evidence–attribute bridge

Recorded December 6, 2026 for later specification; no new attribute dimensions, formulas or tests are implemented here.

The aim is to establish whether correctly associated review evidence and emotion vectors improve location perception prediction beyond image attributes and undifferentiated review emotions. Matching input names or concatenating vectors is not evidence that the intended cross-modal bridge is learned.

| Later comparison or audit | Question |
|---|---|
| Image attribute representatives without review inputs | What can measured visual attributes predict alone? |
| Add representative review-derived emotion vectors without evidence associations | Does overall review emotion information help? |
| Add evidence vectors with stated conditions and associated emotions | Does the proposed descriptive structure add value? |
| Shuffle complete review information between locations | Does correct geographic association matter? |
| Disrupt evidence–emotion associations within locations while preserving marginal values, coverage and model capacity as far as possible | Do the actual associations matter beyond the amount of input information? |
| Audit human-checked text passages and location image collections | Do text propositions and image measurements refer to compatible physical qualities, conditions and spatial extents? |
| Mask a specific descriptor family or associated review inputs | Does the predictor use the proposed evidence connection? This is predictive sensitivity, not causal proof. |

Retain evidence membership, stated condition, linked emotion, source span, review membership, missingness and disagreement. Do not manufacture every evidence–emotion combination from co-occurrence or assume numeric equality of text and image measurements.

The current combined proposal uses representative location attributes and CLIP together with original-review and linked-statement information → predicted location emotion vector. Primary evaluation uses images and reviews, matching final inference. Review-free prediction is an optional comparison, not the deployment requirement. Construct representatives before emotion prediction. Assess view-sampling stability with repeated image subsets, while preserving genuine between-location and culturally contextual differences.

Location-associated reviews may supply cultural and experiential context; this is an intended contribution to test, not permission to use their emotions as ground truth. Reviewers cannot automatically be called local residents. Place Pulse remains the only emotion ground-truth source unless a separate method for validating other labels is explicitly proposed and accepted.

CLIP is included as complementary visual information in the [combined architecture](MODEL_ARCHITECTURE.md). Attributes provide the descriptive bridge to text evidence; they are not an exhaustive visual bottleneck. Evidence records retain dimension membership, stated conditions and linked review emotions as predictive inputs. Candidate 2 uses membership to route relevant statements to corresponding attribute features; a single pooled embedding alone does not establish that correspondence. Shared meanings do not imply equal numeric values or justify a direct attribute–evidence equality loss. Fusion and bridge benefit require controlled testing.

## Relationship to the larger research program

The [review-validation and emotion-expansion discussion](../../references/P11_P12/REVIEW_VALIDATION_AND_EMOTION_EXPANSION.md) carries forward these descriptive definitions. It distinguishes correct text interpretation from visual predictability and proposes testing whether the evidence–attribute bridge helps extend human-grounded learning into additional emotions. Dimension-specific conditioning is a candidate mechanism; neither this mechanism nor new emotion targets are finalized.

## References and precedents

- **Blaschke, T., et al. (2014).** Geographic Object-Based Image Analysis – Towards a new paradigm. *ISPRS Journal of Photogrammetry and Remote Sensing, 87*, 180–191. [DOI](https://doi.org/10.1016/j.isprsjprs.2013.09.014). Supports analyzing image objects through geometry, patterns and context. Remote-sensing precedent; our street-image/text adaptation remains to be tested.
- **scikit-image.** [Measure region properties](https://scikit-image.org/docs/stable/auto_examples/segmentation/plot_regionprops.html). Official implementation reference for region measurements such as centroid, orientation and shape. Availability of these operations does not validate their interpretation as place qualities.
- **Yang, J., Lu, J., Lee, S., Batra, D., & Parikh, D. (2018).** Graph R-CNN for Scene Graph Generation. *ECCV*, 670–685. [Paper and publication record](https://www.ecva.net/papers/eccv_2018/papers_ECCV/html/Jianwei_Yang_Graph_R-CNN_for_ECCV_2018_paper.php). Supports representing detected objects and relations with visual/contextual features; it does not establish that all relations are derivable from box geometry.

