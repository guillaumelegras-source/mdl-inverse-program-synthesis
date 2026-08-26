"""Tests for Phase 1 observation model and uncertainty preservation."""

from fractions import Fraction
import pytest
from pydantic import ValidationError
from src.observation import (
    Artifact,
    Observation,
    Reading,
    LacunaType,
    ScribalCorrectionType,
    create_uncertainty_test_artifact,
)


def test_synthetic_corpus_preserves_all_five_epistemic_scenarios():
    """Verify that the artificial corpus contains all 5 required epistemic scenarios:
    - Certain reading
    - Ambiguous reading
    - Total/partial lacuna
    - Scribal correction
    - Uncertain sexagesimal scale
    """
    artifact = create_uncertainty_test_artifact()
    
    assert artifact.id == "ART_SYNTH_UNCERTAINTY_01"
    assert len(artifact.observations) == 5
    assert artifact.count_lacunae() == 2  # L1_C2 (partial) and L2_C1 (total)
    assert artifact.count_ambiguities() == 3  # L1_C2, L2_C2, L3_C1
    assert artifact.count_corrections() == 1  # L2_C2

    # 1. Certain reading at (1, 1)
    c11 = artifact.get_cell(line=1, column=1)
    assert c11 is not None
    assert not c11.is_ambiguous
    assert not c11.is_lacuna
    assert c11.alternatives[0].numerical_value == Fraction(30, 1)

    # 2. Epigraphically ambiguous reading at (1, 2)
    c12 = artifact.get_cell(line=1, column=2)
    assert c12 is not None
    assert c12.is_ambiguous
    assert len(c12.alternatives) == 2
    assert c12.alternatives[0].value_raw == "7"
    assert c12.alternatives[0].probability == 0.75
    assert c12.alternatives[1].value_raw == "8"
    assert c12.alternatives[1].probability == 0.25
    assert c12.most_probable_reading().value_raw == "7"

    # 3. Total lacuna at (2, 1) - must NOT inject default 0 or guess
    c21 = artifact.get_cell(line=2, column=1)
    assert c21 is not None
    assert c21.is_lacuna
    assert c21.lacuna == LacunaType.TOTAL_LACUNA
    assert c21.alternatives[0].numerical_value is None
    assert c21.confidence == 0.0

    # 4. Scribal correction at (2, 2)
    c22 = artifact.get_cell(line=2, column=2)
    assert c22 is not None
    assert c22.has_correction
    assert c22.correction == ScribalCorrectionType.OVERWRITTEN
    assert c22.most_probable_reading().numerical_value == Fraction(20, 1)
    assert c22.alternatives[1].numerical_value == Fraction(15, 1)

    # 5. Sexagesimal order-of-magnitude ambiguity at (3, 1)
    c31 = artifact.get_cell(line=3, column=1)
    assert c31 is not None
    assert c31.is_ambiguous
    assert len(c31.alternatives) == 3
    num_values = [r.numerical_value for r in c31.alternatives]
    assert Fraction(80, 1) in num_values
    assert Fraction(4, 3) in num_values
    assert Fraction(4800, 1) in num_values


def test_observation_immutability():
    """Verify that Observation and Reading objects are strictly immutable."""
    obs = Observation(
        id="OBS_TEST",
        line=1,
        column=1,
        alternatives=(
            Reading(value_raw="15", numerical_value=Fraction(15, 1), probability=1.0),
        ),
    )
    
    with pytest.raises(ValidationError):
        obs.line = 2  # type: ignore

    with pytest.raises(ValidationError):
        obs.alternatives = ()  # type: ignore


def test_observation_validation():
    """Verify that invalid observations fail validation."""
    # Empty alternatives must fail
    with pytest.raises(ValidationError):
        Observation(
            id="OBS_INVALID",
            line=1,
            column=1,
            alternatives=(),
        )

    # Zero probability sum must fail
    with pytest.raises(ValidationError):
        Observation(
            id="OBS_INVALID",
            line=1,
            column=1,
            alternatives=(
                Reading(value_raw="0", probability=0.0),
            ),
        )


def test_artifact_grid_querying():
    """Verify grid querying methods (get_row, get_column, max_line, max_column)."""
    artifact = create_uncertainty_test_artifact()
    
    row1 = artifact.get_row(line=1)
    assert len(row1) == 2
    assert [o.column for o in row1] == [1, 2]

    col1 = artifact.get_column(column=1)
    assert len(col1) == 3
    assert [o.line for o in col1] == [1, 2, 3]

    assert artifact.max_line() == 3
    assert artifact.max_column() == 2
