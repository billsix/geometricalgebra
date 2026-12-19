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

"""The angle between two vectors in four and five dimensions, from a right triangle.

Drop the perpendicular from the tip of ``b`` to the line of ``a``. The leg along ``a``
is ``(|b| * cos(θ) / |a|) * a`` and the leg across has length ``|b| * sin(θ)``: that
triangle is what ``θ`` means, with no dot or wedge in it. Each test is the symbolic
Python twin of a theorem in ``proofs/GacalcProofs/GnAngle.lean``, which proves it for
every dimension; here gacalc's ``Gn`` computes it with a symbol for every coordinate.
Lengths are compared by their squares, since both sides are positive square roots.
"""

import pytest
import sympy

import gacalc.gn as gn
from gacalc.base import MultiVectorBase, Real
from gacalc.gn import Gn

BASIS: tuple[Gn, ...] = (gn.e_1, gn.e_2, gn.e_3, gn.e_4, gn.e_5)
in_four_and_five_dimensions: pytest.MarkDecorator = pytest.mark.parametrize(
    "n",
    [4, 5],
    ids=["4d", "5d"],
)
# Gn simplifies every coefficient as it goes, so a rejection with ten symbols is slow.
in_four_and_slowly_five_dimensions: pytest.MarkDecorator = pytest.mark.parametrize(
    "n",
    [pytest.param(4, id="4d"), pytest.param(5, id="5d", marks=pytest.mark.slow)],
)


def symbolic_vector(prefix: str, n: int) -> Gn:
    """``prefix_1 * e_1 + … + prefix_n * e_n``, a symbol for every coordinate."""
    return sum(
        (
            Gn.from_real(sympy.Symbol(f"{prefix}_{i}")) * e
            for i, e in enumerate(BASIS[:n], start=1)
        ),
        start=gn.zero,
    )


def is_zero(value: Real) -> bool:
    """Whether a symbolic number is zero for every value of its symbols."""
    return sympy.simplify(sympy.sympify(value)) == 0


# twin: GacalcProofs.Gn.existsUnique_angle
@pytest.mark.slow
@in_four_and_five_dimensions
def test_the_two_legs_and_b_are_a_right_triangle(n: int) -> None:
    """``|a + r|² = |a|² + |r|²`` and ``|b|² = |p|² + |r|²``, for ``b = p + r``.

    ``p`` is the leg along ``a`` and ``r`` the leg across. The first equation is
    Pythagoras for ``a`` and ``r``, which is how the Lean says "perpendicular"
    without the dot product.
    """
    a: Gn = symbolic_vector("a", n)
    b: Gn = symbolic_vector("b", n)
    along: MultiVectorBase = b.projected_onto(a)
    across: MultiVectorBase = b.rejected_away_from(a)
    assert all(is_zero(coefficient) for coefficient in b - along - across)
    assert is_zero(
        (a + across).magnitude_squared()
        - a.magnitude_squared()
        - across.magnitude_squared()
    )
    assert is_zero(
        b.magnitude_squared() - along.magnitude_squared() - across.magnitude_squared()
    )


# twin: GacalcProofs.Gn.dot_eq_magnitude_mul_cos
@in_four_and_five_dimensions
def test_dot_is_length_times_reach_along(n: int) -> None:
    """``|a|² * p = (a · b) * a``, for the leg ``p`` along ``a``.

    The triangle writes that leg as ``(|b| * cos(θ) / |a|) * a``, so this is
    ``a · b = |a| * |b| * cos(θ)`` with both sides times ``a / |a|²``.
    """
    a: Gn = symbolic_vector("a", n)
    b: Gn = symbolic_vector("b", n)
    difference: MultiVectorBase = (
        b.projected_onto(a) * a.magnitude_squared() - a * a.dot(b).scalar_part()
    )
    assert all(is_zero(coefficient) for coefficient in difference)


# twin: GacalcProofs.Gn.magnitude_wedge_eq_magnitude_mul_sin
@in_four_and_slowly_five_dimensions
def test_wedge_is_base_times_height(n: int) -> None:
    """``|a ∧ b|² = |a|² * |r|²``, for the leg ``r`` across ``a``.

    The triangle gives ``|r| = |b| * sin(θ)``, so this is the square of
    ``|a ∧ b| = |a| * |b| * sin(θ)``.
    """
    a: Gn = symbolic_vector("a", n)
    b: Gn = symbolic_vector("b", n)
    height: MultiVectorBase = b.rejected_away_from(a)
    assert is_zero(
        a.wedge(b).magnitude_squared()
        - a.magnitude_squared() * height.magnitude_squared()
    )
