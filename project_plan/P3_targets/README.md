# P3 — Build location targets from Place Pulse judgments

[Project plan](../README.md) · [Process](#the-process) · [Results](#what-was-executed) · [Missing targets](#which-targets-are-supported) · [Next work](#what-remains) · [Code](#code-and-evidence)

**Main P3 report — updated December 31, 2026.** The **targets-anchor-1.0 protocol is complete and frozen**. Its fitting, masking and aggregation behavior was tested on an older Philadelphia diagnostic. Targets for the current Cambridge square or experimental dynamic memberships have **not** been regenerated; no unified training dataset or perception predictor is claimed.

## Purpose and handoff

PP supplies pairwise human judgments of sampled images on **safe, lively, beautiful, wealthy, boring and depressing**. P3 turns those comparisons into supported reference scores and then aggregates them at a defined location. Reviews contribute input evidence, not adopted emotion targets.

P2 must supply the membership/version and source-overlap split information. P3 must keep held-out judgments from changing training references, preserve missing values and avoid combining unrelated rating scales. P6 later packages compatible targets, masks and features; a target-preparation result is not model accuracy.

## The process

```mermaid
flowchart TD
    S["Audited PP human comparisons"] --> V["Validate joins, choices, image IDs and source hashes"]
    M["Versioned P2 membership and geographic split"] --> P["Partition training, evaluation and guard endpoints"]
    V --> P
    P --> T["Fit training-only TrueSkill per dimension"]
    T --> F["Freeze training states and anchor component"]
    P --> R["Reserve held-out comparisons"]
    F --> E["Update held-out endpoint against frozen anchors"]
    R --> E
    E --> A["Pool image scores within camera coordinates"]
    F --> A
    A --> C{"All member coordinates supported on a compatible scale?"}
    C -->|Yes| O["Coordinate-balanced location target"]
    C -->|No| N["Null target + false mask + reason"]
    O --> D["P6 compatible target and support tables"]
    N --> D
```

Held-out comparisons update **only the held-out endpoint**; the hypothetical anchor update is discarded. Per-dimension anchor components are selected using training structure, not held-out outcomes. The conservative alternative using only within-evaluation comparisons is preserved as a failed diagnostic, rather than erased after adding the anchor method.

### Aggregation and leakage rules

1. Freeze membership, coordinate aliases, geographic envelopes and guard regions before target fitting. Do not select location boundaries using emotion agreement.
2. Fit the preserved TrueSkill implementation in exported vote order, separately by dimension, using training-context endpoints only. Held-out or guard endpoints never update training states.
3. Freeze training states. The largest training comparison component, with deterministic tie-breaking, defines the supported anchor scale for each dimension. Outside-city reference opponents can support ratings without becoming multimodal training examples.
4. First average supported image-record scores at the same camera coordinate, then weight distinct coordinates equally. This prevents repeated records at one camera point from receiving extra location weight.
5. If any member coordinate lacks a supported score, or scales are incomparable, emit null with its reason and false mask. Do not use zero, drop unfavorable members or force six complete values. Observed dimensions remain usable; an entirely missing target supplies no target loss.
6. Fit any later normalizer on admitted training-location targets only and freeze it for evaluation. **No normalizer was fitted here because no training cohort was admitted.** Image posterior uncertainty is conditional model uncertainty, not a calibrated location confidence interval.

## What was executed

The December 30 run used existing PP votes and the **older Philadelphia circle-membership diagnostic**. It did not use the current Cambridge square cells or new dynamic locations.

| Check | Actual result |
|---|---:|
| Raw comparison rows reconciled | **1,555,561** |
| Valid comparisons before geographic separation | **1,546,009** |
| Comparisons fitting training references | **1,543,520** |
| Internal evaluation comparisons across all six dimensions | **0** |
| Reserved comparisons usable against frozen anchors | **1,160** |
| Supported held-out image × dimension entries | **236 / 240** |
| Supported held-out location × dimension entries | **25 / 30** |
| Training states changed by held-out preparation | **0** |

![P3 comparison showing zero of thirty evaluation targets from within-evaluation comparisons and twenty-five from frozen anchors](figures/target_support.svg)

**Why the anchor method matters:** isolated evaluation geography had no within-evaluation comparison edges. Reserved judgments against already frozen training references could still support held-out image scores. That provides a numerical target route without feeding held-out judgments back into training; it does not establish independent geographic accuracy. Thirty-seven comparisons against non-dominant training components were excluded rather than merged onto an unsupported scale.

### Which targets are supported

![P3 mask showing observed and missing targets for five evaluation locations across six dimensions](figures/target_mask.svg)

This is a **support mask, not emotion magnitude or predictive performance**. Five location/dimension entries remain null because at least one member coordinate lacks support. That is intended protocol behavior, not a failed requirement to complete every dimension.

The conservative location table separately has 42 observed training entries, 39 missing-coordinate entries and nine incomparable-component entries; its evaluation support is zero. Those tables and the anchored diagnostic are retained separately. All candidate setting flags remain unverified and all training-admission flags are false.

### Verification and limits

The preserved receipt records independent recounting of partition ledgers, coordinate aliases, output hashes and the 1,160 reserved anchor comparisons, plus identical training-state hashes before/after held-out fitting. Seven focused contract tests cover guard boundaries, crossing exclusions, transitive overlap, missing coordinates, disconnected scales and valid means. This documentation audit reruns the seven local contract tests; it does not refit 1.5 million comparisons or claim a fresh full-data validation.

No full multimodal model was trained. Correlated location-mean uncertainty, adequate independent geography, coherent setting membership, source delivery and full cohort pixels remain unresolved dataset questions.

## What remains

| Work | Status | Next action |
|---|---|---|
| Bounded target specification | **Complete / frozen** | Use [TARGET_PROTOCOL_V1.md](TARGET_PROTOCOL_V1.md); do not reopen it merely because dimensions are missing |
| Component numerical implementation | Executed on the older diagnostic | Preserve both conservative and anchored results and their ledgers |
| Targets for finalized current membership | **Not generated** | Once P2 membership is chosen, version it, rebuild splits and run compatible target preparation |
| Normalization and training admission | Not performed | Fit only on admitted training targets at dataset release; preserve masks |
| Predictor accuracy and calibrated uncertainty | Not established | Evaluate later with appropriate reserved evidence; do not call target support model accuracy |

**Never attach the old Philadelphia circle target table to Cambridge square or dynamic locations.** A membership change requires new hashes, compatible target aggregation and split handling. P4 review validation can continue meanwhile.

## Code and evidence

| Purpose | Direct link |
|---|---|
| Frozen fitting, aggregation and masking protocol | [TARGET_PROTOCOL_V1.md](TARGET_PROTOCOL_V1.md) |
| Executable split/target preparation | [prepare_p123.py](../../tools/pilot/prepare_p123.py) |
| Independent output validator | [validate_p123.py](../../tools/pilot/validate_p123.py) |
| Focused contract tests | [test_p123.py](../../tools/pilot/test_p123.py) |
| Preserved rating implementation | [trueskill_original.py](../../tools/placepulse/trueskill_original.py) |
| Diagnostic configuration and reproduction guide | [pilot_closure_v1.json](../../configs/placepulse/pilot_closure_v1.json) · [tool guide](../../tools/pilot/README.md) |
| Executed results, source hashes and validation | [December 30 receipt](evidence/split_targets_2026-12-30/README.md) · [summary](evidence/split_targets_2026-12-30/summary.json) · [validation](evidence/split_targets_2026-12-30/validation.json) |
| Actual anchored location targets and masks | [anchored_evaluation_location_targets.csv](evidence/split_targets_2026-12-30/anchored_evaluation_location_targets.csv) |
| Rebuild the support figures | [plot_phase_reports.py](../../tools/reporting/plot_phase_reports.py) · [support provenance](figures/target_support_provenance.json) · [mask provenance](figures/target_mask_provenance.json) |

From repository root, run `python tools/pilot/test_p123.py`. A full rerun additionally requires the separately acquired metadata files described in the tool guide; hashes alone do not supply those bytes. Older work remains accessible: [December 7 component pilot](evidence/pilot_2026-12-07/README.md), [release audit](../../references/P3/PLACE_PULSE_RELEASE_AUDIT_2026-11-30.md) and [frozen release manifest](../pilot_protocol_release_v1.json).
