# P1 — Establish usable, traceable sources

[Project plan](../README.md) · [Process](#the-process) · [Inventory](#what-we-actually-have) · [Next work](#what-remains) · [Code and evidence](#code-and-evidence)

**Main P1 report — updated December 31, 2026.** The bounded **source-pilot-1.0 protocol is complete and frozen**. This means the existing-data scope, source records and provenance rules are settled; it does not mean a matched training corpus or independent benchmark has been delivered. P4 can proceed on its existing prepared packet.

## Purpose and handoff

P1 establishes what image, comparison and review data we actually have, where it came from, which setting it concerns, and what access/missingness limitations travel with it. P2 uses those source IDs and coordinates to define candidate locations. P3 uses the PP human comparisons as the adopted emotion reference. P4 processes review text as input evidence, never as emotion ground truth.

P1 owns source inventory and delivery. P2 owns location membership and correspondence. Keeping those responsibilities separate avoids treating a nearby review, a public page or an existing download as proof of a verified training example.

## The process

```mermaid
flowchart TD
    S["Existing source collections"] --> P["PP image metadata and human comparisons"]
    S --> R["Review records and establishment anchors"]
    P --> I["Inventory IDs, hashes, dates and missingness"]
    R --> I
    I --> C{"Source route and intended use documented?"}
    C -->|"Unresolved for expanded use"| H["Retain bounded evidence; track release blocker"]
    C -->|"Within documented scope"| D["Prepare traceable source packet"]
    D --> G["P2 setting and membership checks"]
    D --> T["P3 comparisons; P4 review processing"]
    G --> A{"Dataset admission conditions met?"}
    A -->|No| H
    A -->|Yes| F["P6 versioned matched release"]
```

This describes the source-to-release responsibilities, not a claim that every branch has been executed. Original sources remain preserved; unresolved delivery, setting or use questions are explicit rather than silently converted into admission. No new collection or external model run is authorized merely by this page.

## What we actually have

| Collection | Verified/documented scope | Current role | Important limit |
|---|---|---|---|
| Place Pulse release | Metadata and human-comparison hashes verified in the P2/P3 diagnostic; P3 reconciled 1,555,561 raw comparison rows | Image geography and adopted perception references | A metadata inventory is not a complete local pixel cache; capture-time compatibility remains unknown |
| Philadelphia review diagnostic | **60 records at two sites** in a 15-site candidate frame; unique source hashes reconciled | Prior source/setting and target-preparation diagnostic | Relative date labels; setting membership unverified; zero training admissions |
| Cambridge historical reviews | **214 reviews at 43 establishment anchors**; source metadata records 213 en and one pt | Existing local engineering corpus; current P2 test draws 40 reviews at eight establishments | Separate geography and cohort; not silently substituted for the Philadelphia benchmark |
| Owner P4 audit | **32 reviews / 73 audited units** | Development reference refining ABC definitions | An audit/reference, not a new independent source collection or untouched test set; do not add it to corpus totals |

![P1 source coverage: two of fifteen Philadelphia candidate sites have inspected reviews](figures/source_coverage.svg)

The chart is the **Philadelphia source inventory**, not Cambridge coverage. The December 30 receipt reports two of 15 candidate sites with inspected reviews, 13 without; all 60 inspected records have relative-only date labels, zero setting-verified records and zero training admissions. The P1 inventory was recounted during this documentation audit with the same 60-record/two-site result.

The older inventory's “nine diagnostic images” refers to that dated receipt, not a claim about the current total image availability after later P2 sampling. Subsequent image samples and the 31-view joint test have their own dated provenance. Neither constitutes a full release pixel cache.

### Source rules that remain in force

- Keep original IDs, hashes, supplied dates/languages and missingness. Review publication time is not PP capture time; visible copyright years do not resolve it.
- Record language separately from usefulness. Unsupported processing remains pending; do not manufacture ABC C labels.
- Owner authorization for bounded research remains in effect. Expanded-source delivery and documented source-use conditions are separate release questions; do not repeatedly ask for already granted permission.
- Preserve the existing raw-text storage boundary. New public summaries and manifests do not republish private review texts or human notes. The historical Cambridge snapshot remains preserved.
- A source-compatible review and a nearby image do not establish target identity, visual co-occurrence or automatic training admission.

## What remains

| Work | Status | Next meaningful action |
|---|---|---|
| Bounded source protocol and inventory | **Complete / frozen** | Use the [frozen protocol](SOURCE_PROTOCOL_V1.md); no redesign needed to proceed with the prepared P4 packet |
| Existing Cambridge engineering reuse | Available with source crosswalk | Carry provenance into [current P2 grouping](../P2_locations/README.md); keep pending referents/language visible |
| Intended-scale review delivery and setting coverage | Open | Document a traceable source route supplying coherent candidate settings before expansion |
| Full image cache and time compatibility | Open | Build the required cohort cache/manifest and retain unresolved timestamps explicitly |
| Matched corpus and independent geography | Not released | Apply [dataset-release requirements](../DATASET_RELEASE_BLOCKERS.md) before P6/P7 |

**P1 does not need more inventory prose to let P4 proceed.** The next source work is actual delivery/coverage for the chosen cohort, not automatically enlarging to hundreds of reviews or changing provider/city. The current inventory alone cannot settle those questions.

## Code and evidence

| Purpose | Direct link |
|---|---|
| Frozen source scope and rules | [SOURCE_PROTOCOL_V1.md](SOURCE_PROTOCOL_V1.md) |
| Executable bounded inventory recount | [source_inventory.py](../../tools/pilot/source_inventory.py) |
| Existing-corpus crosswalk and geometry diagnostics | [cambridge_reuse_crosswalk.py](../../tools/pilot/cambridge_reuse_crosswalk.py) · [validator](../../tools/pilot/validate_cambridge_reuse.py) |
| Verified inventory and source hashes | [inventory.json](evidence/bounded_source_inventory_2026-12-30/inventory.json) · [dated receipt](evidence/bounded_source_inventory_2026-12-30/README.md) |
| Source feasibility and use assessment | [original assessment](evidence/review_source_feasibility_2026-12-21/README.md) · [source-use matrix](evidence/review_source_feasibility_2026-12-21/source_use_matrix.json) |
| Existing Cambridge packet provenance | [source crosswalk and packet](../P2_locations/evidence/cambridge_reuse_2026-12-30/README.md) |
| Rebuild the coverage figure | [plot_phase_reports.py](../../tools/reporting/plot_phase_reports.py) · [figure provenance](figures/source_coverage_provenance.json) |

From repository root: `python tools/pilot/source_inventory.py --output /absolute/local/fresh_inventory`. This reads existing public hash/count tables, not raw private review text, and uses no GPU. The [release manifest](../pilot_protocol_release_v1.json) pins the frozen contract; new dataset scope requires its own version rather than overwriting it.
