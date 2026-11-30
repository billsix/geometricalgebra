#!/usr/bin/env python3
"""Rewrite a notebook's hand-built symbolic vectors to ``G.symbolic_vector(prefix=...)``.

For each vector assembled as ``name: g3.Vector = g3.Scalar(name_1) * g3.e_1 + ...`` whose
coordinate symbols are used nowhere else but in plot-value pairs, this:

- replaces the assembly with ``name: g3.Vector = g3.G.symbolic_vector(prefix="name")``;
- removes the symbols' ``x: sympy.Symbol`` declarations and drops them from the
  ``sympy.symbols(...)`` call that made them (the call goes when it is left empty);
- turns each run of ``(name_1, 2), (name_2, 0.5), ...`` plot-value pairs into
  ``*values_for(name, [2, 0.5, ...])`` and imports ``values_for``.

A vector whose coordinates appear in any other code line keeps its long form. The
rewrite matches on content, so a second run changes nothing. Run ``ruff format`` and
``ruff check --fix`` afterwards.

Usage: ``python use_symbolic_constructors.py NOTEBOOK.py ...``
"""

from __future__ import annotations

import pathlib
import re
import sys

ASSEMBLY: re.Pattern[str] = re.compile(
    r"^(?P<name>\w+): (?P<mod>g[123]\.)?Vector = \(?\s*"
    r"(?P<body>(?:(?:g[123]\.)?Scalar\(\w+\) \* (?:g[123]\.|Vector\.)?e_\d(?:\s*\+\s*)?)+)"
    r"\s*\)?$",
    re.MULTILINE,
)
SYMBOLS_CALL: re.Pattern[str] = re.compile(
    r"^(?P<targets>[\w, ]+?) = sympy\.symbols\(\s*\"(?P<names>[^\"]+)\"\s*,\s*"
    r"real=True\s*\)$",
    re.MULTILINE,
)
PAIR: str = r"\((?P<s{i}>{name}_{i}), (?P<v{i}>[^()]+?|[^()]*\([^()]*\)[^()]*)\)"


def convert(source: str) -> str:
    """The notebook source with every eligible vector rewritten."""

    def coordinates(match: re.Match[str]) -> list[str]:
        return re.findall(r"Scalar\((\w+)\)", match["body"])

    def code_lines_without(text: str, spans: list[tuple[int, int]]) -> str:
        """``text`` with the given spans, comment lines and declarations blanked."""
        kept: str = text
        start: int
        end: int
        for start, end in sorted(spans, reverse=True):
            kept = kept[:start] + kept[end:]
        return "\n".join(
            line
            for line in kept.split("\n")
            if not line.startswith("#")
            and not re.fullmatch(r"\w+: sympy\.Symbol", line)
            and "sympy.symbols(" not in line
        )

    result: str = source
    needs_bare_g: bool = False
    match: re.Match[str] | None
    for match in list(ASSEMBLY.finditer(source)):
        name: str = match["name"]
        symbols: list[str] = coordinates(match)
        if symbols != [f"{name}_{i}" for i in range(1, len(symbols) + 1)]:
            continue
        pairs_pattern: re.Pattern[str] = re.compile(
            r",\s*".join(
                PAIR.format(i=i, name=re.escape(name))
                for i in range(1, len(symbols) + 1)
            )
            + ",?"
        )
        current: re.Match[str] | None = re.search(re.escape(match.group(0)), result)
        if current is None:
            continue
        spans: list[tuple[int, int]] = [current.span()] + [
            m.span() for m in pairs_pattern.finditer(result)
        ]
        rest: str = code_lines_without(result, spans)
        if any(re.search(rf"(?<![\w.]){re.escape(s)}\b", rest) for s in symbols):
            continue  # a coordinate is used by name elsewhere: keep the long form
        result = result.replace(
            match.group(0),
            f"{name}: {match['mod'] or ''}Vector = "
            f'{match["mod"] or ""}G.symbolic_vector(prefix="{name}")',
        )
        if match["mod"] is None:
            needs_bare_g = True

        def values(
            m: re.Match[str], name: str = name, count: int = len(symbols)
        ) -> str:
            numbers: str = ", ".join(m[f"v{i}"].strip() for i in range(1, count + 1))
            return f"*values_for({name}, [{numbers}]),"

        result = pairs_pattern.sub(values, result)
        symbol: str
        for symbol in symbols:
            result = re.sub(
                rf"^{re.escape(symbol)}: sympy\.Symbol\n", "", result, flags=re.M
            )

        def trimmed(m: re.Match[str], gone: frozenset[str] = frozenset(symbols)) -> str:
            left: list[str] = [n for n in m["names"].split() if n not in gone]
            match left:
                case []:
                    return "@@REMOVED@@"
                case [only]:
                    return f'{only} = sympy.Symbol("{only}", real=True)'
                case _:
                    return f'{", ".join(left)} = sympy.symbols("{" ".join(left)}", real=True)'

        result = SYMBOLS_CALL.sub(trimmed, result)
        result = result.replace("@@REMOVED@@\n", "")
    # a bare-name notebook imports its classes from one of gacalc.g1/g2/g3: add G there
    if needs_bare_g and not re.search(r"^from gacalc\.g[123] import .*\bG\b", result, re.M):
        result = re.sub(
            r"^from gacalc\.(g[123]) import (?!\()",
            r"from gacalc.\1 import G, ",
            result,
            count=1,
            flags=re.M,
        )
        result = re.sub(
            r"^from gacalc\.(g[123]) import \(\n",
            r"from gacalc.\1 import (\n    G,\n",
            result,
            count=1 if "import G, " not in result else 0,
            flags=re.M,
        )
    if "values_for(" in result and not re.search(r"import .*\bvalues_for\b|^    values_for,$", result, re.M):
        for module in ("gacalc.nbdisplay", "gacalc.nbplotutils"):
            if re.search(rf"^from {re.escape(module)} import (?!\()", result, re.M):
                result = re.sub(
                    rf"^(from {re.escape(module)} import .*)$",
                    r"\1, values_for",
                    result,
                    count=1,
                    flags=re.M,
                )
                break
            if re.search(rf"^from {re.escape(module)} import \(\n", result, re.M):
                result = re.sub(
                    rf"^(from {re.escape(module)} import \(\n)",
                    r"\1    values_for,\n",
                    result,
                    count=1,
                    flags=re.M,
                )
                break
        else:
            result = re.sub(
                r"^(import sympy\n)",
                r"\1\nfrom gacalc.nbdisplay import values_for\n",
                result,
                count=1,
                flags=re.M,
            )
    return result


def main() -> None:
    path_text: str
    for path_text in sys.argv[1:]:
        path: pathlib.Path = pathlib.Path(path_text)
        before: str = path.read_text()
        after: str = convert(before)
        if after != before:
            path.write_text(after)
        print(f"{path.name}: {'rewritten' if after != before else 'unchanged'}")


if __name__ == "__main__":
    main()
