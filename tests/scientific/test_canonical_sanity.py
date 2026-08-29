#!/usr/bin/env python3
"""Canonical sanity check: d=2 recovers 2x and xy; 3x+1 needs d=3."""

from fractions import Fraction

from src.experiments.paper_a_study import evaluate_instance
from src.synthetic.generator_v2 import ProblemInstance


def _uni(name: str, fn) -> ProblemInstance:
    xs = [Fraction(x) for x in (0, 2, 3, 4, 5, 6)]
    ys = [fn(x) for x in xs]
    rows = tuple((x,) for x in xs)
    return ProblemInstance(
        problem_id=name,
        family_id=name,
        category="canonical_sanity",
        train_inputs=rows,
        train_targets=tuple(ys),
        test_inputs=rows[:2],
        test_targets=tuple(ys[:2]),
        is_ground_truth_procedural=True,
        is_ground_truth_identifiable=True,
        cohort="sanity",
        true_equation=name,
    )


def _bi(name: str, fn) -> ProblemInstance:
    pairs = ((2, 3), (3, 5), (4, 2), (5, 7), (6, 3), (7, 4))
    rows = tuple((Fraction(a), Fraction(b)) for a, b in pairs)
    ys = tuple(fn(a, b) for a, b in rows)
    return ProblemInstance(
        problem_id=name,
        family_id=name,
        category="canonical_sanity",
        train_inputs=rows,
        train_targets=ys,
        test_inputs=rows[:2],
        test_targets=ys[:2],
        is_ground_truth_procedural=True,
        is_ground_truth_identifiable=True,
        cohort="sanity",
        true_equation=name,
    )


def test_y_2x_accepted_at_protocol_depth():
    out = evaluate_instance(_uni("y=2x", lambda x: 2 * x), max_depth=2)
    assert out.mdl_accept == 1
    assert "ADD" in out.best_program
    assert out.exact_accept == 1


def test_xy_accepted_at_protocol_depth():
    out = evaluate_instance(_bi("y=xy", lambda x, y: x * y), max_depth=2)
    assert out.mdl_accept == 1
    assert "MUL" in out.best_program


def test_3x_plus_1_rejected_at_protocol_depth():
    out = evaluate_instance(_uni("y=3x+1", lambda x: 3 * x + 1), max_depth=2)
    assert out.mdl_accept == 0
    assert out.exact_accept == 0
