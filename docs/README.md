# Current project guide

Updated December 19, 2026 (America/New_York). [Repository](../README.md) · [Status](STATUS.md) · [Checklist](CHECKLIST.md)

## Execution plan

Start with the [full project roadmap](<../12-19 execution plan/README.md>), [data/codebook contract](<../12-19 execution plan/DATA_AND_CODEBOOK.md>), [evaluation protocol](<../12-19 execution plan/EXPERIMENT_PROTOCOL.md>), [later extensions](<../12-19 execution plan/LONG_TERM_EXTENSIONS.md>) and [execution register](<../12-19 execution plan/EXECUTION_REGISTER.md>). The plan sequences work and defines evidence gates; it does not record completed training. No new human labeling or validation campaign is assumed. Existing human references and automatic diagnostic limitations are explicit.

## Read the fresh development first

[December 19: reviews become final model inputs](milestones/2026-12-19.md) records the change from the December 7–8 review-free C proposal. Images and reviews now remain available at final prediction. Compact fusion and attribute-conditioned fusion are research candidates, not implemented results or a final selection.

## Reading order and authority

1. Read [today's development](milestones/2026-12-19.md) and [status](STATUS.md) to separate decisions, recommendations and completed work.
2. Read [review processing](topics/REVIEW_PROCESSING.md), [architecture](topics/MODEL_ARCHITECTURE.md) and [diagrams](project_explained/README.md).
3. Consult [current topics](topics/README.md) for method, attributes/evidence, location definition and data.
4. Before proposing experiments, read the [completed-study index](experiments/README.md) and relevant full reports.
5. Use the [checklist](CHECKLIST.md) for unresolved dependencies and the [milestones](milestones/README.md) for dated records.

Current topic documents govern the design; user instructions supersede documents. Historical proposals describe their dates. Existing experiment results remain relevant with their original limitations. The [December 8 emotion-expansion note](topics/REVIEW_VALIDATION_AND_EMOTION_EXPANSION.md) retains the larger ambition, but its review-free C description is superseded.

## Current constraints

- A constructed local location associates many images and reviews; no individual image–review pairing is manufactured. Boundaries/radius remain open.
- Construct representative visual information before location emotion prediction.
- CLIP supplies complementary information; attributes bridge to text evidence rather than restrict all learned visual information.
- The proposed review inputs are original-text and linked-statement embeddings. Preserve evidence, activities/experience, atmosphere/emotion, targets, conditions and supported relationships; keep source traceability.
- Images and reviews remain inputs at inference. Review masking/visual-only distillation are optional future comparisons, not the primary deployment objective.
- Place Pulse supplies adopted human-derived targets and separately held-out evaluation. Review/LLM interpretations are not ground truth. The six outputs are separate dimensions, not a softmax.
- Place Pulse validates perceptions of sampled views; broader lived experience and additional emotion outputs need separate references.

## Updating the project

Change the owning topic, then reconcile status, checklist, diagrams and reading paths. Mark recommendations and open choices explicitly. Add dated development notes for meaningful shifts. Preserve original archived artifacts and completed-study results. Run `python tools/check_repository.py` for preservation/navigation; that check does not establish scientific consistency.
