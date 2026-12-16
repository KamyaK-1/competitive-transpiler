"""Choose when a container handle can be borrowed rather than copied."""

from __future__ import annotations

import ast
from collections.abc import Iterable
from dataclasses import dataclass

from .inference_model import FuncInfo, Var
from .scopes import bound_names
from .types import TDict, TList, TSet, Type


@dataclass(frozen=True, slots=True)
class Representation:
    rebindable: frozenset[str]

    @classmethod
    def for_functions(cls, functions: Iterable[FuncInfo]) -> Representation:
        return cls(
            frozenset(
                name
                for fi in functions
                if fi.scope is not None
                for name in fi.scope.global_names | fi.scope.nonlocal_names
            )
        )

    def keeps_binding(self, base: ast.expr, region: Iterable[ast.AST]) -> bool:
        """No later expression can replace this named handle."""
        return (
            isinstance(base, ast.Name)
            and base.id not in self.rebindable
            and all(
                base.id not in bound_names(root, imports=True)
                for root in region
            )
        )

    def borrow_temporary(
        self, e: ast.expr, ty: Type, later: Iterable[ast.AST]
    ) -> bool:
        return isinstance(ty, (TList, TDict, TSet)) and self.keeps_binding(
            e, later
        )

    @staticmethod
    def borrows_parameter(fi: FuncInfo, parameter: Var) -> bool:
        # Generators retain arguments; methods may be dispatched indirectly.
        return (
            fi.kind == "func"
            and fi.cls is None
            and not fi.is_gen
            and isinstance(parameter.ty, (TList, TDict, TSet))
            and all(
                parameter.name not in bound_names(stmt, imports=True)
                for stmt in fi.node.body
            )
        )
