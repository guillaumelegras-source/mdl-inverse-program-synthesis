"""Tests for experiment manifest schema, serialization, and validation."""

import json
from src.typing import (
    ExperimentManifest,
    DatasetManifest,
    RepresentationManifest,
    DSLManifest,
    ErrorModelManifest,
    PriorManifest,
    SearchEngineManifest,
    CandidateModelRecord,
    DiscoveryStatus,
    EquivalenceType,
    HistoricalStatus,
    AssumptionManifestEntry,
    ExperimentResults,
)


def test_experiment_manifest_serialization():
    """Verify full experiment manifest construction and JSON serialization."""
    manifest = ExperimentManifest(
        experiment_id="E00_baseline_specification",
        assumptions=[
            AssumptionManifestEntry(
                id="ASM-REP-001",
                status=HistoricalStatus.HISTORICALLY_ATTESTED,
                description="Floating sexagesimal values",
                complexity_penalty_bits=0.0,
            )
        ],
        dataset=DatasetManifest(
            name="synthetic_pairs",
            version="1.0",
            num_samples=10,
        ),
        representation=RepresentationManifest(
            type="R2_numerical_exact",
            version="1.0",
        ),
        dsl=DSLManifest(
            id="DSL_0_minimal",
            version="1.0",
            allowed_primitives=["ADD", "SUB", "MUL", "RECIPROCAL"],
        ),
        error_model=ErrorModelManifest(
            id="ERR_null",
            version="1.0",
        ),
        prior=PriorManifest(
            id="PRIOR_neutral_exponential",
            version="1.0",
        ),
        search_engine=SearchEngineManifest(
            algorithm="enumerative_synthesis",
            max_depth=3,
        ),
        results=ExperimentResults(
            candidate_models=[
                CandidateModelRecord(
                    model_id="M_001",
                    ast_string="MUL(x, y)",
                    posterior_score=0.9,
                    mdl_cost_bits=24.0,
                    syntactic_size=3,
                )
            ],
            discovery_status=DiscoveryStatus.ROBUST_STRUCTURAL_RECOVERY,
        ),
    )

    json_str = manifest.model_dump_json(indent=2)
    assert "E00_baseline_specification" in json_str
    assert "ASM-REP-001" in json_str
    
    # Reload and test equality
    reloaded = ExperimentManifest.model_validate_json(json_str)
    assert reloaded.experiment_id == manifest.experiment_id
    assert reloaded.results is not None
    assert reloaded.results.discovery_status == DiscoveryStatus.ROBUST_STRUCTURAL_RECOVERY
