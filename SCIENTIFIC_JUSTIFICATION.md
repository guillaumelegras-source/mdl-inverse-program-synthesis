# SCIENTIFIC_JUSTIFICATION — protocol choices in v3.0

This note is the referee-facing defence of the protocol. It does not add numbers beyond those already in `results/paper_a/` and `results/paper_a_sensitivity/`.

---

## 1. What v3.0 changed

| Choice | Where in the paper | Status of the evidence |
| :--- | :--- | :--- |
| $n=6$ as a low-information regime | Intro § Why short tables?; Discussion § $n=6$ | Argument + existing entropy / exact-match facts. $n$ was not swept. |
| Intro vs related work | §1 vs §2 | Editorial. No numbers. |
| $d=2$ as headline depth | Method § Why $d=2$?; Table of expressivity | Classification of intended maps, checked against frozen $d=2$ accepts and the existing $d=3$ run. |
| $d=4$ out of protocol | Boxed note after pool sizes | Combinatorial count already in v2; wall-clock scale already in v2. Distinction: not undecidable vs not exhaustive-on-this-machine. |
| Five channels | Method table | Motivations, not a new corpus. Orthogonal *classes*, not fitted weights. |
| Combined jumps | Discussion | **Limitation.** Generator cannot stack channels (see §3). |
| $L(\texttt{ADD})=1.5$, $L(\texttt{MUL})=2$ | Method § costs | Frozen convention. $F_{11}$ worked example shows the tie-break. **Not** swept in Appendix B. |
| 20 families as a covering | Figure of seven axes | Design map. Same families as v2. |

Headline metrics (PPV $97.2\%$, recall $45.7\%$, FPR $0.87\%$, $d=3$ recall $88.4\%$, baselines, family accepts) are the v2 frozen artefacts.

---

## 2. What could not be done without new data

These are the experiments a referee may still request. They were **not** invented.

### Combined discrete noise (Task 6, Case B)

`src/synthetic/generator_v2.py`, `_inject_discrete_noise`:

- with probability $1-\varepsilon$, return $y$ unchanged;
- otherwise choose **one** of `{drift_up, drift_down, carry_up, carry_down, slip_pos, slip_neg}`.

There is no composition operator. $F_{19}$ multiplies a clean sum by $60^{\mathrm{Ber}(0.5)}$; that is a structured family, not a stack of the five scorer channels. Reporting drift$+$carry or drift$+$slip numbers would have required a new generator, a new $N=5{,}000$ draw, and a new JSON. That was out of scope.

### Operator-cost ablation

Appendix B re-thresholds $\Delta\in\{1,3,5\}$ and regenerates at $\varepsilon\in\{0,0.05,0.10\}$. It does not touch `complexity_cost` in `src/dsl/primitives.py`. Claiming that $1.5$ vs $2.0$ was “validated in Appendix B” would be false. v3.0 says so.

### Row-count sweep

$n=6$ is fixed. No $n\in\{4,8,12,20\}$ curve exists in the artefacts.

### $d=4$ exhaustive pass

The count $1.73\times 10^{9}$ is closed-form. A full $N=5{,}000$ exhaustive pass is not in the repo. A *heuristic* $d=4$ search would not be the same method.

### External corpora

Sensor logs, laboratory notebooks, and tablets remain motivations, not data.

---

## 3. Recommended experiments for a future V4

In order of scientific return per compute, given an exhaustiveness claim:

1. **Stacked jumps (the missing Case A).** Extend `_inject_discrete_noise` to apply two named channels on a cell with a small probability. Re-run the frozen seeds at $d\le 2$. Report PPV/recall vs the single-channel $\varepsilon$ sweep. This is the honest answer to “combined discrete noise.”
2. **Cost-table sensitivity.** Two or three frozen tables, e.g. equal arithmetic costs $(2,2,2.5)$ vs the current $(1.5,1.5,2,2.5)$, vs swapping ADD/MUL. Re-score the existing $N=5{,}000$ pool if $L(P)$ can be recomputed from stored ASTs; otherwise re-enumerate at $d=2$ (cheap). Do not fit costs to PPV.
3. **Per-table row count.** Nested $n\in\{4,6,8,12\}$ at fixed $N$ (or a smaller $N$ if cost bites). Tests whether observational equivalence, not the gate, is the $n=6$ bottleneck.
4. **Held-out rows.** The generator already stores two unused test rows. A confirmation sample per table would address the “no per-table confirmation” threat. It is a protocol change, not a free diagnostic.
5. **Not recommended as V4 headline:** exhaustive $d=4$. It does not add $\sqrt{\cdot}$ or $60$, and it drops exhaustiveness unless one accepts multi-year CPU. A *sampled* $d=4$ beam belongs in a different paper.

---

## 4. End-of-mission summary

### Modifications realized

- Why short tables; identifiability; $N$ vs $n$.
- Intro stripped of a second related-work catalogue.
- Why $d=2$, with an expressivity table using existing $d=2$/$d=3$ facts.
- Why not $d=4$, as budget vs impossibility.
- Five-channel motivation table.
- Honest Case B on combined noise.
- Frozen prior costs defended without calling them optimal; Appendix B scope corrected.
- Seven-axis covering figure.

### Impossible without regeneration

- drift $+$ carry, drift $+$ slip.
- Any new PPV/recall.
- A $d=4$ exhaustive cohort.
- A learned or cross-validated cost table.

### Style

Claims that are arguments are written as arguments. Claims that are measurements point to JSON. Limitations are labelled as limitations.
