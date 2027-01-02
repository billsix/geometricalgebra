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
"""Every check and proof the two "everything" notebooks call holds, in the test gate.

A notebook names a function of ``gacalc.everything`` and passes its own values. This
test takes those calls from the notebook, so the two cannot drift apart, and makes each
one twice: with the notebook's symbols, and with a number in place of each coordinate.
It also draws every figure of the two notebooks, where ePiX is installed.
"""

import ast
import functools
import importlib
import pathlib
import types

import pytest
import sympy

from gacalc.base import MultiVectorBase
from gacalc.nbdisplay import at_values

NOTEBOOKS: pathlib.Path = pathlib.Path(__file__).resolve().parents[1] / "notebooks"

# one call of a check or proof: the values it was given, by parameter
type Call = dict[str, object]


def module_of(kind: str, which: str) -> types.ModuleType:
    """``gacalc.everything.checks_2d``, for ``checks`` and ``2d``."""
    return importlib.import_module(f"gacalc.everything.{kind}_{which}")


def called(node: ast.AST) -> tuple[str, str] | None:
    """``("proofs", "name")`` when ``node`` is ``proofs.name(...)``, else ``None``."""
    match node:
        case ast.Expr(
            value=ast.Call(
                func=ast.Attribute(
                    value=ast.Name(id="checks" | "proofs" as kind), attr=name
                )
            )
        ):
            return kind, name
        case _:
            return None


def figure_names(tree: ast.Module) -> set[str]:
    """The names the notebook imports from ``gacalc.epixscene``."""
    return {
        alias.asname or alias.name
        for node in tree.body
        if isinstance(node, ast.ImportFrom)
        and (node.module or "").startswith("gacalc.epixscene")
        for alias in node.names
    }


@functools.cache
def calls_in(which: str) -> dict[tuple[str, str], list[Call]]:
    """Each check and proof the notebook calls, with the values of every call."""
    tree: ast.Module = ast.parse(
        (NOTEBOOKS / f"everything-in-{which}.py").read_text(encoding="utf-8")
    )
    drawing: set[str] = figure_names(tree)
    namespace: dict[str, object] = {}
    calls: dict[tuple[str, str], list[Call]] = {}
    for node in tree.body:
        names: set[str] = {n.id for n in ast.walk(node) if isinstance(n, ast.Name)}
        if isinstance(node, ast.ImportFrom):
            names |= {alias.asname or alias.name for alias in node.names}
        target: tuple[str, str] | None = called(node)
        if names & drawing:
            continue
        if target is not None:
            assert isinstance(node, ast.Expr) and isinstance(node.value, ast.Call)
            calls.setdefault(target, []).append(
                {
                    str(keyword.arg): eval(
                        compile(ast.Expression(keyword.value), which, "eval"),
                        namespace,
                    )
                    for keyword in node.value.keywords
                }
            )
        elif not isinstance(node, ast.Expr):
            # the code is this repository's own notebook
            exec(compile(ast.Module([node], []), which, "exec"), namespace)
    return calls


def with_numbers(call: Call) -> Call | None:
    """The call with a number for each coordinate, or ``None`` if it takes a function.

    A symbol that is itself an argument (``k``, ``theta``) stays a symbol.
    """
    values: dict[str, MultiVectorBase | sympy.Expr] = {
        name: value
        for name, value in call.items()
        if isinstance(value, MultiVectorBase | sympy.Expr)
    }
    if len(values) < len(call):
        return None
    kept: set[sympy.Symbol] = {
        value for value in values.values() if isinstance(value, sympy.Symbol)
    }
    found: set[sympy.Symbol] = {
        symbol
        for value in values.values()
        for coefficient in (
            value.to_blade_dict().values()
            if isinstance(value, MultiVectorBase)
            else [value]
        )
        for symbol in sympy.sympify(coefficient).free_symbols
        if isinstance(symbol, sympy.Symbol)
    }
    coordinates: list[sympy.Symbol] = sorted(found - kept, key=str)
    numbers: list[tuple[sympy.Symbol, sympy.Expr]] = [
        (symbol, sympy.Integer(sympy.prime(position)))
        for position, symbol in enumerate(coordinates, start=1)
    ]
    return {name: at_values(value, numbers) for name, value in values.items()}


@pytest.mark.parametrize("which", ["2d", "3d"])
def test_every_figure_draws(which: str) -> None:
    pytest.importorskip("epix")
    tree: ast.Module = ast.parse(
        (NOTEBOOKS / f"everything-in-{which}.py").read_text(encoding="utf-8")
    )
    drawing: set[str] = figure_names(tree)
    namespace: dict[str, object] = {}
    drawn: int = 0
    for node in tree.body:
        names: set[str] = {n.id for n in ast.walk(node) if isinstance(n, ast.Name)}
        if not isinstance(node, ast.Expr):
            exec(compile(ast.Module([node], []), which, "exec"), namespace)
        elif names & drawing:
            figure: object = eval(
                compile(ast.Expression(node.value), which, "eval"), namespace
            )
            assert getattr(figure, "eepic", ""), ast.unparse(node)
            drawn += 1
    assert drawn


every_function: pytest.MarkDecorator = pytest.mark.parametrize(
    ("which", "kind", "name"),
    [
        pytest.param(which, kind, name, id=f"{which}-{kind}-{name}")
        for which in ("2d", "3d")
        for kind in ("checks", "proofs")
        for name in module_of(kind, which).__all__
    ],
)


@every_function
def test_holds_for_the_notebooks_symbols(which: str, kind: str, name: str) -> None:
    calls: list[Call] = calls_in(which).get((kind, name), [])
    assert calls, "no cell of the notebook calls it"
    for call in calls:
        getattr(module_of(kind, which), name)(**call)


@every_function
def test_holds_for_numbers(which: str, kind: str, name: str) -> None:
    for call in calls_in(which)[kind, name]:
        numeric: Call | None = with_numbers(call)
        if numeric is None:
            pytest.skip("it takes a function, whose symbols are out of reach")
        getattr(module_of(kind, which), name)(**numeric)
