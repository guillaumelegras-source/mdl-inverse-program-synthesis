# Protocole Standardisé d'Expérimentation et Schéma de Manifeste

Chaque expérience menée dans le laboratoire doit être reproductible, déterministe et enregistrée sous la forme d'un manifeste complet au format JSON/YAML dans `experiments/E{XX}_{nom}/manifest.yaml` et `results/E{XX}_{nom}/`.

---

### 1. Invariants de Reproductibilité

Une expérience valide doit obligatoirement figer :
1. La version exacte du dataset et de son modèle d'observation (`dataset_version`).
2. La version de la représentation appliquée (`representation_version`).
3. L'inventaire exhaustif des primitives autorisées dans le DSL (`dsl_version`, `primitives`).
4. Le modèle d'erreur utilisé et ses hyperparamètres de calibration (`error_model_version`).
5. Le prior probabiliste explicite (`prior_version`).
6. L'algorithme de recherche et sa graine pseudo-aléatoire (`search_algorithm`, `random_seed`).
7. L'ensemble complet des hypothèses activées (`active_assumptions`).

---

### 2. Schéma YAML du Manifeste d'Expérience

```yaml
experiment_id: "E01_synthetic_exact_recovery"
timestamp: "2026-08-20T12:00:00Z"
laboratory_version: "0.1.0"
git_commit: "a1b2c3d4e5f6..."
random_seed: 42

assumptions:
  - id: "ASM-REP-001"
    status: "HISTORICALLY_ATTESTED"
  - id: "ASM-DSL-001"
    status: "NEUTRAL"
  - id: "ASM-ERR-001"
    status: "NEUTRAL"

dataset:
  name: "synthetic_pythagorean_pairs"
  version: "1.0"
  generator_hidden_id: "GEN_SYNTH_01"
  num_samples: 15
  split:
    train_ratio: 0.7
    validation_ratio: 0.15
    test_ratio: 0.15

representation:
  type: "R2_numerical_exact"
  version: "1.0"

dsl:
  id: "DSL_0_minimal"
  version: "1.0"
  allowed_primitives:
    - "CONST"
    - "INPUT"
    - "ADD"
    - "SUB"
    - "MUL"
    - "RECIPROCAL"

error_model:
  id: "ERR_independent_bernoulli"
  version: "1.0"
  parameters:
    error_rate: 0.02
    distribution: "sparse_digit_substitution"

prior:
  id: "PRIOR_program_length_exponential"
  version: "1.0"
  parameters:
    length_penalty_lambda: 0.5

search_engine:
  algorithm: "enumerative_synthesis"
  max_depth: 4
  max_programs_evaluated: 50000
  timeout_seconds: 300

results:
  candidate_models:
    - model_id: "M_001"
      ast: "MUL(ADD(x, y), SUB(x, y))"
      posterior_score: 0.72
      mdl_cost_bits: 42.5
      syntactic_size: 7
    - model_id: "M_002"
      ast: "SUB(MUL(x, x), MUL(y, y))"
      posterior_score: 0.26
      mdl_cost_bits: 44.1
      syntactic_size: 9

  observational_equivalence:
    - class_id: "EQ_01"
      models: ["M_001", "M_002"]
      equivalence_type: "OBSERVATIONAL"
      diverges_out_of_sample: false

  null_model_comparison:
    m0_score: 0.02
    bayes_factor_vs_m0: 36.0
    passed_null_test: true

  identifiability:
    identified_properties:
      - "difference_of_squares_algebra"
      - "binary_generator_inputs"
    ambiguous_properties:
      - "operation_execution_order"
    unidentifiable_properties:
      - "intermediate_tablet_drafting_layout"

  sensitivity:
    prior_sensitivity: "LOW"
    dsl_sensitivity: "LOW"
    error_model_sensitivity: "LOW"

  discovery_status: "ROBUST_STRUCTURAL_RECOVERY"
  historical_claim: "NOT_EVALUATED"
```
