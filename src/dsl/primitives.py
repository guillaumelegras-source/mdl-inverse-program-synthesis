"""Standard atomic primitives for the controlled DSL laboratory."""

from fractions import Fraction
from typing import Any, Optional
from src.typing.epistemic import HistoricalStatus
from src.dsl.models import Primitive


def _to_fraction(val: Any) -> Optional[Fraction]:
    if val is None:
        return None
    if isinstance(val, Fraction):
        return val
    if isinstance(val, (int, float)):
        return Fraction(val).limit_denominator(1000000)
    return None


def fn_copy(x: Any) -> Any:
    return x


def fn_add(x: Any, y: Any) -> Optional[Fraction]:
    fx, fy = _to_fraction(x), _to_fraction(y)
    if fx is None or fy is None:
        return None
    return fx + fy


def fn_sub(x: Any, y: Any) -> Optional[Fraction]:
    fx, fy = _to_fraction(x), _to_fraction(y)
    if fx is None or fy is None:
        return None
    return fx - fy


def fn_mul(x: Any, y: Any) -> Optional[Fraction]:
    fx, fy = _to_fraction(x), _to_fraction(y)
    if fx is None or fy is None:
        return None
    return fx * fy


def fn_reciprocal(x: Any) -> Optional[Fraction]:
    fx = _to_fraction(x)
    if fx is None or fx == 0:
        return None
    return Fraction(1, 1) / fx


def fn_div(x: Any, y: Any) -> Optional[Fraction]:
    fx, fy = _to_fraction(x), _to_fraction(y)
    if fx is None or fy is None or fy == 0:
        return None
    return fx / fy


def fn_square(x: Any) -> Optional[Fraction]:
    fx = _to_fraction(x)
    if fx is None:
        return None
    return fx * fx


def fn_compare(x: Any, y: Any) -> Optional[Fraction]:
    fx, fy = _to_fraction(x), _to_fraction(y)
    if fx is None or fy is None:
        return None
    if fx > fy:
        return Fraction(1, 1)
    elif fx == fy:
        return Fraction(0, 1)
    else:
        return Fraction(-1, 1)


PRIMITIVE_COPY = Primitive(
    name="COPY",
    description="Identity function x -> x",
    arity=1,
    input_types=("Any",),
    output_type="Any",
    historical_status=HistoricalStatus.NEUTRAL,
    complexity_cost=0.5,
    power="LEAF",
    fn=fn_copy,
)

PRIMITIVE_ADD = Primitive(
    name="ADD",
    description="Rational addition x + y",
    arity=2,
    input_types=("Fraction", "Fraction"),
    output_type="Fraction",
    historical_status=HistoricalStatus.HISTORICALLY_ATTESTED,
    complexity_cost=1.5,
    power="ARITHMETIC",
    fn=fn_add,
)

PRIMITIVE_SUB = Primitive(
    name="SUB",
    description="Rational subtraction x - y",
    arity=2,
    input_types=("Fraction", "Fraction"),
    output_type="Fraction",
    historical_status=HistoricalStatus.HISTORICALLY_ATTESTED,
    complexity_cost=1.5,
    power="ARITHMETIC",
    fn=fn_sub,
)

PRIMITIVE_MUL = Primitive(
    name="MUL",
    description="Rational multiplication x * y",
    arity=2,
    input_types=("Fraction", "Fraction"),
    output_type="Fraction",
    historical_status=HistoricalStatus.HISTORICALLY_ATTESTED,
    complexity_cost=2.0,
    power="ARITHMETIC",
    fn=fn_mul,
)

PRIMITIVE_RECIPROCAL = Primitive(
    name="RECIPROCAL",
    description="Rational reciprocal 1 / x",
    arity=1,
    input_types=("Fraction",),
    output_type="Fraction",
    historical_status=HistoricalStatus.HISTORICALLY_ATTESTED,
    complexity_cost=2.0,
    power="ARITHMETIC",
    fn=fn_reciprocal,
)

PRIMITIVE_DIV = Primitive(
    name="DIV",
    description="Rational division x / y",
    arity=2,
    input_types=("Fraction", "Fraction"),
    output_type="Fraction",
    historical_status=HistoricalStatus.HISTORICALLY_ATTESTED,
    complexity_cost=2.5,
    power="ARITHMETIC",
    fn=fn_div,
)

PRIMITIVE_SQUARE = Primitive(
    name="SQUARE",
    description="Rational square x^2",
    arity=1,
    input_types=("Fraction",),
    output_type="Fraction",
    historical_status=HistoricalStatus.HISTORICALLY_ATTESTED,
    complexity_cost=1.8,
    power="ARITHMETIC",
    fn=fn_square,
)

PRIMITIVE_COMPARE = Primitive(
    name="COMPARE",
    description="Comparison x > y -> 1, x == y -> 0, x < y -> -1",
    arity=2,
    input_types=("Fraction", "Fraction"),
    output_type="Fraction",
    historical_status=HistoricalStatus.NEUTRAL,
    complexity_cost=2.0,
    power="CONTROL_FLOW",
    fn=fn_compare,
)

STANDARD_PRIMITIVES = [
    PRIMITIVE_COPY,
    PRIMITIVE_ADD,
    PRIMITIVE_SUB,
    PRIMITIVE_MUL,
    PRIMITIVE_RECIPROCAL,
    PRIMITIVE_DIV,
    PRIMITIVE_SQUARE,
    PRIMITIVE_COMPARE,
]
