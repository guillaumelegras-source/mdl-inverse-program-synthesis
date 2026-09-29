# Two-Part MDL for inverse program synthesis

Frozen companion code for:

> Guillaume Legras. *Two-Part MDL for Inverse Program Synthesis from Short Tables with Discrete Cell Noise.* Pre-print, August 2026 (v4.1.0).

**Preprint:** [10.5281/zenodo.23043524](https://doi.org/10.5281/zenodo.23043524) ([Zenodo record 23043524](https://zenodo.org/records/23043524)). This repository is the code, seeds, and JSON artefacts linked from that record.

The study reconstructs arithmetic programs from **6-row** rational tables with **discrete cell noise**, using Two-Part MDL against a structureless null \(M_0\). Search is exhaustive \(\mathrm{DSL}_0\) enumeration at depth \(d\le 2\).

This repository is **not** an application to historical tablets, FPGA traces, or neural symbolic regression. Those are out of scope.

**Version:** 4.1.0

**Repository:** [github.com/guillaumelegras-source/mdl-inverse-program-synthesis](https://github.com/guillaumelegras-source/mdl-inverse-program-synthesis)

**License:** [CC BY 4.0](LICENSE)

Large language models were used as writing and programming assistants. All scientific claims, protocol constants, numerical results, and bibliographic entries were checked by the author against the frozen artefacts; the author takes full responsibility for the contents.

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
| Sensitivity Δ/ε | `results/paper_a_sensitivity/` |
| Manuscript | `paper/main.tex` (v4.1.0; snapshot `paper/main_v41.tex`) → `paper/main.pdf` |
| Reproducibility | [`ARTIFACT.md`](ARTIFACT.md) |

Do **not** run deprecated figure/benchmark scripts from older lab trees. The Paper A entry point is the table above.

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
python -m pytest tests -q
```

See [ARTIFACT.md](ARTIFACT.md) for the TMLR-oriented artefact list (repo layout, replay commands, figure and table regeneration, Python versions). See [CONTRIBUTING.md](CONTRIBUTING.md) for install and protocol tests.

## Reproduce the study

```bash
python experiments/run_paper_a_study.py --max-n 5000 --jobs -1
python scripts/generate_paper_a_figures_from_results.py
```

Compile the paper (Tectonic or another XeLaTeX-compatible engine):

```bash
cd paper && tectonic -X compile main.tex
```

## CI

GitHub Actions (`.github/workflows/ci.yml`) runs on push and pull requests for Python **3.11** and **3.12**: checkout, setup-python, `pip install -e ".[dev]"`, then

```bash
python -m pytest tests -q
```

The frozen \(N=5000\) study is **not** executed in CI.

## Cite

Cite the preprint [10.5281/zenodo.23043524](https://doi.org/10.5281/zenodo.23043524) and this repository. Machine-readable citation metadata is in [`CITATION.cff`](CITATION.cff).

## Layout notes

- `reviews/`, `legacy/`, and `archive/` are local-only (gitignored). They are not required to replay Paper A.
- Duplicate PDF copies (`paper/main copie*.pdf`) and TeX snapshots (`paper/main_v*.tex`) are gitignored.

The public tree is [github.com/guillaumelegras-source/mdl-inverse-program-synthesis](https://github.com/guillaumelegras-source/mdl-inverse-program-synthesis).
