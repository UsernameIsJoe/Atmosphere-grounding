# Atmosphere Grounding

Learn how the visible qualities of a place relate to people's reported perceptions, using images and reviews **weakly associated by location**. The intended result is a model that predicts perception from visual information without requiring a new review at inference.

**Current milestone: November 30, 2026.** The provisional targets are **safe, lively, beautiful, wealthy, boring and depressing**, following Place Pulse. Earlier calm/inviting/safe experiments are component pilots; they do not define the new project's full scope.

## Where the project is

Text extraction, review eligibility, probability stability and segment representativeness have been investigated. The released Place Pulse files and human-rating provenance have been audited. **The new location-linked review/Place Pulse dataset and end-to-end perception model have not been built or validated.**

**December 7 data update:** [100-image Place Pulse vector pilot](evidence/placepulse/pilot_2026-12-07/README.md) executed for all six dimensions: 86 complete vectors, 14 partial, with human-vote provenance, uncertainty and validated masks/counts. This prepares image targets for later location aggregation; it does not create local review/image groups.

Current visual components:

| Route | Proposed role |
|---|---|
| Explicit visual attributes → location representative → perception | Descriptive bridge to review evidence; not an exhaustive visual bottleneck |
| CLIP image encoder → location aggregation → perception | Favored complementary visual channel; exact fusion and training role remain unselected |

Final inference remains location-based. Candidate C combines supporting image-level and location-level training, using Place Pulse-derived emotion targets only. Reviews supply supporting evidence/emotion inputs. No individual image–review pairing is assumed. See the [architecture discussion](docs/MODEL_ARCHITECTURE.md).

## Read the project

| What you want to understand | Start here |
|---|---|
| A visual introduction to the full project | [Project explained](docs/project_explained/README.md) |
| The agreed direction and its boundaries | [Milestone](docs/MILESTONE.md) |
| What exists, what was decided, and what is still open | [Current status](docs/STATUS.md) |
| Working tasks, decisions and updateable notes | [Project checklist](docs/CHECKLIST.md) |
| Representations, supervision and evaluation | [Method](docs/METHOD.md) |
| Candidate prediction models and training architectures | [Model architecture discussion](docs/MODEL_ARCHITECTURE.md) |
| Entity inventory, derived visual descriptors and shared text meanings | [Evidence and attribute design](docs/SHARED_DIMENSIONS.md) |
| Which tests matter and why earlier approaches changed | [Key experiments and past attempts](docs/EXPERIMENTS.md) |
| Original figures, reports and result data | [Evidence guide](evidence/README.md) |
| How to run checks or reproduce archived work | [Reproduction guide](docs/REPRODUCING.md) |
| Every original file, including older code and remarks | [Archive](archive/README.md) |
| What the cleanup changed and how preservation was checked | [Cleanup record](docs/CLEANUP.md) |

## Research question

Does the emotional information extracted from reviews correspond sufficiently to the visual information available for the same locations to support useful prediction on unseen places and images?

Place Pulse supplies human comparisons of **particular images**. Processing comparisons into statistical targets has established precedents; the remaining project-specific question is how well that image-level reference validates a representation learned from place-level observations.

## Repository checks

```bash
python tools/check_repository.py
```

This checks current navigation and verifies that every original tracked file is preserved unchanged in the archive. It performs no model inference or data collection.
