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

"""The right triangle behind the cosine, the sine and the area, for every vector.

Drop the perpendicular from the tip of ``b`` to the line of ``a``: the projection and
the rejection are the legs, and ``b`` is the hypotenuse. Each test is the symbolic
Python twin of a theorem in ``proofs/GacalcProofs/`` (``RightTriangle.lean``,
``Projection3D.lean``, ``GeometryObjects2D.lean`` and ``Reflect.lean``). Lengths are
compared by their squares, since both sides are positive square roots.
"""

import pytest
import sympy

import gacalc.g2 as g2
import gacalc.g3 as g3
from gacalc.base import MultiVectorBase, Real

PLANE: tuple[g2.Vector, g2.Vector] = (
    g2.G.symbolic_vector(prefix="a"),
    g2.G.symbolic_vector(prefix="b"),
)
SPACE: tuple[g3.Vector, g3.Vector] = (
    g3.G.symbolic_vector(prefix="a"),
    g3.G.symbolic_vector(prefix="b"),
)
in_plane_and_space: pytest.MarkDecorator = pytest.mark.parametrize(
    ("a", "b"),
    [pytest.param(*PLANE, id="plane"), pytest.param(*SPACE, id="space")],
)


def squared_length(v: MultiVectorBase) -> Real:
    """``|v|²``, the scalar part of ``v`` times its reverse."""
    return (v * v.reverse()).scalar_part()


def is_zero(value: Real) -> bool:
    """Whether a symbolic number is zero for every value of its symbols."""
    return sympy.simplify(sympy.sympify(value)) == 0


# twin: GacalcProofs.G2.proj_eq_magnitude_mul_cos
# twin: GacalcProofs.G3.proj_eq_magnitude_mul_cos
@in_plane_and_space
def test_projection_reaches_length_times_cosine(
    a: MultiVectorBase, b: MultiVectorBase
) -> None:
    """``proj_a(b) = (|b| * cos(θ)) * a / |a|``."""
    reach: Real = b.magnitude() * a.cosine(b) / a.magnitude()
    assert all(
        is_zero(left - reach * right)
        for left, right in zip(b.projected_onto(a), a, strict=True)
    )


# twin: GacalcProofs.G2.area_eq_base_mul_height
# twin: GacalcProofs.G3.area_eq_base_mul_height
@in_plane_and_space
def test_area_is_base_times_height(a: MultiVectorBase, b: MultiVectorBase) -> None:
    """``|a ∧ b|² = |a|² * |rej_a(b)|²``."""
    height: MultiVectorBase = b.rejected_away_from(a)
    assert is_zero(
        squared_length(a.wedge(b)) - squared_length(a) * squared_length(height)
    )


# twin: GacalcProofs.G2.sin_between_eq_reject_div
# twin: GacalcProofs.G3.sin_between_eq_reject_div
@in_plane_and_space
def test_sine_is_opposite_over_hypotenuse(
    a: MultiVectorBase, b: MultiVectorBase
) -> None:
    """``sin(θ)² = |rej_a(b)|² / |b|²``."""
    opposite: MultiVectorBase = b.rejected_away_from(a)
    assert is_zero(a.abs_sin(b) ** 2 - squared_length(opposite) / squared_length(b))


# twin: GacalcProofs.G3.normSq_eq_proj_add_reject
def test_pythagoras_in_space() -> None:
    """``|b|² = |proj_a(b)|² + |rej_a(b)|²`` (the plane's is in the book's notebook)."""
    a: g3.Vector
    b: g3.Vector
    a, b = SPACE
    along: MultiVectorBase = b.projected_onto(a)
    across: MultiVectorBase = b.rejected_away_from(a)
    assert is_zero(squared_length(b) - squared_length(along) - squared_length(across))


# twin: GacalcProofs.G3.volume_eq_base_mul_height
def test_volume_is_base_area_times_height() -> None:
    """``|a ∧ b ∧ c|² = |a ∧ b|² * |rej_{a ∧ b}(c)|²``."""
    a: g3.Vector
    b: g3.Vector
    a, b = SPACE
    c: g3.Vector = g3.G.symbolic_vector(prefix="c")
    base: g3.Bivector = a ^ b
    height: MultiVectorBase = c.rejected_away_from(base)
    assert is_zero(
        squared_length(base ^ c) - squared_length(base) * squared_length(height)
    )


# twin: GacalcProofs.G2.cos_between_bisector
# twin: GacalcProofs.G3.cos_between_bisector
@in_plane_and_space
def test_bisector_makes_equal_angles(a: MultiVectorBase, b: MultiVectorBase) -> None:
    """With ``h = |b| * a + |a| * b``: ``(a · h) / |a| = (b · h) / |b|``, which is the
    equality of the two cosines, each times ``|h|``."""
    h: MultiVectorBase = a.halfway_to(b)
    assert is_zero(
        a.dot(h).scalar_part() * b.magnitude() - b.dot(h).scalar_part() * a.magnitude()
    )


# The unit halfway vector (Blinn-Phong's H) is checked with numbers: its symbolic
# form nests one square root inside another, which sympy does not simplify to zero.
LIGHT_AND_EYE: pytest.MarkDecorator = pytest.mark.parametrize(
    ("a", "b"),
    [
        pytest.param(3 * g2.e_1 + 4 * g2.e_2, 5 * g2.e_1 - 12 * g2.e_2, id="plane"),
        pytest.param(
            1 * g3.e_1 + 2 * g3.e_2 + 2 * g3.e_3,
            4 * g3.e_1 - 3 * g3.e_3,
            id="space",
        ),
    ],
)


# twin: GacalcProofs.G2.magnitude_halfwayVectorNormalized
# twin: GacalcProofs.G3.magnitude_halfwayVectorNormalized
@LIGHT_AND_EYE
def test_unit_halfway_vector_has_length_one(
    a: MultiVectorBase, b: MultiVectorBase
) -> None:
    """``|H| = 1``."""
    assert is_zero(squared_length(a.halfway_to_normalized(b)) - 1)


# twin: GacalcProofs.G2.cos_between_halfwayVectorNormalized
# twin: GacalcProofs.G3.cos_between_halfwayVectorNormalized
@LIGHT_AND_EYE
def test_unit_halfway_vector_makes_equal_angles(
    a: MultiVectorBase, b: MultiVectorBase
) -> None:
    """``cos`` of the angle from ``a`` to ``H`` equals that from ``b`` to ``H``."""
    H: MultiVectorBase = a.halfway_to_normalized(b)
    assert is_zero(a.cosine(H) - b.cosine(H))


# twin: GacalcProofs.G2.halfwayVectorNormalized_eq_normalizeVec_add
# twin: GacalcProofs.G3.halfwayVectorNormalized_eq_normalizeVec_add
@LIGHT_AND_EYE
def test_unit_halfway_vector_is_the_normalized_sum_of_unit_vectors(
    a: MultiVectorBase, b: MultiVectorBase
) -> None:
    """``H = normalize(â + b̂)``, the form a shader writes."""
    shader_form: MultiVectorBase = (a.normalize() + b.normalize()).normalize()
    assert all(
        is_zero(left - right)
        for left, right in zip(a.halfway_to_normalized(b), shader_form, strict=True)
    )


def test_halfway_class_and_instance_forms_agree() -> None:
    """``Vector.halfway_vector(a, b)`` is ``a.halfway_to(b)``, and likewise at
    length 1."""
    a: g3.Vector = 1 * g3.e_1 + 2 * g3.e_2 + 2 * g3.e_3
    b: g3.Vector = 4 * g3.e_1 - 3 * g3.e_3
    assert g3.Vector.halfway_vector(a, b) == a.halfway_to(b)
    assert g3.Vector.halfway_vector(a, b) == 5 * a + 3 * b
    assert g3.Vector.halfway_vector_normalized(a, b) == a.halfway_to_normalized(b)


def test_unit_halfway_vector_needs_a_direction() -> None:
    """Opposite vectors, and a zero vector, have no halfway direction."""
    with pytest.raises(ValueError, match="no direction is halfway"):
        g3.Vector.halfway_vector_normalized(1 * g3.e_1, -2 * g3.e_1)
    with pytest.raises(ValueError, match="no direction is halfway"):
        g3.Vector.halfway_vector_normalized(g3.Vector.zero(), 1 * g3.e_2)
    with pytest.raises(ValueError):
        g3.Vector.halfway_vector(g3.e_1 * g3.e_2, 1 * g3.e_1)


# twin: GacalcProofs.G2.equidistant_iff_perp_bisector
def test_equally_far_means_on_the_perpendicular_bisector() -> None:
    """``|p - a|² - |p - b|² = 2 * ((p - m) · (b - a))`` with ``m`` the midpoint, so one
    side is zero exactly when the other is."""
    a: g2.Vector
    b: g2.Vector
    a, b = PLANE
    p: g2.Vector = g2.G.symbolic_vector(prefix="p")
    midpoint: g2.Vector = (a + b) / 2
    assert is_zero(
        squared_length(p - a)
        - squared_length(p - b)
        - 2 * (p - midpoint).dot(b - a).scalar_part()
    )


# twin: GacalcProofs.G3.biv_sandwich_eq_normal_sandwich
def test_plane_and_normal_give_the_same_sandwich() -> None:
    """``B * x * B⁻¹ = n * x * n⁻¹`` for a plane ``B`` with normal ``n = B * I⁻¹``."""
    p: g3.Vector
    q: g3.Vector
    p, q = SPACE
    x: g3.Vector = g3.G.symbolic_vector(prefix="x")
    B: g3.Bivector = p ^ q
    n: MultiVectorBase = B.dual(3)
    difference: MultiVectorBase = B * x * B.inverse() - n * x * n.inverse()
    assert all(is_zero(coefficient) for coefficient in difference)
