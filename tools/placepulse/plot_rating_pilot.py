"""Plot coverage, uncertainty and provenance diagnostics for the prepared pilot."""
import argparse
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def plot(output):
    summary = json.loads((output / "summary.json").read_text())
    records = [json.loads(x) for x in (output / "image_emotion_vectors.jsonl").read_text().splitlines()]
    order = summary["emotion_order"]
    fig, axes = plt.subplots(1, 3, figsize=(14, 4.5), constrained_layout=True)
    x = np.arange(6)
    coverage = [summary["categories"][e]["sample_observed"] for e in order]
    bars = axes[0].bar(x, coverage, color="#287a9c")
    axes[0].bar_label(bars, padding=3)
    axes[0].set_ylim(0, 112)
    axes[0].set_ylabel("Images with observed human comparisons / 100")
    axes[0].set_title("Pilot dimension coverage")
    stds = [[r["uncertainty_vector"][i] for r in records if r["observation_mask"][i]] for i in range(6)]
    axes[1].boxplot(stds, positions=x, showfliers=False)
    axes[1].set_ylabel("TrueSkill posterior standard deviation")
    axes[1].set_title("Rating uncertainty in the 100-image pilot")
    fractions = [100 * summary["categories"][e]["match_fraction"] for e in order]
    bars = axes[2].bar(x, fractions, color="#a36a34")
    axes[2].bar_label(bars, fmt="%.1f%%", padding=3)
    axes[2].set_ylim(0, 113)
    axes[2].set_ylabel("Stored scores matching replay within 1e-6 (%)")
    axes[2].set_title("Provenance replay: all metadata ratings")
    for ax in axes:
        ax.set_xticks(x, order, rotation=40, ha="right")
        ax.spines[["top", "right"]].set_visible(False)
    fig.suptitle("Place Pulse preparation pilot — human-vote ratings, not model performance", fontsize=13)
    fig.savefig(output / "diagnostics.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", type=Path)
    plot(p.parse_args().output)
