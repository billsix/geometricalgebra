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
"""Rename a Lean definition whose name is also written in prose or in the book's notation.

``rename_lean_name.py`` replaces a part of an identifier wherever it stands.  That is
wrong for ``proj``: the book writes the projection ``proj_a(x)``, and that notation is
in comments, pages, notebooks and figure labels.  This renames only the Lean names:

- every name the Lean files declare (``theorem``, ``def``, ``lemma``, ``abbrev``) that
  has ``OLD`` as a part, as a whole identifier, in every file (a ``--keep`` name stays);
- ``G1.OLD``, ``G2.OLD``, ``G3.OLD`` and ``Gn.OLD``, in every file;
- ``OLD`` as a whole identifier in the code of a Lean file, and inside the code spans of
  its comments;
- ``OLD`` as a whole identifier inside the code spans of the documents named by
  ``--spans-in`` (path prefixes), which are about the Lean files.

Usage: ``python3 rename_lean_definition.py OLD NEW [--keep NAME ...] [--spans-in PREFIX ...] [--dry-run]``
"""

from __future__ import annotations

import argparse
import pathlib
import re

import rename_lean_name

# a code span: one or two backticks, text with no backtick or newline, the same backticks
SPAN: re.Pattern[str] = re.compile(r"(`{1,2})([^`\n]+)\1")
# a comment of a Lean file: a block `/- ... -/` (doc comments included) or `--` to the end of the line
LEAN_COMMENT: re.Pattern[str] = re.compile(r"/-.*?-/|--[^\n]*", flags=re.S)
# a declaration and its name: `theorem proj_vec_eq`, `noncomputable def proj`
DECLARATION: re.Pattern[str] = re.compile(r"\b(?:theorem|def|lemma|abbrev)\s+([A-Za-z0-9_.']+)")


def declared_names(old: str, new: str, keep: list[str]) -> dict[str, str]:
    """The declared Lean names that have ``old`` as a part, each with its new name."""
    # `old` between the separators of an identifier: its ends, an underscore, a dot
    part: re.Pattern[str] = re.compile(rf"(?<![A-Za-z0-9]){re.escape(old)}(?![A-Za-z0-9])")
    names: set[str] = {
        name
        for path in rename_lean_name.tracked_files(["proofs/"])
        if path.suffix == ".lean"
        for name in DECLARATION.findall(path.read_text())
        if part.search(name) and name != old and name not in keep
    }
    return {name: part.sub(new, name) for name in names}


def main() -> None:
    """Rename in every file and print the files that changed."""
    parser: argparse.ArgumentParser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("old")
    parser.add_argument("new")
    parser.add_argument("--keep", nargs="*", default=[])
    parser.add_argument("--spans-in", nargs="*", default=[])
    parser.add_argument("--dry-run", action="store_true")
    arguments: argparse.Namespace = parser.parse_args()
    old: str = arguments.old
    new: str = arguments.new
    names: dict[str, str] = declared_names(old, new, arguments.keep)
    print("declared names:", " ".join(sorted(names)))
    # a declared name as a whole identifier; a qualifying prefix (`G2.`) may stand before it
    listed: re.Pattern[str] = re.compile(
        r"(?<![A-Za-z0-9_])(" + "|".join(sorted(map(re.escape, names), key=len, reverse=True)) + r")(?![A-Za-z0-9_'])"
    )
    # `G2.proj`, `Gn.proj`
    qualified: re.Pattern[str] = re.compile(rf"\b(G[123n])\.{re.escape(old)}(?![A-Za-z0-9_])")
    # the bare name: a whole identifier, not the end of a qualified one
    bare: re.Pattern[str] = re.compile(rf"(?<![A-Za-z0-9_.]){re.escape(old)}(?![A-Za-z0-9_])")

    def in_spans(text: str) -> str:
        return SPAN.sub(lambda match: match[1] + bare.sub(new, match[2]) + match[1], text)

    def renamed(text: str, lean: bool, spans: bool) -> str:
        if names:
            text = listed.sub(lambda match: names[match[1]], text)
        text = qualified.sub(lambda match: f"{match[1]}.{new}", text)
        if not lean:
            return in_spans(text) if spans else text
        pieces: list[str] = []
        position: int = 0
        comment: re.Match[str]
        for comment in LEAN_COMMENT.finditer(text):
            pieces.append(bare.sub(new, text[position : comment.start()]))
            pieces.append(in_spans(comment[0]))
            position = comment.end()
        pieces.append(bare.sub(new, text[position:]))
        return "".join(pieces)

    path: pathlib.Path
    for path in rename_lean_name.tracked_files([]):
        relative: str = str(path.relative_to(rename_lean_name.REPO))
        text: str = path.read_text()
        result: str = renamed(
            text,
            lean=path.suffix == ".lean",
            spans=relative.startswith(tuple(arguments.spans_in)) if arguments.spans_in else False,
        )
        if result != text:
            print(relative)
            if not arguments.dry_run:
                path.write_text(result)


if __name__ == "__main__":
    main()
