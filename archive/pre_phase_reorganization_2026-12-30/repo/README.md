# Atmosphere Grounding

**Start here:** [12/19 execution plan](<12-19 execution plan/README.md>) is the highest-level working entry point for this project. Follow its stages and [execution register](<12-19 execution plan/EXECUTION_REGISTER.md>); this README is background and navigation.

Learn how visible environmental qualities and people's reported experiences jointly inform perception, using images and reviews **weakly associated by a defined local location**.

**Fresh development — December 19, 2026:** reviews now remain inputs during training **and final inference**. The previous requirement to predict without new reviews is superseded. Read [today's discussion record](docs/milestones/2026-12-19.md), then the [updated architecture](docs/topics/MODEL_ARCHITECTURE.md) and [GitHub Mermaid diagrams](docs/project_explained/README.md).

**Execution roadmap:** [Project plan, milestones and decision gates](<12-19 execution plan/README.md>) covers data access, location definition, codebook, CLIP/attributes, the first model and both later ambitions. Start with its [execution register](<12-19 execution plan/EXECUTION_REGISTER.md>). No new human annotation/validation campaign is required by the plan; existing Place Pulse references remain in use.

## Current direction

| Component | Proposed role |
|---|---|
| CLIP visual representations | Broad visual information alongside explicit attributes |
| Image attribute vectors | Environmental entities, properties/amounts, relationships and structure; a descriptive bridge to review evidence |
| Original-review embeddings | Preserve original language and context |
| Linked-statement embeddings | Preserve supported evidence–activity/experience–atmosphere/emotion relationships |
| Compact fusion MLP | Recommended starting candidate; train small modules with initially frozen encoders |
| Attribute-conditioned fusion | Candidate experiment connecting relevant review statements to corresponding attribute groups |

The two review representations are **not** three compulsory original/experience/emotion embeddings. Emotional language is included when present, without first requiring six extracted scores. See [review processing and an authentic example](docs/topics/REVIEW_PROCESSING.md).

The provisional outputs remain **safe, lively, beautiful, wealthy, boring and depressing**. Place Pulse supplies the only adopted human-derived emotion targets. Reviews supply predictive observations, not ground-truth labels. Both candidate architectures and the image-to-location transfer schedule remain unimplemented research proposals.

## What exists

- **214 authentic reviews across 43 places**, with earlier component experiments.
- A [100-image Place Pulse target-preparation pilot](evidence/placepulse/pilot_2026-12-07/README.md): **86 complete and 14 partial** vectors, with human-vote provenance, uncertainty and missingness.
- **No matched location–review training cohort or end-to-end model yet.** The much larger Place Pulse release does not automatically provide matched multimodal training examples.

## Short reading guide

1. Read [today's development](docs/milestones/2026-12-19.md), the [current guide](docs/README.md) and [status](docs/STATUS.md).
2. Read [review processing](docs/topics/REVIEW_PROCESSING.md), [architecture](docs/topics/MODEL_ARCHITECTURE.md), [diagrams](docs/project_explained/README.md) and [attributes/evidence definitions](docs/topics/SHARED_DIMENSIONS.md).
3. Before proposing experiments, consult the [completed-study index](docs/experiments/README.md) and linked original reports. Earlier experiments remain evidence, not discarded history.
4. Use the [checklist](docs/CHECKLIST.md) for open work. [Milestones](docs/milestones/README.md) are dated records; [archives](archive/README.md) preserve original artifacts.

| Directory | Purpose |
|---|---|
| `docs/topics/` | Current definitions and research candidates |
| `docs/experiments/` | Completed studies and their limits |
| `docs/milestones/` | Dated developments and decisions |
| `evidence/` | Reports, figures and processed pilot data |
| `tools/` | Current processing and verification tools |
| `archive/` | Preserved original implementation and experiments |

The [larger emotion-expansion ambition](docs/topics/REVIEW_VALIDATION_AND_EMOTION_EXPANSION.md) remains: build from a human-annotated foundation, investigate review-supported extension, and independently validate new outputs. More varied emotional inputs do not themselves validate new output categories.

## Repository checks

```bash
python tools/check_repository.py
```

This verifies original-file preservation, current navigation and helper syntax; it does not validate scientific claims. [Reproduce existing work](docs/REPRODUCING.md).
