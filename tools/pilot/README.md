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

## Setting and existing-corpus diagnostics

[Setting protocol](../../project_plan/P2_locations/SETTING_CORRESPONDENCE_PROTOCOL.md) separates weak area association, discussed referent, visual coverage and ABC usefulness. Diagnostic notes are not new model labels or verified identity.

- `setting_image_sample.py`: plans two named-footprint samples; optional `--fetch` retrieves only the six selected PP views, using bounded ranges and CRC checks.
- `check_setting_correspondence.py`: verifies existing source hashes, inspected pixels and candidate membership. No text/pixels are emitted. It needs the private source sample and source-pixel roots.
- `test_setting_correspondence.py`: six source-integrity and non-promotion fault tests.
- `cambridge_reuse_crosswalk.py`: joins the original 43 anchors/214 reviews to PP metadata, compares 250/500 m neighborhoods and retains four explicit nonoverlap grid diagnostics. Does not select on PP scores or make training pairs.
- `validate_cambridge_reuse.py`: independently recounts source joins, graph components, grid assignments and the frozen development packet.
- `fetch_pp_development_packet.py`: fetches at most 12 preselected PP source views from a fixed packet; raw pixels remain temporary local files. Packet rows never authorize review egress or a model run.

All these commands are CPU-only. The declared source-use, semantic and independence limitations remain; none silently advances a benchmark gate.
