#!/usr/bin/env python3
"""Canonical sanity check (not the frozen N=5000 benchmark).

Eight public elementary maps, same frozen DSL_0 / M0 gate.
Does not touch results/paper_a/. Does not compare to PySR.
"""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.dsl.dsl import DSL
from src.experiments.paper_a_study import evaluate_instance
from src.synthetic.generator_v2 import ProblemInstance

# Univariate support: skip x=1 so (x+1)/(x-1) is defined.
XS1 = (0, 2, 3, 4, 5, 6)
# Bivariate support: both columns vary.
XY = ((2, 3), (3, 5), (4, 2), (5, 7), (6, 3), (7, 4))


def F(n: int) -> Fraction:
    return Fraction(n, 1)


def make_univariate(name: str, equation: str, fn) -> ProblemInstance:
    xs = [F(x) for x in XS1]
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
        true_equation=equation,
    )


def make_bivariate(name: str, equation: str, fn) -> ProblemInstance:
    rows = tuple((F(a), F(b)) for a, b in XY)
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
        true_equation=equation,
    )


# Eight public maps. Family labels are methodological, not generator IDs.
SPECS = [
    ("Linear", "y=2x", "y=2x", 1, lambda x: 2 * x),
    ("Affine", "y=3x+1", "y=3x+1", 1, lambda x: 3 * x + 1),
    ("Affine", "y=x+2", "y=x+2", 1, lambda x: x + 2),
    ("Quadratic", "y=x^2+2x", "y=x^2+2x", 1, lambda x: x * x + 2 * x),
    ("Product", "y=xy", "y=xy", 2, lambda x, y: x * y),
    ("Fraction", "y=(x+1)/(x-1)", "y=(x+1)/(x-1)", 1, lambda x: (x + 1) / (x - 1)),
    ("Copy", "y=x", "y=x", 1, lambda x: x),
    ("Difference", "y=x-y", "y=x-y", 2, lambda x, y: x - y),
]


def _cost_of(program_str: str, input_dim: int, max_depth: int) -> float | None:
    dsl = DSL.minimal_arithmetic(input_dim=input_dim)
    for p in dsl.enumerate_programs(max_depth=max_depth):
        if p.canonical_str() == program_str:
            return round(p.complexity_bits(), 3)
    return None


def score_spec(family: str, name: str, equation: str, arity: int, fn) -> dict:
    prob = make_univariate(name, equation, fn) if arity == 1 else make_bivariate(name, equation, fn)
    dim = len(prob.train_inputs[0])
    chosen = None
    d2 = d3 = None
    for d in (2, 3):
        out = evaluate_instance(prob, max_depth=d)
        rec = {
            "accept": bool(out.mdl_accept),
            "exact_fit": bool(out.exact_accept),
            "best_program": out.best_program,
            "delta_mdl_bits": round(out.delta_mdl_bits, 3),
            "L_P": _cost_of(out.best_program, dim, d),
        }
        if d == 2:
            d2 = rec
        else:
            d3 = rec
        if chosen is None and out.mdl_accept:
            chosen = {"depth": d, **rec}

    recovered = chosen is not None
    return {
        "family": family,
        "equation": equation,
        "arity": arity,
        "recovered": recovered,
        "depth": None if chosen is None else chosen["depth"],
        "cost_bits": None if chosen is None else chosen["L_P"],
        "program": None if chosen is None else chosen["best_program"],
        "d2": d2,
        "d3": d3,
    }


def main() -> None:
    rows = [score_spec(*spec) for spec in SPECS]
    payload = {
        "description": (
            "External coherence check on eight public elementary maps. "
            "Same frozen DSL_0, costs, epsilon=0.05 scorer, Delta=3 bits. "
            "Not part of the N=5000 benchmark. No PySR comparison."
        ),
        "n_train": 6,
        "x_univariate": list(XS1),
        "xy_bivariate": [list(p) for p in XY],
        "maps": rows,
    }
    out_dir = ROOT / "results" / "canonical_sanity"
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / "sanity_metrics.json"
    path.write_text(json.dumps(payload, indent=2) + "\n")
    for r in rows:
        print(
            f"{r['family']:12} {r['equation']:22} recovered={r['recovered']} "
            f"d={r['depth']} L={r['cost_bits']}  {r['program']}"
        )
    print(f"wrote {path}")


if __name__ == "__main__":
    main()
