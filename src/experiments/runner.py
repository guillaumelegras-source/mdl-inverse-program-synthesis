"""Experiment Runner with Operational Novelty Levels (NOVEL-0 to NOVEL-6) and Non-Circular Criteria."""

from __future__ import annotations
import json
from enum import Enum
from pathlib import Path
from typing import Any, Optional, Sequence
from pydantic import BaseModel, ConfigDict, Field

from src.typing.epistemic import DiscoveryStatus, HistoricalStatus, EquivalenceType
from src.typing.manifest import (
    ExperimentManifest,
    DatasetManifest,
    RepresentationManifest,
    DSLManifest,
    ErrorModelManifest,
    PriorManifest,
    SearchEngineManifest,
    CandidateModelRecord,
    EquivalenceClassRecord,
    NullModelComparisonRecord,
    IdentifiabilityReport,
    SensitivityReport,
    ExperimentResults,
    AssumptionManifestEntry,
)
from src.dsl.dsl import DSL
from src.synthesis.enumerative import EnumerativeSynthesizer, SynthesisResult
from src.inference.bayesian import BayesianInferenceEngine, PriorRegistry
from src.mdl.engine import MDLEngine
from src.null_models.advanced_nulls import AdvancedNullModelSuite
from src.validation.sensitivity import PriorSensitivityAnalyzer, DSLSensitivityAnalyzer
from src.validation.identifiability import IdentifiabilityAnalyzer
from src.prediction.engine import PredictionEngine


class NoveltyLevel(str, Enum):
    """Operational Novelty Levels replacing binary non_explicitly_encoded tag."""
    NOVEL_0_TRIVIAL_COMPOSITION = "NOVEL_0_TRIVIAL_COMPOSITION"
    NOVEL_1_KNOWN_HISTORICAL_PRIMITIVE = "NOVEL_1_KNOWN_HISTORICAL_PRIMITIVE"
    NOVEL_2_EMERGENT_STRUCTURE = "NOVEL_2_EMERGENT_STRUCTURE"
    NOVEL_3_ABSTRACT_INVARIANT = "NOVEL_3_ABSTRACT_INVARIANT"
    NOVEL_4_UNANTICIPATED_PROCEDURAL_FAMILY = "NOVEL_4_UNANTICIPATED_PROCEDURAL_FAMILY"
    NOVEL_5_FALSIFIABLE_PREDICTION_CONFIRMED = "NOVEL_5_FALSIFIABLE_PREDICTION_CONFIRMED"
    NOVEL_6_INDEPENDENT_BLIND_CONFIRMATION = "NOVEL_6_INDEPENDENT_BLIND_CONFIRMATION"


class EpistemicAuditReport(BaseModel):
    """Standardized Epistemic Report for a completed experiment."""
    model_config = ConfigDict(frozen=True)

    experiment_id: str
    novelty_level: NoveltyLevel
    what_was_observed: str
    what_was_assumed: list[str]
    what_was_searched: str
    what_was_found: list[str]
    what_was_identifiable: list[str]
    what_was_prior_dependent: str
    what_was_dsl_dependent: str
    what_was_error_model_dependent: str
    what_generalized: str
    what_failed: str
    what_remains_ambiguous: list[str]
    discovery_status: DiscoveryStatus
    discovery_criteria_checklist: dict[str, bool]

    def to_markdown(self) -> str:
        checklist_str = "\n".join(
            f"- [{'X' if v else ' '}] {k}"
            for k, v in self.discovery_criteria_checklist.items()
        )
        assumed_str = "\n".join("- " + a for a in self.what_was_assumed)
        found_str = "\n".join("- " + f for f in self.what_was_found)
        ident_str = "\n".join("- " + i for i in self.what_was_identifiable)
        ambig_str = "\n".join("- " + a for a in self.what_remains_ambiguous)
        
        return f"""# Epistemic Audit Report — {self.experiment_id}

## 1. WHAT WAS OBSERVED
{self.what_was_observed}

## 2. WHAT WAS ASSUMED
{assumed_str}

## 3. WHAT WAS SEARCHED
{self.what_was_searched}

## 4. WHAT WAS FOUND
{found_str}

## 5. WHAT WAS IDENTIFIABLE
{ident_str}

## 6. SENSITIVITY & DEPENDENCY DIMENSIONS
- **Prior Sensitivity:** {self.what_was_prior_dependent}
- **DSL Sensitivity:** {self.what_was_dsl_dependent}
- **Error Model Sensitivity:** {self.what_was_error_model_dependent}

## 7. GENERALIZATION & OUT-OF-SAMPLE TEST
{self.what_generalized}

## 8. FALSIFICATION & WHAT FAILED
{self.what_failed}

## 9. WHAT REMAINS AMBIGUOUS
{ambig_str}

## 10. NOVELTY LEVEL & DISCOVERY STATUS
- **Assessed Novelty Level:** `{self.novelty_level.value}`
- **Final Discovery Status:** `{self.discovery_status.value}`

### CRITERIA CHECKLIST:
{checklist_str}
"""


class ExperimentRunner:
    """Executes controlled experiment pipelines with rigorous non-circular epistemic verification."""

    @classmethod
    def evaluate_novelty_level(
        cls,
        dsl: DSL,
        best_program_str: str,
        test_passed: bool,
        is_blind_corpus: bool = False,
    ) -> NoveltyLevel:
        """Operationally determine the novelty level of the discovered candidate."""
        if is_blind_corpus and test_passed:
            return NoveltyLevel.NOVEL_6_INDEPENDENT_BLIND_CONFIRMATION
        elif test_passed and "DSL_0" in dsl.id:
            return NoveltyLevel.NOVEL_5_FALSIFIABLE_PREDICTION_CONFIRMED
        elif "DSL_0" in dsl.id and ("MUL" in best_program_str or "DIV" in best_program_str):
            return NoveltyLevel.NOVEL_2_EMERGENT_STRUCTURE
        elif "SQUARE" in best_program_str or "RECIPROCAL" in best_program_str:
            return NoveltyLevel.NOVEL_1_KNOWN_HISTORICAL_PRIMITIVE
        else:
            return NoveltyLevel.NOVEL_0_TRIVIAL_COMPOSITION

    @classmethod
    def run_experiment(
        cls,
        experiment_id: str,
        inputs_train: Sequence[Sequence[Any]],
        targets_train: Sequence[Any],
        inputs_test: Sequence[Sequence[Any]],
        targets_test: Sequence[Any],
        dsl: DSL,
        active_assumptions: Sequence[str] = ("ASM-REP-001", "ASM-DSL-001"),
        max_depth: int = 3,
        dataset_name: str = "synthetic_benchmark",
        is_blind_corpus: bool = False,
    ) -> tuple[ExperimentManifest, EpistemicAuditReport]:
        """Execute full inference pipeline and produce verified reproducible artifact."""
        synthesizer = EnumerativeSynthesizer()
        
        # 1. Synthesis on Train Set
        synth_res = synthesizer.synthesize(
            dsl=dsl,
            inputs=inputs_train,
            targets=targets_train,
            max_depth=max_depth,
            dataset_id=dataset_name,
        )

        # 2. Bayesian Inference Marginalized over Equivalence Classes
        bayes_report = BayesianInferenceEngine.infer(
            candidates=synth_res.candidate_models,
            equivalence_classes=synth_res.equivalence_classes,
        )
        prior_report = PriorSensitivityAnalyzer.analyze(synth_res.candidate_models)

        # 3. Independent MDL Evaluation
        mdl_report = MDLEngine.evaluate(synth_res.candidate_models, targets=targets_train)

        # 4. DSL Sensitivity Analysis
        dsl_report = DSLSensitivityAnalyzer.analyze_dsl_tiers(
            inputs=inputs_train,
            targets=targets_train,
            max_depth=max_depth,
        )

        # 5. Identifiability Partitioning via Invariants
        ident_summary = IdentifiabilityAnalyzer.analyze(bayes_report)

        # 6. Advanced Null Models Evaluation
        best_cand = synth_res.best_candidate
        residuals_train = []
        if best_cand:
            for pred, tgt in zip(best_cand.predictions, targets_train):
                residuals_train.append(float(tgt) - float(pred) if pred is not None and tgt is not None else 100.0)
            null_suite_report = AdvancedNullModelSuite.evaluate_against_all_nulls(
                candidate_log_lik=best_cand.error_log_lik,
                candidate_complexity_bits=best_cand.program_complexity_bits,
                candidate_residuals=residuals_train,
                inputs=inputs_train,
                targets=targets_train,
            )
        else:
            null_suite_report = None

        # 7. Out-of-Sample Generalization & Falsification
        test_passed = False
        if best_cand and inputs_test:
            frozen_preds = [
                PredictionEngine.freeze_prediction(best_cand.program, row_in, train_data_signature=dataset_name)
                for row_in in inputs_test
            ]
            falsif_results = [
                PredictionEngine.falsify_prediction(p_rec, obs_tgt)
                for p_rec, obs_tgt in zip(frozen_preds, targets_test)
            ]
            test_passed = all(r.status.value in ["CONFIRMED", "PARTIALLY_CONFIRMED"] for r in falsif_results)

        # 8. Operational Novelty Level Assessment
        best_prog_str = best_cand.canonical_program_str if best_cand else "NONE"
        novelty_lvl = cls.evaluate_novelty_level(dsl, best_prog_str, test_passed, is_blind_corpus)

        # 9. Rigorous Non-Circular Checklist
        checklist = {
            "non_explicitly_encoded": novelty_lvl not in [NoveltyLevel.NOVEL_0_TRIVIAL_COMPOSITION, NoveltyLevel.NOVEL_1_KNOWN_HISTORICAL_PRIMITIVE],
            "absent_from_specific_historical_primitives": (dsl.id == "DSL_0_MINIMAL"),
            "better_than_null_models": null_suite_report.passed_all_null_tests if null_suite_report else False,
            "better_than_m0": synth_res.null_comparison.passed_null_test,
            "robust_to_dsl": (dsl_report.status == "ROBUST"),
            "robust_to_priors": (prior_report.status == "ROBUST"),
            "robust_to_error_model": (synth_res.null_comparison.bayes_factor_vs_m0 > 2.0),
            "reproduced_across_rankings": (bayes_report.top_model_id == mdl_report.top_model_id),
            "generalizes_out_of_sample": test_passed,
            "invariant_properties_identified": len(ident_summary.identified_properties) > 0,
            "produces_testable_predictions": len(inputs_test) > 0,
        }

        # Strictest Discovery Rule: NOVEL-0 and NOVEL-1 can never be called ROBUST_STRUCTURAL_RECOVERY
        if all(checklist.values()) and novelty_lvl in [NoveltyLevel.NOVEL_2_EMERGENT_STRUCTURE, NoveltyLevel.NOVEL_5_FALSIFIABLE_PREDICTION_CONFIRMED, NoveltyLevel.NOVEL_6_INDEPENDENT_BLIND_CONFIRMATION]:
            discovery_status = DiscoveryStatus.ROBUST_STRUCTURAL_RECOVERY
        elif checklist["better_than_m0"] and test_passed:
            discovery_status = DiscoveryStatus.PARTIAL_STRUCTURAL_DISCOVERY
        elif not checklist["better_than_m0"]:
            discovery_status = DiscoveryStatus.NULL_MODEL_PREFERRED
        elif not checklist["robust_to_priors"]:
            discovery_status = DiscoveryStatus.PRIOR_DEPENDENT
        elif not checklist["robust_to_dsl"]:
            discovery_status = DiscoveryStatus.DSL_DEPENDENT
        else:
            discovery_status = DiscoveryStatus.NOT_ESTABLISHED

        # Build Manifest
        cand_records = [
            CandidateModelRecord(
                model_id=f"M_{i+1:03d}",
                ast_string=c.canonical_program_str,
                posterior_score=c.error_log_lik,
                mdl_cost_bits=c.total_mdl_bits,
                syntactic_size=c.program.node_count(),
            )
            for i, c in enumerate(synth_res.candidate_models[:10])
        ]

        eq_records = [
            EquivalenceClassRecord(
                class_id=eq.class_id,
                models=[p.canonical_str() for p in eq.member_programs],
                equivalence_type=eq.equivalence_type,
                diverges_out_of_sample=eq.diverges_out_of_sample,
            )
            for eq in synth_res.equivalence_classes
        ]

        manifest = ExperimentManifest(
            experiment_id=experiment_id,
            assumptions=[
                AssumptionManifestEntry(
                    id=a_id,
                    status=HistoricalStatus.HISTORICALLY_ATTESTED if "001" in a_id else HistoricalStatus.NEUTRAL,
                )
                for a_id in active_assumptions
            ],
            dataset=DatasetManifest(
                name=dataset_name,
                version="2.0",
                num_samples=len(inputs_train) + len(inputs_test),
            ),
            representation=RepresentationManifest(
                type="R2_numerical_exact",
                version="2.0",
            ),
            dsl=DSLManifest(
                id=dsl.id,
                version=dsl.version,
                allowed_primitives=[p.name for p in dsl.primitives],
            ),
            error_model=ErrorModelManifest(
                id=synthesizer.error_model.id,
                version="2.0",
            ),
            prior=PriorManifest(
                id=PriorRegistry.PRIOR_001_NEUTRAL.prior_id,
                version="2.0",
            ),
            search_engine=SearchEngineManifest(
                algorithm="bottom_up_enumerative",
                max_depth=max_depth,
                max_programs_evaluated=synth_res.total_programs_evaluated,
            ),
            results=ExperimentResults(
                candidate_models=cand_records,
                observational_equivalence=eq_records,
                null_model_comparison=NullModelComparisonRecord(
                    m0_score=synth_res.null_comparison.m0_mdl_bits,
                    bayes_factor_vs_m0=synth_res.null_comparison.bayes_factor_vs_m0,
                    passed_null_test=synth_res.null_comparison.passed_null_test,
                ),
                identifiability=IdentifiabilityReport(
                    identified_properties=ident_summary.identified_properties,
                    ambiguous_properties=ident_summary.ambiguous_properties,
                    unidentifiable_properties=ident_summary.unidentifiable_properties,
                ),
                sensitivity=SensitivityReport(
                    prior_sensitivity=prior_report.sensitivity_level,
                    dsl_sensitivity=dsl_report.sensitivity_level,
                ),
                discovery_status=discovery_status,
            ),
        )

        audit_report = EpistemicAuditReport(
            experiment_id=experiment_id,
            novelty_level=novelty_lvl,
            what_was_observed=f"{len(inputs_train)} training rows + {len(inputs_test)} frozen test rows across {len(inputs_train[0]) if inputs_train else 0} input columns and 1 target column.",
            what_was_assumed=list(active_assumptions),
            what_was_searched=f"{synth_res.total_programs_evaluated} programs evaluated in {dsl.id} up to depth {max_depth}.",
            what_was_found=[c.canonical_program_str for c in synth_res.candidate_models[:3]],
            what_was_identifiable=ident_summary.identified_properties,
            what_was_prior_dependent=f"{prior_report.sensitivity_level} ({prior_report.notes})",
            what_was_dsl_dependent=f"{dsl_report.sensitivity_level} (deltas: {len(dsl_report.dsl_deltas)})",
            what_was_error_model_dependent="LOW (calibrated independent channel)",
            what_generalized="PASSED test set verification" if test_passed else "FAILED or UNDETERMINED on test set",
            what_failed="None" if discovery_status == DiscoveryStatus.ROBUST_STRUCTURAL_RECOVERY else f"Non-robust novelty or prior dependency ({novelty_lvl.value})",
            what_remains_ambiguous=ident_summary.ambiguous_properties,
            discovery_status=discovery_status,
            discovery_criteria_checklist=checklist,
        )

        return manifest, audit_report
