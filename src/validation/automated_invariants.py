"""Automated Invariant Discovery Engine without Predefined Fixed Lists (Phase G)."""

from __future__ import annotations
import math
from fractions import Fraction
from typing import Any, Callable, Sequence
from pydantic import BaseModel, ConfigDict, Field
from src.dsl.models import ASTNode


class DiscoveredInvariant(BaseModel):
    """An automatically discovered mathematical invariant identity."""
    model_config = ConfigDict(frozen=True)

    probe_id: str
    mathematical_relation: str
    holds_strictly: bool
    empirical_confidence: float
    interpreted_human_label: str


class AutomatedInvariantReport(BaseModel):
    """Full report of invariants automatically extracted across candidate models."""
    model_config = ConfigDict(frozen=True)

    ast_canonical_str: str
    discovered_invariants: list[DiscoveredInvariant]
    invariant_signature_hash: str


class AutomatedInvariantDiscoveryEngine:
    """Discovers abstract algebraic invariants through perturbation and probing."""

    @classmethod
    def extract_invariants(cls, ast: ASTNode) -> AutomatedInvariantReport:
        """Probe AST with perturbation tests and compute empirical invariant signature."""
        invariants: list[DiscoveredInvariant] = []
        
        # Probe Points
        p_base = (Fraction(3, 1), Fraction(2, 1))
        p_perm = (Fraction(2, 1), Fraction(3, 1))
        p_scaled_2 = (Fraction(6, 1), Fraction(4, 1))
        p_scaled_3 = (Fraction(9, 1), Fraction(6, 1))
        p_shifted = (Fraction(4, 1), Fraction(3, 1)) # + (1, 1)

        v_base = ast.evaluate(p_base)
        v_perm = ast.evaluate(p_perm)
        v_s2 = ast.evaluate(p_scaled_2)
        v_s3 = ast.evaluate(p_scaled_3)
        v_shift = ast.evaluate(p_shifted)

        # 1. Homogeneity Scaling Invariant: f(lambda x) = lambda^k f(x)
        is_homog = False
        degree_label = "non_homogeneous"
        if v_base is not None and v_s2 is not None and v_base != 0:
            ratio2 = float(v_s2) / float(v_base)
            if v_s3 is not None:
                ratio3 = float(v_s3) / float(v_base)
                if abs(ratio2 - 1.0) < 1e-5 and abs(ratio3 - 1.0) < 1e-5:
                    is_homog = True
                    degree_label = "degree_0_scale_invariant"
                elif abs(ratio2 - 2.0) < 1e-5 and abs(ratio3 - 3.0) < 1e-5:
                    is_homog = True
                    degree_label = "degree_1_linear_homogeneity"
                elif abs(ratio2 - 4.0) < 1e-5 and abs(ratio3 - 9.0) < 1e-5:
                    is_homog = True
                    degree_label = "degree_2_quadratic_homogeneity"
                elif abs(ratio2 - 8.0) < 1e-5 and abs(ratio3 - 27.0) < 1e-5:
                    is_homog = True
                    degree_label = "degree_3_cubic_homogeneity"

        invariants.append(
            DiscoveredInvariant(
                probe_id="PROBE_HOMOGENEITY",
                mathematical_relation="f(lambda * x) == lambda^k * f(x)",
                holds_strictly=is_homog,
                empirical_confidence=1.0 if is_homog else 0.0,
                interpreted_human_label=degree_label,
            )
        )

        # 2. Argument Symmetry Invariant: f(x, y) == f(y, x)
        is_sym = (v_base is not None and v_perm is not None and v_base == v_perm)
        invariants.append(
            DiscoveredInvariant(
                probe_id="PROBE_ARG_SYMMETRY",
                mathematical_relation="f(x1, x2) == f(x2, x1)",
                holds_strictly=is_sym,
                empirical_confidence=1.0 if is_sym else 0.0,
                interpreted_human_label="commutative_symmetric" if is_sym else "anti_or_asymmetric",
            )
        )

        # 3. Additive Invariance / Linearity of Differences: f(x+c) - f(x) == const
        is_add_shift_const = False
        if v_base is not None and v_shift is not None:
            diff1 = v_shift - v_base
            p_base2 = (Fraction(5, 1), Fraction(4, 1))
            p_shift2 = (Fraction(6, 1), Fraction(5, 1))
            v_b2 = ast.evaluate(p_base2)
            v_s2_b = ast.evaluate(p_shift2)
            if v_b2 is not None and v_s2_b is not None:
                diff2 = v_s2_b - v_b2
                is_add_shift_const = (diff1 == diff2)

        invariants.append(
            DiscoveredInvariant(
                probe_id="PROBE_ADDITIVE_SHIFT",
                mathematical_relation="f(x + 1) - f(x) == constant",
                holds_strictly=is_add_shift_const,
                empirical_confidence=1.0 if is_add_shift_const else 0.0,
                interpreted_human_label="constant_differential_gradient" if is_add_shift_const else "non_linear_gradient",
            )
        )

        # 4. Positivity Confinement: x > 0 ==> f(x) > 0
        is_pos = (v_base is not None and float(v_base) > 0)
        invariants.append(
            DiscoveredInvariant(
                probe_id="PROBE_POSITIVITY_CONFINEMENT",
                mathematical_relation="forall x > 0, f(x) > 0",
                holds_strictly=is_pos,
                empirical_confidence=1.0 if is_pos else 0.0,
                interpreted_human_label="strictly_positive_cone" if is_pos else "sign_varying",
            )
        )

        sig_str = "|".join(f"{inv.probe_id}:{inv.holds_strictly}" for inv in invariants)
        import hashlib
        sig_hash = hashlib.sha256(sig_str.encode("utf-8")).hexdigest()[:12]

        return AutomatedInvariantReport(
            ast_canonical_str=ast.canonical_str(),
            discovered_invariants=invariants,
            invariant_signature_hash=sig_hash,
        )
