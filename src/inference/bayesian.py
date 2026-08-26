"""Bayesian Inference Engine with Functional Equivalence Class Marginalization & Adversarial Priors."""

from __future__ import annotations
import math
from typing import Any, Callable, Optional, Sequence
from pydantic import BaseModel, ConfigDict, Field
from src.dsl.models import ASTNode, OpNode
from src.synthesis.enumerative import SynthesisCandidate
from src.equivalence.canonicalizer import EquivalenceClass, ProgramCanonicalizer


class BayesianPrior(BaseModel):
    """An explicit, versioned prior distribution over program ASTs."""
    model_config = ConfigDict(frozen=True, arbitrary_types_allowed=True)

    prior_id: str
    version: str = "2.0"
    description: str
    depth_penalty_lambda: float = 1.0
    primitive_weights: dict[str, float] = Field(default_factory=dict)

    def log_prior(self, ast: ASTNode) -> float:
        """Compute log P(M) = - lambda * complexity - sum(primitive_penalties)."""
        base_log_p = -self.depth_penalty_lambda * ast.depth()
        
        prim_cost = 0.0
        def _traverse(node: ASTNode):
            nonlocal prim_cost
            if isinstance(node, OpNode):
                w = self.primitive_weights.get(node.primitive.name, 0.0)
                prim_cost += w
                for a in node.args:
                    _traverse(a)
        _traverse(ast)
        
        return base_log_p - prim_cost


class PriorRegistry:
    """Family of 5 versioned standard priors for sensitivity analysis."""

    PRIOR_001_NEUTRAL = BayesianPrior(
        prior_id="PRIOR_001_NEUTRAL",
        description="Neutral prior with standard depth penalty",
        depth_penalty_lambda=0.5,
    )

    PRIOR_002_SIMPLICITY = BayesianPrior(
        prior_id="PRIOR_002_SIMPLICITY",
        description="Aggressive simplicity-favoring prior",
        depth_penalty_lambda=2.5,
    )

    PRIOR_003_COMPLEXITY_TOLERANT = BayesianPrior(
        prior_id="PRIOR_003_COMPLEXITY_TOLERANT",
        description="Complexity-tolerant flat prior",
        depth_penalty_lambda=0.1,
    )

    PRIOR_004_ARITHMETIC_FAVORING = BayesianPrior(
        prior_id="PRIOR_004_ARITHMETIC_FAVORING",
        description="Favoring elementary addition and subtraction over multiplication/division",
        depth_penalty_lambda=0.8,
        primitive_weights={"ADD": -0.5, "SUB": -0.5, "MUL": 1.5, "DIV": 2.0},
    )

    PRIOR_005_HISTORICAL_OPERATOR_FAVORING = BayesianPrior(
        prior_id="PRIOR_005_HISTORICAL_OPERATOR_FAVORING",
        description="Favoring historically attested Mesopotamian primitives (SQUARE, RECIPROCAL)",
        depth_penalty_lambda=0.8,
        primitive_weights={"SQUARE": -1.0, "RECIPROCAL": -1.0, "ADD": 0.0, "SUB": 0.0, "MUL": 0.0},
    )

    ALL_STANDARD_PRIORS = [
        PRIOR_001_NEUTRAL,
        PRIOR_002_SIMPLICITY,
        PRIOR_003_COMPLEXITY_TOLERANT,
        PRIOR_004_ARITHMETIC_FAVORING,
        PRIOR_005_HISTORICAL_OPERATOR_FAVORING,
    ]


class BayesianModelPosterior(BaseModel):
    """Posterior probability evaluation for a candidate model."""
    model_config = ConfigDict(frozen=True, arbitrary_types_allowed=True)

    candidate: SynthesisCandidate
    log_prior: float
    log_likelihood: float
    unnormalized_log_posterior: float
    normalized_posterior: float
    bayes_factor_vs_best: float


class BayesianFunctionalFamilyPosterior(BaseModel):
    """Marginalized posterior probability P(F | D) over a functional equivalence class."""
    model_config = ConfigDict(frozen=True, arbitrary_types_allowed=True)

    family_id: str
    representative_program_str: str
    member_program_count: int
    marginal_log_posterior: float
    normalized_posterior: float


class BayesianInferenceReport(BaseModel):
    """Full report of Bayesian inference over candidate ASTs and functional families."""
    model_config = ConfigDict(frozen=True)

    prior_id: str
    marginal_log_likelihood: float
    posteriors: tuple[BayesianModelPosterior, ...]
    family_posteriors: tuple[BayesianFunctionalFamilyPosterior, ...] = Field(default_factory=tuple)
    top_model_id: str
    top_model_posterior: float
    top_family_id: str = "NONE"
    top_family_posterior: float = 0.0


class BayesianInferenceEngine:
    """Computes rigorous Bayesian posteriors P(M | D) with equivalence class marginalization."""

    @staticmethod
    def infer(
        candidates: Sequence[SynthesisCandidate],
        prior: BayesianPrior = PriorRegistry.PRIOR_001_NEUTRAL,
        equivalence_classes: Optional[Sequence[EquivalenceClass]] = None,
    ) -> BayesianInferenceReport:
        """Evaluate candidate models under given prior and compute marginalized family posteriors."""
        if not candidates:
            return BayesianInferenceReport(
                prior_id=prior.prior_id,
                marginal_log_likelihood=-999.0,
                posteriors=(),
                family_posteriors=(),
                top_model_id="NONE",
                top_model_posterior=0.0,
                top_family_id="NONE",
                top_family_posterior=0.0,
            )

        log_posteriors: list[float] = []
        log_priors: list[float] = []
        log_liks: list[float] = []

        for c in candidates:
            lp = prior.log_prior(c.program)
            ll = c.error_log_lik
            log_priors.append(lp)
            log_liks.append(ll)
            log_posteriors.append(lp + ll)

        # Compute log marginal likelihood via logsumexp
        max_log_post = max(log_posteriors)
        marginal_log_lik = max_log_post + math.log(
            sum(math.exp(lp - max_log_post) for lp in log_posteriors)
        )

        model_posteriors: list[BayesianModelPosterior] = []
        for i, c in enumerate(candidates):
            norm_post = math.exp(log_posteriors[i] - marginal_log_lik)
            bf_vs_best = math.exp(log_posteriors[i] - max_log_post)
            model_posteriors.append(
                BayesianModelPosterior(
                    candidate=c,
                    log_prior=round(log_priors[i], 4),
                    log_likelihood=round(log_liks[i], 4),
                    unnormalized_log_posterior=round(log_posteriors[i], 4),
                    normalized_posterior=round(norm_post, 6),
                    bayes_factor_vs_best=round(bf_vs_best, 6),
                )
            )

        model_posteriors.sort(key=lambda m: m.normalized_posterior, reverse=True)
        top_m = model_posteriors[0]

        # Marginalize over equivalence classes if provided
        family_posteriors: list[BayesianFunctionalFamilyPosterior] = []
        if equivalence_classes:
            cand_map = {c.candidate.canonical_program_str: c for c in model_posteriors}
            raw_fam_records = []
            for eq in equivalence_classes:
                fam_posts = [
                    cand_map[p.canonical_str()].normalized_posterior
                    for p in eq.member_programs
                    if p.canonical_str() in cand_map
                ]
                sum_p = sum(fam_posts)
                if sum_p > 0:
                    raw_fam_records.append((eq, sum_p))
            
            total_raw_p = sum(s for _, s in raw_fam_records)
            for eq, sum_p in raw_fam_records:
                norm_f_p = sum_p / total_raw_p if total_raw_p > 0 else sum_p
                family_posteriors.append(
                    BayesianFunctionalFamilyPosterior(
                        family_id=eq.class_id,
                        representative_program_str=eq.representative_program.canonical_str(),
                        member_program_count=len(eq.member_programs),
                        marginal_log_posterior=round(math.log(max(norm_f_p, 1e-12)), 4),
                        normalized_posterior=round(norm_f_p, 6),
                    )
                )
            family_posteriors.sort(key=lambda f: f.normalized_posterior, reverse=True)

        top_fam_id = family_posteriors[0].family_id if family_posteriors else "NONE"
        top_fam_post = family_posteriors[0].normalized_posterior if family_posteriors else 0.0

        return BayesianInferenceReport(
            prior_id=prior.prior_id,
            marginal_log_likelihood=round(marginal_log_lik, 4),
            posteriors=tuple(model_posteriors),
            family_posteriors=tuple(family_posteriors),
            top_model_id=top_m.candidate.canonical_program_str,
            top_model_posterior=top_m.normalized_posterior,
            top_family_id=top_fam_id,
            top_family_posterior=top_fam_post,
        )
