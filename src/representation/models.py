"""Representation Layer: Decoupled projections of observations into formal spaces.

Defines R1 (raw symbolic), R2 (numerical rational), R3 (positional sexagesimal),
and R4 (typed/metrological) representations with full audit provenance.
"""

from __future__ import annotations
from enum import Enum
from typing import Any, Callable, Optional, Sequence
from fractions import Fraction
from pydantic import BaseModel, ConfigDict, Field
from src.observation.models import Artifact, Observation, Reading, LacunaType
from src.typing.epistemic import EpistemicCategory, EpistemicValue


class RepresentationType(str, Enum):
    """Standard representation formats."""
    R1_RAW_SYMBOLIC = "R1_RAW_SYMBOLIC"                # Raw transliteration tokens / sign glyphs
    R2_NUMERICAL = "R2_NUMERICAL"                      # Exact rational / integer values
    R3_POSITIONAL = "R3_POSITIONAL"                    # Explicit sexagesimal positional tuples
    R4_TYPED = "R4_TYPED"                              # Metrologically/semantically typed quantities
    R5_FLOATING_EXPONENTIAL = "R5_FLOATING_EXPONENTIAL"# Logarithmic / floating mantissa-exponent tuple
    R6_RESIDUE_CONTINUED_FRACTION = "R6_RESIDUE_CONTINUED_FRACTION" # Modular residue and continued fractions


class MetrologicalUnit(str, Enum):
    """Babylonian metrological dimension types."""
    DIMENSIONLESS = "DIMENSIONLESS"  # Pure ratio (e.g. diagonal / side, reciprocal pairs)
    LENGTH = "LENGTH"                # nindan, kùš, šu-si
    AREA = "AREA"                    # sar, iku, bur
    VOLUME = "VOLUME"                # sar (volume), gin
    CAPACITY = "CAPACITY"            # sila, ban, bariga, gur
    WEIGHT = "WEIGHT"                # se, gin, mana, gun


class TypedQuantity(BaseModel):
    """A numerical quantity annotated with metrological unit and dimensional role."""
    model_config = ConfigDict(frozen=True)

    value: Optional[Fraction]
    unit: MetrologicalUnit
    raw_unit_name: Optional[str] = None
    is_unknown_or_lacuna: bool = False


class ObservationDataset(BaseModel):
    """Read-only collection of artifacts representing the experimental dataset."""
    model_config = ConfigDict(frozen=True)

    id: str
    name: str
    artifacts: tuple[Artifact, ...]
    version: str = "1.0"
    metadata: dict[str, Any] = Field(default_factory=dict)

    @classmethod
    def from_single_artifact(cls, artifact: Artifact) -> ObservationDataset:
        return cls(
            id=f"DS_{artifact.id}",
            name=f"Dataset from {artifact.name}",
            artifacts=(artifact,),
        )

    def get_artifact(self, artifact_id: str) -> Optional[Artifact]:
        for art in self.artifacts:
            if art.id == artifact_id:
                return art
        return None


class RepresentationGrid(BaseModel):
    """A 2D structured representation of an artifact with cell-level provenance."""
    model_config = ConfigDict(frozen=True)

    representation_type: RepresentationType
    artifact_id: str
    version: str = "1.0"
    applied_assumptions: tuple[str, ...] = Field(default_factory=tuple)
    # Grid indexed by (line, column) -> EpistemicValue
    cells: dict[str, EpistemicValue[Any]] = Field(
        description="Keys are formatted as 'L{line}_C{col}'"
    )
    dimensions: tuple[int, int] = Field(description="(max_line, max_column)")
    metadata: dict[str, Any] = Field(default_factory=dict)

    def get_cell(self, line: int, column: int) -> Optional[EpistemicValue[Any]]:
        return self.cells.get(f"L{line}_C{column}")

    def get_matrix_values(self) -> list[list[Any]]:
        """Extract raw values as a 2D matrix (1-indexed converted to 0-indexed list)."""
        max_r, max_c = self.dimensions
        matrix: list[list[Any]] = []
        for r in range(1, max_r + 1):
            row_vals: list[Any] = []
            for c in range(1, max_c + 1):
                cell = self.get_cell(r, c)
                row_vals.append(cell.value if cell is not None else None)
            matrix.append(row_vals)
        return matrix
