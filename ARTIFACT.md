# ARTIFACT.md — TMLR / arXiv reproducibility

Companion artefact for:

> Guillaume Legras. *Two-Part MDL for Inverse Program Synthesis from Short Tables with Discrete Cell Noise.* Pre-print, August 2026 (v4.1.0). [10.5281/zenodo.23043524](https://doi.org/10.5281/zenodo.23043524).

This file is the reproducibility entry point. Protocol constants are **frozen**. Do not edit `results/paper_a/*.json` to “fix” a table.

---

## 1. Repository structure

| Path | Role |
| :--- | :--- |
| `paper/main.tex` | Canonical manuscript (v4.1.0) |
| `paper/main.pdf` | Local compiled PDF (not for the arXiv zip) |
| `paper/figures/` | Result figures (PNG) plus conceptual TikZ in the TeX |
| `src/dsl/` | `DSL_0` AST, primitives, enumerator |
| `src/error_model/` | Five-channel discrete-jump likelihood |
| `src/null_models/m0.py` | Gaussian-marginal null $M_0$, $\Delta=3$ bits |
| `src/synthetic/generator_v2.py` | 20-family generator (independent of the enumerator) |
| `src/experiments/paper_a_study.py` | Enumeration, MDL gate, baselines, $N$-sweep |
| `experiments/run_paper_a_study.py` | CLI replay of the frozen study |
| `scripts/generate_paper_a_figures_from_results.py` | Figures from frozen JSON (no re-estimation) |
| `scripts/canonical_sanity_check.py` | Eight-map coherence check (not the $N=5000$ draw) |
| `scripts/pack_arxiv.py` | Minimal arXiv zip (`dist/arxiv_source.zip`) |
| `scripts/summarize_delta_sweep.py` | $\Delta$ / $\varepsilon$ appendix tables from `results/paper_a_sensitivity/` |
| `tests/scientific/` | Protocol + sanity tests (CI) |
| `tests/unit/` | DSL / $M_0$ unit tests |
| `results/paper_a/study_metrics.json` | Frozen $N=5000$ scores used by the paper |
| `results/paper_a/study_summary.json` | Frozen headline metrics + nested prefixes |
| `results/paper_a_sensitivity/` | $\Delta$, $\varepsilon$, and $d=3$ artefacts |
| `results/canonical_sanity/sanity_metrics.json` | Eight-map sanity check |
| `.github/workflows/ci.yml` | pytest on Python 3.11 and 3.12 |

Local-only (gitignored, not required): `legacy/`, `archive/`, `reviews/`.

---

## 2. Python versions

- **Required:** Python $\ge$ 3.11 (`pyproject.toml`).
- **CI:** 3.11 and 3.12 (`.github/workflows/ci.yml`).
- **Dependencies:** `pydantic>=2.5`, `numpy>=1.26`, `scipy>=1.11`, `matplotlib>=3.8`. Dev extra: `pytest`, `hypothesis`, `pytest-cov`.

```bash
python -m pip install -e ".[dev]"
python -m pytest tests -q
```

CI does **not** replay $N=5000$.

---

## 3. Frozen protocol (do not change)

- $\mathrm{DSL}_0=\{\texttt{ADD},\texttt{SUB},\texttt{MUL},\texttt{DIV},\texttt{COPY}\}$, $C_{\mathrm{init}}=\{1,2\}$, $d\le 2$
- $n=6$ training rows, $\varepsilon=0.05$, $\Delta_{\mathrm{MDL}}=3$ bits
- `seed_base=10000`
- Positive class = Recoverable cohort (Option C), mix $40/30/20/10$
- Nested prefixes of one $N=5000$ draw

---

## 4. Reproduce the study (optional full replay)

The paper’s numbers are already in `results/paper_a/`. A full replay overwrites that directory; keep a copy if you only want to verify.

```bash
python experiments/run_paper_a_study.py --max-n 5000 --jobs -1
```

- `--jobs 0` serial; `--jobs -1` all cores.
- Wall-clock is machine-dependent. The published $d=3$ horizon check on the same tables took 53 minutes on four workers; $d=2$ is substantially faster.
- Seeds, generator, scorer, and gate must match Section 3 of the paper. Do not pass a different `--max-depth` or `--noise-rate` and call the result the frozen study.

---

## 5. Generate figures

Figures are **derived** from frozen JSON. They do not re-estimate PPV, recall, or FPR.

```bash
python scripts/generate_paper_a_figures_from_results.py
```

Reads `results/paper_a/study_metrics.json`, writes PNGs to `paper/figures/`:

- `fig4_roc_curve.png`, `fig5_pr_curve.png`, `fig6_confusion_matrix.png`
- `fig7_entropy_histogram.png`, `fig10_sample_convergence.png`
- `fig_baselines.png`, `fig_family_anatomy.png`, `fig_search_pool.png`

Conceptual figures (pipeline, generative hierarchy, design axes, $M_0$ gate) are TikZ in `paper/main.tex` and need no JSON.

---

## 6. Regenerate tables

| Table in the paper | Source |
| :--- | :--- |
| Headline operating characteristics | `results/paper_a/study_summary.json` → cohort `"5000"` / `mdl` |
| Baselines vs MDL | same file, keys `mdl`, `beam_l1`, `exact_match` |
| Nested $N$ prefixes | `study_summary.json` → `cohorts["50"…"5000"]` |
| $d=3$ horizon | `results/paper_a_sensitivity/d3/` |
| $\Delta$ and $\varepsilon$ sweeps | `results/paper_a_sensitivity/` + `scripts/summarize_delta_sweep.py` |
| Canonical sanity check | `results/canonical_sanity/sanity_metrics.json` |
| Pool sizes / Kraft sums | counted by the enumerator; $d=4$ is the closed combinatorial count, not a run |

The LaTeX tables are transcribed from those artefacts. After a replay, copy the JSON fields into `paper/main.tex` only if the integers match the frozen study; a mismatch is a replication bug, not a licence to edit the JSON by hand.

---

## 7. Canonical sanity check (not the benchmark)

```bash
python scripts/canonical_sanity_check.py
```

Eight public maps on $x\in\{0,2,3,4,5,6\}$ (and six $(x,y)$ rows for $xy$ and $x-y$), clean cells, same frozen gate. Writes `results/canonical_sanity/sanity_metrics.json`. This is a coherence check (Section Canonical sanity check). It is **not** compared to PySR and is **not** part of the $N=5000$ draw.

---

## 8. Compile the paper

Local preview (Tectonic):

```bash
cd paper && tectonic -X compile main.tex
```

arXiv Submission 1.5 (pdfLaTeX). Do **not** upload the git repo or `paper/main.pdf`. Pack only the TeX and the eight used PNGs:

```bash
python scripts/pack_arxiv.py
```

Upload `dist/arxiv_source.zip`. Choose **pdflatex** if the form asks. The zip root contains `main.tex`, `00README` (`compiler: pdflatex`), and `figures/`. Check the arXiv-generated PDF before announcing.

---

## 9. What CI covers

```bash
python -m pytest tests -q
```

Includes $\mathrm{DSL}_0$ membership, Recoverable labels, $F_{11}$ / $F_{20}$ smoke tests, and $d=2$ sanity assertions ($y=2x$ and $xy$ accepted; $3x+1$ rejected).

---

## 10. Cite

Preprint: [10.5281/zenodo.23043524](https://doi.org/10.5281/zenodo.23043524) ([record](https://zenodo.org/records/23043524)). Machine-readable metadata: [`CITATION.cff`](CITATION.cff). License: CC BY 4.0.
