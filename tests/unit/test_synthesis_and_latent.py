"""Tests for Phase 8, 9, 10, 11: Program Synthesis, Latent Traces, Error Model & Equivalence."""

from fractions import Fraction
import pytest
from src.dsl import DSL
from src.synthetic import SyntheticBenchmarkSuite
from src.synthesis import EnumerativeSynthesizer
from src.error_model import IndependentErrorModel, ErrorType
from src.equivalence import ProgramCanonicalizer, EquivalenceClass


def test_synthesis_exact_recovery_on_s1():
    """Verify that bottom-up enumerative synthesis recovers ground truth on S1."""
    s1_bench = SyntheticBenchmarkSuite.generate_s1_exact(seed=42, num_rows=8)
    
    # Extract inputs (col 1, 2) and targets (col 3)
    inputs = []
    targets = []
    for r in range(1, s1_bench.artifact.max_line() + 1):
        c1 = s1_bench.artifact.get_cell(r, 1).most_probable_reading().numerical_value
        c2 = s1_bench.artifact.get_cell(r, 2).most_probable_reading().numerical_value
        c3 = s1_bench.artifact.get_cell(r, 3).most_probable_reading().numerical_value
        inputs.append([c1, c2])
        targets.append(c3)

    dsl = DSL.extended_babylonian(input_dim=2)
    synthesizer = EnumerativeSynthesizer()
    result = synthesizer.synthesize(dsl=dsl, inputs=inputs, targets=targets, max_depth=3)

    assert result.total_programs_evaluated > 0
    assert result.best_candidate is not None
    assert result.best_candidate.is_exact_fit is True
    assert result.null_comparison.passed_null_test is True

    # Check that ground truth or equivalent algebraic form is discovered
    best_ast_str = result.best_candidate.program.canonical_str()
    # Expected: SUB(SQUARE(x0), SQUARE(x1)) or SUB(MUL(x0, x0), MUL(x1, x1)) or MUL(ADD(x0, x1), SUB(x0, x1))
    assert any(token in best_ast_str for token in ["SQUARE", "SUB", "MUL"])


def test_latent_state_tracking():
    """Verify Phase 9 requirement: Extraction of intermediate latent states Z."""
    s1_bench = SyntheticBenchmarkSuite.generate_s1_exact(seed=42, num_rows=5)
    inputs = [[Fraction(5, 1), Fraction(3, 1)]]
    targets = [Fraction(16, 1)]

    dsl = DSL.extended_babylonian(input_dim=2)
    synthesizer = EnumerativeSynthesizer()
    result = synthesizer.synthesize(dsl=dsl, inputs=inputs, targets=targets, max_depth=3)

    best_cand = result.best_candidate
    assert best_cand is not None
    assert len(best_cand.latent_traces) == 1
    trace = best_cand.latent_traces[0]
    
    # Latent trace must contain recorded intermediate calculation steps
    assert len(trace.latent_steps) >= 1
    for step in trace.latent_steps:
        assert step.step_index >= 1
        assert step.operation_name is not None
        assert step.output_value is not None


def test_preservation_of_multiple_competing_models():
    """Verify that competing equivalent programs are preserved and grouped into equivalence classes."""
    # Dataset where both MUL(x0, 2) and ADD(x0, x0) fit exactly
    inputs = [[Fraction(3, 1)], [Fraction(5, 1)], [Fraction(10, 1)]]
    targets = [Fraction(6, 1), Fraction(10, 1), Fraction(20, 1)]

    dsl = DSL.minimal_arithmetic(input_dim=1)
    synthesizer = EnumerativeSynthesizer()
    result = synthesizer.synthesize(dsl=dsl, inputs=inputs, targets=targets, max_depth=2)

    # Both ADD(x0, x0) and MUL(x0, 2) should be present in candidate pool
    cand_strs = [c.canonical_program_str for c in result.candidate_models if c.is_exact_fit]
    assert len(cand_strs) >= 2
    assert len(result.equivalence_classes) >= 1


def test_independent_error_model_diagnoses_sexagesimal_shift():
    """Verify Phase 10: Independent error model flags carry/shift errors."""
    err_model = IndependentErrorModel()
    
    # Predicted 120, Observed 180 (carry error of +60)
    log_p, err = err_model.evaluate_residual(predicted=Fraction(120, 1), observed=Fraction(180, 1), line=1, column=1)
    assert err is not None
    assert err.error_type == ErrorType.POSITIONAL_SHIFT
    assert "carry" in err.description

    # Predicted 5, Observed 300 (sexagesimal factor shift 5 * 60 = 300)
    log_p2, err2 = err_model.evaluate_residual(predicted=Fraction(5, 1), observed=Fraction(300, 1), line=2, column=1)
    assert err2 is not None
    assert err2.error_type == ErrorType.POSITIONAL_SHIFT


def test_program_canonicalization_commutativity():
    """Verify canonicalization reorders commutative operators deterministically."""
    dsl = DSL.minimal_arithmetic(input_dim=2)
    # p1: ADD(x1, x0), p2: ADD(x0, x1)
    p1 = dsl.enumerate_programs(max_depth=2)
    
    x0 = dsl.enumerate_programs(max_depth=1)[0]
    x1 = dsl.enumerate_programs(max_depth=1)[1]
    
    from src.dsl import OpNode, PRIMITIVE_ADD
    add_1_0 = OpNode(primitive=PRIMITIVE_ADD, args=(x1, x0))
    add_0_1 = OpNode(primitive=PRIMITIVE_ADD, args=(x0, x1))

    c1 = ProgramCanonicalizer.canonicalize(add_1_0)
    c2 = ProgramCanonicalizer.canonicalize(add_0_1)
    assert c1.canonical_str() == c2.canonical_str()
    assert ProgramCanonicalizer.are_syntactically_equivalent(add_1_0, add_0_1) is True
