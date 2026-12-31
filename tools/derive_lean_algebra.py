#!/usr/bin/env python3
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

"""Derive a from-scratch Lean geometric-algebra's product / wedge / inner /
reverse formulas from gacalc's `Gn` reference (the oracle), for verbatim transcription
into a Lean `G<n>` module (e.g. `proofs/GacalcProofs/G3.lean`).

Runs `Gn` on two fully-symbolic *n*-dimensional multivectors (one sympy symbol
per basis blade) and prints each output coefficient of the geometric product
``A * B``, the wedge ``A ^ B``, the Hestenes inner product ``A · B``, and the
reverse ``A~``, as an expanded formula.
This is the mechanical "before" (per the repo's codegen / instrumentation
conventions — derive the target mechanically, never hand-transcribe), so the Lean
product is **correct-by-construction against gacalc** rather than hand-derived.

Parallels ``tools/gen_specialized.py`` (which generates the *Python* specialized
classes ``G``); this emits the formulas for their *Lean* twins in
``proofs/GacalcProofs/``. The coefficient/field names match the Lean struct
fields: ``s`` for the scalar, ``12`` for e₁ * e₂, etc. (single-digit indices, so
n ≤ 9).

Run in the container (needs gacalc importable):

    python tools/derive_lean_algebra.py [N]        # N = dimension, default 3

or, from the host via the project's container:

    make shell-exec CMD='python tools/derive_lean_algebra.py 3'

``python tools/derive_lean_algebra.py 3 --lean-mul`` prints instead the body of the
Lean definition of ``mul``: the sum over every pair of basis blades.
"""

import itertools
import sys
from collections.abc import Mapping, Sequence

import sympy

from gacalc.base import Blade, Real
from gacalc.gn import Gn


def blades(n: int) -> list[tuple[int, ...]]:
    """All canonical basis blades of 𝒢ₙ, grade-ascending then lexicographic —
    matching gacalc's canonical blade keys (sorted ascending index tuples)."""
    out: list[tuple[int, ...]] = []
    grade: int
    for grade in range(n + 1):
        out.extend(itertools.combinations(range(1, n + 1), grade))
    return out


def lean_product_terms(n: int) -> list[tuple[Blade, Blade, int, Blade]]:
    """Every pair of basis blades of 𝒢ₙ with what it multiplies to in gacalc's
    `Gn`: ``(left, right, sign, blade)`` means ``left * right = sign * blade``.

    The pairs come by the left blade, then by the right one, the order in which
    a student distributes one factor over the other.

    >>> lean_product_terms(1)
    [((), (), 1, ()), ((), (1,), 1, (1,)), ((1,), (), 1, (1,)), ((1,), (1,), 1, ())]
    """

    def product(left: Blade, right: Blade) -> tuple[Blade, Blade, int, Blade]:
        blade: Blade
        sign: Real
        ((blade, sign),) = (
            (Gn.from_blade_dict({left: 1}) * Gn.from_blade_dict({right: 1}))
            .to_blade_dict()
            .items()
        )
        return left, right, int(sign), blade

    return [product(left, right) for left in blades(n) for right in blades(n)]


def blade_in_words(blade: Blade) -> str:
    """A basis blade as a Lean comment writes it.

    >>> blade_in_words(()), blade_in_words((1,)), blade_in_words((1, 2))
    ('1', 'e₁', 'e₁₂')
    """
    return "e" + "".join("₀₁₂₃₄₅₆₇₈₉"[index] for index in blade) if blade else "1"


def lean_mul(n: int) -> str:
    """The body of the Lean definition of ``mul`` in ``G<n>``: ``a`` and ``b``
    written in the basis and distributed, one term for each pair of blades, with
    the basis product the term rests on beside it.

    >>> print(lean_mul(1))
      add
        -- `a.s*1` times each term of `b`
        (add
          (smul (a.s * b.s) one)  -- 1*1 = 1
          (smul (a.s * b.c1) e_1))  -- 1*e₁ = e₁
        -- `a.c1*e₁` times each term of `b`
        (add
          (smul (a.c1 * b.s) e_1)  -- e₁*1 = e₁
          (smul (a.c1 * b.c1) one))  -- e₁*e₁ = 1
    """

    def field(blade: Blade) -> str:
        return "c" + "".join(map(str, blade)) if blade else "s"

    def term(left: Blade, right: Blade, sign: int, blade: Blade) -> str:
        coefficient: str = f"a.{field(left)} * b.{field(right)}"
        element: str = "e_" + "".join(map(str, blade)) if blade else "one"
        return (
            f"(smul ({coefficient}) {element})"
            if sign == 1
            else f"(smul (-({coefficient})) {element})"
        )

    def basis_product(left: Blade, right: Blade, sign: int, blade: Blade) -> str:
        return (
            f"{blade_in_words(left)}*{blade_in_words(right)}"
            f" = {'' if sign == 1 else '−'}{blade_in_words(blade)}"
        )

    count: int = 2**n
    # a sum nested to the left opens every `add` at the top: "add (add (add", and
    # each summand but the first and the last then closes one
    opening: str = "add (" * (count - 2) + "add"

    def row(index: int, left: Blade) -> str:
        """The term of ``a`` on the blade ``left``, times every term of ``b``."""
        products: list[tuple[Blade, Blade, int, Blade]] = [
            product for product in lean_product_terms(n) if product[0] == left
        ]
        # a row stands in parentheses, so its last summand closes that one too,
        # and a row between the first and the last closes one of the outer sum
        closing: list[str] = ["", *[")"] * (count - 2), ")"]
        closing[-1] += ")" if 0 < index < count - 1 else ""
        return "\n".join(
            [
                f"    -- `a.{field(left)}*{blade_in_words(left)}`"
                " times each term of `b`",
                f"    ({opening}",
                *(
                    f"      {term(*product)}{closed}  -- {basis_product(*product)}"
                    for product, closed in zip(products, closing, strict=True)
                ),
            ]
        )

    return "\n".join(
        [f"  {opening}", *(row(index, left) for index, left in enumerate(blades(n)))]
    )


def main() -> None:

    def blade_name(bl: tuple[int, ...], prefix: str) -> str:
        """Field-name for a blade: () -> '<prefix>s', (1,2) -> '<prefix>12', etc."""
        suffix: str = "s" if bl == () else "".join(str(i) for i in bl)
        return prefix + suffix

    def dump(
        title: str,
        value: Gn,
        prefix: str,
        all_blades: Sequence[tuple[int, ...]],
    ) -> None:
        """Print each coefficient of `value` as `<prefix><blade> = <formula>`."""
        coefs: Mapping[Blade, Real] = value.to_blade_dict()
        print(f"\n=== {title} ===")  # noqa: T201 -- derived formulas are the tool's output
        bl: tuple[int, ...]
        for bl in all_blades:
            coef: object = sympy.expand(coefs.get(bl, sympy.Integer(0)))
            print(f"{blade_name(bl, prefix)} = {coef}")  # noqa: T201 -- see above

    n: int
    match sys.argv[1:]:
        case []:
            n = 3
        case [dimension]:
            n = int(dimension)
        case [dimension, "--lean-mul"]:
            print(lean_mul(int(dimension)))  # noqa: T201 -- the tool's output
            return
        case _:
            raise SystemExit(__doc__)
    all_blades: list[tuple[int, ...]] = blades(n)
    a: dict[tuple[int, ...], sympy.Symbol] = {
        bl: sympy.Symbol(blade_name(bl, "a")) for bl in all_blades
    }
    b: dict[tuple[int, ...], sympy.Symbol] = {
        bl: sympy.Symbol(blade_name(bl, "b")) for bl in all_blades
    }
    A: Gn = Gn.from_blade_dict(a)
    B: Gn = Gn.from_blade_dict(b)
    dump(f"geometric product  A * B  (𝒢{n})", A * B, "c", all_blades)
    dump("wedge  A ^ B", A.outer_product(B), "w", all_blades)
    dump("inner product  A · B", A.inner_product(B), "i", all_blades)
    dump("reverse  A~ (grade sign)", A.reverse(), "r", all_blades)


if __name__ == "__main__":
    main()
