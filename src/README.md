# `src/` layout

Canonical Paper A package. Frozen replay path: `experiments/paper_a_study.py` → `DSL.enumerate_programs` → M0 / error model / Generator V2.

- `experiments/paper_a_study.py` — enumeration, MDL gate, baselines, N-sweep
- `synthetic/generator_v2.py` — 20 families, Recoverable / Ambiguous / Trap / Noise
- `error_model/models.py` — discrete jump likelihood
- `null_models/m0.py` — Δ = 3 bits vs \(M_0\) (working threshold BF = 8)
- `dsl/` — \(\mathrm{DSL}_0\) AST, primitives, and `enumerate_programs`
- `typing/epistemic.py` — epistemic categories used by the DSL

Leftover lab code (tablet / Bayesian / unsupervised) is local-only under `legacy/` and is not imported by the frozen study.
