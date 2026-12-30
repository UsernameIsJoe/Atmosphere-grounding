# Reproduction and working with the archive

[Overview](../README.md) · [Current status](STATUS.md) · [Experiment guide](../references/EXPERIMENT_CATALOG.md).

## Check the reorganized repository

From the repository root:

```bash
python tools/check_repository.py
```

The standard-library checker verifies all original file hashes, unchanged promoted helpers/figures, current local links and Python syntax. It does not scan or rewrite historical prose, run models, collect reviews or use paid compute.

## Reproduce the Place Pulse audit

See [the audit tool guide](../tools/placepulse/README.md). Supply the extracted release metadata locally; the original image/vote download is not copied into this repo.

```bash
python -m pip install -r tools/placepulse/requirements-audit.txt
python tools/placepulse/audit_release.py /path/to/extracted/release --replay-wealthy
```

Counts and the wealthy rating replay can be compared with [saved results](../evidence/placepulse/audit_summary.json). No perception model is trained.

## Run earlier code in its preserved layout

The complete original repository layout lives at [archive/pre_milestone_2026-11-30](../archive/pre_milestone_2026-11-30). Its scripts commonly resolve files relative to their own repository root or the current directory. Enter that directory first:

```bash
cd archive/pre_milestone_2026-11-30
python -m pip install -e '.[dev]'
python -m pytest -q
```

For just the source-offset/abbreviation regression checks:

```bash
python -m pytest -q tests/test_stage1a_panel_pilot.py
```

The old package, fixture CLI, configurations, data and test suite are preserved together. They implement earlier pilot designs. Running their tests checks software behavior, not the validity of the new place-perception model.

The 52 historical experimental workflow definitions are preserved inside the snapshot. They are no longer registered as current GitHub Actions workflows. The current workflow checks repository navigation/preservation; it does not rerun old model experiments.

## Experiment-specific artifacts

The [key-experiment guide](../references/EXPERIMENT_CATALOG.md) links the relevant original reports. Follow each report's frozen protocol, model revisions, source hashes, raw-archive extraction instructions and runtime assumptions. Some original reports explicitly note external Actions artifacts or local ZIPs not committed to the repo; preserving the repo cannot recover those external bytes.

The embedding report and analysis inputs precede the abbreviation fix. The corrected segmenter is preserved, but regeneration of embedding scores is still pending. Do not overwrite the recorded results while re-running a changed protocol.

Model inference, new review collection, paid resources and end-to-end training are outside this cleanup. Reproduction commands here provide offline checks and an entry point to the original experiment instructions.

## Find an old path

Every pre-cleanup tracked file has the same relative path beneath the snapshot. For example, the former scripts/stage1a_panel_pilot.py is now archive/pre_milestone_2026-11-30/scripts/stage1a_panel_pilot.py. The [archive manifest](../archive/manifest.json) records every mapping and checksum. An immutable pre-cleanup GitHub view is linked in the [archive guide](../archive/README.md).
