# Two-Part MDL for inverse program synthesis

Frozen companion code for:

> Guillaume Legras. *Two-Part MDL for Inverse Program Synthesis from Short Tables with Discrete Cell Noise.* Pre-print, August 2026 (v1.3.1).

The study reconstructs arithmetic programs from **6-row** rational tables with **discrete cell noise**, using Two-Part MDL against a structureless null \(M_0\). Search is exhaustive \(\mathrm{DSL}_0\) enumeration at depth \(d\le 2\).

This repository is **not** an application to historical tablets, FPGA traces, or neural symbolic regression. Those are out of scope.

**License:** [CC BY 4.0](LICENSE)

## Canonical path (Paper A protocol)

| Role | Path |
| :--- | :--- |
| Runner | `experiments/run_paper_a_study.py` |
| Study | `src/experiments/paper_a_study.py` |
| 20-family generators | `src/synthetic/generator_v2.py` |
| Discrete error model | `src/error_model/models.py` |
| Null \(M_0\) | `src/null_models/m0.py` |
| DSL / costs | `src/dsl/` |
| Figures from JSON | `scripts/generate_paper_a_figures_from_results.py` |
| Protocol tests | `tests/scientific/test_paper_a_protocol.py` |
| Frozen metrics | `results/paper_a/study_summary.json` |
| Manuscript | `paper/main.tex` → `paper/main.pdf` |

Do **not** run `scripts/build_definitive_paper_A.py` (deprecated; it embeds a pre-replay draft). Do **not** use `scripts/generate_perfect_figures.py`. The older `replication_kit/` is not the Paper A entry point.

## Protocol (frozen)

- \(\mathrm{DSL}_0 = \{\texttt{ADD},\texttt{SUB},\texttt{MUL},\texttt{DIV},\texttt{COPY}\}\), constants \(\{1,2\}\), depth \(d\le 2\)
- 6 training rows, discrete noise \(\varepsilon=0.05\), \(\Delta_{\mathrm{MDL}}=3\) bits
- Positive class = Recoverable cohort (40% of \(N\)), including noisy \(d\le 2\) maps \(F_{16}\) and \(F_{19}\)
- Nested stratified prefixes of one \(N=5000\) draw, `seed_base=10000`

Headline on \(N=5000\): PPV 97.2%, recall 45.7%, FPR 0.87%, white-noise FPR 0/500.

## Setup

Python 3.11+.

```bash
python -m pip install -e ".[dev]"
python -m pytest tests/scientific/test_paper_a_protocol.py -q
```

## Reproduce the study

```bash
python experiments/run_paper_a_study.py --max-n 5000 --jobs -1
python scripts/generate_paper_a_figures_from_results.py
```

Compile the paper (Tectonic or another XeLaTeX-compatible engine):

```bash
cd paper && tectonic -X compile main.tex
```

## Layout notes

- `src/historical/`, `src/observation/historical_corpus.py`, and much of `docs/` are leftover from mixed lab work. They are not required to replay Paper A.
- `reviews/` is **not** peer review and is gitignored.
- `results/paper_a_option_b/` is an earlier labelling (F16/F19 as negatives), kept for the authors; it is not the frozen protocol.
