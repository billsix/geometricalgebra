# Copyright (c) 2025-2026 William Emerison Six
#
# This library is free software; you can redistribute it and/or
# modify it under the terms of the GNU Lesser General Public
# License as published by the Free Software Foundation; version 2.1.
#
# This library is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the GNU
# Lesser General Public License for more details.

"""Rewrite ``f(x; constants)`` applications into subscript notation.

``t(x; b)`` becomes ``T_{b}(x)``, ``\\operatorname{proj}(x; a)`` becomes
``\\operatorname{proj}_{a}(x)``, ``\\vec{\\mathbf{r}}(x; a, b)`` becomes
``R_{a}^{b}(x)``, and an empty box as the input drops the parentheses, so
``t(\\Box; b) \\circ s(\\Box; m)`` becomes ``T_{b} \\circ S_{m}``. A function written
with its constants after a semicolon is found by its head and its balanced
parentheses. Running it twice changes nothing: the output has no semicolon form left.

Usage: ``python rewrite_notation.py PATH...`` (paths relative to the repo root).
"""

import pathlib
import re
import subprocess
import sys

REPO: pathlib.Path = pathlib.Path(
    subprocess.run(
        ["git", "rev-parse", "--show-toplevel"],
        capture_output=True,
        text=True,
        check=True,
        cwd=pathlib.Path(__file__).resolve().parent,
    ).stdout.strip()
)

# The heads, longest first so ``\vec{\mathbf{r}}^{-1}`` wins over ``\vec{\mathbf{r}}``.
LATEX_ROTATION_INVERSE: str = r"\vec{\mathbf{r}}^{-1}"
LATEX_ROTATION: str = r"\vec{\mathbf{r}}"
LATEX_OPERATORS: tuple[str, ...] = (
    r"\operatorname{proj}",
    r"\operatorname{rej}",
    r"\operatorname{ref}",
    r"\mathrm{proj}",
    r"\mathrm{rej}",
    r"\mathrm{ref}",
)
PLAIN_OPERATORS: tuple[str, ...] = ("proj", "rej", "ref")
HEAD_PATTERN: re.Pattern[str] = re.compile(
    "|".join(
        [
            re.escape(LATEX_ROTATION_INVERSE),
            re.escape(LATEX_ROTATION),
            *(re.escape(operator) for operator in LATEX_OPERATORS),
            r"(?<![A-Za-z0-9_\\.])(?:r⁻¹|proj|rej|ref|r|t|s|f|p)",
        ]
    )
)
BOXES: frozenset[str] = frozenset({r"\Box", "□"})


def closing_paren(text: str, open_index: int) -> int | None:
    """Return the index of the parenthesis closing the one at ``open_index``.

    >>> closing_paren("f(a(b); c) d", 1)
    9
    >>> closing_paren("f(a", 1) is None
    True
    """
    depth: int = 0
    index: int
    character: str
    for index, character in enumerate(text[open_index:], start=open_index):
        match character:
            case "(":
                depth += 1
            case ")":
                depth -= 1
                if depth == 0:
                    return index
            case _:
                pass
    return None


def split_top_level(text: str, separator: str) -> list[str]:
    """Split ``text`` at each ``separator`` outside parentheses and braces.

    >>> split_top_level("a, \\\\frac{1, 2}, (b, c)", ",")
    ['a', '\\\\frac{1, 2}', '(b, c)']
    """
    parts: list[str] = []
    depth: int = 0
    start: int = 0
    index: int
    character: str
    for index, character in enumerate(text):
        match character:
            case "(" | "{" | "[":
                depth += 1
            case ")" | "}" | "]":
                depth -= 1
            case _ if character == separator and depth == 0:
                parts.append(text[start:index].strip())
                start = index + 1
            case _:
                pass
    parts.append(text[start:].strip())
    return parts


def script(value: str, latex: bool) -> str:
    """A subscript or superscript body: braced in LaTeX, bare when one plain character.

    >>> script("b", latex=False)
    'b'
    >>> script("e_1", latex=False)
    '{e_1}'
    >>> script("b", latex=True)
    '{b}'
    """
    return value if not latex and len(value) == 1 else "{" + value + "}"


def rewrite_one(head: str, argument: str, constants: list[str]) -> str | None:
    """The subscript spelling of ``head(argument; constants)``, or ``None`` to keep it.

    >>> rewrite_one("t", "\\\\Box", ["\\\\vec{\\\\mathbf{b}}"])
    'T_{\\\\vec{\\\\mathbf{b}}}'
    >>> rewrite_one("proj", "x", ["a"])
    'proj_a(x)'
    >>> rewrite_one("r", "x", ["a", "b"])
    'R_a^b(x)'
    >>> rewrite_one("r⁻¹", "□", ["a", "e_1"])
    '(R_a^{e_1})⁻¹'
    >>> rewrite_one("f", "x", ["m", "b"])
    'f(x)'
    """
    latex: bool = "\\" in head or "\\" in argument or any("\\" in c for c in constants)
    boxed: bool = argument in BOXES
    applied: str = "" if boxed else f"({argument})"
    subscript: str = script(constants[0], latex) if constants else ""
    rotation: str
    match head:
        case "t" | "s" if len(constants) == 1:
            return f"{head.upper()}_{subscript}{applied}"
        case "f" | "p":
            return head if boxed else f"{head}({argument})"
        case operator if operator in LATEX_OPERATORS or operator in PLAIN_OPERATORS:
            if len(constants) != 1:
                return None
            return f"{operator}_{subscript}{applied}"
        case r"\vec{\mathbf{r}}" | "r" | r"\vec{\mathbf{r}}^{-1}" | "r⁻¹":
            match len(constants):
                case 1:
                    rotation = f"R_{subscript}"
                case 2:
                    rotation = f"R_{subscript}^{script(constants[1], latex)}"
                case _:
                    return None
            if head in (r"\vec{\mathbf{r}}^{-1}", "r⁻¹"):
                inverse: str = "^{-1}" if latex else "⁻¹"
                rotation = (
                    f"{rotation}{inverse}" if len(constants) == 1 else f"({rotation}){inverse}"
                )
            return f"{rotation}{applied}"
        case _:
            return None


def rewrite_text(text: str) -> str:
    """Rewrite every semicolon application in ``text``, innermost first.

    >>> rewrite_text("f(\\\\Box; m, b) = t(\\\\Box; b) \\\\circ s(\\\\Box; m)")
    'f = T_{b} \\\\circ S_{m}'
    >>> rewrite_text("proj(r(x; a, e_1); e_1)")
    'proj_{e_1}(R_a^{e_1}(x))'
    >>> rewrite_text("range(1, 2); print(x)")
    'range(1, 2); print(x)'
    """
    position: int = 0
    while True:
        match_: re.Match[str] | None = HEAD_PATTERN.search(text, position)
        if match_ is None:
            return text
        open_index: int = match_.end()
        close_index: int | None = (
            closing_paren(text, open_index)
            if open_index < len(text) and text[open_index] == "("
            else None
        )
        inside: str = text[open_index + 1 : close_index] if close_index else ""
        parts: list[str] = split_top_level(inside, ";") if close_index else []
        replacement: str | None = (
            rewrite_one(
                match_.group(0),
                rewrite_text(parts[0]),
                [rewrite_text(c) for c in split_top_level(parts[1], ",")],
            )
            if len(parts) == 2
            else None
        )
        if replacement is None or close_index is None:
            position = match_.end()
            continue
        text = text[: match_.start()] + replacement + text[close_index + 1 :]
        position = match_.start() + len(replacement)


def main() -> None:
    """Rewrite each file named on the command line in place, reporting the changed."""
    name: str
    for name in sys.argv[1:]:
        path: pathlib.Path = REPO / name
        before: str = path.read_text(encoding="utf-8")
        after: str = rewrite_text(before)
        if after != before:
            path.write_text(after, encoding="utf-8")
            print(f"rewrote {name}")


if __name__ == "__main__":
    main()
