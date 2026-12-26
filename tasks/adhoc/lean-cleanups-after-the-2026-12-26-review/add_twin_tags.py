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
"""Give each Lean theorem that a Python ``twin:`` comment names the same comment.

Reads the ``twin: <qualified Lean name>`` comments under ``tests/`` and ``notebooks/``,
finds each named declaration in ``proofs/GacalcProofs/`` by its namespace, and writes
``-- twin: <name>`` above its doc comment when it is not there. A second run changes
nothing. Prints the names it could not find.
"""

import pathlib
import re
import subprocess
import sys

ROOT: pathlib.Path = pathlib.Path(__file__).resolve().parents[3]

# A twin comment's name: "twin: GacalcProofs.G2.rot_smul"; group 1 is the name.
TWIN: re.Pattern[str] = re.compile(r"twin: ([A-Za-z0-9_.']+)")
# The start of a declaration: "theorem rot_smul" or "lemma rot_smul"; group 1 is the
# short name.
DECLARATION: re.Pattern[str] = re.compile(r"^(?:theorem|lemma|def) ([A-Za-z0-9_']+)")
# "namespace G2" or "end G2"; group 1 is the keyword, group 2 the name.
SCOPE: re.Pattern[str] = re.compile(r"^(namespace|end) ([A-Za-z0-9_.]+)\s*$")


def python_twins() -> set[str]:
    """The qualified Lean names the Python side tags."""
    output: str = subprocess.run(
        ["git", "grep", "-h", "-o", "-E", TWIN.pattern, "--", "tests", "notebooks"],
        capture_output=True,
        text=True,
        check=True,
        cwd=ROOT,
    ).stdout
    return set(TWIN.findall(output))


def tag_file(path: pathlib.Path, wanted: set[str]) -> set[str]:
    """Tag the wanted declarations in one Lean file; return the names found there."""
    lines: list[str] = path.read_text().split("\n")
    scopes: list[str] = []
    found: set[str] = set()
    insertions: list[tuple[int, str]] = []
    index: int
    line: str
    for index, line in enumerate(lines):
        scope: re.Match[str] | None = SCOPE.match(line)
        if scope is not None:
            if scope.group(1) == "namespace":
                scopes.append(scope.group(2))
            elif scopes and scopes[-1] == scope.group(2):
                scopes.pop()
            continue
        declaration: re.Match[str] | None = DECLARATION.match(line)
        if declaration is None:
            continue
        name: str = ".".join([*scopes, declaration.group(1)])
        if name not in wanted:
            continue
        found.add(name)
        # walk up over the doc comment to the line that opens it
        start: int = index
        if index > 0 and "-/" in lines[index - 1]:
            start = index - 1
            while "/--" not in lines[start]:
                start -= 1
        tag: str = f"-- twin: {name}"
        if start == 0 or lines[start - 1] != tag:
            insertions.append((start, tag))
    position: int
    for position, tag in reversed(insertions):
        lines.insert(position, tag)
    if insertions:
        path.write_text("\n".join(lines))
        print(f"{path.relative_to(ROOT)}: {len(insertions)} tagged")
    return found


def main() -> int:
    """Tag every named declaration; report the names with no declaration."""
    wanted: set[str] = python_twins()
    found: set[str] = set()
    path: pathlib.Path
    for path in sorted((ROOT / "proofs" / "GacalcProofs").glob("*.lean")):
        found |= tag_file(path=path, wanted=wanted)
    name: str
    for name in sorted(wanted - found):
        print(f"NOT FOUND {name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
