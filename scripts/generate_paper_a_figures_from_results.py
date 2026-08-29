#!/usr/bin/env python3
"""Regenerate Paper A empirical figures from results/paper_a/study_metrics.json.

Headline figures use the frozen N=5000 cohort. Nested prefixes appear only in
the sample-size panel. Combinatorial pool sizes are the published enumerator
counts (not re-enumerated here).
"""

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

# Published enumerator pool sizes (paper Table: |S_{d,K}|). d=4 is the closed count.
POOL_K2 = {1: 4, 2: 72, 3: 20_812, 4: 1_731_597_380}
POOL_K4 = {1: 6, 2: 156, 3: 97_506}

FAMILY_ORDER = [
    ("F03", "F03_LINEAR_RECURRENCE_FIBO", 1),
    ("F04", "F04_LINEAR_RECURRENCE_LUCAS", 1),
    ("F11", "F11_GEOMETRIC_SCALING", 1),
    ("F19", "F19_STRUCTURED_SPURIOUS_NOISE", 1),
    ("F05", "F05_ARITHMETICO_GEOMETRIC", 1),
    ("F16", "F16_PIECEWISE_STEP_FUNCTION", 1),
    ("F13", "F13_METROLOGICAL_TABLE_60", 1),
    ("F08", "F08_DAG_HERON_AREA", 1),
    ("F14", "F14_METROLOGICAL_CAPACITY_GUR", 1),
    ("F02", "F02_RATIONAL_CROSS_RATIO", 1),
    ("F06", "F06_DAG_SHARED_QUADRATIC", 1),
    ("F07", "F07_DAG_TRIANGULAR", 1),
    ("F12", "F12_GEOMETRIC_SIMILARITY", 1),
    ("F01", "F01_RATIONAL_HARMONIC", 0),
    ("F09", "F09_HIDDEN_STATE_ACCUMULATOR", 0),
    ("F10", "F10_HIDDEN_STATE_MOVING_AVERAGE", 0),
    ("F15", "F15_DISCRETE_MODULAR_RESIDUE", 0),
    ("F17", "F17_CHAOTIC_EXPONENTIAL_TRAP", 0),
    ("F18", "F18_CONTRADICTORY_EQUIVALENCE_TRAP", 0),
    ("F20", "F20_PURE_EMPIRICAL_NOISE", 0),
]


def _style() -> None:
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


def fig_roc_pr_cm(scaled: dict, out_dir: Path) -> None:
    n = scaled["mdl"]["n"]
    fpr, rec = scaled["mdl"]["fpr"], scaled["mdl"]["recall"]

    fig, ax = plt.subplots(figsize=(5.5, 4.5))
    roc = np.array(scaled["roc_points"])
    ax.plot(roc[:, 0], roc[:, 1], color="#2563EB", lw=2, label=f"MDL AUROC={scaled['mdl']['auroc']}")
    ax.plot([0, 1], [0, 1], color="#9CA3AF", lw=1.2, ls="--", label="Chance")
    ax.scatter([fpr], [rec], color="#DC2626", zorder=5, label=f"3-bit gate  FPR={fpr:.3f}, Rec={rec:.3f}")
    ax.set_xlabel("False positive rate")
    ax.set_ylabel("True positive rate (recall)")
    ax.set_xlim(-0.02, 1.02)
    ax.set_ylim(-0.02, 1.02)
    ax.grid(True, linestyle=":", alpha=0.6)
    ax.legend(loc="lower right", fontsize=8)
    ax.set_title(f"ROC of $\\Delta$MDL  (N={n:,})")
    fig.savefig(out_dir / "fig4_roc_curve.png", bbox_inches="tight")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(5.5, 4.5))
    pr = np.array(scaled["pr_points"])
    ax.plot(pr[:, 0], pr[:, 1], color="#059669", lw=2, label="Precision–recall")
    ax.scatter(
        [scaled["mdl"]["recall"]],
        [scaled["mdl"]["precision"]],
        color="#DC2626",
        zorder=5,
        label=f"3-bit gate  P={scaled['mdl']['precision']:.3f}, R={scaled['mdl']['recall']:.3f}",
    )
    ax.set_xlabel("Recall")
    ax.set_ylabel("Precision")
    ax.set_xlim(-0.02, 1.02)
    ax.set_ylim(0.0, 1.05)
    ax.grid(True, linestyle=":", alpha=0.6)
    ax.legend(loc="lower left", fontsize=8)
    ax.set_title(f"Precision–recall of $\\Delta$MDL  (N={n:,})")
    fig.savefig(out_dir / "fig5_pr_curve.png", bbox_inches="tight")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(4.8, 4.2))
    m = scaled["mdl"]
    cm = np.array([[m["tp"], m["fn"]], [m["fp"], m["tn"]]])
    im = ax.imshow(cm, cmap="Blues")
    for i in range(2):
        for j in range(2):
            ax.text(j, i, f"{cm[i, j]:,}", ha="center", va="center", fontweight="bold")
    ax.set_xticks([0, 1], ["Predicted +", "Predicted −"])
    ax.set_yticks([0, 1], ["Recoverable", "Negative"])
    ax.set_title(f"Confusion matrix  (N={n:,})")
    fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    fig.savefig(out_dir / "fig6_confusion_matrix.png", bbox_inches="tight")
    plt.close(fig)


def fig_entropy(scaled: dict, out_dir: Path) -> None:
    n_ent = scaled["mdl"]["n"]
    ent = np.array(scaled["entropy"]["values"], dtype=float)
    fig, ax = plt.subplots(figsize=(6.2, 4.2))
    ax.hist(ent, bins=30, color="#6366F1", edgecolor="#1E1B4B", alpha=0.85)
    ax.axvline(0.5, color="#10B981", ls="--", lw=1.6, label="H < 0.5 bit")
    ax.axvline(3.0, color="#EF4444", ls="--", lw=1.6, label="H > 3.0 bit")
    bic1, bic2 = scaled["entropy"]["bic1"], scaled["entropy"]["bic2"]
    if bic1 is not None and bic2 is not None:
        ax.set_title(
            f"Posterior entropy  N={n_ent:,}  (BIC$_1$={bic1}, BIC$_2$={bic2}, $\\Delta$={round(bic1 - bic2, 1)})"
        )
    ax.set_xlabel(r"$H(\mathcal{F}\mid D)$ (bits)")
    ax.set_ylabel("Number of tables")
    ax.legend(fontsize=8)
    ax.grid(True, linestyle=":", alpha=0.5)
    fig.savefig(out_dir / "fig7_entropy_histogram.png", bbox_inches="tight")
    plt.close(fig)


def fig_convergence(cohorts: dict, out_dir: Path) -> None:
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
    ax1.set_xlabel("Number of tables N")
    ax1.set_ylabel("Metric (%)")
    ax1.set_title("Precision and recall vs nested cohort size")
    ax1.grid(True, ls="--", alpha=0.6)
    ax1.legend()

    ax2.plot(ns, fpr, "d-", color="#d62728", label="FPR")
    ax2.fill_between(ns, [0] * len(ns), fpr_hi, color="#d62728", alpha=0.18)
    ax2.set_xscale("log")
    ax2.set_xlabel("Number of tables N")
    ax2.set_ylabel("False positive rate (%)")
    ax2.set_title("FPR vs nested cohort size (95% Wilson CI)")
    ax2.grid(True, ls="--", alpha=0.6)
    ax2.legend()
    fig.tight_layout()
    fig.savefig(out_dir / "fig10_sample_convergence.png", bbox_inches="tight")
    plt.close(fig)


def fig_baselines(scaled: dict, out_dir: Path) -> None:
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    methods = ["Unregularized $L_1$", "Exact match", "Two-Part MDL"]
    precs = [
        scaled["beam_l1"]["precision"] * 100,
        scaled["exact_match"]["precision"] * 100,
        scaled["mdl"]["precision"] * 100,
    ]
    recs = [
        scaled["beam_l1"]["recall"] * 100,
        scaled["exact_match"]["recall"] * 100,
        scaled["mdl"]["recall"] * 100,
    ]
    x = np.arange(len(methods))
    w = 0.35
    ax.bar(x - w / 2, precs, w, label="Precision", color="#2563EB")
    ax.bar(x + w / 2, recs, w, label="Recall", color="#059669")
    ax.set_xticks(x, methods)
    ax.set_ylabel("Percent")
    ax.set_title(f"Baselines vs Two-Part MDL  (N={scaled['mdl']['n']:,})")
    ax.set_ylim(0, 110)
    ax.legend()
    ax.grid(axis="y", ls="--", alpha=0.5)
    fig.savefig(out_dir / "fig_baselines.png", bbox_inches="tight")
    plt.close(fig)


def fig_family_anatomy(scaled: dict, out_dir: Path) -> None:
    fam = scaled["by_family_mdl"]
    labels, rates, colors = [], [], []
    for short, key, positive in FAMILY_ORDER:
        rec = fam[key]
        rate = rec["accept"] / rec["n"] if rec["n"] else 0.0
        labels.append(f"{short}  ({rec['accept']}/{rec['n']})")
        rates.append(rate * 100)
        colors.append("#2A9D8F" if positive else "#E76F51")
    fig, ax = plt.subplots(figsize=(8.2, 7.2))
    y = np.arange(len(labels))
    ax.barh(y, rates, color=colors, edgecolor="#1F2937", height=0.72)
    ax.set_yticks(y, labels, fontsize=8)
    ax.invert_yaxis()
    ax.set_xlabel("Acceptance rate (%)")
    ax.set_xlim(0, 108)
    ax.set_title(r"MDL acceptance by family  (N=5,000, $d\leq 2$)")
    ax.axvline(0, color="#111827", lw=0.6)
    ax.grid(axis="x", ls="--", alpha=0.45)
    fig.savefig(out_dir / "fig_family_anatomy.png", bbox_inches="tight")
    plt.close(fig)


def fig_search_pool(out_dir: Path) -> None:
    """Log growth of the enumerated pool, plus the d=2 evaluation funnel."""
    depths = np.array([1, 2, 3, 4])
    k2 = np.array([POOL_K2[d] for d in depths], dtype=float)
    k4 = np.array([POOL_K4.get(d, np.nan) for d in depths], dtype=float)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.4, 4.6))

    ax1.plot(depths, k2, "o-", color="#1D4ED8", lw=2, markersize=8, label=r"$K=2$ inputs")
    ax1.plot(depths[:3], k4[:3], "s--", color="#B45309", lw=2, markersize=7, label=r"$K=4$ inputs")
    ax1.set_yscale("log")
    ax1.set_xticks(depths, ["$d=1$", "$d=2$\n(protocol)", "$d=3$\n(horizon)", "$d=4$\n(count only)"])
    ax1.set_ylabel("Number of canonical trees $|\\mathcal{S}_{d,K}|$")
    ax1.set_title("Combinatorial growth of the AST pool")
    for d, n in POOL_K2.items():
        label = f"{n:,}" if n < 1e6 else r"$1.73\times 10^9$"
        ax1.annotate(label, (d, n), textcoords="offset points", xytext=(8, 6), fontsize=8)
    ax1.axvspan(1.7, 2.3, color="#93C5FD", alpha=0.25, label="Evaluated exhaustively")
    ax1.grid(True, which="both", ls=":", alpha=0.5)
    ax1.legend(loc="upper left", fontsize=8)

    # Depth cap is the operative reduction: d=4 counted, d=3 horizon, d=2 evaluated.
    stages = [
        r"$d=4$ canonical" + "\n(counted only)",
        r"$d=3$ canonical" + "\n(horizon check)",
        r"$d=2$ canonical" + "\n(protocol pool)",
        "Evaluated on\neach 6-row table",
    ]
    values = [1_731_597_380, 20_812, 72, 72]
    colors = ["#94A3B8", "#64748B", "#1D4ED8", "#059669"]
    ax2.bar(stages, values, color=colors, edgecolor="#111827", width=0.62)
    ax2.set_yscale("log")
    ax2.set_ylim(10, 8e9)
    labels = [r"$1.73\times 10^9$", "20,812", "72", "72"]
    for x, v, lab in zip(stages, values, labels):
        ax2.text(x, v * 1.35, lab, ha="center", fontsize=9, fontweight="bold")
    ax2.set_ylabel(r"Number of trees ($K=2$)")
    ax2.set_title("Search reduction by depth cap")
    ax2.grid(axis="y", which="both", ls="--", alpha=0.45)
    fig.tight_layout()
    fig.savefig(out_dir / "fig_search_pool.png", bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    metrics_path = ROOT / "results" / "paper_a" / "study_metrics.json"
    payload = json.loads(metrics_path.read_text())
    cohorts = payload["cohorts"]
    out_dir = ROOT / "paper" / "figures"
    out_dir.mkdir(parents=True, exist_ok=True)
    _style()

    scaled = cohorts["5000"]
    fig_roc_pr_cm(scaled, out_dir)
    fig_entropy(scaled, out_dir)
    fig_convergence(cohorts, out_dir)
    fig_baselines(scaled, out_dir)
    fig_family_anatomy(scaled, out_dir)
    fig_search_pool(out_dir)

    stale = out_dir / "fig3_benchmark_distribution.png"
    if stale.exists():
        stale.unlink()
        print(f"removed {stale.name}")

    print(f"Wrote figures to {out_dir}")


if __name__ == "__main__":
    main()
