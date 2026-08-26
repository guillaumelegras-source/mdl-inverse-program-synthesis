"""Identifiability Partitioning and Active Information Gain Engine based on Mathematical Invariants."""

from __future__ import annotations
import math
from typing import Any, Optional, Sequence
from fractions import Fraction
from pydantic import BaseModel, ConfigDict, Field
from src.dsl.models import ASTNode
from src.typing.epistemic import IdentifiabilityStatus
from src.inference.bayesian import BayesianInferenceReport, BayesianModelPosterior


class PropertyIdentifiabilityRecord(BaseModel):
    """Identifiability assessment for a single computational property Phi."""
    model_config = ConfigDict(frozen=True)

    property_name: str
    status: IdentifiabilityStatus
    dominant_value: Optional[str]
    competing_values: list[str]
    posterior_entropy_bits: float


class IdentifiabilitySummary(BaseModel):
    """Full identifiability summary partitioning properties into identified, ambiguous, and unidentifiable."""
    model_config = ConfigDict(frozen=True)

    posterior_entropy_bits: float
    identified_properties: list[str]
    ambiguous_properties: list[str]
    unidentifiable_properties: list[str]
    detailed_records: list[PropertyIdentifiabilityRecord]


class InformationGainCandidate(BaseModel):
    """An unobserved query input point ranked by expected mutual information gain."""
    model_config = ConfigDict(frozen=True)

    query_input: tuple[str, ...]
    expected_information_gain_bits: float
    diverging_predictions: dict[str, str]


class ActiveInformationGainReport(BaseModel):
    """Active learning recommendation to disambiguate competing models."""
    model_config = ConfigDict(frozen=True)

    top_recommended_query: Optional[InformationGainCandidate]
    ranked_queries: list[InformationGainCandidate]
    recommendation_text: str


class IdentifiabilityAnalyzer:
    """Analyzes identifiability limits via rigorous mathematical invariant testing (no string matching)."""

    @staticmethod
    def extract_mathematical_invariants(ast: ASTNode) -> dict[str, str]:
        """Extract semantic and mathematical properties by evaluating invariants on test points."""
        props = {}
        
        # Test points for invariance probing
        p1 = (Fraction(3, 1), Fraction(2, 1))
        p2 = (Fraction(2, 1), Fraction(3, 1))
        p_scaled = (Fraction(6, 1), Fraction(4, 1)) # 2 * p1
        
        val_p1 = ast.evaluate(p1)
        val_p2 = ast.evaluate(p2)
        val_scaled = ast.evaluate(p_scaled)

        # 1. Algebraic Degree via Homogeneity Scaling: f(2x) / f(x)
        if val_p1 is not None and val_scaled is not None and val_p1 != 0:
            ratio = float(val_scaled) / float(val_p1)
            if abs(ratio - 1.0) < 1e-4:
                props["algebraic_degree"] = "constant_or_degree_0"
            elif abs(ratio - 2.0) < 1e-4:
                props["algebraic_degree"] = "linear"
            elif abs(ratio - 4.0) < 1e-4:
                props["algebraic_degree"] = "quadratic"
            else:
                props["algebraic_degree"] = "non_quadratic_or_rational"
        else:
            props["algebraic_degree"] = "undefined"

        # 2. Input Commutative Symmetry: f(a, b) == f(b, a)
        if val_p1 is not None and val_p2 is not None:
            props["is_symmetric"] = "true" if (val_p1 == val_p2) else "false"
        else:
            props["is_symmetric"] = "undefined"

        # 3. Positivity preservation: f(positive) > 0
        if val_p1 is not None:
            props["preserves_positivity"] = "true" if float(val_p1) > 0 else "false"
        else:
            props["preserves_positivity"] = "undefined"

        # 4. Monotonicity on x0: f(5, 2) > f(3, 2)
        p_inc = (Fraction(5, 1), Fraction(2, 1))
        val_inc = ast.evaluate(p_inc)
        if val_p1 is not None and val_inc is not None:
            props["monotonic_on_first_arg"] = "true" if float(val_inc) > float(val_p1) else "false"
        else:
            props["monotonic_on_first_arg"] = "undefined"

        return props

    @classmethod
    def analyze(
        cls,
        bayes_report: BayesianInferenceReport,
        posterior_threshold: float = 0.05,
    ) -> IdentifiabilitySummary:
        """Classify properties according to posterior distribution over credible candidates."""
        credible_models = [
            m for m in bayes_report.posteriors
            if m.normalized_posterior >= posterior_threshold
        ]

        if not credible_models:
            return IdentifiabilitySummary(
                posterior_entropy_bits=0.0,
                identified_properties=[],
                ambiguous_properties=[],
                unidentifiable_properties=[],
                detailed_records=[],
            )

        # Compute total posterior entropy H(M | D)
        total_entropy = -sum(
            m.normalized_posterior * math.log2(max(m.normalized_posterior, 1e-12))
            for m in bayes_report.posteriors
            if m.normalized_posterior > 0
        )

        all_prop_names = list(cls.extract_mathematical_invariants(credible_models[0].candidate.program).keys())
        
        records: list[PropertyIdentifiabilityRecord] = []
        identified = []
        ambiguous = []
        unidentifiable = []

        for p_name in all_prop_names:
            val_weights: dict[str, float] = {}
            for m in credible_models:
                p_val = cls.extract_mathematical_invariants(m.candidate.program).get(p_name, "unknown")
                val_weights[p_val] = val_weights.get(p_val, 0.0) + m.normalized_posterior

            total_w = sum(val_weights.values())
            norm_weights = {k: v / total_w for k, v in val_weights.items()} if total_w > 0 else {"unknown": 1.0}

            h_prop = -sum(w * math.log2(max(w, 1e-12)) for w in norm_weights.values() if w > 0)
            dominant_val = max(norm_weights.items(), key=lambda item: item[1])[0]

            if len(norm_weights) == 1 or norm_weights[dominant_val] >= 0.90:
                status = IdentifiabilityStatus.IDENTIFIED
                identified.append(p_name)
            elif len(norm_weights) <= 3:
                status = IdentifiabilityStatus.AMBIGUOUS
                ambiguous.append(p_name)
            else:
                status = IdentifiabilityStatus.UNIDENTIFIABLE
                unidentifiable.append(p_name)

            records.append(
                PropertyIdentifiabilityRecord(
                    property_name=p_name,
                    status=status,
                    dominant_value=dominant_val,
                    competing_values=list(norm_weights.keys()),
                    posterior_entropy_bits=round(h_prop, 4),
                )
            )

        return IdentifiabilitySummary(
            posterior_entropy_bits=round(total_entropy, 4),
            identified_properties=identified,
            ambiguous_properties=ambiguous,
            unidentifiable_properties=unidentifiable,
            detailed_records=records,
        )


class ActiveInformationGainEngine:
    """Identifies optimal experimental observations to maximize model disambiguation."""

    @staticmethod
    def compute_optimal_queries(
        candidates: Sequence[BayesianModelPosterior],
        candidate_input_grid: Sequence[Sequence[Any]],
        top_k: int = 3,
    ) -> ActiveInformationGainReport:
        """Scan candidate inputs and compute expected information gain I(M; y(x*))."""
        if len(candidates) < 2:
            return ActiveInformationGainReport(
                top_recommended_query=None,
                ranked_queries=[],
                recommendation_text="Only one credible candidate model: no disambiguation needed.",
            )

        query_scores: list[InformationGainCandidate] = []

        for q_inp in candidate_input_grid:
            pred_dist: dict[str, float] = {}
            model_preds: dict[str, str] = {}

            for m in candidates:
                val = m.candidate.program.evaluate(q_inp)
                v_str = str(val) if val is not None else "UNDEFINED"
                model_preds[m.candidate.canonical_program_str] = v_str
                pred_dist[v_str] = pred_dist.get(v_str, 0.0) + m.normalized_posterior

            total_w = sum(pred_dist.values())
            if total_w <= 0:
                continue
            h_y = -sum((w / total_w) * math.log2(max(w / total_w, 1e-12)) for w in pred_dist.values() if w > 0)

            if h_y > 0.01:
                q_candidate = InformationGainCandidate(
                    query_input=tuple(str(x) for x in q_inp),
                    expected_information_gain_bits=round(h_y, 4),
                    diverging_predictions=model_preds,
                )
                query_scores.append(q_candidate)

        query_scores.sort(key=lambda q: q.expected_information_gain_bits, reverse=True)
        top_q = query_scores[0] if query_scores else None

        rec_text = (
            f"Measuring input {top_q.query_input} yields {top_q.expected_information_gain_bits} bits of information to discriminate competing models."
            if top_q is not None
            else "No candidate input points diverge among retained models."
        )

        return ActiveInformationGainReport(
            top_recommended_query=top_q,
            ranked_queries=query_scores[:top_k],
            recommendation_text=rec_text,
        )
