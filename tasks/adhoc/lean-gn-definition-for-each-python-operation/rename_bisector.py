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
#
# You should have received a copy of the GNU Lesser General Public
# License along with this library; if not, write to the Free Software
# Foundation, Inc., 51 Franklin Street, Fifth Floor, Boston, MA  02110-1301  USA
"""Rename the Lean definition ``bisector`` to ``halfwayVector``, and leave the English word.

``rename_lean_name.py`` cannot do this one: "bisector" is also a word of the prose (the
perpendicular bisector, the angle bisector), and of names that are about the
perpendicular bisector (``equidistant_iff_perp_bisector``, a notebook's ``on_bisector``).
So this replaces the name only where it is the Lean definition:

- in the theorems named for it, listed in ``THEOREMS``;
- in ``G2.bisector`` and ``G3.bisector``;
- in the code of a Lean file (outside its comments);
- inside a code span (between backticks) of a comment or a document.

Usage: ``python3 rename_bisector.py [--dry-run]``
"""

from __future__ import annotations

import pathlib
import re
import sys

import rename_lean_name

THEOREMS: list[str] = [
    "versor_mul_from_eq_bisector_coord",
    "versor_mul_from_eq_bisector",
    "from_mul_versor_eq_bisector_coord",
    "from_mul_versor_eq_bisector",
    "cosine_bisector",
    "vec_mul_bisector_eq_coord",
    "vec_mul_bisector_eq",
    "bisector_eq_smul_add_normalize",
    "normalize_to_mul_versor_eq_bisector_coord",
    "normalize_to_mul_versor_eq_bisector",
]
# the bare name: `bisector` that is a whole identifier, as in `bisector a b`
BARE: re.Pattern[str] = re.compile(r"(?<![A-Za-z0-9_.])bisector(?![A-Za-z0-9_])")
# a theorem of the list, as a whole identifier or the end of a qualified one
LISTED: re.Pattern[str] = re.compile(r"(?<![A-Za-z0-9_])(" + "|".join(THEOREMS) + r")(?![A-Za-z0-9_])")
# `G2.bisector` or `G3.bisector`
QUALIFIED: re.Pattern[str] = re.compile(r"\b(G[23])\.bisector(?![A-Za-z0-9_])")
# a code span: one or two backticks, text with no backtick or newline, the same backticks
SPAN: re.Pattern[str] = re.compile(r"(`{1,2})([^`\n]+)\1")
# a comment of a Lean file: a block `/- ... -/` (doc comments included) or `--` to the end of the line
LEAN_COMMENT: re.Pattern[str] = re.compile(r"/-.*?-/|--[^\n]*", flags=re.S)


def in_spans(text: str) -> str:
    """Rename the bare name inside the code spans of ``text``."""
    return SPAN.sub(lambda match: match[1] + BARE.sub("halfwayVector", match[2]) + match[1], text)


def renamed(text: str, lean: bool) -> str:
    """``text`` with the definition renamed and the English word kept."""
    text = LISTED.sub(lambda match: match[1].replace("bisector", "halfwayVector"), text)
    text = QUALIFIED.sub(lambda match: f"{match[1]}.halfwayVector", text)
    if not lean:
        return in_spans(text)
    pieces: list[str] = []
    position: int = 0
    comment: re.Match[str]
    for comment in LEAN_COMMENT.finditer(text):
        pieces.append(BARE.sub("halfwayVector", text[position : comment.start()]))
        pieces.append(in_spans(comment[0]))
        position = comment.end()
    pieces.append(BARE.sub("halfwayVector", text[position:]))
    return "".join(pieces)


def main() -> None:
    """Rename in every file and print the files that changed."""
    dry_run: bool = "--dry-run" in sys.argv[1:]
    path: pathlib.Path
    for path in rename_lean_name.tracked_files([]):
        text: str = path.read_text()
        new: str = renamed(text, lean=path.suffix == ".lean")
        if new != text:
            print(path.relative_to(rename_lean_name.REPO))
            if not dry_run:
                path.write_text(new)


if __name__ == "__main__":
    main()
