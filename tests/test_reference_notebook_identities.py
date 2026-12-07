# Copyright (c) 2025-2026 William Emerison Six
# SPDX-License-Identifier: LGPL-2.1-only
"""The identities the reference notebooks state without demonstrating.

Each reference page (``notebooks/reference-*.py``) gives equivalent forms of its
operation as a formula. A hand-written form can be wrong, so every one is asserted
here against the value gacalc computes: one test per page, each assertion under a
comment naming the heading it guards.
"""

from __future__ import annotations

import sympy

from gacalc import g2, g3
from gacalc.base import MultiVectorBase, Real
from gacalc.frame import reciprocal_frame

a: g2.Vector = g2.G.symbolic_vector(prefix="a")
b: g2.Vector = g2.G.symbolic_vector(prefix="b")
v: g2.Vector = g2.G.symbolic_vector(prefix="v")
p: g3.Vector = g3.G.symbolic_vector(prefix="p")
q: g3.Vector = g3.G.symbolic_vector(prefix="q")
w: g3.Vector = g3.G.symbolic_vector(prefix="w")
a_1: sympy.Symbol = sympy.Symbol("a_1", real=True)
a_2: sympy.Symbol = sympy.Symbol("a_2", real=True)
b_1: sympy.Symbol = sympy.Symbol("b_1", real=True)
b_2: sympy.Symbol = sympy.Symbol("b_2", real=True)
theta: sympy.Symbol = sympy.Symbol("theta", real=True)


def assert_same(left: MultiVectorBase | Real, right: MultiVectorBase | Real) -> None:
    """Assert that ``left - right`` simplifies to zero, coefficient by coefficient
    for multivectors."""
    if isinstance(left, MultiVectorBase) and isinstance(right, MultiVectorBase):
        coefficient: Real
        for coefficient in (left - right).simplified():
            assert sympy.simplify(sympy.sympify(coefficient)) == 0
    elif isinstance(left, MultiVectorBase) or isinstance(right, MultiVectorBase):
        raise TypeError("compare a multivector with a multivector")
    else:
        assert sympy.simplify(sympy.sympify(left) - sympy.sympify(right)) == 0


def test_cross_product() -> None:
    cross: g3.Vector = p.cross(q)
    # Two vectors: the cross product is the wedge times the inverse of I
    assert_same(cross, ((p ^ q) * g3.e_123.inverse()).simplified())
    # Two vectors: its length is the area of the parallelogram
    assert_same(cross.magnitude() ** 2, p.area(q) ** 2)
    # With a third vector: the scalar triple product is the signed volume
    assert_same(w.dot(cross).scalar_part(), p.signed_volume(q, w))


def test_dot_product() -> None:
    # The plane, two vectors: the plain-number part of the product
    assert_same((a * b).scalar_part(), a.dot(b).scalar_part())
    # The plane, two vectors: a times the projection of b onto a
    assert_same(
        (a * b.projected_onto(a)).simplified().scalar_part(),
        a.dot(b).scalar_part(),
    )
    # The plane, a vector and a bivector: a quarter turn times the number in B
    assert_same(
        v.dot(a ^ b).simplified(),
        g2.G.from_real(a.signed_area(b)) * v.rotate_90_degrees(),
    )
    # Space, two vectors: the plain-number part of the product
    assert_same((p * q).scalar_part(), p.dot(q).scalar_part())
    # Space, a vector and a bivector: (w . p) * q - (w . q) * p
    assert_same(
        w.dot(p ^ q).simplified(),
        g3.G.from_real(w.dot(p).scalar_part()) * q
        - g3.G.from_real(w.dot(q).scalar_part()) * p,
    )


def test_dual() -> None:
    # The plane, a vector: the dual is the vector times the inverse of I
    assert_same(a.dual(), a * g2.e_12.inverse())
    # Space, a bivector: the dual of p ^ q is the cross product
    assert_same((p ^ q).simplified().dual(), p.cross(q))


def test_exponential() -> None:
    # The plane: a vector times the rotor is the vector turned by theta
    # the page takes a positive angle, which lets the exponential simplify
    angle: sympy.Symbol = sympy.Symbol("theta", positive=True)
    turn: g2.Versor = (g2.G.from_real(angle) * g2.e_12).exp()
    assert_same((v * turn).simplified(), v.rotate(angle))


def test_geometric_product() -> None:
    # The plane, two vectors: the dot product plus the wedge
    assert_same(a * b, a.dot(b) + (a ^ b))
    # The plane, the size of the product: the squared parts sum to the squared lengths
    assert_same(
        sympy.sympify(a.dot(b).scalar_part()) ** 2 + (a ^ b).magnitude() ** 2,
        a.magnitude() ** 2 * b.magnitude() ** 2,
    )
    # Space, two vectors: the dot product plus the wedge
    assert_same(p * q, p.dot(q) + (p ^ q))
    # Space: the unit of volume commutes with a vector
    assert_same(g3.e_123 * p, p * g3.e_123)


def test_magnitude() -> None:
    # The plane, a bivector: a times the rejection of b from a is the wedge
    assert_same((a * b.rejected_away_from(a)).simplified(), a ^ b)
    # The plane, a versor: the magnitude of a * b is the product of the lengths
    assert_same((a * b).magnitude() ** 2, a.magnitude() ** 2 * b.magnitude() ** 2)
    # Space, a versor
    assert_same((p * q).magnitude() ** 2, p.magnitude() ** 2 * q.magnitude() ** 2)


def test_projection_rejection() -> None:
    # The plane, a vector onto a vector: one number times a
    assert_same(
        b.projected_onto(a).simplified(),
        g2.G.from_real((a_1 * b_1 + a_2 * b_2) / (a_1**2 + a_2**2)) * a,
    )
    # The plane, the rejection: one number times a turned a quarter turn
    assert_same(
        b.rejected_away_from(a).simplified(),
        g2.G.from_real((a_1 * b_2 - a_2 * b_1) / (a_1**2 + a_2**2))
        * a.rotate_90_degrees(),
    )
    # Space, a vector onto a plane: the vector minus its rejection
    plane: g3.Bivector = (p ^ q).simplified()
    assert_same(
        w.projected_onto(plane).simplified(),
        w - w.rejected_away_from(plane).simplified(),
    )


def test_reciprocal_frame() -> None:
    # The plane: the first reciprocal vector is b times the inverse of a ^ b
    assert_same(
        reciprocal_frame([a, b])[0].simplified(),
        (b * (a ^ b).inverse()).simplified(),
    )
    # Space: the first reciprocal vector is q x w over the signed volume
    assert_same(
        reciprocal_frame([p, q, w])[0].simplified(),
        (g3.G.from_real(1 / p.signed_volume(q, w)) * q.cross(w)).simplified(),
    )


def test_reflection() -> None:
    reflection: g2.Vector = a.reflected_across(b).simplified()
    # The plane: twice the projection minus the vector
    assert_same(
        reflection,
        g2.G.from_real(2 * (a_1 * b_1 + a_2 * b_2) / (b_1**2 + b_2**2)) * b - a,
    )
    # The plane: the product b * a * b^-1
    assert_same(reflection, (b * a * b.inverse()).simplified())
    # Space, in a line: twice the projection minus the vector
    assert_same(
        w.reflected_across(p).simplified(),
        (g3.G.from_real(2) * w.projected_onto(p) - w).simplified(),
    )
    # Space, in a plane: the projection onto the plane minus the rejection from it
    plane: g3.Bivector = (p ^ q).simplified()
    assert_same(
        w.reflected_across(plane).simplified(),
        (w.projected_onto(plane) - w.rejected_away_from(plane)).simplified(),
    )


def test_reverse() -> None:
    # The plane, a versor: the reverse of a * b is b * a
    assert_same((a * b).reverse(), b * a)
    # Space, a versor
    assert_same((p * q).reverse(), q * p)


def test_rotation() -> None:
    # The plane, a quarter turn: the vector times the unit of area
    assert_same(v.rotate_90_degrees(), v * g2.e_12)
    # The plane, any angle: the vector times cos + sin * e_12
    turn: g2.Versor = (
        g2.G.from_real(sympy.cos(theta)) + g2.G.from_real(sympy.sin(theta)) * g2.e_12
    )
    assert_same(v.rotate(theta), (v * turn).simplified())


def test_scalar_product_contractions() -> None:
    # The plane: a vector contracted into a bivector is their dot product
    assert_same((a < (a ^ b)).simplified(), a.dot(a ^ b).simplified())
    # Space
    plane: g3.Bivector = (p ^ q).simplified()
    assert_same((w < plane).simplified(), w.dot(plane).simplified())


def test_wedge_product() -> None:
    # The plane, two vectors: the grade-2 part of the product
    assert_same((a * b).r_vector_part(2), a ^ b)
    # The plane, two vectors: a times the rejection of b from a
    assert_same((a * b.rejected_away_from(a)).simplified(), a ^ b)
    # Space, two vectors: the grade-2 part of the product
    assert_same((p * q).r_vector_part(2), (p ^ q).simplified())
    # Space, three vectors: the signed volume times the unit of volume
    assert_same(
        (w ^ p ^ q).simplified(), g3.G.from_real(w.signed_volume(p, q)) * g3.e_123
    )
