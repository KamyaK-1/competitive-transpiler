"""Immutable facts for one normalized AST, captured after final inference."""

from __future__ import annotations

import ast
from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType
from typing import TYPE_CHECKING, Literal

from .calls import CLASS, USER, NamedTarget, SimpleTarget
from .iterable_types import iterable_type
from .order import StarOrder
from .queries import Queries
from .types import BOTTOM, TClass, TList, Type

if TYPE_CHECKING:
    from .classes import ClassInfo
    from .infer import Infer
    from .inference_model import FuncInfo, Scope, Var
    from .strings import FormatPlan
    from .types import FuncRef
    from .unions import UnionDispatch, UnionDispatchStmt


@dataclass(frozen=True, slots=True)
class UserFunction:
    definition: int
    parameters: tuple[Type, ...]
    result: Type
    kind: Literal["user"] = USER


@dataclass(frozen=True, slots=True)
class Constructor:
    name: str
    kind: Literal["class"] = CLASS


@dataclass(frozen=True, slots=True)
class CallPlan:
    target: UserFunction | Constructor | NamedTarget | SimpleTarget
    # Parameter order, including default values and synthetic packing nodes.
    # None means this operation does not bind a Python parameter list.
    bound: tuple[ast.expr, ...] | None
    result: Type | None
    star: StarOrder | None

    def arguments(self) -> tuple[ast.expr, ...]:
        assert self.bound is not None, "missing parameter binding"
        return self.bound


@dataclass(frozen=True, slots=True)
class AnalysisResult(Queries):
    @property
    def _indexes(self):
        return self

    expr_types: Mapping[int, Type]
    # Name occurrence -> (variable identity, storage type), not the narrowed type.
    loads: Mapping[ast.Name, tuple[int, Type]]
    calls: Mapping[ast.Call, CallPlan]
    aug_results: Mapping[ast.AugAssign, Type]
    iterator_returns: Mapping[str, Type]
    classes: Mapping[str, ClassInfo]
    funcs: Mapping[str, FuncInfo]
    load_var: Mapping[int, Var]
    store_var: Mapping[int, Var]
    native: Mapping[str, str]
    module_fields: Mapping[tuple[str, str], str]
    scope_class: Mapping[int, str]
    ref_sigs: Mapping[FuncRef, tuple[tuple, Type]]
    tree: ast.Module
    module_scope: Scope
    module_stmts: tuple[ast.stmt, ...]
    func_order: tuple[FuncInfo, ...]
    func_by_node: Mapping[int, FuncInfo]
    comp_scopes: Mapping[int, Scope]
    used_libs: frozenset[str]
    aug_extend: Mapping[int, ast.stmt]
    callable_results: Mapping[int, bool]
    chain_lowered: Mapping[int, ast.expr]
    static_conds: Mapping[int, bool]
    eta_nodes: Mapping[int, ast.Lambda]
    bound_class_attributes: frozenset[int]
    kwargs_pops: Mapping[int, Type]
    builtin_class_refs: Mapping[int, str]
    exit_callback_calls: Mapping[int, ast.Call]
    dunder_calls: Mapping[int, ast.expr]
    fn_arg_types: Mapping[int, Type]
    none_binops: Mapping[int, str]
    str_args: Mapping[int, tuple]
    percent_plans: Mapping[int, tuple]
    format_plans: Mapping[int, FormatPlan]
    union_seen: bool
    union_narrow: Mapping[int, tuple[Type, Type, str]]
    union_applied: frozenset[int]
    union_memo: Mapping[
        int, tuple[tuple[Type, ...], UnionDispatch | UnionDispatchStmt]
    ]

    def as_list_type(self, t: Type) -> TList | None:
        return iterable_type(t, self._class_iter)

    def _class_iter(self, t: TClass) -> TList | None:
        result = self.iterator_returns.get(t.name)
        if result is None:
            return None
        return TList(BOTTOM) if result == BOTTOM else self.as_list_type(result)

    @classmethod
    def seal(cls, inf: Infer) -> AnalysisResult:
        """Freeze indexes; borrow the AST and symbol graph without copying identities."""
        signatures: dict[int, UserFunction] = {}
        calls: dict[ast.Call, CallPlan] = {}
        for node, resolved in inf.call_targets.items():
            if resolved.kind == USER:
                fi = resolved.ref
                key = id(fi.node)
                if key not in signatures:
                    signatures[key] = UserFunction(
                        key, tuple(p.ty for p in fi.params), fi.ret
                    )
                target = signatures[key]
            elif resolved.kind == CLASS:
                target = Constructor(resolved.ref.name)
            else:
                target = resolved
            bound = inf.bound.get(id(node))
            star = None
            if (
                bound is not None
                and node.args
                and isinstance(node.args[-1], ast.Starred)
            ):
                star = StarOrder.plan(
                    node,
                    inf.star_receivers.get(node),
                    inf.expr_types[id(node.args[-1].value)],
                    inf.star_seq_nodes.get(id(node)),
                    inf.star_arg_counts.get(id(node)),
                )
            calls[node] = CallPlan(
                target,
                tuple(bound) if bound is not None else None,
                inf.expr_types.get(id(node)),
                star,
            )
        loads = {
            node: (id(var), var.ty) for node, var in inf.argument_vars.items()
        }
        return cls(
            expr_types=MappingProxyType(inf.expr_types.copy()),
            loads=MappingProxyType(loads),
            calls=MappingProxyType(calls),
            aug_results=MappingProxyType(inf.aug_results.copy()),
            iterator_returns=MappingProxyType(
                {
                    name: ci.methods["__iter__"].ret
                    for name, ci in inf.classes.items()
                    if "__iter__" in ci.methods
                }
            ),
            classes=MappingProxyType(inf.classes),
            funcs=MappingProxyType(inf.funcs),
            load_var=MappingProxyType(inf.load_var),
            store_var=MappingProxyType(inf.store_var),
            native=MappingProxyType(inf.native),
            module_fields=MappingProxyType(inf.module_fields),
            scope_class=MappingProxyType(inf.scope_class),
            ref_sigs=MappingProxyType(inf.ref_sigs),
            tree=inf.tree,
            module_scope=inf.module_scope,
            module_stmts=tuple(inf.module_stmts),
            func_order=tuple(inf.func_order),
            func_by_node=MappingProxyType(inf.func_by_node),
            comp_scopes=MappingProxyType(inf.comp_scopes),
            used_libs=frozenset(inf.used_libs),
            aug_extend=MappingProxyType(inf.aug_extend),
            callable_results=MappingProxyType(inf.callable_results),
            chain_lowered=MappingProxyType(inf.chain_lowered),
            static_conds=MappingProxyType(inf.static_conds),
            eta_nodes=MappingProxyType(inf.eta_nodes),
            bound_class_attributes=frozenset(inf.bound_class_attributes),
            kwargs_pops=MappingProxyType(inf.kwargs_pops),
            builtin_class_refs=MappingProxyType(inf.builtin_class_refs),
            exit_callback_calls=MappingProxyType(inf.exit_callback_calls),
            dunder_calls=MappingProxyType(inf.dunder_calls),
            fn_arg_types=MappingProxyType(inf.fn_arg_types),
            none_binops=MappingProxyType(inf.none_binops),
            str_args=MappingProxyType(inf.str_args),
            percent_plans=MappingProxyType(inf.percent_plans),
            format_plans=MappingProxyType(inf.format_plans),
            union_seen=inf.union_seen,
            union_narrow=MappingProxyType(inf.union_narrow),
            union_applied=frozenset(inf.union_applied),
            union_memo=MappingProxyType(inf.union_memo),
        )
