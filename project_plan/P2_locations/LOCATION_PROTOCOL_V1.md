# P2 location protocol — locations-square-1.0

**Frozen pilot baseline on December 30, 2026.** [Protocol release](../PILOT_PROTOCOL_RELEASE_V1.md) · [Configuration](../../configs/locations/location_grid_v1.json) · [P2](README.md)

## Primary unit and membership

Use **non-overlapping 500 m-wide squares**, fixed at projected origin (0,0). For metric coordinates x,y, use floor(x/500), floor(y/500); cells are half-open. Current Cambridge preparation uses EPSG:26986; Philadelphia uses EPSG:26918 if this baseline is later applied there. Declare a suitable metric CRS before constructing a new area's cells; do not choose it or the origin using emotion outcomes.

This is an area-centered weak-association rule: the center-to-corner distance is about 354 m and the diagonal about 707 m. It does not guarantee every review anchor is within 500 m of every image. The unit contains collections of source anchors and camera coordinates, not individual review–image pairs. It is not a single-park listing or a 500 m-radius circle.

Each anchor/image belongs to one cell in the selected grid. Keep exact source IDs, review membership and seven-decimal coordinate aliases together. Preserve original review context, explicit alternative-place references, indoor/outdoor scope and temporal qualifiers. Nearby street views need not depict every park, class or experience; report representational coverage rather than requiring literal co-occurrence. ABC usefulness remains separate from location identity. See the [setting protocol](SETTING_CORRESPONDENCE_PROTOCOL.md).

## Frozen local engineering packet

Use the existing `w500_origin0` variant and its [three-area packet](evidence/cambridge_reuse_2026-12-30/development_packet.json): 40 original reviews, 10 unique PP images, eight source anchors. Its [membership](evidence/cambridge_reuse_2026-12-30/cell_source_membership.csv) is filtered to this variant; do not pool alternate grids. All members were inspected and mechanically checked. Keep original language, identity and source-use uncertainty fields.

The raw-coverage screen (three distinct PP coordinates, two anchors, ten raw reviews) identifies engineering cases only; it is not an eligible-review or statistically adequate benchmark threshold. The choice is a transparent development baseline after the recorded comparisons, not a claim of optimal geometry. It may change in a later version with a stated reason and rebuilt membership/targets. Closely spaced cameras and boundary sensitivity remain recorded.

## Splits and completion

Keep source-reuse/leakage components intact. Squares do not make adjacent areas independent; never randomly split overlapping anchors or treat the three current cells as three independent test regions. A benchmark requires declared geographic envelopes and the fixed 500 m exclusion guard between evaluation and training reference context, plus checks for source aliases/duplicates and spatial correlation. No benchmark train/test assignment is made by this release.

**P2 pilot protocol is complete.** No additional adaptive grouping or boundary optimization is needed before P4. The [older location-method proposal](../../docs/topics/LOCATION_GROUPING.md), 250/500 m circles, 350 m squares and shifted origins remain references or later comparisons. Dataset-wide membership and independent evaluation geography remain explicit prerequisites for P6/P7.
