"""Render evaluation metrics and the validation histories of the two models."""
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import PercentFormatter

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"


def main():
    names = ["BiLSTM", "GRU"]
    colors = ["#75519A", "#087973"]
    reports = [json.loads((RESULTS / f"{name.lower()}.json").read_text()) for name in names]
    labels = reports[0]["labels"]
    assert labels == reports[1]["labels"]
    fig, axes = plt.subplots(1, 2, figsize=(12, 5.6), gridspec_kw={"width_ratios": [1.3, 1]})
    fig.subplots_adjust(top=.74, bottom=.17, left=.09, right=.97, wspace=.32)
    fig.text(.03, .91, "Songletter   /   BiLSTM dan GRU", size=20, weight="bold")
    fig.text(.03, .84, f"GoEmotions  •  {reports[0]['test_count']:,} teks uji  •  Attention 4 kepala dan augmentasi seimbang".replace('5,427','5.427'), color="#465161")
    for ax in axes:
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=6)
        ax.set_axisbelow(True)
    left, right = axes
    for i, (name, color, report) in enumerate(zip(names, colors, reports)):
        scores = [report["per_label"][label]["f1-score"] for label in labels]
        bars = left.barh(np.arange(len(labels)) + (i-.5)*.38, scores, .34, color=color, label=name)
        left.bar_label(bars, labels=[f"{v:.1%}".replace(".", ",") for v in scores], padding=4, fontsize=9)
        history = pd.read_csv(ROOT / "models" / f"{name.lower()}_history.csv")
        right.plot(history.epoch+1, history.val_loss, marker="o", color=color)
        right.scatter(report["best_epoch"], history.val_loss.min(), s=160, facecolor="none", edgecolor=color)
    left.set_yticks(range(len(labels)), [s.capitalize() for s in labels])
    left.invert_yaxis()
    left.set_xlim(0,1)
    left.xaxis.set_major_formatter(PercentFormatter(1))
    left.grid(axis="x", color="#e2e5ea")
    left.set_title("F1 per emosi pada data uji", loc="left")
    right.set_title("Loss validasi per epoch", loc="left")
    right.set_xlabel("Epoch")
    right.grid(axis="y", color="#e2e5ea")
    fig.legend(loc="upper right", bbox_to_anchor=(.97,.97), ncol=2, frameon=False)
    fig.text(.09,.04,"F1 yang lebih tinggi lebih baik. Lingkaran menandai loss validasi terendah.", color="#465161")
    fig.savefig(RESULTS / "perbandingan.png", dpi=140)
    plt.close(fig)

    if not (RESULTS / "pre_attention").exists():
        return
    fig, axes = plt.subplots(1, 2, figsize=(12, 6))
    fig.subplots_adjust(top=.76, bottom=.13, left=.09, right=.97, wspace=.3)
    fig.text(.035, .91, "Songletter   /   F1 per emosi", size=20, weight="bold")
    fig.text(.035, .84, "5.427 teks uji GoEmotions  •  Delapan label", color="#465161")
    for ax, name, report in zip(axes, names, reports):
        old = json.loads((RESULTS / "pre_attention" / f"{name.lower()}.json").read_text())
        for i, (source, color, legend) in enumerate([
            (old, "#8c929c", "Sebelum"), (report, "#087973", "Attention + data seimbang")
        ]):
            values = [source["per_label"][label]["f1-score"] for label in labels]
            bars = ax.barh(np.arange(len(labels)) + (i-.5)*.4, values, .35,
                           color=color, label=legend)
            ax.bar_label(bars, labels=[f"{v:.1%}".replace(".", ",") for v in values],
                         padding=4, fontsize=9)
        ax.set_yticks(range(len(labels)), [label.title() for label in labels])
        ax.invert_yaxis()
        ax.set_xlim(0, 1)
        ax.set_title(name, loc="left", weight="bold")
        ax.xaxis.set_major_formatter(PercentFormatter(1))
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0)
        ax.set_axisbelow(True)
        ax.grid(axis="x", color="#e2e5ea")
    fig.legend(*axes[0].get_legend_handles_labels(), loc="upper right",
               bbox_to_anchor=(.97,.97), ncol=2, frameon=False)
    fig.savefig(RESULTS / "attention.png", dpi=140)
    plt.close(fig)


if __name__ == "__main__":
    main()
