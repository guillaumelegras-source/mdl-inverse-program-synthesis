"""Advanced Null Models (Null-1 to Null-6) for Epistemic Hypothesis Testing."""

from __future__ import annotations
import random
import math
from enum import Enum
from typing import Any, Sequence
from fractions import Fraction
from pydantic import BaseModel, ConfigDict, Field
from src.null_models.m0 import NullModelM0, NullComparisonResult


class NullModelType(str, Enum):
    """Six standard null model generator types."""
    NULL_1_RANDOM = "NULL_1_RANDOM"                          # Pure random uniform
    NULL_2_MARGINAL_PRESERVING = "NULL_2_MARGINAL_PRESERVING"  # Column shuffle (preserves marginals)
    NULL_3_POSITIONAL_PRESERVING = "NULL_3_POSITIONAL_PRESERVING" # Preserves monotonic row trends
    NULL_4_DISTRIBUTION_PRESERVING = "NULL_4_DISTRIBUTION_PRESERVING" # Parametric Gaussian/Laplace
    NULL_5_DEPENDENCY_DESTROYING = "NULL_5_DEPENDENCY_DESTROYING"   # Independent per-column resampling
    NULL_6_SYNTHETIC_NON_PROCEDURAL = "NULL_6_SYNTHETIC_NON_PROCEDURAL" # Smooth spline/polynomial


class AdvancedNullReport(BaseModel):
    """Results of pitting candidate program against all 6 null baselines."""
    model_config = ConfigDict(frozen=True)

    passed_all_null_tests: bool
    null_comparisons: dict[str, NullComparisonResult]
    failed_null_baselines: list[str]
    strongest_null_competitor: str


class AdvancedNullModelSuite:
    """Generates surrogate null datasets and evaluates candidate programs against them."""

    @staticmethod
    def generate_surrogate_data(
        inputs: Sequence[Sequence[Any]],
        targets: Sequence[Any],
        null_type: NullModelType,
        seed: int = 42,
    ) -> tuple[list[list[Any]], list[Any]]:
        """Generate surrogate dataset under the null hypothesis."""
        rng = random.Random(seed)
        N = len(targets)
        
        if null_type == NullModelType.NULL_1_RANDOM:
            # Uniform random values
            surr_in = [[Fraction(rng.randint(1, 50), 1) for _ in row] for row in inputs]
            surr_tgt = [Fraction(rng.randint(10, 500), 1) for _ in targets]
            return surr_in, surr_tgt

        elif null_type == NullModelType.NULL_2_MARGINAL_PRESERVING:
            # Shuffle targets to break causal link with inputs while strictly preserving marginals
            surr_in = [list(row) for row in inputs]
            surr_tgt = list(targets)
            rng.shuffle(surr_tgt)
            return surr_in, surr_tgt

        elif null_type == NullModelType.NULL_3_POSITIONAL_PRESERVING:
            # Preserves sorted monotonic order of targets with added noise
            sorted_tgt = sorted([float(t) for t in targets if t is not None])
            surr_in = [list(row) for row in inputs]
            surr_tgt = [Fraction(int(val + rng.randint(-5, 5)), 1) for val in sorted_tgt]
            return surr_in, surr_tgt

        elif null_type == NullModelType.NULL_4_DISTRIBUTION_PRESERVING:
            # Gaussian sampling using empirical mean and variance
            vals = [float(t) for t in targets if t is not None]
            mean = sum(vals) / len(vals) if vals else 0.0
            std = math.sqrt(sum((v - mean) ** 2 for v in vals) / len(vals)) if len(vals) > 1 else 1.0
            surr_in = [list(row) for row in inputs]
            surr_tgt = [Fraction(int(rng.gauss(mean, max(std, 1.0))), 1) for _ in range(N)]
            return surr_in, surr_tgt

        elif null_type == NullModelType.NULL_5_DEPENDENCY_DESTROYING:
            # Independently resample each column with replacement
            surr_in = []
            for col_idx in range(len(inputs[0])):
                col_pool = [row[col_idx] for row in inputs]
                resampled_col = [rng.choice(col_pool) for _ in range(N)]
                if not surr_in:
                    surr_in = [[val] for val in resampled_col]
                else:
                    for i, val in enumerate(resampled_col):
                        surr_in[i].append(val)
            surr_tgt = [rng.choice(targets) for _ in range(N)]
            return surr_in, surr_tgt

        elif null_type == NullModelType.NULL_6_SYNTHETIC_NON_PROCEDURAL:
            # Non-procedural smooth quadratic trend y = 3*i^2 + noise
            surr_in = [list(row) for row in inputs]
            surr_tgt = [Fraction(3 * (i + 1)**2 + rng.randint(-3, 3), 1) for i in range(N)]
            return surr_in, surr_tgt

        return [list(r) for r in inputs], list(targets)

    @classmethod
    def evaluate_against_all_nulls(
        cls,
        candidate_log_lik: float,
        candidate_complexity_bits: float,
        candidate_residuals: Sequence[float],
        inputs: Sequence[Sequence[Any]],
        targets: Sequence[Any],
        seed: int = 42,
    ) -> AdvancedNullReport:
        """Evaluate a candidate against Null-1 through Null-6."""
        m0 = NullModelM0()
        comparisons: dict[str, NullComparisonResult] = {}
        failed_nulls: list[str] = []

        # Standard M0
        m0_res = m0.compare_candidate(
            candidate_log_lik=candidate_log_lik,
            candidate_complexity_bits=candidate_complexity_bits,
            candidate_residuals=candidate_residuals,
            inputs=inputs,
            targets=targets,
        )
        comparisons["M0_MARGINAL"] = m0_res
        if not m0_res.passed_null_test:
            failed_nulls.append("M0_MARGINAL")

        # Evaluate surrogate baselines
        for null_type in NullModelType:
            s_in, s_tgt = cls.generate_surrogate_data(inputs, targets, null_type, seed=seed)
            res = m0.compare_candidate(
                candidate_log_lik=candidate_log_lik,
                candidate_complexity_bits=candidate_complexity_bits,
                candidate_residuals=candidate_residuals,
                inputs=s_in,
                targets=s_tgt,
            )
            comparisons[null_type.value] = res
            if not res.passed_null_test:
                failed_nulls.append(null_type.value)

        # Strongest competitor has lowest delta_mdl
        strongest = min(comparisons.items(), key=lambda item: item[1].delta_mdl_bits)[0]
        passed_all = (len(failed_nulls) == 0)

        return AdvancedNullReport(
            passed_all_null_tests=passed_all,
            null_comparisons=comparisons,
            failed_null_baselines=failed_nulls,
            strongest_null_competitor=strongest,
        )
