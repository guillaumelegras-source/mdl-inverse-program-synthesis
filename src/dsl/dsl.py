"""DSL specification and bottom-up program enumerator."""

from __future__ import annotations
from typing import Any, Iterator, Sequence
from fractions import Fraction
from pydantic import BaseModel, ConfigDict, Field
from src.dsl.models import ASTNode, ConstNode, InputNode, OpNode, Primitive
from src.dsl.primitives import (
    STANDARD_PRIMITIVES,
    PRIMITIVE_ADD,
    PRIMITIVE_SUB,
    PRIMITIVE_MUL,
    PRIMITIVE_DIV,
    PRIMITIVE_COMPARE,
    PRIMITIVE_COPY,
    PRIMITIVE_RECIPROCAL,
    PRIMITIVE_SQUARE,
)


class DSL(BaseModel):
    """A specific configuration of primitives, constants, and input dimension."""
    model_config = ConfigDict(frozen=True, arbitrary_types_allowed=True)

    id: str
    version: str = "2.0"
    primitives: tuple[Primitive, ...]
    constants: tuple[Any, ...] = Field(default_factory=lambda: (Fraction(1, 1), Fraction(2, 1)))
    input_dim: int = 2

    @classmethod
    def minimal_arithmetic(cls, input_dim: int = 2) -> DSL:
        """DSL_0: Strict generic minimal atomic primitives without high-level shortcuts."""
        return cls(
            id="DSL_0_MINIMAL",
            primitives=(PRIMITIVE_ADD, PRIMITIVE_SUB, PRIMITIVE_MUL, PRIMITIVE_DIV, PRIMITIVE_COPY),
            constants=(Fraction(1, 1), Fraction(2, 1)),
            input_dim=input_dim,
        )

    @classmethod
    def extended_babylonian(cls, input_dim: int = 2) -> DSL:
        """DSL_1: Historically attested primitives including square and reciprocal."""
        return cls(
            id="DSL_1_HISTORICAL",
            primitives=(PRIMITIVE_ADD, PRIMITIVE_SUB, PRIMITIVE_MUL, PRIMITIVE_DIV, PRIMITIVE_RECIPROCAL, PRIMITIVE_SQUARE),
            constants=(Fraction(1, 1), Fraction(2, 1), Fraction(60, 1)),
            input_dim=input_dim,
        )

    def enumerate_programs(self, max_depth: int) -> list[ASTNode]:
        """Exhaustively enumerate all well-formed ASTs up to max_depth."""
        if max_depth < 1:
            return []

        # Level 1: Terminals (Inputs + Constants)
        level_programs: dict[int, list[ASTNode]] = {1: []}
        for i in range(self.input_dim):
            level_programs[1].append(InputNode(index=i))
        for c in self.constants:
            level_programs[1].append(ConstNode(value=c))

        all_programs = list(level_programs[1])
        seen_canonical = {p.canonical_str() for p in all_programs}

        # Iteratively build depth d
        for d in range(2, max_depth + 1):
            level_programs[d] = []
            for prim in self.primitives:
                if prim.arity == 1:
                    for prev_p in level_programs[d - 1]:
                        node = OpNode(primitive=prim, args=(prev_p,))
                        c_str = node.canonical_str()
                        if c_str not in seen_canonical:
                            seen_canonical.add(c_str)
                            level_programs[d].append(node)
                            all_programs.append(node)

                elif prim.arity == 2:
                    for d1 in range(1, d):
                        for d2 in range(1, d):
                            if max(d1, d2) + 1 == d:
                                for p1 in level_programs[d1]:
                                    for p2 in level_programs[d2]:
                                        node = OpNode(primitive=prim, args=(p1, p2))
                                        c_str = node.canonical_str()
                                        if c_str not in seen_canonical:
                                            seen_canonical.add(c_str)
                                            level_programs[d].append(node)
                                            all_programs.append(node)

        return all_programs
