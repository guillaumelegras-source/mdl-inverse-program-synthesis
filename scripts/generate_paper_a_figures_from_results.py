#!/usr/bin/env python3
"""Regenerate Paper A empirical figures from results/paper_a/study_metrics.json."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


def main() -> None:
    metrics_path = ROOT / "results" / "paper_a" / "study_metrics.json"
    payload = json.loads(metrics_path.read_text())
    cohorts = payload["cohorts"]
    out_dir = ROOT / "paper" / "figures"
    out_dir.mkdir(parents=True, exist_ok=True)

    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 10,
            "axes.titlesize": 11,
            "axes.labelsize": 10,
            "figure.dpi": 200,
            "savefig.dpi": 300,
        }
    )

    primary = cohorts.get("500") or cohorts[sorted(cohorts, key=int)[-1]]
    scaled = cohorts.get("5000") or primary

    # Fig 3: cohort sizes from N=500 confusion + family mix
    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    labels = ["Recoverable 40%", "Ambiguous 30%", "Traps 20%", "Noise 10%"]
    n_primary = primary["mdl"]["n"]
    counts = [
        int(round(0.4 * n_primary)),
        int(round(0.3 * n_primary)),
        int(round(0.2 * n_primary)),
        n_primary
        - int(round(0.4 * n_primary))
        - int(round(0.3 * n_primary))
        - int(round(0.2 * n_primary)),
    ]
    colors = ["#2A9D8F", "#E9C46A", "#E76F51", "#6C757D"]
    bars = ax.bar(labels, counts, color=colors, edgecolor="#1F2937", width=0.62)
    for bar, c in zip(bars, counts):
        ax.text(bar.get_x() + bar.get_width() / 2, c + max(counts) * 0.02, str(c), ha="center")
    ax.set_ylabel("Problem count")
    ax.set_title(f"Benchmark cohort mix (N={n_primary})")
    ax.set_ylim(0, max(counts) * 1.18)
    ax.grid(axis="y", linestyle="--", alpha=0.5)
    fig.savefig(out_dir / "fig3_benchmark_distribution.png", bbox_inches="tight")
    plt.close(fig)

    # Fig 4 ROC
    fig, ax = plt.subplots(figsize=(5.5, 4.5))
    roc = np.array(primary["roc_points"])
    ax.plot(roc[:, 0], roc[:, 1], color="#2563EB", lw=2, label=f"MDL AUROC={primary['mdl']['auroc']}")
    ax.plot([0, 1], [0, 1], color="#9CA3AF", lw=1.2, ls="--", label="Chance")
    fpr, rec = primary["mdl"]["fpr"], primary["mdl"]["recall"]
    ax.scatter([fpr], [rec], color="#DC2626", zorder=5, label=f"Op. point FPR={fpr:.4f}, Rec={rec:.3f}")
    ax.set_xlabel("False positive rate")
    ax.set_ylabel("True positive rate (recall)")
    ax.set_xlim(-0.02, 1.02)
    ax.set_ylim(-0.02, 1.02)
    ax.grid(True, linestyle=":", alpha=0.6)
    ax.legend(loc="lower right", fontsize=8)
    ax.set_title(f"ROC on primary cohort (N={n_primary})")
    fig.savefig(out_dir / "fig4_roc_curve.png", bbox_inches="tight")
    plt.close(fig)

    # Fig 5 PR
    fig, ax = plt.subplots(figsize=(5.5, 4.5))
    pr = np.array(primary["pr_points"])
    ax.plot(pr[:, 0], pr[:, 1], color="#059669", lw=2, label="Precision-Recall")
    ax.scatter(
        [primary["mdl"]["recall"]],
        [primary["mdl"]["precision"]],
        color="#DC2626",
        zorder=5,
        label=f"Op. point P={primary['mdl']['precision']:.3f}, R={primary['mdl']['recall']:.3f}",
    )
    ax.set_xlabel("Recall")
    ax.set_ylabel("Precision")
    ax.set_xlim(-0.02, 1.02)
    ax.set_ylim(0.0, 1.05)
    ax.grid(True, linestyle=":", alpha=0.6)
    ax.legend(loc="lower left", fontsize=8)
    ax.set_title(f"Precision-recall on primary cohort (N={n_primary})")
    fig.savefig(out_dir / "fig5_pr_curve.png", bbox_inches="tight")
    plt.close(fig)

    # Fig 6 confusion
    fig, ax = plt.subplots(figsize=(4.8, 4.2))
    m = primary["mdl"]
    cm = np.array([[m["tp"], m["fn"]], [m["fp"], m["tn"]]])
    im = ax.imshow(cm, cmap="Blues")
    for i in range(2):
        for j in range(2):
            ax.text(j, i, str(cm[i, j]), ha="center", va="center", fontweight="bold")
    ax.set_xticks([0, 1], ["Predicted pos", "Predicted neg"])
    ax.set_yticks([0, 1], ["Actual pos", "Actual neg"])
    ax.set_title(f"Confusion matrix (N={n_primary})")
    fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    fig.savefig(out_dir / "fig6_confusion_matrix.png", bbox_inches="tight")
    plt.close(fig)

    # Fig 7 entropy
    fig, ax = plt.subplots(figsize=(6.2, 4.2))
    ent = np.array(primary["entropy"]["values"], dtype=float)
    ax.hist(ent, bins=30, color="#6366F1", edgecolor="#1E1B4B", alpha=0.85)
    ax.axvline(0.5, color="#10B981", ls="--", lw=1.6, label="H < 0.5 bit")
    ax.axvline(3.0, color="#EF4444", ls="--", lw=1.6, label="H > 3.0 bit")
    bic1, bic2 = primary["entropy"]["bic1"], primary["entropy"]["bic2"]
    if bic1 is not None and bic2 is not None:
        ax.set_title(f"Posterior entropy (BIC1={bic1}, BIC2={bic2}, Δ={round(bic1-bic2,1)})")
    ax.set_xlabel("H(F | D) (bits)")
    ax.set_ylabel("Problem count")
    ax.legend(fontsize=8)
    ax.grid(True, linestyle=":", alpha=0.5)
    fig.savefig(out_dir / "fig7_entropy_histogram.png", bbox_inches="tight")
    plt.close(fig)

    # Fig 10 convergence
    ns = sorted(int(k) for k in cohorts)
    prec = [cohorts[str(n)]["mdl"]["precision"] * 100 for n in ns]
    rec = [cohorts[str(n)]["mdl"]["recall"] * 100 for n in ns]
    fpr = [cohorts[str(n)]["mdl"]["fpr"] * 100 for n in ns]
    prec_lo = [cohorts[str(n)]["mdl"]["precision_ci95"][0] * 100 for n in ns]
    prec_hi = [cohorts[str(n)]["mdl"]["precision_ci95"][1] * 100 for n in ns]
    rec_lo = [cohorts[str(n)]["mdl"]["recall_ci95"][0] * 100 for n in ns]
    rec_hi = [cohorts[str(n)]["mdl"]["recall_ci95"][1] * 100 for n in ns]
    fpr_hi = [cohorts[str(n)]["mdl"]["fpr_ci95"][1] * 100 for n in ns]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5))
    ax1.plot(ns, prec, "o-", label="Precision (PPV)")
    ax1.fill_between(ns, prec_lo, prec_hi, alpha=0.18)
    ax1.plot(ns, rec, "s-", label="Recall (TPR)")
    ax1.fill_between(ns, rec_lo, rec_hi, alpha=0.18)
    ax1.set_xscale("log")
    ax1.set_xlabel("Number of problem instances N")
    ax1.set_ylabel("Metric (%)")
    ax1.set_title("Precision and recall vs cohort size")
    ax1.grid(True, ls="--", alpha=0.6)
    ax1.legend()

    ax2.plot(ns, fpr, "d-", color="#d62728", label="FPR")
    ax2.fill_between(ns, [0] * len(ns), fpr_hi, color="#d62728", alpha=0.18)
    ax2.set_xscale("log")
    ax2.set_xlabel("Number of problem instances N")
    ax2.set_ylabel("False positive rate (%)")
    ax2.set_title("FPR vs cohort size (95% Wilson CI)")
    ax2.grid(True, ls="--", alpha=0.6)
    ax2.legend()
    fig.tight_layout()
    fig.savefig(out_dir / "fig10_sample_convergence.png", bbox_inches="tight")
    plt.close(fig)

    # Baselines bar (N max)
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    methods = ["Beam L1 (no MDL)", "Exact match", "Two-Part MDL"]
    block = scaled
    precs = [
        block["beam_l1"]["precision"] * 100,
        block["exact_match"]["precision"] * 100,
        block["mdl"]["precision"] * 100,
    ]
    recs = [
        block["beam_l1"]["recall"] * 100,
        block["exact_match"]["recall"] * 100,
        block["mdl"]["recall"] * 100,
    ]
    x = np.arange(len(methods))
    w = 0.35
    ax.bar(x - w / 2, precs, w, label="Precision")
    ax.bar(x + w / 2, recs, w, label="Recall")
    ax.set_xticks(x, methods)
    ax.set_ylabel("Percent")
    ax.set_title(f"Baselines vs MDL (N={block['mdl']['n']})")
    ax.legend()
    ax.grid(axis="y", ls="--", alpha=0.5)
    fig.savefig(out_dir / "fig_baselines.png", bbox_inches="tight")
    plt.close(fig)

    print(f"Wrote figures to {out_dir}")


if __name__ == "__main__":
    main()
