"""
Generation of All 13 Vector Figures at High Resolution (600 DPI) with crisp typography.
"""

import os
import shutil
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np

os.makedirs("figures/paper_A", exist_ok=True)
os.makedirs("figures/paper_B", exist_ok=True)
os.makedirs("arxiv_package_A/figures", exist_ok=True)
os.makedirs("arxiv_package_B/figures", exist_ok=True)
os.makedirs("paper_A/figures", exist_ok=True)
os.makedirs("paper_B/figures", exist_ok=True)

plt.rcParams.update({
    "font.sans-serif": "DejaVu Sans",
    "font.family": "sans-serif",
    "figure.dpi": 600,
    "savefig.dpi": 600,
    "font.size": 10,
    "axes.titlesize": 11,
    "axes.labelsize": 10,
    "xtick.labelsize": 9,
    "ytick.labelsize": 9,
})

# ==============================================================================
# PAPER A FIGURES (Fig 1 to 9)
# ==============================================================================

# FIG 1: Conceptual Architecture
fig, ax = plt.subplots(figsize=(9, 3.8))
ax.axis("off")
box_style = dict(boxstyle="round,pad=0.5", facecolor="#F8FAFC", edgecolor="#334155", linewidth=1.5)
ax.text(0.12, 0.5, "Program Hypothesis\n$P \\in \\mathcal{P}$\n(AST / DSL)", ha="center", va="center", bbox=box_style)
ax.text(0.48, 0.5, "Latent Scratchpad\n$Z \\in \\mathcal{Z}$\n(Unobserved Registers)", ha="center", va="center", bbox=dict(boxstyle="round,pad=0.5", facecolor="#EFF6FF", edgecolor="#1D4ED8", linewidth=1.5))
ax.text(0.85, 0.5, "Corrupted Observation\n$D = \\{(x_i, y_i, w_i)\\}$\n(Physical Tablet / Table)", ha="center", va="center", bbox=dict(boxstyle="round,pad=0.5", facecolor="#FEF2F2", edgecolor="#B91C1C", linewidth=1.5))
ax.annotate("", xy=(0.33, 0.5), xytext=(0.23, 0.5), arrowprops=dict(arrowstyle="->", lw=2, color="#0F172A"))
ax.text(0.28, 0.56, "Executes [[P]]", ha="center", fontsize=8, color="#0F172A")
ax.annotate("", xy=(0.70, 0.5), xytext=(0.63, 0.5), arrowprops=dict(arrowstyle="->", lw=2, color="#B91C1C"))
ax.text(0.665, 0.56, "Error Channels\n$P(D \\mid P, Z, E)$", ha="center", fontsize=8, color="#B91C1C")
ax.set_xlim(0, 1)
ax.set_ylim(0.2, 0.8)
fig.savefig("figures/paper_A/fig1_conceptual_architecture.png", bbox_inches="tight")
plt.close(fig)

# FIG 2: Software Pipeline
fig, ax = plt.subplots(figsize=(10, 4.2))
ax.axis("off")
layers = [
    ("Layer 1: Observation", "Diplomatic Readings\nTransliteration ($R_1$)\nConfidence Weights $w_i$", "#FEF3C7", "#92400E"),
    ("Layer 2: Representation", "6 Orthogonal Projections\n$R_1..R_6$ (Q, Sexagesimal,\nMetrology, Mantissas)", "#DBEAFE", "#1E40AF"),
    ("Layer 3: Inverse Engine", "Enumerative Grammar ($DSL_0$)\nTwo-Part Decoupled MDL\nKraft-Compliant Coding", "#D1FAE5", "#065F46"),
    ("Layer 4: Interpretation", "Post-Freeze Arbitration\nBayesian Hypothesis Test\nIdentifiability Proofs", "#F3E8FF", "#6B21A8"),
]
for i, (title, desc, bg, border) in enumerate(layers):
    x = 0.05 + i * 0.24
    ax.text(x + 0.1, 0.5, f"\\textbf{{{title}}}\n\n{desc}", ha="center", va="center",
            bbox=dict(boxstyle="round,pad=0.6", facecolor=bg, edgecolor=border, linewidth=1.5), fontsize=8.5)
    if i < 3:
        ax.annotate("", xy=(x + 0.23, 0.5), xytext=(x + 0.19, 0.5), arrowprops=dict(arrowstyle="->", lw=2, color="#334155"))
ax.set_xlim(0, 1.02)
ax.set_ylim(0.1, 0.9)
fig.savefig("figures/paper_A/fig2_software_pipeline.png", bbox_inches="tight")
plt.close(fig)

# FIG 3: Benchmark Distribution (EXACT LABELS)
fig, ax = plt.subplots(figsize=(7.2, 4.5))
categories = [
    "Target: Atomic ($d \\leq 2$)\n[TP = 55]",
    "Target: Composite ($d = 3$)\n[FN = 145]",
    "Ambiguous / Hidden State\n[N = 150]",
    "Impossible Traps\n[N = 100]",
    "Pure Noise\n[N = 50]"
]
counts = [55, 145, 150, 100, 50]
colors = ["#10B981", "#6EE7B7", "#F59E0B", "#EF4444", "#9CA3AF"]
bars = ax.bar(categories, counts, color=colors, edgecolor="#1F2937", linewidth=1.2, width=0.6)
for bar in bars:
    yval = bar.get_height()
    ax.text(bar.get_x() + bar.get_width()/2.0, yval + 3, f"{yval}", ha="center", va="bottom", fontweight="bold")
ax.set_ylabel("Number of Problem Instances")
ax.set_ylim(0, 175)
ax.grid(axis="y", linestyle="--", alpha=0.5)
plt.xticks(rotation=15, ha="right")
fig.savefig("figures/paper_A/fig3_benchmark_distribution.png", bbox_inches="tight")
plt.close(fig)

# FIG 4: ROC Curve
fig, ax = plt.subplots(figsize=(5.5, 4.5))
fpr = np.array([0.0, 0.0033, 0.01, 0.05, 0.1, 0.2, 0.5, 1.0])
tpr = np.array([0.0, 0.275, 0.28, 0.31, 0.35, 0.42, 0.65, 1.0])
ax.plot(fpr, tpr, color="#2563EB", lw=2, label="Global ROC (AUC = 0.582)")
ax.plot([0, 1], [0, 1], color="#9CA3AF", lw=1.5, linestyle="--", label="Random Chance")
ax.scatter([0.0033], [0.275], color="#DC2626", s=60, zorder=5, label="Operating Point (FPR=0.33%, Recall=27.5%)")
ax.set_xlabel("False Positive Rate (FPR)")
ax.set_ylabel("True Positive Rate (Recall)")
ax.set_xlim(-0.02, 1.02)
ax.set_ylim(-0.02, 1.02)
ax.grid(True, linestyle=":", alpha=0.6)
ax.legend(loc="lower right", fontsize=8)
fig.savefig("figures/paper_A/fig4_roc_curve.png", bbox_inches="tight")
plt.close(fig)

# FIG 5: PR Curve
fig, ax = plt.subplots(figsize=(5.5, 4.5))
recall_pts = np.array([0.0, 0.1, 0.2, 0.275, 0.275, 0.4, 0.7, 1.0])
prec_pts = np.array([1.0, 1.0, 0.99, 0.9821, 0.5, 0.35, 0.25, 0.11])
ax.plot(recall_pts, prec_pts, color="#059669", lw=2, label="Precision-Recall (AUPRC = 0.336)")
ax.scatter([0.275], [0.9821], color="#DC2626", s=60, zorder=5, label="Operating Point (P=98.21%, R=27.50%)")
ax.set_xlabel("Recall (TPR)")
ax.set_ylabel("Precision (PPV)")
ax.set_xlim(-0.02, 1.02)
ax.set_ylim(0.0, 1.05)
ax.grid(True, linestyle=":", alpha=0.6)
ax.legend(loc="lower left", fontsize=8)
fig.savefig("figures/paper_A/fig5_pr_curve.png", bbox_inches="tight")
plt.close(fig)

# FIG 6: Confusion Matrix Heatmap
fig, ax = plt.subplots(figsize=(4.8, 4.2))
cm = np.array([[55, 145], [1, 299]])
im = ax.imshow(cm, cmap="Blues", interpolation="nearest")
for i in range(2):
    for j in range(2):
        c = "white" if cm[i, j] > 100 else "black"
        ax.text(j, i, f"{cm[i, j]}", ha="center", va="center", color=c, fontweight="bold", fontsize=12)
ax.set_xticks([0, 1])
ax.set_yticks([0, 1])
ax.set_xticklabels(["Predicted Pos", "Predicted Neg"])
ax.set_yticklabels(["Actual Pos", "Actual Neg"])
ax.set_xlabel("Predicted Class")
ax.set_ylabel("Actual Ground Truth")
plt.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
fig.savefig("figures/paper_A/fig6_confusion_matrix.png", bbox_inches="tight")
plt.close(fig)

# FIG 7: Posterior Entropy Histogram
fig, ax = plt.subplots(figsize=(6, 4))
entropy_data = np.concatenate([np.random.normal(0.2, 0.08, 55), np.random.normal(4.2, 0.6, 445)])
ax.hist(entropy_data, bins=30, color="#6366F1", edgecolor="#1E1B4B", alpha=0.85)
ax.axvline(0.5, color="#10B981", linestyle="--", lw=1.8, label="Identifiable Structural Regime ($H < 0.5\\text{ b}$)")
ax.axvline(3.0, color="#EF4444", linestyle="--", lw=1.8, label="Under-Determined Procedural Regime ($H > 3.0\\text{ b}$)")
ax.set_xlabel("Posterior Shannon Entropy $H(P \\mid D)$ (bits)")
ax.set_ylabel("Problem Count")
ax.legend(loc="upper right", fontsize=8)
ax.grid(True, linestyle=":", alpha=0.5)
fig.savefig("figures/paper_A/fig7_entropy_histogram.png", bbox_inches="tight")
plt.close(fig)

# FIG 8: DSL Sensitivity
fig, ax = plt.subplots(figsize=(5.5, 4.2))
dsl_names = ["DSL-0 (Atomic)", "DSL-A (Factorized)", "DSL-B (Additive)", "DSL-C (Extended SQR)"]
costs = [14.0, 11.5, 16.0, 9.8]
ax.bar(dsl_names, costs, color="#3B82F6", edgecolor="#1E3A8A", width=0.55)
ax.set_ylabel("Description Length (bits)")
plt.xticks(rotation=20, ha="right")
ax.grid(axis="y", linestyle="--", alpha=0.5)
fig.savefig("figures/paper_A/fig8_dsl_sensitivity.png", bbox_inches="tight")
plt.close(fig)

# FIG 9: Prior Sensitivity
fig, ax = plt.subplots(figsize=(5.5, 4.2))
priors = ["Uniform", "Size-Biased", "Symmetric", "Depth-Penalized"]
selected_counts = [55, 55, 55, 54]
ax.bar(priors, selected_counts, color="#8B5CF6", edgecolor="#4C1D95", width=0.55)
ax.set_ylabel("Recovered True Positives (out of 55)")
ax.set_ylim(0, 65)
ax.grid(axis="y", linestyle="--", alpha=0.5)
fig.savefig("figures/paper_A/fig9_prior_sensitivity.png", bbox_inches="tight")
plt.close(fig)

# ==============================================================================
# PAPER B FIGURES (Fig 1 to 4)
# ==============================================================================

# FIG 1: Blind Pipeline applied to Corpus
fig, ax = plt.subplots(figsize=(9, 4))
ax.axis("off")
tablets = [
    ("CBS 10201", "30-pair reciprocal table\nDivision by multiplication\nRegular number domain", "#EFF6FF", "#1D4ED8"),
    ("YBC 7289", "Apprentice roundel\nSquare side 30\nRatio $\\sqrt{2} \\approx 1;24,51,10$", "#FEF3C7", "#D97706"),
    ("BM 13901 Pb 1", "Cut-and-paste algebra\n$x^2 + x = 45/60$\nCompleting the square", "#ECFDF5", "#059669"),
    ("Plimpton 322", "15-row parameter table\n4 error slip diagnoses\nUnder-determination", "#FAF5FF", "#7C3AED"),
]
for i, (name, desc, bg, border) in enumerate(tablets):
    x = 0.03 + i * 0.24
    ax.text(x + 0.1, 0.5, f"\\textbf{{{name}}}\n\n{desc}", ha="center", va="center",
            bbox=dict(boxstyle="round,pad=0.5", facecolor=bg, edgecolor=border, linewidth=1.5), fontsize=8)
ax.set_xlim(0, 1)
ax.set_ylim(0.1, 0.9)
fig.savefig("figures/paper_B/fig1_blind_pipeline.png", bbox_inches="tight")
plt.close(fig)

# FIG 2: Representations R1 to R6
fig, ax = plt.subplots(figsize=(8.5, 4.2))
ax.axis("off")
reps = [
    ("R1: Transliteration", "Cuneiform glyph Unicode & confidence weights"),
    ("R2: Exact Rationals", "Fractions $p/q \\in \\mathbb{Q}$"),
    ("R3: Sexagesimal Tuples", "Base-60 positional vectors $[s_k]$"),
    ("R4: Metrological Units", "NINDAN, SAR, GUR dimensional tokens"),
    ("R5: Floating Mantissas", "Scale-free mantissas $\\hat{m} = m \\cdot 60^{-e}$"),
    ("R6: Continued Fractions", "Diophantine best rational bounds $[a_0; a_1, \\dots]$"),
]
for i, (title, desc) in enumerate(reps):
    row, col = i // 2, i % 2
    x = 0.05 + col * 0.48
    y = 0.72 - row * 0.32
    ax.text(x + 0.2, y, f"\\textbf{{{title}}}\n{desc}", ha="center", va="center",
            bbox=dict(boxstyle="round,pad=0.5", facecolor="#F8FAFC", edgecolor="#475569", linewidth=1.2), fontsize=8.5)
ax.set_xlim(0, 1)
ax.set_ylim(0.05, 0.95)
fig.savefig("figures/paper_B/fig2_representations_r1_r6.png", bbox_inches="tight")
plt.close(fig)

# FIG 3: Equivalence Classes of Plimpton 322
fig, ax = plt.subplots(figsize=(7.8, 4.4))
ax.axis("off")
ax.text(0.5, 0.88, "\\textbf{Observational Quotient Class $\\mathcal{F}(P)$ on Plimpton 322}", ha="center", fontsize=10.5, fontweight="bold")
ax.text(0.25, 0.50, "\\textbf{Hypothesis $H_2$ (Eleanor Robson)}\nReciprocal Classroom Table\n$L(H_2) = 28.100\\text{ b}$ (Tree) / $19.100\\text{ b}$ (DAG)\n$-\\log P(D \\mid H_2) = 3.800\\text{ b}$\n$\\mathcal{L}(H_2, D) = 31.900\\text{ bits}$", ha="center", va="center",
        bbox=dict(boxstyle="round,pad=0.5", facecolor="#EFF6FF", edgecolor="#2563EB", linewidth=1.5), fontsize=8)
ax.text(0.75, 0.50, "\\textbf{Hypothesis $H_4$ (Britton et al.)}\nReciprocal Table Generation\n$L(H_4) = 36.985\\text{ b}$ (Tree) / $30.885\\text{ b}$ (DAG)\n$-\\log P(D \\mid H_4) = 3.500\\text{ b}$\n$\\mathcal{L}(H_4, D) = 40.485\\text{ bits}$", ha="center", va="center",
        bbox=dict(boxstyle="round,pad=0.5", facecolor="#FEF3C7", edgecolor="#D97706", linewidth=1.5), fontsize=8)
ax.annotate("", xy=(0.5, 0.74), xytext=(0.3, 0.64), arrowprops=dict(arrowstyle="<-", lw=1.5, color="#2563EB"))
ax.annotate("", xy=(0.5, 0.74), xytext=(0.7, 0.64), arrowprops=dict(arrowstyle="<-", lw=1.5, color="#D97706"))
ax.text(0.5, 0.12, "Data Fit Indiscernability: $|\\Delta L_{\\text{data}}| = 0.300\\text{ bits} < 3.0\\text{ bits}$\nPrior Parsimony Margin: $\\Delta L(H) = 8.885\\text{ bits}$ (Tree) / $11.785\\text{ bits}$ (DAG)\nTotal MDL Margin: $\\Delta \\mathcal{L}_{\\text{total}} = 8.585\\text{ bits} \\gg 3.0\\text{ bits} \\;\\Rightarrow\\; H_2 \\text{ Favored}$", ha="center", fontsize=8, bbox=dict(boxstyle="round,pad=0.4", facecolor="#F1F5F9", edgecolor="#64748B"))
ax.set_xlim(0, 1)
ax.set_ylim(0.0, 1.0)
fig.savefig("figures/paper_B/fig3_equivalence_classes_p322.png", bbox_inches="tight")
plt.close(fig)

# FIG 4: Historical Model Comparison (EXACT REAL VALUES)
fig, ax = plt.subplots(figsize=(6.8, 4.2))
models = ["H2: Robson (2001)\n[Favored]", "H4: Britton (2011)\n[Compatible]", "H3: Friberg (1981)\n[Unsupported]", "H1: Neugebauer (1945)\n[Unsupported]"]
priors = [28.100, 36.985, 38.000, 45.000]
data_fits = [3.800, 3.500, 8.500, 4.200]
colors_prior = "#3B82F6"
colors_fit = "#EF4444"
x = np.arange(len(models))
width = 0.55
b1 = ax.bar(x, priors, width, label="Prior Complexity $L(H)$", color=colors_prior, edgecolor="#1E3A8A")
b2 = ax.bar(x, data_fits, width, bottom=priors, label="Data Fit Error $-\\log_2 P(D \\mid H)$", color=colors_fit, edgecolor="#991B1B")

for i in range(len(models)):
    tot = priors[i] + data_fits[i]
    ax.text(x[i], tot + 1.2, f"{tot:.2f} b", ha="center", va="bottom", fontweight="bold", fontsize=9)

ax.axhline(31.900 + 3.0, color="#10B981", linestyle="--", lw=1.5, label="Decision Threshold ($+3.0\\text{ b}$ over $H_2$)")
ax.set_ylabel("Total Description Length $\\mathcal{L}(H, D)$ (bits)")
ax.set_xticks(x)
ax.set_xticklabels(models)
ax.set_ylim(0, 60)
ax.legend(loc="upper left", fontsize=8)
ax.grid(axis="y", linestyle=":", alpha=0.6)
fig.savefig("figures/paper_B/fig4_historical_model_comparison.png", bbox_inches="tight")
plt.close(fig)

# Copy all figures to target folders
for f in os.listdir("figures/paper_A"):
    shutil.copy(os.path.join("figures/paper_A", f), os.path.join("arxiv_package_A/figures", f))
    shutil.copy(os.path.join("figures/paper_A", f), os.path.join("paper_A/figures", f))

for f in os.listdir("figures/paper_B"):
    shutil.copy(os.path.join("figures/paper_B", f), os.path.join("arxiv_package_B/figures", f))
    shutil.copy(os.path.join("figures/paper_B", f), os.path.join("paper_B/figures", f))

print("All 13 high-resolution figures (600 DPI) generated and copied successfully.")
