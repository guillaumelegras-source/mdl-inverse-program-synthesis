from __future__ import annotations
import math
"""Representation Builders: Pure functional projection from Observation to Formal Spaces."""

from fractions import Fraction
from typing import Any, Optional, Sequence
from src.observation.models import Artifact, Observation, Reading, LacunaType
from src.typing.epistemic import EpistemicCategory, EpistemicValue
from src.representation.models import (
    ObservationDataset,
    RepresentationType,
    RepresentationGrid,
    MetrologicalUnit,
    TypedQuantity,
)


class RepresentationBuilder:
    """Factory and pipeline to build representations R1..R4 with full provenance."""

    @staticmethod
    def build(
        artifact: Artifact,
        repr_type: RepresentationType,
        version: str = "1.0",
        assumptions: Sequence[str] = (),
        use_most_probable: bool = True,
        **kwargs: Any,
    ) -> RepresentationGrid:
        """Project an artifact to the requested representation without modifying source data."""
        if repr_type == RepresentationType.R1_RAW_SYMBOLIC:
            return RepresentationBuilder.build_r1_symbolic(artifact, version, assumptions, use_most_probable)
        elif repr_type == RepresentationType.R2_NUMERICAL:
            return RepresentationBuilder.build_r2_numerical(artifact, version, assumptions, use_most_probable)
        elif repr_type == RepresentationType.R3_POSITIONAL:
            return RepresentationBuilder.build_r3_positional(artifact, version, assumptions, use_most_probable)
        elif repr_type == RepresentationType.R4_TYPED:
            column_units = kwargs.get("column_units", None)
            return RepresentationBuilder.build_r4_typed(
                artifact, version, assumptions, column_units=column_units, use_most_probable=use_most_probable
            )
        elif repr_type == RepresentationType.R5_FLOATING_EXPONENTIAL:
            return RepresentationBuilder.build_r5_floating(artifact, version, assumptions, use_most_probable)
        elif repr_type == RepresentationType.R6_RESIDUE_CONTINUED_FRACTION:
            return RepresentationBuilder.build_r6_residue_continued_fraction(artifact, version, assumptions, use_most_probable)
        else:
            raise ValueError(f"Unsupported representation type: {repr_type}")

    @staticmethod
    def build_r1_symbolic(
        artifact: Artifact,
        version: str = "1.0",
        assumptions: Sequence[str] = (),
        use_most_probable: bool = True,
    ) -> RepresentationGrid:
        """R1: Raw symbolic transliteration string per cell."""
        cells: dict[str, EpistemicValue[str]] = {}
        for obs in artifact.observations:
            key = f"L{obs.line}_C{obs.column}"
            reading = obs.most_probable_reading() if use_most_probable else obs.alternatives[0]
            val = EpistemicValue[str](
                value=reading.value_raw,
                category=EpistemicCategory.DERIVED,
                source_ids=(obs.id,),
                transformation_name="R1_raw_symbolic_projection",
                applied_assumptions=tuple(assumptions),
                confidence=reading.probability * obs.confidence,
                metadata={"lacuna": obs.lacuna.value, "reading_notes": reading.epigraphic_notes},
            )
            cells[key] = val

        return RepresentationGrid(
            representation_type=RepresentationType.R1_RAW_SYMBOLIC,
            artifact_id=artifact.id,
            version=version,
            applied_assumptions=tuple(assumptions),
            cells=cells,
            dimensions=(artifact.max_line(), artifact.max_column()),
        )

    @staticmethod
    def build_r2_numerical(
        artifact: Artifact,
        version: str = "1.0",
        assumptions: Sequence[str] = ("ASM-REP-001",),
        use_most_probable: bool = True,
    ) -> RepresentationGrid:
        """R2: Exact numerical rational value per cell (None if lacuna without numerical value)."""
        cells: dict[str, EpistemicValue[Optional[Fraction]]] = {}
        for obs in artifact.observations:
            key = f"L{obs.line}_C{obs.column}"
            reading = obs.most_probable_reading() if use_most_probable else obs.alternatives[0]
            val = EpistemicValue[Optional[Fraction]](
                value=reading.numerical_value,
                category=EpistemicCategory.DERIVED,
                source_ids=(obs.id,),
                transformation_name="R2_numerical_rational_projection",
                applied_assumptions=tuple(assumptions),
                confidence=reading.probability * obs.confidence,
                metadata={
                    "lacuna": obs.lacuna.value,
                    "raw_string": reading.value_raw,
                    "is_lacuna": obs.is_lacuna,
                },
            )
            cells[key] = val

        return RepresentationGrid(
            representation_type=RepresentationType.R2_NUMERICAL,
            artifact_id=artifact.id,
            version=version,
            applied_assumptions=tuple(assumptions),
            cells=cells,
            dimensions=(artifact.max_line(), artifact.max_column()),
        )

    @staticmethod
    def build_r3_positional(
        artifact: Artifact,
        version: str = "1.0",
        assumptions: Sequence[str] = ("ASM-REP-001", "ASM-REP-003"),
        use_most_probable: bool = True,
    ) -> RepresentationGrid:
        """R3: Explicit positional sexagesimal digit tuple per cell."""
        cells: dict[str, EpistemicValue[Optional[tuple[int, ...]]]] = {}
        for obs in artifact.observations:
            key = f"L{obs.line}_C{obs.column}"
            reading = obs.most_probable_reading() if use_most_probable else obs.alternatives[0]
            val = EpistemicValue[Optional[tuple[int, ...]]](
                value=reading.sexagesimal_digits,
                category=EpistemicCategory.DERIVED,
                source_ids=(obs.id,),
                transformation_name="R3_positional_sexagesimal_projection",
                applied_assumptions=tuple(assumptions),
                confidence=reading.probability * obs.confidence,
                metadata={"raw_string": reading.value_raw, "is_lacuna": obs.is_lacuna},
            )
            cells[key] = val

        return RepresentationGrid(
            representation_type=RepresentationType.R3_POSITIONAL,
            artifact_id=artifact.id,
            version=version,
            applied_assumptions=tuple(assumptions),
            cells=cells,
            dimensions=(artifact.max_line(), artifact.max_column()),
        )

    @staticmethod
    def build_r4_typed(
        artifact: Artifact,
        version: str = "1.0",
        assumptions: Sequence[str] = ("ASM-REP-001",),
        column_units: Optional[dict[int, MetrologicalUnit]] = None,
        use_most_probable: bool = True,
    ) -> RepresentationGrid:
        """R4: Metrologically typed quantity per cell."""
        col_map = column_units or {}
        cells: dict[str, EpistemicValue[TypedQuantity]] = {}
        for obs in artifact.observations:
            key = f"L{obs.line}_C{obs.column}"
            reading = obs.most_probable_reading() if use_most_probable else obs.alternatives[0]
            unit = col_map.get(obs.column, MetrologicalUnit.DIMENSIONLESS)
            typed_q = TypedQuantity(
                value=reading.numerical_value,
                unit=unit,
                raw_unit_name=reading.unit,
                is_unknown_or_lacuna=obs.is_lacuna or reading.numerical_value is None,
            )
            val = EpistemicValue[TypedQuantity](
                value=typed_q,
                category=EpistemicCategory.DERIVED,
                source_ids=(obs.id,),
                transformation_name="R4_typed_metrological_projection",
                applied_assumptions=tuple(assumptions),
                confidence=reading.probability * obs.confidence,
                metadata={"unit_dimension": unit.value},
            )
            cells[key] = val

        return RepresentationGrid(
            representation_type=RepresentationType.R4_TYPED,
            artifact_id=artifact.id,
            version=version,
            applied_assumptions=tuple(assumptions),
            cells=cells,
            dimensions=(artifact.max_line(), artifact.max_column()),
        )

    @staticmethod
    def build_r5_floating(
        artifact: Artifact,
        version: str = "1.0",
        assumptions: Sequence[str] = (),
        use_most_probable: bool = True,
    ) -> RepresentationGrid:
        """R5: Floating log-mantissa tuple (sign, log10_magnitude, normalized_mantissa)."""
        cells: dict[str, EpistemicValue[Optional[tuple[int, float, float]]]] = {}
        for obs in artifact.observations:
            key = f"L{obs.line}_C{obs.column}"
            if obs.lacuna == LacunaType.TOTAL_LACUNA:
                val = EpistemicValue[Optional[tuple[int, float, float]]](
                    value=None,
                    category=EpistemicCategory.DERIVED,
                    source_ids=(obs.id,),
                    transformation_name="R5_floating_log_projection",
                    applied_assumptions=tuple(assumptions),
                    confidence=0.0,
                    is_lacuna=True,
                )
            else:
                reading = obs.most_probable_reading() if use_most_probable else obs.alternatives[0]
                num = reading.numerical_value
                if num is not None and num != 0:
                    sign = 1 if num > 0 else -1
                    abs_val = float(abs(num))
                    log10_val = math.log10(abs_val)
                    exp_floor = math.floor(log10_val)
                    mantissa = abs_val / (10 ** exp_floor)
                    tup = (sign, round(log10_val, 6), round(mantissa, 6))
                elif num == 0:
                    tup = (0, 0.0, 0.0)
                else:
                    tup = None

                val = EpistemicValue[Optional[tuple[int, float, float]]](
                    value=tup,
                    category=EpistemicCategory.DERIVED,
                    source_ids=(obs.id,),
                    transformation_name="R5_floating_log_projection",
                    applied_assumptions=tuple(assumptions),
                    confidence=reading.probability * obs.confidence,
                    is_lacuna=(tup is None),
                )
            cells[key] = val

        return RepresentationGrid(
            representation_type=RepresentationType.R5_FLOATING_EXPONENTIAL,
            artifact_id=artifact.id,
            dimensions=(artifact.max_line(), artifact.max_column()),
            version=version,
            cells=cells,
        )

    @staticmethod
    def build_r6_residue_continued_fraction(
        artifact: Artifact,
        version: str = "1.0",
        assumptions: Sequence[str] = (),
        use_most_probable: bool = True,
    ) -> RepresentationGrid:
        """R6: Modular residue and continued fractions partial quotients tuple."""
        cells: dict[str, EpistemicValue[Optional[tuple[int, int, tuple[int, ...]]]]] = {}
        for obs in artifact.observations:
            key = f"L{obs.line}_C{obs.column}"
            if obs.lacuna == LacunaType.TOTAL_LACUNA:
                val = EpistemicValue[Optional[tuple[int, int, tuple[int, ...]]]](
                    value=None,
                    category=EpistemicCategory.DERIVED,
                    source_ids=(obs.id,),
                    transformation_name="R6_residue_continued_fraction_projection",
                    applied_assumptions=tuple(assumptions),
                    confidence=0.0,
                    is_lacuna=True,
                )
            else:
                reading = obs.most_probable_reading() if use_most_probable else obs.alternatives[0]
                num = reading.numerical_value
                if num is not None:
                    # Modular residues mod 60 and mod 7
                    p, q = num.numerator, num.denominator
                    res60 = int(p * pow(q, -1, 60)) % 60 if math.gcd(q, 60) == 1 else p % 60
                    res7 = int(p * pow(q, -1, 7)) % 7 if math.gcd(q, 7) == 1 else p % 7
                    
                    # Continued fractions expansion for up to 4 terms
                    cf_terms = []
                    rem_p, rem_q = abs(p), abs(q)
                    for _ in range(4):
                        if rem_q == 0:
                            break
                        a_k = rem_p // rem_q
                        cf_terms.append(a_k)
                        rem_p, rem_q = rem_q, rem_p % rem_q
                    
                    tup = (res60, res7, tuple(cf_terms))
                else:
                    tup = None

                val = EpistemicValue[Optional[tuple[int, int, tuple[int, ...]]]](
                    value=tup,
                    category=EpistemicCategory.DERIVED,
                    source_ids=(obs.id,),
                    transformation_name="R6_residue_continued_fraction_projection",
                    applied_assumptions=tuple(assumptions),
                    confidence=reading.probability * obs.confidence,
                    is_lacuna=(tup is None),
                )
            cells[key] = val

        return RepresentationGrid(
            representation_type=RepresentationType.R6_RESIDUE_CONTINUED_FRACTION,
            artifact_id=artifact.id,
            dimensions=(artifact.max_line(), artifact.max_column()),
            version=version,
            cells=cells,
        )