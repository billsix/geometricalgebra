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


import itertools
import unittest.mock
from collections.abc import Mapping

import pytest
import sympy

import gacalc.g2 as g2
import gacalc.g3 as g3
from gacalc.base import Blade, MultiVectorBase, Real
from gacalc.gn import (
    MultiVector,
    a_1,
    a_2,
    a_3,
    b_1,
    b_2,
    b_3,
    e_1,
    e_2,
    e_3,
    e_4,
    one,
    projection_rotation,
    zero,
)
from gacalc.transforms import ComposableFunction


def test_multivector_add() -> None:
    a: MultiVector = 5 * e_1 + 6 * e_2
    b: MultiVector = 7 * e_1 + 8 * e_2
    assert (a + b) == (12 * e_1 + 14 * e_2)

    c: MultiVector = 7 * e_1 + 2 * e_2
    d: MultiVector = 1 * e_1 + 3 * e_3
    assert (c + d) == (8 * e_1 + 2 * e_2 + 3 * e_3)


def test_multivector_subtract() -> None:
    a: MultiVector = 5 * e_1 + 6 * e_2
    b: MultiVector = 7 * e_1 + 9 * e_2
    assert (b - a) == (2 * e_1 + 3 * e_2)


def test_multivector_absolute_units() -> None:
    # test addition
    assert (1 * e_1 + 1 * e_2) == (1 * e_2 + 1 * e_1)

    # test scalar multiplication
    assert (e_1 * 2) == (1 * e_1 + 1 * e_1)
    assert (2 * e_1) == (1 * e_1 + 1 * e_1)
    assert (e_2 * 2) == (1 * e_2 + 1 * e_2)
    assert (2 * e_2) == (1 * e_2 + 1 * e_2)

    # test addition on relative units
    assert ((1 * e_1 + 1 * e_2) * 2) == ((1 * e_1 + 1 * e_2) + (1 * e_1 + 1 * e_2))

    # test permutations
    assert (e_1 * e_2 * e_3).magnitude_squared() == 1
    assert (e_1 * e_3 * e_2) == -1 * (e_1 * e_2 * e_3)
    assert (e_3 * e_1 * e_2) == (e_1 * e_2 * e_3)
    assert (e_3 * e_2 * e_1) == -1 * (e_1 * e_2 * e_3)
    assert (e_2 * e_1 * e_3) == -1 * (e_1 * e_2 * e_3)
    assert (e_2 * e_3 * e_1) == (e_1 * e_2 * e_3)

    # test internal representation
    # 2D
    assert (a_1 * e_1) * (b_2 * e_2) == MultiVector({(1, 2): a_1 * b_2})
    assert (b_2 * e_2) * (a_1 * e_1) == MultiVector({(1, 2): -a_1 * b_2})

    # 3D
    assert (a_1 * e_2) * (b_2 * e_3) == MultiVector({(2, 3): a_1 * b_2})
    assert (b_2 * e_3) * (a_1 * e_2) == MultiVector({(2, 3): -a_1 * b_2})

    # 3D
    assert (a_1 * e_3) * (b_2 * e_1) == MultiVector({(1, 3): -a_1 * b_2})
    assert (b_2 * e_1) * (a_1 * e_3) == MultiVector({(1, 3): a_1 * b_2})

    # 4D
    assert (a_1 * e_1) * (b_2 * e_4) == MultiVector({(1, 4): a_1 * b_2})
    assert (b_2 * e_4) * (a_1 * e_1) == MultiVector({(1, 4): -a_1 * b_2})

    # 4D
    assert (a_1 * e_4) * (b_2 * e_2) == MultiVector({(2, 4): -a_1 * b_2})
    assert (b_2 * e_2) * (a_1 * e_4) == MultiVector({(2, 4): a_1 * b_2})

    # 4D
    assert (a_1 * e_3) * (b_2 * e_4) == MultiVector({(3, 4): a_1 * b_2})
    assert (b_2 * e_4) * (a_1 * e_3) == MultiVector({(3, 4): -a_1 * b_2})

    # 4D
    assert (a_3 * e_2) * (a_1 * e_3) * (b_2 * e_4) == MultiVector(
        {(2, 3, 4): a_3 * a_1 * b_2}
    )
    assert (a_1 * e_3) * (a_3 * e_2) * (b_2 * e_4) == MultiVector(
        {(2, 3, 4): -a_3 * a_1 * b_2}
    )
    assert (a_1 * e_3) * (b_2 * e_4) * (a_3 * e_2) == MultiVector(
        {(2, 3, 4): a_3 * a_1 * b_2}
    )


def test_multivector_mult() -> None:
    a: MultiVector = 3 * e_1 + 4 * e_2
    assert a.magnitude_squared() == 25

    assert (a * a) == MultiVector.from_real(25)
    assert (a * a).is_scalar()

    i: MultiVector = MultiVector.unit_pseudoscalar(2)
    assert (a * i) == (-4 * e_1 + 3 * e_2)
    assert ((a * i) * i) == -3 * e_1 + -4 * e_2

    # general 2D vectors: the geometric product is the scalar dot plus the
    # bivector wedge -- read both parts off explicitly:
    u: MultiVector = MultiVector.from_real(a_1) * e_1 + MultiVector.from_real(a_2) * e_2
    v: MultiVector = MultiVector.from_real(b_1) * e_1 + MultiVector.from_real(b_2) * e_2
    assert (u * v) == (
        MultiVector.from_real(a_1 * b_1 + a_2 * b_2)  # dot: u·v
        + (a_1 * b_2 - a_2 * b_1) * e_1 * e_2  # wedge: (u∧v) * e_12
    )
    # the same product, split via the pseudoscalar i:
    assert (u * v) == u.dot(v) + (u * i).dot(v) * i


def test_multivector_mult3d() -> None:
    def planewise_wedge(
        plane: MultiVectorBase,
        vec1: MultiVectorBase,
        vec2: MultiVectorBase,
    ) -> MultiVectorBase:
        proj: ComposableFunction[MultiVectorBase] = MultiVector.project(plane)
        return proj(vec1).wedge(proj(vec2))

    # general 3D vectors:
    u: MultiVector = (
        MultiVector.from_real(a_1) * e_1
        + MultiVector.from_real(a_2) * e_2
        + MultiVector.from_real(a_3) * e_3
    )
    v: MultiVector = (
        MultiVector.from_real(b_1) * e_1
        + MultiVector.from_real(b_2) * e_2
        + MultiVector.from_real(b_3) * e_3
    )

    # the geometric product = the scalar dot + the three bivector wedge parts:
    assert (u * v) == (
        MultiVector.from_real(a_1 * b_1 + a_2 * b_2 + a_3 * b_3)  # dot
        + (a_1 * b_2 - a_2 * b_1) * e_1 * e_2  # wedge in the e_1 * e_2 plane
        + (a_2 * b_3 - a_3 * b_2) * e_2 * e_3  # wedge in the e_2 * e_3 plane
        + (a_3 * b_1 - a_1 * b_3) * e_3 * e_1  # wedge in the e_3 * e_1 plane
    )

    # the dot product, explicitly:
    assert u.dot(v).scalar_part() == a_1 * b_1 + a_2 * b_2 + a_3 * b_3

    # and the product rebuilt as dot + (the wedge summed over the three planes):
    assert (u * v) == sum(
        [
            u.dot(v),
            *[
                planewise_wedge(plane=axis_1.wedge(axis_2), vec1=u, vec2=v)
                for axis_1, axis_2 in itertools.combinations(
                    [1 * e_1, 1 * e_2, 1 * e_3],
                    2,
                )
            ],
        ],
        start=zero,
    )
    assert u.wedge(v) == sum(
        [
            planewise_wedge(plane=axis_1 * axis_2, vec1=u, vec2=v)
            for axis_1, axis_2 in itertools.combinations([1 * e_1, 1 * e_2, 1 * e_3], 2)
        ],
        start=zero,
    )


def test_multivector_dual() -> None:
    # the dual of a general 2D vector rotates it 90 degrees:
    u2: MultiVector = (
        MultiVector.from_real(a_1) * e_1 + MultiVector.from_real(a_2) * e_2
    )
    assert u2.dual(n=2) == a_2 * e_1 - a_1 * e_2

    # the dual of a general 3D vector is the perpendicular bivector:
    u3: MultiVector = (
        MultiVector.from_real(a_1) * e_1
        + MultiVector.from_real(a_2) * e_2
        + MultiVector.from_real(a_3) * e_3
    )
    assert u3.dual(n=3) == -a_3 * e_1 * e_2 - a_2 * e_3 * e_1 - a_1 * e_2 * e_3


def test_multivector_grade() -> None:
    a: MultiVector = 3 * e_1 + 4 * e_2
    assert a.r_vector_part(0) == zero
    assert a.scalar_part() == 0
    assert a.max_grade() == 1

    b: MultiVector = 3 * e_1 + 4 * e_2

    assert (b * b).scalar_part() == 25
    assert (b * b).r_vector_part(1) == zero
    assert (b * b).r_vector_part(2) == zero
    assert (b * b).max_grade() == 0

    c: MultiVector = -4 * e_1 + 3 * e_2
    assert (b * c).scalar_part() == 0
    assert (b * c).r_vector_part(1) == zero
    assert (b * c).r_vector_part(2) == 25 * e_1 * e_2
    assert (b * c).max_grade() == 2

    I3: MultiVector = e_1 * e_2 * e_3
    assert I3.scalar_part() == 0
    assert I3.r_vector_part(1) == zero
    assert I3.r_vector_part(2) == zero
    assert I3.r_vector_part(3) == I3
    assert I3.max_grade() == 3


def test_is_homogeneous_of_grade_r() -> None:
    a: MultiVector = 3 * e_1 + 4 * e_2
    assert a.is_homogeneous_of_grade_r(1)
    assert (a * a).is_homogeneous_of_grade_r(0)
    assert not (a * a).is_homogeneous_of_grade_r(1)
    assert not (a * a).is_homogeneous_of_grade_r(2)

    b: MultiVector = -4 * e_1 + 3 * e_2

    assert (a * b).is_homogeneous_of_grade_r(2)
    assert (a.wedge(b)).is_homogeneous_of_grade_r(2)

    c: MultiVector = 0 * e_1 + 5 * e_2
    assert not (a * c).is_homogeneous_of_grade_r(2)
    assert (a.wedge(c)).is_homogeneous_of_grade_r(2)


def test_zero_multivector_is_homogeneous_of_every_grade() -> None:
    """The zero multivector has no present blades, so it is trivially homogeneous of
    EVERY grade -- consistent with ``is_scalar(zero) == True``.  The grade predicates
    must return that, not crash on ``max([])``.  Regression for the max_grade()-on-zero
    bug (across representations: general Gn, a graded type, and the full G)."""
    z: MultiVectorBase
    for z in (zero, g2.Vector.zero(), g2.G.zero(), g3.Bivector.zero()):
        assert z.max_grade() == 0
        assert z.is_scalar()
        assert z.is_vector()
        assert z.is_bivector()
        assert z.is_trivector()
        assert z.is_r_vector()
        assert z.is_homogeneous_of_grade_r(0)
        assert z.is_homogeneous_of_grade_r(1)
        assert z.is_homogeneous_of_grade_r(2)


def test_even_part_odd_part() -> None:
    u: MultiVector = (
        MultiVector.from_real(a_1) * e_1
        + MultiVector.from_real(a_2) * e_2
        + MultiVector.from_real(a_3) * e_3
    )
    v: MultiVector = (
        MultiVector.from_real(b_1) * e_1
        + MultiVector.from_real(b_2) * e_2
        + MultiVector.from_real(b_3) * e_3
    )
    # a vector is purely odd (grade 1):
    assert u.odd_part() == u
    assert u.even_part() == zero
    # a product of two vectors is purely even (scalar + bivector):
    assert (u * v).odd_part() == zero
    assert (u * v).even_part() == u * v
    # any multivector is the sum of its even and odd parts:
    assert (u * v) == (u * v).odd_part() + (u * v).even_part()


def test_multivector_abs_sin() -> None:
    a: MultiVector = 3 * e_1 + 4 * e_2
    assert a.abs_sin(a) == 0  # the angle a vector makes with itself is 0
    b: MultiVector = -4 * e_1 + 3 * e_2
    assert a.abs_sin(b) == 1  # perpendicular vectors

    # general 2D vectors: sin(θ) * |u| * |v| == |u ∧ v| (the definition of abs_sin):
    u: MultiVector = MultiVector.from_real(a_1) * e_1 + MultiVector.from_real(a_2) * e_2
    v: MultiVector = MultiVector.from_real(b_1) * e_1 + MultiVector.from_real(b_2) * e_2
    assert (
        sympy.simplify(sympy.sympify(u.abs_sin(v) * abs(u) * abs(v) - abs(u.wedge(v))))
        == 0
    )


def test_abs_sin_cosine_pythagorean() -> None:
    # cos²(θ) + sin²(θ) == 1 for vectors (Lagrange's identity,
    # <https://en.wikipedia.org/wiki/Lagrange%27s_identity>), numeric and symbolic.
    a: MultiVector = 3 * e_1 + 4 * e_2
    b: MultiVector = 1 * e_1 + 2 * e_2
    assert sympy.simplify(sympy.sympify(a.cosine(b) ** 2 + a.abs_sin(b) ** 2)) == 1

    u: MultiVector = MultiVector.from_real(a_1) * e_1 + MultiVector.from_real(a_2) * e_2
    v: MultiVector = MultiVector.from_real(b_1) * e_1 + MultiVector.from_real(b_2) * e_2
    assert sympy.simplify(sympy.sympify(u.cosine(v) ** 2 + u.abs_sin(v) ** 2)) == 1


def test_multivector_inverse() -> None:
    a: MultiVector = 3 * e_1 + 4 * e_2
    assert a.magnitude_squared() == 25
    assert a.magnitude_squared() * a.inverse() == a

    # a general 2D vector: |u|² * u⁻¹ == u, and u⁻¹ * u == 1
    u2: MultiVector = (
        MultiVector.from_real(a_1) * e_1 + MultiVector.from_real(a_2) * e_2
    )
    assert u2.magnitude_squared() * u2.inverse() == u2
    assert (u2.inverse() * u2).scalar_part() == 1

    # a general 3D vector:
    u3: MultiVector = (
        MultiVector.from_real(a_1) * e_1
        + MultiVector.from_real(a_2) * e_2
        + MultiVector.from_real(a_3) * e_3
    )
    assert u3.magnitude_squared() * u3.inverse() == u3
    assert (u3.inverse() * u3) == one

    # a bivector -- the plane spanned by two general 3D vectors -- is invertible too:
    v3: MultiVector = (
        MultiVector.from_real(b_1) * e_1
        + MultiVector.from_real(b_2) * e_2
        + MultiVector.from_real(b_3) * e_3
    )
    plane: MultiVector = u3 ^ v3
    assert (plane * plane.inverse()) == one
    assert (plane.inverse() * plane) == one


def test_inverse_supports_versor() -> None:
    # A versor (scalar + bivector, here 1 + e_12) is supported -- A Ã is a scalar,
    # so Ã / |A|² is a genuine inverse even though A is not grade-pure.
    versor: MultiVector = 1 * one + 1 * (e_1 ^ e_2)
    assert (versor * versor.inverse()) == one
    assert (versor.inverse() * versor) == one


def test_inverse_rejects_general_multivector() -> None:
    # A mixed-grade multivector that is neither a blade nor a versor -- here the
    # scalar+vector 1 + e_1, for which Ã * A = 2 + 2 * e_1 is NOT a scalar -- has no
    # inverse of the form Ã / |A|² * (1 + e_1 is in fact a zero divisor).  The general
    # multivector inverse is not implemented, so inverse() must reject it loudly
    # rather than return a wrong answer.
    mixed: MultiVector = 1 * one + 1 * e_1
    with pytest.raises(RuntimeError):
        mixed.inverse()


def test_normalize() -> None:
    # the normalized vector has magnitude 1 and points the same way: scaling it
    # back up by the original magnitude gives the original vector.
    u2: MultiVector = (
        MultiVector.from_real(a_1) * e_1 + MultiVector.from_real(a_2) * e_2
    )
    assert u2.normalize().magnitude() == 1
    assert u2.normalize() * u2.magnitude() == u2
    u3: MultiVector = (
        MultiVector.from_real(a_1) * e_1
        + MultiVector.from_real(a_2) * e_2
        + MultiVector.from_real(a_3) * e_3
    )
    assert u3.normalize().magnitude() == 1
    assert u3.normalize() * u3.magnitude() == u3


def test_rotate() -> None:
    # rotate across planes
    a: MultiVector = 3 * e_1 + 4 * e_2 + 5 * e_3
    # rotate across e_1 * e_2 plane
    assert (
        projection_rotation(from_vector=e_1, to_vector=e_2)(a)
        == -4 * e_1 + 3 * e_2 + 5 * e_3
    )
    assert (
        projection_rotation(from_vector=e_2, to_vector=e_1)(a)
        == 4 * e_1 - 3 * e_2 + 5 * e_3
    )
    # rotate across e_2 * e_3 plane
    b: MultiVector = 5 * e_1 + 3 * e_2 + 4 * e_3
    assert (
        projection_rotation(from_vector=e_2, to_vector=e_3)(b)
        == 5 * e_1 + -4 * e_2 + 3 * e_3
    )
    assert (
        projection_rotation(from_vector=e_3, to_vector=e_2)(b)
        == 5 * e_1 + 4 * e_2 - 3 * e_3
    )
    # rotate across e_3 * e_1 plane
    c: MultiVector = 4 * e_1 + 5 * e_2 + 3 * e_3
    assert (
        projection_rotation(from_vector=e_3, to_vector=e_1)(c)
        == 3 * e_1 + 5 * e_2 + -4 * e_3
    )
    assert (
        projection_rotation(from_vector=e_1, to_vector=e_3)(c)
        == -3 * e_1 + 5 * e_2 + 4 * e_3
    )


def test_numeric_equality_never_calls_simplify() -> None:
    """Two differing plain-number multivectors compare unequal without sympy.

    ``simplify`` cannot turn two unequal numbers into equal ones, so the symbolic
    branch has nothing to contribute in the all-numeric case -- it only cost time
    (48 us per comparison before ``base._coef_eq``; see its docstring).  Patching
    ``sympy.simplify`` to explode is the honest assertion: it proves the branch is
    not merely fast but never entered.
    """
    a: g2.Vector = g2.Vector(3.0, 4.0)
    b: g2.Vector = g2.Vector(1.5, -2.0)
    with unittest.mock.patch(
        "sympy.simplify",
        side_effect=AssertionError("simplify called on numerics"),
    ):
        assert a != b
        assert a == g2.Vector(3.0, 4.0)
        # Comparing across representations takes the blade-dict fallback,
        # which shares the same ``_coef_eq``.
        assert a != g2.G.from_blade_dict(b.to_blade_dict())
        assert a == g2.G.from_blade_dict(a.to_blade_dict())


def test_numeric_equality_compares_by_value_across_int_and_float() -> None:
    """``1`` and ``1.0`` are the same coefficient -- the fast path must not
    distinguish them by type."""
    assert g2.Vector(1, 0) == g2.Vector(1.0, 0)
    assert g2.Vector(0, 2) != g2.Vector(0, 2.5)


def test_symbolic_equality_still_simplifies() -> None:
    """Structurally-different but mathematically-equal symbolic coefficients still
    compare equal -- the numeric fast path must not short-circuit them away.

    This is the case the sympy branch exists for; the limits of what ``simplify``
    can prove are catalogued in ``tasks/reference/symbolic-equality.md``.
    """
    x: sympy.Symbol = sympy.Symbol("x")
    assert g2.Vector((x + 1) ** 2, 0) == g2.Vector(x**2 + 2 * x + 1, 0)
    assert g2.Vector(x, 0) != g2.Vector(x + 1, 0)
    # A symbolic coefficient paired with a numeric one still reaches sympy.
    assert g2.Vector(sympy.sympify(2), 0) == g2.Vector(2.0, 0)


def test_division_by_an_int_stays_exact() -> None:
    # Integer input stays exact: 1 * e_1 / 3 has the coefficient 1/3, not 0.333...
    v: g2.Vector = (1 * g2.e_1) / 3
    assert v.coefficient(g2.e_1) == sympy.Rational(1, 3)
    assert ((3.0 * g2.e_1) / 2).coefficient(g2.e_1) == 1.5


@pytest.mark.parametrize(
    "zero",
    [0, 0.0, sympy.Integer(0)],
    ids=["int", "float", "sympy"],
)
def test_division_by_zero_raises(zero: Real) -> None:
    with pytest.raises(ZeroDivisionError):
        (1 * g2.e_1) / zero


def test_to_blade_dict_is_immutable() -> None:
    # Gn hands out its stored frozendict: a write into it raises, so it can't
    # change the value it came from (or a shared constant like e_1).
    blades: Mapping[Blade, Real] = e_1.to_blade_dict()
    with pytest.raises(TypeError):
        # the write ty rejects (a Mapping is read-only) is the one under test
        blades[(2,)] = 5  # ty: ignore[invalid-assignment]
    assert e_1.to_blade_dict() == {(1,): 1}
