"""Prove that a local string list needs only its length and joined contents."""

from __future__ import annotations

import ast
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from .calls import BUILTIN
from .scopes import count_binds
from .types import STR, TDict, TList, TSet, TTuple

if TYPE_CHECKING:
    from .analysis import AnalysisResult
    from .inference_model import Scope


@dataclass(slots=True)
class JoinPlans:
    variables: set[int] = field(default_factory=set)
    initializers: dict[ast.stmt, ast.expr] = field(default_factory=dict)
    calls: dict[ast.Call, str] = field(default_factory=dict)
    extensions: set[ast.AugAssign] = field(default_factory=set)


def _assignment(stmt: ast.stmt) -> ast.Name | None:
    if isinstance(stmt, ast.Assign) and len(stmt.targets) == 1:
        target = stmt.targets[0]
    elif isinstance(stmt, ast.AnnAssign) and stmt.value is not None:
        target = stmt.target
    else:
        return None
    return target if isinstance(target, ast.Name) else None


def plan_join_builders(analysis: AnalysisResult) -> JoinPlans:
    plans = JoinPlans()
    for fi in analysis.func_order:
        if fi.scope is None or fi.is_gen:
            continue
        body = fi.node.body
        for index, stmt in enumerate(body):
            if (
                not isinstance(stmt, (ast.Assign, ast.AnnAssign))
                or not isinstance(stmt.value, ast.List)
                or stmt.value.elts
            ):
                continue
            target = _assignment(stmt)
            if not target:
                continue
            var = analysis.var_of(target, fi.scope, True)
            if not var or var.kind != "local" or var.ty != TList(STR):
                continue
            if _analyze(analysis, fi.scope, body, index, target, plans):
                plans.variables.add(id(var))
    return plans


def _stable_separator(
    analysis: AnalysisResult,
    scope: Scope,
    body: list[ast.stmt],
    index: int,
    nodes: list[ast.AST],
    sep: ast.expr,
) -> bool:
    # The builder needs the separator when the list is created, not at join.
    if isinstance(sep, ast.Constant):
        return isinstance(sep.value, str)
    if not isinstance(sep, ast.Name):
        return False
    var = analysis.var_of(sep, scope)
    if not var or var.ty != STR:
        return False
    binds = count_binds(nodes, sep.id)
    if var.kind == "param":
        return binds == 0
    return (
        var.kind == "local"
        and binds == 1
        and any(
            (target := _assignment(stmt)) and target.id == sep.id
            for stmt in body[:index]
        )
    )


def _truth_test(node: ast.AST, parents: dict[ast.AST, ast.AST]) -> bool:
    parent = parents.get(node)
    while isinstance(parent, ast.BoolOp):
        node, parent = parent, parents.get(parent)
    if isinstance(parent, ast.UnaryOp):
        return isinstance(parent.op, ast.Not)
    return (
        isinstance(parent, (ast.If, ast.While, ast.IfExp, ast.Assert))
        and parent.test is node
    )


def _extendable(analysis: AnalysisResult, expr: ast.expr) -> bool:
    # Don't materialize an arbitrary iterator: it may observe partial updates.
    ty = analysis.expr_types.get(id(expr))
    return ty == STR or (
        isinstance(ty, (TList, TSet, TDict, TTuple))
        and analysis.as_list_type(ty) == TList(STR)
    )


def _analyze(
    analysis: AnalysisResult,
    scope: Scope,
    body: list[ast.stmt],
    index: int,
    target: ast.Name,
    plans: JoinPlans,
) -> bool:
    # Require a single top-level consumer: Finish moves the accumulated bytes.
    # Reject captures even if the inner scope only appears to inspect length.
    calls: dict[ast.Call, str] = {}
    extensions: set[ast.AugAssign] = set()
    sep = None
    nodes: list[ast.AST] = []
    nested = (
        ast.FunctionDef,
        ast.AsyncFunctionDef,
        ast.ClassDef,
        ast.Lambda,
        ast.GeneratorExp,
        ast.ListComp,
        ast.SetComp,
        ast.DictComp,
    )
    for i, stmt in enumerate(body):
        group = list(ast.walk(stmt))
        nodes.extend(group)
        uses = [
            n
            for n in group
            if isinstance(n, ast.Name) and n.id == target.id and n is not target
        ]
        if not uses:
            continue
        if i <= index or sep is not None:
            return False
        parents = {c: p for p in group for c in ast.iter_child_nodes(p)}
        for use in uses:
            ancestor: ast.AST | None = use
            while ancestor is not None:
                if isinstance(ancestor, nested):
                    return False
                ancestor = parents.get(ancestor)
            parent = parents[use]
            if (
                isinstance(parent, ast.AugAssign)
                and parent.target is use
                and isinstance(parent.op, ast.Add)
                and _extendable(analysis, parent.value)
            ):
                extensions.add(parent)
                continue
            if _truth_test(use, parents):
                continue
            if isinstance(parent, ast.Attribute):
                call = parents.get(parent)
                if (
                    not isinstance(call, ast.Call)
                    or call.func is not parent
                    or not isinstance(parents.get(call), ast.Expr)
                    or call.keywords
                ):
                    return False
                method = parent.attr
                if method == "clear" and not call.args:
                    calls[call] = method
                    continue
                if (
                    method not in ("append", "extend")
                    or len(call.args) != 1
                    or isinstance(call.args[0], ast.Starred)
                ):
                    return False
                if method == "append":
                    if analysis.expr_types.get(id(call.args[0])) != STR:
                        return False
                elif not _extendable(analysis, call.args[0]):
                    return False
                calls[call] = method
                continue
            if (
                not isinstance(parent, ast.Call)
                or parent.args != [use]
                or parent.keywords
            ):
                return False
            plan = analysis.calls.get(parent)
            if (
                plan
                and plan.target.kind == BUILTIN
                and plan.target.ref in ("len", "bool")
            ):
                continue
            func = parent.func
            if not (
                isinstance(func, ast.Attribute)
                and func.attr == "join"
                and len(uses) == 1
                and isinstance(
                    stmt, (ast.Expr, ast.Assign, ast.AnnAssign, ast.Return)
                )
            ):
                return False
            sep = func.value
            calls[parent] = "join"
    if sep is None or count_binds(nodes, target.id) != 1 + len(extensions):
        return False
    if not _stable_separator(analysis, scope, body, index, nodes, sep):
        return False
    plans.initializers[body[index]] = sep
    plans.calls.update(calls)
    plans.extensions.update(extensions)
    return True
