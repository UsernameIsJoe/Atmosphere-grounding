# Atmosphere Grounding

Learn how the visible qualities of a place relate to people's reported perceptions, using images and reviews **weakly associated by location**. The intended result is a model that predicts perception from visual information without requiring a new review at inference.

**Current design: December 7, 2026.** See the [current guide](docs/README.md); November 30 is a dated milestone. The provisional targets are **safe, lively, beautiful, wealthy, boring and depressing**, following Place Pulse. Earlier calm/inviting/safe experiments are component pilots; they do not define the new project's full scope.

## Where the project is

Text extraction, review eligibility, probability stability and segment representativeness have been investigated. The released Place Pulse files and human-rating provenance have been audited. **The new location-linked review/Place Pulse dataset and end-to-end perception model have not been built or validated.**

**December 7 data update:** [100-image Place Pulse vector pilot](evidence/placepulse/pilot_2026-12-07/README.md) executed for all six dimensions: 86 complete vectors, 14 partial, with human-vote provenance, uncertainty and validated masks/counts. This prepares image targets for later location aggregation; it does not create local review/image groups.

Current visual components:

| Route | Proposed role |
|---|---|
| Explicit visual attributes → location representative → perception | Descriptive bridge to review evidence; not an exhaustive visual bottleneck |
| CLIP image encoder → location aggregation → perception | Favored complementary visual channel; exact fusion and training role remain unselected |

Final inference remains location-based. Candidate C combines supporting image-level and location-level training, using Place Pulse-derived emotion targets only. Reviews supply supporting evidence/emotion inputs. No individual image–review pairing is assumed. See the [architecture discussion](docs/topics/MODEL_ARCHITECTURE.md).

**Latest research discussion:** [Review validation and expansion beyond human-annotated emotions](docs/topics/REVIEW_VALIDATION_AND_EMOTION_EXPANSION.md) records the larger ambition: start from human-grounded learning, use review evidence to extend emotional coverage, and independently validate the extension. The six-dimensional architecture remains the working candidate; an expansion protocol has not been adopted.

## Short reading guide

1. Start with the [current project guide](docs/README.md) and [status](docs/STATUS.md).
2. Follow [current topics](docs/topics/README.md) for attributes/evidence, the CLIP-inclusive architecture, location grouping and data.
3. Before suggesting new experiments, read the [completed-experiment index](docs/experiments/README.md) and its linked original reports.
4. Use the [checklist](docs/CHECKLIST.md) for ongoing tasks. [Milestones](docs/milestones/README.md) are dated snapshots; the [archive](archive/README.md) preserves original proposals, code and experimental evidence.

| Area | Purpose |
|---|---|
| `docs/topics/` | Current design, definitions and open technical choices |
| `docs/experiments/` | Completed studies and links to full protocols/results |
| `docs/milestones/` | Dated project decisions; superseded where current topics differ |
| `evidence/` | Reports, figures and processed pilot data |
| `tools/` | Runnable current processing and verification tools |
| `archive/` | Preserved historical files; relevant findings remain linked from the experiment index |

[Updated diagrams](docs/project_explained/README.md) · [Reproduce work](docs/REPRODUCING.md)

## Research question

Does the emotional information extracted from reviews correspond sufficiently to the visual information available for the same locations to support useful prediction on unseen places and images?

Place Pulse supplies human comparisons of **particular images**. Processing comparisons into statistical targets has established precedents; the remaining project-specific question is how well that image-level reference validates a representation learned from place-level observations.

## Repository checks

```bash
python tools/check_repository.py
```

This checks current navigation and verifies that every original tracked file is preserved unchanged in the archive. It performs no model inference or data collection.
