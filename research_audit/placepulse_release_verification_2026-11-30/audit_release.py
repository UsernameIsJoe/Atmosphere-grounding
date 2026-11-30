"""Audit extracted Place Pulse metadata and optionally replay wealthy human votes.

Run: python audit_release.py /path/to/extracted/release --replay-wealthy
The optional replay needs numpy and scipy and uses the attributed original
platform implementation in trueskill_original.py. No images or reviews are
collected and no emotion predictor is trained.
"""
import argparse
import collections
import csv
import json
import statistics
from pathlib import Path


def rows(root, name):
    with (root / name).open(encoding="utf-8-sig", newline="") as handle:
        yield from csv.DictReader(handle, delimiter="\t")


def audit(root, replay=False):
    studies = {r["_id"]: r for r in rows(root, "studies.tsv")}
    locations = {r["_id"]: r for r in rows(root, "locations.tsv")}
    scores = {}
    score_rows = 0
    score_counts = collections.Counter()
    zero_counts = collections.Counter()
    ns = collections.defaultdict(list)
    for r in rows(root, "qscores.tsv"):
        key = r["study_id"], r["location_id"]
        scores[key] = r
        score_rows += 1
        score_counts[key[0]] += 1
        count = int(r["num_votes"])
        ns[key[0]].append(count)
        zero_counts[key[0]] += count == 0
    vote_counts = collections.Counter()
    choices = collections.defaultdict(collections.Counter)
    invalid = collections.Counter()
    endpoints = collections.Counter()
    unknown_locations = 0
    self_pairs = 0
    state = {}
    wealthy_id = "50f62cb7a84ea7c5fdd2e458"
    if replay:
        from trueskill_original import trueskill
    for r in rows(root, "votes.tsv"):
        sid, a, b, choice = r["study_id"], r["left"], r["right"], r["choice"]
        vote_counts[sid] += 1
        if choice in ("left", "right", "equal"):
            choices[sid][choice] += 1
        else:
            invalid[sid] += 1
        endpoints[sid, a] += 1
        endpoints[sid, b] += 1
        unknown_locations += a not in locations or b not in locations
        self_pairs += a == b
        if replay and sid == wealthy_id:
            if choice not in ("left", "right", "equal"):
                raise ValueError("Unexpected malformed wealthy vote; specify cleaning first")
            if choice == "right":
                a, b = b, a
            state[a], state[b] = trueskill.update_rating(
                state.get(a, (trueskill.mu0, trueskill.std0)),
                state.get(b, (trueskill.mu0, trueskill.std0)),
                choice == "equal",
            )
    table = {
        "location_rows": len(locations),
        "score_rows": score_rows,
        "score_unique_study_location_keys": len(scores),
        "vote_rows": sum(vote_counts.values()),
        "self_pairs": self_pairs,
        "votes_with_unknown_location_id": unknown_locations,
        "invalid_choice_rows_total": sum(invalid.values()),
        "zero_vote_score_rows_total": sum(zero_counts.values()),
        "categories": [],
    }
    for sid, study in studies.items():
        nonzero = [n for n in ns[sid] if n > 0]
        table["categories"].append({
            "study_id": sid,
            "question": study["study_question"],
            "legacy_study_name": study["study_name"],
            "study_reported_num_votes": int(study["num_votes"]),
            "actual_vote_rows": vote_counts[sid],
            "choices": {c: choices[sid][c] for c in ("left", "right", "equal")},
            "invalid_choice_rows": invalid[sid],
            "score_rows": score_counts[sid],
            "score_rows_with_zero_votes": zero_counts[sid],
            "median_num_votes_all_scores": statistics.median(ns[sid]),
            "median_num_votes_nonzero_scores": statistics.median(nonzero),
            "max_num_votes": max(ns[sid]),
            "score_rows_where_num_votes_matches_raw_endpoint_count": sum(
                int(r["num_votes"]) == endpoints[key]
                for key, r in scores.items() if key[0] == sid
            ),
        })
    coords = collections.Counter((r["loc.0"], r["loc.1"]) for r in locations.values())
    location_summary = {
        "location_rows": len(locations),
        "unique_coordinate_pairs": len(coords),
        "duplicate_coordinate_groups": sum(n > 1 for n in coords.values()),
        "max_records_per_coordinate": max(coords.values()),
        "distinct_place_ids": len({r["place_id"] for r in locations.values()}),
        "heading_counts": dict(collections.Counter(r["heading"] for r in locations.values())),
        "pitch_counts": dict(collections.Counter(r["pitch"] for r in locations.values())),
    }
    output = {"tables": table, "locations": location_summary}
    if replay:
        errors, sd_errors = [], []
        positive_errors = []
        for (sid, locid), r in scores.items():
            if sid != wealthy_id:
                continue
            mu, sd = state.get(locid, (trueskill.mu0, trueskill.std0))
            error = abs(mu - float(r["trueskill.score"]))
            errors.append(error)
            sd_errors.append(abs(sd - float(r["trueskill.stds.-1"])))
            if int(r["num_votes"]) > 0:
                positive_errors.append(error)
        output["wealthy_replay"] = {
            "study_id": wealthy_id,
            "human_vote_rows_replayed": vote_counts[wealthy_id],
            "rating_rows_compared": len(errors),
            "score_matches_1e_6": sum(e < 1e-6 for e in errors),
            "std_matches_1e_6": sum(e < 1e-6 for e in sd_errors),
            "positive_vote_rating_rows": len(positive_errors),
            "positive_vote_score_matches_1e_6": sum(e < 1e-6 for e in positive_errors),
            "median_score_abs_error": statistics.median(errors),
            "max_score_abs_error": max(errors),
        }
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("metadata_dir", type=Path)
    parser.add_argument("--replay-wealthy", action="store_true")
    args = parser.parse_args()
    print(json.dumps(audit(args.metadata_dir, args.replay_wealthy), indent=2))
