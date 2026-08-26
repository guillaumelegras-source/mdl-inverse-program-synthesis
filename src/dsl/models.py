"""DSL AST definitions, evaluation semantics, and complexity tracking."""

from __future__ import annotations
from abc import ABC, abstractmethod
from typing import Any, Callable, Optional, Sequence
from fractions import Fraction
import math
from pydantic import BaseModel, ConfigDict, Field
from src.typing.epistemic import HistoricalStatus


class Primitive(BaseModel):
    """A strongly-typed, auditable primitive operation in a DSL."""
    model_config = ConfigDict(frozen=True, arbitrary_types_allowed=True)

    name: str
    description: str
    arity: int
    input_types: tuple[str, ...]
    output_type: str
    historical_status: HistoricalStatus
    complexity_cost: float = Field(description="MDL complexity cost in bits")
    power: str = Field(description="Category: LEAF, ARITHMETIC, COMBINE, CONTROL_FLOW, DEGENERATE")
    fn: Callable[..., Any] = Field(description="Pure execution callable")

    def __call__(self, *args: Any) -> Any:
        return self.fn(*args)


class ASTNode(BaseModel, ABC):
    """Abstract base class for all DSL AST nodes."""
    model_config = ConfigDict(frozen=True, arbitrary_types_allowed=True)

    @abstractmethod
    def evaluate(self, inputs: Sequence[Any]) -> Any:
        """Execute the AST node with given input values. Returns None on error."""
        pass

    @abstractmethod
    def complexity_bits(self) -> float:
        """Compute description length (MDL cost) in bits."""
        pass

    @abstractmethod
    def canonical_str(self) -> str:
        """Canonical string representation of the AST."""
        pass

    @abstractmethod
    def node_count(self) -> int:
        pass

    @abstractmethod
    def depth(self) -> int:
        pass


class ConstNode(ASTNode):
    """A constant literal leaf node."""
    value: Any
    cost: float = 2.0

    def evaluate(self, inputs: Sequence[Any]) -> Any:
        return self.value

    def complexity_bits(self) -> float:
        if isinstance(self.value, (int, Fraction)):
            num = abs(int(self.value)) if isinstance(self.value, int) else abs(self.value.numerator)
            return self.cost + math.log2(1 + num)
        return self.cost

    def canonical_str(self) -> str:
        return f"{self.value}"

    def node_count(self) -> int:
        return 1

    def depth(self) -> int:
        return 1


class InputNode(ASTNode):
    """An input variable reference leaf node."""
    index: int
    cost: float = 1.0

    def evaluate(self, inputs: Sequence[Any]) -> Any:
        if 0 <= self.index < len(inputs):
            return inputs[self.index]
        return None

    def complexity_bits(self) -> float:
        return self.cost

    def canonical_str(self) -> str:
        return f"x{self.index}"

    def node_count(self) -> int:
        return 1

    def depth(self) -> int:
        return 1


class OpNode(ASTNode):
    """An operator node executing a primitive function."""
    primitive: Primitive
    args: tuple[ASTNode, ...]

    def evaluate(self, inputs: Sequence[Any]) -> Any:
        eval_args = []
        for arg in self.args:
            val = arg.evaluate(inputs)
            if val is None:
                return None
            eval_args.append(val)
        try:
            return self.primitive(*eval_args)
        except Exception:
            return None

    def complexity_bits(self) -> float:
        return self.primitive.complexity_cost + sum(a.complexity_bits() for a in self.args)

    def canonical_str(self) -> str:
        args_str = ", ".join(a.canonical_str() for a in self.args)
        return f"{self.primitive.name}({args_str})"

    def node_count(self) -> int:
        return 1 + sum(a.node_count() for a in self.args)

    def depth(self) -> int:
        return 1 + (max((a.depth() for a in self.args), default=0))


class BranchNode(ASTNode):
    """A conditional branching node."""
    condition: ASTNode
    if_branch: ASTNode
    else_branch: ASTNode
    cost: float = 3.0

    def evaluate(self, inputs: Sequence[Any]) -> Any:
        cond_val = self.condition.evaluate(inputs)
        if cond_val is None:
            return None
        if cond_val > 0:
            return self.if_branch.evaluate(inputs)
        else:
            return self.else_branch.evaluate(inputs)

    def complexity_bits(self) -> float:
        return self.cost + self.condition.complexity_bits() + self.if_branch.complexity_bits() + self.else_branch.complexity_bits()

    def canonical_str(self) -> str:
        return f"IF({self.condition.canonical_str()} > 0, {self.if_branch.canonical_str()}, {self.else_branch.canonical_str()})"

    def node_count(self) -> int:
        return 1 + self.condition.node_count() + self.if_branch.node_count() + self.else_branch.node_count()

    def depth(self) -> int:
        return 1 + max(self.condition.depth(), self.if_branch.depth(), self.else_branch.depth())
