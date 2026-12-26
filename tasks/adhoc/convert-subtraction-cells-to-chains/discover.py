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

"""List the notebook cells whose displayed value is a difference.

A cell displays its last expression. This prints, for every ``notebooks/*.py`` that is
not a reference notebook, each cell whose last statement is an expression holding a
subtraction outside any call's arguments: ``left - right``, ``(left - right).simplified()``
or ``sympy.simplify(left - right)``. A check written that way shows ``0``; the book's
rule is a chain, ``show_equal(left, right)``.

Run from anywhere: ``python tasks/adhoc/convert-subtraction-cells-to-chains/discover.py``.
"""

import ast
import pathlib
import sys

REPOSITORY: pathlib.Path = pathlib.Path(__file__).resolve().parents[3]


def is_difference(node: ast.expr) -> bool:
    """Say whether ``node`` is a subtraction, possibly wrapped in simplifying calls.

    >>> is_difference(ast.parse("(a - b).simplified()", mode="eval").body)
    True
    >>> is_difference(ast.parse("sympy.simplify(a.x - b.x)", mode="eval").body)
    True
    >>> is_difference(ast.parse("show_equal(a - b, c)", mode="eval").body)
    False
    """
    match node:
        case ast.BinOp(op=ast.Sub()):
            return True
        case ast.Call(func=ast.Attribute(value=inner, attr="simplified"), args=[]):
            return is_difference(inner)
        case ast.Call(func=ast.Attribute(attr="simplify" | "expand"), args=[inner]):
            return is_difference(inner)
        case ast.Call(func=ast.Name(id="at_values" | "show"), args=[inner, *_]):
            return is_difference(inner)
        case _:
            return False


def main() -> int:
    """Print ``file:line  source`` for each cell that displays a difference."""
    found: int = 0
    path: pathlib.Path
    for path in sorted((REPOSITORY / "notebooks").glob("*.py")):
        if path.name.startswith("reference-"):
            continue
        tree: ast.Module = ast.parse(path.read_text())
        lines: list[str] = path.read_text().splitlines()
        cell_starts: list[int] = [
            number
            for number, line in enumerate(lines, start=1)
            if line.startswith("# %%")
        ]
        last_of_cell: dict[int, ast.stmt] = {}
        statement: ast.stmt
        for statement in tree.body:
            cell: int = max(
                (start for start in cell_starts if start <= statement.lineno),
                default=0,
            )
            last_of_cell[cell] = statement
        for statement in last_of_cell.values():
            if isinstance(statement, ast.Expr) and is_difference(statement.value):
                found += 1
                print(  # noqa: T201 -- the list is the tool's output
                    f"{path.name}:{statement.lineno}  {ast.unparse(statement)[:150]}",
                )
    print(f"{found} cells", file=sys.stderr)  # noqa: T201 -- the tool's summary
    return 0


if __name__ == "__main__":
    sys.exit(main())
