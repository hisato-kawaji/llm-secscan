from __future__ import annotations

import ast


def call_func_name(node: ast.Call) -> str:
    f = node.func
    if isinstance(f, ast.Name):
        return f.id
    if isinstance(f, ast.Attribute):
        return f.attr
    return ""


def call_full_name(node: ast.Call) -> str:
    parts: list[str] = []
    f = node.func
    while isinstance(f, ast.Attribute):
        parts.append(f.attr)
        f = f.value
    if isinstance(f, ast.Name):
        parts.append(f.id)
    return ".".join(reversed(parts))


def kw(node: ast.Call, name: str) -> ast.expr | None:
    for k in node.keywords:
        if k.arg == name:
            return k.value
    return None


def literal_str(node: ast.AST | None) -> str | None:
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    return None


def collect_module_consts(tree: ast.Module) -> dict[str, ast.expr]:
    table: dict[str, ast.expr] = {}
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for tgt in node.targets:
                if isinstance(tgt, ast.Name):
                    table[tgt.id] = node.value
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name) and node.value is not None:
            table[node.target.id] = node.value
    return table


def resolve(node: ast.expr | None, consts: dict[str, ast.expr]) -> ast.expr | None:
    seen: set[str] = set()
    cur = node
    while isinstance(cur, ast.Name) and cur.id in consts and cur.id not in seen:
        seen.add(cur.id)
        cur = consts[cur.id]
    return cur


def literal_str_r(node: ast.AST | None, consts: dict[str, ast.expr]) -> str | None:
    if isinstance(node, ast.expr):
        node = resolve(node, consts)
    return literal_str(node)
