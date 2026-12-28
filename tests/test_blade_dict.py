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

"""Dedicated tests for the blade coefficient dictionary — THE interchange format.

Every representation (``Gn``, ``g1.G``/``g2.G``/``g3.G``, the graded subtypes) converts
to and from a blade dict (``Mapping[Blade, Real]``), and all shared arithmetic in
``base.py`` routes through it.  Other suites use the interchange incidentally
(conversion helpers); this one pins its *contract*:

- round-trip identity per representation;
- cross-representation conversion preserves coefficients;
- canonical keys (strictly increasing index tuples; ``()`` is the scalar blade);
- readers omit exact-zero coefficients and treat a missing blade as 0 —
  with the eager/lazy split: ``Gn`` simplifies a hidden zero away, the lazy
  classes keep it (structural ``!= 0`` only);
- a graded type's ``from_blade_dict`` holds ONLY its own blades (another key
  raises — why results must be built via dispatching arithmetic);
- coefficient types survive the round trip (float stays float in the lazy
  classes; ``Gn``'s eager simplify normalizes numbers to sympy).

Non-canonical keys (unsorted or repeated indices) are rejected loudly:
``from_blade_dict`` raises ``ValueError`` in every representation (decision (a)
of the validate-blade-dict-keys task, 2026-07-29 — replacing two divergent
*silent* failure modes: ``Gn`` used to store a ``(2, 1)`` key raw, ``g2.G`` used
to drop it).  ``(2, 1)`` is deliberately NOT read as the signed permutation
``-e1e2``.
"""

from collections.abc import Mapping

import pytest
import sympy

import gacalc.g1 as g1
import gacalc.g2 as g2
import gacalc.g3 as g3
from gacalc.base import Blade, MultiVectorBase, Real
from gacalc.gn import Gn

# every concrete representation, with a dense sample value's blade dict
SAMPLES: list[tuple[type[MultiVectorBase], Mapping[Blade, Real]]] = [
    (Gn, {(): 1, (1,): 2, (2,): 3, (1, 2): 4}),
    (g1.G, {(): 1, (1,): 2}),
    (g2.G, {(): 1, (1,): 2, (2,): 3, (1, 2): 4}),
    (
        g3.G,
        {
            (): 1,
            (1,): 2,
            (2,): 3,
            (3,): 4,
            (1, 2): 5,
            (1, 3): 6,
            (2, 3): 7,
            (1, 2, 3): 8,
        },
    ),
    (g2.Scalar, {(): 5}),
    (g2.Vector, {(1,): 2, (2,): 3}),
    (g2.Bivector, {(1, 2): 4}),
    (g2.Versor, {(): 1, (1, 2): 4}),
    (g3.Vector, {(1,): 2, (2,): 3, (3,): 4}),
    (g3.Bivector, {(1, 2): 5, (1, 3): 6, (2, 3): 7}),
    (g3.Trivector, {(1, 2, 3): 8}),
    (g3.Versor, {(): 1, (1, 2): 5, (1, 3): 6, (2, 3): 7}),
]


def test_roundtrip_identity() -> None:
    # from_blade_dict(x.to_blade_dict()) == x, and the dict itself round-trips
    # verbatim, for every representation.
    cls: type[MultiVectorBase]
    d: Mapping[Blade, Real]
    for cls, d in SAMPLES:
        x: MultiVectorBase = cls.from_blade_dict(d)
        assert cls.from_blade_dict(x.to_blade_dict()) == x
        assert x.to_blade_dict() == d


def test_cross_representation_preserves_coefficients() -> None:
    # Gn -> dict -> specialized -> dict -> Gn is the identity on the dict.
    d: Mapping[Blade, Real] = {(): 1, (1,): 2, (2,): 3, (1, 2): 4}
    g: Gn = Gn.from_blade_dict(d)
    specialized: g2.G = g2.G.from_blade_dict(g.to_blade_dict())
    assert specialized.to_blade_dict() == d
    assert Gn.from_blade_dict(specialized.to_blade_dict()) == g


def test_arithmetic_through_interchange_agrees() -> None:
    # the same addition done in Gn and in g3.G produces the same blade dict
    a: Mapping[Blade, Real] = {(1,): 1, (1, 2): 2}
    b: Mapping[Blade, Real] = {(): 5, (1,): 10}
    gn_sum: Mapping[Blade, Real] = (
        Gn.from_blade_dict(a) + Gn.from_blade_dict(b)
    ).to_blade_dict()
    g3_sum: Mapping[Blade, Real] = (
        g3.G.from_blade_dict(a) + g3.G.from_blade_dict(b)
    ).to_blade_dict()
    assert gn_sum == g3_sum == {(): 5, (1,): 11, (1, 2): 2}


@pytest.mark.parametrize(
    ("cls", "n"),
    [(Gn, 3), (g2.G, 2), (g3.G, 3)],
    ids=["Gn", "g2.G", "g3.G"],
)
def test_canonical_keys_are_sorted_index_tuples(
    cls: type[MultiVectorBase],
    n: int,
) -> None:
    # every key any representation ever EMITS is a strictly increasing tuple of
    # basis-vector indices (the writer-side precondition, held by construction)
    dense: MultiVectorBase = sum(
        ((i + 1) * b for i, b in enumerate(cls.bases(n))),
        start=cls.zero(),
    )
    blade: Blade
    for blade in (dense * dense).to_blade_dict():
        assert list(blade) == sorted(set(blade))


@pytest.mark.parametrize("cls", [Gn, g2.G], ids=["Gn", "g2.G"])
def test_zero_coefficients_omitted_missing_reads_zero(
    cls: type[MultiVectorBase],
) -> None:
    # readers omit exact zeros; a missing blade reads as 0
    x: MultiVectorBase = cls.from_blade_dict({(1,): 0, (2,): 3})
    assert x.to_blade_dict() == {(2,): 3}
    assert x.coefficient(cls.basis_vector(1)) == 0


def test_hidden_zero_eager_vs_lazy() -> None:
    # the eager/lazy split, visible through the interchange: Gn simplifies
    # cos^2 + sin^2 - 1 to zero and omits the blade; the lazy g2.G keeps the
    # un-reduced coefficient (only structural != 0 is pruned).  Equality still
    # holds (it is simplify-aware).
    t: sympy.Symbol = sympy.Symbol("t")
    hidden_zero: sympy.Expr = sympy.cos(t) ** 2 + sympy.sin(t) ** 2 - 1
    assert Gn.from_blade_dict({(1,): hidden_zero}).to_blade_dict() == {}
    lazy: g2.G = g2.G.from_blade_dict({(1,): hidden_zero})
    assert lazy.to_blade_dict() == {(1,): hidden_zero}
    assert lazy == g2.G.zero()


def test_graded_from_blade_dict_raises_on_a_blade_it_has_no_field_for() -> None:
    # A graded type's from_blade_dict holds ONLY its own blades, and says so
    # for any other key: dropping it would give a value that was not asked for.
    # This is why results carrying a new grade must be built via dispatching
    # arithmetic (e.g. Bivector + scalar -> Versor), never by from_blade_dict
    # on the operand's type -- the trap exp() documents.
    with pytest.raises(ValueError, match="Bivector cannot hold the basis blade 1"):
        g2.Bivector.from_blade_dict({(): 7, (1, 2): 3})
    with pytest.raises(ValueError, match="Vector cannot hold the basis blade e_12"):
        g3.Vector.from_blade_dict({(1,): 1, (1, 2): 9})
    # the full class holds its dimension's blades only
    with pytest.raises(ValueError, match="G cannot hold the basis blade e_3; use Gn"):
        g2.G.from_blade_dict({(3,): 9})
    # the Versor spans scalar + bivectors, so both survive there
    assert g2.Versor.from_blade_dict({(): 7, (1, 2): 3}).to_blade_dict() == {
        (): 7,
        (1, 2): 3,
    }


@pytest.mark.parametrize(
    "cls",
    [Gn, g2.G, g2.Bivector],
    ids=["Gn", "g2.G", "g2.Bivector"],
)
def test_non_canonical_keys_raise(cls: type[MultiVectorBase]) -> None:
    # every representation rejects an unsorted or repeated-index key loudly;
    # (2, 1) is NOT read as the signed permutation -e1e2
    with pytest.raises(ValueError, match="not canonical"):
        cls.from_blade_dict({(2, 1): 5})
    with pytest.raises(ValueError, match="not canonical"):
        cls.from_blade_dict({(1, 1): 5})


def test_coef_types_survive_lazy_roundtrip() -> None:
    # lazy classes hand back exactly what was put in: float stays float, int
    # stays int, sympy stays sympy
    d: Mapping[Blade, Real] = g2.Vector.from_blade_dict(
        {(1,): 1.5, (2,): 2}
    ).to_blade_dict()
    assert type(d[(1,)]) is float and type(d[(2,)]) is int
    sym: Mapping[Blade, Real] = g2.Vector.from_blade_dict(
        {(1,): sympy.Symbol("x")}
    ).to_blade_dict()
    assert isinstance(sym[(1,)], sympy.Expr)
    # Gn eager-simplifies, which normalizes numbers to sympy objects -- value
    # equality holds even though the coefficient TYPE changes
    assert Gn.from_blade_dict({(1,): 1.5}).to_blade_dict()[(1,)] == 1.5
