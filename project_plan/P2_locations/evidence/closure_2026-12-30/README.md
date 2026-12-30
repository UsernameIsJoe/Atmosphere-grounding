# P2 geographic baseline closure — December 30, 2026

[Current P2](../../README.md) · [Geometry receipt](geometry_receipt.json) · [Candidate admission ledger](candidate_admission.csv) · [Split membership](candidate_split_membership.csv) · [P3 measured results](../../../P3_targets/evidence/split_targets_2026-12-30/README.md)

The fixed-neighborhood baseline, overlap groups and development split are now executable. **This closes the geometry implementation, not G2's setting-correspondence gate.** The active [location-method discussion](../../../../docs/topics/LOCATION_GROUPING.md) is retained; sophisticated adaptive grouping remains deferred until a justified baseline exists.

| Diagnostic radius | Shared-image components | Largest component |
|---|---:|---:|
| 250 m | 12 | 2 sites |
| 500 m | 3 | 9 sites |

The 500 m variant is the primary engineering diagnostic, not a finalized training-location radius. Image aliases at the same coordinate are expanded and kept together. Center City is assigned to training and West Philadelphia to development-evaluation as whole windows. Evaluation images occupy the union of 500 m circles around its five anchors, surrounded by an additional 500 m excluded guard. No image/coordinate alias crosses the partitions. Distance is projected in UTM18N; the earlier independent geodesic check remains a separate receipt.

There are 15 candidate sites, 121 distinct candidate image IDs/coordinates, and only two geographic windows. The minimum shared-image grouping is three components; these are not three proven independent settings. No third untouched test region is claimed. All settings remain unverified and all 15 training-admission flags remain false. The 20-candidate discovery aim has not been met; no candidate is fabricated to reach it.

A review-rich park listing and nearby street images are not sufficient evidence of shared setting. The next bounded task is correspondence at actual candidate settings, using legitimate street-oriented anchors where appropriate, then rebuilding memberships and whole-source partitions before P6. Do not shrink/expand boundaries or choose groups by emotion agreement, and do not repeat the old geometry audit without a changed input or specific unresolved check.
