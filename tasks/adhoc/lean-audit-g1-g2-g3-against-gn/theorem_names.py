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
"""Count the theorems of each coordinate namespace whose name ``Gn`` also has.

A theorem of ``G2`` or ``G3`` that states a law of the algebra usually has a theorem of
the same name in ``Gn``.  This counts, for each of ``G1``, ``G2`` and ``G3``, the
theorems whose name is also a theorem of the ``Gn`` namespace, and with ``--list NS``
prints the names of that namespace that ``Gn`` lacks, by file.  With ``--files`` it
prints, for each file, how many such theorems each namespace has there.  It compares names only; it does
not compare statements.

Run from the repository root:
``python tasks/adhoc/lean-audit-g1-g2-g3-against-gn/theorem_names.py [--list G3 | --files]``
"""

from __future__ import annotations

import collections
import pathlib
import re
import sys

REPO: pathlib.Path = pathlib.Path(__file__).resolve().parents[3]
PROOFS: pathlib.Path = REPO / "proofs" / "GacalcProofs"

# `namespace GacalcProofs.G2` or `end G2`, alone on a line; group 1 says which, group 2 the name
NAMESPACE: re.Pattern[str] = re.compile(r"^(namespace|end)\s+([A-Za-z0-9_.]+)\s*$")
# a theorem at the start of a line, perhaps with an attribute or `protected` before it:
# `theorem wedge_comm (a b : G2)`, `@[simp] theorem zero_apply`, `protected theorem one_mul`;
# group 1 is its name
THEOREM: re.Pattern[str] = re.compile(r"^(?:@\[[^\]]*\]\s+)?(?:protected\s+)?theorem\s+([A-Za-z0-9_'.₁₂₃]+)")


def main() -> None:
    """Print the counts, or the names one namespace has and ``Gn`` lacks."""
    names: collections.defaultdict[str, set[str]] = collections.defaultdict(set)
    file_of: dict[tuple[str, str], str] = {}
    path: pathlib.Path
    for path in sorted(PROOFS.glob("*.lean")):
        stack: list[str] = []
        line: str
        for line in path.read_text().splitlines():
            namespace: re.Match[str] | None = NAMESPACE.match(line)
            if namespace is not None:
                parts: list[str] = namespace[2].split(".")
                match namespace[1]:
                    case "namespace":
                        stack.extend(parts)
                    case "end":
                        if stack[-len(parts) :] == parts:
                            del stack[-len(parts) :]
                    case _:
                        raise ValueError(namespace[1])
                continue
            theorem: re.Match[str] | None = THEOREM.match(line)
            if theorem is not None and stack:
                names[stack[-1]].add(theorem[1])
                file_of[stack[-1], theorem[1]] = path.name
    if "--list" in sys.argv[1:]:
        wanted: str = sys.argv[sys.argv.index("--list") + 1]
        print("\n".join(sorted(f"{file_of[wanted, name]}: {name}" for name in names[wanted] - names["Gn"])))
        return
    if "--files" in sys.argv[1:]:
        counts: collections.Counter[tuple[str, str]] = collections.Counter(
            (file_of[namespace, name], namespace)
            for namespace in ("G1", "G2", "G3")
            for name in names[namespace] - names["Gn"]
        )
        file: str
        for file in sorted({key[0] for key in counts}):
            print(f"| `{file}` | " + " | ".join(str(counts[file, g] or "—") for g in ("G1", "G2", "G3")) + " |")
        return
    coordinate: str
    for coordinate in ("G1", "G2", "G3"):
        shared: int = len(names[coordinate] & names["Gn"])
        print(f"{coordinate}: {len(names[coordinate])} theorems, {shared} with a theorem of the same name in Gn")
    print(f"Gn: {len(names['Gn'])} theorems")


if __name__ == "__main__":
    main()
