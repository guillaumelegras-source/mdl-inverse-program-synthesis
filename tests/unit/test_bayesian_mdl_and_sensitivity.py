"""Tests for Phase 12 to 16: Bayesian Engine, MDL Engine, Prior & DSL Sensitivity."""

from fractions import Fraction
import pytest
from src.dsl import DSL
from src.synthesis import EnumerativeSynthesizer
from src.inference import (
    BayesianInferenceEngine,
    PriorRegistry,
)
from src.mdl import MDLEngine
from src.validation import (
    PriorSensitivityAnalyzer,
    DSLSensitivityAnalyzer,
)


def _generate_test_dataset(n: int = 6):
    pairs = [(5, 3), (10, 6), (13, 12), (17, 8), (25, 7), (15, 9)]
    inputs = [[Fraction(x0, 1), Fraction(x1, 1)] for x0, x1 in pairs[:n]]
    targets = [Fraction(x0**2 - x1**2, 1) for x0, x1 in pairs[:n]]
    return inputs, targets


def test_bayesian_inference_normalized_posteriors():
    """Verify Phase 12: Bayesian engine computes normalized posterior summing to 1.0."""
    inputs, targets = _generate_test_dataset(6)

    dsl = DSL.extended_babylonian(input_dim=2)
    synthesizer = EnumerativeSynthesizer()
    synth_res = synthesizer.synthesize(dsl=dsl, inputs=inputs, targets=targets, max_depth=3)

    assert len(synth_res.candidate_models) > 0
    bayes_report = BayesianInferenceEngine.infer(
        candidates=synth_res.candidate_models,
        prior=PriorRegistry.PRIOR_001_NEUTRAL,
    )

    # Posteriors must sum to 1.0
    total_post = sum(p.normalized_posterior for p in bayes_report.posteriors)
    assert abs(total_post - 1.0) < 1e-4
    assert bayes_report.top_model_posterior > 0.0
    assert bayes_report.marginal_log_likelihood != 0.0


def test_mdl_engine_independent_ranking():
    """Verify Phase 13: MDL two-part coding runs independently and ranks models."""
    inputs, targets = _generate_test_dataset(6)

    dsl = DSL.extended_babylonian(input_dim=2)
    synthesizer = EnumerativeSynthesizer()
    synth_res = synthesizer.synthesize(dsl=dsl, inputs=inputs, targets=targets, max_depth=3)

    mdl_report = MDLEngine.evaluate(synth_res.candidate_models)
    assert len(mdl_report.ranked_models) > 0
    assert mdl_report.ranked_models[0].rank == 1
    assert mdl_report.top_model_mdl_bits > 0.0

    # Compare with Bayesian report
    bayes_report = BayesianInferenceEngine.infer(synth_res.candidate_models)
    comp_report = MDLEngine.compare_rankings(bayes_report, mdl_report)
    assert -1.0 <= comp_report.rank_correlation_spearman <= 1.0


def test_prior_sensitivity_analysis():
    """Verify Phase 14: Prior sensitivity analyzer runs across standard prior families."""
    inputs, targets = _generate_test_dataset(6)

    dsl = DSL.extended_babylonian(input_dim=2)
    synthesizer = EnumerativeSynthesizer()
    synth_res = synthesizer.synthesize(dsl=dsl, inputs=inputs, targets=targets, max_depth=3)

    prior_report = PriorSensitivityAnalyzer.analyze(synth_res.candidate_models)
    assert len(prior_report.top_models_per_prior) == len(PriorRegistry.ALL_STANDARD_PRIORS)
    assert prior_report.sensitivity_level in ["LOW", "MODERATE", "HIGH"]
    assert prior_report.status in ["ROBUST", "PRIOR_SENSITIVE"]


def test_dsl_sensitivity_and_historical_delta():
    """Verify Phase 15 & 16: Invariant extraction and historical delta Delta_i across DSL tiers."""
    inputs, targets = _generate_test_dataset(6)

    dsl_report = DSLSensitivityAnalyzer.analyze_dsl_tiers(
        inputs=inputs,
        targets=targets,
        max_depth=3,
    )

    assert len(dsl_report.dsl_deltas) >= 1
    assert dsl_report.sensitivity_level in ["LOW", "MODERATE", "HIGH"]
    assert len(dsl_report.invariant_properties) > 0 or len(dsl_report.dsl_dependent_properties) > 0
