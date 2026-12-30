# Repository cleanup record

November 30, 2026. [Overview](../README.md) · [Archive](../archive/README.md).

## What changed

The repository's reading path now starts with the milestone, current status, method and curated experiment guide. Important existing figures are copied into the evidence guide. The Place Pulse audit remains directly runnable under tools/placepulse. The full older implementation and all historical discussion/testing material are kept together in one preserved snapshot.

All 727 previously tracked files are retained unchanged, including the previous README, source code, data, configurations, tests, workflows, diagrams and raw experiment bundles. The archive manifest records old paths, new paths, checksums and Git blob identities. It is an archive within the current branch, not a reliance on Git history alone.

The 52 experimental workflow definitions remain in the snapshot. The current repository workflow checks navigation and preservation. Historical software runs from the preserved root so its relative code/data paths retain their meaning.

## Verification

- SHA-256 and byte-count verification of every original file.
- Checksums for unchanged promoted figures and audit helpers.
- Current local Markdown links and anchors, plus current helper Python syntax.
- Before/after comparison of the original offline test suite from its respective root.
- Archived abbreviation/source-offset tests and fixture pipeline checks.

The original test suite already had five failures before the cleanup: three sentence-input tests require spaCy, which is absent in the verification environment; two November 12 frozen-segment assertions expect the older 123-unit segmentation, whereas the later abbreviation repair now produces 121 units on that sample. Those frozen tests and results are preserved unchanged. The cleanup does not replace historical results or silently revise their expected hashes.

The archived suite retains the same 183 passes and five baseline failures. The promoted Place Pulse helper also reproduces the saved table counts and shared location/rating-replay metrics. The detailed check results are in [cleanup_verification.json](../evidence/cleanup_verification.json). They concern file preservation and software mechanics, not perception-model accuracy.

## What did not change

At the November 30 cleanup, scientific decisions remained those recorded in that dated milestone. No review was relabeled, no historical result was overwritten, no prompt/model configuration was migrated to six categories, and no new model inference or paid computation was launched.

## December 7 navigation and design reconciliation

Current work now lives in `docs/topics/`, completed-study navigation in `docs/experiments/`, and dated snapshots in `docs/milestones/`. The root README and current guide specify reading order and authority. The old milestone path redirects readers to the dated record. Current diagrams include complementary CLIP, linked evidence/conditions/emotions as supporting inputs, and Place Pulse-only emotion targets. Original archived files remain unchanged; relevant experiments remain linked from the current index. This documentation update performs no new training.


## December 19 development and navigation

The new [dated discussion](../references/design_history/2026-12-19.md) records reviews becoming final model inputs. Current architecture, review processing, diagrams, method, status, checklist, agent instructions and reading paths are reconciled. The December 8 expansion discussion is explicitly dated where its C premise is superseded. Archived experiments and processing implementations are unchanged; no training result is claimed.
