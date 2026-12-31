# Defining training locations: spatial grouping and descriptive similarity

**Start with the [P2 method and results report](../../project_plan/P2_locations/README.md): current joint process, flowchart, maps, tests and next work.** This topic retains the original proposal and technical background; the dated notes below are historical context.

Discussion date: November 30, 2026. [Milestone](../../references/design_history/2026-11-30.md) · [Method](METHOD.md) · [Checklist: L1](../../references/PROJECT_CHECKLIST_2026-12-29.md) · [Image spacing audit](../../project_plan/P2_locations/evidence/image_density/README.md).

**Current pilot baseline:** [locations-square-1.0](../../project_plan/P2_locations/LOCATION_PROTOCOL_V1.md) freezes fixed-origin non-overlapping 500 m-wide squares. The adaptive methods in this note remain discussion/reference candidates; no adaptive algorithm or circle radius is adopted. This note preserves the researcher's adaptive-grouping proposal, its motivation, and relevant literature for later method development and paper writing. No grouping model has been implemented or validated by this note.

**December 21 scope clarification:** [the pilot scope](../../project_plan/P2_locations/PILOT_SCOPE_AND_CITY_SELECTION.md) adopts 20 candidate groups, a 500 m association-search bound and comparison of 250/500 m neighborhood versions. Neither is a fixed final location radius. Begin with transparent fixed-neighborhood candidates; defer sophisticated adaptive grouping until a baseline exists. Descriptive disagreement can be complementary experience and must not automatically reject a review. Philadelphia is prioritized by measured PP spacing; the local crosswalk and district selection remain open.

**December 30 dynamic implementation:** [dynamic-region-0.2](../../project_plan/P2_locations/DYNAMIC_GROUPING_V0_2.md) now implements CPU-tested seeded growth/pruning, fixed-profile drift control, overlap tracking and retained fringe. [Actual results](../../project_plan/P2_locations/evidence/dynamic_cpu_2026-12-30/README.md) show limited descriptor influence and unvalidated semantics. Validated text descriptors and a real barrier layer are still pending; the square baseline is retained for comparison. The proposal below remains the conceptual reference rather than an implementation claim by itself.

## 1. What a training location represents

The training unit is a local area containing collections of Place Pulse images and eligible location-associated reviews. It need not be a one-to-one match between a Place Pulse record and a Google place. Several review-bearing places and several image coordinates may contribute to the same representative text and visual profiles.

Place Pulse judgments refer to displayed images, not to our constructed area. An area-level evaluation reference would need a defined aggregation of human judgments with uncertainty; agreement with that reference would not automatically validate every view or the place's enduring character. Enlarging an area to collect more observations does not resolve this distinction.

The checked release has one image per available image-record ID, with some different IDs sharing coordinates. Multiple records at a coordinate are not verified as multiple viewing directions. Count distinct coordinates as well as image records when assessing coverage.

## 2. Discovering candidate data groups

The proposed acquisition strategy is to identify promising Place Pulse coverage anywhere, inspect nearby Google review-bearing places, and retain spatial associations within candidate thresholds. There is no requirement to stay near Cambridge. Density helps prioritize the search but does not establish review availability or shared meaning.

Two spatial choices are separate:

- **Candidate association threshold:** how far a review-bearing place may be from an image or candidate area when searching for relevant observations.
- **Training-location extent:** the boundary of the collection summarized into representative vectors.

A nearby interior, service encounter, or disconnected street can concern a different setting. Review eligibility remains necessary. A Google establishment's coordinate is an association anchor, not a precise coordinate for everything discussed in its reviews.

## 3. Distance versus vector resemblance

Use geography to constrain possible membership and descriptive similarity to assess or refine spatial coherence. Distance alone can combine unrelated environments; similarity alone can combine visually similar but distant places.

Candidate grouping features are descriptive image attributes and text evidence categories. Emotion vectors, Place Pulse perception ratings, and agreement with the eventual prediction target should not determine boundaries: doing so would partly construct the answer being evaluated.

Before comparing modalities numerically, define a suitable similarity measure, scaling, missingness handling and source weighting. Shared category names do not establish that text mention scores and image measurements are interchangeable. The older E/T representation remains superseded.

Coherence need not mean identical content. Trees, buildings and people can coexist within one meaningful place. Avoid filtering observations simply because images and reviews disagree; disagreement and diversity may be real. Prefer setting boundaries and descriptive composition over requiring every point to have the same vector.

## 4. Researcher's adaptive-grouping proposal

Start with a provisional spatial neighbourhood, inspect descriptive vector resemblance, and adjust the neighbourhood's extent. It could become larger, smaller, irregular, or overlap another neighbourhood.

An example starting value discussed was **500 m radius**. This is not selected as the project's radius. It is also different from the earlier **500 m-wide square cells** used to illustrate coverage. Papers below do not establish either value as optimal.

A candidate procedure to investigate is:

1. Choose anchors and initial spatial neighbourhoods.
2. Summarize descriptive features and their internal variation, retaining modality coverage and missingness.
3. Consider adjacent observations for inclusion, or shrink/split an area at substantial setting changes.
4. Respect physical barriers and a maximum spatial extent; do not allow chains of locally similar points to grow indefinitely.
5. Retain groups meeting separately defined coverage requirements for images and eligible text. Insufficient coverage need not force expansion into an unrelated environment.

These steps describe a proposed adaptation, not the exact behavior of an existing off-the-shelf algorithm. Seed choice, similarity, growth/pruning, stopping rules and handling of conflicting constraints remain open.

### Overlap

Overlap is allowed as a candidate design, not yet required. Keep observation IDs and membership weights so reused images, reviews and establishments remain traceable. Overlapping groups are not independent examples. Shared observations and strongly correlated neighbouring groups must not leak across training and evaluation splits. Near-duplicate groups should not inflate the apparent sample count.

## 5. Algorithms worth investigating

| Candidate | Established mechanism | Possible project role | Adaptation / limits |
|---|---|---|---|
| **Seeded region growing** [1] | Expands regions from seeds by adding adjacent observations according to similarity to the region. Originally presented for image segmentation, with a graph-based generalization. | Closest starting point for the researcher's anchor-based, adaptive-boundary idea. | Applying it to geographic multimodal observations requires a neighbourhood graph and chosen descriptors. The original method partitions observations; overlap, radius bounds, pruning and modality-specific coverage rules are additional design choices. |
| **SKATER** [2, 4] | Builds a spatial connectivity graph, derives a minimum spanning tree and partitions it to reduce within-region attribute dissimilarity. | A non-overlapping spatial-regionalization comparison. | Spatial adjacency must be defined. Region count/size settings and handling of sparse observations need specification. Contiguity alone does not bound geographic diameter; size constraints in an implementation may not always be satisfied. |
| **Max-p regionalization** [3] | Maximizes the number of contiguous regions satisfying a minimum extensive-attribute threshold, with homogeneity used to distinguish solutions. | Particularly relevant to balancing location count against sufficient data per location. | Canonical formulation partitions elementary geographic areas and uses one extensive-attribute threshold. Separate image and review-place minima, maximum extent, missing modalities and overlap are not automatic features; they need adaptation or additional checks. |

**Suggested investigation order, not a researcher-approved selection:** seeded region growing for adaptive boundaries, compared with fixed-distance grouping and a non-overlapping regionalization approach such as Max-p. No adaptive algorithm has been selected; the primary pilot baseline is the frozen fixed-square rule.

## 6. What the earlier spatial literature contributes

Harvey et al. [5] relate block-level streetscape characteristics to crowdsourced perceived safety. This offers a precedent for local units shaped by urban form, not a validated review-association radius.

Kwan [6] explains the uncertain geographic context problem: an analyst's chosen boundary can differ from the environment actually relevant to an experience. This supports examining setting coherence rather than maximizing observation counts alone.

The literature motivates the approach; it does not prove that our image/review grouping is valid. Compare alternative scales and boundary placements on coverage, spatial extent, descriptive diversity, source reuse and independent evaluation. Do not choose boundaries by maximizing held-out emotion-label agreement.

## 7. Decisions still open

These concern optional adaptive extensions; they do not reopen the frozen P2 pilot baseline.

- Anchors or elementary spatial units; neighbourhood graph and physical barriers.
- Initial and maximum extent; whether boundaries are circular, corridor-shaped or irregular.
- Descriptive vector definitions, similarity metrics and treatment of legitimate heterogeneity.
- Separate minimum coverage requirements for distinct image coordinates, review-bearing places and eligible review records.
- Whether overlap is helpful; membership weighting, duplicate suppression and spatial split rules.
- How image-level human comparisons support evaluation of representative area profiles.

The pilot baseline is now fixed by locations-square-1.0. The adaptive proposal and its open choices remain optional reference material; they do not keep P2 pilot work open. Dataset-wide membership and independent splits are still required before a benchmark release.

## References

1. **Adams, R., & Bischof, L. (1994).** Seeded region growing. *IEEE Transactions on Pattern Analysis and Machine Intelligence, 16*(6), 641–647. [DOI: 10.1109/34.295913](https://doi.org/10.1109/34.295913). [Paper PDF](https://www.csd.uoc.gr/~hy471/papers/SRG.pdf). Primary algorithm reference; geographic overlap/growth constraints above are our proposed adaptations.
2. **Assunção, R. M., Neves, M. C., Câmara, G., & da Costa Freitas, C. (2006).** Efficient regionalization techniques for socio-economic geographical units using minimum spanning trees. *International Journal of Geographical Information Science, 20*(7), 797–811. [DOI: 10.1080/13658810600665111](https://doi.org/10.1080/13658810600665111). Primary SKATER reference.
3. **Duque, J. C., Anselin, L., & Rey, S. J. (2012).** The max-p-regions problem. *Journal of Regional Science, 52*(3), 397–419. [DOI: 10.1111/j.1467-9787.2011.00743.x](https://doi.org/10.1111/j.1467-9787.2011.00743.x). [Author-hosted paper PDF](https://sergerey.org/gph596s16/pdfs/Duque2012.pdf). Primary formulation; distinguishes coverage threshold, contiguity and homogeneity.
4. **Esri.** How Spatially Constrained Multivariate Clustering works. [Official documentation](https://doc.esri.com/en/arcgis-pro/latest/tool-reference/spatial-statistics/how-spatially-constrained-multivariate-clustering-works.html). Accessed November 30, 2026. Implementation guidance for SKATER, graph construction and cluster-size constraints; not validation of our proposed units.
5. **Harvey, C., Aultman-Hall, L., Hurley, S. E., & Troy, A. (2015).** Effects of skeletal streetscape design on perceived safety. *Landscape and Urban Planning, 142*, 18–28. [DOI: 10.1016/j.landurbplan.2015.05.007](https://doi.org/10.1016/j.landurbplan.2015.05.007). Local streetscape/block-scale precedent.
6. **Kwan, M.-P. (2012).** The uncertain geographic context problem. *Annals of the Association of American Geographers, 102*(5), 958–968. [DOI: 10.1080/00045608.2012.687349](https://doi.org/10.1080/00045608.2012.687349). Conceptual reference for uncertainty in contextual boundary selection.
