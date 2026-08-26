"""Tests for Phase 17 to 30: Adversarial Suite, Null 1-6, Prediction/Falsification, and Experiment Runner."""

from fractions import Fraction
import pytest
from src.dsl import DSL
from src.validation import AdversarialTestSuite, ActiveInformationGainEngine
from src.null_models import AdvancedNullModelSuite
from src.prediction import PredictionEngine, FalsificationStatus
from src.experiments import ExperimentRunner
from src.inference import BayesianInferenceEngine, PriorRegistry
from src.synthesis import EnumerativeSynthesizer


def test_adversarial_test_suite_all_pass():
    """Verify Phase 17: Adversarial tests A through F succeed cleanly."""
    results = AdversarialTestSuite.run_all_adversarial_tests()
    
    assert len(results) == 6
    for test_key, res in results.items():
        assert res.passed_cleanly is True, f"Adversarial {test_key} failed: {res.diagnostic}"


def test_advanced_null_models_null1_to_null6():
    """Verify Phase 19: Null models Null-1 through Null-6 evaluation."""
    pairs = [(5, 3), (10, 6), (13, 12), (17, 8), (25, 7), (15, 9)]
    inputs = [[Fraction(x0, 1), Fraction(x1, 1)] for x0, x1 in pairs]
    targets = [Fraction(x0**2 - x1**2, 1) for x0, x1 in pairs]

    residuals_exact = [0.0] * len(targets)
    cand_complexity = 8.0

    report = AdvancedNullModelSuite.evaluate_against_all_nulls(
        candidate_log_lik=0.0,
        candidate_complexity_bits=cand_complexity,
        candidate_residuals=residuals_exact,
        inputs=inputs,
        targets=targets,
    )

    assert report.passed_all_null_tests is True
    assert len(report.null_comparisons) == 7  # M0 + Null-1..6
    assert len(report.failed_null_baselines) == 0


def test_prediction_engine_freezing_and_falsification():
    """Verify Phase 27 & 28: Pre-registered frozen prediction and falsification."""
    dsl = DSL.minimal_arithmetic(input_dim=1)
    mul_p = dsl.enumerate_programs(max_depth=2)[-1]  # Some program

    # 1. Freeze prediction on unobserved test point
    test_inp = [Fraction(7, 1)]
    frozen = PredictionEngine.freeze_prediction(
        model_ast=mul_p,
        test_inputs=test_inp,
        train_data_signature="DS_TEST_SIG",
    )
    assert frozen.prediction_id.startswith("PRED_")
    assert frozen.cryptographic_hash is not None

    # 2. Falsification check against matching observation
    predicted_val = mul_p.evaluate(test_inp)
    res_confirmed = PredictionEngine.falsify_prediction(frozen, observed_test_value=predicted_val)
    assert res_confirmed.status == FalsificationStatus.CONFIRMED

    # 3. Falsification check against conflicting observation
    res_falsified = PredictionEngine.falsify_prediction(frozen, observed_test_value=Fraction(999, 1))
    assert res_falsified.status == FalsificationStatus.FALSIFIED


def test_active_information_gain():
    """Verify Phase 23: Mutual information gain recommendation on candidate inputs."""
    # 2 candidates that agree on (2, 2) -> 4, but diverge on (3, 2)
    dsl = DSL.minimal_arithmetic(input_dim=2)
    synthesizer = EnumerativeSynthesizer()
    synth_res = synthesizer.synthesize(
        dsl=dsl,
        inputs=[[Fraction(2, 1), Fraction(2, 1)]],
        targets=[Fraction(4, 1)],
        max_depth=2,
    )

    bayes_report = BayesianInferenceEngine.infer(synth_res.candidate_models)
    
    candidate_queries = [
        [Fraction(2, 1), Fraction(2, 1)],
        [Fraction(3, 1), Fraction(2, 1)],
        [Fraction(5, 1), Fraction(1, 1)],
    ]

    ig_report = ActiveInformationGainEngine.compute_optimal_queries(
        candidates=bayes_report.posteriors,
        candidate_input_grid=candidate_queries,
    )

    assert ig_report.top_recommended_query is not None
    assert ig_report.top_recommended_query.expected_information_gain_bits >= 0.0


def test_end_to_end_experiment_runner_and_audit_report():
    """Verify Phase 30: End-to-end experiment execution and Epistemic Audit Report generation."""
    pairs_train = [(5, 3), (10, 6), (13, 12), (17, 8), (25, 7), (15, 9)]
    inputs_train = [[Fraction(x0, 1), Fraction(x1, 1)] for x0, x1 in pairs_train]
    targets_train = [Fraction(x0**2 - x1**2, 1) for x0, x1 in pairs_train]

    pairs_test = [(20, 12), (30, 18)]
    inputs_test = [[Fraction(x0, 1), Fraction(x1, 1)] for x0, x1 in pairs_test]
    targets_test = [Fraction(x0**2 - x1**2, 1) for x0, x1 in pairs_test]

    dsl = DSL.extended_babylonian(input_dim=2)
    
    manifest, audit = ExperimentRunner.run_experiment(
        experiment_id="E01_CONTROLLED_PYTHAGOREAN_SIDE",
        inputs_train=inputs_train,
        targets_train=targets_train,
        inputs_test=inputs_test,
        targets_test=targets_test,
        dsl=dsl,
        max_depth=3,
    )

    assert manifest.experiment_id == "E01_CONTROLLED_PYTHAGOREAN_SIDE"
    assert manifest.results is not None
    assert manifest.results.discovery_status.value in ["ROBUST_STRUCTURAL_RECOVERY", "PARTIAL_STRUCTURAL_DISCOVERY"]
    
    md_text = audit.to_markdown()
    assert "WHAT WAS OBSERVED" in md_text
    assert "WHAT WAS ASSUMED" in md_text
    assert "WHAT WAS IDENTIFIABLE" in md_text
    assert "CRITERIA CHECKLIST" in md_text
