# P2 — Define locations from images and reviews

[Project plan](../README.md) · [Process](#the-process) · [Maps](#where-we-tested) · [Results](#what-the-tests-show) · [Next work](#what-must-happen-next) · [Code and evidence](#code-and-evidence)

**This page is the main P2 method and results report.** Last updated December 31, 2026. Read it before developing location grouping. Dated folders under `evidence/` hold reproducibility records; they are not the main explanation.

**Current verdict: the joint dynamic method is a working development prototype, not the adopted final location definition.** Both image and Google-review place points participate in growth. Engineering checks pass, but some boundaries are unstable and missing/complementary modalities remain unresolved. The fixed square baseline stays frozen. P4 review validation and P5 attribute preparation can proceed alongside this work.

## What P2 does and why

P2 decides which geographically nearby observations can represent one location. That location is the weak association unit for images and reviews; it does not create individual image–review matches. Its membership controls the later location features, target aggregation and geographic evaluation split.

The intended location is a bounded spatial neighborhood with coherent **or legitimately complementary** evidence. A park can include trees, sports facilities and nearby building edges without every observation looking identical. A review's establishment pin is an anchor, not proof that every statement describes that setting. Distinct review establishments must contribute alongside image coordinates rather than being attached only after image grouping.

We start small, summarize all available initial observations, and consider nearby expansion. This avoids choosing a few random examples as the neighborhood's identity. Geographic support and evidence compatibility guide growth; uncertain candidates remain visible as fringe. PP emotion scores are reserved for later targets and evaluation, not for choosing membership.

### What is implemented versus still proposed

| Component | Current joint development implementation | Remaining work |
|---|---|---|
| Geographic nodes | Image camera coordinates **and** review establishments | Verify setting correspondence; real barrier information |
| Initial profile | All represented nodes within 250 m; balanced by modality and occupied spatial bins | Assess coverage and minority-profile behavior on new cases |
| Review representation | Real local MiniLM embeddings of complete contextual source chunks; chunks → reviews → establishments | Validated P4 linked/descriptive statements; source referents and conditions |
| Visual representation | Saved 11-category segmentation coverage proxies from real images | Full P5 entities, properties, amounts, relationships and spatial structure |
| Growth | Mixed spatial graph; similarity evaluated separately within each modality | Defensible cross-modal/complementary association and missing-modality handling |
| Minority evidence | Retained-profile variant compared with mean-only variant | No improvement demonstrated on this test frame |
| Uncertainty | Complete per-seed fringe, missing-modality records, original sources retained | Audit whether points belong together; distinguish complementary from unrelated evidence |
| Targets and splits | PP targets excluded from grouping; earlier fixed baseline preserved | Freeze final membership, regenerate compatible P3 targets, enforce source-overlap splits before P6 |

**This is not yet learned image–text alignment.** Text embeddings and image coverage vectors occupy different spaces. Their raw vectors are never directly compared. Review context can contain emotion; no review emotion vector or PP score is supplied as a grouping target. The original proposal to use PP emotion similarity as a grouping feature has not been adopted because membership should not be selected using the outcomes later evaluated.

## The process

This flowchart describes the **executed joint prototype**, including its unresolved branch. The eventual method needs a validated complementary-evidence decision; the current script does not silently implement one.

```mermaid
flowchart TD
    S["Source coordinates and provenance"] --> I["Image coordinates + saved coverage proxies"]
    S --> R["Review establishments + local text embeddings"]
    I --> A["All represented observations within 250 m"]
    R --> A
    A --> P["Separate spatially balanced modality profiles"]
    P --> C["Consider spatially connected candidates"]
    C --> B{"Within radius and diameter limits?"}
    B -->|No| F["Retain outside core or as fringe"]
    B -->|Yes| Q{"Initial and current same-modality similarity passes?"}
    Q -->|Yes| J["Add node; update profiles"]
    Q -->|"No or missing modality"| U["Keep unresolved fringe; preserve source"]
    J --> C
    C -->|"No additions or iteration cap"| O["Export core, fringe, missingness and provenance"]
    U --> C
    F --> C
```

After a membership version is validated and frozen, P3 can prepare compatible PP-based targets; P6 must group shared-source/overlapping locations appropriately for splits. The current experiment performs neither dataset admission nor predictor training.

### Executed rules

1. **Prepare the frame:** use the existing eight review establishments from the three-area Cambridge packet and all saved image coordinates within 500 m of any of them. Reviews are pooled at establishment level, not treated as independent geographic points. Record source hashes and temporary feature holds.
2. **Initialize:** include every represented node within 250 m. Initial nodes connect through the virtual seed center; this is neighborhood support, not a demonstrated pedestrian connection. All initial observations remain in the core. No arbitrary random representative is chosen.
3. **Balance:** pool chunks equally into each review, reviews equally into each establishment; within each modality, each occupied 100 m spatial bin has equal total profile weight. A dense cluster or long review therefore does not simply gain extra votes. Minority observations are retained rather than replaced by a winning category.
4. **Grow:** candidate nodes need a ≤250 m link to accepted support, ≤500 m distance from the seed, and ≤750 m pairwise diameter. Image candidates require Hellinger distance ≤0.30; review-place candidates require cosine ≥0.45, against initial and evolving same-modality support. Mean-only and retained-profile variants are compared. These thresholds are provisional engineering values.
5. **Stop and preserve:** stop when no additions occur or after 12 rounds. Missing, dissimilar and possibly complementary candidates remain auditable fringe; they are not automatically “irrelevant,” ABC C, or wrong-place labels. Real setting/barrier-driven shrink was not tested.

The initializer includes all available observations; it does **not** establish that each belongs to the same semantic location. That assumption itself needs the boundary audit below. No initial image modality means the current similarity rule cannot bootstrap image membership from review text.

## Where we tested

**40 original reviews / eight establishments; 35 reviews represented in temporary features; 31 actual image views / 30 distinct camera coordinates.** This is a bounded Cambridge development frame with overlap, not eight independent validation locations. The earlier image-led test used 43 anchors and 82 views; its totals must not be compared as if the two runs used the same frame.

![Cambridge coordinate map showing 30 image coordinates and eight numbered review establishments](figures/joint_source_map.svg)

The map uses actual source coordinates in EPSG:26986, displayed in kilometres, with north upward. It has no street basemap. Numbers match the table below; no inferred location polygon is drawn.

| Map ID | Review establishment | Initial nodes | Geography-only members | Joint-similarity members |
|---|---|---:|---:|---:|
| 1 | Robert Paine Square Playground | 3 | 7 | 7 |
| 2 | Sennott Park | 2 | 8 | 5 |
| 3 | Market Park / Arthur J. Shallow Playground | 4 | 10 | 9 |
| 4 | Greene-Rose Heritage Park | 5 | 10 | 9 |
| 5 | Clement Morgan Park | 3 | 10 | 5 |
| 6 | MIT List Visual Arts Center | 2 | 7 | 5 |
| 7 | Harvard-MIT Health Sciences and Technology | 2 | 6 | 2 |
| 8 | Killian Court | 4 | 6 | 6 |

Counts combine image-coordinate and review-place nodes. The two semantic variants give the same memberships here. A larger or smaller count is not a quality score.

Five source reviews are held out of these temporary features: an unresolved shopping/“Time square” referent under Killian Court, three HST reviews without scoped spatial experience for this test, and one Portuguese review pending language handling. These are assistant scope decisions, not owner ABC labels or a validated filter. The clean-bathroom experience remains included. Originals are preserved; see the [scope manifest](evidence/joint_cpu_2026-12-31/review_scope_manifest.json).

### Two cases that explain the behavior

![Coordinate maps comparing geography and joint similarity for Sennott and HST, including initial support, accepted nodes and fringe](figures/joint_membership_cases.svg)

**Sennott:** both variants start with two represented nodes. Geography reaches eight; joint similarity reaches five, including the Clement Morgan review-place node. Reviews genuinely affect growth rather than being attached afterward. We have not independently established that five is the correct membership.

**HST:** the initial 250 m neighborhood contains two review-place nodes and no image coordinate. Geography reaches six; joint similarity stays at two. The included clean indoor-bathroom report is legitimate experience, but it cannot generate an image profile. This is the clearest current limitation: missing or complementary modalities cannot be resolved by same-channel similarity alone. Neither automatic rejection of the review nor automatic acceptance of nearby street images is justified.

Blue circles are accepted image coordinates; orange squares are accepted review places; gray points are fringe. Gold outlines mark initial observations, stars mark seeds, and rings mark **search radii**, not validated geographic boundaries.

## What the tests show

| Same-frame control | Unique memberships | Seeds expanding | Image additions | Review-place additions |
|---|---:|---:|---:|---:|
| Geography only | 5 | 8/8 | 26 | 13 |
| Same-modality mean similarity | 6 | 7/8 | 15 | 8 |
| Retained-profile similarity | 6 | 7/8 | 15 | 8 |

Additions count assignments across seeds, including repeated sources. Six of eight semantic results differ from geography. The retained-profile variant changes zero memberships compared with the mean-only variant; no benefit from that extension is demonstrated here.

![Per-seed membership counts and the four seed-jitter overlap values for each tested establishment](figures/joint_robustness.svg)

| Check | Observed result | Interpretation |
|---|---|---|
| Source hashes, allowed input fields, initial retention, weight sums, input-order invariance, bounds, complete fringe, duplicate-node invariance | **8/8 engineering checks pass** | Confirms these implementation properties; not semantic correctness |
| Seed moves ±20 m in four directions; source nodes stay fixed | **32 perturbations; mean Jaccard 0.928, minimum 0.400** | Good average overlap hides HST’s 0.400 worst case; not robust enough to dismiss boundary sensitivity |
| Loosen text/image thresholds to 0.40/0.35 | **0/8 memberships change** | One limited sensitivity check |
| Tighten thresholds to 0.50/0.25 | **3/8 memberships change** | Rules still affect boundaries materially |
| Reverse image vectors among fixed image coordinates | **4/8 memberships change** | Image channel influences decisions; not a quality or statistical significance test |
| Reverse review vectors among fixed establishments | **5/8 memberships change** | Review channel influences decisions; not a quality or statistical significance test |
| Runtime | **About 1.3 seconds** | Local test/inference with cached weights and reused image features; excludes installation, downloads, image inference and full P4/P5 processing |

### What these results do not establish

There are no independently audited location-boundary labels, so there is no location accuracy or confusion matrix. These development-exposed, overlapping neighborhoods do not establish generalization, independence or absence of overfitting. Image features remain coarse model predictions; text features remain contextual embeddings rather than validated P4 output. Complementary association, actual barriers and setting-driven shrink remain untested. Zero groups were admitted to training.

## What must happen next

**Move from implementation checks to a bounded boundary audit, not an open-ended threshold search on these eight seeds.**

| Step | Concrete deliverable | Completion condition |
|---|---|---|
| 1. Inspect unstable and missing-modality cases | A finite table of source nodes, initial/core/fringe status and reasons, starting with the worst-jitter case and HST | Identify whether each change is evidence-supported or unresolved; do not turn assistant judgments into owner gold |
| 2. Specify complementary and missing-modality association | Versioned rules with explicit examples and failure behavior; connect P4/P5 representations when available | Legitimate experience is preserved without inventing image–review correspondence; uncertain joins remain explicit |
| 3. Freeze and test elsewhere | Unchanged config/code on separate geography, with overlap/source tracking and coverage/stability results | Report failures before retuning; no in-sample coherence claim substitutes for boundary quality |
| 4. Make the adoption decision | Written choice to retain the square baseline or promote a separately versioned dynamic membership | Appropriate setting evidence, split handling and compatible P3 target regeneration before P6 release |

P4 and P5 work can proceed alongside these checks. The current dynamic result should not silently become final dataset membership. The [dataset-release requirements](../DATASET_RELEASE_BLOCKERS.md) remain applicable.

## Code and evidence

**For development:** read this page → inspect the relevant case → edit the executable implementation/configuration → run the bounded checks → publish a separately versioned evidence receipt → update this page and the main plan. An evidence-only update is not sufficient when the active method changes. Keep the current method and next action visible here.

| Purpose | Direct link |
|---|---|
| Executable joint experiment | [test_joint_pilot.py](../../tools/locations/test_joint_pilot.py) |
| Joint experiment configuration | [joint_development_v03.json](../../configs/locations/joint_development_v03.json) |
| Rebuild these maps and charts from saved evidence | [plot_joint_report.py](../../tools/locations/plot_joint_report.py) |
| Raw results and reproduction details | [December 31 evidence receipt](evidence/joint_cpu_2026-12-31/README.md) |
| Per-seed core, additions and fringe | [memberships.json](evidence/joint_cpu_2026-12-31/memberships.json) |
| Machine-readable checks and comparisons | [summary.json](evidence/joint_cpu_2026-12-31/summary.json) |
| Figure inputs, hashes and coordinate convention | [joint_figure_provenance.json](figures/joint_figure_provenance.json) |
| Broader technical definition and retained original proposal | [Location grouping topic](../../docs/topics/LOCATION_GROUPING.md) |

From repository root, `python tools/locations/plot_joint_report.py` rebuilds the figures without inference or data collection. The dated receipt describes CPU model-cache reproduction and exact dependencies. No Runpod is used.

## Baseline and prior work

These records stay directly accessible for comparison. The current explanation is above; older dated specifications do not override it.

- **Frozen pilot baseline:** [square location protocol](LOCATION_PROTOCOL_V1.md) and [release manifest](../pilot_protocol_release_v1.json). Six pinned protocol/config/membership files remain unchanged.
- **Earlier image-led dynamic experiment:** [v0.2 rules](DYNAMIC_GROUPING_V0_2.md) and [43-anchor CPU results](evidence/dynamic_cpu_2026-12-30/README.md). This is prior development evidence, not the latest joint method.
- **Source and setting correspondence:** [protocol](SETTING_CORRESPONDENCE_PROTOCOL.md), [Philadelphia audit](evidence/setting_correspondence_2026-12-30/README.md), [Cambridge source crosswalk and original packet](evidence/cambridge_reuse_2026-12-30/README.md).
- **Earlier feasibility and split preparation:** [closure ledger](evidence/closure_2026-12-30/README.md), [pilot scope](PILOT_SCOPE_AND_CITY_SELECTION.md), [Philadelphia feasibility](evidence/philadelphia_feasibility_2026-12-21/README.md), [image density screen](evidence/image_density/README.md).
