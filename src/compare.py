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
    fig.text(.03, .84, f"GoEmotions  •  {reports[0]['test_count']:,} teks uji  •  Ambang {reports[0]['threshold']:.2f} dengan pilihan skor tertinggi jika semua di bawah ambang".replace('5,427','5.427').replace('0.30','0,30'), color="#465161")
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


if __name__ == "__main__":
    main()
