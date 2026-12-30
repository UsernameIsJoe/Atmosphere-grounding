# Experiment and evaluation protocol

Established December 19, 2026. [Roadmap](ROADMAP.md) · [Data/codebook](DATA_AND_CODEBOOK.md) · [Extensions](LONG_TERM_EXTENSIONS.md) · [Templates](EXECUTION_REGISTER.md)

This is the minimum protocol to freeze before an interpretable run. It does not claim tests have been executed. Numerical settings below are initial planning defaults and must be recorded before observing evaluation outcomes.

## 1. Research questions and claim boundaries

| Question | Comparison / evidence | Unsupported shortcut |
|---|---|---|
| Do reviews add predictive information? | Matched multimodal versus visual-only and review-only | Treat more input dimensions as success |
| Do explicit attributes help beyond CLIP? | CLIP versus CLIP+attributes on identical sites | Assume naming a feature guarantees benefit |
| Does LLM structuring help? | Original text versus original+linked statements | Quote validity equals correct interpretation |
| Does the bridge contribute? | Conditioned versus simple fusion plus relation-disruption controls | Accuracy gain proves cross-modal reasoning |
| Does location learning reduce sampling sensitivity? | Defined representatives under resampling and held-view evaluation | Pooling automatically removes bias |
| Can reviews teach an image-only model? | Matched student with/without teacher against existing PP | Student mimics teacher on its training data |
| Can human grounding aid expansion? | Clean withheld-category simulation with matched weak information | A seventh output is validated by the original six |

Initial measurable task: predict PP-grounded perception of the selected sampled-view collection. A claim about personal feelings, general local populations, causal design effects, or absolute emotional intensity requires evidence not supplied by that task.

## 2. Partition and target rules

1. Define geographic envelopes and leakage components before tuning prompts, feature selectors or predictors. Include source reuse, duplicate coordinates/images/reviews, overlapping locations and nearby correlated observations. Geographic buffer size is a protocol parameter, not an assumed universal distance.
2. Prefer geographic outer test holdout with grouped development folds. If the corpus cannot support that, use grouped cross-validation and describe the narrower generalization claim. Do not pretend a few sites support city-level conclusions.
3. Partition human votes explicitly. Training target fitting must not consume a held-out image's judgments. A conservative initial rule excludes train/test-crossing vote edges from training and reserves within-evaluation comparisons for evaluation; report lost edges and graph connectivity. Do not quietly use globally fitted all-vote ratings.
4. Rank metrics within an evaluation partition can use its frozen human judgments without fitting the model. Separately fitted rating components can have incompatible offsets/scales: do not calculate cross-partition raw RMSE without a documented compatible scale. Report ties separately or use a preregistered tie-aware scoring rule.
5. Construct location targets from a fixed, auditable aggregation of selected rated views, per dimension with masks and coverage. No review-derived weights. Begin feature/target representatives with the same selected rated-view set; widen coverage only as a distinct comparison.
6. Fit scalers, imputers, feature selection, projection training and all supervised adapters on training partitions only. Unsupervised construction in held-out locations follows the already frozen deployment rule and may not use their labels.
7. In final testing, freeze model selection and target code. A test set inspected for redesign is no longer untouched for later confirmation. Record that fact and use a new release/outer partition for new confirmatory claims.

Overlapping views used both as inputs and sources of an evaluation location target define prediction of those sampled views; this is not evidence of unpictured-view generalization. Add disjoint-view evaluation where coverage permits. Report inability to do so instead of inventing views from duplicate coordinates.

## 3. First-model specification

Candidate 1 remains the initial full architecture: separately normalized visual/text blocks, small projections, concatenation, compact MLP and six separate outputs. Freeze image/text encoders initially. A regularized linear predictor establishes whether added nonlinearity helps. No six-class softmax; input-review emotion expressions are not labels.

**Starting objective proposal:** average squared standardized PP error over observed training targets, normalized per dimension before macro-averaging. Ignore missing targets in loss; do not substitute zero. Fit target normalization on training data only and record inverse transforms. Compare a robust regression loss on development only if outliers/uncertainty justify it. Uncertainty weighting is optional and separately tested; native LLM probabilities are not reliability weights.

Keep architecture small relative to independent location count. A proposed pilot search budget is at most six small projection/MLP configurations using fixed development folds, followed by three fixed seeds for the finalists if resources permit. These are cost controls, not statistically sufficient defaults. Record selected widths, layers, regularization, batch size, optimizer, early-stopping rule and maximum steps in the run config; do not decide them from final-test results.

Mandatory implementation checks: deterministic joins; finite arrays; target-mask invariance; frozen encoders have no updates; trainable layers receive gradients; tiny training batch can be fitted when non-degenerate; reload yields matching inference; inference requires no target table. Loader tests must not count as research validation.

Image-level PP training is an optional initialization experiment with the image's own targets and geographic training partition. Compare with the same frozen pretrained CLIP foundation without PP-specific initialization. No location label copied to every image; separate output adapters are allowed.

## 4. Experiment matrix

| ID | Inputs / intervention | Purpose and dependency |
|---|---|---|
| E00 | Training-mean predictor, per dimension | Floor and metric sanity; P6 |
| E01 | Regularized linear CLIP and text baselines | Representation signal before MLP complexity |
| E02 | Location CLIP only | Broad visual baseline |
| E03 | Location attributes only | Explicit-descriptor baseline |
| E04 | CLIP+attributes | Attribute increment beyond CLIP |
| E05 | Original reviews only | Text-only shortcut/complementarity baseline |
| E06 | CLIP+attributes+original text | Minimal multimodal fusion |
| E07 | E06 plus linked statements | Recommended full candidate 1; structuring increment |
| E08 | E07 with attribute-conditioned interaction | Candidate 2; match trainable capacity as far as feasible |
| E09 | Complete review bundles shuffled across eligible development locations | Correct geographic association; preserve review membership and source coverage distribution |
| E10 | Evidence–experience/emotion links disrupted while preserving marginals where possible | Relationship-specific contribution; identify unnatural-text/control artifacts |
| E11 | Image/review subset resampling, leave-one-source-out | Sampling sensitivity and source dominance |
| E12 | Frozen fixed-neighborhood versus one adaptive grouping variant | Location-definition sensitivity, common spatial evaluation envelope |
| E13 | With versus without PP image-level initialization | Transfer contribution independent of architecture |
| E14 | Small encoder adapter versus frozen best model | Only after an identified frozen-feature limitation and adequate data |
| E15 | Teacher-guided versus direct PP image-only student | Long-term branch P10 |
| E16 | Withheld-category foundation versus matched ungrounded/weak-only baselines | Long-term branch P11 |
| E17 | New-category outputs versus independent held-out review expressions | Exploratory/operational extension P12 |

Do not run this as a full Cartesian search. Execute E00–E07 first, then the smallest diagnostic set resolving current uncertainty. Reuse caches. E08 is contingent on working descriptor routing. E09/E10 should include multiple prespecified randomizations if sample size permits; do not cherry-pick a shuffle that makes the desired model look superior. New experiment IDs are distinct from historical T01–T12.

E12 changes membership and possibly targets. Report common-cohort and all-eligible-cohort results separately; compare on a shared spatial/view reference where possible. Do not attribute a gain solely to a model when the target became easier. Never choose boundaries using final-test emotion labels.

## 5. Metrics and uncertainty

- Report each dimension separately and an explicitly defined unweighted macro summary, with denominators and missing dimensions. Do not aggregate incompatible raw scales.
- Primary location score proposal: per-dimension rank correlation against frozen PP-derived location references, macro-averaged across evaluable dimensions. Declare how ties/constant dimensions and disconnected rating components are handled before fitting.
- Secondary: standardized MAE/RMSE only on a defensibly common rating scale; original-image raw pairwise ordering accuracy against held-out human votes where endpoints have predictions. Image vote accuracy is not automatically an independent whole-location metric.
- Report paired differences on the same examples. Bootstrap geographic/leakage components, not individual segments or overlapping sites; separate seed variability from sampling uncertainty. Use 95% intervals as a reporting convention, acknowledging instability with few clusters.
- Define a practical improvement margin and maximum tolerated degradation per dimension after feasibility estimates but before confirmatory comparisons. If unresolved, show effects and intervals and call the result exploratory; do not invent an arbitrary universal percentage.
- For non-inferiority, preregister the tolerated margin and use the appropriate one-sided interval. Failure to find a difference is not proof of equivalence.
- Report sensitivity as prediction variation under source resampling alongside accuracy; stable predictions can be consistently wrong. Include coverage, latency, cache size and cost per usable location.

Optional learning curves use increasing independent training-component counts with a fixed evaluation envelope. Choose future cohort size by precision/learning curves and geographic coverage, not a generic MLP input-to-sample ratio. A smoke cohort is not a power analysis.

## 6. Decision gates and failure responses

| Observation | Required response |
|---|---|
| Data/source membership invalid | Repair provenance/grouping before interpreting training |
| No branch beats trivial baselines | Inspect targets, normalization, joins and independent sample count |
| Reviews alone match fusion | Report text dominance; test whether visual contribution exists before claiming grounding |
| Linked statements do not help | Keep original-text route; simplify extraction and report negative result |
| Attributes do not help beyond CLIP | Retain definitions for analysis; drop predictor branch unless a distinct benefit is demonstrated |
| Conditioned fusion helps but link disruption does not hurt | No established relationship-specific bridge claim |
| Shuffling has little effect | Investigate generic cues, duplicates and geographic confounds |
| High within-city and poor held-city performance | Narrow transfer claim; diversify data or model source/context effects |
| Teacher beats student substantially | Identify review-only information and student limitations; do not force equality |
| Expansion agrees only with the labeling LLM | Report surrogate imitation, not independent validation |

## 7. Reproducibility and release receipt

Each run records code commit, dataset/split/target hashes, codebook/prompt/schema versions, model revisions, dependencies, seeds, resource budget, full config and failure/retry policy. Save raw predictions with IDs, masks, split and target provenance; training/development curves; checkpoints of each component; selection decisions; measured costs; limitations and reproduction command.

For a release, supply dataset/model cards, exclusions, access instructions, exact environment lock, artifact checksums and a checkpoint-reload smoke test. Do not commit secrets or redistribute raw sources contrary to their terms. Publish documentation and derived artifacts only within the documented reuse basis. No benchmark or model card may imply calibrated human emotion accuracy from automated consistency alone.
