# Place Pulse release verification and project-method assessment

Verified November 30, 2026. [Current evidence guide](../../evidence/README.md) · [Reproduce this audit](../../tools/placepulse/README.md). This follows the [project milestone](../design_history/2026-11-30.md).

## Scope and verdict

The location-based weak-pairing concept is methodologically defensible. The released Place Pulse archive can supply georeferenced street images and human comparative perception evidence. It does not provide ready-made local review/image collections or a fully observed, stable emotion vector for each physical place.

This audit inspected the current lab-linked archive, counted all metadata rows, enumerated its actual image entries, traced the platform's score-generation code and replayed one category's complete exported human vote history. It did not collect reviews, train an emotion predictor or establish a successful location-level emotional representation.

## 1. Source actually inspected

The [Center for Collective Learning urban perception page](https://centerforcollectivelearning.org/urbanperception) links this [Place Pulse 2.0 archive](https://www.dropbox.com/s/grzoiwsaeqrmc1l/place-pulse-2.0.zip?dl=0).

Archive size: 2,640,932,754 bytes. HTTP byte-range access was used to inspect the ZIP directory and extract metadata without bulk-downloading the images. Actual image bytes were not audited.

The current archive differs from the 2016 paper's collection snapshot: the [paper](https://arxiv.org/abs/1608.01769) reports approximately 1.17 million comparisons; this archive exports 1,555,561 vote rows. These are different snapshots, not interchangeable counts.

| Released component | Actual structure and count | Meaning |
|---|---|---|
| images/ | 110,988 real image files; filenames encode latitude, longitude, location ID and city | One archived image per included location ID |
| locations.tsv | 111,390 rows: _id, heading, loc.0, loc.1, owner, pitch, place_id, type, votes | Street-view location/sample metadata |
| places.tsv | 56 rows: _id, data_resolution, location_distribution, owner, place_name, polygon | Cities and city sampling boundaries |
| studies.tsv | Six rows: _id, num_votes, owner, study_name, study_public, study_question | The six comparison questions |
| votes.tsv | 1,555,561 rows: _id, choice, left, right, study_id, timestamp, voter_uniqueid | Exported individual comparison responses |
| qscores.tsv | 668,340 rows: _id, location_id, num_votes, place_id, study_id, trueskill.score, trueskill.stds.-1 | Long table with one estimated rating entry per metadata location and question |

The ZIP also contains Apple resource-fork entries under __MACOSX. Those are not additional scene images. There are 402 metadata locations without an image in the archive. All included images have a corresponding metadata row; coordinates parsed from their filenames match locations.tsv.

## 2. IDs and joins

| Join | Meaning |
|---|---|
| image filename's location ID → locations.tsv._id | Associates the image with its coordinates and city |
| locations.tsv.place_id → places.tsv._id | Associates a sample with its city |
| votes.tsv.left/right → locations.tsv._id | Identifies the two compared image/location records |
| votes.tsv.study_id → studies.tsv._id | Identifies the question answered |
| qscores.tsv.location_id and study_id | Identifies the image's estimated score for one question |

**Place Pulse place_id is not a Google Places establishment ID.** In this archive it identifies a city, not a park, plaza, restaurant or other local review-bearing place.

The project's intended local location unit therefore needs its own grouping and crosswalk. Geographic coordinates can initiate that construction, but the files do not supply it. This requirement concerns the common spatial unit; it does not impose exact segment-to-photograph pairs.

There are 108,438 distinct coordinates among the included images. Only 2,455 coordinate groups have multiple image records, with a maximum of four. All 111,390 location metadata rows record heading=0 and pitch=0. Duplicate coordinates do not establish distinct directional views. This is predominantly a collection of georeferenced samples, not a multi-view survey of each local site.

The metadata inspected do not include a panorama ID, image capture date, the geographic extent of an individual reviewed place, reviews, evidence-category vectors or visual attribute vectors. Those representations are to be constructed by this project.

## 3. Questions and coverage

Map labels using study_question. In particular, the boring question has the legacy study_name cleaner_multicity. A loader that labels that study "clean" would use the wrong current question.

| study_question | study_id | Actual vote rows | Median num_votes per score row | Zero-vote score rows |
|---|---|---:|---:|---:|
| safer | 50a68a51fdc9f05596000002 | 506,165 | 9 | 1 |
| livelier | 50f62c41a84ea7c5fdd2e454 | 363,692 | 6 | 41 |
| more boring | 50f62c68a84ea7c5fdd2e456 | 143,610 | 2 | 4,963 |
| wealthier | 50f62cb7a84ea7c5fdd2e458 | 174,089 | 3 | 3,545 |
| more depressing | 50f62ccfa84ea7c5fdd2e459 | 148,902 | 2 | 5,842 |
| more beautiful | 5217c351ad93a7d3e7b07a64 | 219,103 | 4 | 609 |

The six outputs are separate perception dimensions, not six mutually exclusive classes. They do not need to sum to one. The release stores comparisons and long-form ratings, not a six-class softmax target or six direct human intensity measurements.

Despite the overall vote count, evidence per image per dimension is often sparse. A score row exists even where no vote was recorded: there are 15,001 zero-vote rating rows. These must not be treated as measured neutral perceptions.

## 4. Human votes, estimated ratings and synthetic predictions

The human observation is a response comparing two displayed images for one question. It can support an ordinal statement such as "A looks safer than B"; it does not directly supply an absolute safety intensity or a threshold between safe and unsafe.

Three things must be distinguished:

1. Human comparison records.
2. Statistical scores calculated from human comparisons.
3. Scores calculated from comparisons predicted by a computer-vision model.

The original paper explicitly discusses the third route for generating dense rankings. A third-party [dataset wrapper](https://github.com/aleksandrskoselevs/place-pulse-dataset/blob/main/README.md) warns that qscores.tsv is based on synthetic comparisons. That blanket statement is not supported by this audit of the lab-linked archive.

The original platform code provides direct evidence for human-derived ratings:

- [study.py](https://github.com/CenterForCollectiveLearning/Place-Pulse/blob/master/PlacePulse/study.py), post_new_vote: receives a participant's choice, updates ratings and inserts the vote. Its getqscores export names the exact seven columns found in this archive.
- [db.py](https://github.com/CenterForCollectiveLearning/Place-Pulse/blob/master/PlacePulse/db.py), updateQScores and _pushQscore: updates the image ratings from the selected winner/draw and increments num_votes.
- [migratedb_trueskill.py](https://github.com/CenterForCollectiveLearning/Place-Pulse/blob/master/PlacePulse/batchjobs/migratedb_trueskill.py): replays stored votes to create ratings.
- [trueskill.py](https://github.com/CenterForCollectiveLearning/Place-Pulse/blob/master/PlacePulse/trueskill.py): defines the original update equations and defaults. STD_FACTOR=0, so the exported score is the estimated mu, not a conservative lower bound or a normalized probability.

### Executed provenance check

Replayed all 174,089 exported wealthier votes in file order using the platform's original implementation and published defaults, then compared all 111,390 stored wealthier rating entries.

- 110,021 score entries match within 0.000001: **98.77%**.
- Median absolute difference: approximately 0.00000000002325.
- 1,369 score entries do not match at that tolerance.
- 110,019 standard-deviation entries also match within 0.000001.
- Some stored vote counts differ from the number of appearances in the exported vote table.

This strongly supports human-vote provenance for that category. It does not establish identical reproduction for every category or explain every discrepancy. Snapshot/export differences and processing history remain unresolved. The measured agreement is a provenance check, not prediction accuracy.

For independent evaluation, use cleaned actual human responses, or recompute statistical rankings from a frozen set of those responses. Preserve uncertainty and coverage. Do not silently substitute synthetic vision-model scores for independent human judgments.

## 5. Data-quality findings

The raw vote table contains 23 choices outside left/right/equal, and two records reference a location ID absent from locations.tsv. No self-comparisons were found. The study-level vote counters and some per-image counters also differ from the exported raw vote counts.

These checks have not yet produced an adopted cleaned benchmark. A future benchmark must retain valid question IDs, valid choices and both valid available image references, and report exclusions. Tie treatment must be defined rather than silently reinterpreted.

A separate [Figshare cleaned export](https://figshare.com/articles/dataset/Place_Pulse/11859993) has a different schema. In two inspected comparisons to the lab's location metadata, its long_* columns contain latitude and lat_* columns contain longitude. The full Figshare file was not audited; those observed cases are sufficient to avoid trusting its coordinate names without checks.

## 6. Assessment of the research concept and methods

| Proposed element | Assessment |
|---|---|
| Weak association through location identity | Defensible. Individual review/image pairs are not a prerequisite. Collection-level image/text learning has published precedents. |
| Shared evidence-type and image-attribute catalogue | A coherent organizing representation. Category meanings must align; identical dimension names do not establish numerical equality or a learned relationship. |
| Retain evidence, emotion and relevance per segment | Preserves useful supervision structure. Representativeness estimates topical centrality, not annotation correctness or visible-scene correspondence. |
| Construct representative location profiles | A defensible set-aggregation approach. Evidence–emotion linkage, disagreement, missingness and the review hierarchy need to survive aggregation. |
| Learn attributes → perception | A plausible prediction task. The shared evidence vector needs an explicit role in the supervision/objective for its benefit to be evaluated. |
| Use the six Place Pulse dimensions | Supports a compatible target vocabulary. Review-derived support/preference signals and comparative image ratings still require compatible definitions; equal names do not give equal scales. |
| Generalize across views and time | A research hypothesis. Weak pairing and averaging do not automatically produce temporal stability. |
| Use Place Pulse as location-level ground truth | Limited. Its human judgments concern images. It can test visual perception transfer; broader location-level validity requires an additional justification or measurement. |
| Replace the image source | Preserves the weak-pairing design, while requiring construction of the intended local site groups and their review associations. |
| Assume the huge image/vote count becomes a huge usable paired dataset | Unverified. Valid review association, coverage and usable local image groups determine the eventual training cohort. |

Relevant primary precedents:

- [Hessel, Lee and Mimno, 2019](https://aclanthology.org/D19-1210.pdf): learns multimodal links from collections without explicit individual training pairs. Replacing a document with a location and adding emotional supervision is this project's proposed adaptation.
- [Ilse, Tomczak and Welling, 2018](https://arxiv.org/abs/1802.04712): multiple instance learning and set aggregation. A collection-level predictor does not automatically establish reliable instance-level predictions.
- [Koh et al., 2020](https://proceedings.mlr.press/v119/koh20a.html): predicting through interpretable concepts. Supports the architecture family, not this project's untested targets or weak associations.
- [Wang, Lu and Zhai, 2010](https://timan.cs.illinois.edu/czhai/pub/kdd2010-lara.pdf): review-aspect ratings and reviewer emphasis. Its specific generative assumptions are not adopted here.

These sources support components and analogies; none validates the exact proposed combination.

## 7. What a valid first verification must demonstrate

The milestone does not yet freeze a detailed model or training objective. The minimum assessment should nevertheless distinguish:

1. Whether the constructed local units provide meaningful common information across reviews and images.
2. Whether text-derived supervision predicts independent human comparative perceptions on unseen images/locations.
3. Whether the actual location pairing and evidence categories add information beyond shuffled-pairing/category controls and simple baselines.
4. Whether a model trained on pooled location attributes can also predict individual image perceptions; for a nonlinear model, predicting after attribute pooling is not generally equivalent to pooling image predictions.
5. Whether successful image-level transfer supports only visual perceived character or a broader location claim.

For a claim about new locations, keep locations, reused review-bearing places, duplicate coordinates and nearby correlated groups separated across splits before forming comparison pairs. Use a separate city holdout for geographic transfer. Evaluate the six questions independently.

Raw human pairwise agreement is the clearest first output metric. Correlation against independently human-vote-derived rankings can supplement it. Neither metric establishes absolute emotion calibration, factual safety/wealth or causality. Any use of human labels in fitting or model selection requires separate untouched human evaluation data.

The earlier Google review acquisition constraint remains: standard [Google Maps Platform terms](https://cloud.google.com/maps-platform/terms), section 3.2.3(c)(vii), prohibit using Maps content to train, test, validate or fine-tune ML/AI models. Scientific suitability and permitted data use are separate questions; no new Google review collection was attempted here.

## 8. Reproduction and limits

The accompanying [../../evidence/placepulse/audit_summary.json](../../evidence/placepulse/audit_summary.json) stores the counted table coverage, image-index census, raw-metadata hashes and the executed score replay. [audit_release.py](../../tools/placepulse/audit_release.py) reproduces the metadata counts and optional wealthy replay from an extracted copy of this archive. It uses the attributed original platform rating code in [trueskill_original.py](../../tools/placepulse/trueskill_original.py).

Example:

    python tools/placepulse/audit_release.py /path/to/extracted/release --replay-wealthy

The replay requires numpy and scipy. The original execution used Python's standard CSV reader, scipy 1.17.0 and numpy 2.3.5. Input rows were processed in exported file order. No numerical fitting or calibration was used to make the stored scores match.

Image-count verification used the ZIP directory and filename/location joins, excluding __MACOSX. No capture-date, panorama-identity or image-content verification was performed. The raw vote and score data are not copied into this repository. Reviews, shared attributes, grouped-location profiles and the emotion model remain untested.

This audit verifies the release structure and clarifies the research assumptions. It does not establish downstream model performance.

## Image spacing follow-up

[Measured image density and review-association implications](../../project_plan/P2_locations/evidence/image_density/README.md): nearest-coordinate distances and radius counts for the available imagery, with all 56 city summaries and a reproducible script. This measures spatial sampling, not review availability.

## Six-dimensional data preparation follow-up — December 7

The [executed 100-image rating pilot](../../project_plan/P3_targets/evidence/pilot_2026-12-07/README.md) extends the one-category replay above to all six questions and exports cleaned human-derived vectors with uncertainty, counts and missingness. It retains full comparison context before exporting the sample: 86 vectors are fully observed and 14 are partial. An independent vote-count/join check passed.

The follow-up reproduces the wealth provenance finding but finds lower exact stored-rating agreement for safety and lively; discrepancies are explicitly logged. It uses documented recomputation rather than treating the stored export as automatically authoritative. These preparation outputs are not a location-linked review cohort or an independent evaluation benchmark. The November 30 audit and its original saved summary remain unchanged.
