"""Sensitivity and Robustness Analysis across Priors, DSLs, and Representations."""

from __future__ import annotations
from typing import Any, Sequence
from pydantic import BaseModel, ConfigDict, Field
from src.dsl.models import ASTNode, OpNode
from src.dsl.dsl import DSL
from src.synthesis.enumerative import EnumerativeSynthesizer, SynthesisCandidate
from src.inference.bayesian import (
    PriorRegistry,
    BayesianPrior,
    BayesianInferenceEngine,
    BayesianInferenceReport,
)


class PriorSensitivityReport(BaseModel):
    """Prior sensitivity evaluation across standard prior families."""
    model_config = ConfigDict(frozen=True)

    is_top_model_invariant: bool
    top_models_per_prior: dict[str, str]
    sensitivity_level: str  # LOW, MODERATE, HIGH
    status: str             # ROBUST or PRIOR_SENSITIVE
    notes: str


class DSLDeltaRecord(BaseModel):
    """Difference in discovered structure across DSL hierarchies Delta_i = L_i - L_{i-1}."""
    model_config = ConfigDict(frozen=True)

    dsl_from_id: str
    dsl_to_id: str
    newly_discovered_properties: list[str]
    best_candidate_from: str
    best_candidate_to: str
    mdl_improvement_bits: float


class DSLSensitivityReport(BaseModel):
    """Language sensitivity and structural invariance report."""
    model_config = ConfigDict(frozen=True)

    invariant_properties: list[str]
    dsl_dependent_properties: list[str]
    dsl_deltas: list[DSLDeltaRecord]
    sensitivity_level: str  # LOW, MODERATE, HIGH
    status: str             # ROBUST or DSL_DEPENDENT


class PriorSensitivityAnalyzer:
    """Evaluates posterior stability across standard prior families (Phase 14)."""

    @staticmethod
    def analyze(
        candidates: Sequence[SynthesisCandidate],
        priors: Optional[Sequence[BayesianPrior]] = None,
    ) -> PriorSensitivityReport:
        """Evaluate candidates under multiple priors and measure stability of conclusion."""
        test_priors = priors or PriorRegistry.ALL_STANDARD_PRIORS
        top_models: dict[str, str] = {}

        for pr in test_priors:
            report = BayesianInferenceEngine.infer(candidates, pr)
            top_models[pr.prior_id] = report.top_model_id

        unique_winners = set(top_models.values())
        is_invariant = (len(unique_winners) == 1)

        if is_invariant:
            level = "LOW"
            status = "ROBUST"
            notes = f"Winner {list(unique_winners)[0]} is strictly invariant across all {len(test_priors)} prior families."
        elif len(unique_winners) == 2:
            level = "MODERATE"
            status = "PRIOR_SENSITIVE"
            notes = f"Top model varies between {len(unique_winners)} candidates depending on prior weights."
        else:
            level = "HIGH"
            status = "PRIOR_SENSITIVE"
            notes = f"High instability: {len(unique_winners)} distinct winners across {len(test_priors)} priors."

        return PriorSensitivityReport(
            is_top_model_invariant=is_invariant,
            top_models_per_prior=top_models,
            sensitivity_level=level,
            status=status,
            notes=notes,
        )


class DSLSensitivityAnalyzer:
    """Evaluates structural emergence and delta across language tiers (Phase 15 & 16)."""

    @staticmethod
    def extract_computational_properties(ast: ASTNode) -> set[str]:
        """Extract high-level invariant computational properties Phi(P)."""
        props = set()
        c_str = ast.canonical_str()
        
        if "SQUARE" in c_str or "MUL(x0, x0)" in c_str or "MUL(x1, x1)" in c_str:
            props.add("quadratic_order")
        if "SUB" in c_str:
            props.add("difference_operation")
        if "ADD" in c_str:
            props.add("additive_combination")
        if "RECIPROCAL" in c_str:
            props.add("reciprocal_inversion")
        if "MUL" in c_str:
            props.add("multiplication")
            
        return props

    @staticmethod
    def analyze_dsl_tiers(
        inputs: Sequence[Sequence[Any]],
        targets: Sequence[Any],
        dsl_tiers: Optional[Sequence[DSL]] = None,
        max_depth: int = 3,
    ) -> DSLSensitivityReport:
        """Evaluate synthesis across DSL tiers L0 (minimal), L1 (attested), etc."""
        synthesizer = EnumerativeSynthesizer()
        
        tiers = dsl_tiers or [
            DSL.minimal_arithmetic(input_dim=len(inputs[0])),
            DSL.extended_babylonian(input_dim=len(inputs[0])),
        ]

        tier_results = []
        for dsl in tiers:
            res = synthesizer.synthesize(dsl, inputs, targets, max_depth=max_depth)
            tier_results.append(res)

        # Invariant properties common to best models across tiers
        all_props_per_tier = []
        for res in tier_results:
            if res.best_candidate:
                props = DSLSensitivityAnalyzer.extract_computational_properties(res.best_candidate.program)
                all_props_per_tier.append(props)
            else:
                all_props_per_tier.append(set())

        if all_props_per_tier:
            common_invariants = set.intersection(*all_props_per_tier) if all_props_per_tier[0] else set()
            all_discovered = set.union(*all_props_per_tier)
            dsl_dependent = all_discovered - common_invariants
        else:
            common_invariants = set()
            dsl_dependent = set()

        # Compute Delta_i = Result(L_i) - Result(L_{i-1})
        deltas: list[DSLDeltaRecord] = []
        for i in range(1, len(tier_results)):
            prev_res = tier_results[i - 1]
            curr_res = tier_results[i]
            
            p_prev = all_props_per_tier[i - 1]
            p_curr = all_props_per_tier[i]
            new_p = list(p_curr - p_prev)
            
            best_prev_str = prev_res.best_candidate.canonical_program_str if prev_res.best_candidate else "NONE"
            best_curr_str = curr_res.best_candidate.canonical_program_str if curr_res.best_candidate else "NONE"
            
            mdl_prev = prev_res.best_candidate.total_mdl_bits if prev_res.best_candidate else 999.0
            mdl_curr = curr_res.best_candidate.total_mdl_bits if curr_res.best_candidate else 999.0
            
            deltas.append(
                DSLDeltaRecord(
                    dsl_from_id=prev_res.dsl_id,
                    dsl_to_id=curr_res.dsl_id,
                    newly_discovered_properties=new_p,
                    best_candidate_from=best_prev_str,
                    best_candidate_to=best_curr_str,
                    mdl_improvement_bits=round(mdl_prev - mdl_curr, 2),
                )
            )

        level = "LOW" if len(dsl_dependent) == 0 else ("MODERATE" if len(common_invariants) > 0 else "HIGH")
        status = "ROBUST" if level == "LOW" else "DSL_DEPENDENT"

        return DSLSensitivityReport(
            invariant_properties=sorted(list(common_invariants)),
            dsl_dependent_properties=sorted(list(dsl_dependent)),
            dsl_deltas=deltas,
            sensitivity_level=level,
            status=status,
        )
