# Copyright (c) 2025-2026 William Emerison Six
# SPDX-License-Identifier: LGPL-2.1-only
"""Projection and rejection, from products of orthogonal vectors.

Two orthogonal vectors anticommute, so two adjacent ones in a product may be exchanged
for a minus sign. That is why a vector of the space of ``B = b_1*b_2*…`` comes back from
``(a·B)*B⁻¹`` unchanged, and one perpendicular to it comes back from ``(a∧B)*B⁻¹``. The
proofs are ``proofs/GacalcProofs/OrthogonalProducts.lean`` and
``GnOrthogonalProducts.lean``; each test computes the identity its ``twin:`` comment
names.
"""

from __future__ import annotations

import sympy

from gacalc import g2, g3
from gacalc.gn import Gn, e_1, e_2, e_3, e_4

c_1: sympy.Symbol = sympy.Symbol("c_1", real=True)
c_2: sympy.Symbol = sympy.Symbol("c_2", real=True)
k: sympy.Symbol = sympy.Symbol("k", real=True)
p_1: sympy.Symbol = sympy.Symbol("p_1", positive=True)
p_2: sympy.Symbol = sympy.Symbol("p_2", positive=True)


# twin: GacalcProofs.G2.swap_adjacent
def test_swapping_two_orthogonal_vectors_in_a_product_changes_the_sign_2d() -> None:
    """``x*(u*v)*y = -(x*(v*u)*y)`` for ``u`` orthogonal to ``v``."""
    x: g2.Vector = g2.G.symbolic_vector(prefix="x")
    y: g2.Vector = g2.G.symbolic_vector(prefix="y")
    u: g2.Vector = p_1 * g2.e_1 + p_2 * g2.e_2
    v: g2.Vector = k * (-p_2 * g2.e_1 + p_1 * g2.e_2)
    assert x * (u * v) * y == -(x * (v * u) * y)


# twin: GacalcProofs.G3.swap_adjacent
def test_swapping_two_orthogonal_vectors_in_a_product_changes_the_sign_3d() -> None:
    """``x*(u*v)*y = -(x*(v*u)*y)`` for ``u`` orthogonal to ``v``."""
    x: g3.Vector = g3.G.symbolic_vector(prefix="x")
    y: g3.Vector = g3.G.symbolic_vector(prefix="y")
    u: g3.Vector = p_1 * g3.e_1 + p_2 * g3.e_2
    v: g3.Vector = k * (-p_2 * g3.e_1 + p_1 * g3.e_2) + c_1 * g3.e_3
    assert x * (u * v) * y == -(x * (v * u) * y)


# twin: GacalcProofs.Gn.swap_adjacent
def test_swapping_two_orthogonal_vectors_in_a_product_changes_the_sign() -> None:
    """The same in four dimensions, in the general algebra."""
    x: Gn = e_1 + 2 * e_2 - e_4
    y: Gn = 3 * e_2 + e_3
    u: Gn = e_1 + 2 * e_2 + 2 * e_3
    v: Gn = 2 * e_1 - e_2 + 5 * e_4
    assert u.dot(v) == Gn.zero()
    assert x * (u * v) * y == -(x * (v * u) * y)


# twin: GacalcProofs.G2.project_line_add
# twin: GacalcProofs.G2.reject_line_add
def test_the_two_parts_on_a_line_2d() -> None:
    """``c*b + r`` projects on ``b`` to ``c*b`` and is rejected to ``r``."""
    b: g2.Vector = p_1 * g2.e_1 + p_2 * g2.e_2
    r: g2.Vector = k * (-p_2 * g2.e_1 + p_1 * g2.e_2)
    assert g2.Vector.project(onto=b)(c_1 * b + r).simplified() == c_1 * b
    assert g2.Vector.reject(away_from=b)(c_1 * b + r).simplified() == r


# twin: GacalcProofs.G3.project_line_add
# twin: GacalcProofs.G3.reject_line_add
def test_the_two_parts_on_a_line_3d() -> None:
    """``c*b + r`` projects on ``b`` to ``c*b`` and is rejected to ``r``."""
    b: g3.Vector = p_1 * g3.e_1 + p_2 * g3.e_2
    r: g3.Vector = k * (-p_2 * g3.e_1 + p_1 * g3.e_2) + c_2 * g3.e_3
    assert g3.Vector.project(onto=b)(c_1 * b + r).simplified() == c_1 * b
    assert g3.Vector.reject(away_from=b)(c_1 * b + r).simplified() == r


# twin: GacalcProofs.G2.project_bivector_eq_self
# twin: GacalcProofs.G2.reject_bivector_eq_zero
def test_every_vector_of_the_plane_is_its_own_projection_on_the_plane() -> None:
    """In 𝒢₂ the projection on the plane returns the vector, and the rejection is 0."""
    a: g2.Vector = g2.G.symbolic_vector(prefix="a")
    plane: g2.Bivector = p_1 * (g2.e_1 ^ g2.e_2)
    assert g2.Vector.project(onto=plane)(a).simplified() == a
    assert g2.Vector.reject(away_from=plane)(a).simplified() == 0 * a


# twin: GacalcProofs.G3.project_plane_add
# twin: GacalcProofs.G3.reject_plane_add
def test_the_two_parts_on_a_plane_of_two_orthogonal_vectors() -> None:
    """``c_1*b_1 + c_2*b_2 + r`` splits into the part in the plane and ``r``."""
    b_1: g3.Vector = p_1 * g3.e_1 + p_2 * g3.e_2
    b_2: g3.Vector = -p_2 * g3.e_1 + p_1 * g3.e_2
    r: g3.Vector = k * g3.e_3
    inside: g3.Vector = c_1 * b_1 + c_2 * b_2
    plane: g3.Bivector = b_1 ^ b_2
    # the vectors are orthogonal, so their product is their wedge
    assert b_1 * b_2 == plane
    assert g3.Vector.project(onto=plane)(inside + r).simplified() == inside
    assert g3.Vector.reject(away_from=plane)(inside + r).simplified() == r


# twin: GacalcProofs.G3.project_reject_wedge_plane
def test_the_two_parts_on_a_plane_of_any_two_vectors() -> None:
    """The plane may be the wedge of two vectors that are not orthogonal."""
    a: g3.Vector = p_1 * g3.e_1
    b: g3.Vector = c_1 * g3.e_1 + p_2 * g3.e_2
    r: g3.Vector = k * g3.e_3
    inside: g3.Vector = 2 * a + c_2 * b
    plane: g3.Bivector = a ^ b
    assert g3.Vector.project(onto=plane)(inside + r).simplified() == inside
    assert g3.Vector.reject(away_from=plane)(inside + r).simplified() == r


# twin: GacalcProofs.Gn.project_prod_add
# twin: GacalcProofs.Gn.reject_prod_add
def test_the_two_parts_on_a_product_of_orthogonal_vectors() -> None:
    """Three orthogonal vectors of four dimensions: the same two parts."""
    b_1: Gn = e_1 + e_2
    b_2: Gn = e_1 - e_2 + e_3
    b_3: Gn = e_1 - e_2 - 2 * e_3
    r: Gn = 7 * e_4
    inside: Gn = 2 * b_1 - 3 * b_2 + 5 * b_3
    product: Gn = b_1 * b_2 * b_3
    assert Gn.project(onto=product)(inside + r) == inside
    # The formula itself: Gn.reject takes away a vector or a bivector, and this is a
    # trivector.
    assert ((inside + r) ^ product) * product.inverse() == r
