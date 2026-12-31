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

"""Redefine ``reverse`` in the Lean file ``G1``, ``G2`` or ``G3`` as the signed
sum of the grade parts, keep the coefficient form as the theorem
``reverse_table``, and point that algebra's lemma lists at the theorem.

Run from anywhere, once per algebra::

    python tasks/adhoc/lean-inner-product-in-g2-g3/unroll_reverse.py G1
    python tasks/adhoc/lean-inner-product-in-g2-g3/unroll_reverse.py G2
    python tasks/adhoc/lean-inner-product-in-g2-g3/unroll_reverse.py G3

A second run of any of them changes nothing. It follows the script that
unrolled ``wedge`` (in the history at ``a59053f8``,
``tasks/adhoc/lean-wedge-as-the-unrolled-sum-over-grades/unroll_wedge.py``);
what is new is that it reads which namespace a proof is in, so one algebra can
be done without the others.
"""

import pathlib
import re
import sys

PROOFS: pathlib.Path = (
    pathlib.Path(__file__).resolve().parents[3] / "proofs" / "GacalcProofs"
)

#: The algebras whose namespaces a bare ``reverse`` can belong to.
ALGEBRAS: frozenset[str] = frozenset({"G1", "G2", "G3", "Gn"})

#: The lemma list of each algebra's ``reverse_table`` proof, after ``reverse``.
TABLE_PROOFS: dict[str, str] = {
    "G1": "rVectorPart, add",
    "G2": "rVectorPart, add, neg, smul, one, e_1, e_2, e_12",
    "G3": "rVectorPart, add, neg",
}

#: What each algebra's ``reverse_table`` says, in a sentence.
TABLE_READINGS: dict[str, str] = {
    "G1": "Every coefficient stays: in 𝒢₁ the reverse changes nothing.",
    "G2": "Only the coefficient of `e₁*e₂` changes sign.",
    "G3": (
        "The coefficients of the three bivector blades and of `e₁*e₂*e₃` change sign;"
        " the others\n    stay."
    ),
}


def unrolled_sum(top_grade: int) -> str:
    """The body of ``reverse``: the grade parts from 0 to ``top_grade``, each
    with the sign ``(-1)^(r*(r-1)/2)``, summed with ``add`` nested to the left.

    >>> unrolled_sum(1)
    'add (rVectorPart 0 a) (rVectorPart 1 a)'
    >>> unrolled_sum(3)
    'add (add (add (rVectorPart 0 a) (rVectorPart 1 a)) (neg (rVectorPart 2 a))) \
(neg (rVectorPart 3 a))'
    """
    grade: int
    terms: list[str] = [
        f"(rVectorPart {grade} a)"
        if (grade * (grade - 1) // 2) % 2 == 0
        else f"(neg (rVectorPart {grade} a))"
        for grade in range(top_grade + 1)
    ]

    def nested_add(items: list[str]) -> str:
        match items:
            case [only]:
                return only
            case [*front, last]:
                return f"(add {nested_add(front)} {last})"
            case _:
                raise ValueError("nothing to add")

    return nested_add(terms)[1:-1]


def signed_parts(top_grade: int) -> str:
    """The same sum as a reader writes it.

    >>> signed_parts(3)
    '⟨a⟩₀ + ⟨a⟩₁ − ⟨a⟩₂ − ⟨a⟩₃'
    """
    grade: int
    return "".join(
        ("" if grade == 0 else " + " if (grade * (grade - 1) // 2) % 2 == 0 else " − ")
        + f"⟨a⟩{'₀₁₂₃'[grade]}"
        for grade in range(top_grade + 1)
    )


def redefine(name: str) -> None:
    """Rewrite ``reverse`` in the file of the algebra ``name``, moving the
    coefficient form into ``reverse_table``."""
    path: pathlib.Path = PROOFS / f"{name}.lean"
    text: str = path.read_text()
    if f"theorem reverse_table (a : {name})" in text:
        return
    # the old definition, with or without "noncomputable", to the blank line
    # after it: "def reverse (a : G1) : G1 := ⟨a.s, a.c1⟩"; group 1 is the
    # coefficient form
    old: re.Match[str] | None = re.search(
        rf"(?:noncomputable )?def reverse \(a : {name}\) : {name} :=\s*(.*?)\n\n",
        text,
        flags=re.DOTALL,
    )
    assert old is not None, path
    doc: int = text.rindex("/--", 0, old.start())
    assert text[doc : old.start()].rstrip().endswith("-/"), path
    top_grade: int = int(name[1])
    subscript: str = "₀₁₂₃"[top_grade]
    # each line of the coefficient form on one line: "⟨a.s, a.c1,  a.c2⟩"
    table: str = re.sub(r"\s+", " ", old.group(1))
    identity: str = (
        " Both signs are `+`, so it is the identity (`reverse_table`)."
        if top_grade == 1
        else ""
    )
    new: str = f"""\
/-- The reverse `ã` in 𝒢{subscript}: the grade-`r` part takes the sign `(−1)^(r*(r−1)/2)`, since
    putting the `r` vector factors of a blade in the opposite order takes `r*(r−1)/2` swaps (H&S
    p. 5; `tasks/sources/hestenes-sobczyk.toml`, entry `reverse-sign-by-grade`). Written out for
    the grades 0 to {top_grade}: `{signed_parts(top_grade)}`.{identity} -/
noncomputable def reverse (a : {name}) : {name} :=
  {unrolled_sum(top_grade)}

/-- `reverse` in coordinates: what the signed sum of grade parts comes to, blade by blade.
    {TABLE_READINGS[name]} -/
theorem reverse_table (a : {name}) : reverse a = {table} := by
  simp only [reverse, {TABLE_PROOFS[name]}]; ext <;> ring

"""
    path.write_text(text[:doc] + new + text[old.end() :])


def algebra_at(text: str, position: int) -> str | None:
    """The algebra whose namespace is open at ``position``: the innermost
    ``namespace`` not yet closed whose last part is one of ``ALGEBRAS``.

    >>> source: str = "namespace GacalcProofs.G2\\nx\\nend GacalcProofs.G2\\ny"
    >>> algebra_at(source, source.index("x"))
    'G2'
    >>> algebra_at(source, source.index("y")) is None
    True
    """
    open_namespaces: list[str] = []
    found: re.Match[str]
    # a namespace opening or closing at the start of a line: "namespace G2",
    # "end GacalcProofs.G3"; group 1 is the keyword, group 2 the name
    for found in re.finditer(
        r"^(namespace|end) +([A-Za-z0-9_.]+)",
        text[:position],
        flags=re.MULTILINE,
    ):
        match found.group(1):
            case "namespace":
                open_namespaces.append(found.group(2))
            case "end":
                open_namespaces.pop()
            case _:
                raise ValueError(found.group(0))
    namespace: str
    for namespace in reversed(open_namespaces):
        last: str = namespace.rsplit(".", 1)[-1]
        if last in ALGEBRAS:
            return last
    return None


def repoint_lists(path: pathlib.Path, name: str) -> int:
    """In every tactic lemma list of ``path``, replace an element that is
    ``reverse`` of the algebra ``name`` (bare inside that algebra's namespace,
    or qualified anywhere) by ``reverse_table``; return how many were
    replaced."""
    text: str = path.read_text()
    qualified: tuple[str, ...] = (
        f"{name}.reverse",
        f"GacalcProofs.{name}.reverse",
    )
    replaced: int = 0

    def repoint(found: re.Match[str]) -> str:
        nonlocal replaced
        before: str = text[: found.start()]
        # a lemma list follows a tactic's name: "simp only [", "rw ["
        if not re.search(
            r"\b(simp only|simp|simpa only|simpa|rw|rwa|simp_rw|field_simp)\s*$",
            before[-40:],
        ):
            return found.group(0)
        if before[before.rfind("\ntheorem ") + 1 :].startswith(
            "theorem reverse_table",
        ):
            # the table's own proof unfolds the definition
            return found.group(0)
        inside: bool = algebra_at(text, found.start()) == name
        elements: list[str] = found.group(1).split(",")
        index: int
        element: str
        for index, element in enumerate(elements):
            bare: str = element.strip()
            if bare in qualified or (inside and bare == "reverse"):
                elements[index] = element.replace(bare, f"{bare}_table")
                replaced += 1
        return "[" + ",".join(elements) + "]"

    # a bracketed list with no bracket inside, possibly over several lines:
    # "[reverse, mul, ha]"; group 1 is what is between the brackets
    new_text: str = re.sub(r"\[([^\[\]]*)\]", repoint, text)
    if new_text != text:
        path.write_text(new_text)
    return replaced


def main() -> None:
    """Rewrite the algebra named on the command line."""
    match sys.argv[1:]:
        case ["G1" | "G2" | "G3" as name]:
            redefine(name)
            total: int = 0
            files: int = 0
            path: pathlib.Path
            for path in sorted(PROOFS.glob("*.lean")):
                replaced: int = repoint_lists(path, name)
                total += replaced
                files += 1 if replaced else 0
            print(f"{total} lemma-list elements repointed in {files} files")
        case _:
            raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
