# Appendix A: Cryptographic Integrity & SHA-256 Manifest

## 1. Overview
To ensure complete immutability, tamper-evidence, and strict post-freeze verification, every algorithmic module, dataset, configuration, and experimental report is bound to a SHA-256 cryptographic seal recorded in `release/MANIFEST_v1.0.0.json`.

Master Release Seal: `662cdefdbf433e211fb6c64eb981e3a03f9d52a778489b3f1bed184c867bbcc5`

## 2. Module Inventory and Cryptographic Hashes

| Module Path | Category | Role | SHA-256 Digest |
| :--- | :--- | :--- | :--- |
| `src/dsl/dsl.py` | Grammar | AST Primitives & Complexity | `037b561c4701295b9d31a5c6ca8be2da4936d933a7590885e3a8ca0b1c70e28f` |
| `src/synthesis/enumerative.py` | Engine | Breadth-First AST Enumeration | `53229b48c40ffef109b85c13e4b7c197ba646be944061a9bc38e9c405ba8c6d1` |
| `src/inference/bayesian_mdl.py` | Inference | Two-Part Decoupled MDL | `9a7fe9391fbfe260c6d70bc7645eb4884fbf8dbe5fa42e88a03c2004dae7a46f` |
| `src/observation/observation_model.py`| Layer 1 | Immutable Cuneiform Traces | `c1d53086eb02271cecbdbdb13a17e0a290ec5ae2bfe35d9494aa8bfe9aa786c5` |
| `src/representation/representation_layer.py` | Layer 2 | Projections $R_1$ to $R_6$ | `e837ca7ce6e73ec78e47eeea7f86445582f3ef08c2a9a9bbf62efc2e0789bcde` |
| `src/scientific/generator_v2.py` | Benchmark | 20 Non-Compositional Families | `173eb8bfa79f64bf50529d10e5aa36881c633a61f365ca35e4d284a148a03eb6` |
| `src/scientific/automated_invariant_engine.py` | Invariants | Dilation & Symmetry Probes | `36f0ec5fbe2bfdbdfeb5255476a6b328a64931a742c385b2cfb8c56fa982a5c8` |
| `src/historical/historical_interpretation_engine.py` | History | Bayesian Historical Models | `9e380f2d8f99ad5f2f53fb0362f6b3b2446ee955d8f6d72491a5401e6ef920f3` |

## 3. Automated Verification Gate
The integrity of the manifest is continuously validated by unit test `tests/replication/test_replication_suite.py::test_manifest_v1_0_0_completeness_and_integrity`, preventing any unauthorized modification of reference algorithms.
