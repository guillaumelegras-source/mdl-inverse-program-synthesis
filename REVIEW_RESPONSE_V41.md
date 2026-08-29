# REVIEW_RESPONSE_V41 — TMLR submission candidate (v4 → v4.1)

v4.1 is an editorial and reproducibility pass on a scientifically valid V4 manuscript. No frozen $N=5000$ metric was changed. C1–C3, the 20-family benchmark, seeds, and `results/paper_a/*.json` were not edited.

Canonical sources: `paper/main.tex` and snapshot `paper/main_v41.tex`. PDF: `paper/main.pdf`. Reproducibility: `ARTIFACT.md`.

The base manuscript in this clone was labelled v3.1.0 in the TeX date line; it is the scientifically valid V4 text. Version string is now **v4.1.0**.

---

## Remaining reviewer risks

These are the objections a TMLR reviewer can still raise honestly. None of them is hidden by v4.1.

1. **Recall $45.7\%$ at $d=2$.** The number is a search-depth ceiling on the Recoverable cohort, not a failure of Two-Part MDL. The $d=3$ horizon check ($88.4\%$ recall, PPV $98.0\%$, white-noise $0/500$) is the existing falsifier. A reviewer who wants $d=4$ exhaustive enumeration is asking for a different method (heuristic search). The boxed note in Section combinatorics already says $d=4$ is finite but outside the exhaustive budget.

2. **$n=6$ looks like a toy.** The paper now states this as a *validation protocol* (low-information regime), not a limit of the estimator. We still do not vary $n$. A row-count sweep would be new data.

3. **Synthetic-only external validity.** The eight-map sanity check is a *coherence* test on public elementary functions, not a real-world corpus and not a PySR bake-off. Historical validation is named as future work, without a named tablet.

4. **Operator costs look tuned.** The four-idea cost paragraph (compositional, Elias-inspired, frozen before experiments, identical across families) is unchanged in substance. Appendix B still sweeps $\Delta$ and $\varepsilon$, not $L(\mathrm{op})$. A cost ablation remains future work and is not claimed.

5. **Kraft sum $\kappa(2,2)=3.72>1$.** The lengths are not a prefix code. The paper already says so and uses a softmax on the competitive beam. A reviewer who insists on MML completeness has a fair scope objection; it is listed under “what is not claimed.”

6. **Option C relabeling vs v1.0.0.** $F_{16}$ and $F_{19}$ moved into the positive class. The diagnostic (same frozen predictions) is in the Discussion. Headline recall is not a like-for-like successor of v1.0.0.

7. **No stacked discrete noise.** Combined corruption remains future work. The generator injects one of $\{drift, carry, slip\}$ per cell.

v4.1 does **not** invent a PySR comparison, a combined-noise run, or a $d=4$ pass to close these risks.

---

## Why the protocol is scientifically delimited

The paper answers one question: how to reconstruct a discrete program from short numerical tables when intermediate states are latent and errors are discrete corruptions rather than Gaussian noise.

The Domain of Validity table (immediately before the Discussion) is the claim boundary:

| Component | Scope |
| --- | --- |
| $\mathrm{DSL}_0$ | validated |
| $d\le 2$ exhaustive enumeration | validated |
| Short tables ($n=6$ in the protocol) | validated |
| Discrete cell corruption | validated |
| Continuous symbolic regression | not claimed |
| Rich DSL | future work |

The Conclusion now repeats that boundary as **what is demonstrated** / **what is not claimed** / **future work** (richer DSL, larger structured tables, historical validation). No Plimpton reference. No “second paper.”

The Related Work cut (~the four itemize lists and four subsection wrappers) leaves Table `tab:related` as the comparison. Introduces no new SOTA race.

---

## Why $d=2$ is a protocol choice

Three independent arguments, unchanged in substance from V4:

- **A. Expressivity.** The $d=2$ gate is meant to recover $F_{03}$, $F_{04}$, $F_{11}$, $F_{19}$. Other Recoverable families stay in the positive class so rejection is a false negative.
- **B. Exhaustive enumeration.** $72$ trees at $d=2$ vs $20{,}812$ at $d=3$ vs $1.73\times 10^9$ at $d=4$. Exhaustiveness is the claim; a beam would be a different method.
- **C. Falsifiability.** $d=3$ is a horizon check on the same tables, seeds, labels, $\varepsilon$, and $\Delta$.

The new sanity check is consistent with that choice: $y=2x$ is in the $d\le 2$ pool and is accepted; $y=x+3$, $y=x^2+2x$, and $(x+1)/(x-1)$ are rejected at $d=2$ and recovered at $d=3$ by composing $\{1,2\}$. That is coherence, not a new benchmark.

---

## Why the benchmark is reproducible

- Generator code is independent Python (loops, accumulators, modular residue), not concatenations of $\mathrm{DSL}_0$ nodes.
- `seed_base=10000`, $\varepsilon=0.05$, $n=6$, Recoverable labels, and the $40/30/20/10$ split are in `src/synthetic/generator_v2.py` and `experiments/run_paper_a_study.py`.
- Frozen scores: `results/paper_a/study_metrics.json` and `study_summary.json`. Figure scripts read JSON; they do not re-estimate metrics.
- CI (`pytest`, Python 3.11/3.12) checks $\mathrm{DSL}_0$, cohort labels, $F_{11}$/$F_{20}$ smoke tests, and the $d=2$ sanity assertions. CI does not replay $N=5000$.
- `ARTIFACT.md` lists paths, commands, table-to-JSON mapping, and Python versions.

No seed, JSON artefact, or performance table was modified in v4.1. The only new artefact is `results/canonical_sanity/sanity_metrics.json`, produced by `scripts/canonical_sanity_check.py`.
