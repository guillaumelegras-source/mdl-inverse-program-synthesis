"""Experiment manifest and reproducibility data structures."""

from __future__ import annotations
from typing import Any, Optional
from datetime import datetime, timezone
from pydantic import BaseModel, ConfigDict, Field
from src.typing.epistemic import (
    HistoricalStatus,
    EquivalenceType,
    IdentifiabilityStatus,
    DiscoveryStatus,
)


class AssumptionManifestEntry(BaseModel):
    """An explicit assumption used in an experiment."""
    id: str
    status: HistoricalStatus
    description: Optional[str] = None
    complexity_penalty_bits: float = 0.0


class DatasetSplitManifest(BaseModel):
    """Dataset split definition."""
    train_ratio: float = 0.7
    validation_ratio: float = 0.15
    test_ratio: float = 0.15


class DatasetManifest(BaseModel):
    """Dataset specification used in experiment."""
    name: str
    version: str
    generator_hidden_id: Optional[str] = None
    num_samples: int
    split: DatasetSplitManifest = Field(default_factory=DatasetSplitManifest)


class RepresentationManifest(BaseModel):
    """Representation specification used in experiment."""
    type: str
    version: str
    parameters: dict[str, Any] = Field(default_factory=dict)


class DSLManifest(BaseModel):
    """DSL specification used in experiment."""
    id: str
    version: str
    allowed_primitives: list[str]


class ErrorModelManifest(BaseModel):
    """Error model specification used in experiment."""
    id: str
    version: str
    parameters: dict[str, Any] = Field(default_factory=dict)


class PriorManifest(BaseModel):
    """Bayesian prior specification used in experiment."""
    id: str
    version: str
    parameters: dict[str, Any] = Field(default_factory=dict)


class SearchEngineManifest(BaseModel):
    """Search engine specification used in experiment."""
    algorithm: str
    max_depth: Optional[int] = None
    max_programs_evaluated: Optional[int] = None
    timeout_seconds: Optional[float] = None
    hyperparameters: dict[str, Any] = Field(default_factory=dict)


class CandidateModelRecord(BaseModel):
    """Record of a candidate program synthesized during inference."""
    model_id: str
    ast_string: str
    posterior_score: float
    mdl_cost_bits: float
    syntactic_size: int
    log_likelihood: Optional[float] = None
    prior_score: Optional[float] = None


class EquivalenceClassRecord(BaseModel):
    """Equivalence class grouping observational or functional duplicates."""
    class_id: str
    models: list[str]
    equivalence_type: EquivalenceType
    diverges_out_of_sample: bool = False


class NullModelComparisonRecord(BaseModel):
    """Comparison of synthesized candidates against non-computational M0 baseline."""
    m0_score: float
    bayes_factor_vs_m0: float
    passed_null_test: bool
    details: dict[str, Any] = Field(default_factory=dict)


class IdentifiabilityReport(BaseModel):
    """Classification of computational properties by identifiability."""
    identified_properties: list[str] = Field(default_factory=list)
    ambiguous_properties: list[str] = Field(default_factory=list)
    unidentifiable_properties: list[str] = Field(default_factory=list)


class SensitivityReport(BaseModel):
    """Robustness and sensitivity metrics across dimensions."""
    prior_sensitivity: str = "LOW"
    dsl_sensitivity: str = "LOW"
    error_model_sensitivity: str = "LOW"
    representation_sensitivity: str = "LOW"
    algorithm_sensitivity: str = "LOW"


class ExperimentResults(BaseModel):
    """Consolidated results container for an experiment."""
    candidate_models: list[CandidateModelRecord] = Field(default_factory=list)
    observational_equivalence: list[EquivalenceClassRecord] = Field(default_factory=list)
    null_model_comparison: Optional[NullModelComparisonRecord] = None
    identifiability: IdentifiabilityReport = Field(default_factory=IdentifiabilityReport)
    sensitivity: SensitivityReport = Field(default_factory=SensitivityReport)
    discovery_status: DiscoveryStatus = DiscoveryStatus.NOT_ESTABLISHED
    historical_claim: str = "NOT_EVALUATED"


class ExperimentManifest(BaseModel):
    """Reproducible experiment manifest schema."""
    model_config = ConfigDict(frozen=True)

    experiment_id: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    laboratory_version: str = "0.1.0"
    git_commit: Optional[str] = None
    random_seed: int = 42
    assumptions: list[AssumptionManifestEntry] = Field(default_factory=list)
    dataset: DatasetManifest
    representation: RepresentationManifest
    dsl: DSLManifest
    error_model: ErrorModelManifest
    prior: PriorManifest
    search_engine: SearchEngineManifest
    results: Optional[ExperimentResults] = None
