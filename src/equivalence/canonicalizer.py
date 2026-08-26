"""Program Canonicalization and Multi-Level Equivalence Analysis."""

from __future__ import annotations
import random
from fractions import Fraction
from typing import Any, Optional, Sequence
from pydantic import BaseModel, ConfigDict, Field
from src.dsl.models import ASTNode, ConstNode, InputNode, OpNode
from src.typing.epistemic import EquivalenceType


class EquivalenceClass(BaseModel):
    """A group of candidate programs exhibiting formal equivalence."""
    model_config = ConfigDict(frozen=True, arbitrary_types_allowed=True)

    class_id: str
    representative_program: ASTNode
    member_programs: tuple[ASTNode, ...]
    equivalence_type: EquivalenceType
    diverges_out_of_sample: bool = False


class ProgramCanonicalizer:
    """Canonicalizer and equivalence classifier for DSL ASTs."""

    COMMUTATIVE_OPERATORS = {"ADD", "MUL"}

    @staticmethod
    def canonicalize(node: ASTNode) -> ASTNode:
        """Recursively reorder commutative operands to produce a unique normal form."""
        if isinstance(node, (ConstNode, InputNode)):
            return node

        if isinstance(node, OpNode):
            canon_args = tuple(ProgramCanonicalizer.canonicalize(arg) for arg in node.args)
            if node.primitive.name in ProgramCanonicalizer.COMMUTATIVE_OPERATORS and len(canon_args) == 2:
                # Sort arguments deterministically by canonical string
                if canon_args[0].canonical_str() > canon_args[1].canonical_str():
                    canon_args = (canon_args[1], canon_args[0])
            return OpNode(primitive=node.primitive, args=canon_args)

        return node

    @staticmethod
    def are_syntactically_equivalent(p1: ASTNode, p2: ASTNode) -> bool:
        c1 = ProgramCanonicalizer.canonicalize(p1)
        c2 = ProgramCanonicalizer.canonicalize(p2)
        return c1.canonical_str() == c2.canonical_str()

    @staticmethod
    def are_observationally_equivalent(
        p1: ASTNode,
        p2: ASTNode,
        observed_inputs: Sequence[Sequence[Any]],
    ) -> bool:
        """True if p1 and p2 evaluate to identical outputs on all observed training inputs."""
        for inp in observed_inputs:
            v1 = p1.evaluate(inp)
            v2 = p2.evaluate(inp)
            if v1 != v2:
                return False
        return True

    @staticmethod
    def are_functionally_equivalent(
        p1: ASTNode,
        p2: ASTNode,
        input_dim: int = 2,
        num_test_points: int = 40,
        seed: int = 42,
    ) -> bool:
        """Test functional equivalence over a wide pseudorandom rational domain."""
        rng = random.Random(seed)
        for _ in range(num_test_points):
            test_inp = tuple(Fraction(rng.randint(-50, 50), rng.randint(1, 10)) for _ in range(input_dim))
            v1 = p1.evaluate(test_inp)
            v2 = p2.evaluate(test_inp)
            if v1 is None and v2 is None:
                continue
            if v1 != v2:
                return False
        return True

    @staticmethod
    def partition_into_equivalence_classes(
        programs: Sequence[ASTNode],
        observed_inputs: Sequence[Sequence[Any]],
        input_dim: int = 2,
    ) -> list[EquivalenceClass]:
        """Partition programs into equivalence classes."""
        classes: list[list[ASTNode]] = []
        
        for p in programs:
            matched = False
            for c in classes:
                rep = c[0]
                if ProgramCanonicalizer.are_observationally_equivalent(p, rep, observed_inputs):
                    c.append(p)
                    matched = True
                    break
            if not matched:
                classes.append([p])

        result_classes: list[EquivalenceClass] = []
        for i, group in enumerate(classes):
            rep = min(group, key=lambda p: (p.complexity_bits(), p.node_count()))
            # Check if all members in group are functionally equivalent on broad domain
            is_func_eq = all(
                ProgramCanonicalizer.are_functionally_equivalent(rep, member, input_dim=input_dim)
                for member in group
            )
            is_syn_eq = all(
                ProgramCanonicalizer.are_syntactically_equivalent(rep, member)
                for member in group
            )

            if is_syn_eq:
                eq_type = EquivalenceType.SYNTACTIC
                diverges = False
            elif is_func_eq:
                eq_type = EquivalenceType.FUNCTIONAL
                diverges = False
            else:
                eq_type = EquivalenceType.OBSERVATIONAL
                diverges = True  # Identical on observed data, but diverges out of sample

            result_classes.append(
                EquivalenceClass(
                    class_id=f"EQ_CLASS_{i+1:02d}",
                    representative_program=rep,
                    member_programs=tuple(group),
                    equivalence_type=eq_type,
                    diverges_out_of_sample=diverges,
                )
            )

        return result_classes
