# Place Pulse metadata audit

[Current report](../../evidence/placepulse/README.md) · [Saved audit](../../evidence/placepulse/audit_summary.json) · [General reproduction guide](../../docs/REPRODUCING.md).

These two Python files are unchanged copies of the tested audit and the attributed original platform rating implementation. They inspect locally supplied metadata; they do not download images/reviews or train a perception model.

From the repository root:

```bash
python -m pip install -r tools/placepulse/requirements-audit.txt
python tools/placepulse/audit_release.py /path/to/extracted/release --replay-wealthy
```

The directory must contain studies.tsv, locations.tsv, votes.tsv and qscores.tsv from the lab-linked archive. Counts use the standard library; the optional wealthy replay requires NumPy and SciPy. The requirement pins reproduce the environment used for the recorded replay.

The tool counts questions/locations/ratings/responses, malformed choices, missing location references and zero-vote score entries. The replay uses the original platform updates in exported vote order. It does not automatically repair disputed exports or create a cleaned evaluation benchmark.

The image census in the saved report was a separate ZIP-directory/filename audit. This helper does not regenerate that census. Its original metadata hashes and method are recorded in the report and saved summary.
