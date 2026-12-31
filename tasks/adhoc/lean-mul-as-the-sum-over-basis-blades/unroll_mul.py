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

"""Redefine ``mul`` in the Lean file ``G1``, ``G2`` or ``G3`` as the sum over
every pair of basis blades, keep the coefficient form as the theorem
``mul_table``, and point that algebra's lemma lists at the theorem.

Run in the project's container (it asks gacalc for the products), once per
algebra::

    python tasks/adhoc/lean-mul-as-the-sum-over-basis-blades/unroll_mul.py G1

A second run changes nothing. The lemma-list half is that of the script which
unrolled ``reverse`` (in the history at ``327a5f32``,
``tasks/adhoc/lean-inner-product-in-g2-g3/unroll_reverse.py``).
"""

import pathlib
import re
import sys

ROOT: pathlib.Path = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))

import derive_lean_algebra as oracle  # noqa: E402 -- needs the path above

PROOFS: pathlib.Path = ROOT / "proofs" / "GacalcProofs"

#: The algebras whose namespaces a bare ``mul`` can belong to.
ALGEBRAS: frozenset[str] = frozenset({"G1", "G2", "G3", "Gn"})

#: How many terms the sum has, in words.
TERM_COUNTS: dict[str, str] = {"G1": "four", "G2": "sixteen", "G3": "sixty-four"}


def coefficient_table(old_body: str) -> str:
    r"""The old definition's body as one structure literal.

    >>> coefficient_table(":= ⟨a.s, a.c1⟩")
    '⟨a.s, a.c1⟩'
    >>> print(coefficient_table("where\n  s   := a.s\n  c1  := a.s\n    + b.s"))
    { s := a.s,
          c1 := a.s
        + b.s }
    """
    if old_body.startswith(":="):
        return old_body.removeprefix(":=").strip()
    # the start of a field, at two spaces: "\n  c12 :=\n    "; group 1 is its name
    fields: list[str] = re.split(r"\n  (\w+)\s*:=\s*", old_body.removeprefix("where"))
    return (
        "{ "
        + ",\n      ".join(
            f"{name} := {value.rstrip()}"
            for name, value in zip(fields[1::2], fields[2::2], strict=True)
        )
        + " }"
    )


def collected(n: int) -> str:
    """The end of ``mul_table``'s proof: one case for each coefficient, under a
    comment naming the pairs of blades that land on it.

    >>> print(collected(1))
      · -- the coefficient of 1, from 1*1 and e₁*e₁
        ring
      · -- the coefficient of e₁, from 1*e₁ and e₁*1
        ring
    """

    def case(blade: oracle.Blade) -> str:
        pairs: list[str] = [
            f"{oracle.blade_in_words(left)}*{oracle.blade_in_words(right)}"
            for left, right, _, product in oracle.lean_product_terms(n)
            if product == blade
        ]
        text: str = (
            f"the coefficient of {oracle.blade_in_words(blade)}, from"
            f" {', '.join(pairs[:-1])} and {pairs[-1]}"
        )
        return f"  · -- {text}\n    ring"

    return "\n".join(map(case, oracle.blades(n)))


def redefine(name: str) -> None:
    """Rewrite ``mul`` in the file of the algebra ``name``, moving the
    coefficient form into ``mul_table``."""
    path: pathlib.Path = PROOFS / f"{name}.lean"
    text: str = path.read_text()
    if f"theorem mul_table (a b : {name})" in text:
        return
    # the old definition up to the blank line after it:
    # "noncomputable def mul (a b : G2) : G2 where\n  s := …"; group 1 is
    # everything after the type, ":= ⟨…⟩" or "where …"
    old: re.Match[str] | None = re.search(
        rf"noncomputable def mul \(a b : {name}\) : {name} (.*?)\n\n",
        text,
        flags=re.DOTALL,
    )
    assert old is not None, path
    doc: int = text.rindex("/--", 0, old.start())
    assert text[doc : old.start()].rstrip().endswith("-/"), path
    n: int = int(name[1])
    constants: str = ", ".join(
        "e_" + "".join(map(str, blade)) if blade else "one"
        for blade in oracle.blades(n)
    )
    new: str = f"""\
/-- The geometric product of any two multivectors of 𝒢{"₀₁₂₃"[n]}: write `a` and `b` in the basis,
    distribute, and replace each product of two basis blades by the blade it comes to, with
    its sign. That is {TERM_COUNTS[name]} terms, one for each pair of blades, by the blade of `a` and then
    the blade of `b`; the comment beside a term is the basis product it uses. This is the
    product of `Gn` (`Gn.mul_apply`) with the dimension fixed. The terms are the output of
    `tools/derive_lean_algebra.py {n} --lean-mul`. -/
noncomputable def mul (a b : {name}) : {name} :=
{oracle.lean_mul(n)}

/-- `mul` in coordinates: the terms of the sum collected blade by blade. The same table
    gacalc's `Gn` computes (`tools/derive_lean_algebra.py`). -/
theorem mul_table (a b : {name}) : mul a b =
    {coefficient_table(old.group(1))} := by
  -- each basis blade is a list of coefficients, one of them 1 and the others 0
  simp only [mul, add, smul, {constants}]
  -- collect (ring: + and * are commutative and associative, * is distributive over +,
  -- and a term on another blade is multiplied by 0)
  ext
{collected(n)}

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
    ``mul`` of the algebra ``name`` (bare inside that algebra's namespace,
    or qualified anywhere) by ``mul_table``; return how many were
    replaced."""
    text: str = path.read_text()
    qualified: tuple[str, ...] = (
        f"{name}.mul",
        f"GacalcProofs.{name}.mul",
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
            "theorem mul_table",
        ):
            # the table's own proof unfolds the definition
            return found.group(0)
        inside: bool = algebra_at(text, found.start()) == name
        elements: list[str] = found.group(1).split(",")
        index: int
        element: str
        for index, element in enumerate(elements):
            bare: str = element.strip()
            if bare in qualified or (inside and bare == "mul"):
                elements[index] = element.replace(bare, f"{bare}_table")
                replaced += 1
        return "[" + ",".join(elements) + "]"

    # a bracketed list with no bracket inside, possibly over several lines:
    # "[mul, add, ha]"; group 1 is what is between the brackets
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
