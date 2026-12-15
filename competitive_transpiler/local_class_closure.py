"""Lift local classes whose captured values can be stored on their instances."""

import ast
import symtable
from collections import Counter

from .names import NameGen
from .scopes import class_definition_loads, module_binding_counts


class _Rewrite(ast.NodeTransformer):
    def __init__(
        self,
        class_name: str,
        fields: dict[str, str],
        receiver: str | None = None,
    ):
        self.class_name = class_name
        self.fields = fields
        self.receiver = receiver

    def capture(self, name: str) -> ast.expr:
        if not self.receiver:
            return ast.Name(id=name, ctx=ast.Load())
        return ast.Attribute(
            value=ast.Name(id=self.receiver, ctx=ast.Load()),
            attr=self.fields[name],
            ctx=ast.Load(),
        )

    def visit_Name(self, node: ast.Name) -> ast.expr:
        if (
            self.receiver
            and node.id in self.fields
            and isinstance(node.ctx, ast.Load)
        ):
            return ast.copy_location(self.capture(node.id), node)
        return node

    def visit_Call(self, node: ast.Call) -> ast.Call:
        self.generic_visit(node)
        if isinstance(node.func, ast.Name) and node.func.id == self.class_name:
            node.args.extend(self.capture(name) for name in self.fields)
        return node


def lift_local_class_closures(tree: ast.Module, gen: NameGen) -> ast.Module:
    try:
        symbols = symtable.symtable(ast.unparse(tree), "<module>", "exec")
    except SyntaxError:
        return tree
    tables = {}

    def collect(table):
        for child in table.get_children():
            tables.setdefault((child.get_type(), child.get_name()), []).append(
                child
            )
            collect(child)

    collect(symbols)
    counts = Counter(
        n.name for n in ast.walk(tree) if isinstance(n, ast.ClassDef)
    )
    module_names = module_binding_counts(tree)
    lifted = []
    for fn in [n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)]:
        matches = tables.get(("function", fn.name), [])
        if len(matches) != 1:
            continue
        table = matches[0]
        local_classes = [s for s in fn.body if isinstance(s, ast.ClassDef)]
        if len(local_classes) != 1:
            continue
        for cls in local_classes:
            class_tables = tables.get(("class", cls.name), [])
            if (
                len(class_tables) != 1
                or counts[cls.name] != 1
                or cls.name in module_names
                or cls.bases
                or cls.keywords
                or cls.decorator_list
            ):
                continue
            ct = class_tables[0]
            methods = [s for s in cls.body if isinstance(s, ast.FunctionDef)]
            if any(
                not isinstance(s, (ast.FunctionDef, ast.Pass)) for s in cls.body
            ):
                continue
            if any(
                not m.args.args
                or m.args.posonlyargs
                or m.args.vararg
                or m.args.kwarg
                or m.args.kwonlyargs
                or any(
                    not isinstance(d, ast.Name) or d.id != "property"
                    for d in m.decorator_list
                )
                or any(
                    isinstance(
                        n, (ast.Nonlocal, ast.Global, ast.Lambda, ast.ClassDef)
                    )
                    for n in ast.walk(m)
                )
                or any(
                    isinstance(n, ast.FunctionDef) and n is not m
                    for n in ast.walk(m)
                )
                for m in methods
            ):
                continue
            init = next((m for m in methods if m.name == "__init__"), None)
            if init and init.args.defaults:
                continue
            captured = set()
            for child in ct.get_children():
                captured.update(
                    s.get_name() for s in child.get_symbols() if s.is_free()
                )
            captured.discard(cls.name)
            if any(
                any(
                    s.get_name() in captured and s.is_local()
                    for s in child.get_symbols()
                )
                for child in ct.get_children()
            ):
                continue
            if any(
                name not in table.get_identifiers()
                or not (
                    table.lookup(name).is_local()
                    or table.lookup(name).is_parameter()
                )
                for name in captured
            ):
                continue
            if class_definition_loads(cls) & captured:
                continue
            # A stored value is equivalent to a closure cell only if it is never rebound
            # after the class definition. Mutation of a captured object is fine.
            later = fn.body[fn.body.index(cls) + 1 :]
            if any(
                isinstance(n, ast.Name)
                and n.id in captured
                and isinstance(n.ctx, (ast.Store, ast.Del))
                for s in later
                for n in ast.walk(s)
            ):
                continue
            if any(
                isinstance(n, ast.Name)
                and n.id in captured
                and isinstance(n.ctx, (ast.Store, ast.Del))
                for m in methods
                for n in ast.walk(m)
            ):
                continue
            parents = {
                id(child): parent
                for parent in ast.walk(fn)
                for child in ast.iter_child_nodes(parent)
            }
            uses = [
                n
                for n in ast.walk(fn)
                if isinstance(n, ast.Name) and n.id == cls.name
            ]
            if any(
                not isinstance(n.ctx, ast.Load)
                or not (
                    isinstance(parent := parents[id(n)], ast.Call)
                    and parent.func is n
                    or isinstance(parent, ast.Subscript)
                )
                for n in uses
            ):
                continue
            if any(
                isinstance(n, ast.Call)
                and isinstance(n.func, ast.Name)
                and n.func.id == cls.name
                and (
                    n.keywords
                    or any(isinstance(a, ast.Starred) for a in n.args)
                )
                for n in ast.walk(fn)
            ):
                continue
            nested = [
                n
                for n in ast.walk(fn)
                if isinstance(n, ast.FunctionDef)
                and n is not fn
                and n not in methods
            ]
            if any(
                any(
                    a.arg in captured
                    for a in (
                        *f.args.posonlyargs,
                        *f.args.args,
                        *f.args.kwonlyargs,
                    )
                )
                or any(
                    isinstance(n, ast.Name)
                    and n.id in captured
                    and isinstance(n.ctx, (ast.Store, ast.Del))
                    for n in ast.walk(f)
                )
                for f in nested
            ):
                continue
            ordered = sorted(captured)
            fields = {
                name: gen.fresh("__local_capture_" + name) for name in ordered
            }
            params = {
                name: gen.fresh("__local_arg_" + name) for name in ordered
            }

            for m in methods:
                receiver = m.args.args[0].arg
                rewrite = _Rewrite(cls.name, fields, receiver)
                m.body = [rewrite.visit(s) for s in m.body]
            if init is None:
                init = ast.FunctionDef(
                    name="__init__",
                    args=ast.arguments(
                        posonlyargs=[],
                        args=[ast.arg(arg="self")],
                        kwonlyargs=[],
                        kw_defaults=[],
                        defaults=[],
                    ),
                    body=[ast.Pass()],
                    decorator_list=[],
                    type_params=[],
                )
                cls.body.insert(0, init)
            receiver = init.args.args[0].arg
            init.args.args.extend(ast.arg(arg=params[name]) for name in ordered)
            init.body[:0] = [
                ast.Assign(
                    targets=[
                        ast.Attribute(
                            value=ast.Name(id=receiver, ctx=ast.Load()),
                            attr=fields[name],
                            ctx=ast.Store(),
                        )
                    ],
                    value=ast.Name(id=params[name], ctx=ast.Load()),
                )
                for name in ordered
            ]
            fn.body.remove(cls)
            rewrite = _Rewrite(cls.name, fields)
            fn.body = [rewrite.visit(s) for s in fn.body]
            lifted.append(cls)
    if lifted:
        position = next(
            (
                i
                for i, s in enumerate(tree.body)
                if not isinstance(s, (ast.Import, ast.ImportFrom))
            ),
            len(tree.body),
        )
        tree.body[position:position] = lifted
        ast.fix_missing_locations(tree)
    return tree
