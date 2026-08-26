"""DSL Expressivity and Random Data Overfitting Stress Testing."""

from __future__ import annotations
import random
from fractions import Fraction
from typing import Any, Sequence
from pydantic import BaseModel, ConfigDict
from src.dsl.models import ASTNode
from src.dsl.dsl import DSL


class ExpressivityReport(BaseModel):
    """Results of expressivity and noise resistance testing on a DSL."""
    model_config = ConfigDict(frozen=True)

    dsl_id: str
    max_depth_tested: int
    search_space_size: int
    random_noise_exact_fits: int
    structured_data_exact_fits: int
    is_safe_against_noise_overfitting: bool
    diagnostic: str


def run_random_noise_stress_test(
    dsl: DSL,
    num_samples: int = 15,
    max_depth: int = 3,
    seed: int = 42,
) -> ExpressivityReport:
    """Test whether a DSL trivially overfits random data without underlying procedural structure.
    
    Critical Epistemic Test:
    On random inputs/outputs, the minimal DSL must NOT find short programs that fit all samples.
    If it easily finds such programs, the DSL is too powerful or degenerate.
    """
    rng = random.Random(seed)
    
    # Generate random input-output pairs
    random_dataset: list[tuple[tuple[Fraction, ...], Fraction]] = []
    for _ in range(num_samples):
        in_vals = tuple(Fraction(rng.randint(2, 20), 1) for _ in range(dsl.input_dim))
        target_val = Fraction(rng.randint(10, 500), 1)
        random_dataset.append((in_vals, target_val))

    # Generate structured dataset (known protocol: x0^2 - x1^2)
    structured_dataset: list[tuple[tuple[Fraction, ...], Fraction]] = []
    for _ in range(num_samples):
        x0 = Fraction(rng.randint(5, 20), 1)
        x1 = Fraction(rng.randint(1, int(x0) - 1), 1)
        target = (x0 * x0) - (x1 * x1)
        structured_dataset.append(((x0, x1), target))

    # Enumerate programs
    programs = dsl.enumerate_programs(max_depth=max_depth)
    
    # Check exact fits on random dataset
    noise_fits = 0
    for p in programs:
        fits_all = True
        for in_vals, target in random_dataset:
            res = p.evaluate(in_vals)
            if res is None or res != target:
                fits_all = False
                break
        if fits_all:
            noise_fits += 1

    # Check exact fits on structured dataset
    structured_fits = 0
    for p in programs:
        fits_all = True
        for in_vals, target in structured_dataset:
            res = p.evaluate(in_vals)
            if res is None or res != target:
                fits_all = False
                break
        if fits_all:
            structured_fits += 1

    is_safe = (noise_fits == 0) and (structured_fits >= 1 if max_depth >= 3 else True)
    diagnostic = (
        "PASS: DSL exhibits zero trivial fits on random noise while capturing structured protocol."
        if is_safe
        else f"FAIL: DSL overfits random noise (noise_fits={noise_fits}, structured_fits={structured_fits})"
    )

    return ExpressivityReport(
        dsl_id=dsl.id,
        max_depth_tested=max_depth,
        search_space_size=len(programs),
        random_noise_exact_fits=noise_fits,
        structured_data_exact_fits=structured_fits,
        is_safe_against_noise_overfitting=is_safe,
        diagnostic=diagnostic,
    )
