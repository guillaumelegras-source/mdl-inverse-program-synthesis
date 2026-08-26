"""Epistemic typing and immutable value containers.

This module enforces non-negotiable epistemic categories and guarantees that
observed historical data cannot be silently mutated, normalized in place,
or confused with derived, inferred, assumed, hypothesized, or predicted values.
"""

from __future__ import annotations
from enum import Enum
from typing import Any, Generic, Sequence, TypeVar, Optional
from datetime import datetime, timezone
from pydantic import BaseModel, ConfigDict, Field


class EpistemicCategory(str, Enum):
    """Epistemic category of a data point or structure."""
    OBSERVED = "OBSERVED"          # Directly from archaeological tablet or collation
    DERIVED = "DERIVED"            # Deterministically computed via a declared function
    ASSUMED = "ASSUMED"            # Explicit assumption from Assumptions Registry
    INFERRED = "INFERRED"          # Synthesized/reconstructed by inference engine
    HYPOTHESIZED = "HYPOTHESIZED"  # Postulated by an external historical model
    PREDICTED = "PREDICTED"        # Produced by model on train set and frozen before test


class HistoricalStatus(str, Enum):
    """Historical status of a primitive, assumption, or hypothesis."""
    NEUTRAL = "NEUTRAL"                        # Domain-general primitive or neutral assumption
    HISTORICALLY_ATTESTED = "HISTORICALLY_ATTESTED"  # Attested in Mesopotamian mathematical texts
    SPECULATIVE = "SPECULATIVE"                # Speculative hypothesis or specific modern interpretation


class EquivalenceType(str, Enum):
    """Types of equivalence between synthesized programs/models."""
    SYNTACTIC = "SYNTACTIC"          # Identical ASTs up to canonical register renaming
    OBSERVATIONAL = "OBSERVATIONAL"  # Identical outputs on the observed domain
    FUNCTIONAL = "FUNCTIONAL"        # Identical outputs on total mathematical domain
    STRUCTURAL = "STRUCTURAL"        # Isomorphic causal dependency DAGs


class IdentifiabilityStatus(str, Enum):
    """Identifiability status of a property Phi across competing candidate models."""
    IDENTIFIED = "IDENTIFIED"        # Constant across all credible models (posterior > threshold)
    AMBIGUOUS = "AMBIGUOUS"          # Finite number of distinct competing values
    UNIDENTIFIABLE = "UNIDENTIFIABLE" # Posterior entropy approx equal to prior entropy


class DiscoveryStatus(str, Enum):
    """Epistemic evaluation of an inferred structural discovery claim."""
    ROBUST_STRUCTURAL_RECOVERY = "ROBUST_STRUCTURAL_RECOVERY"
    PARTIAL_STRUCTURAL_DISCOVERY = "PARTIAL_STRUCTURAL_DISCOVERY"
    PRIOR_DEPENDENT = "PRIOR_DEPENDENT"
    DSL_DEPENDENT = "DSL_DEPENDENT"
    ERROR_MODEL_DEPENDENT = "ERROR_MODEL_DEPENDENT"
    REPRESENTATION_DEPENDENT = "REPRESENTATION_DEPENDENT"
    NULL_MODEL_PREFERRED = "NULL_MODEL_PREFERRED"
    NOT_ESTABLISHED = "NOT_ESTABLISHED"


T = TypeVar("T")


class EpistemicValue(BaseModel, Generic[T]):
    """An immutable container binding a payload to its epistemic category and provenance audit trail."""
    model_config = ConfigDict(frozen=True, arbitrary_types_allowed=True)

    value: T
    category: EpistemicCategory
    source_ids: tuple[str, ...] = Field(default_factory=tuple)
    transformation_name: Optional[str] = None
    applied_assumptions: tuple[str, ...] = Field(default_factory=tuple)
    confidence: float = Field(default=1.0, ge=0.0, le=1.0)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    software_version: str = "0.1.0"
    metadata: dict[str, Any] = Field(default_factory=dict)

    @classmethod
    def observed(
        cls,
        value: T,
        source_id: str,
        confidence: float = 1.0,
        metadata: Optional[dict[str, Any]] = None,
    ) -> EpistemicValue[T]:
        """Create an immutable OBSERVED value."""
        return cls(
            value=value,
            category=EpistemicCategory.OBSERVED,
            source_ids=(source_id,),
            confidence=confidence,
            metadata=metadata or {},
        )

    def derive(
        self,
        new_value: Any,
        transformation_name: str,
        assumptions: Sequence[str] = (),
        confidence: Optional[float] = None,
    ) -> EpistemicValue[Any]:
        """Derive a new value deterministically from this epistemic value."""
        return EpistemicValue(
            value=new_value,
            category=EpistemicCategory.DERIVED,
            source_ids=self.source_ids,
            transformation_name=transformation_name,
            applied_assumptions=tuple(set(self.applied_assumptions + tuple(assumptions))),
            confidence=self.confidence if confidence is None else confidence,
            metadata={"parent_category": self.category.value, **self.metadata},
        )

    @classmethod
    def inferred(
        cls,
        value: T,
        source_ids: Sequence[str],
        transformation_name: str,
        assumptions: Sequence[str] = (),
        confidence: float = 1.0,
        metadata: Optional[dict[str, Any]] = None,
    ) -> EpistemicValue[T]:
        """Create an INFERRED value with full audit trail."""
        return cls(
            value=value,
            category=EpistemicCategory.INFERRED,
            source_ids=tuple(source_ids),
            transformation_name=transformation_name,
            applied_assumptions=tuple(assumptions),
            confidence=confidence,
            metadata=metadata or {},
        )
