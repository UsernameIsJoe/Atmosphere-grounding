# Location-based emotion grounding and Place Pulse: project milestone

Date: November 30, 2026

Current navigation: [Overview](../README.md) · [Status](STATUS.md) · [Key experiments](EXPERIMENTS.md) · [Method](METHOD.md)

## Start here: what this project is about

Why does one street feel safe or lively while another feels boring or depressing? This project investigates whether a model can learn relationships between a place’s visible features and how people describe experiencing that place. The intended use is to predict a perception profile from visual information, without needing new reviews when making a prediction.

Photographs show physical features, while reviews contain accounts of experience. They offer different, incomplete observations: a review may describe the whole visit, while a photograph shows one view. We therefore organize the data around a **local place**, such as a defined street segment or public space. The exact boundaries remain to be decided.

### How the proposed system works

1. **Describe the text.** Split each review into meaningful passages. Record which physical features each passage discusses, which perceptions it expresses, and how relevant it is to the place. Retain the original wording and context so interpretations can be checked.
2. **Describe the images.** Measure visible features using the same descriptive categories as the text—for example, vegetation, buildings or people. These measurements are the proposed image attributes.
3. **Build place profiles.** Combine the passages and images associated with each place into representative summaries. Preserve which features are associated with which perceptions, along with missing information and disagreement.
4. **Learn across places.** Train a model to predict the review-derived perception profile from the visual profile. At prediction time, provide visual attributes and obtain predicted perceptions. A second candidate uses CLIP, an existing image–text model, to learn visual representations from image collections under the same place-level supervision.

A **vector** here simply means a list of scores, one for each defined category. The descriptive categories say *what is present or discussed*; the perception categories say *how the place is perceived*. The provisional perception categories are **safe, lively, beautiful, wealthy, boring and depressing**. They are separate dimensions, rather than mutually exclusive labels. “Wealthy,” for example, refers to perceived appearance, not measured resident income.

### Why the images and reviews do not need exact pairs

An image and a review belong together because they concern the same place; we do not assume that a particular sentence describes a particular photograph. This is what **weak pairing** means. For example, reviews might discuss a tree-lined street across several visits, while its images show different portions of that street. Combining observations could provide a broader account than any one observation. Whether the collections actually share enough information to improve prediction must be tested.

### What Place Pulse contributes—and what it cannot establish alone

Place Pulse is a street-image dataset with coordinates and human judgments. Participants compared two displayed images on questions such as which looks safer. We propose to use its images, associate reviews with local places around their coordinates, and use its human comparisons as an external reference for evaluating predictions. Converting comparisons into suitable statistical targets requires a defined method; existing precedents make this a tractable methodological task.

The central limitation is **the difference between judging an image and judging a place**. Place Pulse tells us how people perceived a displayed view. Our review profiles aim to summarize experiences of a broader place. Agreement with Place Pulse would support visual-perception prediction, but would not by itself prove that we have captured the place’s complete or enduring character. Reviews interpreted by a language model are also imperfect supervision, not human-verified emotion labels.

### Where the project stands at this milestone

Earlier experiments investigated review filtering, text interpretation, model-output stability and ways to summarize review passages. The Place Pulse release structure and rating provenance have also been checked. **The newly associated review–Place Pulse dataset and the complete prediction model have not yet been built or validated.** The attribute-based and CLIP-based routes remain candidates. The next research step is to construct a small, defensible place-linked dataset and test whether the proposed relationships hold on unseen places using independent human judgments.

The rest of this milestone records the agreed direction, representation choices, evidence and unresolved decisions in greater detail.

> **Release structure verified (November 30):** [Actual files, joins, human-vote score replay and methodological assessment](../evidence/placepulse/README.md). Place Pulse's place_id identifies a city; local site groups and review associations must be constructed. The checked score table is largely reproducible from exported human votes; direct human judgments, derived ratings and model-synthetic scores must remain distinct.

**Status:** Current project direction, reconciled with prior discussions and repository records. The Place Pulse category choice is provisional ("for now"). This records the research direction. The separately linked Place Pulse release audit verifies data structure and rating provenance; no end-to-end perception model has been trained. Detailed implementation choices are deferred.

## 1. The conclusion being recorded

Use **location as the base unit** to learn how descriptive visual attributes relate to emotional/perceptual character reported in text. Each location contains multiple review segments and available images. Their association is weak and established through location identity.

The intended representation brings together multiple observations of a location across descriptions, views and potentially times. The aim is a representative account of the location's perceived character. Whether the resulting representation is stable across time or viewpoints remains an empirical question.

The explicit-attribute candidate prediction route is:

**Input attribute vector → learned model → emotion/perception vector.**

The researcher also retained a CLIP image-encoder route as a candidate secondary training aid or potential primary approach, depending on comparative results; see Section 8.

Images supply the descriptive attributes. Reviews supply emotional supervision during learning; new reviews are not required for the intended prediction route.

## 2. Representation carried forward

| Unit | Representation and role |
|---|---|
| Review segment | Evidence-type/category vector, emotion vector and relevance/representativeness score, retaining source and review context. |
| Review | A collection of segments from one reviewer record. |
| Image | Descriptive attribute vector organized by the same evidence/attribute dimensions used for text. |
| Location | Representative text profiles retaining evidence–emotion associations, and a representative visual attribute profile, obtained from its collections. |
| Learned model | Learns attribute-to-emotion relationships across locations, using the shared evidence/attribute structure to organize the supervision. |

The **evidence/attribute dimensions** and the **emotion dimensions** have different roles. The first describe what is present or discussed; the second describe the emotional/perceptual target. Using Place Pulse's six targets does not make them the evidence-category catalogue.

The shared catalogue aligns category meanings between text evidence and image attributes. Exact numerical comparability, score scales, profile construction, aggregation, weighting and training objectives remain unspecified.

The evidence-type/category vector replaces the earlier E/T scheme. E/T is a superseded representation, not an additional field in the current method. Category membership, target eligibility, relevance and visual correspondence remain separate concerns. The prior service/waitress exclusion is not reopened by this milestone.

## 3. What changes with Place Pulse

| Aspect | Earlier direction | November 30 direction |
|---|---|---|
| Image collection | Google place photographs | Place Pulse imagery for the proposed paired dataset |
| Text collection | Reviews associated with Google places | Retrieve location-associated reviews using Place Pulse image coordinates as the starting reference |
| Cross-modal association | Shared location, weak correspondence | Shared location, weak correspondence |
| Provisional emotion/perception targets | Previously proposed eleven-category catalogue; three-category experiments were a pilot | **Safe, lively, beautiful, wealthy, boring and depressing**, following Place Pulse |
| Human reference for verification | Needed beyond agreement with text-extraction models | Use Place Pulse human judgments as the proposed evaluation reference |

Place Pulse's imagery is itself sourced from Google Street View. The change concerns the image collection, its geographic anchors and its accompanying human judgments; it is not a claim of an independent underlying image provider.

Coordinates initiate location association. Defining the location unit and establishing its relationship to review-bearing places remain implementation questions.

The six-category choice is the current conceptual scope. Historical eleven-category configurations and calm/inviting/safe experiments remain historical records; this documentation does not claim that configurations or prompts have been migrated.

## 4. Why the image substitution preserves the research structure

The project has consistently used many reviews and many images associated by location. It has never depended on every review segment having a known corresponding photograph.

Replacing the image collection with Place Pulse therefore **does not inherently break the weakly paired structure**. Exact segment-to-image alignment may be investigated as a later refinement, but it is not a prerequisite for understanding the research proposal.

Variation across views, descriptions and times is part of the motivation for estimating a representative location profile. Weak association still needs empirical assessment; the substitution alone neither proves nor disproves its quality.

## 5. The validation gap explicitly retained

| Quantity | Unit being described |
|---|---|
| Intended learned representation | Perceived character of a location inferred across observations |
| Review-derived emotional supervision | Experiences reported in eligible location-associated text, interpreted by the text pipeline |
| Place Pulse human judgment | Perception of a particular displayed image, expressed through comparisons |

**The open issue is that our intended target is location-level, while the proposed human reference is image-conditioned.**

Place Pulse offers an external human reference for investigating whether the learned relationships agree with visual perceptions. Its labels are not automatically comprehensive ground truth for a location's broader character. A view samples part of the location, and the visible content and capture conditions influence its judgment.

This milestone identifies that gap; it does not resolve it by assuming that one image label represents every view, every review or the location as a whole.

Place Pulse's original observations are human pairwise comparisons. Continuous scores must be traced to their actual inputs: the checked release's ratings are largely reproducible from human votes, while the paper also describes model-generated synthetic rankings. These are different sources of labels. The [release verification](../evidence/placepulse/README.md#4-human-votes-estimated-ratings-and-synthetic-predictions) records the provenance check, sparse coverage and remaining export discrepancies. Review-extracted emotion scores remain weak supervision; human authorship of a review does not turn an LLM's interpretation into a human emotion annotation.

The role of Place Pulse judgments in training, model selection and final testing, along with any aggregation of image judgments, remains to be specified.

## 6. Relationship to previous work

- [Earlier research baseline](../archive/pre_milestone_2026-11-30/Discussions/current-research-baseline-2026-11.md), especially its shared-location dataset definition: establishes the two parallel branches and location as the association unit.
- [November 19 research discussion](../archive/pre_milestone_2026-11-30/Discussions/research-discussion-2026-11-19.md), Sections 2–4: records the evidence-vector revision, multi-category image attributes and the place-versus-image validation issue.
- [Shared-catalogue methodology](../archive/pre_milestone_2026-11-30/Discussions/shared-catalogue-cross-modal-methodology-2026-11-19.md), Sections 1, 5–7 and 12.4: details the representation and candidate learning methods. Those methods remain proposals.
- [November 23 follow-up](../archive/pre_milestone_2026-11-30/Discussions/research-discussion-2026-11-19.md#9-november-23-follow-up): distinguishes native emotion-decision probabilities, segment representativeness and evidence-category vectors.
- [November 24 embedding study](../archive/pre_milestone_2026-11-30/research_audit/embedding_representativeness_2026-11-24/README.md): investigates segment-to-review representativeness as a potential aggregation weight. It does not establish image correspondence or validate the full emotion model.
- [Original Place Pulse 2.0 paper](https://arxiv.org/abs/1608.01769): source for its six perception dimensions, Street View imagery and human pairwise comparison protocol.

The current milestone develops the established location-based design by adding a concrete human reference dataset and provisionally adopting its target categories. It is not a newly adopted requirement for direct image–text pairs.

## 7. Decisions deferred

The researcher explicitly deferred details. No final choice is recorded here for location boundaries, temporal handling, review association, shared catalogue, extractors, score meanings, representativeness weighting, pooling, matching, model architecture, training loss or evaluation protocol. Data access, image provenance and permitted reuse also remain implementation questions.

The milestone fixes the conceptual direction and keeps the location-versus-image validation issue visible for the next discussion.

## 8. Retained candidate: CLIP with place-level supervision

**Researcher decision:** Keep the CLIP idea for later investigation. It may serve as a secondary training aid, or become the primary approach if it performs better. No final architecture or combination method is selected.

| Candidate route | Representation | Current role |
|---|---|---|
| Explicit attributes | Measured image attributes aggregated into a place profile, followed by emotion prediction | Existing interpretable candidate |
| CLIP image encoder | Image representations aggregated at place level, followed by emotion prediction | Retained candidate secondary aid or potential primary approach |

The researcher's concern about strong pairs is twofold: producing reliable review–image correspondences would require a difficult additional pipeline, and supervision tied to individual observations would not directly express the desired collective place target.

The retained CLIP proposal therefore uses **place-level supervision**: encode the available images of a place, aggregate their representations, predict the place emotion profile and compare that prediction with the review-derived place target. That loss could optionally update the image encoder as well as the aggregation and prediction components. This is a proposed architecture, not an executed experiment.

This route does not require creating individual image–review pairs or assigning the full place emotion profile as the label for every image. Individual images remain inputs; supervision is attached to their collection. It does not automatically ensure that every view contributes equally or establish valid individual-image scores.

CLIP tuning is not an automatic addition to a pipeline of precomputed fixed attribute vectors: it requires a trainable visual component. A learned CLIP representation also does not automatically preserve the explicit attribute route's interpretable dimensions or attribute-vector input interface.

Keep both candidates within the location-based research framework. The choice of a secondary training mechanism, hybrid design or primary route remains contingent on meaningful comparisons using compatible data, targets and independent human evaluation. No new training, prompt change or production configuration change is adopted by this record.
