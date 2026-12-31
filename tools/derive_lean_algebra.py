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

    n: int = int(sys.argv[1]) if len(sys.argv) > 1 else 3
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
