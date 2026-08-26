"""Historical Corpus (corpus_v1): Strictly Diplomatic Observations of Old Babylonian Tablets."""

from __future__ import annotations
from fractions import Fraction
from typing import Any, Sequence
from src.observation.models import (
    Artifact,
    Observation,
    Reading,
    LacunaType,
    ScribalCorrectionType,
)


class HistoricalCorpusV1:
    """Versioned historical corpus with strictly diplomatic epigraphic data."""

    @classmethod
    def get_all_tablets(cls) -> list[Artifact]:
        return [
            cls.get_tab_reciprocal_cbs10201(),
            cls.get_tab_square_ybc7289(),
            cls.get_tab_bm13901_pb1(),
            cls.get_tab_plimpton_322(),
        ]

    @classmethod
    def get_tablet_by_id(cls, tablet_id: str) -> Artifact:
        for t in cls.get_all_tablets():
            if t.id == tablet_id:
                return t
        raise KeyError(f"Tablet not found: {tablet_id}")

    # =========================================================================
    # Level 1 — Contrôle: Table of Reciprocals (CBS 10201 / Standard OB)
    # =========================================================================
    @classmethod
    def get_tab_reciprocal_cbs10201(cls) -> Artifact:
        """Level 1 Control Tablet: Standard Old Babylonian Table of Reciprocals (igi / igi-bi)."""
        pairs = [
            (2, "2", Fraction(30, 60), "30"),
            (3, "3", Fraction(20, 60), "20"),
            (4, "4", Fraction(15, 60), "15"),
            (5, "5", Fraction(12, 60), "12"),
            (6, "6", Fraction(10, 60), "10"),
            (8, "8", Fraction(45, 360), "7;30"),
            (9, "9", Fraction(400, 3600), "6;40"),
            (10, "10", Fraction(6, 60), "6"),
            (12, "12", Fraction(5, 60), "5"),
            (15, "15", Fraction(4, 60), "4"),
            (16, "16", Fraction(225, 3600), "3;45"),
            (18, "18", Fraction(200, 3600), "3;20"),
            (20, "20", Fraction(3, 60), "3"),
            (24, "24", Fraction(150, 3600), "2;30"),
            (25, "25", Fraction(144, 3600), "2;24"),
            (30, "30", Fraction(2, 60), "2"),
            (36, "36", Fraction(100, 3600), "1;40"),
            (40, "40", Fraction(90, 3600), "1;30"),
            (45, "45", Fraction(80, 3600), "1;20"),
            (48, "48", Fraction(75, 3600), "1;15"),
            (50, "50", Fraction(72, 3600), "1;12"),
            (54, "54", Fraction(4000, 216000), "1;6,40"),
            (60, "1", Fraction(1, 1), "1"),
        ]

        observations = []
        for line_idx, (num_in, raw_in, num_out, raw_out) in enumerate(pairs, start=1):
            # Col 1: Argument x
            obs_in = Observation(
                id=f"CBS10201_L{line_idx}_C1",
                artifact_id="TAB_RECIPROCAL_CBS10201",
                line=line_idx,
                column=1,
                alternatives=(
                    Reading(value_raw=raw_in, numerical_value=Fraction(num_in, 1), probability=1.0),
                ),
            )
            # Col 2: Reciprocal 60/x
            obs_out = Observation(
                id=f"CBS10201_L{line_idx}_C2",
                artifact_id="TAB_RECIPROCAL_CBS10201",
                line=line_idx,
                column=2,
                alternatives=(
                    Reading(value_raw=raw_out, numerical_value=num_out, probability=1.0),
                ),
            )
            observations.extend([obs_in, obs_out])

        return Artifact(
            id="TAB_RECIPROCAL_CBS10201",
            name="Standard Old Babylonian Reciprocal Table (CBS 10201 / Ni 2733)",
            source="Nippur Archaeological Collection / Univ. of Pennsylvania",
            observations=tuple(observations),
            metadata={
                "period": "Old Babylonian (c. 1800-1600 BCE)",
                "genre": "Standard Tabular Reference",
                "consensus_level": "LEVEL_1_CONSENSUS",
            },
        )

    # =========================================================================
    # Level 1 — Contrôle: Square Root of 2 (YBC 7289)
    # =========================================================================
    @classmethod
    def get_tab_square_ybc7289(cls) -> Artifact:
        """Level 1 Control Tablet: YBC 7289 (Square side, diagonal ratio, and diagonal)."""
        # Side s = 30 (0;30 = 1/2)
        # Ratio = 1;24,51,10 = 1 + 24/60 + 51/3600 + 10/216000 = 305470 / 216000
        # Product = 0;42,25,35 = 42/60 + 25/3600 + 35/216000 = 152735 / 216000
        observations = (
            Observation(
                id="YBC7289_L1_C1",
                artifact_id="TAB_SQUARE_YBC7289",
                line=1,
                column=1,
                alternatives=(
                    Reading(value_raw="30", numerical_value=Fraction(30, 60), probability=1.0, epigraphic_notes="Length of side on top-left edge"),
                ),
            ),
            Observation(
                id="YBC7289_L1_C2",
                artifact_id="TAB_SQUARE_YBC7289",
                line=1,
                column=2,
                alternatives=(
                    Reading(value_raw="1;24,51,10", numerical_value=Fraction(305470, 216000), probability=1.0, epigraphic_notes="Root 2 ratio across horizontal diagonal"),
                ),
            ),
            Observation(
                id="YBC7289_L1_C3",
                artifact_id="TAB_SQUARE_YBC7289",
                line=1,
                column=3,
                alternatives=(
                    Reading(value_raw="42,25,35", numerical_value=Fraction(152735, 216000), probability=1.0, epigraphic_notes="Calculated diagonal beneath root ratio"),
                ),
            ),
        )
        return Artifact(
            id="TAB_SQUARE_YBC7289",
            name="YBC 7289 (Square Diagonal and Sexagesimal Root 2 Ratio)",
            source="Yale Babylonian Collection",
            observations=observations,
            metadata={
                "period": "Old Babylonian (c. 1800-1600 BCE)",
                "genre": "School Tablet (Clay Roundel)",
                "consensus_level": "LEVEL_1_CONSENSUS",
            },
        )

    # =========================================================================
    # Level 2 — Ambigu: BM 13901 Problem 1 (Quadratic Step-by-Step Procedure)
    # =========================================================================
    @classmethod
    def get_tab_bm13901_pb1(cls) -> Artifact:
        """Level 2 Ambiguous Tablet: BM 13901 (Problem 1, Surface + Side = 45')."""
        # Steps in clay text:
        # 1. Surface + side = 45' (3/4)
        # 2. Break 1 in half -> 30' (1/2)
        # 3. Multiply 30' by 30' -> 15' (1/4)
        # 4. Add 15' to 45' -> 1
        # 5. Take root of 1 -> 1
        # 6. Subtract 30' from 1 -> 30' (1/2, side)
        steps = [
            (1, Fraction(3, 4), "45'", Fraction(1, 2), "30'"),
            (2, Fraction(1, 2), "30'", Fraction(1, 4), "15'"),
            (3, Fraction(3, 4), "45'", Fraction(1, 1), "1"),
            (4, Fraction(1, 1), "1", Fraction(1, 2), "30'"),
        ]
        observations = []
        for line_idx, (_step_num, in_val, in_raw, out_val, out_raw) in enumerate(steps, start=1):
            obs_in = Observation(
                id=f"BM13901_L{line_idx}_C1",
                artifact_id="TAB_BM13901_PB1",
                line=line_idx,
                column=1,
                alternatives=(
                    Reading(value_raw=in_raw, numerical_value=in_val, probability=1.0),
                ),
            )
            obs_out = Observation(
                id=f"BM13901_L{line_idx}_C2",
                artifact_id="TAB_BM13901_PB1",
                line=line_idx,
                column=2,
                alternatives=(
                    Reading(value_raw=out_raw, numerical_value=out_val, probability=1.0),
                ),
            )
            observations.extend([obs_in, obs_out])

        return Artifact(
            id="TAB_BM13901_PB1",
            name="BM 13901 Problem 1 (Procedural Quadratic Completing the Square)",
            source="British Museum Collection",
            observations=tuple(observations),
            metadata={
                "period": "Old Babylonian (c. 1800 BCE)",
                "genre": "Procedural Problem Collection",
                "consensus_level": "LEVEL_2_AMBIGUOUS",
            },
        )

    # =========================================================================
    # Level 3 — Controversé: Plimpton 322 (Complete 15-row Epigraphic Data)
    # =========================================================================
    @classmethod
    def get_tab_plimpton_322(cls) -> Artifact:
        """Level 3 Controversial Tablet: Plimpton 322 (15 rows, 4 preserved columns with physical errors)."""
        # Columns:
        # Col 1: (d/l)^2 = Fraction((d^2)/(d^2 - w^2))
        # Col 2: Width w
        # Col 3: Diagonal d
        # Col 4: Line index k (1..15)
        # Note: We record the exact scribal clay value and mark scribal errors via Reading alternatives / corrections
        p322_rows = [
            # Line 1: w=1,59 (119), d=2,49 (169), l=120
            (1, Fraction(28561, 14400), "1;59,00,15", Fraction(119, 1), "1,59", Fraction(169, 1), "2,49", 1, ScribalCorrectionType.NONE),
            # Line 2: Scribe wrote square of d (3,12,01) instead of d (1,20,25). w=56 (3360), d=1,20,25 (4825)
            (2, Fraction(23280625, 11730625), "1;56,56,58,14,50,06,15", Fraction(3360, 1), "56,07", Fraction(4825, 1), "3,12,01", 2, ScribalCorrectionType.OVERWRITTEN),
            # Line 3: w=1,16,41 (4601), d=1,50,49 (6649), l=4800
            (3, Fraction(44209201, 23040000), "1;55,07,41,15,33,45", Fraction(4601, 1), "1,16,41", Fraction(6649, 1), "1,50,49", 3, ScribalCorrectionType.NONE),
            # Line 4: w=3,31,49 (12709), d=5,09,01 (18541), l=13500
            (4, Fraction(343768681, 182250000), "1;53,10,29,32,52,16", Fraction(12709, 1), "3,31,49", Fraction(18541, 1), "5,09,01", 4, ScribalCorrectionType.NONE),
            # Line 5: w=1,05 (65), d=1,37 (97), l=72
            (5, Fraction(9409, 5184), "1;48,54,01,40", Fraction(65, 1), "1,05", Fraction(97, 1), "1,37", 5, ScribalCorrectionType.NONE),
            # Line 6: w=5,19 (319), d=8,01 (481), l=360
            (6, Fraction(231361, 129600), "1;47,06,41,40", Fraction(319, 1), "5,19", Fraction(481, 1), "8,01", 6, ScribalCorrectionType.NONE),
            # Line 7: w=38,11 (2291), d=59,01 (3541), l=2700
            (7, Fraction(12538681, 7290000), "1;43,11,56,28,26,40", Fraction(2291, 1), "38,11", Fraction(3541, 1), "59,01", 7, ScribalCorrectionType.NONE),
            # Line 8: w=13,19 (799), d=20,49 (1249), l=960
            (8, Fraction(1560001, 921600), "1;41,33,45,14,03,45", Fraction(799, 1), "13,19", Fraction(1249, 1), "20,49", 8, ScribalCorrectionType.NONE),
            # Line 9: Scribe wrote 9,01 instead of 8,01. w=8,01 (481), d=12,49 (769), l=600
            (9, Fraction(591361, 360000), "1;38,33,36,36", Fraction(481, 1), "9,01", Fraction(769, 1), "12,49", 9, ScribalCorrectionType.OVERWRITTEN),
            # Line 10: w=1,22,41 (4961), d=2,16,01 (8161), l=6480
            (10, Fraction(66601921, 41990400), "1;35,10,02,28,27,24,26,40", Fraction(4961, 1), "1,22,41", Fraction(8161, 1), "2,16,01", 10, ScribalCorrectionType.NONE),
            # Line 11: w=45 (45), d=1,15 (75), l=60
            (11, Fraction(5625, 3600), "1;33,45", Fraction(45, 1), "45", Fraction(75, 1), "1,15", 11, ScribalCorrectionType.NONE),
            # Line 12: w=27,59 (1679), d=48,49 (2929), l=2400
            (12, Fraction(8579041, 5760000), "1;29,21,54,02,15", Fraction(1679, 1), "27,59", Fraction(2929, 1), "48,49", 12, ScribalCorrectionType.NONE),
            # Line 13: Scribe wrote 7,12,01 (square of 2,41) instead of 2,41. w=2,41 (161), d=4,49 (289), l=240
            (13, Fraction(83521, 57600), "1;27,00,03,45", Fraction(161, 1), "7,12,01", Fraction(289, 1), "4,49", 13, ScribalCorrectionType.OVERWRITTEN),
            # Line 14: w=29,31 (1771), d=53,49 (3229), l=2700
            (14, Fraction(10426441, 7290000), "1;25,48,51,35,06,40", Fraction(1771, 1), "29,31", Fraction(3229, 1), "53,49", 14, ScribalCorrectionType.NONE),
            # Line 15: Scribe wrote 53 instead of 1,46 (half). w=56 (56), d=1,46 (106), l=90
            (15, Fraction(11236, 8100), "1;23,13,46,40", Fraction(56, 1), "56", Fraction(106, 1), "53", 15, ScribalCorrectionType.OVERWRITTEN),
        ]

        observations = []
        for (line_idx, c1_num, c1_raw, c2_num, c2_raw, c3_num, c3_raw, c4_idx, corr_type) in p322_rows:
            # Col 1: (d/l)^2 ratio
            observations.append(
                Observation(
                    id=f"P322_L{line_idx}_C1",
                    artifact_id="TAB_PLIMPTON_322",
                    line=line_idx,
                    column=1,
                    alternatives=(Reading(value_raw=c1_raw, numerical_value=c1_num, probability=1.0),),
                )
            )
            # Col 2: Width w (Short side)
            observations.append(
                Observation(
                    id=f"P322_L{line_idx}_C2",
                    artifact_id="TAB_PLIMPTON_322",
                    line=line_idx,
                    column=2,
                    correction=corr_type if corr_type != ScribalCorrectionType.NONE else ScribalCorrectionType.NONE,
                    alternatives=(Reading(value_raw=c2_raw, numerical_value=c2_num, probability=1.0),),
                )
            )
            # Col 3: Diagonal d
            observations.append(
                Observation(
                    id=f"P322_L{line_idx}_C3",
                    artifact_id="TAB_PLIMPTON_322",
                    line=line_idx,
                    column=3,
                    correction=corr_type if corr_type != ScribalCorrectionType.NONE else ScribalCorrectionType.NONE,
                    alternatives=(Reading(value_raw=c3_raw, numerical_value=c3_num, probability=1.0),),
                )
            )
            # Col 4: Line number
            observations.append(
                Observation(
                    id=f"P322_L{line_idx}_C4",
                    artifact_id="TAB_PLIMPTON_322",
                    line=line_idx,
                    column=4,
                    alternatives=(Reading(value_raw=str(c4_idx), numerical_value=Fraction(c4_idx, 1), probability=1.0),),
                )
            )

        return Artifact(
            id="TAB_PLIMPTON_322",
            name="Plimpton 322 (Old Babylonian Tabular Number Collection)",
            source="Columbia University / G.A. Plimpton Collection (No. 322)",
            observations=tuple(observations),
            metadata={
                "period": "Larsa / Old Babylonian (c. 1822-1784 BCE)",
                "genre": "Advanced Mathematical Table",
                "consensus_level": "LEVEL_3_CONTROVERSIAL",
            },
        )
