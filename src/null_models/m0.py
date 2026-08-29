"""M0 null model: unstructured empirical encoding, compared with Two-Part MDL."""

from __future__ import annotations
import math
from typing import Any, Optional, Sequence
from pydantic import BaseModel, ConfigDict


class NullComparisonResult(BaseModel):
    """Outcome of pitting a candidate program against the non-computational M0 baseline."""
    model_config = ConfigDict(frozen=True)

    passed_null_test: bool
    candidate_mdl_bits: float
    m0_mdl_bits: float
    delta_mdl_bits: float  # M0_mdl - candidate_mdl (> 0 means candidate compresses better)
    bayes_factor_vs_m0: float
    interpretation: str


class NullModelM0(BaseModel):
    """Statistical baseline M0: independent column encoding, no procedural coupling.

    Paper A uses a 3.0-bit distinguishability margin (working threshold BF=8, not Jeffreys 'strong').
    """
    model_config = ConfigDict(frozen=True)

    id: str = "M0_EMPIRICAL_MARGINAL"
    description: str = "Independent column marginal distributions without procedural structure"
    delta_threshold_bits: float = 3.0

    def fit_and_score(
        self,
        inputs: Sequence[Sequence[Any]],
        targets: Sequence[Any],
        quantization_eps: float = 1.0,
    ) -> tuple[float, float]:
        """Compute (log_likelihood nats, mdl_cost_bits) of targets under a marginal Gaussian."""
        valid_targets = []
        for t in targets:
            if t is None:
                continue
            try:
                valid_targets.append(float(t))
            except (TypeError, ValueError):
                pass

        n = len(valid_targets)
        if n == 0:
            return -100.0, 1000.0

        mean = sum(valid_targets) / n
        var = sum((y - mean) ** 2 for y in valid_targets) / n if n > 1 else 1.0
        std = math.sqrt(max(var, 1e-4))

        log_lik = 0.0
        for y in valid_targets:
            exponent = -0.5 * ((y - mean) / std) ** 2
            pdf = (1.0 / (math.sqrt(2 * math.pi) * std)) * math.exp(exponent)
            p_bin = max(pdf * quantization_eps, 1e-12)
            log_lik += math.log(p_bin)

        param_cost_bits = 2.0 * (0.5 * math.log2(max(n, 1)) + 4.0)
        data_cost_bits = -log_lik / math.log(2.0)
        total_mdl_bits = param_cost_bits + data_cost_bits
        return log_lik, total_mdl_bits

    def compare_candidate(
        self,
        candidate_log_lik: float,
        candidate_complexity_bits: float,
        candidate_residuals: Sequence[float],
        inputs: Sequence[Sequence[Any]],
        targets: Sequence[Any],
        quantization_eps: float = 1.0,
        candidate_mdl_bits: Optional[float] = None,
        delta_threshold_bits: Optional[float] = None,
    ) -> NullComparisonResult:
        """Compare candidate Two-Part length against M0.

        If ``candidate_mdl_bits`` is provided (Paper A path), it is used directly.
        Otherwise a legacy Gaussian-residual encoding is computed from residuals.
        """
        _, m0_mdl_bits = self.fit_and_score(inputs, targets, quantization_eps)
        threshold = (
            self.delta_threshold_bits if delta_threshold_bits is None else delta_threshold_bits
        )

        if candidate_mdl_bits is not None:
            cand_mdl_bits = candidate_mdl_bits
        else:
            n = len(candidate_residuals)
            residual_var = sum(r ** 2 for r in candidate_residuals) / n if n > 0 else 0.0
            residual_std = math.sqrt(max(residual_var, 1e-4))
            cand_data_log_lik = 0.0
            for r in candidate_residuals:
                exponent = -0.5 * (r / residual_std) ** 2
                pdf = (1.0 / (math.sqrt(2 * math.pi) * residual_std)) * math.exp(exponent)
                p_bin = max(pdf * quantization_eps, 1e-12)
                cand_data_log_lik += math.log(p_bin)
            error_param_cost = 0.5 * math.log2(max(n, 1)) + 4.0 if residual_var > 0 else 0.0
            cand_mdl_bits = (
                candidate_complexity_bits
                + error_param_cost
                - (cand_data_log_lik / math.log(2.0))
            )

        delta_mdl = m0_mdl_bits - cand_mdl_bits
        bf = math.pow(2.0, min(max(delta_mdl, -50.0), 50.0))
        passed = delta_mdl > threshold

        interp = (
            "PASS: Candidate program compresses data significantly better than non-procedural M0 baseline."
            if passed
            else "FAIL / NULL_PREFERRED: Candidate does not significantly outperform statistical M0 baseline."
        )
        return NullComparisonResult(
            passed_null_test=passed,
            candidate_mdl_bits=round(cand_mdl_bits, 2),
            m0_mdl_bits=round(m0_mdl_bits, 2),
            delta_mdl_bits=round(delta_mdl, 2),
            bayes_factor_vs_m0=round(bf, 4),
            interpretation=interp,
        )
