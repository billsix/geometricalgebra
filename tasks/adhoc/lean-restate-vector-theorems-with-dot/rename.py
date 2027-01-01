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
# License along with this library; if not, see <https://www.gnu.org/licenses/>.
"""Rename each restated theorem whose name says ``scalarProduct`` to say ``dot``.

A theorem is renamed when its name contains ``scalarProduct`` and its statement no
longer applies ``scalarProduct`` but does apply ``dot``. Its uses are renamed in the
Lean files (a use is resolved to its algebra by its qualifier or by the namespace it is
in), and its qualified name, ``GacalcProofs.G3.cross_perp_left_scalarProduct``, is
renamed in every tracked file (the ``twin:`` tags and the book's citations).

A name that is also the name of a theorem that is not renamed (in another algebra) is
left alone in Lean comments and in prose where it has no qualifier; those places are
printed. With ``--list`` nothing is written.

Run from anywhere:
``python3 tasks/adhoc/lean-restate-vector-theorems-with-dot/rename.py [--list]``.
"""

import argparse
import pathlib
import re
import subprocess

import inventory
import restate

REPO: pathlib.Path = restate.REPO
PROOFS: pathlib.Path = restate.PROOFS
# The word dot as an applied function: not part of a longer name.
DOT_APPLIED: re.Pattern[str] = re.compile(r"(?<![\w.])dot(?![\w.])")


def main() -> None:
    """List or apply the renames."""
    parser: argparse.ArgumentParser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--list", action="store_true", help="print the renames, write nothing")
    arguments: argparse.Namespace = parser.parse_args()

    renamed: set[tuple[str, str]] = set()
    kept: set[tuple[str, str]] = set()
    path: pathlib.Path
    declaration: inventory.Declaration
    for path in sorted(PROOFS.glob("*.lean")):
        for declaration in inventory.declarations(path):
            if declaration.kind not in ("theorem", "lemma") or "scalarProduct" not in declaration.name:
                continue
            key: tuple[str, str] = (restate.algebra_of(declaration.namespace), declaration.name)
            if DOT_APPLIED.search(declaration.statement) and not restate.APPLIED.search(
                declaration.statement
            ):
                renamed.add(key)
            else:
                kept.add(key)
    shared: set[str] = {name for _, name in renamed} & {name for _, name in kept}
    algebra: str
    name: str
    for algebra, name in sorted(renamed):
        note: str = "  (the same name stays in another algebra)" if name in shared else ""
        print(f"{algebra}.{name} -> {name.replace('scalarProduct', 'dot')}{note}")
    if arguments.list or not renamed:
        return

    names: str = "|".join(sorted({re.escape(name) for _, name in renamed}, key=len, reverse=True))
    # A use, e.g. "G3.cross_perp_left_scalarProduct": group 1 is the prefix up to the
    # algebra ("GacalcProofs.G3." or "G3.", or nothing), group 2 the algebra, group 3 the name.
    use: re.Pattern[str] = re.compile(
        rf"(?<![\w.'])((?:GacalcProofs\.)?(G[123n])\.)?({names})(?![\w'])"
    )
    for path in sorted(PROOFS.glob("*.lean")):
        text: str = path.read_text()
        comments: list[tuple[int, int]] = [
            found.span() for found in restate.COMMENT.finditer(text)
        ]
        namespaces: list[str] = restate.namespace_at_each_line(text.splitlines())

        def replace(found: re.Match[str]) -> str:
            line_number: int = text.count("\n", 0, found.start())
            in_comment: bool = any(start <= found.start() < end for start, end in comments)
            algebra: str = found.group(2) or restate.algebra_of(namespaces[line_number])
            if (algebra, found.group(3)) not in renamed:
                return found.group(0)
            if in_comment and not found.group(2) and found.group(3) in shared:
                print(f"{path.name}:{line_number + 1}: {found.group(3)} in a comment: by hand")
                return found.group(0)
            return (found.group(1) or "") + found.group(3).replace("scalarProduct", "dot")

        new: str = use.sub(replace, text)
        if new != text:
            path.write_text(new)

    # the qualified names, in every other tracked file
    tracked: list[str] = subprocess.run(
        ["git", "grep", "-l", "-E", "scalarProduct", "--", ":!proofs/GacalcProofs", ":!tasks/archive", ":!tasks/review", ":!CHANGELOG.md"],
        cwd=REPO,
        capture_output=True,
        text=True,
        check=False,
    ).stdout.split()
    file_name: str
    for file_name in tracked:
        path = REPO / file_name
        if path.resolve().is_relative_to(restate.HERE):
            continue
        text = path.read_text()

        def replace_qualified(found: re.Match[str]) -> str:
            if (found.group(2) or "", found.group(3)) in renamed:
                return (found.group(1) or "") + found.group(3).replace("scalarProduct", "dot")
            if not found.group(2) and found.group(3) not in shared:
                return found.group(3).replace("scalarProduct", "dot")
            if not found.group(2):
                print(f"{file_name}: {found.group(3)} with no qualifier: by hand")
            return found.group(0)

        new = use.sub(replace_qualified, text)
        if new != text:
            path.write_text(new)
            print(f"{file_name}: renamed")


if __name__ == "__main__":
    main()
