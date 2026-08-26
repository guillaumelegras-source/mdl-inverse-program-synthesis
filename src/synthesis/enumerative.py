"""Phase 8 Baseline: Bottom-up Enumerative Synthesis with Latent Tracking & Error Modeling."""

from __future__ import annotations
import math
from fractions import Fraction
from typing import Any, Optional, Sequence
from pydantic import BaseModel, ConfigDict, Field

from src.dsl.models import ASTNode, OpNode
from src.dsl.dsl import DSL
from src.latent.models import LatentStep, ExecutionTrace
from src.error_model.models import IndependentErrorModel, InferredScribalError
from src.equivalence.canonicalizer import ProgramCanonicalizer, EquivalenceClass
from src.null_models.m0 import NullModelM0, NullComparisonResult


class SynthesisCandidate(BaseModel):
    """An evaluated candidate model with latent trace and epistemic scores."""
    model_config = ConfigDict(frozen=True, arbitrary_types_allowed=True)

    program: ASTNode
    canonical_program_str: str
    predictions: tuple[Any, ...]
    latent_traces: tuple[ExecutionTrace, ...]
    inferred_errors: tuple[InferredScribalError, ...]
    error_log_lik: float
    program_complexity_bits: float
    total_mdl_bits: float
    is_exact_fit: bool


class SynthesisResult(BaseModel):
    """Consolidated synthesis report maintaining all candidate families and null model comparison."""
    model_config = ConfigDict(frozen=True, arbitrary_types_allowed=True)

    dataset_id: str
    dsl_id: str
    total_programs_evaluated: int
    candidate_models: tuple[SynthesisCandidate, ...]
    equivalence_classes: tuple[EquivalenceClass, ...]
    null_comparison: NullComparisonResult
    retained_families_count: int

    @property
    def best_candidate(self) -> Optional[SynthesisCandidate]:
        if not self.candidate_models:
            return None
        return min(self.candidate_models, key=lambda c: c.total_mdl_bits)


class EnumerativeSynthesizer:
    """Bottom-up enumerative program synthesis engine."""

    def __init__(
        self,
        error_model: Optional[IndependentErrorModel] = None,
        null_model: Optional[NullModelM0] = None,
    ):
        self.error_model = error_model or IndependentErrorModel()
        self.null_model = null_model or NullModelM0()

    def _trace_execution(self, ast: ASTNode, inputs: Sequence[Any]) -> ExecutionTrace:
        """Extract latent intermediate steps Z during execution."""
        steps: list[LatentStep] = []

        def _eval_step(node: ASTNode, current_step_idx: int) -> tuple[Any, int]:
            if isinstance(node, OpNode):
                arg_vals = []
                idx = current_step_idx
                for arg in node.args:
                    val, idx = _eval_step(arg, idx)
                    arg_vals.append(val)
                res = None
                try:
                    res = node.primitive(*arg_vals)
                except Exception:
                    res = None
                step = LatentStep(
                    step_index=idx,
                    operation_name=node.primitive.name,
                    inputs=tuple(arg_vals),
                    output_value=res,
                    is_engraved_on_tablet=False,
                )
                steps.append(step)
                return res, idx + 1
            else:
                return node.evaluate(inputs), current_step_idx

        final_val, _ = _eval_step(ast, 1)
        return ExecutionTrace(
            inputs=tuple(inputs),
            latent_steps=tuple(steps),
            final_output=final_val,
        )

    def synthesize(
        self,
        dsl: DSL,
        inputs: Sequence[Sequence[Any]],
        targets: Sequence[Any],
        max_depth: int = 3,
        candidate_score_margin_bits: float = 12.0,
        dataset_id: str = "SYNTH_TASK",
    ) -> SynthesisResult:
        """Enumerate and score all programs up to max_depth."""
        all_programs = dsl.enumerate_programs(max_depth=max_depth)
        
        evaluated_candidates: list[SynthesisCandidate] = []
        for p in all_programs:
            preds = []
            traces = []
            for row_in in inputs:
                trace = self._trace_execution(p, row_in)
                preds.append(trace.final_output)
                traces.append(trace)

            latent_rows = [tr.latent_values for tr in traces]
            err_log_lik, errors = self.error_model.score_sequence(
                preds, targets, latent_rows=latent_rows,
            )

            # Two-Part MDL: L(P) Kraft AST cost + L(D|P,Z,E) from discrete channels
            p_cost = p.complexity_bits()
            err_data_cost = -err_log_lik / math.log(2.0)
            total_mdl = p_cost + err_data_cost
            
            is_exact = (len(errors) == 0) and all(p is not None for p in preds)

            canon_ast = ProgramCanonicalizer.canonicalize(p)

            candidate = SynthesisCandidate(
                program=p,
                canonical_program_str=canon_ast.canonical_str(),
                predictions=tuple(preds),
                latent_traces=tuple(traces),
                inferred_errors=tuple(errors),
                error_log_lik=round(err_log_lik, 4),
                program_complexity_bits=round(p_cost, 2),
                total_mdl_bits=round(total_mdl, 2),
                is_exact_fit=is_exact,
            )
            evaluated_candidates.append(candidate)

        # Sort candidates by MDL cost
        evaluated_candidates.sort(key=lambda c: c.total_mdl_bits)

        # Filter candidate pool: retain top candidates within competitive margin
        best_mdl = evaluated_candidates[0].total_mdl_bits if evaluated_candidates else 0.0
        retained_candidates = [
            c for c in evaluated_candidates
            if c.total_mdl_bits <= best_mdl + candidate_score_margin_bits
        ]

        # Partition retained programs into formal equivalence classes
        retained_asts = [c.program for c in retained_candidates]
        eq_classes = ProgramCanonicalizer.partition_into_equivalence_classes(
            programs=retained_asts,
            observed_inputs=inputs,
            input_dim=dsl.input_dim,
        )

        # Compare best candidate against non-computational M0 baseline
        best_c = retained_candidates[0] if retained_candidates else None
        if best_c is not None:
            residuals = []
            for pred, tgt in zip(best_c.predictions, targets):
                if pred is not None and tgt is not None:
                    try:
                        residuals.append(float(tgt) - float(pred))
                    except Exception:
                        residuals.append(100.0)
                else:
                    residuals.append(100.0)

            null_comp = self.null_model.compare_candidate(
                candidate_log_lik=best_c.error_log_lik,
                candidate_complexity_bits=best_c.program_complexity_bits,
                candidate_residuals=residuals,
                inputs=inputs,
                targets=targets,
                candidate_mdl_bits=best_c.total_mdl_bits,
            )
        else:
            null_comp = NullComparisonResult(
                passed_null_test=False,
                candidate_mdl_bits=999.0,
                m0_mdl_bits=0.0,
                delta_mdl_bits=-999.0,
                bayes_factor_vs_m0=0.0,
                interpretation="No candidates evaluated",
            )

        return SynthesisResult(
            dataset_id=dataset_id,
            dsl_id=dsl.id,
            total_programs_evaluated=len(all_programs),
            candidate_models=tuple(retained_candidates),
            equivalence_classes=tuple(eq_classes),
            null_comparison=null_comp,
            retained_families_count=len(eq_classes),
        )
