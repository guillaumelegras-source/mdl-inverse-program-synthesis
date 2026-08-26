"""Generator V2 aligned on Paper A 20-family taxonomy (equations, not DSL AST constructors)."""

from __future__ import annotations
import random
from fractions import Fraction
from typing import Any, Optional, Sequence
from pydantic import BaseModel, ConfigDict, Field


class ComputationGraphNode(BaseModel):
    """A node in a custom computation graph entirely separate from DSL AST."""
    model_config = ConfigDict(frozen=True)

    node_id: str
    op_type: str
    parents: tuple[str, ...]
    param: Optional[Fraction] = None


class IndependentComputationalGraph(BaseModel):
    """An explicit computation DAG or state-machine definition."""
    model_config = ConfigDict(frozen=True)

    family_id: str
    description: str
    is_procedural: bool
    is_identifiable_in_finite_depth: bool
    category: str
    nodes: tuple[ComputationGraphNode, ...] = Field(default_factory=tuple)


class ProblemInstance(BaseModel):
    """A single blind problem instance produced by Generator V2."""
    model_config = ConfigDict(frozen=True)

    problem_id: str
    family_id: str
    category: str
    train_inputs: tuple[tuple[Fraction, ...], ...]
    train_targets: tuple[Fraction, ...]
    test_inputs: tuple[tuple[Fraction, ...], ...]
    test_targets: tuple[Fraction, ...]
    is_ground_truth_procedural: bool
    is_ground_truth_identifiable: bool
    cohort: str = "unknown"
    true_equation: str = ""


# Option C taxonomy: F16 (threshold ≈ COPY on short tables) and F19
# (addition + scale drift absorbed by the error channel) are recoverable
# d≤2 maps, not negatives. Cohort mix remains 40/30/20/10.
RECOVERABLE_FAMILIES = [
    "F02_RATIONAL_CROSS_RATIO",
    "F03_LINEAR_RECURRENCE_FIBO",
    "F04_LINEAR_RECURRENCE_LUCAS",
    "F05_ARITHMETICO_GEOMETRIC",
    "F06_DAG_SHARED_QUADRATIC",
    "F07_DAG_TRIANGULAR",
    "F08_DAG_HERON_AREA",
    "F11_GEOMETRIC_SCALING",
    "F12_GEOMETRIC_SIMILARITY",
    "F13_METROLOGICAL_TABLE_60",
    "F14_METROLOGICAL_CAPACITY_GUR",
    "F16_PIECEWISE_STEP_FUNCTION",
    "F19_STRUCTURED_SPURIOUS_NOISE",
]
AMBIGUOUS_FAMILIES = [
    "F01_RATIONAL_HARMONIC",
    "F09_HIDDEN_STATE_ACCUMULATOR",
    "F10_HIDDEN_STATE_MOVING_AVERAGE",
    "F15_DISCRETE_MODULAR_RESIDUE",
]
TRAP_FAMILIES = [
    "F17_CHAOTIC_EXPONENTIAL_TRAP",
    "F18_CONTRADICTORY_EQUIVALENCE_TRAP",
]
NOISE_FAMILIES = ["F20_PURE_EMPIRICAL_NOISE"]

# Integer-area Heronian triangles (a, b, c, area). SQRT is outside DSL_0.
_HERONIAN = (
    (3, 4, 5, 6),
    (5, 5, 4, 6),
    (5, 5, 6, 12),
    (5, 5, 8, 12),
    (13, 14, 15, 84),
    (9, 10, 17, 36),
    (7, 15, 20, 42),
    (12, 13, 13, 60),
    (12, 16, 20, 96),
    (13, 13, 10, 60),
    (16, 30, 34, 240),
    (25, 25, 14, 168),
    (25, 29, 36, 360),
    (9, 12, 15, 54),
    (10, 17, 21, 84),
    (12, 35, 37, 210),
)


def _frac(x: Any) -> Fraction:
    if isinstance(x, Fraction):
        return x
    return Fraction(x).limit_denominator(1_000_000)


def _inject_discrete_noise(
    y: Fraction,
    rng: random.Random,
    rate: float,
    beta: int,
) -> Fraction:
    """Paper A jump channels: scale drift, carry, small geometric slip."""
    if rate <= 0.0 or rng.random() >= rate:
        return y
    kind = rng.choice(("drift_up", "drift_down", "carry_up", "carry_down", "slip_pos", "slip_neg"))
    if kind == "drift_up":
        return y * beta
    if kind == "drift_down":
        return y / beta
    if kind == "carry_up":
        return y + beta
    if kind == "carry_down":
        return y - beta
    slip = rng.choice((1, 1, 1, 2, 2, 3))
    if kind == "slip_pos":
        return y + slip
    return y - slip


class GeneratorV2Suite:
    """Factory producing 20 distinct computational families with no shared DSL primitives."""

    @classmethod
    def generate_family_problem(
        cls,
        family_id: str,
        seed: int = 42,
        num_train: int = 6,
        num_test: int = 2,
        noise_rate: float = 0.0,
        positional_base: int = 10,
    ) -> ProblemInstance:
        rng = random.Random(seed)
        n = num_train + num_test
        xs, ys, equation, category, procedural = cls._generate_clean(family_id, rng, n)

        if family_id not in (
            "F18_CONTRADICTORY_EQUIVALENCE_TRAP",
            "F19_STRUCTURED_SPURIOUS_NOISE",
            "F20_PURE_EMPIRICAL_NOISE",
        ):
            ys = tuple(
                _inject_discrete_noise(y, rng, noise_rate, positional_base) for y in ys
            )

        train_x, test_x = xs[:num_train], xs[num_train:]
        train_y, test_y = ys[:num_train], ys[num_train:]

        if family_id in RECOVERABLE_FAMILIES:
            cohort = "recoverable"
            identifiable = True
        elif family_id in AMBIGUOUS_FAMILIES:
            cohort = "ambiguous"
            identifiable = False
        elif family_id in TRAP_FAMILIES:
            cohort = "trap"
            identifiable = False
        else:
            cohort = "noise"
            identifiable = False

        return ProblemInstance(
            problem_id=f"{family_id}_{seed}",
            family_id=family_id,
            category=category,
            train_inputs=train_x,
            train_targets=train_y,
            test_inputs=test_x,
            test_targets=test_y,
            is_ground_truth_procedural=procedural,
            is_ground_truth_identifiable=identifiable,
            cohort=cohort,
            true_equation=equation,
        )

    @classmethod
    def _generate_clean(
        cls,
        family_id: str,
        rng: random.Random,
        n: int,
    ) -> tuple[
        tuple[tuple[Fraction, ...], ...],
        tuple[Fraction, ...],
        str,
        str,
        bool,
    ]:
        if family_id == "F01_RATIONAL_HARMONIC":
            pairs: list[tuple[int, int]] = []
            while len(pairs) < n:
                a, b = rng.randint(2, 20), rng.randint(2, 20)
                if a + b != 0:
                    pairs.append((a, b))
            xs = tuple((Fraction(a), Fraction(b)) for a, b in pairs)
            ys = tuple(Fraction(2 * a * b, a + b) for a, b in pairs)
            return xs, ys, "y = 2 x0 x1 / (x0 + x1)", "rational_transformation", True

        if family_id == "F02_RATIONAL_CROSS_RATIO":
            rows: list[tuple[int, int, int, int]] = []
            while len(rows) < n:
                a, b = rng.randint(2, 30), rng.randint(1, 20)
                c, d = rng.randint(2, 30), rng.randint(1, 20)
                if c != d:
                    rows.append((a, b, c, d))
            xs = tuple(tuple(Fraction(v) for v in row) for row in rows)
            ys = tuple(Fraction(a - b, c - d) for a, b, c, d in rows)
            return xs, ys, "y = (x0 - x1) / (x2 - x3)", "rational_transformation", True

        if family_id == "F03_LINEAR_RECURRENCE_FIBO":
            seq = [0, 1]
            while len(seq) < n + 2:
                seq.append(seq[-1] + seq[-2])
            xs = tuple((Fraction(seq[i]), Fraction(seq[i + 1])) for i in range(n))
            ys = tuple(Fraction(seq[i + 2]) for i in range(n))
            return xs, ys, "y_k = y_{k-1} + y_{k-2} (teacher-forced)", "recurrence_linear", True

        if family_id == "F04_LINEAR_RECURRENCE_LUCAS":
            seq = [2, 1]
            while len(seq) < n + 2:
                seq.append(seq[-1] + seq[-2])
            xs = tuple((Fraction(seq[i]), Fraction(seq[i + 1])) for i in range(n))
            ys = tuple(Fraction(seq[i + 2]) for i in range(n))
            return xs, ys, "y_k = y_{k-1} + y_{k-2}, y0=2, y1=1 (teacher-forced)", "recurrence_linear", True

        if family_id == "F05_ARITHMETICO_GEOMETRIC":
            y = rng.randint(1, 8)
            xs_l, ys_l = [], []
            for _ in range(n):
                nxt = 2 * y + 1
                xs_l.append((Fraction(y),))
                ys_l.append(Fraction(nxt))
                y = nxt
            return tuple(xs_l), tuple(ys_l), "y_k = 2 y_{k-1} + 1", "recurrence_linear", True

        if family_id == "F06_DAG_SHARED_QUADRATIC":
            pairs = [(rng.randint(10, 40), rng.randint(1, 9)) for _ in range(n)]
            xs = tuple((Fraction(a), Fraction(b)) for a, b in pairs)
            ys = tuple(Fraction(a * a - b * b) for a, b in pairs)
            return xs, ys, "y = x0^2 - x1^2", "dag_quadratic", True

        if family_id == "F07_DAG_TRIANGULAR":
            vals = [rng.randint(2, 30) for _ in range(n)]
            xs = tuple((Fraction(a),) for a in vals)
            ys = tuple(Fraction(a * (a + 1), 2) for a in vals)
            return xs, ys, "y = x0 (x0 + 1) / 2", "dag_quadratic", True

        if family_id == "F08_DAG_HERON_AREA":
            triples = [_HERONIAN[rng.randrange(len(_HERONIAN))] for _ in range(n)]
            xs = tuple((Fraction(a), Fraction(b), Fraction(c)) for a, b, c, _ in triples)
            ys = tuple(Fraction(area) for _, _, _, area in triples)
            return xs, ys, "y = sqrt(s(s-a)(s-b)(s-c))", "dag_quadratic", True

        if family_id == "F09_HIDDEN_STATE_ACCUMULATOR":
            acc = 0
            xs_l, ys_l = [], []
            for _ in range(n):
                x = rng.randint(1, 12)
                acc += x
                xs_l.append((Fraction(x),))
                ys_l.append(Fraction(acc))
            return tuple(xs_l), tuple(ys_l), "S_k = S_{k-1} + x_k, y_k = S_k", "hidden_state_memory", True

        if family_id == "F10_HIDDEN_STATE_MOVING_AVERAGE":
            window: list[int] = [rng.randint(1, 20) for _ in range(2)]
            xs_l, ys_l = [], []
            for _ in range(n):
                x = rng.randint(1, 50)
                window.append(x)
                if len(window) > 3:
                    window.pop(0)
                xs_l.append((Fraction(x),))
                ys_l.append(Fraction(sum(window), len(window)))
            return tuple(xs_l), tuple(ys_l), "y_k = (x_{k-2}+x_{k-1}+x_k)/3", "hidden_state_memory", True

        if family_id == "F11_GEOMETRIC_SCALING":
            vals = [rng.randint(1, 40) for _ in range(n)]
            xs = tuple((Fraction(a),) for a in vals)
            ys = tuple(Fraction(2 * a) for a in vals)
            return xs, ys, "y = 2 x0", "geometric_scaling", True

        if family_id == "F12_GEOMETRIC_SIMILARITY":
            pairs = []
            while len(pairs) < n:
                a, b = rng.randint(2, 40), rng.randint(1, 20)
                if b != 0:
                    pairs.append((a, b))
            xs = tuple((Fraction(a), Fraction(b)) for a, b in pairs)
            ys = tuple(Fraction(a * a, b * b) for a, b in pairs)
            return xs, ys, "y = (x0 / x1)^2", "geometric_scaling", True

        if family_id == "F13_METROLOGICAL_TABLE_60":
            vals = [rng.randint(1, 20) for _ in range(n)]
            e = rng.choice((-2, -1, 0, 1, 2))
            xs = tuple((Fraction(a),) for a in vals)
            ys = tuple(Fraction(a) * (Fraction(60) ** (-e)) for a in vals)
            return xs, ys, f"y = x0 * 60^{{-{e}}}", "metrological_conversion", True

        if family_id == "F14_METROLOGICAL_CAPACITY_GUR":
            triples = [
                (rng.randint(1, 12), rng.randint(1, 12), rng.randint(1, 12)) for _ in range(n)
            ]
            xs = tuple(tuple(Fraction(v) for v in t) for t in triples)
            ys = tuple(Fraction(a * b * c) for a, b, c in triples)
            return xs, ys, "y = x0 x1 x2", "metrological_conversion", True

        if family_id == "F15_DISCRETE_MODULAR_RESIDUE":
            m = rng.choice((2, 3, 5, 7, 10))
            vals = [rng.randint(1, 80) for _ in range(n)]
            xs = tuple((Fraction(a),) for a in vals)
            ys = tuple(Fraction(a % m) for a in vals)
            return xs, ys, f"y = x0 mod {m}", "discrete_modular", True

        if family_id == "F16_PIECEWISE_STEP_FUNCTION":
            theta = rng.randint(5, 15)
            vals = [rng.randint(1, 25) for _ in range(n)]
            xs = tuple((Fraction(a),) for a in vals)
            ys = tuple(Fraction(a if a >= theta else 0) for a in vals)
            return xs, ys, f"y = x0 * I(x0 >= {theta})", "piecewise_branching", True

        if family_id == "F17_CHAOTIC_EXPONENTIAL_TRAP":
            vals = [rng.randint(1, 12) for _ in range(n)]
            xs = tuple((Fraction(a),) for a in vals)
            ys = tuple(Fraction(pow(2, a, 1000)) for a in vals)
            return xs, ys, "y = 2^{x0} mod 1000", "impossible_chaotic", False

        if family_id == "F18_CONTRADICTORY_EQUIVALENCE_TRAP":
            a, b = rng.randint(2, 9), rng.randint(2, 9)
            y1, y2 = rng.randint(10, 40), rng.randint(50, 90)
            xs = (
                (Fraction(a), Fraction(b)),
                (Fraction(a), Fraction(b)),
                (Fraction(a + 1), Fraction(b)),
                (Fraction(a + 2), Fraction(b + 1)),
                (Fraction(a), Fraction(b + 2)),
                (Fraction(a + 3), Fraction(b)),
                (Fraction(a + 1), Fraction(b + 1)),
                (Fraction(a + 4), Fraction(b)),
            )[:n]
            ys_list = [Fraction(y1), Fraction(y2)]
            while len(ys_list) < n:
                ys_list.append(Fraction(rng.randint(3, 20)))
            return xs, tuple(ys_list[:n]), "contradictory I/O for identical x", "contradictory_trap", False

        if family_id == "F19_STRUCTURED_SPURIOUS_NOISE":
            pairs = [(rng.randint(1, 20), rng.randint(1, 20)) for _ in range(n)]
            xs = tuple((Fraction(a), Fraction(b)) for a, b in pairs)
            ys = tuple(
                Fraction(a + b) * (60 if rng.random() < 0.5 else 1)
                for a, b in pairs
            )
            return xs, ys, "y = (x0+x1) * 60^{Ber(0.5)}", "spurious_noise", False

        # F20
        xs = tuple(
            (Fraction(rng.randint(1, 50)), Fraction(rng.randint(1, 50))) for _ in range(n)
        )
        ys = tuple(Fraction(rng.randint(100, 999)) for _ in range(n))
        return xs, ys, "y ~ Unif{100,...,999}", "pure_noise", False

    @classmethod
    def generate_stratified_cohort(
        cls,
        n: int,
        seed_base: int = 10_000,
        num_train: int = 6,
        num_test: int = 2,
        noise_rate: float = 0.05,
        positional_base: int = 10,
    ) -> list[ProblemInstance]:
        """40/30/20/10 recoverable / ambiguous / trap / noise split."""
        n_rec = int(round(0.40 * n))
        n_amb = int(round(0.30 * n))
        n_trap = int(round(0.20 * n))
        n_noise = n - n_rec - n_amb - n_trap
        problems: list[ProblemInstance] = []

        def _fill(families: Sequence[str], count: int, offset: int) -> None:
            for i in range(count):
                fam = families[i % len(families)]
                problems.append(
                    cls.generate_family_problem(
                        fam,
                        seed=seed_base + offset + i,
                        num_train=num_train,
                        num_test=num_test,
                        noise_rate=noise_rate,
                        positional_base=positional_base,
                    )
                )

        _fill(RECOVERABLE_FAMILIES, n_rec, 0)
        _fill(AMBIGUOUS_FAMILIES, n_amb, 50_000)
        _fill(TRAP_FAMILIES, n_trap, 80_000)
        _fill(NOISE_FAMILIES, n_noise, 90_000)
        return problems

    ALL_FAMILIES = [
        f"F{i:02d}_{name}"
        for i, name in enumerate(
            [
                "RATIONAL_HARMONIC",
                "RATIONAL_CROSS_RATIO",
                "LINEAR_RECURRENCE_FIBO",
                "LINEAR_RECURRENCE_LUCAS",
                "ARITHMETICO_GEOMETRIC",
                "DAG_SHARED_QUADRATIC",
                "DAG_TRIANGULAR",
                "DAG_HERON_AREA",
                "HIDDEN_STATE_ACCUMULATOR",
                "HIDDEN_STATE_MOVING_AVERAGE",
                "GEOMETRIC_SCALING",
                "GEOMETRIC_SIMILARITY",
                "METROLOGICAL_TABLE_60",
                "METROLOGICAL_CAPACITY_GUR",
                "DISCRETE_MODULAR_RESIDUE",
                "PIECEWISE_STEP_FUNCTION",
                "CHAOTIC_EXPONENTIAL_TRAP",
                "CONTRADICTORY_EQUIVALENCE_TRAP",
                "STRUCTURED_SPURIOUS_NOISE",
                "PURE_EMPIRICAL_NOISE",
            ],
            start=1,
        )
    ]
