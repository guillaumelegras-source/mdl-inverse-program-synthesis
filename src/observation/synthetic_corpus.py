"""Synthetic controlled observation corpus for testing uncertainty preservation."""

from fractions import Fraction
from src.observation.models import (
    Artifact,
    Observation,
    Reading,
    LacunaType,
    ScribalCorrectionType,
)


def create_uncertainty_test_artifact() -> Artifact:
    """Create a synthetic test tablet exhibiting all 5 required epistemic scenarios:
    1. Certain reading (unambiguous value)
    2. Ambiguous reading (two competing sign/number readings with probabilities)
    3. Physical lacuna (total and partial breaks)
    4. Scribal correction (overwritten / erased sign)
    5. Uncertain number (floating sexagesimal order-of-magnitude ambiguity)
    """
    observations = [
        # Cell (1, 1): Certain reading
        Observation(
            id="TEST_ART_L1_C1",
            line=1,
            column=1,
            alternatives=(
                Reading(
                    value_raw="30",
                    numerical_value=Fraction(30, 1),
                    sexagesimal_digits=(30,),
                    probability=1.0,
                ),
            ),
            lacuna=LacunaType.NONE,
            correction=ScribalCorrectionType.NONE,
            confidence=1.0,
        ),
        # Cell (1, 2): Epigraphically ambiguous reading (7 vs 8)
        Observation(
            id="TEST_ART_L1_C2",
            line=1,
            column=2,
            alternatives=(
                Reading(
                    value_raw="7",
                    numerical_value=Fraction(7, 1),
                    sexagesimal_digits=(7,),
                    probability=0.75,
                    epigraphic_notes="Wedge stroke partially obscured",
                ),
                Reading(
                    value_raw="8",
                    numerical_value=Fraction(8, 1),
                    sexagesimal_digits=(8,),
                    probability=0.25,
                    epigraphic_notes="Possible 8 with faint lower vertical wedge",
                ),
            ),
            lacuna=LacunaType.PARTIAL_DAMAGE,
            correction=ScribalCorrectionType.NONE,
            confidence=0.85,
        ),
        # Cell (2, 1): Total physical lacuna (broken tablet corner)
        Observation(
            id="TEST_ART_L2_C1",
            line=2,
            column=1,
            alternatives=(
                Reading(
                    value_raw="[...]",
                    numerical_value=None,
                    sexagesimal_digits=None,
                    probability=1.0,
                    epigraphic_notes="Entire corner broken off; no sign visible",
                ),
            ),
            lacuna=LacunaType.TOTAL_LACUNA,
            correction=ScribalCorrectionType.NONE,
            confidence=0.0,
        ),
        # Cell (2, 2): Scribal correction (erasure + overwritten sign)
        Observation(
            id="TEST_ART_L2_C2",
            line=2,
            column=2,
            alternatives=(
                Reading(
                    value_raw="20",
                    numerical_value=Fraction(20, 1),
                    sexagesimal_digits=(20,),
                    probability=0.90,
                    epigraphic_notes="Engraved firmly over erased sign",
                ),
                Reading(
                    value_raw="15",
                    numerical_value=Fraction(15, 1),
                    sexagesimal_digits=(15,),
                    probability=0.10,
                    epigraphic_notes="Underlying erased sign faintly visible under raking light",
                ),
            ),
            lacuna=LacunaType.NONE,
            correction=ScribalCorrectionType.OVERWRITTEN,
            confidence=0.95,
            metadata={"underlying_erased_sign": "15"},
        ),
        # Cell (3, 1): Floating sexagesimal ambiguity (1,20 = 80 vs 1,20 = 4/3 vs 1,20 = 4800)
        Observation(
            id="TEST_ART_L3_C1",
            line=3,
            column=1,
            alternatives=(
                Reading(
                    value_raw="1,20",
                    numerical_value=Fraction(80, 1),
                    sexagesimal_digits=(1, 20),
                    probability=0.60,
                    epigraphic_notes="Standard integer scale [1, 20]_60 = 80",
                ),
                Reading(
                    value_raw="1;20",
                    numerical_value=Fraction(4, 3),  # 1 + 20/60 = 4/3
                    sexagesimal_digits=(1, 20),
                    probability=0.30,
                    epigraphic_notes="Fractional scale 1;20_60 = 4/3 (reciprocal of 45)",
                ),
                Reading(
                    value_raw="1,20,00",
                    numerical_value=Fraction(4800, 1),
                    sexagesimal_digits=(1, 20, 0),
                    probability=0.10,
                    epigraphic_notes="Shifted scale [1, 20, 0]_60 = 4800",
                ),
            ),
            lacuna=LacunaType.NONE,
            correction=ScribalCorrectionType.NONE,
            confidence=1.0,
        ),
    ]

    return Artifact(
        id="ART_SYNTH_UNCERTAINTY_01",
        name="Synthetic Cuneiform Observation Benchmark",
        source="Laboratory Synthetic Generator Suite",
        provenance="SYNTHETIC_CONTROL",
        dating="Synthetic Old Babylonian Benchmark",
        genre="mathematical_table",
        observations=tuple(observations),
    )
