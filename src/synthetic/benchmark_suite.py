"""Synthetic Benchmark Suite (S1..S9) with hidden ground truth protocols."""

from __future__ import annotations
import random
from fractions import Fraction
from typing import Any, Optional, Sequence
from pydantic import BaseModel, ConfigDict, Field
from src.observation.models import (
    Artifact,
    Observation,
    Reading,
    LacunaType,
    ScribalCorrectionType,
)
from src.latent.models import LatentStep, ExecutionTrace


class SyntheticGroundTruth(BaseModel):
    """Hidden ground truth metadata preserved separately from the observed artifact."""
    model_config = ConfigDict(frozen=True, arbitrary_types_allowed=True)

    generator_id: str
    true_protocol_ast_str: Optional[str]
    competing_equivalent_asts: tuple[str, ...] = Field(default_factory=tuple)
    injected_errors: tuple[dict[str, Any], ...] = Field(default_factory=tuple)
    notes: Optional[str] = None


class SyntheticBenchmarkItem(BaseModel):
    """A synthetic benchmark problem pairing an observed Artifact with hidden Ground Truth."""
    model_config = ConfigDict(frozen=True)

    benchmark_id: str
    description: str
    artifact: Artifact
    hidden_ground_truth: SyntheticGroundTruth


class SyntheticBenchmarkSuite:
    """Factory producing S1..S9 controlled benchmark datasets."""

    @staticmethod
    def generate_all(seed: int = 42) -> dict[str, SyntheticBenchmarkItem]:
        return {
            "S1": SyntheticBenchmarkSuite.generate_s1_exact(seed),
            "S2": SyntheticBenchmarkSuite.generate_s2_equivalent(seed),
            "S3": SyntheticBenchmarkSuite.generate_s3_random_noise(seed),
            "S4": SyntheticBenchmarkSuite.generate_s4_systematic_error(seed),
            "S5": SyntheticBenchmarkSuite.generate_s5_no_structure(seed),
            "S6": SyntheticBenchmarkSuite.generate_s6_spurious_pattern(seed),
            "S7": SyntheticBenchmarkSuite.generate_s7_observational_divergence(seed),
            "S8": SyntheticBenchmarkSuite.generate_s8_prior_trap(seed),
            "S9": SyntheticBenchmarkSuite.generate_s9_error_trap(seed),
        }

    @staticmethod
    def generate_s1_exact(seed: int = 42, num_rows: int = 10) -> SyntheticBenchmarkItem:
        """S1: Exact deterministic protocol y = x0^2 - x1^2 with zero noise."""
        rng = random.Random(seed)
        observations = []
        for line in range(1, num_rows + 1):
            x0 = rng.randint(5, 20)
            x1 = rng.randint(1, x0 - 1)
            y = (x0 * x0) - (x1 * x1)

            observations.append(Observation(
                id=f"S1_L{line}_C1", line=line, column=1,
                alternatives=(Reading(value_raw=str(x0), numerical_value=Fraction(x0, 1)),)
            ))
            observations.append(Observation(
                id=f"S1_L{line}_C2", line=line, column=2,
                alternatives=(Reading(value_raw=str(x1), numerical_value=Fraction(x1, 1)),)
            ))
            observations.append(Observation(
                id=f"S1_L{line}_C3", line=line, column=3,
                alternatives=(Reading(value_raw=str(y), numerical_value=Fraction(y, 1)),)
            ))

        artifact = Artifact(
            id="ART_SYNTH_S1",
            name="S1 Exact Pythagorean Side Generator",
            source="Synthetic Benchmark Suite",
            observations=tuple(observations),
        )
        gt = SyntheticGroundTruth(
            generator_id="GEN_S1_EXACT",
            true_protocol_ast_str="SUB(MUL(x0, x0), MUL(x1, x1))",
            competing_equivalent_asts=("MUL(ADD(x0, x1), SUB(x0, x1))",),
            notes="Zero error, exact algebraic generation",
        )
        return SyntheticBenchmarkItem(benchmark_id="S1", description="Exact protocol recovery", artifact=artifact, hidden_ground_truth=gt)

    @staticmethod
    def generate_s2_equivalent(seed: int = 42, num_rows: int = 10) -> SyntheticBenchmarkItem:
        """S2: Multiple algebraically equivalent protocols producing identical outputs."""
        s1 = SyntheticBenchmarkSuite.generate_s1_exact(seed=seed, num_rows=num_rows)
        artifact = Artifact(
            id="ART_SYNTH_S2",
            name="S2 Equivalent Protocols Benchmark",
            source="Synthetic Benchmark Suite",
            observations=s1.artifact.observations,
        )
        gt = SyntheticGroundTruth(
            generator_id="GEN_S2_EQUIVALENT",
            true_protocol_ast_str="MUL(ADD(x0, x1), SUB(x0, x1))",
            competing_equivalent_asts=("SUB(MUL(x0, x0), MUL(x1, x1))",),
            notes="Algebraic equivalence across factorized vs expanded forms",
        )
        return SyntheticBenchmarkItem(benchmark_id="S2", description="Multiple equivalent protocols", artifact=artifact, hidden_ground_truth=gt)

    @staticmethod
    def generate_s3_random_noise(seed: int = 42, num_rows: int = 15) -> SyntheticBenchmarkItem:
        """S3: Pure random noise (M0 MUST win)."""
        rng = random.Random(seed)
        observations = []
        for line in range(1, num_rows + 1):
            x0 = rng.randint(2, 50)
            x1 = rng.randint(2, 50)
            y = rng.randint(100, 1000)
            observations.append(Observation(id=f"S3_L{line}_C1", line=line, column=1, alternatives=(Reading(value_raw=str(x0), numerical_value=Fraction(x0, 1)),)))
            observations.append(Observation(id=f"S3_L{line}_C2", line=line, column=2, alternatives=(Reading(value_raw=str(x1), numerical_value=Fraction(x1, 1)),)))
            observations.append(Observation(id=f"S3_L{line}_C3", line=line, column=3, alternatives=(Reading(value_raw=str(y), numerical_value=Fraction(y, 1)),)))

        artifact = Artifact(id="ART_SYNTH_S3", name="S3 Pure Random Noise", source="Synthetic Suite", observations=tuple(observations))
        gt = SyntheticGroundTruth(generator_id="GEN_S3_RANDOM", true_protocol_ast_str=None, notes="M0 non-computational model must dominate")
        return SyntheticBenchmarkItem(benchmark_id="S3", description="Pure random noise stress test", artifact=artifact, hidden_ground_truth=gt)

    @staticmethod
    def generate_s4_systematic_error(seed: int = 42, num_rows: int = 10) -> SyntheticBenchmarkItem:
        """S4: Protocol y = x0 * x1 with systematic scribal shift on line 3 (+60)."""
        rng = random.Random(seed)
        observations = []
        errors = []
        for line in range(1, num_rows + 1):
            x0 = rng.randint(3, 15)
            x1 = rng.randint(2, 10)
            y_true = x0 * x1
            y_obs = y_true + (60 if line == 3 else 0)
            if line == 3:
                errors.append({"line": 3, "column": 3, "true_val": y_true, "obs_val": y_obs, "error_type": "sexagesimal_shift_carry"})

            observations.append(Observation(id=f"S4_L{line}_C1", line=line, column=1, alternatives=(Reading(value_raw=str(x0), numerical_value=Fraction(x0, 1)),)))
            observations.append(Observation(id=f"S4_L{line}_C2", line=line, column=2, alternatives=(Reading(value_raw=str(x1), numerical_value=Fraction(x1, 1)),)))
            observations.append(Observation(id=f"S4_L{line}_C3", line=line, column=3, alternatives=(Reading(value_raw=str(y_obs), numerical_value=Fraction(y_obs, 1)),)))

        artifact = Artifact(id="ART_SYNTH_S4", name="S4 Systematic Scribal Error", source="Synthetic Suite", observations=tuple(observations))
        gt = SyntheticGroundTruth(generator_id="GEN_S4_ERROR", true_protocol_ast_str="MUL(x0, x1)", injected_errors=tuple(errors))
        return SyntheticBenchmarkItem(benchmark_id="S4", description="Systematic scribal error", artifact=artifact, hidden_ground_truth=gt)

    @staticmethod
    def generate_s5_no_structure(seed: int = 42, num_rows: int = 12) -> SyntheticBenchmarkItem:
        """S5: Independent uniform columns without relationship."""
        s3 = SyntheticBenchmarkSuite.generate_s3_random_noise(seed=seed + 10, num_rows=num_rows)
        artifact = Artifact(id="ART_SYNTH_S5", name="S5 No Computational Structure", source="Synthetic Suite", observations=s3.artifact.observations)
        gt = SyntheticGroundTruth(generator_id="GEN_S5_NO_STRUCTURE", true_protocol_ast_str=None, notes="No underlying computational relationship")
        return SyntheticBenchmarkItem(benchmark_id="S5", description="No computational structure", artifact=artifact, hidden_ground_truth=gt)

    @staticmethod
    def generate_s6_spurious_pattern(seed: int = 42, num_rows: int = 10) -> SyntheticBenchmarkItem:
        """S6: Superficially linear with high residual noise."""
        rng = random.Random(seed)
        observations = []
        for line in range(1, num_rows + 1):
            x0 = line * 5
            x1 = line * 2
            y = 2 * x0 + rng.randint(-15, 15)
            observations.append(Observation(id=f"S6_L{line}_C1", line=line, column=1, alternatives=(Reading(value_raw=str(x0), numerical_value=Fraction(x0, 1)),)))
            observations.append(Observation(id=f"S6_L{line}_C2", line=line, column=2, alternatives=(Reading(value_raw=str(x1), numerical_value=Fraction(x1, 1)),)))
            observations.append(Observation(id=f"S6_L{line}_C3", line=line, column=3, alternatives=(Reading(value_raw=str(y), numerical_value=Fraction(y, 1)),)))

        artifact = Artifact(id="ART_SYNTH_S6", name="S6 Spurious Linear Pattern", source="Synthetic Suite", observations=tuple(observations))
        gt = SyntheticGroundTruth(generator_id="GEN_S6_SPURIOUS", true_protocol_ast_str=None, notes="No exact procedure")
        return SyntheticBenchmarkItem(benchmark_id="S6", description="Spurious compressible pattern", artifact=artifact, hidden_ground_truth=gt)

    @staticmethod
    def generate_s7_observational_divergence(seed: int = 42) -> SyntheticBenchmarkItem:
        """S7: P1: x0 * 2 and P2: x0 + 2 agree on x0=2 (producing 4), but diverge on general domain."""
        observations = [
            Observation(id="S7_L1_C1", line=1, column=1, alternatives=(Reading(value_raw="2", numerical_value=Fraction(2, 1)),)),
            Observation(id="S7_L1_C2", line=1, column=2, alternatives=(Reading(value_raw="4", numerical_value=Fraction(4, 1)),)),
        ]
        artifact = Artifact(id="ART_SYNTH_S7", name="S7 Observational Equivalence Domain Trap", source="Synthetic Suite", observations=tuple(observations))
        gt = SyntheticGroundTruth(
            generator_id="GEN_S7_AMBIGUITY",
            true_protocol_ast_str="MUL(x0, 2)",
            competing_equivalent_asts=("ADD(x0, 2)",),
            notes="Identical on training domain {2}, diverges on out-of-sample test",
        )
        return SyntheticBenchmarkItem(benchmark_id="S7", description="Observational equivalence with out-of-sample divergence", artifact=artifact, hidden_ground_truth=gt)

    @staticmethod
    def generate_s8_prior_trap(seed: int = 42, num_rows: int = 10) -> SyntheticBenchmarkItem:
        """S8: True generator has deeper syntax (higher penalty), e.g. (x0 + x1) * (x0 - x1)."""
        s1 = SyntheticBenchmarkSuite.generate_s1_exact(seed=seed + 20, num_rows=num_rows)
        artifact = Artifact(id="ART_SYNTH_S8", name="S8 Prior Trap Benchmark", source="Synthetic Suite", observations=s1.artifact.observations)
        gt = SyntheticGroundTruth(
            generator_id="GEN_S8_PRIOR_TRAP",
            true_protocol_ast_str="MUL(ADD(x0, x1), SUB(x0, x1))",
            notes="True model has high syntactic complexity cost",
        )
        return SyntheticBenchmarkItem(benchmark_id="S8", description="Prior penalty trap", artifact=artifact, hidden_ground_truth=gt)

    @staticmethod
    def generate_s9_error_trap(seed: int = 42, num_rows: int = 8) -> SyntheticBenchmarkItem:
        """S9: Tradeoff between simple protocol with 1 error vs complex protocol with 0 errors."""
        rng = random.Random(seed)
        observations = []
        errors = []
        for line in range(1, num_rows + 1):
            x0 = line + 2
            x1 = 2
            y_true = x0 * 2
            y_obs = y_true + (5 if line == 4 else 0)
            if line == 4:
                errors.append({"line": 4, "column": 3, "true_val": y_true, "obs_val": y_obs, "type": "isolated_copyist_slip"})

            observations.append(Observation(id=f"S9_L{line}_C1", line=line, column=1, alternatives=(Reading(value_raw=str(x0), numerical_value=Fraction(x0, 1)),)))
            observations.append(Observation(id=f"S9_L{line}_C2", line=line, column=2, alternatives=(Reading(value_raw=str(x1), numerical_value=Fraction(x1, 1)),)))
            observations.append(Observation(id=f"S9_L{line}_C3", line=line, column=3, alternatives=(Reading(value_raw=str(y_obs), numerical_value=Fraction(y_obs, 1)),)))

        artifact = Artifact(id="ART_SYNTH_S9", name="S9 Error Trap Dilemma", source="Synthetic Suite", observations=tuple(observations))
        gt = SyntheticGroundTruth(generator_id="GEN_S9_ERROR_TRAP", true_protocol_ast_str="MUL(x0, x1)", injected_errors=tuple(errors))
        return SyntheticBenchmarkItem(benchmark_id="S9", description="Error trap (complex 0-error vs simple 1-error)", artifact=artifact, hidden_ground_truth=gt)
