"""Observation models representing cuneiform archaeological artefacts.

This module provides data structures to represent tablets, lines, cells,
readings, ambiguities, lacunae, and scribal corrections with zero data loss
and complete epistemic fidelity to the physical artefacts.
"""

from __future__ import annotations
from enum import Enum
from typing import Any, Optional, Sequence
from fractions import Fraction
from pydantic import BaseModel, ConfigDict, Field, model_validator


class LacunaType(str, Enum):
    """Physical conservation state of the clay surface."""
    NONE = "NONE"                     # Intact surface, sign clearly legible
    PARTIAL_DAMAGE = "PARTIAL_DAMAGE" # Partially broken/chipped sign with visible traces
    TOTAL_LACUNA = "TOTAL_LACUNA"     # Complete break, sign entirely destroyed
    SURFACE_ABRADED = "SURFACE_ABRADED" # Surface worn, traces faint or eroded


class ScribalCorrectionType(str, Enum):
    """Physical scribal alterations visible on the clay."""
    NONE = "NONE"                             # No scribal correction
    ERASURE = "ERASURE"                       # Traces of clay smoothed over (erased)
    OVERWRITTEN = "OVERWRITTEN"               # Sign engraved on top of a previous sign
    SUB_LINEAR_ADDITION = "SUB_LINEAR_ADDITION" # Sign inserted above/below the line
    GLOSS = "GLOSS"                           # Explanatory scribal marginal gloss


class Reading(BaseModel):
    """An epigraphic reading alternative for an observed sign or numerical entry."""
    model_config = ConfigDict(frozen=True)

    value_raw: str = Field(description="Raw transliteration string or cuneiform Unicode")
    numerical_value: Optional[Fraction] = Field(
        default=None,
        description="Exact rational or integer numerical interpretation if applicable",
    )
    sexagesimal_digits: Optional[tuple[int, ...]] = Field(
        default=None,
        description="Explicit sexagesimal digits tuple, e.g. (1, 30) for 1,30",
    )
    unit: Optional[str] = Field(
        default=None,
        description="Metrological unit if explicitly attached (e.g. nindan, sar, gin)",
    )
    probability: float = Field(
        default=1.0,
        ge=0.0,
        le=1.0,
        description="Epigraphic confidence / posterior probability of this reading",
    )
    epigraphic_notes: Optional[str] = Field(
        default=None,
        description="Notes on sign morphology, collation, or damaged strokes",
    )


class Observation(BaseModel):
    """An elementary observation entry on a tablet (line, position/column, cell)."""
    model_config = ConfigDict(frozen=True)

    id: str = Field(description="Unique identifier (e.g. ART01_O_L1_C2)")
    line: int = Field(ge=1, description="Line number (1-indexed)")
    column: int = Field(ge=1, description="Column or position index (1-indexed)")
    surface: str = Field(default="obverse", description="obverse, reverse, top_edge, etc.")
    alternatives: tuple[Reading, ...] = Field(
        description="Non-empty sequence of alternative readings for this cell"
    )
    lacuna: LacunaType = Field(default=LacunaType.NONE)
    correction: ScribalCorrectionType = Field(default=ScribalCorrectionType.NONE)
    confidence: float = Field(
        default=1.0,
        ge=0.0,
        le=1.0,
        description="Overall epigraphical certainty of the cell observation",
    )
    metadata: dict[str, Any] = Field(default_factory=dict)

    @model_validator(mode="after")
    def validate_alternatives(self) -> Observation:
        if not self.alternatives:
            raise ValueError(f"Observation {self.id} must have at least one Reading alternative.")
        total_prob = sum(alt.probability for alt in self.alternatives)
        if total_prob <= 0.0:
            raise ValueError(f"Observation {self.id} alternative probabilities must sum to > 0.")
        return self

    @property
    def is_ambiguous(self) -> bool:
        """True if there are multiple competing readings."""
        return len(self.alternatives) > 1

    @property
    def is_lacuna(self) -> bool:
        """True if cell suffers from partial or total damage."""
        return self.lacuna != LacunaType.NONE

    @property
    def has_correction(self) -> bool:
        """True if the scribe made a physical correction on clay."""
        return self.correction != ScribalCorrectionType.NONE

    def most_probable_reading(self) -> Reading:
        """Return the reading with highest epigraphic probability without discarding alternatives."""
        return max(self.alternatives, key=lambda r: r.probability)

    def normalized_probabilities(self) -> dict[Reading, float]:
        """Return normalized probability distribution over readings."""
        total = sum(r.probability for r in self.alternatives)
        return {r: r.probability / total for r in self.alternatives}


class Artifact(BaseModel):
    """An archaeological cuneiform tablet comprising structured observations."""
    model_config = ConfigDict(frozen=True)

    id: str = Field(description="Canonical artifact ID (e.g. P322, BM13901, YBC4652)")
    name: str = Field(description="Descriptive or museum name")
    source: str = Field(description="Publication reference or CDLI accession number")
    provenance: str = Field(default="UNKNOWN", description="Archaeological provenance")
    dating: str = Field(default="Old Babylonian (c. 1800-1600 BCE)")
    genre: str = Field(default="mathematical_table", description="Document genre")
    image_reference: Optional[str] = Field(default=None, description="Image URI or plate reference")
    observations: tuple[Observation, ...] = Field(default_factory=tuple)
    metadata: dict[str, Any] = Field(default_factory=dict)

    def get_cell(self, line: int, column: int, surface: str = "obverse") -> Optional[Observation]:
        """Find observation at specific line and column."""
        for obs in self.observations:
            if obs.line == line and obs.column == column and obs.surface == surface:
                return obs
        return None

    def get_row(self, line: int, surface: str = "obverse") -> list[Observation]:
        """Return all observations in a line, sorted by column."""
        row = [obs for obs in self.observations if obs.line == line and obs.surface == surface]
        return sorted(row, key=lambda o: o.column)

    def get_column(self, column: int, surface: str = "obverse") -> list[Observation]:
        """Return all observations in a column, sorted by line."""
        col = [obs for obs in self.observations if obs.column == column and obs.surface == surface]
        return sorted(col, key=lambda o: o.line)

    def max_line(self, surface: str = "obverse") -> int:
        """Max line index."""
        lines = [obs.line for obs in self.observations if obs.surface == surface]
        return max(lines) if lines else 0

    def max_column(self, surface: str = "obverse") -> int:
        """Max column index."""
        cols = [obs.column for obs in self.observations if obs.surface == surface]
        return max(cols) if cols else 0

    def count_lacunae(self) -> int:
        """Count observations with lacunae."""
        return sum(1 for obs in self.observations if obs.is_lacuna)

    def count_ambiguities(self) -> int:
        """Count observations with multiple competing readings."""
        return sum(1 for obs in self.observations if obs.is_ambiguous)

    def count_corrections(self) -> int:
        """Count observations with scribal corrections."""
        return sum(1 for obs in self.observations if obs.has_correction)
