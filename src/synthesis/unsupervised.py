"""Unsupervised Causal Column Topology Discovery Engine (Phase 1 & SCI-003)."""

from __future__ import annotations
from typing import Any, Sequence
from pydantic import BaseModel, ConfigDict
from src.dsl.dsl import DSL
from src.synthesis.enumerative import EnumerativeSynthesizer, SynthesisResult


class ColumnTopologyHypothesis(BaseModel):
    """Evaluated causal orientation for a specific target column."""
    model_config = ConfigDict(frozen=True, arbitrary_types_allowed=True)

    target_column_index: int
    input_column_indices: tuple[int, ...]
    best_program_str: str
    is_exact_fit: bool
    total_mdl_bits: float
    bayes_factor_vs_m0: float
    passed_null_test: bool


class UnsupervisedTopologyResult(BaseModel):
    """Discovered optimal causal topology across all column combinations."""
    model_config = ConfigDict(frozen=True, arbitrary_types_allowed=True)

    optimal_target_column: int
    optimal_input_columns: tuple[int, ...]
    optimal_topology_program_str: str
    hypotheses: list[ColumnTopologyHypothesis]
    is_causally_identifiable: bool


class UnsupervisedTopologySynthesizer:
    """Infers the causal calculation direction across tabular data without hardcoded input/target roles."""

    @classmethod
    def discover_topology(
        cls,
        table_matrix: Sequence[Sequence[Any]],
        max_depth: int = 2,
    ) -> UnsupervisedTopologyResult:
        """Scan all column permutations and identify the true computational flow."""
        if not table_matrix or len(table_matrix[0]) < 2:
            return UnsupervisedTopologyResult(
                optimal_target_column=0,
                optimal_input_columns=(),
                optimal_topology_program_str="NONE",
                hypotheses=[],
                is_causally_identifiable=False,
            )

        num_cols = len(table_matrix[0])
        synthesizer = EnumerativeSynthesizer()
        hypotheses: list[ColumnTopologyHypothesis] = []

        for target_col in range(num_cols):
            input_cols = tuple(c for c in range(num_cols) if c != target_col)
            
            # Slice matrix into inputs and targets
            inputs = [[row[c] for c in input_cols] for row in table_matrix]
            targets = [row[target_col] for row in table_matrix]

            dsl = DSL.minimal_arithmetic(input_dim=len(input_cols))
            res = synthesizer.synthesize(
                dsl=dsl,
                inputs=inputs,
                targets=targets,
                max_depth=max_depth,
            )

            best_c = res.best_candidate
            prog_str = best_c.canonical_program_str if best_c else "NONE"
            is_exact = best_c.is_exact_fit if best_c else False
            mdl_bits = best_c.total_mdl_bits if best_c else 999.0
            bf_m0 = res.null_comparison.bayes_factor_vs_m0
            passed_null = res.null_comparison.passed_null_test

            hypotheses.append(
                ColumnTopologyHypothesis(
                    target_column_index=target_col,
                    input_column_indices=input_cols,
                    best_program_str=prog_str,
                    is_exact_fit=is_exact,
                    total_mdl_bits=round(mdl_bits, 4),
                    bayes_factor_vs_m0=round(bf_m0, 4),
                    passed_null_test=passed_null,
                )
            )

        # Sort hypotheses by: 1) passed_null_test, 2) is_exact_fit, 3) total_mdl_bits
        hypotheses.sort(key=lambda h: (h.passed_null_test, h.is_exact_fit, -h.total_mdl_bits), reverse=True)
        top_h = hypotheses[0]

        # Identifiable if top hypothesis strictly dominates
        second_best = hypotheses[1] if len(hypotheses) > 1 else None
        is_identifiable = top_h.passed_null_test and (second_best is None or not second_best.passed_null_test or top_h.total_mdl_bits < second_best.total_mdl_bits - 2.0)

        return UnsupervisedTopologyResult(
            optimal_target_column=top_h.target_column_index,
            optimal_input_columns=top_h.input_column_indices,
            optimal_topology_program_str=top_h.best_program_str,
            hypotheses=hypotheses,
            is_causally_identifiable=is_identifiable,
        )
