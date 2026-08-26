# Appendix D: Configuration Parameters & Execution Scripts

## 1. Hyperparameters

| Parameter | Symbol | Value | Formal Role / Constraint |
| :--- | :--- | :--- | :--- |
| Max AST Depth | $d_{\max}$ | 2 | Combinatorial exploration limit ($20,812$ programs) |
| Max Arity | $B_{\max}$ | 2 | Binary branching factor constraint |
| MDL Acceptance Threshold | $\Delta_{\text{MDL}}$ | 3.0 bits | Minimum compression over null model $M_0$ ($B_{10} \ge 8$) |
| Floating Drift Scale | $S_{\text{drift}}$ | $60^{\pm 1}$ | Base-60 floating place-value ambiguity |
| Carry Jump Margin | $\delta_{\text{carry}}$ | $\pm 60$ | Single-place sexagesimal carry drop |
| Geometric Slip Decay | $\gamma$ | 0.20 | Discrete wedge counting slip probability |
| Abort Penalty | $P_{\text{fail}}$ | $2^{-32}$ | Domain guard violation penalty |

## 2. Script Registry
* `scripts/generate_all_article_figures.py`: Generates all 13 vector figures.
* `scripts/run_500_benchmark.py`: Executes the 500 blind benchmark instances.
* `scripts/compile_publication_latex.py`: Compiles LaTeX manuscripts via Tectonic.
