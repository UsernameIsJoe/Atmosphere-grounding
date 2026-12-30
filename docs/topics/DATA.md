# Data and human-derived targets

Updated December 19, 2026 (America/New_York). [Today's development](../../references/design_history/2026-12-19.md) · [Review processing](REVIEW_PROCESSING.md) · [Current topics](README.md) · [Status](../STATUS.md) · [Checklist](../../references/PROJECT_CHECKLIST_2026-12-29.md)

| Data | What exists | Limits and next work |
|---|---|---|
| Original reviews | 214 real review records across 43 places; archived extraction and embedding experiments | Not a new Place Pulse-linked cohort; proposed original/linked-statement encoding remains to be specified and validated |
| Place Pulse release | Georeferenced images and human comparisons; [release audit](../../references/P3/PLACE_PULSE_RELEASE_AUDIT_2026-11-30.md) and [density census](../../project_plan/P2_locations/evidence/image_density/README.md) | Local locations and review associations must be constructed |
| Human-derived six-dimensional pilot | [100 image records](../../project_plan/P3_targets/evidence/pilot_2026-12-07/README.md), 86 complete and 14 partial, with uncertainty/counts/masks | No benchmark split, local aggregation, image pixels, CLIP extraction or model training |

Fixed order: safe, lively, beautiful, wealthy, boring, depressing. Ratings are relative human-comparison estimates, not absolute intensity or probabilities. Missing entries remain masked; zero votes do not establish neutrality. Stored-rating discrepancies are documented. [Processing tools](../../tools/placepulse/README.md) reproduce the pilot using the unchanged original rating implementation.

Before training, define geographic splits and a compatible rating-fitting protocol, local boundaries, rated-view target aggregation and coverage. Do not reuse all-vote pilot scores as untouched evaluation labels after training on those same votes. Place Pulse images' human ratings do not automatically validate the whole location's enduring character.

Reviews remain inputs during training and final inference. Their environmental, experiential and emotional content can be encoded without first generating six ground-truth scores. Review emotion vectors remain supporting observations. Existing LLM probabilities and representativeness scores are not adopted reliability weights. Read the [completed studies](../../references/EXPERIMENT_CATALOG.md) before revisiting model choice or weighting.

