# Review validation and expansion beyond human-annotated emotions

Discussion recorded December 8, 2026 (America/New_York).

[Current guide](../../docs/README.md) · [Topic index](../../docs/topics/README.md) · [Current architecture](../../docs/topics/MODEL_ARCHITECTURE.md) · [Attribute/evidence definitions](../../docs/topics/SHARED_DIMENSIONS.md) · [Completed experiments](../EXPERIMENT_CATALOG.md) · [Checklist](../PROJECT_CHECKLIST_2026-12-29.md)

**December 19 scope update:** [today's development](../design_history/2026-12-19.md) supersedes the review-free inference premise and C schedule described below. Reviews now remain final inputs; [review processing](../../docs/topics/REVIEW_PROCESSING.md) and [architecture](../../docs/topics/MODEL_ARCHITECTURE.md) own the current candidates. This December 8 discussion retains the larger expansion ambition and historical proposals. It records no new result.

**Status:** discussion record and proposed research program. The research ambition is clarified; the extension's training method, validation protocol, additional categories and experimental schedule are not finalized. This records no new training or validation result. The six-dimension C architecture was the working candidate at this discussion date; the December 19 candidates now supersede its review-free premise.

**Later planning clarification, December 19:** the [execution plan](../../project_plan/ROADMAP.md) keeps the current multimodal model and prepares optional image-only transfer and category expansion as later branches. New human annotation/validation is off the table; earlier human-supervised adaptation proposals here are historical, not the active work program. See [extension protocol and claim limits](../../project_plan/LONG_TERM_EXTENSIONS.md).

## Read this conclusion first

The larger ambition is to **start from a model grounded in human-annotated perceptions, extend its emotional coverage through location-associated review evidence, and independently validate predictions for emotions absent from the original human dataset**.

The contribution being investigated is the grounding-and-extension method and its demonstrated benefit. It is not merely a larger category list. The original human labels do not automatically validate the additional categories. A key comparison is whether human-grounded training improves the additional emotion predictions over a comparable model trained on review-derived information alone, while preserving performance on the original dimensions.

## 1. Foundation carried forward

Location is the association and intended final prediction unit. A defined local location contains multiple images and reviews; no individual review–image pairing is manufactured. Local boundaries and the usable matched cohort remain open.

| Representation | Source and role |
|---|---|
| Image attribute vector | Measured entities/content, properties/amounts, relationships and overall structure within an image |
| Representative location attribute vector | Aggregation of image attributes before location emotion prediction, retaining coverage, variation and missingness |
| CLIP image and representative location vectors | Complementary visual information beyond the explicit attribute catalogue; location aggregation precedes prediction |
| Review evidence vector | Descriptive dimensions discussed in eligible text; stated conditions, source spans and linked emotion propositions remain attached |
| Review emotion vector | Reported perceptions interpreted by the LLM; supporting observations whose reliability must be evaluated |
| Place Pulse image and representative location emotion vectors | Human-comparison-derived targets for the image and selected rated-view collection respectively, with uncertainty and missingness |

Attributes create a descriptive bridge to text evidence rather than restrict all visual information the predictor can learn. Shared meanings do not imply identical numerical measurements. Preserve review membership, disagreement and the actual evidence–condition–emotion associations. E/T remains historical.

## 2. December 8 C and the then-unresolved role of reviews — superseded premise

The [December 8 C proposal](https://github.com/UsernameIsJoe/Atmosphere-grounding/blob/e15e64515361cf542b7be5c3564d330f49751966/docs/topics/MODEL_ARCHITECTURE.md) combined supporting individual-image training and location training through a shared MLP, with attributes and complementary CLIP information. Reviews supply optional linked evidence/emotion inputs during location training. Review-masked location batches train the intended visual-only inference route. All adopted emotion targets in this initial candidate are Place Pulse-derived.

A dimension-specific conditioning mechanism, inspired by FiLM, was proposed to let review evidence/conditions/emotions interact with the corresponding visual attribute groups before fusion with CLIP. It is a candidate to compare with simple concatenation, not a selected or validated mechanism. Its merit depends on what useful information reviews actually contribute.

The concern raised in discussion is substantive: if review vectors estimate exactly the same quantity as Place Pulse vectors, they act as competing target sources unless they add useful coverage, evidence structure or complementary information. If they measure different aspects of experience, simply forcing agreement can remove valuable information.

## 3. Two distinct validation problems

| Problem | Question | Suitable evidence |
|---|---|---|
| Interpretation and aggregation | Did the LLM correctly read the passage, attribute the emotion, preserve its direction and evidence, and summarize the eligible reviews? | Independent human annotations of text and review summaries under the project codebook |
| Relationship to visual perception | Can representative visual information predict those reported perceptions on unseen locations? | Held-out visual prediction evaluation and suitable independent human references for each perception claim |

An illustrative daytime image can look safe while a review describes fear at night. Disagreement can reflect context, populations, dates, spatial mismatch or extraction error. Neither agreement nor disagreement alone identifies the cause. Place Pulse is an adopted human reference for displayed-image perception, not automatic truth about every reported experience of a location.

Do not tune an extractor merely to make review emotions agree with Place Pulse. Correct interpretation of a review and successful visual prediction are different achievements. Human checking of extraction also does not establish a numerical emotion-intensity scale.

## 4. Three complementary routes discussed

### Route 1: expand beyond the original human labels

Use the human-derived Place Pulse task to establish an initial representation, then investigate review-supported learning of additional emotions in the same model. The aim is validated extension beyond the human dataset's annotation coverage. New output dimensions need their own learning signal and evaluation; six-dimensional performance cannot validate a seventh dimension.

Candidate emotions should have enough eligible review evidence, distinguishable definitions and plausible visual grounding. Calm and inviting are possible starting candidates because of earlier component work, not newly selected outputs or independently validated categories. Personal history or context may make some reported emotions poorly predictable from images.

Compare human-grounded extension against a review-only model and a matched initialization without Place Pulse-specific training. Keep the same CLIP starting point, data and tuning budget where possible. Evaluate new emotions independently and check retention of the original six.

Using review-derived emotions as weak training targets would be a separately specified experimental extension, not an assertion that LLM outputs became human ground truth.

### Route 2: validate and improve the review extractor

Create independent, codebook-aligned references for passage interpretation, source attribution and aggregation. Preserve uncertainty and human disagreement. Keep an untouched test set separate by review/location from development and any fine-tuning data; initial human judgments should be made without LLM suggestions.

Compare existing prompted extraction with extraction fine-tuned on corrected training examples. This could produce a reusable extractor, but transfer to new emotion definitions, locations or contexts requires separate evaluation. More models, repeated outputs, valid quotes and softened probabilities do not substitute for semantic validation.

### Route 3: compare separately trained perception models

On a usable matched location cohort, train comparable MLPs with the same representative attributes and CLIP inputs, geographic splits and capacity: one predicts Place Pulse-derived targets; another predicts review-derived targets explicitly treated as weak labels. Do not supply the review model with the emotion vector it is being trained to predict.

Compare each model against held-out Place Pulse references and independently human-checked review profiles where available. Define source-specific score meanings and training-only normalization; use rank comparisons where appropriate rather than subtracting incompatible raw scores.

| Possible result | Interpretation to investigate |
|---|---|
| Each model better predicts its own independent reference | The sources may measure distinct aspects of perception |
| Review-trained model also predicts Place Pulse well | Review information may transfer to visual perception |
| Review-trained model performs poorly on both references | Investigate extraction, aggregation, association quality, sample size and visual predictability |
| Models disagree | Select cases for contextual and error analysis; disagreement does not identify which source is correct |

Compare the two observed label systems before fitting complex models. Separately adding evidence conditioning and combined C can then test whether the bridge and joint training help. The separate-model comparison is a proposal, not an executed experiment.

## 5. Existing findings constrain the next work

Read [T04–T10 and the full linked reports](../EXPERIMENT_CATALOG.md) before proposing new model searches or weighting rules. Capacity/context, directional extraction, repeatability, mapping/order, cache effects, Gemma softening, five decision models and segment representativeness were already investigated.

- [Directional pilot](../../archive/pre_milestone_2026-11-30/research_audit/stage1a_v05_directional_live_2026-11-16/README.md): exact quotes and repeatable claims still included personal-event attribution errors such as K01. These were development cases.
- [Gemma usefulness check](../../archive/pre_milestone_2026-11-30/research_audit/stage1a_probability_formats_12_2026-11-23/GEMMA_SIGNAL_EVALUATION.md): no robust calibrated reliability weighting was established; provisional reference conflicts limit the conclusion.
- Topic representativeness is separate from emotional correctness and visual correspondence. Native support/opposition/neither/both probabilities are not calibrated emotion intensities. Neither is not automatically neutrality, and both is not generic uncertainty.

The research bottleneck is establishing interpretation quality and the information each source contributes, not restarting completed probability or model-capacity studies.

## 6. Conclusions and remaining decisions

| Status | What this discussion records |
|---|---|
| Established design foundation | Location association; attributes bridging to evidence; complementary CLIP; visual aggregation before final location prediction |
| Clarified larger ambition | Human-annotated foundation → review-supported extension → independent validation beyond the original labeled categories |
| Historical December 8 candidate | Six-dimensional C with review-free inference; superseded by December 19 image-plus-review input candidates |
| Proposed research routes | Extractor validation/improvement, separate-model comparison and emotion expansion; these can form one research program |
| Suggested sequence | Establish interpretation quality, compare source-specific learning, then investigate expansion; this is a recommendation, not a finalized schedule |
| Still open | Matched cohort and boundaries, additional categories, target scales, weak-supervision method, references, splits, loss/fusion and acceptance criteria |

The [100-image Place Pulse preparation pilot](../../project_plan/P3_targets/evidence/pilot_2026-12-07/README.md) produced 86 complete and 14 partial vectors. It did not construct the matched location–review cohort, extract image attributes/CLIP vectors, train the MLP or validate additional emotions.

## Research sources discussed

These support component methods, not the exact proposed combination:

- [Alizadeh et al., open-source LLM annotation and fine-tuning](https://doi.org/10.1007/s42001-024-00345-9): task-specific human-supervised adaptation; not validation of our emotion extractor.
- [Pangakis and Wolken, 2024](https://aclanthology.org/2024.nlpcss-1.9/): train with LLM-generated surrogate labels and evaluate against separate human references.
- [Schroeder et al., 2025](https://aclanthology.org/2025.findings-acl.1323/): LLM suggestions can influence human annotation and inflate apparent model agreement.
- [FiLM](https://arxiv.org/abs/1709.07871): feature conditioning as a candidate mechanism for review–attribute interaction.
- [Fu et al., R-ECoT authors' summary](https://sekilab.csis.u-tokyo.ac.jp/news/2026/6886): human-validated comment-derived emotions used as weak supervision. Our reading did not retrieve the full methods or supplements; exact annotation and robustness procedures remain unverified.

