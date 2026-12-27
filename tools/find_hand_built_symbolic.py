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

"""List symbolic vectors that are assembled by hand from declared sympy symbols.

A hit is an assignment whose value is a sum of ``symbol * e_i`` terms, where each
symbol was bound from ``sympy.symbols`` or ``sympy.Symbol`` in the same file.  For
each hit the report says whether a constructor could replace it. A hit is ``CLEAR``
when its symbols are named ``<prefix>_<i>`` to match their basis vectors and are used
nowhere but in such sums: ``G.symbolic_vector(prefix="a")``, or for ``Gn``
``Gn.symbolic_multivector(n=4, prefix="a").r_vector_part(1)``, builds the same vector.
The rule is in ``tasks/reference/demo-and-book-notebooks.md``.

Run from anywhere; the exit status is 1 when a clear hit is not in ``KEPT``, or a
file cannot be parsed, and those are what it prints.  ``entrypoint/format.sh`` runs
it as a gate step.  ``--all`` prints every hand-built sum with the reason it stays:

    python3 tools/find_hand_built_symbolic.py [--all]
"""

import argparse
import ast
import dataclasses
import doctest
import pathlib
import re
import sys
import warnings
from collections.abc import Mapping

# A basis-vector name such as "e_12": group 1 is the index digits.
BASIS_NAME: re.Pattern[str] = re.compile(r"^e_(\d+)$")
# The repository root: the files are read from here, wherever the tool is run.
REPOSITORY: pathlib.Path = pathlib.Path(__file__).resolve().parents[1]
# The directories that hold Python a person wrote.
ROOTS: tuple[str, ...] = ("src", "tests", "tools", "notebooks", "examples", "book")
# The generated algebras, src/gacalc/g1.py and up.
GENERATED: re.Pattern[str] = re.compile(r"^src/gacalc/g\d+\.py$")
# Directory names that hold build output or caches, never source.
SKIPPED_DIRECTORIES: frozenset[str] = frozenset(
    {
        "__pycache__",
        "_build",
        ".ipynb_checkpoints",
    },
)
# Clear hits that stay hand-built, by file and assigned name, each with its reason.
KEPT: dict[tuple[str, str], str] = {
    ("notebooks/defining-g2.py", "b"): "the page teaches how the sum is assembled",
    ("src/gacalc/gn.py", "sym_vec2_1"): "gn exports the symbols a_1, a_2, a_3",
    ("src/gacalc/gn.py", "sym_vec2_2"): "gn exports the symbols b_1, b_2, b_3",
    ("src/gacalc/gn.py", "sym_vec3_1"): "gn exports the symbols a_1, a_2, a_3",
    ("src/gacalc/gn.py", "sym_vec3_2"): "gn exports the symbols b_1, b_2, b_3",
}


@dataclasses.dataclass(frozen=True)
class Term:
    """One ``symbol * e_i`` term of a hand-built sum."""

    symbol: str
    basis_index: str


@dataclasses.dataclass(frozen=True)
class Hit:
    """One hand-built symbolic sum."""

    where: str
    line: int
    target: str
    terms: tuple[Term, ...]
    symbol_strings: dict[str, str]
    other_uses: dict[str, int]

    def verdict(self) -> str:
        """Say whether a constructor call could replace the sum.

        Returns:
            ``CLEAR`` when every symbol is named ``<prefix>_<i>`` for its basis vector
            and is used nowhere else; otherwise the reason it is not.
        """
        prefixes: set[str] = set()
        term: Term
        for term in self.terms:
            string: str = self.symbol_strings.get(term.symbol, "")
            prefix: str
            separator: str
            index: str
            prefix, separator, index = string.rpartition("_")
            if separator == "" or index != term.basis_index:
                return f"NAMES ({term.symbol}={string!r} on e_{term.basis_index})"
            prefixes.add(prefix)
        if len(prefixes) != 1:
            return f"PREFIXES {sorted(prefixes)}"
        used: dict[str, int] = {
            name: count for name, count in self.other_uses.items() if count > 0
        }
        if used:
            return f"USED {used}"
        return "CLEAR"


def basis_index(node: ast.expr) -> str | None:
    """Give the index of a basis-vector reference, or None.

    Args:
        node: An expression such as ``e_1``, ``g3.e_2`` or ``Vector.e_1``.

    Returns:
        The digits after ``e_``, or None when the node is not a basis vector.
    """
    name: str
    match node:
        case ast.Name(id=identifier):
            name = identifier
        case ast.Attribute(attr=attribute):
            name = attribute
        case _:
            return None
    matched: re.Match[str] | None = BASIS_NAME.match(name)
    return matched.group(1) if matched else None


def symbol_name(node: ast.expr, symbols: Mapping[str, str]) -> str | None:
    """Give the declared symbol an expression wraps, or None.

    Args:
        node: ``a_1``, or a one-argument call around it such as ``Gn.from_real(a_1)``.
        symbols: The declared symbols, by Python name.

    Returns:
        The Python name of the symbol, or None.
    """
    match node:
        case ast.Name(id=identifier) if identifier in symbols:
            return identifier
        case ast.Call(args=[ast.Name(id=identifier)], keywords=[]) if (
            identifier in symbols
        ):
            return identifier
        case _:
            return None


def terms_of(node: ast.expr, symbols: Mapping[str, str]) -> list[Term] | None:
    """Split a sum into its ``symbol * e_i`` terms.

    Args:
        node: The value of an assignment.
        symbols: The declared symbols, by Python name.

    Returns:
        The terms, or None when any part of the sum is something else.
    """
    match node:
        case ast.BinOp(left=left, op=ast.Add(), right=right):
            left_terms: list[Term] | None = terms_of(left, symbols)
            right_terms: list[Term] | None = terms_of(right, symbols)
            if left_terms is None or right_terms is None:
                return None
            return [*left_terms, *right_terms]
        case ast.BinOp(left=left, op=ast.Mult(), right=right):
            coefficient: ast.expr
            basis: ast.expr
            for coefficient, basis in ((left, right), (right, left)):
                symbol: str | None = symbol_name(coefficient, symbols)
                index: str | None = basis_index(basis)
                if symbol is not None and index is not None:
                    return [Term(symbol=symbol, basis_index=index)]
            return None
        case _:
            return None


def declared_symbols(tree: ast.AST) -> dict[str, str]:
    """Collect the names bound from ``sympy.symbols`` and ``sympy.Symbol``.

    Args:
        tree: A parsed file.

    Returns:
        The symbol's string (``"a_1"``) for each Python name bound to one.
    """
    symbols: dict[str, str] = {}
    node: ast.AST
    for node in ast.walk(tree):
        targets: list[ast.expr]
        value: ast.expr | None
        match node:
            case ast.Assign(targets=[target], value=assigned):
                targets = [target]
                value = assigned
            case ast.AnnAssign(target=target, value=assigned):
                targets = [target]
                value = assigned
            case _:
                continue
        match value:
            case ast.Call(
                func=ast.Attribute(attr="symbols" | "Symbol"),
                args=[ast.Constant(value=str() as text), *_],
            ):
                strings: list[str] = text.replace(",", " ").split()
            case _:
                continue
        names: list[str]
        match targets[0]:
            case ast.Name(id=identifier):
                names = [identifier]
            case ast.Tuple(elts=elements):
                names = [
                    element.id for element in elements if isinstance(element, ast.Name)
                ]
            case _:
                continue
        if len(names) == len(strings):
            symbols.update(zip(names, strings, strict=True))
    return symbols


def hits_in(source: str, where: str, line_offset: int) -> list[Hit]:
    """Find the hand-built sums in one piece of source.

    Args:
        source: Python source.
        where: The file (and docstring owner) to report.
        line_offset: Added to each line number.

    Returns:
        The hits, in source order.
    """
    try:
        with warnings.catch_warnings():
            # a doctest example may hold a backslash that is only valid in its docstring
            warnings.simplefilter("ignore", SyntaxWarning)
            tree: ast.Module = ast.parse(source)
    except SyntaxError:
        return []
    symbols: dict[str, str] = declared_symbols(tree)
    if not symbols:
        return []
    loads: dict[str, int] = {name: 0 for name in symbols}
    node: ast.AST
    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
            if node.id in loads:
                loads[node.id] += 1
    found: list[tuple[int, str, list[Term]]] = []
    in_sums: dict[str, int] = {name: 0 for name in symbols}
    node: ast.AST
    for node in ast.walk(tree):
        target: ast.expr
        value: ast.expr | None
        match node:
            case ast.Assign(targets=[target], value=value):
                pass
            case ast.AnnAssign(target=target, value=value):
                pass
            case _:
                continue
        if value is None or not isinstance(target, ast.Name):
            continue
        terms: list[Term] | None = terms_of(value, symbols)
        if terms is None or len(terms) < 2:
            continue
        term: Term
        for term in terms:
            in_sums[term.symbol] += 1
        found.append((node.lineno + line_offset, target.id, terms))
    return [
        Hit(
            where=where,
            line=line,
            target=target_name,
            terms=tuple(terms),
            symbol_strings={term.symbol: symbols[term.symbol] for term in terms},
            other_uses={
                term.symbol: loads[term.symbol] - in_sums[term.symbol] for term in terms
            },
        )
        for line, target_name, terms in found
    ]


def docstring_hits(source: str, path: str) -> list[Hit]:
    """Find the hand-built sums in the doctest examples of one file.

    Args:
        source: The file's source.
        path: The file's path, for the report.

    Returns:
        The hits; each docstring's examples are read as one piece of source.
    """
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", SyntaxWarning)
            tree: ast.Module = ast.parse(source)
    except SyntaxError:
        return []
    parser: doctest.DocTestParser = doctest.DocTestParser()
    hits: list[Hit] = []
    node: ast.AST
    for node in ast.walk(tree):
        if not isinstance(
            node,
            ast.Module | ast.ClassDef | ast.FunctionDef | ast.AsyncFunctionDef,
        ):
            continue
        docstring: str | None = ast.get_docstring(node, clean=False)
        if docstring is None or ">>>" not in docstring:
            continue
        examples: str = "".join(
            example.source for example in parser.get_examples(docstring)
        )
        owner: str = getattr(node, "name", "<module>")
        first_line: int = node.body[0].lineno if node.body else 0
        hits.extend(hits_in(examples, f"{path} (doctest of {owner})", first_line))
    return hits


def source_files() -> list[str]:
    """List the hand-written Python files under ``ROOTS``.

    Returns:
        Their paths relative to the repository root, sorted.
    """
    return sorted(
        relative
        for root in ROOTS
        for file in (REPOSITORY / root).rglob("*.py")
        for relative in [file.relative_to(REPOSITORY).as_posix()]
        if not SKIPPED_DIRECTORIES.intersection(file.parts)
        and not GENERATED.match(relative)
    )


def main() -> int:
    """Print the hits that must be converted, or with ``--all`` every hit.

    Returns:
        The process exit status: 1 when a clear hit is not in ``KEPT``, when a
        file does not parse, or when no file was found; else 0.
    """
    parser: argparse.ArgumentParser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--all",
        action="store_true",
        help="print every hand-built sum, with the reason it stays",
    )
    show_all: bool = parser.parse_args().all
    hits: list[Hit] = []
    paths: list[str] = source_files()
    if not paths:
        print(  # noqa: T201 -- the report is the tool's output
            f"no Python files under {REPOSITORY}: nothing was checked",
            file=sys.stderr,
        )
        return 1
    unparsed: int = 0
    path: str
    for path in paths:
        source: str = (REPOSITORY / path).read_text()
        try:
            ast.parse(source)
        except SyntaxError as error:
            unparsed += 1
            print(  # noqa: T201 -- the report is the tool's output
                f"NOT CHECKED {path}:{error.lineno} does not parse: {error.msg}",
            )
            continue
        hits.extend(hits_in(source, path, 0))
        hits.extend(docstring_hits(source, path))
    hits.sort(key=lambda hit: (hit.verdict() == "CLEAR", hit.where, hit.line))
    to_convert: int = 0
    hit: Hit
    for hit in hits:
        bases: str = "+".join(f"e_{term.basis_index}" for term in hit.terms)
        verdict: str = hit.verdict()
        if verdict == "CLEAR":
            reason: str | None = KEPT.get((hit.where, hit.target))
            if reason is None:
                to_convert += 1
                verdict = "CONVERT: a symbolic constructor builds this"
            else:
                verdict = f"KEPT ({reason})"
        if show_all or verdict.startswith("CONVERT"):
            print(  # noqa: T201 -- the report is the tool's output
                f"{verdict:8} {hit.where}:{hit.line} {hit.target} = {bases}",
            )
    if show_all or to_convert:
        print(  # noqa: T201 -- the report is the tool's output
            f"{len(hits)} hand-built sums, {to_convert} to convert to a constructor "
            "(tasks/reference/demo-and-book-notebooks.md)",
            file=sys.stderr,
        )
    return 1 if to_convert or unparsed else 0


if __name__ == "__main__":
    sys.exit(main())
