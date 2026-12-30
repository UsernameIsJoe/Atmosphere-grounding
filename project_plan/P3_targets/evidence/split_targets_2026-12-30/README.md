# P3 split-aware target preparation — December 30, 2026

[Current P3](../../README.md) · [Target protocol](../../TARGET_PROTOCOL_V1.md) · [Summary](summary.json) · [Validation](validation.json) · [Provenance](manifest.json) · [Tools](../../../../tools/pilot/README.md)

**Executed on the existing raw PP votes, on CPU. No perception predictor was trained.** The original 100-image all-vote pilot remains preserved as component evidence; it is not reused as an independent benchmark.

| Check | Actual result |
|---|---:|
| Raw comparison rows reconciled | 1,555,561 |
| Valid comparisons before geographic separation | 1,546,009 |
| Comparisons fitting training references | 1,543,520 |
| Internal evaluation comparisons, all six dimensions combined | 0 |
| Held-out comparisons usable against frozen training references | 1,160 |
| Observed evaluation image × dimension entries, fixed-reference diagnostic | 236 / 240 |
| Observed evaluation location × dimension entries, fixed-reference diagnostic | 25 / 30 |
| Training ratings changed by held-out comparisons | 0 |

The conservative within-evaluation-only protocol produces no evaluation references. The second diagnostic first fits training ratings without any held-out endpoint, freezes the largest connected training comparison component per dimension, and then updates only held-out endpoints from their comparisons against those frozen anchors. Thirty-seven comparisons to non-dominant training components are not combined into that scale. This avoids using globally all-vote-fitted scores or feeding held-out judgments into training.

The fixed-reference result establishes numerical feasibility, not benchmark validity or calibrated uncertainty. Five location/dimension entries remain null because at least one member coordinate has no supported reference; do not fill them with zero or average only a favorable subset. The full location-target rule is coordinate-balanced and refuses to combine disconnected rating components. All candidate setting flags are unverified and all training-admission flags remain false.

Tables: [geographic-only image targets](image_targets.csv), [geographic-only location targets](location_targets.csv), [fixed-reference evaluation image targets](anchored_evaluation_image_targets.csv), [fixed-reference evaluation location targets](anchored_evaluation_location_targets.csv). The plain location table belongs to the conservative diagnostic; its 42 observed training entries are not an admitted training cohort. Both diagnostic paths are retained rather than overwriting the failed conservative result.

Validation independently recounts all partition ledgers, checks unique source-row coverage, endpoint isolation, coordinate aliases, masks, image observation counts and output hashes. It also recounts the 1,160 fixed-reference comparisons. Seven focused contract tests cover buffer boundaries, cross-partition exclusions, transitive overlap, missing coordinates and disconnected scales. The training-state digest is identical before and after held-out reference preparation. Large private temporary vote ledgers contain no voter identifiers and are not committed; manifests preserve their hashes and reproducible derivation from source bytes.

Still open: coherent setting membership, sufficient independent geography, intended-scale source delivery, full pixel caches, relative-date/capture-time compatibility and an uncertainty treatment for correlated location means. Fixed-reference TrueSkill uncertainty is conditional on its model and frozen anchors; it is not a calibrated geographic error bar. No generalized accuracy or full benchmark completion is claimed.
