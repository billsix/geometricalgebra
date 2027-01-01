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
"""Write the Lean text of the contractions in ``G2`` and ``G3`` and of their ties to ``Gn``.

A contraction of two multivectors is a sum over pairs of grades ``(r, s)``; in
coordinates it is that sum written out, one term per pair that contributes.  The text
for two dimensions and two contractions has the same shape four times, so this writes
it: ``definitions N`` prints the two definitions for ``G{N}``, and ``ties`` prints the
four chains for ``GnOperationTies.lean``.  The output was pasted into
``proofs/GacalcProofs/Contractions.lean`` and ``GnOperationTies.lean`` once; the Lean
files are the source from then on.

Usage: ``python3 contraction_ties.py definitions 2|3`` or ``python3 contraction_ties.py ties``
"""

from __future__ import annotations

import dataclasses
import sys


@dataclasses.dataclass(frozen=True)
class Side:
    """One of the two contractions.

    Attributes:
        name: The Lean name of the operation.
        symbol: The symbol of the operation in a doc comment.
        python: The Python method's name.
        count: The word for the number of terms, by dimension.
    """

    name: str
    symbol: str
    python: str
    count: dict[int, str]

    @property
    def zero_laws(self) -> str:
        """The laws that remove the zero terms: they stand first in a row of the left contraction, last in the right."""
        match self.name:
            case "leftContraction":
                return "add_zero, zero_add"
            case "rightContraction":
                return "add_zero"
            case _:
                raise ValueError(self.name)

    def contributes(self, r: int, s: int) -> bool:
        """Whether the pair of grades ``(r, s)`` has a term."""
        match self.name:
            case "leftContraction":
                return r <= s
            case "rightContraction":
                return s <= r
            case _:
                raise ValueError(self.name)

    def grade(self, r: int, s: int) -> int:
        """The grade kept from the product of a grade-``r`` and a grade-``s`` part."""
        return abs(s - r)

    def condition(self, r: str, s: str) -> str:
        """The Lean condition and term for the grades ``r`` and ``s``, as the definition has it."""
        match self.name:
            case "leftContraction":
                return f"if {r} ≤ {s} then gradePart ({s} - {r}) (gradePart {r} A * gradePart {s} B) else 0"
            case "rightContraction":
                return f"if {s} ≤ {r} then gradePart ({r} - {s}) (gradePart {r} A * gradePart {s} B) else 0"
            case _:
                raise ValueError(self.name)


SIDES: list[Side] = [
    Side(
        name="leftContraction",
        symbol="A ⌋ B",
        python="left_contraction",
        count={2: "six", 3: "ten"},
    ),
    Side(
        name="rightContraction",
        symbol="A ⌊ B",
        python="right_contraction",
        count={2: "six", 3: "ten"},
    ),
]
RANGE_THEOREM: dict[int, str] = {2: "sum_range_three", 3: "sum_range_four"}
SQUARE: dict[int, str] = {2: "nine", 3: "sixteen"}


def rows(side: Side, n: int) -> list[list[tuple[int, int]]]:
    """The contributing pairs of grades, one list per grade of the left operand."""
    return [[(r, s) for s in range(n + 1) if side.contributes(r, s)] for r in range(n + 1)]


def left_nested(terms: list[str], add: str, indent: str) -> str:
    """``terms`` joined by the prefix operation ``add``, associated to the left, one argument per line."""
    match terms:
        case [only]:
            return only
        case [*front, last]:
            deeper: str = indent + "  "
            return f"{add}\n{deeper}({left_nested(front, add, deeper)})\n{deeper}({last})"
        case _:
            raise ValueError("no terms")


def definitions(n: int) -> str:
    """The two definitions for ``G{n}``, each the sum over grades written out."""
    blocks: list[str] = []
    side: Side
    for side in SIDES:
        terms: list[str] = [
            f"    rVectorPart {side.grade(r, s)} (mul (rVectorPart {r} a) (rVectorPart {s} b))"
            for row in rows(side, n)
            for r, s in row
        ]
        kept: str = "s−r" if side.name == "leftContraction" else "r−s"
        guard: str = "r ≤ s" if side.name == "leftContraction" else "s ≤ r"
        blocks.append(
            f"/-- The {side.name.removesuffix('Contraction')} contraction `{side.symbol}` of any two"
            f" multivectors of 𝒢{'₂' if n == 2 else '₃'} (Taylor 2021 p. 103):\n"
            f"    `⟨⟨a⟩_r * ⟨b⟩_s⟩_({kept})` summed over the grades with `{guard}`, written out"
            f" ({side.count[n]} terms).\n"
            f"    Unlike Hestenes' inner product it keeps the terms with a grade 0. This is"
            f" `Gn.{side.name}` with\n"
            f"    the dimension fixed (`Gn.toG{n}_{side.name}`), and Python's `{side.python}`. -/\n"
            f"noncomputable def {side.name} (a b : G{n}) : G{n} :=\n  sum [\n" + ",\n".join(terms) + "]\n"
        )
    return "\n".join(blocks)


def tie(side: Side, n: int) -> str:
    """The chain that carries ``Gn.{side.name}`` to ``G{n}``."""
    g: str = f"G{n}"
    to: str = f"toG{n}"
    grades: range = range(n + 1)
    written: str = "\n          + ".join(
        "(" + "\n              + ".join(f"({side.condition(str(r), str(s))})" for s in grades) + ")" for r in grades
    )
    decided: str = "\n          + ".join(
        "("
        + "\n              + ".join(
            f"gradePart {side.grade(r, s)} (gradePart {r} A * gradePart {s} B)" if side.contributes(r, s) else "0"
            for s in grades
        )
        + ")"
        for r in grades
    )
    kept_rows: list[list[tuple[int, int]]] = rows(side, n)
    left: str = "\n          + ".join(
        "("
        + "\n              + ".join(f"gradePart {side.grade(r, s)} (gradePart {r} A * gradePart {s} B)" for r, s in row)
        + ")"
        for row in kept_rows
    )

    def coordinate(r: int, s: int) -> str:
        return f"{g}.rVectorPart {side.grade(r, s)} ({g}.mul ({g}.rVectorPart {r} ({to} A)) ({g}.rVectorPart {s} ({to} B)))"

    added: str = left_nested(
        [left_nested([coordinate(r, s) for r, s in row], f"{g}.add", "          ") for row in kept_rows],
        f"{g}.add",
        "      ",
    )
    listed: str = ",\n        ".join(coordinate(r, s) for row in kept_rows for r, s in row)
    rewrites: str = ", ".join([RANGE_THEOREM[n]] * (n + 2))
    return (
        "-- chain\n"
        f"/-- **The {side.name.removesuffix('Contraction')} contraction of any two multivectors of"
        f" 𝒢{'₂' if n == 2 else '₃'}** is `{g}.{side.name}`: the double\n"
        "    sum over grades, written out, is its definition. -/\n"
        f"theorem {to}_{side.name} (A B : Gn {n}) :\n"
        f"    {to} ({side.name} A B) = {g}.{side.name} ({to} A) ({to} B) := by\n"
        f"  calc {to} ({side.name} A B)\n"
        f"    -- the definition of the contraction at `n = {n}`\n"
        f"    _ = {to} (∑ r ∈ range {n + 1}, ∑ s ∈ range {n + 1},\n"
        f"          {side.condition('r', 's')}) := rfl\n"
        f"    -- the sum written out, {SQUARE[n]} terms\n"
        f"    _ = {to} ({written}) := by\n"
        f"        rw [{rewrites}]\n"
        "    -- a pair of grades in the wrong order adds 0, and the difference of two grades is a number\n"
        f"    _ = {to} ({decided}) := rfl\n"
        f"    -- adding 0 changes nothing: {side.count[n]} terms are left\n"
        f"    _ = {to} ({left}) := by\n"
        f"        simp only [{side.zero_laws}]\n"
        f"    -- sums, grade parts and products become those of `{g}.lean`\n"
        f"    _ = {added} := by\n"
        f"        simp only [{to}_add, {to}_gradePart, {to}_mul]\n"
        "    -- the same sum as a list: how its terms are grouped does not matter, and a list ends\n"
        "    -- by adding 0\n"
        f"    _ = {g}.sum [\n        {listed}] := by\n"
        f"        simp only [{g}.sum_cons, {g}.sum_nil, {g}.add_assoc, {g}.add_zero]\n"
        "    -- which is the definition of the contraction there\n"
        f"    _ = {g}.{side.name} ({to} A) ({to} B) := rfl\n"
    )


def main() -> None:
    """Print the text asked for on the command line."""
    match sys.argv[1:]:
        case ["definitions", dimension]:
            print(definitions(int(dimension)), end="")
        case ["ties"]:
            print("\n".join(tie(side, n) for n in (2, 3) for side in SIDES), end="")
        case _:
            raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
