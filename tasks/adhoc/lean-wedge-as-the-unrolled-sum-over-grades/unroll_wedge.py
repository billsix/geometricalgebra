# Copyright (c) 2025-2026 William Emerison Six
# SPDX-License-Identifier: LGPL-2.1-only
"""Redefine ``wedge`` in the Lean files ``G1``, ``G2`` and ``G3`` as Hestenes
and Sobczyk's eq. 1.22 with the grades filled in, keep the coefficient table as
the theorem ``wedge_table``, and point the proofs' lemma lists at that theorem.

Run from anywhere, once per algebra group::

    python tasks/adhoc/lean-wedge-as-the-unrolled-sum-over-grades/unroll_wedge.py g1
    python tasks/adhoc/lean-wedge-as-the-unrolled-sum-over-grades/unroll_wedge.py g23

A second run of either changes nothing.
"""

import pathlib
import re
import sys

PROOFS: pathlib.Path = (
    pathlib.Path(__file__).resolve().parents[3] / "proofs" / "GacalcProofs"
)

#: The marker that says a file already has the new definition.
DONE_MARKER: str = "theorem wedge_table"


def nested_add(items: list[str], indent: str) -> str:
    """``items`` summed with ``add``, nested to the left, one item per line.

    >>> print(nested_add(["x", "y", "z"], "  "))
    (add (add x
      y)
      z)
    """
    match items:
        case [only]:
            return only
        case [*front, last]:
            return f"(add {nested_add(front, indent)}\n{indent}{last})"
        case _:
            raise ValueError("nothing to add")


def unrolled_sum(top_grade: int) -> str:
    """The body of ``wedge``: the double sum over ``r`` and ``s`` from 0 to
    ``top_grade``, grouped by ``r`` the way a double sum unrolls.

    >>> print(unrolled_sum(1))
      add
        (add (rVectorPart (0 + 0) (mul (rVectorPart 0 a) (rVectorPart 0 b)))
          (rVectorPart (0 + 1) (mul (rVectorPart 0 a) (rVectorPart 1 b))))
        (add (rVectorPart (1 + 0) (mul (rVectorPart 1 a) (rVectorPart 0 b)))
          (rVectorPart (1 + 1) (mul (rVectorPart 1 a) (rVectorPart 1 b))))
    """
    grades: range = range(top_grade + 1)
    rows: list[str] = [
        nested_add(
            [
                f"(rVectorPart ({r} + {s}) "
                f"(mul (rVectorPart {r} a) (rVectorPart {s} b)))"
                for s in grades
            ],
            "      ",
        )
        for r in grades
    ]
    # the outermost sum has no parentheses of its own: it is the whole body
    return "  " + nested_add(rows, "    ")[1:-1].replace("add (", "add\n    (", 1)


def table_fields(old_definition: str) -> list[str]:
    """The ``name := value`` fields of a ``where`` definition, each on one
    line.

    >>> table_fields("def f : T where\\n  s := 1\\n  c1 :=\\n    2\\n      + 3\\n")
    ['s := 1', 'c1 := 2 + 3']
    """
    fields: list[str] = []
    line: str
    for line in old_definition.splitlines()[1:]:
        # a field starts a line at two spaces: "  c12 := a.c1 * b.c2"
        if re.match(r"  \w+ :=", line):
            fields.append(line.strip())
        elif line.strip():
            fields[-1] = f"{fields[-1]} {line.strip()}"
    return fields


def cut(text: str, start: str, path: pathlib.Path) -> tuple[str, str, int]:
    """``(the block, the text without it, where it was)``: the block is the doc
    comment that ends directly above the line starting with ``start``, that
    declaration, and the blank line after it."""
    at: int = text.index(start)
    doc: int = text.rindex("/--", 0, at)
    assert text[doc:at].rstrip().endswith("-/"), (path, start)
    end: int = text.index("\n\n", at) + 2
    return (text[doc:end], text[:doc] + text[end:], doc)


#: ``rVectorPart`` for 𝒢₁, which had none.
G1_GRADE_PART: str = """\
/-- Grade-r projection `⟨a⟩_r` on 𝒢₁ (grades 0 and 1; higher r gives 0). -/
noncomputable def rVectorPart (r : ℕ) (a : G1) : G1 :=
  match r with
  | 0 => ⟨a.s, 0⟩
  | 1 => ⟨0, a.c1⟩
  | _ => ⟨0, 0⟩

"""


def redefine(name: str, top_grade: int, table_proof: str) -> None:
    """Rewrite ``wedge`` in one algebra's file, and move its ``rVectorPart``
    there from ``GradeProjection.lean`` when it lives in that file."""
    path: pathlib.Path = PROOFS / f"{name}.lean"
    text: str = path.read_text()
    if DONE_MARKER in text:
        return
    old: str
    where_it_was: int
    old, text, where_it_was = cut(text, f"noncomputable def wedge (a b : {name})", path)
    old_definition: str = old[old.index("noncomputable def") :].rstrip()
    table: str
    if " where" in old_definition.splitlines()[0]:
        fields: list[str] = table_fields(old_definition)
        table = "\n    { " + ",\n      ".join(fields) + " }"
    else:
        table = " " + old_definition.split(":=", 1)[1].strip()
    grade_part: str
    if name == "G1":
        grade_part = G1_GRADE_PART
    else:
        projection: pathlib.Path = PROOFS / "GradeProjection.lean"
        projection_text: str
        grade_part, projection_text, _ = cut(
            projection.read_text(),
            f"noncomputable def rVectorPart (r : ℕ) (a : {name})",
            projection,
        )
        projection.write_text(projection_text)
    subscript: str = "₀₁₂₃"[top_grade]
    new: str = (
        grade_part
        + f"""\
/-- The outer (wedge) product of any two multivectors of 𝒢{subscript} (H&S eq. 1.22):
    `⟨⟨a⟩_r * ⟨b⟩_s⟩_(r+s)` summed over the grades `r` and `s` from 0 to {top_grade}, written
    out. A term with `r + s` above {top_grade} is a grade part that 𝒢{subscript} does not have, so it is
    zero. This is `Gn.outer` with the dimension fixed. -/
noncomputable def wedge (a b : {name}) : {name} :=
{unrolled_sum(top_grade)}

/-- `wedge` as a table of coefficients: what the sum over grades comes to, blade by blade.
    The same table gacalc's `Gn` computes. Proofs that need coordinates rewrite with this. -/
theorem wedge_table (a b : {name}) : wedge a b ={table} := by
  {table_proof}

"""
    )
    path.write_text(text[:where_it_was] + new + text[where_it_was:])


def repoint_lists(path: pathlib.Path, names: tuple[str, ...]) -> int:
    """In every tactic lemma list of ``path``, replace an element that is
    exactly one of ``names`` by that name with ``_table`` appended; return how
    many were replaced."""
    text: str = path.read_text()
    replaced: int = 0

    def repoint(found: re.Match[str]) -> str:
        nonlocal replaced
        before: str = text[: found.start()]
        # a lemma list follows a tactic's name: "simp only [", "rw ["
        if not re.search(
            r"\b(simp only|simp|simpa only|simpa|rw|rwa|simp_rw)\s*$",
            before[-40:],
        ):
            return found.group(0)
        if before[before.rfind("\ntheorem ") + 1 :].startswith(DONE_MARKER):
            # the table's own proof unfolds the definition
            return found.group(0)
        elements: list[str] = found.group(1).split(",")
        index: int
        element: str
        for index, element in enumerate(elements):
            if element.strip() in names:
                elements[index] = element.replace(
                    element.strip(),
                    f"{element.strip()}_table",
                )
                replaced += 1
        return "[" + ",".join(elements) + "]"

    # a bracketed list with no bracket inside, possibly over several lines:
    # "[wedge, mul, ha]"; group 1 is what is between the brackets
    new_text: str = re.sub(r"\[([^\[\]]*)\]", repoint, text)
    if new_text != text:
        path.write_text(new_text)
    return replaced


def main() -> None:
    """Rewrite the algebra group named on the command line."""
    total: int = 0
    path: pathlib.Path
    match sys.argv[1:]:
        case ["g1"]:
            redefine("G1", 1, "simp only [wedge, rVectorPart, mul, add]; ext <;> ring")
            total = repoint_lists(PROOFS / "G1.lean", ("wedge",))
        case ["g23"]:
            redefine(
                "G2",
                2,
                "simp only [wedge, rVectorPart, mul, add, smul, one, e_1, e_2, e_12]"
                "; ext <;> ring",
            )
            redefine("G3", 3, "simp only [wedge, rVectorPart, mul, add]; ext <;> ring")
            for path in sorted(PROOFS.glob("*.lean")):
                if path.name == "G1.lean":
                    continue
                # in the Gn files a bare `wedge` is `Gn.wedge`
                bare: tuple[str, ...] = () if path.name.startswith("Gn") else ("wedge",)
                total += repoint_lists(path, (*bare, "G2.wedge", "G3.wedge"))
        case _:
            raise SystemExit(__doc__)
    print(f"{total} lemma-list elements repointed")


if __name__ == "__main__":
    main()
