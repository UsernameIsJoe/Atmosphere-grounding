# Existing-source setting audit — December 30, 2026

[Current P2](../../README.md) · [Correspondence protocol](../../SETTING_CORRESPONDENCE_PROTOCOL.md) · [Summary](summary.json) · [Validation](validation.json) · [Candidate status](candidate_status.csv)

**Executed: assistant inspection of all 60 existing Philadelphia reviews and 15 source images, including six newly retrieved diagnostic views.** No new reviews, human labels, model calls or perception targets were created. The owner ABC reference is byte-identical to its saved version.

## Review observations

The [source-hashed observation log](review_observations.json) records the entire 60-review sample. These are assistant development observations on the association axis, not A/B/C labels, a semantic gold set or measured model accuracy.

| Observation | Records |
|---|---:|
| Compatible source-context reading, still unverified | 53 |
| Referent unresolved, including mixed ambiguous fragments | 3 |
| Explicit business/other-setting referents | 2 |
| Insufficient setting-identity evidence | 1 |
| Source playground plus an explicit comparison park | 1 |

The two explicit business cases concern an auto-repair address and named retail/food businesses under the playground source anchor. These cannot automatically become playground attributes. Their membership in a broader neighborhood has not been established. A separate comparison case retains both source and other-place claims without transferring the latter.

Event/market experiences, classes, general staff experience and indoor/outdoor use are preserved as potentially complementary context. Vague or ambiguous identity does not erase useful content or turn an owner's A into C. No deterministic filter, prompt revision or new ABC label was fitted to these cases.

## Image coverage

The prior nine images were reread and their hashes/CRC checked. The new [six-image manifest](new_image_sample_manifest.json) fixes three nearest distinct camera coordinates to each of Woodland and Schuylkill Banks before inspection. ZIP ranges transferred 28,585,471 bytes including the central directory; no full archive or pixels are committed. This is a purposive diagnostic, not a visibility census or an independent human validation study.

- **Clark Park:** the closest earlier view shows a park-like edge approximately 6 m from the footprint. This is partial correspondence support, not whole-park coverage.
- **Woodland:** the three nearest-coordinate views, approximately 164/228/228 m from the footprint, show roads, housing or a bridge without identified playground facilities. All three belong to the existing 500 m candidate. Lack of a playground view limits park-specific representation; it does not automatically invalidate a declared neighborhood containing both streets and the playground.
- **Schuylkill Banks:** three footprint-nearest views lie approximately 36/38/40 m from the long footprint, but two are outside the current 500 m centroid candidate (approximately 1,129 m and 556 m from its anchor). Only one can count toward that existing candidate. A corridor-based replacement would need new membership and targets.
- **Rittenhouse/Fitler:** the earlier purposive views show surrounding streets and one open green edge of unresolved identity. No new full-park coverage claim follows.

[Image observations](image_observations.json) preserve source IDs, hashes, distances and actual candidate membership. Images and reviews are audited at source/area level; no individual review–image pairs are manufactured. All benchmark training-admission flags remain false.

## Reproduce

Use the [pilot tools](../../../../tools/pilot/README.md). `check_setting_correspondence.py` requires the private existing 60-review sample and local source pixels; it emits only fingerprints, counts and diagnostic observations. Six focused fault tests reject missing sources, changed text hashes, ABC/association confusion and accidental promotion of diagnostic records to verified identity or training admission.

The finite result is retained. Do not repeatedly tune prompts to these 60 examples or re-fetch the same images without a specific unresolved check. The [Cambridge reuse crosswalk](../cambridge_reuse_2026-12-30/README.md) tests whether the already collected alternative corpus offers a more practical area-level development path.
