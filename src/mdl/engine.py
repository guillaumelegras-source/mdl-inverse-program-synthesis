"""Strictly Independent Minimum Description Length (MDL) Two-Part Coding Engine."""

from __future__ import annotations
import math
from typing import Any, Optional, Sequence
from scipy.stats import spearmanr
from pydantic import BaseModel, ConfigDict, Field
from src.dsl.models import ASTNode
from src.synthesis.enumerative import SynthesisCandidate
from src.inference.bayesian import BayesianInferenceReport


class MDLModelRecord(BaseModel):
    """Independent MDL two-part code length decomposition for a model candidate."""
    model_config = ConfigDict(frozen=True, arbitrary_types_allowed=True)

    candidate: SynthesisCandidate
    program_code_length_bits: float
    data_given_model_bits: float
    total_mdl_bits: float
    rank: int


class MDLRankingReport(BaseModel):
    """Independent MDL ranking report."""
    model_config = ConfigDict(frozen=True)

    top_model_id: str
    top_model_mdl_bits: float
    ranked_models: tuple[MDLModelRecord, ...]


class RankingComparisonReport(BaseModel):
    """Comparison of Bayesian vs MDL rankings to detect epistemic divergences."""
    model_config = ConfigDict(frozen=True)

    are_top_models_identical: bool
    top_bayesian_model: str
    top_mdl_model: str
    rank_correlation_spearman: float
    divergence_notes: str


class MDLEngine:
    """Strictly Independent MDL Two-Part Code Evaluator (Universal Prefix Code)."""

    @staticmethod
    def encode_ast_bits(ast: ASTNode) -> float:
        """L(P) from the same compositional Kraft costs as DSL primitives (Paper A Table 1)."""
        return ast.complexity_bits()

    @staticmethod
    def compute_independent_data_code_length(
        predictions: Sequence[Any],
        targets: Sequence[Any],
    ) -> float:
        """Compute L(D | M) using an independent universal residual code (Elias / Shannon)."""
        if not targets:
            return 0.0

        total_bits = 0.0
        for pred, tgt in zip(predictions, targets):
            if tgt is None:
                # Lacuna / unobserved cell
                total_bits += 1.0  # 1 bit indicator for missing data
            elif pred is None:
                # Execution failure / crash on observed cell: maximal penalty
                total_bits += 32.0
            else:
                try:
                    p_f = float(pred)
                    t_f = float(tgt)
                    diff = abs(t_f - p_f)
                    if diff < 1e-6:
                        # Exact match: 0 bits needed for residual
                        total_bits += 0.0
                    else:
                        # Universal integer coding of residual: Elias gamma-like code
                        int_diff = max(1, int(round(diff)))
                        # 2 * floor(log2(int_diff)) + 1 bits + sign bit
                        bits_residual = 2.0 * math.floor(math.log2(int_diff)) + 2.0
                        total_bits += bits_residual
                except Exception:
                    total_bits += 20.0

        return round(total_bits, 4)

    @classmethod
    def evaluate(
        cls,
        candidates: Sequence[SynthesisCandidate],
        targets: Optional[Sequence[Any]] = None,
    ) -> MDLRankingReport:
        """Score and rank all candidates under strictly independent MDL criteria."""
        records: list[MDLModelRecord] = []
        for c in candidates:
            l_m = cls.encode_ast_bits(c.program)
            
            # Compute independent data code length if targets provided, otherwise fallback to candidate residuals
            if targets is not None:
                l_d_m = cls.compute_independent_data_code_length(c.predictions, targets)
            else:
                l_d_m = cls.compute_independent_data_code_length(c.predictions, c.predictions if c.is_exact_fit else [None])
                if not c.is_exact_fit:
                    l_d_m = max(5.0, -c.error_log_lik / math.log(2.0))

            total = l_m + l_d_m
            records.append(
                MDLModelRecord(
                    candidate=c,
                    program_code_length_bits=round(l_m, 4),
                    data_given_model_bits=round(l_d_m, 4),
                    total_mdl_bits=round(total, 4),
                    rank=0,
                )
            )

        records.sort(key=lambda r: r.total_mdl_bits)
        ranked_records = [
            MDLModelRecord(
                candidate=r.candidate,
                program_code_length_bits=r.program_code_length_bits,
                data_given_model_bits=r.data_given_model_bits,
                total_mdl_bits=r.total_mdl_bits,
                rank=i + 1,
            )
            for i, r in enumerate(records)
        ]

        top_id = ranked_records[0].candidate.canonical_program_str if ranked_records else "NONE"
        top_mdl = ranked_records[0].total_mdl_bits if ranked_records else 999.0

        return MDLRankingReport(
            top_model_id=top_id,
            top_model_mdl_bits=top_mdl,
            ranked_models=tuple(ranked_records),
        )

    @staticmethod
    def compare_rankings(
        bayes_report: BayesianInferenceReport,
        mdl_report: MDLRankingReport,
    ) -> RankingComparisonReport:
        """Compare Bayesian and independent MDL rankings to verify epistemic stability."""
        if not bayes_report.posteriors or not mdl_report.ranked_models:
            return RankingComparisonReport(
                are_top_models_identical=True,
                top_bayesian_model="NONE",
                top_mdl_model="NONE",
                rank_correlation_spearman=1.0,
                divergence_notes="Empty candidate pool.",
            )

        top_bayes = bayes_report.top_model_id
        top_mdl = mdl_report.top_model_id
        identical = (top_bayes == top_mdl)

        # Compute Spearman rank correlation over shared model IDs
        b_ranks = {p.candidate.canonical_program_str: i + 1 for i, p in enumerate(bayes_report.posteriors)}
        m_ranks = {r.candidate.canonical_program_str: r.rank for r in mdl_report.ranked_models}

        shared_keys = [k for k in b_ranks if k in m_ranks]
        if len(shared_keys) >= 3:
            x = [b_ranks[k] for k in shared_keys]
            y = [m_ranks[k] for k in shared_keys]
            corr, _ = spearmanr(x, y)
            corr_val = float(corr) if not math.isnan(corr) else 0.0
        else:
            corr_val = 1.0 if identical else 0.0

        notes = "Rankings converge." if identical else f"Divergence detected: Bayes favored {top_bayes}, MDL favored {top_mdl}."
        return RankingComparisonReport(
            are_top_models_identical=identical,
            top_bayesian_model=top_bayes,
            top_mdl_model=top_mdl,
            rank_correlation_spearman=round(corr_val, 4),
            divergence_notes=notes,
        )
