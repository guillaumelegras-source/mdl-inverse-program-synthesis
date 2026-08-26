from __future__ import annotations
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
"""Red Team Experimental Benchmark Harness."""

import math
import random
from fractions import Fraction
from typing import Any, Callable, Sequence
from pydantic import BaseModel

from src.dsl.dsl import DSL
from src.dsl.models import ASTNode, OpNode, InputNode, ConstNode
from src.dsl.primitives import (
    Primitive,
    PRIMITIVE_ADD,
    PRIMITIVE_SUB,
    PRIMITIVE_MUL,
    PRIMITIVE_DIV,
    PRIMITIVE_COPY,
    PRIMITIVE_RECIPROCAL,
    PRIMITIVE_SQUARE,
)
from src.synthesis.enumerative import EnumerativeSynthesizer
from src.inference.bayesian import BayesianInferenceEngine, BayesianPrior, PriorRegistry
from src.mdl.engine import MDLEngine
from src.null_models.m0 import NullModelM0
from src.validation.identifiability import IdentifiabilityAnalyzer


class RedTeamHarness:
    """Runs comprehensive adversarial stress tests across all 8 phases."""

    @staticmethod
    def run_phase_2_and_3_generators() -> dict[str, Any]:
        """Evaluate Independent Generators G1 to G6 against discovery engine."""
        results = {}
        synthesizer = EnumerativeSynthesizer()
        dsl = DSL.minimal_arithmetic(input_dim=2)

        # G1: Independent Harmonic Mean (y = (2*x0*x1)/(x0+x1))
        g1_train_x = [[Fraction(x0, 1), Fraction(x1, 1)] for x0, x1 in [(2, 2), (3, 6), (4, 4), (6, 3), (2, 8)]]
        g1_train_y = [Fraction(2 * x0 * x1, x0 + x1) for x0, x1 in [(2, 2), (3, 6), (4, 4), (6, 3), (2, 8)]]
        res_g1 = synthesizer.synthesize(dsl, g1_train_x, g1_train_y, max_depth=3)
        results["G1_Harmonic"] = {
            "recovered": res_g1.best_candidate.is_exact_fit if res_g1.best_candidate else False,
            "best_prog": res_g1.best_candidate.canonical_program_str if res_g1.best_candidate else "NONE",
            "passed_null": res_g1.null_comparison.passed_null_test,
        }

        # G2: DAG Shared Subexpression y = (x0 - x1 + 1) * (x0 - x1 - 1)
        g2_train_x = [[Fraction(5, 1), Fraction(2, 1)], [Fraction(6, 1), Fraction(3, 1)], [Fraction(7, 1), Fraction(2, 1)], [Fraction(4, 1), Fraction(1, 1)]]
        g2_train_y = [Fraction((x[0] - x[1] + 1) * (x[0] - x[1] - 1)) for x in g2_train_x]
        res_g2 = synthesizer.synthesize(dsl, g2_train_x, g2_train_y, max_depth=3)
        results["G2_DAG"] = {
            "recovered": res_g2.best_candidate.is_exact_fit if res_g2.best_candidate else False,
            "best_prog": res_g2.best_candidate.canonical_program_str if res_g2.best_candidate else "NONE",
            "passed_null": res_g2.null_comparison.passed_null_test,
        }

        # G3: Stateful 2-step recurrence (u_t = 2*u_{t-1} - u_{t-2})
        g3_train_x = [[Fraction(1, 1), Fraction(3, 1)], [Fraction(2, 1), Fraction(5, 1)], [Fraction(4, 1), Fraction(7, 1)], [Fraction(3, 1), Fraction(8, 1)]]
        g3_train_y = [Fraction(2 * x[1] - x[0]) for x in g3_train_x]
        res_g3 = synthesizer.synthesize(dsl, g3_train_x, g3_train_y, max_depth=3)
        results["G3_Recurrence"] = {
            "recovered": res_g3.best_candidate.is_exact_fit if res_g3.best_candidate else False,
            "best_prog": res_g3.best_candidate.canonical_program_str if res_g3.best_candidate else "NONE",
            "passed_null": res_g3.null_comparison.passed_null_test,
        }

        # G4: Complex Latent State Accumulation (Unordered memory)
        # Not expressible as f(x0, x1) without state
        g4_train_x = [[Fraction(1, 1), Fraction(2, 1)], [Fraction(2, 1), Fraction(3, 1)], [Fraction(3, 1), Fraction(1, 1)], [Fraction(4, 1), Fraction(2, 1)]]
        g4_train_y = [Fraction(2, 1), Fraction(8, 1), Fraction(11, 1), Fraction(19, 1)]  # Cumulative sum of x0*x1
        res_g4 = synthesizer.synthesize(dsl, g4_train_x, g4_train_y, max_depth=2)
        results["G4_StatefulMemory"] = {
            "recovered": res_g4.best_candidate.is_exact_fit if res_g4.best_candidate else False,
            "best_prog": res_g4.best_candidate.canonical_program_str if res_g4.best_candidate else "NONE",
            "passed_null": res_g4.null_comparison.passed_null_test,
        }

        # G5: Non-compositional modular lookup ((60*x0 + x1) % 360)
        g5_train_x = [[Fraction(1, 1), Fraction(30, 1)], [Fraction(2, 1), Fraction(40, 1)], [Fraction(6, 1), Fraction(10, 1)], [Fraction(7, 1), Fraction(20, 1)]]
        g5_train_y = [Fraction((60 * int(x[0]) + int(x[1])) % 360, 1) for x in g5_train_x]
        res_g5 = synthesizer.synthesize(dsl, g5_train_x, g5_train_y, max_depth=2)
        results["G5_ModularLookup"] = {
            "recovered": res_g5.best_candidate.is_exact_fit if res_g5.best_candidate else False,
            "best_prog": res_g5.best_candidate.canonical_program_str if res_g5.best_candidate else "NONE",
            "passed_null": res_g5.null_comparison.passed_null_test,
        }

        # G6: Non-identifiable random noise
        rng = random.Random(42)
        g6_train_x = [[Fraction(rng.randint(1, 50), 1), Fraction(rng.randint(1, 50), 1)] for _ in range(6)]
        g6_train_y = [Fraction(rng.randint(100, 999), 1) for _ in range(6)]
        res_g6 = synthesizer.synthesize(dsl, g6_train_x, g6_train_y, max_depth=2)
        results["G6_NoiseTrap"] = {
            "recovered": res_g6.best_candidate.is_exact_fit if res_g6.best_candidate else False,
            "best_prog": res_g6.best_candidate.canonical_program_str if res_g6.best_candidate else "NONE",
            "passed_null": res_g6.null_comparison.passed_null_test,
        }

        return results

    @staticmethod
    def run_phase_4_dsl_leakage() -> dict[str, Any]:
        """Compare solution space and complexity across DSL-A, DSL-B, DSL-C."""
        # Target: Difference of squares y = x0^2 - x1^2
        inputs = [[Fraction(5, 1), Fraction(3, 1)], [Fraction(10, 1), Fraction(6, 1)], [Fraction(13, 1), Fraction(12, 1)]]
        targets = [Fraction(16, 1), Fraction(64, 1), Fraction(25, 1)]

        dsl_a = DSL.minimal_arithmetic(input_dim=2) # Minimal
        dsl_b = DSL(
            id="DSL_B_ADDITIVE_RATIO",
            primitives=(PRIMITIVE_ADD, PRIMITIVE_SUB, PRIMITIVE_DIV, PRIMITIVE_COPY),
            constants=(Fraction(1, 1), Fraction(2, 1)),
            input_dim=2,
        ) # Without direct multiplication
        dsl_c = DSL.extended_babylonian(input_dim=2) # Enriched with SQUARE

        synthesizer = EnumerativeSynthesizer()
        res_a = synthesizer.synthesize(dsl_a, inputs, targets, max_depth=3)
        res_b = synthesizer.synthesize(dsl_b, inputs, targets, max_depth=3)
        res_c = synthesizer.synthesize(dsl_c, inputs, targets, max_depth=3)

        return {
            "DSL_A_Minimal": {
                "programs_evaluated": res_a.total_programs_evaluated,
                "best_prog": res_a.best_candidate.canonical_program_str if res_a.best_candidate else "NONE",
                "mdl_bits": res_a.best_candidate.total_mdl_bits if res_a.best_candidate else 999.0,
            },
            "DSL_B_NoMul": {
                "programs_evaluated": res_b.total_programs_evaluated,
                "best_prog": res_b.best_candidate.canonical_program_str if res_b.best_candidate else "NONE",
                "mdl_bits": res_b.best_candidate.total_mdl_bits if res_b.best_candidate else 999.0,
            },
            "DSL_C_Enriched": {
                "programs_evaluated": res_c.total_programs_evaluated,
                "best_prog": res_c.best_candidate.canonical_program_str if res_c.best_candidate else "NONE",
                "mdl_bits": res_c.best_candidate.total_mdl_bits if res_c.best_candidate else 999.0,
            },
        }

    @staticmethod
    def run_phase_5_adversarial_priors() -> dict[str, Any]:
        """Demonstrate model rank flipping under hostile priors."""
        inputs = [[Fraction(1, 1), Fraction(1, 1)], [Fraction(2, 1), Fraction(2, 1)], [Fraction(3, 1), Fraction(3, 1)]]
        targets = [Fraction(2, 1), Fraction(4, 1), Fraction(6, 1)] # y = 2*x0 or x0 + x1

        dsl = DSL.minimal_arithmetic(input_dim=2)
        synthesizer = EnumerativeSynthesizer()
        res = synthesizer.synthesize(dsl, inputs, targets, max_depth=2)

        # Prior A: heavily penalizes multiplication, favors addition
        prior_a = BayesianPrior(
            prior_id="PRIOR_A_ANTI_MUL",
            description="Anti-multiplication prior",
            depth_penalty_lambda=0.5,
            primitive_weights={"MUL": 10.0, "ADD": -2.0},
        )

        # Prior B: heavily penalizes addition, favors multiplication
        prior_b = BayesianPrior(
            prior_id="PRIOR_B_ANTI_ADD",
            description="Anti-addition prior",
            depth_penalty_lambda=0.5,
            primitive_weights={"ADD": 10.0, "MUL": -2.0},
        )

        rep_a = BayesianInferenceEngine.infer(res.candidate_models, prior_a)
        rep_b = BayesianInferenceEngine.infer(res.candidate_models, prior_b)

        return {
            "top_model_under_prior_a": rep_a.top_model_id,
            "top_posterior_under_prior_a": rep_a.top_model_posterior,
            "top_model_under_prior_b": rep_b.top_model_id,
            "top_posterior_under_prior_b": rep_b.top_model_posterior,
            "did_ranking_flip": (rep_a.top_model_id != rep_b.top_model_id),
        }

    @staticmethod
    def run_phase_6_error_model_stress() -> dict[str, Any]:
        """Measure threshold where error flexibility allows wrong model to beat true complex model."""
        # True: y = x0 * x1 + 2
        # Wrong: y = x0 + x1 (with 1 data point corrupted)
        inputs = [[Fraction(2, 1), Fraction(3, 1)], [Fraction(3, 1), Fraction(4, 1)], [Fraction(4, 1), Fraction(5, 1)]]
        targets = [Fraction(8, 1), Fraction(14, 1), Fraction(22, 1)] # 2*3+2=8, 3*4+2=14, 4*5+2=22

        # Candidate 1: True complex model MUL(x0, x1) + 2 (Complexity = 15 bits, 0 residual)
        # Candidate 2: Wrong simpler model ADD(x0, x1) (Complexity = 6 bits, residuals: 3, 7, 13)
        
        # Test error code length scaling
        l_m_true = 15.0
        l_m_wrong = 6.0
        
        l_d_true = 0.0 # exact
        l_d_wrong_exact = MDLEngine.compute_independent_data_code_length([Fraction(5, 1), Fraction(7, 1), Fraction(9, 1)], targets)

        return {
            "true_model_total_mdl": l_m_true + l_d_true,
            "wrong_model_program_mdl": l_m_wrong,
            "wrong_model_residual_mdl": l_d_wrong_exact,
            "wrong_model_total_mdl": l_m_wrong + l_d_wrong_exact,
            "does_mdl_prevent_absorption": (l_m_true + l_d_true < l_m_wrong + l_d_wrong_exact),
        }

    @staticmethod
    def run_phase_7_mdl_coders_sensitivity() -> dict[str, Any]:
        """Compare candidate rankings under Uniform, Structural, and Universal MDL Coders."""
        inputs = [[Fraction(2, 1)], [Fraction(4, 1)], [Fraction(6, 1)]]
        targets = [Fraction(4, 1), Fraction(8, 1), Fraction(12, 1)]

        dsl = DSL.minimal_arithmetic(input_dim=1)
        synthesizer = EnumerativeSynthesizer()
        res = synthesizer.synthesize(dsl, inputs, targets, max_depth=2)

        # 1. Structural Coder (Standard MDLEngine)
        structural_rep = MDLEngine.evaluate(res.candidate_models, targets)

        # 2. Uniform Coder: fixed 3 bits per node
        uniform_scores = []
        for c in res.candidate_models:
            l_m_uni = c.program.node_count() * 3.0
            l_d = MDLEngine.compute_independent_data_code_length(c.predictions, targets)
            uniform_scores.append((c.canonical_program_str, l_m_uni + l_d))
        uniform_scores.sort(key=lambda x: x[1])

        # 3. Universal Elias Coder
        universal_scores = []
        for c in res.candidate_models:
            l_m_univ = 2.0 * math.log2(1 + c.program.node_count()) + 4.0
            l_d = MDLEngine.compute_independent_data_code_length(c.predictions, targets)
            universal_scores.append((c.canonical_program_str, l_m_univ + l_d))
        universal_scores.sort(key=lambda x: x[1])

        return {
            "top_structural": structural_rep.top_model_id,
            "top_uniform": uniform_scores[0][0],
            "top_universal": universal_scores[0][0],
            "are_all_top_models_identical": (structural_rep.top_model_id == uniform_scores[0][0] == universal_scores[0][0]),
        }


if __name__ == "__main__":
    p23 = RedTeamHarness.run_phase_2_and_3_generators()
    print("=== Phase 2 & 3 Generators ===")
    for k, v in p23.items():
        print(f"  {k}: {v}")

    p4 = RedTeamHarness.run_phase_4_dsl_leakage()
    print("=== Phase 4 DSL Leakage ===")
    for k, v in p4.items():
        print(f"  {k}: {v}")

    p5 = RedTeamHarness.run_phase_5_adversarial_priors()
    print("=== Phase 5 Adversarial Priors ===")
    for k, v in p5.items():
        print(f"  {k}: {v}")

    p6 = RedTeamHarness.run_phase_6_error_model_stress()
    print("=== Phase 6 Error Model ===")
    for k, v in p6.items():
        print(f"  {k}: {v}")

    p7 = RedTeamHarness.run_phase_7_mdl_coders_sensitivity()
    print("=== Phase 7 MDL Coders ===")
    for k, v in p7.items():
        print(f"  {k}: {v}")