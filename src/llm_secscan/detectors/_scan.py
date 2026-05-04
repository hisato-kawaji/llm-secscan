from __future__ import annotations

import ast
from pathlib import Path
from typing import Iterator


def iter_python_files(root: Path) -> Iterator[Path]:
    for p in root.rglob("*.py"):
        parts = set(p.parts)
        if parts & {".venv", "venv", "site-packages", "__pycache__", ".git"}:
            continue
        yield p


def imported_modules(path: Path) -> set[str]:
    return {m.split(".", 1)[0] for m in imported_full_modules(path)}


def imported_full_modules(path: Path) -> set[str]:
    try:
        tree = ast.parse(path.read_text(encoding="utf-8", errors="ignore"))
    except SyntaxError:
        return set()
    mods: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                mods.add(alias.name)
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                mods.add(node.module)
    return mods


def root_has_import(root: Path, target_top: str) -> bool:
    for f in iter_python_files(root):
        if target_top in imported_modules(f):
            return True
    return False


def root_has_full_import(root: Path, prefixes: tuple[str, ...]) -> bool:
    for f in iter_python_files(root):
        for m in imported_full_modules(f):
            if any(m == p or m.startswith(p + ".") for p in prefixes):
                return True
    return False
