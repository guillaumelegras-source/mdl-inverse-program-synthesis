"""Tests for Phase 4 & 5: Minimal DSL semantics, enumeration, and expressivity stress testing."""

from fractions import Fraction
import pytest
from src.dsl import (
    DSL,
    ASTNode,
    ConstNode,
    InputNode,
    OpNode,
    PRIMITIVE_ADD,
    PRIMITIVE_SUB,
    PRIMITIVE_MUL,
    PRIMITIVE_RECIPROCAL,
    PRIMITIVE_SQUARE,
    PRIMITIVE_DIV,
    run_random_noise_stress_test,
)


def test_primitive_evaluation_and_domain_safety():
    """Verify arithmetic primitives on exact rationals and safe handling of zero division."""
    half = Fraction(1, 2)
    third = Fraction(1, 3)

    # ADD
    assert PRIMITIVE_ADD(half, third) == Fraction(5, 6)

    # SUB
    assert PRIMITIVE_SUB(half, third) == Fraction(1, 6)

    # MUL
    assert PRIMITIVE_MUL(half, third) == Fraction(1, 6)

    # RECIPROCAL
    assert PRIMITIVE_RECIPROCAL(half) == Fraction(2, 1)
    assert PRIMITIVE_RECIPROCAL(Fraction(0, 1)) is None  # Safe None on div-by-zero

    # DIV
    assert PRIMITIVE_DIV(half, third) == Fraction(3, 2)
    assert PRIMITIVE_DIV(half, Fraction(0, 1)) is None  # Safe None on div-by-zero

    # SQUARE
    assert PRIMITIVE_SQUARE(third) == Fraction(1, 9)


def test_ast_evaluation_and_mdl_complexity():
    """Verify composite AST evaluation and complexity bit scoring."""
    # Construct AST for: MUL(ADD(x0, x1), SUB(x0, x1))
    x0 = InputNode(index=0)
    x1 = InputNode(index=1)
    add_node = OpNode(primitive=PRIMITIVE_ADD, args=(x0, x1))
    sub_node = OpNode(primitive=PRIMITIVE_SUB, args=(x0, x1))
    mul_node = OpNode(primitive=PRIMITIVE_MUL, args=(add_node, sub_node))

    # Evaluate on (5, 3) -> (5+3)*(5-3) = 8 * 2 = 16
    inputs = (Fraction(5, 1), Fraction(3, 1))
    res = mul_node.evaluate(inputs)
    assert res == Fraction(16, 1)

    # Check complexity cost
    # mul (2.0) + add (1.5) + sub (1.5) + 4 * input (4.0) = 9.0 bits
    assert mul_node.complexity_bits() == 9.0
    assert mul_node.depth() == 3
    assert mul_node.node_count() == 7
    assert mul_node.canonical_str() == "MUL(ADD(x0, x1), SUB(x0, x1))"


def test_dsl_program_enumeration_depth():
    """Verify exhaustive enumeration of distinct programs up to depth 3."""
    dsl = DSL.minimal_arithmetic(input_dim=2)
    programs = dsl.enumerate_programs(max_depth=2)

    assert len(programs) > 0
    # Depth 1: 2 inputs (x0, x1) + 2 constants (1, 2) = 4
    depth_1_count = sum(1 for p in programs if p.depth() == 1)
    assert depth_1_count == 4

    # All enumerated programs must have unique canonical string representations
    canonical_set = {p.canonical_str() for p in programs}
    assert len(canonical_set) == len(programs)


def test_critical_noise_expressivity_stress_test():
    """Critical Epistemic Test (Phase 5):
    DSL must NOT fit random noise trivially, while capturing true structured relations.
    """
    dsl = DSL.extended_babylonian(input_dim=2)
    report = run_random_noise_stress_test(dsl, num_samples=15, max_depth=3, seed=42)

    assert report.is_safe_against_noise_overfitting is True
    assert report.random_noise_exact_fits == 0
    assert report.structured_data_exact_fits >= 1
    assert "PASS" in report.diagnostic
