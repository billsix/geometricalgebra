#!/usr/bin/env python3
"""Wrap every hand-typed basis-blade label of the figures in ``with_basis_names``.

A string constant naming ``e_1`` (or ``e_{12}``) in e-notation, docstrings apart, becomes
``with_basis_names(<that constant>)`` and the module imports the function. Idempotent: a
constant already wrapped is left alone.
"""

import ast
import pathlib
import re

ROOT: pathlib.Path = pathlib.Path(__file__).resolve().parents[3]
# "\mathbf{e}_1", "\mathbf{e}}_{1}" and the like: a basis blade with its index
BLADE: re.Pattern[str] = re.compile(r"\\mathbf\{e\}\}?_\{?[0-9]")
NAME: str = "with_basis_names"


def targets(tree: ast.Module) -> list[ast.expr]:
    """The string constants and f-strings to wrap, outermost only."""
    skip: set[int] = set()
    node: ast.AST
    for node in ast.walk(tree):
        match node:
            case ast.Expr(value=ast.Constant()):  # a docstring
                skip.add(id(node.value))
            case ast.Call(func=ast.Name(id="with_basis_names"), args=[argument]):
                skip.add(id(argument))
            case ast.JoinedStr(values=parts):
                skip.update(id(part) for part in parts)
            case _:
                pass
    found: list[ast.expr] = []
    for node in ast.walk(tree):
        match node:
            case ast.Constant(value=str(text)) if id(node) not in skip:
                if BLADE.search(text):
                    found.append(node)
            case ast.JoinedStr(values=parts) if id(node) not in skip:
                if any(
                    isinstance(part, ast.Constant) and BLADE.search(str(part.value))
                    for part in parts
                ):
                    found.append(node)
            case _:
                pass
    return found


def add_import(source: str) -> str:
    """``source`` with ``with_basis_names`` imported from ``gacalc.base``."""
    if re.search(r"^from gacalc\.base import [^\n(]*\bwith_basis_names\b", source, re.M):
        return source
    lines: list[str] = source.split("\n")
    tree: ast.Module = ast.parse(source)
    imports: list[ast.Import | ast.ImportFrom] = [
        node for node in tree.body if isinstance(node, (ast.Import, ast.ImportFrom))
    ]
    # a line of its own; the format script's import sort merges it
    lines.insert(imports[-1].end_lineno or 0, f"from gacalc.base import {NAME}")
    return "\n".join(lines)


def main() -> None:
    """Rewrite the figure modules in place and report each file's count."""
    path: pathlib.Path
    package: pathlib.Path = ROOT / "src" / "gacalc"
    for path in sorted(
        [*(package / "epixscene").rglob("*.py"), package / "nbplotutils.py"]
    ):
        data: bytes = path.read_bytes()
        offsets: list[int] = [0]
        line: bytes
        for line in data.splitlines(keepends=True):
            offsets.append(offsets[-1] + len(line))
        spans: list[tuple[int, int]] = sorted(
            (
                (
                    offsets[node.lineno - 1] + node.col_offset,
                    offsets[(node.end_lineno or 0) - 1] + (node.end_col_offset or 0),
                )
                for node in targets(ast.parse(data))
            ),
            reverse=True,
        )
        if not spans:
            continue
        start: int
        end: int
        for start, end in spans:
            data = (
                data[:start]
                + f"{NAME}(".encode()
                + data[start:end]
                + b")"
                + data[end:]
            )
        path.write_text(add_import(data.decode()))
        print(f"{path.relative_to(ROOT)}: {len(spans)}")


if __name__ == "__main__":
    main()
