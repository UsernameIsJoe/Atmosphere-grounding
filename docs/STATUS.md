# Current status

As of December 8, 2026. [Overview](../README.md) · [Milestone](milestones/2026-11-30.md) · [Key experiments](experiments/README.md) · [Working checklist](CHECKLIST.md).

## Agreed direction

| Decision | Current meaning |
|---|---|
| Base unit | A local place containing collections of review segments and images |
| Pairing | Weak association through local location membership; no individual segment–photo pairing is assumed |
| Text representation | Evidence-category vector, emotion vector, relevance/representativeness information and source context |
| Image representation | Descriptive visual attributes organized through a shared evidence/attribute catalogue |
| Provisional perception outputs | Safe, lively, beautiful, wealthy, boring and depressing |
| Learning routes | Candidate C shares image/location learning; the combined proposal includes CLIP in training and inference, with fusion unselected; attributes bridge to text rather than limit the visual representation |
| Human reference | Only Place Pulse comparisons or ratings traced to human votes are adopted emotion targets; review emotions are supporting inputs; image judgments do not automatically establish whole-place validity |

Evidence/attribute categories describe what is visible or discussed. They are different from the six perception outputs. The evidence vector replaces the earlier E/T scheme; E/T is historical and is not part of the current representation.

The current [evidence/attribute design](topics/SHARED_DIMENSIONS.md) retains the entity inventory, then derives descriptors of amount, shape, variation, distribution, grouping, spatial arrangement and overall structure. Optional depth and image appearance provide additional inputs. This is a design direction; the operations and their text counterparts have not yet been validated.

## Larger research ambition and proposal status

The [latest discussion](topics/REVIEW_VALIDATION_AND_EMOTION_EXPANSION.md) clarifies the ambition: establish a human-annotated foundation, extend emotional coverage with location-associated review evidence, and independently validate predictions for categories absent from the original human dataset. This is the larger research direction, not an implemented extension or a claim of novelty from category count. The current six-dimensional C remains a candidate. Extractor validation/improvement and separate-model comparisons are proposed steps; their schedule, references and acceptance criteria remain open.

## What exists

| Workstream | Verified state | Limits |
|---|---|---|
| Original review corpus | 214 real review records across 43 places, with provenance records in the archive | Earlier pilot corpus; not a newly matched Place Pulse dataset |
| Segmentation | Source-offset-preserving clause segmentation; abbreviation/name fix is in the preserved code | The saved embedding results predate that fix; no corrected-score rerun is claimed |
| Review eligibility | Version-controlled v0.4 / Qwen3:8B accepted pilot baseline and 36-review regression audit | Known private-event false positives and evidence-selection errors remain; not independently validated accuracy |
| Directional extraction | v0.5 codebook/prompt pilot on 12 targets; supporting/opposing claims tested; superseded E/T annotations preserved only in the archive | Reused development cases; stable and exact quotes can still support incorrect interpretations |
| Native probabilities | Repeatability, mapping, cache, response format, logits and softening experiments completed | Native preference is not emotion intensity; calibration and downstream soft-target benefit remain unproven |
| Decision-model candidates | Mammoth-1, Karpo 31B, GLiDE 27B, PPLX-Decider v1.2 and Gemma4 31B BF16 retained | Probability side study paused; no final ranking or probability-weight rule adopted |
| Representativeness | 100-review / 379-segment embedding diagnostic; Qwen provisional main, MPNet robustness check | Length, position and self-match effects; no human gold representativeness benchmark |
| Place Pulse | Archive audit plus all-six human-vote replay and a validated 100-image vector export: 86 complete, 14 partial | Data preparation only; stored-score discrepancies remain; local site groups, review crosswalk and a split benchmark still need construction. [Pilot](../evidence/placepulse/pilot_2026-12-07/README.md) |
| Older visual tooling | Existing image-feature ontology, extractors and fixture CLI preserved in the archive | Implements an earlier design; not an operational implementation of the November 30 method |

The eligibility gate's **v0.4** and directional extractor's **v0.5** are separate components. They are not competing version numbers for one pipeline. The gate's current config is the authority for the preserved pilot settings.

## What has not been demonstrated

- A usable new cohort of local sites with Place Pulse images and associated reviews.
- Six-category text extraction and aggregation operating as one validated pipeline.
- An adopted shared evidence/attribute catalogue with measured cross-modal compatibility.
- A trained attribute-based or CLIP-based place perception predictor.
- Better predictions from native probabilities or representativeness weights.
- Temporal/viewpoint stability, calibrated absolute emotion intensity, or causal attribute effects.

## Next decisions

1. Define the local spatial unit and measure the yield/quality of its review and image associations; resolve permitted data acquisition and reuse.
2. Build on the executed six-dimensional rating pilot; settle perception definitions, rating robustness and split-aware target fitting, retaining missingness, uncertainty and ties.
3. Specify representative text/image profiles and the role of the shared evidence catalogue.
4. Run a small end-to-end place-level baseline with independent human evaluation and within-city shuffled-association controls.
5. Test complementary CLIP information alongside explicit attributes; select fusion and training roles through controlled comparisons.

The exact model, aggregation, loss and split design remain to be specified. These are next decisions, not completed experiments.

## Evidence and code authority

Use the [experiment guide](experiments/README.md) for the important evidence and its limitations. The [full preserved implementation](../archive/pre_milestone_2026-11-30/README.md) is a historical reproduction environment. Earlier documents that call a model or stage “current” describe their date; the [current topic documents](topics/README.md) govern the design and this page records progress. Dated milestones are historical snapshots.
