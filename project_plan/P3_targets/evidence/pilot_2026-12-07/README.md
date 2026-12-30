# Place Pulse: 100-image emotion-vector preparation pilot

Executed December 7, 2026. [Release audit](../../../../references/P3/PLACE_PULSE_RELEASE_AUDIT_2026-11-30.md) · [Existing experiments](../../../../references/EXPERIMENT_CATALOG.md) · [Processing tools](../../../../tools/placepulse/README.md).

**Result:** prepared 100 image-level perception vectors across all 56 release cities, with six ordered dimensions, uncertainty, vote counts and observation masks. **86 vectors are fully observed; 14 have missing dimensions.** There are 585 observed entries out of 600. These are recomputed human-comparison-derived ratings, not LLM emotions or computer-vision predictions.

This is the requested first data-processing pilot. It is not an end-to-end training experiment, a review/image association pilot, or an independent evaluation benchmark. Final project inference remains at representative-location level; these image vectors are inputs to later human-target aggregation and the candidate image training objective.

![Data preparation diagnostics](diagnostics.png)

## What was actually executed

1. Read the current attribute design, method, location discussion and the archived LLM/context/directional/probability/representativeness findings. No new LLM experiment or model search was run.
2. Read the audited release ZIP through byte ranges. Downloaded metadata and the central directory (about 98 MB), not the full 2.64 GB image archive. No image pixels or new reviews were downloaded.
3. Verified the vote and stored-rating files against the SHA256 hashes from the November 30 audit; retained source hashes for all five metadata tables.
4. Selected the 100 exported images using only city membership, unique coordinates, available image filenames and a fixed SHA256 ordering. One image per city was selected first; the remaining 44 filled from the global ordering. No score, vote-count or completeness filtering was used.
5. Replayed all human comparison contexts for all six questions with the existing, unchanged `trueskill_original.py`. Opponents outside the 100-image sample were retained when fitting ratings; fitting on sample-internal comparisons alone would discard most context.
6. Kept two replay paths: valid metadata-based human comparisons for checking stored-rating provenance; and a cleaned dataset replay requiring both endpoints to have archived image entries. Exported vectors use the latter.
7. Independently rescanned the source votes to verify the 100 images' observation counts, masks, IDs and coordinate joins. Verified CSV/JSONL agreement and output hashes.

Coordinates equal the source metadata exactly. Filename-coordinate checks use an absolute tolerance of 1e-9 degrees for decimal/float serialization; the largest sampled discrepancy is about 7.1e-14 degrees. Association is by the exact source ID, not coordinate proximity.

## Cleaning

- Source comparison rows: **1,555,561**.
- Accepted for the cleaned replay: **1,546,009**.
- Excluded: **9,552**.
- **9,529** rows have at least one endpoint without an archived image entry. This includes the **2** rows with an unknown metadata location ID.
- **23** rows have invalid comparison choices.
- Ties are preserved as ties; no self-comparisons were present.

Exclusion reasons can overlap. The output exclusion log preserves source row and vote IDs, endpoints and reason, with no voter identity fields. No new duplicate-vote removal policy is claimed.

## Six-vector definition

Fixed order: **safe, lively, beautiful, wealthy, boring, depressing**.

For each image and dimension, store the recomputed TrueSkill mean, posterior standard deviation and number of accepted human comparisons involving that image. An observed score is a relative perceived rating, not a probability or calibrated absolute intensity. High boring/depressing scores mean more of those perceptions; they are not inverted. No softmax, emotion mixing, per-city normalization or LLM probability weighting is applied.

Zero accepted comparisons means `null` score and uncertainty, `false` mask and count zero. A prior mean of 25 is not exported as a measured neutral label. Low-count entries are retained with their uncertainty rather than silently presented as strong evidence. Positive comparison count is an observation flag, not an adopted reliability threshold.

The question mapping uses `study_question`; the legacy `cleaner_multicity` question is correctly mapped to **boring**, not cleanliness.

| Dimension | Observed sample entries | Median sample comparisons | Exact stored-score agreement, full provenance replay |
|---|---:|---:|---:|
| safe | 100/100 | 9 | 42.63% |
| lively | 100/100 | 6 | 80.86% |
| beautiful | 100/100 | 3 | 97.13% |
| wealthy | 97/100 | 3 | 98.77% |
| boring | 90/100 | 2 | 99.19% |
| depressing | 98/100 | 3 | 99.17% |

Stored-score agreement uses an absolute tolerance of 1e-6 over all 111,390 metadata rating rows per question, including unobserved priors. It is **not model accuracy**. The provenance replay and the cleaned replay intentionally use different endpoint policies. Do not compare cleaned scores to stored scores expecting exact reproduction.

The previous wealth replay result is reproduced: 110,021/111,390 stored means match within 1e-6 (98.77%). The new all-category check shows lower exact agreement for safety and lively. Exact agreement is sensitive to small differences: in the 100-image sample, safety's median stored/provenance-replay difference is about 0.000074, but its maximum is about 2.61. These discrepancies remain unresolved; they do not establish synthetic provenance. No explanation based on vote ordering, snapshots or platform history has been proven.

The pilot exports newly computed ratings from a documented human-only cleaning rule instead of silently taking stored values as authoritative. This establishes reproducible provenance, not correctness of every human perception estimate.

## Files

- [Image vectors, CSV](image_emotion_vectors.csv): one row per image, six scores with uncertainty/count/mask fields.
- [Image vectors, JSONL](image_emotion_vectors.jsonl): explicit six-element arrays with matching masks and counts.
- [Per-dimension provenance, CSV](rating_provenance.csv): stored, provenance-replay and cleaned values for all 600 sample entries.
- [Summary](summary.json): cleaning, coverage and all-category replay statistics.
- [Manifest](manifest.json): input hashes, fixed selection seed/rule, runtime versions, original rating-code hash and parameters, output hashes.
- [Validation](validation.json): executed data-integrity checks and their limits.
- [Excluded comparisons](excluded_comparisons.jsonl): exact source rows excluded under the dataset cleaning rule.

## Reproduce

From the repository root, using the existing pinned audit dependencies:

```bash
python -m pip install -r tools/placepulse/requirements-audit.txt
python tools/placepulse/fetch_metadata.py /tmp/placepulse_metadata
python tools/placepulse/build_rating_pilot.py /tmp/placepulse_metadata --output /tmp/placepulse_pilot
python tools/placepulse/validate_rating_pilot.py /tmp/placepulse_metadata /tmp/placepulse_pilot
```

The optional figure uses Matplotlib:

```bash
python tools/placepulse/plot_rating_pilot.py /tmp/placepulse_pilot
```

Raw metadata remains outside the repository. The source rating implementation and all original experiment artifacts are unchanged. No GPU was started.

## Remaining decisions

- This pilot uses all accepted comparisons in exported file order. It has no train/validation/test split and no order-sensitivity analysis. Do not use these all-vote scores as untouched evaluation labels after training on the same votes.
- A split-aware score-fitting/anchoring protocol is needed before claiming geographic generalization. Current sample city coverage is not a geographic benchmark.
- Location boundaries and aggregation remain open. No representative location vector or shared-location review pairing is invented here.
- The sample is a coverage/provenance pilot, not a representative estimate of global perception distributions.
- Image pixel integrity, capture dates, attributes, CLIP representations and review extraction were not processed.

## Existing research carried forward

The attribute design already retains entities/content, properties/amounts, relationships and overall structure, including distribution/clustering and optional depth. It is a descriptive bridge to text evidence, not an exclusive visual bottleneck. CLIP is now favored as complementary visual information.

LLM capacity/context and attribution, directional extraction, native probability repeatability, cache/mapping/order effects, Gemma logits/softening, five decision-model candidates and segment representativeness have already been tested. Their actual reports, not generic suggestions to repeat them, govern follow-up. Native four-state probabilities are not self-reported confidence or calibrated emotion intensity. The repeated twelve targets are development data; Qwen/MPNet topic representativeness is separate from emotional correctness.
