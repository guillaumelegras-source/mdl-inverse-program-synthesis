"""Tests for Phase 6: M0 Null Computational Model and Statistical Baseline Comparison."""

import random
from src.null_models import NullModelM0


def test_m0_scores_exact_protocol_vs_random_noise():
    """Verify M0 behavior:
    1. Exact protocol (zero residuals) beats M0 decisively.
    2. Random noise (high residuals) prefers M0 over complex overfitting programs.
    """
    m0 = NullModelM0()
    rng = random.Random(42)

    # 1. Exact Protocol Case (e.g. y = x0 * x1, 10 samples)
    inputs_exact = [[i, i + 1] for i in range(1, 11)]
    targets_exact = [row[0] * row[1] for row in inputs_exact]
    residuals_exact = [0.0] * 10
    cand_complexity_bits = 6.0  # simple MUL node

    result_exact = m0.compare_candidate(
        candidate_log_lik=0.0,
        candidate_complexity_bits=cand_complexity_bits,
        candidate_residuals=residuals_exact,
        inputs=inputs_exact,
        targets=targets_exact,
    )
    assert result_exact.passed_null_test is True
    assert result_exact.delta_mdl_bits > 5.0
    assert "PASS" in result_exact.interpretation

    # 2. Pure Random Noise Case (no relation)
    # Inputs and targets are completely independent random variables
    inputs_noise = [[rng.randint(1, 50), rng.randint(1, 50)] for _ in range(15)]
    targets_noise = [rng.randint(100, 500) for _ in range(15)]
    # Candidate predicts independent numbers, so residuals y - y_hat have variance comparable to y
    predictions_noise = [rng.randint(100, 500) for _ in range(15)]
    residuals_noise = [float(targets_noise[i] - predictions_noise[i]) for i in range(15)]
    cand_complex_bits = 35.0  # complex AST

    result_noise = m0.compare_candidate(
        candidate_log_lik=-60.0,
        candidate_complexity_bits=cand_complex_bits,
        candidate_residuals=residuals_noise,
        inputs=inputs_noise,
        targets=targets_noise,
    )
    assert result_noise.passed_null_test is False
    assert "NULL_PREFERRED" in result_noise.interpretation
