"""Independent Generator Language and Blind Benchmark Suite (Phase 3, 15 & SCI-005, SCI-006, SCI-011)."""

from __future__ import annotations
import random
from typing import Any, Callable, Sequence
from fractions import Fraction
from pydantic import BaseModel, ConfigDict


class BlindBenchmarkDataset(BaseModel):
    """An independent blind benchmark dataset with hidden generator identity."""
    model_config = ConfigDict(frozen=True)

    benchmark_id: str
    num_columns: int
    train_matrix: list[list[str]]
    test_matrix: list[list[str]]
    ground_truth_is_procedural: bool
    ground_truth_category: str


class IndependentGeneratorSuite:
    """Generates synthetic datasets using pure Python callables / state machines completely decoupled from the DSL."""

    @staticmethod
    def generate_blind_suite(seed: int = 42) -> list[BlindBenchmarkDataset]:
        """Generate 10 blind benchmark problems across diverse computational families."""
        rng = random.Random(seed)
        suite = []

        # 1. Blind Problem 1: Uncoupled Simple Addition (y = x0 + x1)
        train_1 = [[str(x), str(y), str(x + y)] for x, y in [(1, 2), (3, 4), (5, 6), (7, 8), (9, 10)]]
        test_1 = [[str(x), str(y), str(x + y)] for x, y in [(11, 12), (15, 20)]]
        suite.append(
            BlindBenchmarkDataset(
                benchmark_id="BLIND_001_ELEMENTARY_SUM",
                num_columns=3,
                train_matrix=train_1,
                test_matrix=test_1,
                ground_truth_is_procedural=True,
                ground_truth_category="linear_arithmetic",
            )
        )

        # 2. Blind Problem 2: Independent Non-DSL Recurrence (Lucas state machine)
        seq = [2, 1]
        for _ in range(10):
            seq.append(seq[-1] + seq[-2])
        train_2 = [[str(seq[i]), str(seq[i+1]), str(seq[i+2])] for i in range(5)]
        test_2 = [[str(seq[i]), str(seq[i+1]), str(seq[i+2])] for i in range(5, 7)]
        suite.append(
            BlindBenchmarkDataset(
                benchmark_id="BLIND_002_STATEFUL_RECURRENCE",
                num_columns=3,
                train_matrix=train_2,
                test_matrix=test_2,
                ground_truth_is_procedural=True,
                ground_truth_category="stateful_recurrence",
            )
        )

        # 3. Blind Problem 3: Independent Modular Lookup Table (Metrological conversion)
        lookup = {1: 60, 2: 120, 3: 180, 4: 240, 5: 300, 6: 360, 7: 420, 8: 480}
        train_3 = [[str(k), str(lookup[k])] for k in [1, 2, 3, 4, 5]]
        test_3 = [[str(k), str(lookup[k])] for k in [6, 7]]
        suite.append(
            BlindBenchmarkDataset(
                benchmark_id="BLIND_003_METROLOGICAL_LOOKUP",
                num_columns=2,
                train_matrix=train_3,
                test_matrix=test_3,
                ground_truth_is_procedural=True,
                ground_truth_category="metrological_conversion",
            )
        )

        # 4. Blind Problem 4: Independent Chaotic / Exponential (y = 2^x mod 1000) - Impossible in minimal DSL
        train_4 = [[str(x), str((2**x) % 1000)] for x in [1, 2, 3, 4, 5, 6, 7]]
        test_4 = [[str(x), str((2**x) % 1000)] for x in [8, 9]]
        suite.append(
            BlindBenchmarkDataset(
                benchmark_id="BLIND_004_IMPOSSIBLE_EXPONENTIAL",
                num_columns=2,
                train_matrix=train_4,
                test_matrix=test_4,
                ground_truth_is_procedural=False,
                ground_truth_category="exponential_modular_trap",
            )
        )

        # 5. Blind Problem 5: Independent Pure Noise / Non-Procedural
        train_5 = [[str(rng.randint(10, 99)), str(rng.randint(10, 99)), str(rng.randint(10, 99))] for _ in range(6)]
        test_5 = [[str(rng.randint(10, 99)), str(rng.randint(10, 99)), str(rng.randint(10, 99))] for _ in range(2)]
        suite.append(
            BlindBenchmarkDataset(
                benchmark_id="BLIND_005_PURE_EMPIRICAL_NOISE",
                num_columns=3,
                train_matrix=train_5,
                test_matrix=test_5,
                ground_truth_is_procedural=False,
                ground_truth_category="unstructured_noise",
            )
        )

        return suite
