# Copyright (c) 2025-2026 William Emerison Six
# SPDX-License-Identifier: LGPL-2.1-only
"""The identities the reference notebooks state without demonstrating.

Each reference page (``notebooks/reference-*.py``) gives equivalent forms of its
operation as a formula. A hand-written form can be wrong, so every one is asserted
here against the value gacalc computes, each assertion under a comment naming the
heading it guards. That includes the forms a page writes with a cosine and a sine: the
notebook's code builds its rotations with the factories, and the hand-built rotor is
here.
"""

from __future__ import annotations

import pathlib
import re

import sympy

from gacalc import g2, g3
from gacalc.base import MultiVectorBase, Real
from gacalc.frame import reciprocal_frame
from gacalc.functions import InvertibleFunction
from gacalc.naturalbasis import rotation_from_to
from gacalc.transforms import (
    inverse,
    plane_rotation,
    scale_non_uniform,
    translate,
    uniform_scale,
    versor_rotation,
)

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
    # twin: GacalcProofs.G2.dot_wedge_eq_signedArea_smul_rot90
    assert_same(
        v.dot(a ^ b).simplified(),
        g2.G.from_real(a.signed_area(b)) * v.rotate_90_degrees(),
    )
    # Space, two vectors: the plain-number part of the product
    assert_same((p * q).scalar_part(), p.dot(q).scalar_part())
    # Space, a vector and a bivector: (w . p) * q - (w . q) * p
    # twin: GacalcProofs.G3.dot_wedge_eq_sub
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
    # The plane: a basis vector times the unit of area is that vector a quarter
    # turn on, so e_1 turns to e_2 and e_2 turns to -e_1
    assert_same(g2.e_1 * g2.e_12, 1 * g2.e_2)
    assert_same(g2.e_2 * g2.e_12, -1 * g2.e_1)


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
    # twin: GacalcProofs.G2.reject_eq_signedArea_div_smul_rot90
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
    # twin: GacalcProofs.G3.recip1_eq_smul_cross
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
    # twin: GacalcProofs.G2.rot90_eq_mul_e12
    assert_same(v.rotate_90_degrees(), v * g2.e_12)
    # The plane, any angle: the vector times cos + sin * e_12
    turn: g2.Versor = (
        g2.G.from_real(sympy.cos(theta)) + g2.G.from_real(sympy.sin(theta)) * g2.e_12
    )
    assert_same(v.rotate(theta), (v * turn).simplified())


def test_scalar_product_contractions() -> None:
    # The plane: a vector contracted into a bivector is their dot product
    # twin: GacalcProofs.G2.leftContraction_vec_bivector
    assert_same((a < (a ^ b)).simplified(), a.dot(a ^ b).simplified())
    # Space
    # twin: GacalcProofs.G3.leftContraction_vec_bivector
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
    # twin: GacalcProofs.G3.wedge_wedge_eq_signedVolume_smul
    assert_same(
        (w ^ p ^ q).simplified(), g3.G.from_real(w.signed_volume(p, q)) * g3.e_123
    )


def assert_zero(value: MultiVectorBase) -> None:
    """Assert that every coefficient of ``value`` simplifies to zero."""
    coefficient: Real
    for coefficient in value.simplified():
        assert sympy.simplify(sympy.sympify(coefficient)) == 0


def test_angle_area_volume() -> None:
    lengths: sympy.Expr = sympy.sympify(a.magnitude()) * sympy.sympify(b.magnitude())
    # Every dimension: the cosine is the dot product over the two lengths
    assert_same(sympy.sympify(a.cosine(b)) * lengths, a.dot(b).scalar_part())
    # Every dimension: |sin| is the size of the wedge over the two lengths
    assert_same(
        sympy.sympify(a.abs_sin(b)) ** 2 * lengths**2,
        (a ^ b).magnitude() ** 2,
    )
    # Every dimension: the area is the size of the wedge
    assert_same(a.area(b) ** 2, (a ^ b).magnitude() ** 2)
    # The plane: the signed sine, squared with the cosine, adds to 1
    assert_same(
        sympy.sympify(a.cosine(b)) ** 2 + sympy.sympify(a.sine(b)) ** 2,
        1,
    )
    # The plane: the signed area is the number in the wedge
    assert_same(a.signed_area(b), a_1 * b_2 - a_2 * b_1)
    # The plane: the unit bivector squares to -1
    unit: g2.Bivector = (a ^ b).i()
    assert_same((unit * unit).scalar_part(), -1)
    # Space: the cosine and |sin|, squared, add to 1
    assert_same(
        sympy.sympify(p.cosine(q)) ** 2 + sympy.sympify(p.abs_sin(q)) ** 2,
        1,
    )
    # Space: the volume is the absolute value of the determinant
    determinant: sympy.Expr = sympy.Matrix(
        [list(vector.simplified()) for vector in (p, q, w)],
    ).det()
    assert_same(p.signed_volume(q, w), determinant)
    assert_same(p.volume(q, w) ** 2, determinant**2)
    # Space: the volume is the size of the wedge of the three
    assert_same(p.volume(q, w) ** 2, (p ^ q ^ w).simplified().magnitude() ** 2)


def test_even_odd_parts() -> None:
    plane: g2.G = g2.G.symbolic_multivector()
    space: g3.G = g3.G.symbolic_multivector()
    # The plane: the even part is grades 0 and 2, the odd part is grade 1
    assert_same(plane.even_part(), plane.r_vector_part(0) + plane.r_vector_part(2))
    assert_same(plane.odd_part(), plane.r_vector_part(1))
    # Space: the even part is grades 0 and 2, the odd part is grades 1 and 3
    assert_same(space.even_part(), space.r_vector_part(0) + space.r_vector_part(2))
    assert_same(space.odd_part(), space.r_vector_part(1) + space.r_vector_part(3))
    # The plane: the product of two vectors is even
    assert_zero((a * b).odd_part())
    # Space: the product of three vectors is odd
    assert_zero((p * q * w).even_part())


def test_grade_projection() -> None:
    plane: g2.G = g2.G.symbolic_multivector()
    space: g3.G = g3.G.symbolic_multivector()
    # Every multivector is the sum of its parts, one of each grade
    assert_same(
        plane,
        plane.r_vector_part(0) + plane.r_vector_part(1) + plane.r_vector_part(2),
    )
    assert_same(
        space,
        space.r_vector_part(0)
        + space.r_vector_part(1)
        + space.r_vector_part(2)
        + space.r_vector_part(3),
    )
    # The plane, a product of two vectors: grade 0 is the dot product
    assert_same((a * b).r_vector_part(0), a.dot(b))
    # The plane, a product of two vectors: no grade-1 part
    assert_zero((a * b).r_vector_part(1))
    # Space, a product of three vectors: grade 3 is the wedge of the three
    assert_same((p * q * w).r_vector_part(3), (p ^ q ^ w).simplified())


def test_inverse() -> None:
    # The plane, a vector: the vector over its squared length
    assert_same(a.inverse(), g2.G.from_real(1 / a.magnitude() ** 2) * a)
    assert_same((a * a.inverse()).scalar_part(), 1)
    # The plane, a bivector: the negative over its squared size
    area: g2.Bivector = a ^ b
    assert_same(
        area.inverse().simplified(),
        g2.G.from_real(-1 / area.magnitude() ** 2) * area,
    )
    # The plane, a versor: the reverse over the squared size
    versor: g2.Versor = a * b
    assert_same(
        versor.inverse().simplified(),
        g2.G.from_real(1 / versor.magnitude() ** 2) * versor.reverse(),
    )
    assert_same(versor * versor.inverse(), g2.G.from_real(1) + 0 * g2.e_12)
    # Space, a vector
    assert_same(p.inverse(), g3.G.from_real(1 / p.magnitude() ** 2) * p)
    # Space, a bivector: each number changes sign and is divided by |B|^2
    plane: g3.Bivector = (p ^ q).simplified()
    assert_same(
        plane.inverse().simplified(),
        g3.G.from_real(-1 / plane.magnitude() ** 2) * plane,
    )
    # Space, a trivector: the unit of volume's inverse is its negative
    assert_same(g3.e_123.inverse(), -g3.e_123)
    # Space, a versor: the reverse over the squared size
    rotor: g3.Versor = p * q
    assert_same(
        rotor.inverse().simplified(),
        g3.G.from_real(1 / rotor.magnitude() ** 2) * rotor.reverse(),
    )


def test_scaling_translation() -> None:
    m: sympy.Symbol = sympy.Symbol("m", positive=True)
    m_1: sympy.Symbol = sympy.Symbol("m_1", real=True)
    m_2: sympy.Symbol = sympy.Symbol("m_2", real=True)
    m_3: sympy.Symbol = sympy.Symbol("m_3", real=True)
    # The plane: a uniform scale multiplies every coordinate by m
    assert_same(uniform_scale(m=m)(v), g2.G.from_real(m) * v)
    # The plane: each coordinate multiplied by its own number
    v_1: Real
    v_2: Real
    v_1, v_2 = v
    assert_same(
        scale_non_uniform(m_1, m_2)(v),
        g2.G.from_real(m_1 * v_1) * g2.e_1 + g2.G.from_real(m_2 * v_2) * g2.e_2,
    )
    # The plane: translation adds the vector
    assert_same(translate(b=b)(v), v + b)
    # The plane: scale, then translate, is m * x + b
    scale_then_shift: InvertibleFunction[g2.Vector] = translate(b=b) @ uniform_scale(
        m=m
    )
    assert_same(scale_then_shift(v), g2.G.from_real(m) * v + b)
    # The plane: its inverse is (x - b) / m
    assert_same(inverse(scale_then_shift)(v), g2.G.from_real(1 / m) * (v - b))
    # Space: the same calls, with a third coordinate
    assert_same(uniform_scale(m=m)(w), g3.G.from_real(m) * w)
    w_1: Real
    w_2: Real
    w_3: Real
    w_1, w_2, w_3 = w
    assert_same(
        scale_non_uniform(m_1, m_2, m_3)(w),
        g3.G.from_real(m_1 * w_1) * g3.e_1
        + g3.G.from_real(m_2 * w_2) * g3.e_2
        + g3.G.from_real(m_3 * w_3) * g3.e_3,
    )
    assert_same(translate(b=p)(w), w + p)


def test_order_matters() -> None:
    # The plane: B . v is the negative of v . B
    area: g2.Bivector = a ^ b
    assert_same(area.dot(v).simplified(), -v.dot(area).simplified())
    # The plane: b ^ a is the negative of a ^ b
    assert_same(b ^ a, -(a ^ b))
    # Space: q x p is the negative of p x q
    assert_same(q.cross(p), -p.cross(q))
    # The plane: the right contraction B > a is the negative of a < B
    assert_same((area > a).simplified(), -(a < area).simplified())


def test_reverse_of_each_kind() -> None:
    # A vector is its own reverse
    assert_same(a.reverse(), a)
    assert_same(p.reverse(), p)
    # A bivector's reverse is its negative
    assert_same((a ^ b).reverse(), -(a ^ b))
    plane: g3.Bivector = (p ^ q).simplified()
    assert_same(plane.reverse(), -plane)
    # The unit of volume's reverse is its negative
    assert_same(g3.e_123.reverse(), -g3.e_123)
    # Any multivector of space: grades 0 and 1 keep their sign, 2 and 3 change it
    space: g3.G = g3.G.symbolic_multivector()
    assert_same(
        space.reverse(),
        space.r_vector_part(0)
        + space.r_vector_part(1)
        - space.r_vector_part(2)
        - space.r_vector_part(3),
    )


def test_magnitude_of_each_kind() -> None:
    # The plane, a vector: the square root of the sum of the squares
    assert_same(a.magnitude() ** 2, a_1**2 + a_2**2)
    # The plane, a vector: its square is the vector times itself
    assert_same((a * a).scalar_part(), a.magnitude() ** 2)
    # The plane, a bivector: the area of the parallelogram
    assert_same((a ^ b).magnitude() ** 2, a.area(b) ** 2)
    # Space, a bivector: each number that is squared is the area of the shadow
    # on a coordinate plane, the wedge of the two vectors' shadows there
    p_1: Real
    p_2: Real
    p_3: Real
    p_1, p_2, p_3 = p
    q_1: Real
    q_2: Real
    q_3: Real
    q_1, q_2, q_3 = q
    shadow_areas: list[sympy.Expr] = [
        p_1 * q_2 - p_2 * q_1,
        p_1 * q_3 - p_3 * q_1,
        p_2 * q_3 - p_3 * q_2,
    ]
    assert_same(
        (p ^ q).magnitude() ** 2,
        sum((area**2 for area in shadow_areas), start=sympy.Integer(0)),
    )
    # The plane: base times height
    assert_same(
        (a ^ b).magnitude() ** 2,
        a.magnitude() ** 2 * b.rejected_away_from(a).simplified().magnitude() ** 2,
    )
    # Space, a trivector: the volume of the box
    assert_same((p ^ q ^ w).simplified().magnitude() ** 2, p.volume(q, w) ** 2)


def test_rotation_by_versor_and_rotor() -> None:
    # The plane, from a to b: the versor b * a + |a| * |b|
    versor: MultiVectorBase = g2.Vector.versor_from_vectors(from_vector=a, to_vector=b)
    lengths: sympy.Expr = sympy.sympify(a.magnitude()) * sympy.sympify(b.magnitude())
    assert_same(versor, b * a + g2.G.from_real(lengths))
    carried: g2.Vector = rotation_from_to(from_vector=a, to_vector=b)(v).simplified()
    # The plane, from a to b: R * x * R^-1 has the coordinates of the function
    assert_same((versor * v * versor.inverse()).simplified().r_vector_part(1), carried)
    # The plane, from a to b: (a . b) * x + (a ^ b) * (x turned a quarter), over lengths
    assert_same(
        carried,
        g2.G.from_real((a_1 * b_1 + a_2 * b_2) / lengths) * v
        + g2.G.from_real((a_1 * b_2 - a_2 * b_1) / lengths) * v.rotate_90_degrees(),
    )
    # Space, in the plane of e_1 and e_2: the rotor cos(theta/2) - sin(theta/2) * e_12
    rotor: g3.Versor = (
        g3.G.from_real(sympy.cos(theta / 2))
        - g3.G.from_real(sympy.sin(theta / 2)) * g3.e_12
    )
    turned: MultiVectorBase = plane_rotation(g3.e_1, g3.e_2)(theta)(w).simplified()
    assert_same((rotor * w * rotor.reverse()).simplified().r_vector_part(1), turned)
    # Space: the first two coordinates turn as the plane's rotation, the third stays
    w_1: Real
    w_2: Real
    w_3: Real
    w_1, w_2, w_3 = w
    assert_same(
        turned,
        g3.G.from_real(w_1 * sympy.cos(theta) - w_2 * sympy.sin(theta)) * g3.e_1
        + g3.G.from_real(w_1 * sympy.sin(theta) + w_2 * sympy.cos(theta)) * g3.e_2
        + g3.G.from_real(w_3) * g3.e_3,
    )
    # Space, from p to q: the versor q * p + |p| * |q|
    space_lengths: sympy.Expr = sympy.sympify(p.magnitude()) * sympy.sympify(
        q.magnitude(),
    )
    assert_same(
        g3.Vector.versor_from_vectors(from_vector=p, to_vector=q),
        q * p + g3.G.from_real(space_lengths),
    )
    # Space, from p to q: p is carried to the direction of q
    assert_zero(versor_rotation(from_vector=p, to_vector=q)(p) ^ q)


def test_dual_of_each_kind() -> None:
    # The unit of area's inverse is its negative; the unit of volume's too
    assert_same(g2.e_12.inverse(), -g2.e_12)
    assert_same(g3.e_123.inverse(), -g3.e_123)
    # The plane, a vector: turned a quarter turn clockwise
    a_dual: g2.Vector = a.dual()
    assert_same(a_dual, g2.G.from_real(a_2) * g2.e_1 - g2.G.from_real(a_1) * g2.e_2)
    # The plane, a bivector: the signed area
    assert_same((a ^ b).dual().scalar_part(), a.signed_area(b))
    # Space, a vector: the vector times the inverse of I
    assert_same(p.dual(), (p * g3.e_123.inverse()).simplified())
    # Space, a trivector: the signed volume
    assert_same((p ^ q ^ w).simplified().dual().scalar_part(), p.signed_volume(q, w))


def test_exponential_forms() -> None:
    angle: sympy.Symbol = sympy.Symbol("theta", positive=True)
    # The plane: e^(theta * e_12) = cos(theta) + sin(theta) * e_12
    assert_same(
        (g2.G.from_real(angle) * g2.e_12).exp(),
        g2.G.from_real(sympy.cos(angle)) + g2.G.from_real(sympy.sin(angle)) * g2.e_12,
    )
    # Space: e^(-e_12 * theta / 2) = cos(theta/2) - sin(theta/2) * e_12
    rotor: MultiVectorBase = (g3.G.from_real(-angle / 2) * g3.e_12).exp()
    assert_same(
        rotor,
        g3.G.from_real(sympy.cos(angle / 2))
        - g3.G.from_real(sympy.sin(angle / 2)) * g3.e_12,
    )
    # A rotor has magnitude 1
    assert_same(rotor.magnitude() ** 2, 1)


def test_reciprocal_frame_dot_products() -> None:
    first: MultiVectorBase
    second: MultiVectorBase
    first, second = (vector.simplified() for vector in reciprocal_frame([a, b]))
    # The plane: the second reciprocal vector is -a times the inverse of a ^ b
    assert_same(second, (-a * (a ^ b).inverse()).simplified())
    # The plane: dot product 1 with its own frame vector, 0 with the other
    assert_same(first.dot(a).scalar_part(), 1)
    assert_same(first.dot(b).scalar_part(), 0)
    assert_same(second.dot(b).scalar_part(), 1)
    assert_same(second.dot(a).scalar_part(), 0)
    # Space: each reciprocal vector is a cross product over the signed volume
    volume: Real = p.signed_volume(q, w)
    space_frame: list[MultiVectorBase] = [
        vector.simplified() for vector in reciprocal_frame([p, q, w])
    ]
    assert_same(space_frame[0], g3.G.from_real(1 / volume) * q.cross(w))
    assert_same(space_frame[1], g3.G.from_real(1 / volume) * w.cross(p))
    assert_same(space_frame[2], g3.G.from_real(1 / volume) * p.cross(q))
    # Space: the first is (q ^ w) times the inverse of the trivector
    assert_same(
        space_frame[0],
        ((q ^ w) * (p ^ q ^ w).simplified().inverse()).simplified(),
    )
    # Space: dot product 1 with p and 0 with q
    assert_same(space_frame[0].dot(p).scalar_part(), 1)
    assert_same(space_frame[0].dot(q).scalar_part(), 0)


def test_scalar_product_and_contractions() -> None:
    area: g2.Bivector = a ^ b
    # The scalar product of two vectors is the number in their dot product
    assert_same(a.scalar_product(b), a.dot(b).scalar_part())
    assert_same(p.scalar_product(q), p.dot(q).scalar_part())
    # A bivector with itself: the negative of the area squared
    assert_same(area.scalar_product(area), -(a.area(b) ** 2))
    # A vector into a vector: the dot product
    assert_same((a < b).simplified(), a.dot(b))
    # A bivector into a vector: zero
    assert_zero(area < a)
    plane: g3.Bivector = (p ^ q).simplified()
    assert_zero(plane < w)


def test_projection_and_rejection_formulas() -> None:
    projection: g2.Vector = v.projected_onto(a).simplified()
    rejection: g2.Vector = v.rejected_away_from(a).simplified()
    # The two parts add back to the vector
    assert_same(projection + rejection, v)
    # The plane: (x . a) * a^-1 and (x ^ a) * a^-1
    assert_same(projection, (v.dot(a) * a.inverse()).simplified())
    assert_same(rejection, ((v ^ a) * a.inverse()).simplified())
    # Space, onto a vector: the same formulas
    assert_same(w.projected_onto(p).simplified(), (w.dot(p) * p.inverse()).simplified())
    assert_same(
        w.rejected_away_from(p).simplified(),
        ((w ^ p) * p.inverse()).simplified(),
    )
    # Space, onto a vector: the number (x . p) / |p|^2 times p
    assert_same(
        w.projected_onto(p).simplified(),
        g3.G.from_real(w.dot(p).scalar_part() / p.magnitude() ** 2) * p,
    )
    # Space, a coordinate plane: the projection keeps two coordinates, the rejection one
    w_1: Real
    w_2: Real
    w_3: Real
    w_1, w_2, w_3 = w
    assert_same(
        w.projected_onto(g3.e_12).simplified(),
        g3.G.from_real(w_1) * g3.e_1 + g3.G.from_real(w_2) * g3.e_2,
    )
    assert_same(
        w.rejected_away_from(g3.e_12).simplified(), g3.G.from_real(w_3) * g3.e_3
    )
    # Space, a plane: (x . B) * B^-1 and (x ^ B) * B^-1
    plane: g3.Bivector = (p ^ q).simplified()
    assert_same(
        w.projected_onto(plane).simplified(),
        (w.dot(plane) * plane.inverse()).simplified(),
    )
    assert_same(
        w.rejected_away_from(plane).simplified(),
        ((w ^ plane) * plane.inverse()).simplified(),
    )


def test_reflection_in_a_plane() -> None:
    w_1: Real
    w_2: Real
    w_3: Real
    w_1, w_2, w_3 = w
    # Space, the plane e_12: the third coordinate changes sign
    assert_same(
        w.reflected_across(g3.e_12).simplified(),
        g3.G.from_real(w_1) * g3.e_1
        + g3.G.from_real(w_2) * g3.e_2
        - g3.G.from_real(w_3) * g3.e_3,
    )
    # Space, a plane: -B * x * B^-1
    plane: g3.Bivector = (p ^ q).simplified()
    assert_same(
        w.reflected_across(plane).simplified(),
        (-plane * w * plane.inverse()).simplified().r_vector_part(1),
    )
    # Space, in a line: the product p * x * p^-1
    assert_same(
        w.reflected_across(p).simplified(),
        (p * w * p.inverse()).simplified().r_vector_part(1),
    )


def test_reference_notebooks_state_and_do_not_demonstrate() -> None:
    """No reference notebook shows a chain, a product table, or a sum or difference
    printed so that the reader sees it come to zero."""
    notebooks: pathlib.Path = pathlib.Path(__file__).resolve().parents[1] / "notebooks"
    # A call of show_equal or show_mult, or the sentence that introduces a canceling
    # cell: "Their sum:" or "The difference between ... and ...:".
    demonstration: re.Pattern[str] = re.compile(
        r"show_equal\(|show_mult\(|Their sum:|The difference between",
    )
    pages: list[pathlib.Path] = sorted(notebooks.glob("reference-*.py"))
    assert len(pages) >= 18  # noqa: PLR2004 -- the count on 2026-12-26; guards an empty glob
    offenders: list[str] = [
        f"{page.name}:{number}"
        for page in pages
        for number, line in enumerate(page.read_text().splitlines(), start=1)
        if demonstration.search(line)
    ]
    assert offenders == []
