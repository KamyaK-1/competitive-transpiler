"""Evaluation order decisions independent of C++ expression rendering."""

from __future__ import annotations

import ast
from collections.abc import Sequence
from dataclasses import dataclass
from typing import TYPE_CHECKING

from .builtin_ops import UNARY_CONVERSIONS
from .errors import CompileError
from .types import TDict, TIter, TList, TTuple, Type, unopt

if TYPE_CHECKING:
    from .analysis import AnalysisResult

# Arguments may still have effects, including consuming an iterator.
PURE_BUILTINS = frozenset(
    "len abs round pow repr ascii slice callable format filter hash iter "
    "divmod __nn min max sum int float str bool sorted reversed list "
    "range any all map enumerate zip set dict".split()
).union(UNARY_CONVERSIONS)


def is_impure(e: ast.expr, analysis: AnalysisResult) -> bool:
    for node in ast.walk(e):
        if isinstance(node, ast.NamedExpr):
            return True
        if isinstance(node, ast.Subscript):
            base = analysis.expr_types.get(id(node.value))
            if isinstance(base, TDict) and base.kind == "default":
                return True  # Missing keys are inserted on lookup.
        if isinstance(node, ast.Call):
            # Inspect the source operand, not a dispatch arm's rewritten AST.
            if (
                not isinstance(node.func, ast.Name)
                or node.func.id not in PURE_BUILTINS
                or any(
                    isinstance(analysis.expr_types.get(id(a)), TIter)
                    for a in node.args
                )
            ):
                return True
    return False


@dataclass(frozen=True, slots=True)
class OrderPlan:
    # Positions, not node IDs: two occurrences must never be coalesced.
    temporaries: tuple[int, ...]

    @classmethod
    def operands(
        cls, exprs: Sequence[ast.expr], analysis: AnalysisResult
    ) -> OrderPlan:
        indices = tuple(
            i for i, e in enumerate(exprs) if not isinstance(e, ast.Constant)
        )
        if len(indices) >= 2 and any(
            is_impure(exprs[i], analysis) for i in indices
        ):
            return cls(indices)
        return INLINE

    @staticmethod
    def check_keywords(
        e: ast.Call, names: tuple[str, ...], analysis: AnalysisResult
    ) -> None:
        # Use source order rather than reconstructing it from parameter order.
        order = [
            names.index(k.arg)
            for k in e.keywords
            if k.arg is not None and k.arg in names
        ]
        if (
            order != sorted(order)
            and OrderPlan.operands(
                [k.value for k in e.keywords], analysis
            ).temporaries
        ):
            raise CompileError(
                "passing keyword arguments in a different order than the parameters is not supported because it changes evaluation order",
                e.lineno,
            )


INLINE = OrderPlan(())


@dataclass(frozen=True, slots=True)
class StarOrder:
    operands: tuple[ast.expr, ...]
    source: ast.expr
    snapshot: bool
    materialized: ast.expr | None
    count: tuple[int, bool] | None

    @classmethod
    def plan(
        cls,
        call: ast.Call,
        receiver: ast.expr | None,
        source_type: Type,
        materialized: ast.expr | None,
        count: tuple[int, bool] | None,
    ) -> StarOrder:
        star = call.args[-1]
        assert isinstance(star, ast.Starred)
        operands = list(call.args[:-1])
        if receiver is not None:
            operands.insert(0, receiver)
        operands.append(star.value)
        operands.extend(kw.value for kw in call.keywords)
        # CPython extends a fresh positional list before evaluating keywords.
        ty = unopt(source_type)
        snapshot = (
            len(call.args) > 1 and bool(call.keywords) and isinstance(ty, TList)
        )
        # A tuple may have become statically expandable in a later round.
        return cls(
            tuple(operands),
            star.value,
            snapshot,
            materialized,
            None if isinstance(ty, TTuple) else count,
        )
