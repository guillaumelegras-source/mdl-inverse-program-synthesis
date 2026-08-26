"""Latent state models representing unwritten intermediate computation steps."""

from __future__ import annotations
from typing import Any, Optional, Sequence
from fractions import Fraction
from pydantic import BaseModel, ConfigDict, Field


class LatentStep(BaseModel):
    """An intermediate latent state produced during protocol execution."""
    model_config = ConfigDict(frozen=True, arbitrary_types_allowed=True)

    step_index: int
    operation_name: str
    inputs: tuple[Any, ...]
    output_value: Any
    is_engraved_on_tablet: bool = False
    notes: Optional[str] = None


class ExecutionTrace(BaseModel):
    """Complete execution trace of a protocol on a single input row."""
    model_config = ConfigDict(frozen=True, arbitrary_types_allowed=True)

    inputs: tuple[Any, ...]
    latent_steps: tuple[LatentStep, ...]
    final_output: Any

    @property
    def latent_values(self) -> list[Any]:
        return [step.output_value for step in self.latent_steps if not step.is_engraved_on_tablet]
