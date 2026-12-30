# Bounded P1–P3 preparation

[Primary plan](../../project_plan/README.md) · [P2](../../project_plan/P2_locations/README.md) · [P3](../../project_plan/P3_targets/README.md)

This CPU-only tool reuses cached PP metadata and the frozen 15-candidate geography. It verifies source hashes, expands coordinate aliases, checks overlapping groups, assigns whole geographic envelopes, excludes a 500 m evaluation guard, partitions every vote, and fits ratings separately. It does not collect reviews, read review text, publish voter IDs, call a model or create a verified matched dataset.

```bash
python -m pip install -r tools/pilot/requirements.txt
python tools/pilot/test_p123.py
python tools/pilot/prepare_p123.py --metadata /path/to/pp_metadata --output /tmp/p123_fresh
python tools/pilot/validate_p123.py --output /tmp/p123_fresh
```

Use an empty output directory. The source directory must contain the original acquisition manifest, studies, places, locations, votes, qscores and image index. Original source hashes must match. The default configuration is [pilot_closure_v1.json](../../configs/placepulse/pilot_closure_v1.json).

The primary diagnostic excludes all train/evaluation-crossing votes. A secondary diagnostic freezes training ratings and updates only the held-out endpoint using cross-partition comparisons to the largest training comparison component. Never feed these held-out judgments back into training. Do not substitute globally fitted scores for this procedure.

The output includes large temporary partition ledgers without voter identifiers. Keep these local; only compact derived tables, manifests, validation receipts and summaries are committed. Reproduction requires the separately acquired source metadata. Public source hashes do not provide raw-data access.

All candidate setting memberships remain unverified and training admission is false. Radius, buffer and two-window choices are diagnostic settings, not proof of adequate independence or the final location method. Missing or disconnected-scale targets remain null; uncertainty in image ratings is not an independent confidence interval for a location mean.
