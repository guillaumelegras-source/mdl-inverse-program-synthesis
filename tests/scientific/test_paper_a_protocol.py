"""Paper A protocol smoke tests: taxonomy, DSL_0, MDL gate, conservative rejection."""

from fractions import Fraction

from src.dsl import DSL
from src.experiments.paper_a_study import evaluate_instance, wilson_interval
from src.synthetic.generator_v2 import (
    RECOVERABLE_FAMILIES,
    GeneratorV2Suite,
)


def test_dsl0_matches_paper_synthesizer_section():
    dsl = DSL.minimal_arithmetic(input_dim=2)
    names = {p.name for p in dsl.primitives}
    assert names == {"ADD", "SUB", "MUL", "DIV", "COPY"}
    assert "SQUARE" not in names
    assert "COMPARE" not in names


def test_f11_scaling_recovered_on_clean_data():
    prob = GeneratorV2Suite.generate_family_problem(
        "F11_GEOMETRIC_SCALING", seed=7, noise_rate=0.0
    )
    assert prob.is_ground_truth_identifiable is True
    out = evaluate_instance(prob, max_depth=2)
    assert out.mdl_accept == 1
    assert out.y_true == 1
    assert "MUL" in out.best_program or "ADD" in out.best_program


def test_f20_noise_rejected():
    prob = GeneratorV2Suite.generate_family_problem(
        "F20_PURE_EMPIRICAL_NOISE", seed=11, noise_rate=0.0
    )
    assert prob.is_ground_truth_identifiable is False
    out = evaluate_instance(prob, max_depth=2)
    assert out.mdl_accept == 0
    assert out.exact_accept == 0


def test_f03_teacher_forced_fibonacci_is_addition():
    prob = GeneratorV2Suite.generate_family_problem(
        "F03_LINEAR_RECURRENCE_FIBO", seed=3, noise_rate=0.0
    )
    assert all(a + b == y for (a, b), y in zip(prob.train_inputs, prob.train_targets))
    out = evaluate_instance(prob, max_depth=2)
    assert out.mdl_accept == 1
    assert "ADD" in out.best_program


def test_f02_has_four_inputs_as_in_paper():
    prob = GeneratorV2Suite.generate_family_problem(
        "F02_RATIONAL_CROSS_RATIO", seed=2, noise_rate=0.0
    )
    assert len(prob.train_inputs[0]) == 4
    a, b, c, d = prob.train_inputs[0]
    assert prob.train_targets[0] == (a - b) / (c - d)


def test_recoverable_cohort_is_the_positive_class():
    for fam in RECOVERABLE_FAMILIES:
        prob = GeneratorV2Suite.generate_family_problem(fam, seed=100, noise_rate=0.0)
        assert prob.is_ground_truth_identifiable is True
        assert prob.cohort == "recoverable"


def test_option_c_f16_and_f19_are_recoverable():
    assert "F16_PIECEWISE_STEP_FUNCTION" in RECOVERABLE_FAMILIES
    assert "F19_STRUCTURED_SPURIOUS_NOISE" in RECOVERABLE_FAMILIES
    f16 = GeneratorV2Suite.generate_family_problem(
        "F16_PIECEWISE_STEP_FUNCTION", seed=16, noise_rate=0.0
    )
    f19 = GeneratorV2Suite.generate_family_problem(
        "F19_STRUCTURED_SPURIOUS_NOISE", seed=19, noise_rate=0.0
    )
    assert f16.cohort == "recoverable" and f16.is_ground_truth_identifiable
    assert f19.cohort == "recoverable" and f19.is_ground_truth_identifiable
    assert all(y in (a + b, (a + b) * 60) for (a, b), y in zip(f19.train_inputs, f19.train_targets))


def test_wilson_interval_matches_55_of_56():
    lo, hi = wilson_interval(55, 56)
    assert lo < 0.9821 < hi
    assert hi > 0.95


def test_stratified_500_counts():
    cohort = GeneratorV2Suite.generate_stratified_cohort(500, noise_rate=0.0)
    assert len(cohort) == 500
    assert sum(p.cohort == "recoverable" for p in cohort) == 200
    assert sum(p.cohort == "ambiguous" for p in cohort) == 150
    assert sum(p.cohort == "trap" for p in cohort) == 100
    assert sum(p.cohort == "noise" for p in cohort) == 50
