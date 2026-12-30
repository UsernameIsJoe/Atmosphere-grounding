# P3 target protocol — targets-anchor-1.0

**Frozen pilot protocol on December 30, 2026.** [Protocol release](../PILOT_PROTOCOL_RELEASE_V1.md) · [P3](README.md) · [Executed component validation](evidence/split_targets_2026-12-30/README.md)

## Reference fitting

Use only the audited Place Pulse human comparisons as the adopted emotion reference. Preserve the six dimensions and their directions: safe, lively, beautiful, wealthy, boring and depressing. Reviews are input evidence and do not supply emotion targets. Stored all-vote qscores are not untouched held-out labels.

Validate metadata hashes, study/question/ID joins, choices, ties and archive availability. Exclude unknown studies/endpoints, invalid choices, self-comparisons and missing archive images. Freeze membership, camera-coordinate aliases, geographic envelopes and the excluded evaluation guard before fitting. Never choose boundaries from emotion agreement.

**Primary method: frozen training anchors.** Fit the preserved original TrueSkill implementation in exported vote order, separately by dimension, using only comparisons whose two endpoints belong to training reference context. Held-out and guard endpoints do not update training states. Outside-city reference opponents may support training ratings without becoming multimodal training examples.

After training fitting, freeze all states. Select the largest training comparison component by endpoint count, with deterministic component-ID tie-break, independently for each dimension and without held-out outcomes. Reserved crossing comparisons may update only their held-out endpoint against anchors in that frozen component; discard the hypothetical anchor update. Exclude guard endpoints and unlinked anchor scales. Keep separate ledgers and verify identical training-state hashes before and after held-out reference preparation. The model, normalizer and training fitter never consume held-out judgments.

Within-evaluation comparisons remain reserved evaluation evidence. The conservative partition-internal-only fit is retained as a diagnostic alternative; its zero-comparison result is not overwritten. The primary frozen-anchor method was mechanically validated on the existing Philadelphia diagnostic, yielding 25/30 supported location/dimension entries from 1,160 reserved comparisons. That fixture uses the older circle memberships and is not the current Cambridge square-grid dataset. The [original diagnostic specification](https://github.com/UsernameIsJoe/Atmosphere-grounding/blob/d157fba850c51dd2e959e806378585ddaa7618a9/project_plan/P3_targets/TARGET_PROTOCOL_V1.md) remains immutable.

## Aggregation, masks and uncertainty

For each location/dimension, first average supported image-record scores within each distinct camera coordinate, then weight coordinates equally. A target is observed only when every member coordinate has a supported score on one connected/anchored scale. Otherwise retain null, an explicit reason and a false mask. Do not fill with zero, average a favorable subset, combine disconnected scales or force six complete values. A partially observed location can contribute its observed dimensions; an entirely missing target supplies no target loss.

Retain per-image posterior standard deviation, observation counts, component IDs and location support. These are conditional model uncertainties, not calibrated independent confidence intervals for a correlated location mean. Sparse views, unknown capture time and replay-order sensitivity remain disclosed. Unknown aggregate covariance is a limitation rather than a reason to keep the pilot specification open.

Fit normalization on admitted training-location targets only, separately per dimension; freeze it for later application. No normalizer was fitted in the diagnostic because no training dataset was admitted. Do not independently standardize evaluation targets to manufacture comparability. Use masks in losses and metrics. Prioritize reserved pairwise ordering and report ties separately; cross-partition raw RMSE or calibrated location intervals require additional justification.

## Pilot completion and later application

**P3 pilot protocol is complete.** Missing dimensions are allowed by design. Existing implementation and validation receipts establish component engineering behavior, not predictor accuracy. Applying the protocol to the finalized square-grid cohort, assigning release splits and regenerating the corresponding target tables are dataset-release execution tasks. No unified frozen multimodal dataset is claimed here. Membership changes require new hashes, splits and regenerated targets; do not attach the old circle target table to the new square cells.
