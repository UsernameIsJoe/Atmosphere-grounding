# Initial pilot scope and city selection

## December 21 resumed-pilot instruction

[Owner authorization](../DECISIONS.md) permits proceeding with the bounded small-scale nonprofit school pilot and supersedes earlier blanket workflow-hold wording. The [next engineering packet](../../references/P4/linked_review_contract_2026-12-21/README.md) implements the review contract and prepares 60 requests with 20 mechanical checks passed. This does not verify an external contractual exception, choose final locations/city, create emotion targets, or enlarge the agreed data/compute scope.

## December 21 review-source and setting follow-up

[Executed follow-up](../P1_sources/evidence/review_source_feasibility_2026-12-21/README.md) inspects thirty Clark and thirty Woodland reviews from a published research table, with no training admission or eligibility-accuracy claim. Examples expose time conditions, indoor/outdoor referents and cross-place comparisons. The original Places API returns at most five relevance-sorted reviews per establishment: our thirty-review cap applies to constructed locations, not guaranteed acquisition from one POI. User has no existing reuse agreement; source feasibility remains a blocking gate, city acceptance remains provisional.

## December 21 local validation follow-up

The [executed Philadelphia feasibility audit](evidence/philadelphia_feasibility_2026-12-21/README.md) checks actual coordinates, park footprints, raw vote coverage, overlap and nine diagnostic images. All 15 candidates have at least three coordinates at 500 m, but their shared images form only three connected components; none has a camera coordinate inside its park footprint. Philadelphia remains provisional. Review yield, setting correspondence, source permissions and split-aware targets remain unresolved.

Recorded December 21, 2026 (America/New_York). [Primary plan](../ROADMAP.md) · [Register](../EXECUTION_REGISTER.md) · [Location definition](../../docs/topics/LOCATION_GROUPING.md)

**Scope:** the user accepted the bounded pilot quantities below. **City status:** Philadelphia is the recommended first city to investigate, Portland the primary backup, and Cambridge/Boston a reuse comparator. This is a completed desk screening of existing PP spacing statistics plus public-place discovery, not a completed local PP–review crosswalk or final city acceptance. No new reviews/images were collected for model training and no new LLM/model run was performed.

## 1. Agreed initial scope

| Quantity | Working pilot scope | Interpretation |
|---|---|---|
| City | One, chosen by usable joint coverage | Philadelphia is the current front-runner, not a passed source/location gate |
| Districts | Two separated districts | Protect geographic evaluation envelopes; within-city pilot cannot establish cross-city transfer |
| Initial search windows | Approximately 2 × 2 km each | Adjustable search areas, not final location boundaries or proven sufficient areas |
| Candidate locations | 20 including failed/ambiguous cases | Not 20 guaranteed independent training examples |
| Association search | Up to 500 m; compare 250 m and 500 m neighborhood versions | Search bound, not automatic membership, fixed final radius or unlimited growth |
| PP image coverage | Aim for 3–8 distinct coordinates per retained location | Coverage objective, not evidence of complete place representation; retain actual counts and justify any subsampling |
| Review inspection | Up to 30 unique raw reviews per candidate | Cap, not quota; deduplicate globally when sources recur |
| Eligible review yield | Aim for 10–20 per retained location | Report failures and low yield; never loosen scope to manufacture eligibility |
| Total raw-review processing budget | At most 600 for this feasibility batch | A separate monetary/call budget is still needed before paid execution |
| Language | English-language processing initially | Inventory other languages; do not claim all reviews in an English-speaking city are English |
| Perception outputs | All six PP dimensions retained; missing targets masked | Safe, lively and beautiful are the primary initial diagnostics, not the only permitted review content |
| Visual/text inputs | Existing CLIP+attributes and original+linked-review proposal | Begin with frozen encoders, a small descriptor subset and compact fusion |

The 20 candidates establish association yield and engineering feasibility. They cannot establish robust predictor performance. A later 100–200 independent-location collection is a provisional planning range, contingent on yield, learning curves, uncertainty and resources; it is not currently authorized bulk acquisition or a sufficient-sample guarantee.

The output schema remains safe, lively, beautiful, wealthy, boring and depressing. The review codebook does not need to force every passage into these six scores. Broad experiential/emotional inputs and linked statements remain the agreed direction.

## 2. Reanalysis of the existing PP city census

Source: [saved November 30 spacing census](evidence/image_density/density_results.json), from 110,988 available image records reduced to 108,438 unique coordinates. This update re-ranks its 56 city entries; it does not re-download image pixels or recompute coordinate neighborhoods. The census is image-centred, excludes the anchor and collapses exact duplicate coordinates.

Ranking criterion: percentage of image anchors with **at least four other coordinates within 500 m**. This is a transparent potential-coverage diagnostic, not a combined suitability score. The four neighbors plus anchor give at least five coordinates. It does not mean five independent locations, five relevant park views or five well-rated targets.

| City | Unique PP coordinates | Median nearest distance | Median other coordinates at 250 m / 500 m | Anchors with at least 4 others at 500 m |
|---|---:|---:|---:|---:|
| Philadelphia | 2,684 | 122 m | 3 / 11 | 97.8% |
| Portland | 1,919 | 142 m | 2 / 8 | 89.2% |
| Sydney | 3,344 | 148 m | 2 / 7 | 88.9% |
| Toronto | 3,268 | 150 m | 2 / 7 | 86.0% |
| New York | 3,346 | 176 m | 1 / 5 | 76.1% |
| Boston | 1,301 | 183 m | 1 / 5 | 76.0% |

Full 56-city output: [screening CSV](evidence/image_density/city_screening_2026-12-21.csv). Philadelphia ranks first on the stated criterion across all 56 cities. Tel Aviv ranks second (94.8%) and Stockholm third (90.7%); their PP density is strong, but English eligible-review yield has not been measured. They are not rejected scientifically; adding translation/language-selection complexity is a separate later choice.

Philadelphia's median fifth-nearest coordinate distance is 328 m, compared with Portland 379 m and Boston 465 m. This supports investigating smaller coherent groups in Philadelphia before using a larger radius to rescue sparse data. It does not establish that any specific park has that coverage.

## 3. Recommended investigation order

1. **Philadelphia — first candidate.** Strongest measured local PP spacing among all 56 cities, 2,684 coordinate anchors and public outdoor places confirmed through official sources/local discovery. English-language review processing is a practical starting hypothesis, not a measured proportion. Final choice depends on actual local imagery, target coverage, relevant reviews and temporal/source compatibility.
2. **Portland — primary backup.** Better measured PP neighborhood coverage than Boston/New York and plausible public-space candidates with an official parks directory. Its higher density is a concrete advantage; eligible-review yield and local joins remain unknown.
3. **Cambridge/Boston — reuse comparator.** The archived 214 reviews join to all 43 place IDs in the saved place table, whose coordinates are in Cambridge (latitude 42.3553–42.3785, longitude -71.1231–-71.0856). This reduces development duplication for the codebook. The PP city summary is labeled Boston and cannot establish Cambridge neighborhood coverage; a coordinate crosswalk is still required. Existing collected place images are not automatically PP-rated images.
4. **Sydney/Toronto — secondary reserve.** Both have favorable measured coverage. They add options if the first cities fail, but no comparative local review feasibility check was completed for them. Raw city image count alone is not the deciding metric.

Do not choose Boston because it is familiar or New York because its review ecosystem appears large. Conversely, do not discard the Cambridge corpus: it remains useful component-development material even if another city hosts the new matched pilot.

## 4. Public-place discovery and temporal warnings

Official sources confirm Washington Square as an outdoor public park and identify Rittenhouse Square as a compact urban park. Local lookup also returned public-place review listings for them. These are candidate discovery anchors, not adopted training-location boundaries or proof of nearby PP imagery.

| Candidate | Evidence / relevance | Limitation or action |
|---|---|---|
| Philadelphia: Rittenhouse Square | [Official tourism description](https://www.visitphilly.com/things-to-do/attractions/rittenhouse-square-park/) and public-place lookup | Investigate park edges and surrounding street setting; do not presume PP coverage of its interior |
| Philadelphia: Washington Square | [National Park Service](https://www.nps.gov/inde/planyourvisit/washingtonsquare.htm) confirms outdoor setting and location | Candidate for the local join; history/monument commentary may concern a different target than streetscape experience |
| Philadelphia: LOVE Park / JFK Plaza | City documents [2016 renovation start](https://www.phila.gov/press-releases/kenney/mayor-city-officials-host-groundbreaking-for-jfk-plazalove-park/) and [2018 reopening](https://www.phila.gov/2018-05-30-celebrating-the-return-of-love-park/) | Hold out of the initial low-mismatch cohort until actual PP scenes and review periods are reconciled; useful mismatch diagnostic |
| Portland: Pioneer Courthouse Square | [Official parks page](https://www.portland.gov/parks/pioneer-courthouse-square) and local lookup | Verify scene continuity and event-versus-everyday context; discovery is not a matched pair |
| Portland: South Park Blocks | [Official park page](https://www.portland.gov/parks/south-park-blocks) describes a 12-block corridor | A single listing's review may describe different sections; avoid treating its coordinate as a precise review footprint |

Rittenhouse and Washington Square are not a selection of the two separated pilot districts. They are discovery examples and may share nearby source neighborhoods. Choose district envelopes only after overlaying actual PP coordinates and source reuse. A few famous parks do not establish a citywide review-yield rate; include ordinary/non-touristic candidates and failures in the 20-location sample.

Structured local-search review counts are provider-specific discovery indicators, not a census of Google reviews, English eligible comments or downloadable/permitted training data. Do not use them as usable-review counts or model labels. Public-place descriptions do not replace original review text in the pipeline.

The release audit found no image capture date/panorama ID in the checked metadata. A review publication date does not establish scene contemporaneity. A 2016 publication date for PP also does not establish every image's capture date. Record temporal compatibility as confirmed/uncertain/known-change; do not invent dates. Strongly changed places should not enter the low-mismatch cohort merely because coordinates match. This check does not require commissioning new human emotion labels.

## 5. What remains before final city acceptance

The saved spacing summary has no candidate-site-level PP join. Per-city human-vote completeness, neighborhood counts, review language/eligibility, source permissions and temporal compatibility have not been newly measured. City density cannot resolve these alone.

Next bounded work packet:

1. Obtain/reuse the PP coordinate and target metadata through the documented access path; retain valid source IDs. Identify candidate two-district windows within Philadelphia without inspecting emotion-score favorability.
2. Form 20 candidate groups, including ordinary street-edge settings, under the 250/500 m comparison. Record distinct coordinates and actual rated-view composition. Exclude barriers/interior mismatch; preserve legitimate descriptive disagreement.
3. Resolve permitted review access before any new review extraction/training use. Keep source feasibility G1 open until documented. A city recommendation is not permission to use Google content for ML.
4. Inspect up to 30 unique reviews per candidate once the source path is resolved. Measure eligible yield, review-place reuse and language, not just listing totals.
5. Record the fraction meeting the working coverage aims, independent leakage-component count and temporal mismatch rate. Reserve geographic envelopes before prompt/feature/model tuning.
6. If Philadelphia lacks a feasible source/matched setting or its grouping yield is poor, run the same bounded protocol in Portland; do not arbitrarily widen groups or switch targets. Retain Cambridge as a reuse diagnostic.

**Decision at this update:** adopt the scoped feasibility design; prioritize Philadelphia for the first local crosswalk. **Not yet established:** best city by actual permitted matched-review yield, final district boundaries, training-set adequacy, passed G1/G2 or model performance.

## 6. Reproduction and provenance

```bash
python tools/placepulse/screen_pilot_cities.py project_plan/P2_locations/evidence/image_density/density_results.json project_plan/P2_locations/evidence/image_density/city_screening_2026-12-21.csv
```

The script uses the Python standard library, preserves unrounded numerical values in CSV and sorts by the declared coverage criterion, then fifth-neighbor distance and city name. The report rounds for readability. Prior measurements are unchanged. The input image-index SHA recorded in the original census is `4bc7836b146238111b186f96138dccea5f4828e87ea725760d7f8e62b8f831ab`.

Archived reuse evidence: [place table](../../archive/pre_milestone_2026-11-30/visuals%20of%20steps/step2_places_table.csv) and [214 review records](../../archive/pre_milestone_2026-11-30/data/processed/reviews.jsonl). Existing [density caveats](evidence/image_density/README.md) and [release audit](../../references/P3/PLACE_PULSE_RELEASE_AUDIT_2026-11-30.md) remain authoritative. Official/public discovery pages were checked December 21, 2026; they do not establish ML reuse rights or semantic correctness of reviews.
