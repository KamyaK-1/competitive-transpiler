"""Read-only lookups shared by inference and the sealed analysis result."""

from __future__ import annotations

import ast
from typing import TYPE_CHECKING, TypeGuard

from .builtin_ops import UNARY_CONVERSIONS
from .classes import BINOP_DUNDERS, EXC_ALIASES, EXC_NAMES, ClassInfo
from .errors import CompileError
from .inference_model import FuncInfo, Scope, Var
from .libs import LIBS
from .stdlib import MODULE_PATHS
from .types import (
    BOOL,
    BOTTOM,
    BYTES,
    COMPLEX,
    FLOAT,
    INT,
    STR,
    BoundFuncRef,
    FuncRef,
    JoinError,
    TArray,
    TClass,
    TClassObj,
    TDeque,
    TDict,
    TFrozenSet,
    TFunc,
    TIter,
    TList,
    TOpt,
    TRange,
    TSet,
    TTuple,
    TUnion,
    TVTuple,
    Type,
    is_subclass,
    join,
)

if TYPE_CHECKING:
    from collections.abc import Mapping
    from typing import Protocol

    class QueryIndexes(Protocol):
        @property
        def classes(self) -> Mapping[str, ClassInfo]: ...
        @property
        def funcs(self) -> Mapping[str, FuncInfo]: ...
        @property
        def load_var(self) -> Mapping[int, Var]: ...
        @property
        def store_var(self) -> Mapping[int, Var]: ...
        @property
        def native(self) -> Mapping[str, str]: ...
        @property
        def module_fields(self) -> Mapping[tuple[str, str], str]: ...
        @property
        def scope_class(self) -> Mapping[int, str]: ...
        @property
        def ref_sigs(self) -> Mapping[FuncRef, tuple[tuple, Type]]: ...


class Queries:
    __slots__ = ()
    if TYPE_CHECKING:

        @property
        def _indexes(self) -> QueryIndexes: ...

    def func_of(self, name: str, scope: Scope | None) -> FuncInfo | None:
        """The function a name refers to, searched from inner to outer functions, then module functions."""
        sc = scope
        while sc is not None:
            if name in sc.local_funcs:
                return sc.local_funcs[name]
            if name in sc.cond_funcs:
                return sc.cond_funcs[name][0]
            sc = sc.parent
        return self._indexes.funcs.get(name)

    def var_of(
        self, node: ast.Name, scope: Scope, store: bool = False
    ) -> Var | None:
        """The variable a Name node refers to. Split variables are decided per position (node)."""
        v = (self._indexes.store_var if store else self._indexes.load_var).get(
            id(node)
        )
        if v is not None:
            return v
        return scope.lookup(node.id)

    def is_open_stdin(self, e: ast.Call, scope: Scope | None) -> bool:
        """Whether this is `open(0)` (opening stdin)."""
        f = e.func
        path = self.native_path(f, scope)
        if path != "builtins.open":
            if path is not None or not (
                isinstance(f, ast.Name)
                and f.id == "open"
                and f.id not in self._indexes.funcs
            ):
                return False
            if scope is not None and self.var_of(f, scope) is not None:
                return False
        a = e.args[0] if len(e.args) == 1 and not e.keywords else None
        if isinstance(a, ast.NamedExpr) and isinstance(
            a.target, ast.Name
        ):  # open(x := 0): assign 0 to x and open stdin
            a = a.value
        return (
            isinstance(a, ast.Constant)
            and a.value == 0
            and type(a.value) is int
        )

    def native_path(self, e: ast.expr, scope: Scope | None) -> str | None:
        """The path if the expression refers to a standard-library name (`math.sqrt`, `sys.stdin.readline`, `gcd`, etc.)."""
        if isinstance(e, ast.Name):
            if e.id not in self._indexes.native or e.id in self._indexes.funcs:
                return None
            if scope is not None and self.var_of(e, scope) is not None:
                return None  # a user variable with the same name exists
            return self._indexes.native[e.id]
        if isinstance(e, ast.Attribute):
            if isinstance(e.value, ast.Name) and e.value.id == "self":
                cls = self.class_of_scope(scope)
                path = (
                    self._indexes.module_fields.get((cls, e.attr))
                    if cls is not None
                    else None
                )
                if path is not None:
                    return path
            if isinstance(e.value, ast.Call) and self.is_open_stdin(
                e.value, scope
            ):
                base: str | None = "sys.__stdin__"
            else:
                base = self.native_path(e.value, scope)
            if base is not None and base in MODULE_PATHS:
                return f"{base}.{e.attr}"
        return None

    def class_of_scope(self, scope: Scope | None) -> str | None:
        while scope is not None:
            name = self._indexes.scope_class.get(id(scope))
            if name is not None:
                return name
            scope = scope.parent
        return None

    def is_module_field(self, e: ast.Attribute, scope: Scope | None) -> bool:
        return (
            isinstance(e.value, ast.Name)
            and e.value.id == "self"
            and (self.class_of_scope(scope), e.attr)
            in self._indexes.module_fields
        )

    def class_ref(self, e: ast.expr, scope) -> ClassInfo | None:
        """If the expression refers to the class itself (class name or classmethod cls), that class."""
        if isinstance(e, ast.Name):
            v = self.var_of(e, scope)
            if v is None:
                return self._indexes.classes.get(e.id)
            if isinstance(v.ty, TClassObj):
                return self._indexes.classes[v.ty.name]
        return None

    def dunder(self, t: Type, name: str):
        if isinstance(t, TClass):
            return self._indexes.classes[t.name].methods.get(name)
        return None

    def descendants(self, ci: ClassInfo) -> list[ClassInfo]:
        out: list[ClassInfo] = []
        for c in ci.children:
            out.append(c)
            out += self.descendants(c)
        return out

    def cv_overriders(self, ci: ClassInfo, attr: str) -> list[ClassInfo]:
        """Derived classes of ci that newly redefine class variable attr."""
        return [d for d in self.descendants(ci) if attr in d.own_class_vars]

    def family_of(self, fi: FuncInfo) -> list[FuncInfo]:
        """The override family of a method (the root and all overrides), or just the method if it is not overridden."""
        root = fi.virtual_root or fi
        return [root] + list(root.overrides)

    def binop_method(self, op, lt: Type, rt: Type):
        """The method called by binary operation `lt op rt` and its argument type (excluding self): (method, argument type), or (None, None).

        If the left side is a class and has a forward method (__add__, etc.), use it. Otherwise, when the right side is a class, use the right class's reflected method
        (__radd__, etc.) with the right side as self and the left side as other. Reflected methods are used only when the left side is int, float, bool, or a class
        (other left-side types may involve Python-specific behavior before trying their own operation, so they are not handled).
        """
        name = BINOP_DUNDERS.get(type(op))
        if name is None:
            return None, None
        if isinstance(lt, TClass):
            fi = self._indexes.classes[lt.name].methods.get(name)
            if fi is not None:
                return fi, rt
        if isinstance(rt, TClass) and (
            isinstance(lt, TClass) or lt in (INT, FLOAT, BOOL)
        ):
            fi = self._indexes.classes[rt.name].methods.get("__r" + name[2:])
            if fi is not None:
                return fi, lt
        return None, None

    def exc_name(self, e: ast.expr, scope: Scope) -> str | None:
        """The built-in exception type name if the name refers to one (aliases map to the canonical name)."""
        if self.native_path(e, scope) == "io.UnsupportedOperation":
            return "UnsupportedOperation"
        if (
            isinstance(e, ast.Name)
            and e.id in EXC_NAMES
            and self.var_of(e, scope) is None
            and e.id not in self._indexes.funcs
            and e.id not in self._indexes.classes
        ):
            return EXC_ALIASES.get(e.id, e.id)
        return None

    def exc_class(self, e: ast.expr, scope: Scope):
        """The user-defined exception class if the name refers to one."""
        if isinstance(e, ast.Name) and self.var_of(e, scope) is None:
            ci = self._indexes.classes.get(e.id)
            if ci is not None and ci.is_exc:
                return ci
        return None

    def ref_sig(self, ref: FuncRef) -> tuple[tuple | None, Type]:
        """Argument and return types of ref (call records combined with the def declaration)."""
        params, ret = self._indexes.ref_sigs.get(ref, (None, BOTTOM))
        node = ref.node
        fi = (
            self.func_of(node.id, ref.scope)
            if isinstance(node, ast.Name)
            else None
        )
        if fi is not None:
            declared = tuple(p.ty for p in fi.params)
            try:
                params = (
                    declared
                    if params is None
                    else tuple(join(a, b) for a, b in zip(params, declared))
                )
                ret = join(ret, fi.ret)
            except JoinError:
                pass
        return params, ret

    def resolve_funcs(self, t: Type) -> Type:
        """Reflect the parameter and return types of all candidate functions into TFunc before converting to C++."""
        if isinstance(t, TFunc):
            params, ret = t.params, t.ret
            for ref in t.refs:
                p, r = self.ref_sig(
                    ref.function if isinstance(ref, BoundFuncRef) else ref
                )
                if p is not None and isinstance(ref, BoundFuncRef):
                    p = p[1:]
                try:
                    if p is not None:
                        params = (
                            p
                            if params is None
                            else tuple(join(a, b) for a, b in zip(params, p))
                        )
                    ret = join(ret, r)
                except JoinError:
                    pass
            return TFunc(t.refs, params, ret)
        if isinstance(t, TFrozenSet):
            return TFrozenSet(self.resolve_funcs(t.elem))
        for kind in (TList, TSet, TDeque, TIter, TVTuple):
            if isinstance(t, kind):
                return kind(self.resolve_funcs(t.elem))
        if isinstance(t, TOpt):
            return TOpt(self.resolve_funcs(t.inner))
        if isinstance(t, TDict):
            return TDict(
                self.resolve_funcs(t.key), self.resolve_funcs(t.val), t.kind
            )
        if isinstance(t, TTuple):
            return TTuple(tuple(self.resolve_funcs(e) for e in t.elems))
        return t

    @staticmethod
    def is_pure_ref(e: ast.expr) -> bool:
        """An expression with no side effects that can be skipped without changing the result (names, attribute chains, constants)."""
        if isinstance(e, ast.Constant):
            return True
        if isinstance(e, ast.Name):
            return True
        return isinstance(e, ast.Attribute) and Queries.is_pure_ref(e.value)

    def terminates(self, s: ast.stmt, scope: Scope) -> bool:
        """Whether execution cannot continue after statement s (return, raise, sys.exit, non-terminating loop, etc.)."""
        if isinstance(s, (ast.Return, ast.Raise)):
            return True
        if isinstance(s, ast.Expr) and isinstance(s.value, ast.Call):
            return self.native_path(s.value.func, scope) == "sys.exit"
        if isinstance(s, ast.If):
            return (
                bool(s.orelse)
                and not self.can_fall_through(s.body, scope)
                and not self.can_fall_through(s.orelse, scope)
            )
        if isinstance(s, ast.Try):
            # Whether the body and else finish and every except finishes, or finally finishes
            body_ends = not self.can_fall_through(s.body + s.orelse, scope)
            handlers_end = all(
                not self.can_fall_through(h.body, scope) for h in s.handlers
            )
            return (body_ends and handlers_end) or (
                bool(s.finalbody)
                and not self.can_fall_through(s.finalbody, scope)
            )
        if isinstance(s, ast.While):
            always = isinstance(s.test, ast.Constant) and bool(s.test.value)
            has_break = any(
                isinstance(n, ast.Break)
                for st in s.body
                for n in ast.walk(st)
                if not isinstance(n, (ast.For, ast.While))
            )
            return always and not has_break
        return False

    def can_fall_through(self, stmts: list[ast.stmt], scope: Scope) -> bool:
        """Whether execution of a statement list can reach the point after it (for a function, fall through to an implicit None)."""
        return not any(self.terminates(s, scope) for s in stmts)

    def isinstance_specs(
        self, spec: ast.expr, scope: Scope, node: ast.AST
    ) -> list[tuple[str, object]]:
        """Turn the second isinstance argument (class name, built-in type name, or tuple of them) into ('class', ClassInfo) / ('builtin', name) items."""
        items = spec.elts if isinstance(spec, ast.Tuple) else [spec]
        out: list[tuple[str, object]] = []
        for it in items:
            if (
                isinstance(it, ast.Name)
                and it.id in self._indexes.classes
                and self.var_of(it, scope) is None
            ):
                out.append(("class", self._indexes.classes[it.id]))
            elif (
                isinstance(it, ast.Name)
                and it.id in self.ISINSTANCE_BUILTINS
                and self.var_of(it, scope) is None
                and it.id not in self._indexes.classes
            ):
                out.append(("builtin", it.id))
            elif isinstance(it, ast.Attribute) and self.native_path(
                it, scope
            ) in ("types.GeneratorType", "types.FunctionType"):
                out.append(("builtin", it.attr))
            else:
                raise CompileError(
                    "isinstance second argument must be a class name or int / float / str / bool / list / dict / set / tuple / bytes / slice, "
                    "or a tuple of them",
                    getattr(node, "lineno", None),
                )
        return out

    def union_type_tests(
        self, st: TUnion, specs, exact: bool
    ) -> list[bool | None]:
        """Return the isinstance result per union arm, or None for inheritance."""
        return [self.type_test(a, a, specs, exact, arm=True) for a in st.arms]

    def is_python_function_type(self, t: Type) -> bool:
        """Whether t is the type of a Python-level function (types.FunctionType), not a builtin or a bound method."""
        if not isinstance(t, TFunc) or not t.refs:
            return False
        for r in t.refs:
            if isinstance(r, BoundFuncRef):
                return False
            if isinstance(r.node, (ast.FunctionDef, ast.Lambda)):
                continue
            if isinstance(r.node, ast.Name):
                fi = self.func_of(r.node.id, r.scope)
                if fi is None or fi.cls is not None:
                    return False
                continue
            return False
        return True

    def type_test(
        self, st: Type, raw: Type, specs, exact: bool, arm: bool = False
    ) -> bool | None:
        results: list[bool | None] = []
        for kind, ref in specs:
            if kind == "class":
                if not isinstance(st, TClass):
                    results.append(
                        False
                    )  # a non-class value is not an instance of a class
                elif (
                    exact
                    and st.name != ref.name
                    and not is_subclass(ref.name, st.name)
                ):
                    results.append(False)
                elif (
                    exact
                    and st.name == ref.name
                    and not ref.children
                    and not st.nullable
                ):
                    results.append(True)
                elif (
                    not exact
                    and is_subclass(st.name, ref.name)
                    and not st.nullable
                ):
                    results.append(True)
                elif (
                    not exact
                    and not is_subclass(st.name, ref.name)
                    and not is_subclass(ref.name, st.name)
                ):
                    results.append(False)
                else:
                    results.append(
                        None
                    )  # inheritance and nullness are decided at runtime
                continue
            if isinstance(st, TClass):
                results.append(False)
                continue
            if (
                ref == "GeneratorType"
            ):  # only generator-backed iterators are generators; decided at runtime
                results.append(None if isinstance(st, TIter) else False)
                continue
            m = {
                "int": st == INT or (not exact and st == BOOL),
                "float": st == FLOAT,
                "complex": st == COMPLEX,
                "str": st == STR,
                "bool": st == BOOL,
                "bytes": st == BYTES,
                "list": isinstance(st, TList)
                and not isinstance(st, TArray)
                or (not exact and isinstance(st, TArray)),
                "dict": isinstance(st, TDict),
                "set": isinstance(st, TSet),
                "tuple": isinstance(st, (TTuple, TVTuple)),
                "slice": st == LIBS.slice_type(),
                "range": isinstance(st, TRange),
                "FunctionType": self.is_python_function_type(st),
            }[ref]
            results.append(bool(m))
        if isinstance(
            raw, TOpt
        ):  # Optional can be true only with a value: decide only when false is certain
            return False if all(r is False for r in results) else None
        if any(r is True for r in results):
            return True
        return False if all(r is False for r in results) else None

    @staticmethod
    def const_index(sl: ast.expr) -> int | None:
        if (
            isinstance(sl, ast.Constant)
            and isinstance(sl.value, int)
            and not isinstance(sl.value, bool)
        ):
            return sl.value
        if (
            isinstance(sl, ast.UnaryOp)
            and isinstance(sl.op, ast.USub)
            and isinstance(sl.operand, ast.Constant)
            and isinstance(sl.operand.value, int)
        ):
            return -sl.operand.value
        return None

    @staticmethod
    def const_tuple_slice(node: ast.AST, length: int) -> range | None:
        if isinstance(node, ast.Slice):
            parts = [node.lower, node.upper, node.step]
        elif (
            isinstance(node, ast.Call)
            and not node.keywords
            and 1 <= len(node.args) <= 3
        ):
            parts = (
                [None, node.args[0], None]
                if len(node.args) == 1
                else [
                    node.args[0],
                    node.args[1],
                    node.args[2] if len(node.args) == 3 else None,
                ]
            )
        else:
            return None
        values = []
        for part in parts:
            if part is None or (
                isinstance(part, ast.Constant) and part.value is None
            ):
                values.append(None)
            else:
                try:
                    value = ast.literal_eval(part)
                except (ValueError, TypeError):
                    return None
                if not isinstance(value, int):
                    return None
                values.append(value)
        if values[2] == 0:
            return None
        return range(*slice(*values).indices(length))

    @staticmethod
    def has_nested_spec(spec: ast.expr | None) -> TypeGuard[ast.expr]:
        """Whether an f-string format spec contains nested `{}` (the {n} in f"{x:0{n}b}")."""
        return isinstance(spec, ast.JoinedStr) and any(
            isinstance(x, ast.FormattedValue) for x in spec.values
        )

    @staticmethod
    def format_spec_text(spec: ast.expr | None) -> str:
        """The f-string format spec text (".2f" for `:.2f`); use has_nested_spec for specs containing nested `{}`."""
        if spec is None:
            return ""
        if isinstance(spec, ast.JoinedStr) and all(
            isinstance(x, ast.Constant) and isinstance(x.value, str)
            for x in spec.values
        ):
            return "".join(x.value for x in spec.values)  # type: ignore[attr-defined]
        raise CompileError(
            "nested {} in a format spec is not supported",
            getattr(spec, "lineno", None),
        )

    def int_base_arg(self, e: ast.Call) -> ast.expr | None:
        """The base of int(s, base) (positional or base=), or None."""
        if len(e.args) == 2 and not e.keywords:
            return e.args[1]
        if (
            len(e.args) == 1
            and len(e.keywords) == 1
            and e.keywords[0].arg == "base"
        ):
            return e.keywords[0].value
        return None

    def is_dict_fromkeys(self, e: ast.Call, scope: Scope) -> bool:
        f = e.func
        if not (isinstance(f, ast.Attribute) and f.attr == "fromkeys"):
            return False
        v = f.value
        builtin_dict = (
            "dict" not in self._indexes.funcs
            and "dict" not in self._indexes.classes
        )
        if isinstance(v, ast.Name):
            return (
                v.id == "dict"
                and self.var_of(v, scope) is None
                and builtin_dict
            )
        if isinstance(v, ast.Dict) and not v.keys:
            # `dict()` is rewritten to an empty dict literal.
            return builtin_dict
        if isinstance(v, ast.Call):
            # dict().fromkeys(...) also builds a fresh dict.
            return (
                isinstance(v.func, ast.Name)
                and v.func.id == "dict"
                and not v.args
                and not v.keywords
                and self.var_of(v.func, scope) is None
                and builtin_dict
            )
        return False

    def is_cmp_key(
        self, f: ast.expr, scope: Scope | None
    ) -> TypeGuard[ast.Call]:
        """Whether this is a `cmp_to_key(comparison_function)` key."""
        return (
            isinstance(f, ast.Call)
            and len(f.args) == 1
            and not f.keywords
            and self.native_path(f.func, scope) == "functools.cmp_to_key"
        )

    # Builtins usable as values (fn_ret can decide the call result type).
    FUNC_BUILTINS = frozenset(
        {
            "int",
            "float",
            "complex",
            "str",
            "bool",
            "len",
            *UNARY_CONVERSIONS,
            "round",
            "repr",
            "abs",
            "max",
            "min",
            "sum",
            "any",
            "all",
            "list",
            "tuple",
            "input",
            "print",
            "exit",
            "range",
        }
    )

    # Built-in type names allowed as the second isinstance argument.
    ISINSTANCE_BUILTINS = frozenset(
        {
            "int",
            "float",
            "complex",
            "str",
            "bool",
            "list",
            "dict",
            "set",
            "tuple",
            "bytes",
            "slice",
            "range",
            "GeneratorType",
            "FunctionType",
        }
    )
