"""Validate generated pilot exports against source IDs and independent vote counts."""
from __future__ import annotations

import argparse
import collections
import csv
import hashlib
import json
import math
from pathlib import Path


def check(root, output):
    def tsv(name):
        with (root / name).open(encoding="utf-8-sig", newline="") as f:
            yield from csv.DictReader(f, delimiter="\t")

    records = [json.loads(line) for line in (output / "image_emotion_vectors.jsonl").read_text().splitlines()]
    order = ["safe", "lively", "beautiful", "wealthy", "boring", "depressing"]
    names = {"safer": "safe", "livelier": "lively", "more beautiful": "beautiful", "wealthier": "wealthy",
             "more boring": "boring", "more depressing": "depressing"}
    studies = {r["_id"]: names[r["study_question"]] for r in tsv("studies.tsv")}
    locations = {r["_id"]: r for r in tsv("locations.tsv")}
    with (root / "image_index.csv").open(newline="") as f:
        images = {r["image_id"]: r for r in csv.DictReader(f)}
    selected = {r["image_id"] for r in records}
    assert len(records) == len(selected) == 100
    assert len({(r["latitude"], r["longitude"]) for r in records}) == 100
    assert {r["city_id"] for r in records} == {r["place_id"] for r in locations.values()}
    counts = collections.Counter()
    kept = 0
    for row in tsv("votes.tsv"):
        left, right, sid = row["left"], row["right"], row["study_id"]
        if (sid in studies and row["choice"] in ("left", "right", "equal") and left != right
                and left in images and right in images and left in locations and right in locations):
            kept += 1
            if left in selected:
                counts[left, studies[sid]] += 1
            if right in selected:
                counts[right, studies[sid]] += 1
    for row in records:
        iid = row["image_id"]
        assert row["emotion_order"] == order
        for key in ("emotion_vector", "uncertainty_vector", "observation_mask", "vote_count_vector"):
            assert len(row[key]) == 6
        assert row["latitude"] == float(locations[iid]["loc.0"])
        assert row["longitude"] == float(locations[iid]["loc.1"])
        # Filename decimal coordinates omit insignificant metadata float digits.
        assert math.isclose(row["latitude"], float(images[iid]["latitude"]), rel_tol=0, abs_tol=1e-9)
        assert math.isclose(row["longitude"], float(images[iid]["longitude"]), rel_tol=0, abs_tol=1e-9)
        assert row["archive_path"] == images[iid]["archive_path"]
        for i, emotion in enumerate(order):
            observed = counts[iid, emotion] > 0
            assert row["vote_count_vector"][i] == counts[iid, emotion]
            assert row["observation_mask"][i] == observed
            score, std = row["emotion_vector"][i], row["uncertainty_vector"][i]
            if observed:
                assert math.isfinite(score) and math.isfinite(std) and std > 0
            else:
                assert score is None and std is None
    with (output / "image_emotion_vectors.csv").open(newline="") as f:
        csv_rows = {r["image_id"]: r for r in csv.DictReader(f)}
    for row in records:
        for i, emotion in enumerate(order):
            entry = csv_rows[row["image_id"]][emotion]
            assert (float(entry) if entry else None) == row["emotion_vector"][i]
    manifest = json.loads((output / "manifest.json").read_text())
    for entry in manifest["outputs"]:
        assert hashlib.sha256((output / entry["name"]).read_bytes()).hexdigest() == entry["sha256"]
    summary = json.loads((output / "summary.json").read_text())
    assert kept == summary["cleaned_comparisons"]
    assert summary["source_comparisons"] == kept + summary["excluded_comparisons"]
    result = {"passed": True, "images_checked": len(records), "city_coverage": len({r["city_id"] for r in records}),
              "filename_coordinate_absolute_tolerance_degrees": 1e-9,
              "emotion_entries_checked": len(records) * 6, "independently_recounted_clean_comparisons": kept,
              "checks": ["unique IDs and distinct coordinates", "source image/coordinate joins", "all city coverage",
                         "question mapping (boring is not clean)", "independent raw-vote counts", "missing values and masks",
                         "finite ratings and positive uncertainty", "CSV/JSONL equality", "artifact SHA256 integrity"],
              "not_checked": ["human perceptual validity", "prediction accuracy", "rating order sensitivity", "image pixel contents"]}
    (output / "validation.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("metadata_dir", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    check(args.metadata_dir, args.output)
