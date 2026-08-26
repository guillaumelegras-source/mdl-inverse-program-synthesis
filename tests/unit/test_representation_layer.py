"""Tests for Phase 2 & 3: Representation Layer & Provenance Audit Trail."""

from fractions import Fraction
import pytest
from src.observation import create_uncertainty_test_artifact
from src.typing.epistemic import EpistemicCategory
from src.representation import (
    RepresentationType,
    RepresentationBuilder,
    ObservationDataset,
    MetrologicalUnit,
    TypedQuantity,
)


def test_representation_projections_and_inequality():
    """Verify R1..R4 projections and ensure R_i(D) != D conceptually and structurally."""
    artifact = create_uncertainty_test_artifact()
    dataset = ObservationDataset.from_single_artifact(artifact)

    r1 = RepresentationBuilder.build(artifact, RepresentationType.R1_RAW_SYMBOLIC)
    r2 = RepresentationBuilder.build(artifact, RepresentationType.R2_NUMERICAL)
    r3 = RepresentationBuilder.build(artifact, RepresentationType.R3_POSITIONAL)
    r4 = RepresentationBuilder.build(
        artifact,
        RepresentationType.R4_TYPED,
        column_units={1: MetrologicalUnit.LENGTH, 2: MetrologicalUnit.AREA},
    )

    # 1. Verification of structural and conceptual divergence: R_i(D) != D
    assert r1.representation_type == RepresentationType.R1_RAW_SYMBOLIC
    assert r2.representation_type == RepresentationType.R2_NUMERICAL
    assert r3.representation_type == RepresentationType.R3_POSITIONAL
    assert r4.representation_type == RepresentationType.R4_TYPED

    # Source dataset remains pure and unchanged
    assert len(dataset.artifacts[0].observations) == 5

    # 2. R1 cell checks (Raw strings)
    cell_r1_11 = r1.get_cell(1, 1)
    assert cell_r1_11 is not None
    assert cell_r1_11.value == "30"
    assert cell_r1_11.category == EpistemicCategory.DERIVED

    # 3. R2 cell checks (Exact numerical rationals)
    cell_r2_11 = r2.get_cell(1, 1)
    assert cell_r2_11 is not None
    assert cell_r2_11.value == Fraction(30, 1)
    
    # Lacuna in R2 yields None for value
    cell_r2_21 = r2.get_cell(2, 1)
    assert cell_r2_21 is not None
    assert cell_r2_21.value is None
    assert cell_r2_21.metadata["is_lacuna"] is True

    # 4. R3 cell checks (Positional tuples)
    cell_r3_11 = r3.get_cell(1, 1)
    assert cell_r3_11 is not None
    assert cell_r3_11.value == (30,)

    cell_r3_31 = r3.get_cell(3, 1)
    assert cell_r3_31 is not None
    assert cell_r3_31.value == (1, 20)

    # 5. R4 cell checks (Typed quantities)
    cell_r4_11 = r4.get_cell(1, 1)
    assert cell_r4_11 is not None
    assert isinstance(cell_r4_11.value, TypedQuantity)
    assert cell_r4_11.value.value == Fraction(30, 1)
    assert cell_r4_11.value.unit == MetrologicalUnit.LENGTH

    cell_r4_12 = r4.get_cell(1, 2)
    assert cell_r4_12 is not None
    assert cell_r4_12.value.unit == MetrologicalUnit.AREA


def test_provenance_audit_trail_from_derived_to_observed():
    """Verify that every derived value in a Representation can be traced back to its raw Observation."""
    artifact = create_uncertainty_test_artifact()
    r2 = RepresentationBuilder.build_r2_numerical(artifact, assumptions=["ASM-REP-001"])

    for line in range(1, artifact.max_line() + 1):
        for col in range(1, artifact.max_column() + 1):
            cell = r2.get_cell(line, col)
            if cell is not None:
                # 1. Epistemic category is strictly DERIVED
                assert cell.category == EpistemicCategory.DERIVED
                
                # 2. Source IDs must match the original observation ID
                obs = artifact.get_cell(line, col)
                assert obs is not None
                assert obs.id in cell.source_ids
                
                # 3. Transformation and assumptions are explicitly registered
                assert cell.transformation_name == "R2_numerical_rational_projection"
                assert "ASM-REP-001" in cell.applied_assumptions
                assert cell.created_at is not None
                assert cell.software_version == "0.1.0"


def test_matrix_values_extraction():
    """Verify conversion of representation grid to 2D matrix."""
    artifact = create_uncertainty_test_artifact()
    r2 = RepresentationBuilder.build_r2_numerical(artifact)
    
    matrix = r2.get_matrix_values()
    assert len(matrix) == 3  # 3 lines
    assert len(matrix[0]) == 2  # 2 columns

    # Line 1: [Fraction(30, 1), Fraction(7, 1)]
    assert matrix[0][0] == Fraction(30, 1)
    assert matrix[0][1] == Fraction(7, 1)

    # Line 2: [None (lacuna), Fraction(20, 1)]
    assert matrix[1][0] is None
    assert matrix[1][1] == Fraction(20, 1)
