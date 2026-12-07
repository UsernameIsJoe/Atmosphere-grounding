"""Replay human votes with the existing implementation; export 100 image vectors.

Replay the full comparison context, not just comparisons internal to the sample.
This prepares data; it does not fit or evaluate a perception-prediction model.
"""
from __future__ import annotations

import argparse
import collections
import csv
import hashlib
import json
import math
import platform
import statistics
import time
from pathlib import Path

import numpy
import scipy
from trueskill_original import trueskill

ORDER = ["safe", "lively", "beautiful", "wealthy", "boring", "depressing"]
QUESTIONS = {"safer": "safe", "livelier": "lively", "more beautiful": "beautiful",
             "wealthier": "wealthy", "more boring": "boring", "more depressing": "depressing"}
SEED = "placepulse-rating-pilot-2026-12-07"


def rows(root, name):
    with (root / name).open(encoding="utf-8-sig", newline="") as f:
        yield from csv.DictReader(f, delimiter="\t")


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def selected_images(images, locations, size):
    # Selection uses IDs, geography and availability only, never ratings/vote counts.
    rank = lambda r: hashlib.sha256((SEED + r["image_id"]).encode()).hexdigest()
    ordered = sorted(images, key=rank)
    chosen, seen_cities, seen_coords = [], set(), set()
    for image in ordered:
        loc = locations[image["image_id"]]
        coord = (float(loc["loc.0"]), float(loc["loc.1"]))
        if loc["place_id"] not in seen_cities and coord not in seen_coords:
            chosen.append(image)
            seen_cities.add(loc["place_id"])
            seen_coords.add(coord)
    if size < len(chosen):
        raise ValueError("Sample size must allow one image per city")
    selected = {r["image_id"] for r in chosen}
    for image in ordered:
        if len(chosen) == size:
            break
        loc = locations[image["image_id"]]
        coord = (float(loc["loc.0"]), float(loc["loc.1"]))
        if image["image_id"] not in selected and coord not in seen_coords:
            chosen.append(image)
            selected.add(image["image_id"])
            seen_coords.add(coord)
    if len(chosen) != size:
        raise ValueError("Not enough distinct coordinates")
    return sorted(chosen, key=lambda r: (locations[r["image_id"]]["place_id"], rank(r)))


def build(root, output, size=100):
    started = time.monotonic()
    output.mkdir(parents=True, exist_ok=True)
    studies = {r["_id"]: r for r in rows(root, "studies.tsv")}
    categories = {sid: QUESTIONS[r["study_question"]] for sid, r in studies.items()}
    assert set(categories.values()) == set(ORDER)
    locations = {r["_id"]: r for r in rows(root, "locations.tsv")}
    cities = {r["_id"]: r for r in rows(root, "places.tsv")}
    with (root / "image_index.csv").open(newline="") as f:
        images = list(csv.DictReader(f))
    image_ids = {r["image_id"] for r in images}
    assert image_ids <= locations.keys()
    chosen = selected_images(images, locations, size)
    raw_state, clean_state = collections.defaultdict(dict), collections.defaultdict(dict)
    raw_counts, clean_counts = collections.Counter(), collections.Counter()
    source_counts, accepted, excluded = collections.Counter(), collections.Counter(), collections.Counter()
    reason_counts = collections.Counter()
    exclusions = []

    def update(state, counts, sid, left, right, choice):
        winner, loser = (right, left) if choice == "right" else (left, right)
        current = state[sid]
        current[winner], current[loser] = trueskill.update_rating(
            current.get(winner, (trueskill.mu0, trueskill.std0)),
            current.get(loser, (trueskill.mu0, trueskill.std0)), choice == "equal")
        counts[sid, left] += 1
        counts[sid, right] += 1

    for number, row in enumerate(rows(root, "votes.tsv"), 1):
        sid, left, right, choice = row["study_id"], row["left"], row["right"], row["choice"]
        source_counts[sid] += 1
        reasons = []
        if sid not in categories:
            reasons.append("unknown_study")
        if choice not in ("left", "right", "equal"):
            reasons.append("invalid_choice")
        if left not in locations or right not in locations:
            reasons.append("unknown_location")
        if left == right:
            reasons.append("self_comparison")
        if not reasons:
            # Provenance replay includes valid metadata-only opponents, as the platform did.
            update(raw_state, raw_counts, sid, left, right, choice)
        if left not in image_ids or right not in image_ids:
            reasons.append("missing_archived_image")
        if reasons:
            excluded[sid] += 1
            reason_counts.update(reasons)
            exclusions.append({"source_row": number, "vote_id": row["_id"], "study_id": sid,
                               "left": left, "right": right, "choice": choice, "reasons": reasons})
        else:
            update(clean_state, clean_counts, sid, left, right, choice)
            accepted[sid] += 1
        if number % 250000 == 0:
            print("Replayed", number, "human comparison rows", flush=True)

    selected_ids = {r["image_id"] for r in chosen}
    stored_sample = {}
    stats = {sid: {"score_rows": 0, "matches_1e_6": 0, "zero_vote_rows": 0,
                   "zero_raw_observations": 0, "max_absolute_difference": 0.0,
                   "squared_difference_sum": 0.0, "endpoint_count_matches": 0} for sid in studies}
    for row in rows(root, "qscores.tsv"):
        sid, image_id = row["study_id"], row["location_id"]
        mu, sd = raw_state[sid].get(image_id, (trueskill.mu0, trueskill.std0))
        error = abs(mu - float(row["trueskill.score"]))
        st = stats[sid]
        st["score_rows"] += 1
        st["matches_1e_6"] += error < 1e-6
        st["zero_vote_rows"] += int(row["num_votes"]) == 0
        st["zero_raw_observations"] += raw_counts[sid, image_id] == 0
        st["max_absolute_difference"] = max(st["max_absolute_difference"], error)
        st["squared_difference_sum"] += error * error
        st["endpoint_count_matches"] += int(row["num_votes"]) == raw_counts[sid, image_id]
        if image_id in selected_ids:
            stored_sample[sid, image_id] = row

    records, wide, long = [], [], []
    by_emotion = {categories[sid]: sid for sid in studies}
    for image in chosen:
        iid = image["image_id"]
        loc = locations[iid]
        base = {"image_id": iid, "city": cities[loc["place_id"]]["place_name"],
                "city_id": loc["place_id"], "latitude": float(loc["loc.0"]),
                "longitude": float(loc["loc.1"]), "archive_path": image["archive_path"]}
        rec = dict(base, emotion_order=ORDER, emotion_vector=[], uncertainty_vector=[],
                   observation_mask=[], vote_count_vector=[])
        flat = dict(base)
        for emotion in ORDER:
            sid = by_emotion[emotion]
            count = clean_counts[sid, iid]
            mu, sd = clean_state[sid].get(iid, (trueskill.mu0, trueskill.std0))
            valid = count > 0
            assert math.isfinite(mu) and math.isfinite(sd) and sd > 0
            rec["emotion_vector"].append(mu if valid else None)
            rec["uncertainty_vector"].append(sd if valid else None)
            rec["observation_mask"].append(valid)
            rec["vote_count_vector"].append(count)
            flat.update({emotion: mu if valid else "", emotion + "_std": sd if valid else "",
                         emotion + "_votes": count, emotion + "_observed": valid})
            stored = stored_sample[sid, iid]
            raw_mu, raw_sd = raw_state[sid].get(iid, (trueskill.mu0, trueskill.std0))
            long.append(dict(base, emotion=emotion, study_id=sid, observed=valid,
                             score=mu if valid else "", std=sd if valid else "", cleaned_vote_count=count,
                             stored_score=float(stored["trueskill.score"]), stored_std=float(stored["trueskill.stds.-1"]),
                             stored_vote_count=int(stored["num_votes"]), provenance_replay_score=raw_mu,
                             provenance_replay_votes=raw_counts[sid, iid],
                             stored_replay_abs_difference=abs(raw_mu - float(stored["trueskill.score"])),
                             clean_raw_abs_difference=abs(mu - raw_mu)))
        records.append(rec)
        wide.append(flat)

    def write_csv(name, records):
        with (output / name).open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(records[0]))
            writer.writeheader()
            writer.writerows(records)

    write_csv("image_emotion_vectors.csv", wide)
    write_csv("rating_provenance.csv", long)
    with (output / "image_emotion_vectors.jsonl").open("w") as f:
        for row in records:
            f.write(json.dumps(row, allow_nan=False) + "\n")
    # Excluded source rows contain no voter identities.
    with (output / "excluded_comparisons.jsonl").open("w") as f:
        for row in exclusions:
            f.write(json.dumps(row) + "\n")
    summary = {"date": "2026-12-07", "sample_images": len(records), "sample_cities": len({r["city_id"] for r in records}),
               "emotion_order": ORDER, "source_comparisons": sum(source_counts.values()),
               "cleaned_comparisons": sum(accepted.values()), "excluded_comparisons": sum(excluded.values()),
               "exclusion_reasons_overlapping": dict(reason_counts),
               "complete_six_dimensional_vectors": sum(all(r["observation_mask"]) for r in records),
               "sample_city_counts": dict(sorted(collections.Counter(r["city"] for r in records).items())),
               "categories": {}}
    for emotion in ORDER:
        sid = by_emotion[emotion]
        st = stats[sid]
        st["match_fraction"] = st["matches_1e_6"] / st["score_rows"]
        st["rmse_against_stored"] = math.sqrt(st.pop("squared_difference_sum") / st["score_rows"])
        counts = [clean_counts[sid, r["image_id"]] for r in records]
        summary["categories"][emotion] = dict(st, study_id=sid, source_votes=source_counts[sid],
                                             cleaned_votes=accepted[sid], excluded_votes=excluded[sid],
                                             sample_observed=sum(n > 0 for n in counts),
                                             sample_median_votes=statistics.median(counts))
    (output / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    manifest = {"source": json.loads((root / "fetch_manifest.json").read_text()),
                "selection": {"size": size, "seed": SEED, "rule": "one distinct-coordinate image per city, then SHA256-ranked fill; no label/coverage filtering"},
                "rating": {"implementation": "tools/placepulse/trueskill_original.py",
                           "implementation_sha256": digest(Path(__file__).with_name("trueskill_original.py")),
                           "mu0": trueskill.mu0, "std0": trueskill.std0, "beta2": trueskill.beta2,
                           "tau2": trueskill.tau2, "draw_probability": 0.13, "std_factor": trueskill.std_factor,
                           "order": "exported file order", "scope": "all accepted human comparisons and all opponents before sample export"},
                "runtime": {"python": platform.python_version(), "numpy": numpy.__version__, "scipy": scipy.__version__},
                "processing_code_sha256": digest(Path(__file__)),
                "outputs": [{"name": name, "sha256": digest(output / name)} for name in
                            ("image_emotion_vectors.csv", "image_emotion_vectors.jsonl", "rating_provenance.csv",
                             "excluded_comparisons.jsonl", "summary.json")],
                "elapsed_seconds": round(time.monotonic() - started, 3),
                "limits": ["data preparation only; no perception predictor trained", "no train/validation/test benchmark split",
                           "no location representatives, attributes, CLIP vectors or reviews created", "raw TrueSkill scores are relative, not probabilities or absolute intensities",
                           "single exported replay order; order sensitivity not yet tested", "stored mismatches do not establish synthetic provenance"]}
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(json.dumps(summary, indent=2), flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("metadata_dir", type=Path)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--sample-size", type=int, default=100)
    args = p.parse_args()
    build(args.metadata_dir, args.output, args.sample_size)
