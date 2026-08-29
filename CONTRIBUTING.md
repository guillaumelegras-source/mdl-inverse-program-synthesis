# Contributing

This repository is the frozen companion code for Paper A. Protocol constants are frozen.

## Install

Python 3.11+.

```bash
python -m pip install -e ".[dev]"
```

See [ARTIFACT.md](ARTIFACT.md) for the full artefact map (JSON → tables/figures).

## Protocol tests

```bash
python -m pytest tests -q
```

These are the same checks GitHub Actions runs. CI does not execute the \(N=5000\) study.

## Reproduce the study

```bash
python experiments/run_paper_a_study.py --max-n 5000 --jobs -1
python scripts/generate_paper_a_figures_from_results.py
```

## Compile the paper

Local preview (Tectonic):

```bash
cd paper && tectonic -X compile main.tex
```

arXiv zip (pdfLaTeX, no extra TeX/PDF):

```bash
python scripts/pack_arxiv.py
```

## Issues and pull requests

Issues and PRs are welcome for **replication bugs**: install, protocol tests, figure regeneration from frozen JSON, or paper compile.

Please do not open PRs that change protocol constants (DSL, \(\varepsilon\), \(\Delta_{\mathrm{MDL}}\), seeds, Recoverable cohort labelling) or replace the frozen \(N=5000\) scores.
