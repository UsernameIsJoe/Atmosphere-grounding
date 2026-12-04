# Shared evidence and image-attribute dimensions — candidate catalogue

Discussion date: December 3, 2026. [Overview](../README.md) · [Method](METHOD.md) · [Checklist](CHECKLIST.md) · [Milestone](MILESTONE.md).

**Status: working draft.** The researcher agreed with the four upper-level descriptor families. The 23 dimensions below are candidates for discussion and testing, not a frozen taxonomy or a validated extraction pipeline. Their final definitions, scales, extractors and aggregation remain open.

This catalogue aligns the meaning of text evidence and image attributes. A shared dimension identifies the subject of the evidence; it does not imply identical numerical values, complete observation in both modalities, or a verified segment–image pair. E/T is superseded and is not reintroduced here. Lighting is excluded from this proposed core catalogue.

## Candidate crosswalk

Text phrases below are illustrative examples, not excerpts from the research corpus. They indicate possible evidence about a dimension, not automatic labels or measurements.

| Upper category | Candidate dimension | Image-side attribute | Qualifying text evidence |
|---|---|---|---|
| **Entities/content** | Vegetation presence | Visible vegetation | Trees, grass, planting mentioned |
| | Water presence | Visible water body or feature | River, pond, fountain mentioned |
| | Buildings/frontage | Visible buildings and façades | Buildings, façades, storefronts discussed |
| | Pedestrian infrastructure | Paths, sidewalks, crossings | Walking routes or crossings discussed |
| | Furnishings/amenities | Seating, playgrounds, facilities | Benches, equipment or facilities discussed |
| | People presence | Visible people | People or groups mentioned |
| | Vehicles presence | Visible vehicles | Cars, buses or bicycles mentioned |
| **Properties/amounts** | Vegetation amount | Vegetation coverage | “Very green,” “few trees,” “little planting” |
| | People crowding | Visible concentration of people | “Packed,” “almost empty,” “crowded” |
| | Vehicle concentration | Visible concentration of vehicles | “Lots of parked cars,” “few cars” |
| | Relative building height | Apparent height/scale | “Tall buildings,” “low-rise buildings” |
| | Material composition | Visible brick, stone, glass, wood, etc. | Explicit material descriptions |
| | Physical condition | Visible damage, deterioration or upkeep | “Broken paving,” “well maintained” |
| | Litter presence/amount | Visible litter | “Rubbish everywhere,” “no litter” |
| **Relationships** | Pedestrian–vehicle separation | Barriers, buffers, separated routes | “Separated from traffic,” “cars share the path” |
| | Route obstruction | Objects occupying pedestrian routes | “Cars block the sidewalk” |
| | Canopy over seating/path | Visible canopy–amenity arrangement | “Benches beneath the trees” |
| | Frontage–street connection | Entrances/openings adjoining public space | “Shops open directly onto the street” |
| **Overall structure** | Openness/enclosure | Defined measures of visible spatial bounding | “Wide-open space,” “surrounded by buildings” |
| | Vertical emphasis | Dominance of vertical built form | “Towering buildings around the square” |
| | Frontage continuity | Continuous versus interrupted street edges | “An uninterrupted row of buildings” |
| | Sightline extent | Visible depth and obstructions | “Long views,” “cannot see around the corner” |
| | Visual complexity | Defined variety/detail measures | Explicit descriptions of visual intricacy or clutter |

These families are complementary, not mutually exclusive classes. One passage or image may describe entities, properties, relationships and overall structure simultaneously. Properties and relationships must retain the entities involved: vegetation amount is not an unspecified general density score.

## Rules for sharing dimensions across modalities

1. **Mention is separate from value.** “There are no trees” supplies vegetation evidence while reporting absence. Evidence membership, the expressed condition and emotion judgment must remain distinguishable.
2. **Unmentioned means unknown.** No mention of vegetation is not evidence of zero vegetation. Occluded or out-of-frame image content is also not established as absent from the whole location.
3. **Emotion cannot substitute for description.** “Peaceful” does not establish few people; “safe” does not establish pedestrian–vehicle separation. The model should learn their relationship rather than have it built into descriptive labels.
4. **Preserve proposition-level associations.** Link the emotion judgment to the description that supports it rather than attaching every emotion to every mentioned dimension.
5. **Retain eligibility and source context.** A descriptive label does not override the existing place-experience eligibility rules. Preserve the original span and review context for checking.
6. **Specify the measurement and its limits.** Image coverage is not land-area coverage; visible concentration is not population density; apparent verticality is not building height in metres. Broad text wording may support a qualitative condition without supporting a precise image statistic.

Illustrative passage:

> “The crowded square felt lively, but cars blocked the sidewalk.”

This discusses people crowding and route obstruction. The lively judgment is explicitly associated with the crowded square; the second clause does not itself establish a particular emotion. Keep those propositions distinct rather than distributing one emotion over the entire evidence vector.

## Items to resolve before freezing the catalogue

- Define each dimension's inclusion/exclusion boundaries, score meaning and missingness.
- Resolve overlap between relative building height and vertical emphasis, and between enclosure and sightline extent.
- Define what counts as visual complexity and whether everyday text descriptions support that specific measurement. “Busy” alone does not establish visual complexity.
- Specify entity references and relationship direction; an image-plane overlap does not automatically establish a physical relationship.
- Audit text evidence labels and image measurements on real observations. Common categories may be feasible with pretrained CV tools; each dimension still needs its own check.
- Decide whether to retain, merge, split or defer candidates after the audit. Do not assume all 23 will become permanent vector slots.

The next task is operational definitions and a small cross-modal audit. Checklist items **T3** and **I1** remain open. No model selection, prompt change, new inference or training is adopted by this document.
