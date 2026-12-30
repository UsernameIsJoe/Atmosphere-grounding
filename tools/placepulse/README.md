# Place Pulse metadata audit

[Current report](../../references/P3/PLACE_PULSE_RELEASE_AUDIT_2026-11-30.md) · [Saved audit](../../evidence/placepulse/audit_summary.json) · [General reproduction guide](../../docs/REPRODUCING.md).

These two Python files are unchanged copies of the tested audit and the attributed original platform rating implementation. They inspect locally supplied metadata; they do not download images/reviews or train a perception model.

From the repository root:

```bash
python -m pip install -r tools/placepulse/requirements-audit.txt
python tools/placepulse/audit_release.py /path/to/extracted/release --replay-wealthy
```

The directory must contain studies.tsv, locations.tsv, votes.tsv and qscores.tsv from the lab-linked archive. Counts use the standard library; the optional wealthy replay requires NumPy and SciPy. The requirement pins reproduce the environment used for the recorded replay.

The tool counts questions/locations/ratings/responses, malformed choices, missing location references and zero-vote score entries. The replay uses the original platform updates in exported vote order. It does not automatically repair disputed exports or create a cleaned evaluation benchmark.

The image census in the saved report was a separate ZIP-directory/filename audit. This helper does not regenerate that census. Its original metadata hashes and method are recorded in the report and saved summary.

## December 7 data-processing pilot

The [executed 100-image pilot](../../project_plan/P3_targets/evidence/pilot_2026-12-07/README.md) adds new tools without changing either original audit implementation:

- `fetch_metadata.py`: range-fetch metadata and an image filename index, validating ZIP CRCs and known hashes. Does not fetch image pixels.
- `build_rating_pilot.py`: replay all six human comparison histories, log exclusions, and export a deterministic 100-image sample with relative scores, uncertainty, vote counts and masks.
- `validate_rating_pilot.py`: independently recount source observations and check joins, missingness, CSV/JSONL consistency and artifact hashes.
- `plot_rating_pilot.py`: visualize coverage, uncertainty and stored-rating reproduction; requires Matplotlib.

```bash
python tools/placepulse/fetch_metadata.py /tmp/placepulse_metadata
python tools/placepulse/build_rating_pilot.py /tmp/placepulse_metadata --output /tmp/placepulse_pilot
python tools/placepulse/validate_rating_pilot.py /tmp/placepulse_metadata /tmp/placepulse_pilot
```

The saved run has 86 complete vectors and 14 partially observed vectors across 56 cities. It is preparation for later location aggregation, not a trained model or a split evaluation benchmark. See the report for the all-category stored-score discrepancies and limitations.

## Re-rank saved city spacing for pilot selection

```bash
python tools/placepulse/screen_pilot_cities.py project_plan/P2_locations/evidence/image_density/density_results.json project_plan/P2_locations/evidence/image_density/city_screening_2026-12-21.csv
```

This standard-library tool ranks existing city summaries by the percentage of anchors with at least four other coordinates within 500 m. It does not collect images/reviews or measure POI match yield. See the [scoped pilot report](../../project_plan/P2_locations/PILOT_SCOPE_AND_CITY_SELECTION.md).
