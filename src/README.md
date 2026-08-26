# `src/` layout

**Paper A (use these):**

- `experiments/paper_a_study.py` — enumeration, MDL gate, baselines, N-sweep
- `synthetic/generator_v2.py` — 20 families, Recoverable / Ambiguous / Trap / Noise
- `error_model/models.py` — discrete jump likelihood
- `null_models/m0.py` — \(\Delta = 3\) bits vs \(M_0\)
- `dsl/` — \(\mathrm{DSL}_0\) AST and `complexity_bits()`
- `mdl/engine.py`, `synthesis/enumerative.py` — scoring helpers

**Inherited / not the Paper A protocol:** `historical/`, `observation/historical_corpus.py`, `synthesis/unsupervised.py`, `inference/bayesian.py`, `validation/` (except as used by SCI tests), `experiments/runner.py`.
