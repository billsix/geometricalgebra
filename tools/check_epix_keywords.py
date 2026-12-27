#!/usr/bin/env python3
# Copyright (c) 2025-2026 William Emerison Six
# SPDX-License-Identifier: LGPL-2.1-only
#
# This library is free software; you can redistribute it and/or modify
# it under the terms of the GNU Lesser General Public License, version
# 2.1, as published by the Free Software Foundation.
#
# This library is distributed in the hope that it will be useful, but
# WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the GNU
# Lesser General Public License (the LICENSE file in this repository)
# for more details.

"""Every argument in the book's ePiX figure files is passed by keyword -- check or fix.

The figures under ``book/figures/epix/`` and their shared helpers in
``src/gacalc/epixscene/`` read like a scene description, so a call
such as ``epix.label(at=head, offset=Point(x=7, y=0), text="$x$", align=...)`` says
what each value is; ``polar(1, BETA)`` does not. This tool walks each figure file's
AST and reports every positional argument to a figure call: a call into the
``epix`` binding (parameter names in ``KNOWN``, from its ``nb::arg`` names) or to a
module-level function of the figure helpers (parameter names read from the helpers'
source, so they cannot fall behind). A helper call is recognized through the file's
own imports from ``gacalc.epixscene``, never by its bare name, since gacalc has
functions of the same names. With ``--fix`` it inserts the ``name=`` in front of
each one (text edits from the end of the file backwards, so positions stay valid),
leaving comments and layout alone -- run ``ruff format`` afterwards.

An ``epix`` call that ``KNOWN`` does not list is reported as "unknown" and never
rewritten: extend the table instead of guessing. Every other call (``math``,
``sympy``, gacalc, a local callable) is not a figure call and is left alone.

Usage: ``python tools/check_epix_keywords.py [--fix] [PATH ...]``
(default: every ``*.py`` under book/figures/epix and, at any depth, under
src/gacalc/epixscene, plus the notebooks that mention ``epix``). Exit 1 if any
positional argument remains.
"""

from __future__ import annotations

import argparse
import ast
from collections.abc import Sequence
from pathlib import Path

REPO: Path = Path(__file__).resolve().parents[1]
FIGURES: Path = REPO / "book" / "figures" / "epix"
HELPERS: Path = REPO / "src" / "gacalc" / "epixscene"
NOTEBOOKS: Path = REPO / "notebooks"

# (module, function) -> parameter names in positional order; a dict keyed by arity
# where the binding has overloads with different parameter lists.
Names = list[str] | dict[int, list[str]]
KNOWN: dict[tuple[str, str], Names] = {
    # the epix binding (python/epix/_epix.cc nb::arg names) + the Python front-end
    ("epix", "label"): {2: ["at", "text"], 4: ["at", "offset", "text", "align"]},
    ("epix", "masklabel"): {2: ["at", "text"], 4: ["at", "offset", "text", "align"]},
    ("epix", "pen"): {1: ["color"], 2: ["color", "width"]},
    ("epix", "fill"): ["color"],
    ("epix", "font_size"): ["size"],
    ("epix", "label_angle"): ["t"],
    ("epix", "label_color"): ["color"],
    ("epix", "dot"): {1: ["at"], 4: ["at", "offset", "text", "align"]},
    ("epix", "ddot"): {1: ["at"], 4: ["at", "offset", "text", "align"]},
    ("epix", "circle"): ["center", "radius", "normal"],
    ("epix", "arrow"): ["tail", "head", "scale"],
    ("epix", "line"): ["tail", "head", "expand"],
    ("epix", "arc"): ["center", "radius", "start", "finish"],
    ("epix", "rect"): ["lower_left", "upper_right"],
    ("epix", "triangle"): ["a", "b", "c"],
    ("epix", "rgb"): ["r", "g", "b"],
    ("epix", "figure"): ["lower_left", "upper_right", "size", "dpi"],
    ("epix", "line_style"): ["style"],
    ("epix", "Path"): ["data", "closed", "filled"],
    ("epix", "Point"): ["x", "y", "z"],
    ("", "Point"): ["x", "y", "z"],
    ("epix.camera", "at"): {1: ["at"], 3: ["x", "y", "z"]},
    # gacalc.base, which the figure modules import it from
    ("", "with_basis_names"): ["latex"],
}
tint: str
for tint in ("black", "white", "red", "green", "blue", "yellow", "cyan", "magenta"):
    KNOWN[("epix", tint)] = ["intensity"]
# positional-only callees: nothing to do, nothing to report
EXEMPT_MODULES: frozenset[str] = frozenset({"math"})
EXEMPT_BUILTINS: frozenset[str] = frozenset(
    {"range", "len", "int", "float", "str", "print", "open", "list", "set", "sorted"}
    | {"min", "max", "abs", "zip", "enumerate"}
    # exception constructors take a positional message by convention
    | {"ValueError", "TypeError", "KeyError", "RuntimeError", "NotImplementedError"}
)


def apply(path: Path, edits: Sequence[tuple[int, int, str]]) -> None:
    """Insert ``name=`` before each positional argument, last position first."""
    lines: list[str] = path.read_text().split("\n")
    lineno: int
    col: int
    name: str
    for lineno, col, name in sorted(edits, reverse=True):
        line: str = lines[lineno - 1]
        lines[lineno - 1] = line[:col] + f"{name}=" + line[col:]
    path.write_text("\n".join(lines))


def helper_parameters() -> dict[str, dict[str, list[str]]]:
    """The figure helpers' module-level functions: module name, then function
    name, then the parameter names the function takes by position."""
    found: dict[str, dict[str, list[str]]] = {}
    path: Path
    for path in sorted(HELPERS.rglob("*.py")):
        functions: dict[str, list[str]] = found.setdefault(path.stem, {})
        node: ast.stmt
        for node in ast.parse(path.read_text()).body:
            if isinstance(node, ast.FunctionDef):
                functions[node.name] = [
                    arg.arg for arg in [*node.args.posonlyargs, *node.args.args]
                ]
    return found


def main() -> int:
    helpers: dict[str, dict[str, list[str]]] = helper_parameters()

    def scan(path: Path) -> tuple[list[tuple[int, int, str]], list[str]]:
        """Positional args to rewrite (lineno, col, name) and unknown-callee reports."""

        def names_for(key: tuple[str, str], arity: int) -> list[str] | None:
            """The parameter list for ``key`` at this arity, if it is known."""
            entry: Names | None = KNOWN.get(key)
            if isinstance(entry, dict):
                return entry.get(arity)
            if entry is not None:
                return entry
            module: str
            name: str
            module, name = key
            if not module:
                return functions.get(name)
            if module.partition(".")[0] in modules:
                return helpers.get(module.rpartition(".")[2], {}).get(name)
            return None

        def callee(node: ast.Call) -> tuple[str, str] | None:
            """(dotted module, name) for ``name(...)``, ``module.name(...)`` and
            ``package.module.name(...)``, else None."""
            func: ast.expr = node.func
            if isinstance(func, ast.Name):
                return ("", func.id)
            if not isinstance(func, ast.Attribute):
                return None
            parts: list[str] = []
            owner: ast.expr = func.value
            while isinstance(owner, ast.Attribute):
                parts.append(owner.attr)
                owner = owner.value
            if not isinstance(owner, ast.Name):
                return None
            return (".".join([owner.id, *reversed(parts)]), func.attr)

        tree: ast.Module = ast.parse(path.read_text())
        # What this file can call from the figure helpers: ``functions`` by bare
        # name, ``modules`` by the name a helper module or package is bound to.
        functions: dict[str, list[str]] = {}
        modules: set[str] = set()
        rebound: set[str] = set()
        found: ast.AST
        for found in ast.walk(tree):
            match found:
                case ast.ImportFrom(module=source, names=aliases, level=level) if (
                    level or (source or "").startswith("gacalc.epixscene")
                ):
                    alias: ast.alias
                    for alias in aliases:
                        bound: str = alias.asname or alias.name
                        stem: str = (source or "").rpartition(".")[2]
                        if alias.name in helpers or alias.name == "figures":
                            modules.add(bound)
                        elif alias.name in helpers.get(stem, {}):
                            functions[bound] = helpers[stem][alias.name]
                case ast.Import(names=aliases):
                    for alias in aliases:
                        if alias.name.startswith("gacalc.epixscene") and alias.asname:
                            modules.add(alias.asname)
                case ast.arg(arg=bound_name):
                    rebound.add(bound_name)
                case ast.Name(id=bound_name, ctx=ast.Store()):
                    rebound.add(bound_name)
                case _:
                    pass
        if path.is_relative_to(HELPERS):
            # the file's own functions, but not a name a parameter or local also
            # takes somewhere in the file: there the call may be to that value
            functions.update(
                {
                    name: params
                    for name, params in helpers[path.stem].items()
                    if name not in rebound
                },
            )
        edits: list[tuple[int, int, str]] = []
        unknown: list[str] = []
        node: ast.AST
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call) or not node.args:
                continue
            key: tuple[str, str] | None = callee(node)
            if key is None:
                # method calls (fig.save(...), Path(...).draw()): none take args here
                continue
            module: str
            name: str
            module, name = key
            if module in EXEMPT_MODULES or (module == "" and name in EXEMPT_BUILTINS):
                continue
            params: list[str] | None = names_for(
                key,
                len(node.args) + len(node.keywords),
            )
            if params is None:
                params = names_for(key, len(node.args))
            if params is None and module.partition(".")[0] == "epix":
                unknown.append(
                    f"{path.name}:{node.lineno}: "
                    f"{module + '.' if module else ''}{name}(…)"
                )
                continue
            if params is None:
                # sympy and gacalc calls, a local callable: not figure calls
                continue
            arg: ast.expr
            param: str
            for arg, param in zip(node.args, params, strict=False):
                if isinstance(arg, ast.Starred):
                    continue
                edits.append((arg.lineno, arg.col_offset, param))
        return edits, unknown

    parser: argparse.ArgumentParser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--fix",
        action="store_true",
        help="insert the keywords in place",
    )
    parser.add_argument(
        "paths",
        nargs="*",
        type=Path,
        help="files (default: the figures)",
    )
    args: argparse.Namespace = parser.parse_args()
    paths: list[Path] = args.paths or [
        *sorted(FIGURES.glob("*.py")),
        *sorted(HELPERS.rglob("*.py")),
        *sorted(
            p for p in NOTEBOOKS.glob("*.py") if "epix" in p.read_text(encoding="utf-8")
        ),
    ]

    status: int = 0
    path: Path
    for path in (given.resolve() for given in paths):
        edits: list[tuple[int, int, str]]
        unknown: list[str]
        edits, unknown = scan(path)
        report: str
        # a notebook's other calls are gacalc code, not figure code
        for report in unknown:
            print(f"unknown callee (not rewritten): {report}")
            status = 1
        if not edits:
            continue
        shown: Path = path.relative_to(REPO) if path.is_relative_to(REPO) else path
        if args.fix:
            apply(path, edits)
            print(f"{shown}: {len(edits)} keyword(s) inserted")
        else:
            status = 1
            lineno: int
            col: int
            name: str
            for lineno, col, name in sorted(edits):
                print(f"{shown}:{lineno}:{col + 1}: positional argument; use {name}=")
    return status


if __name__ == "__main__":
    raise SystemExit(main())
