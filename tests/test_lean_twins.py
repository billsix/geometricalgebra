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
"""Python twins of Lean theorems that no other test states.

Each test computes, with symbolic coordinates, the identity its ``twin:`` comment
names in ``proofs/GacalcProofs/``.
"""

import types
from collections.abc import Iterable

import pytest
import sympy

from gacalc import g1, g2, g3
from gacalc.base import MultiVectorBase
from gacalc.vectorcalc import cross

# An element of whichever algebra a test is run in.
type AlgebraElement = MultiVectorBase

# n, the dimension of 𝒢ₙ.
DIMENSION: dict[types.ModuleType, int] = {g1: 1, g2: 2, g3: 3}

every_algebra: pytest.MarkDecorator = pytest.mark.parametrize(
    "algebra",
    [g1, g2, g3],
    ids=["G1", "G2", "G3"],
)


def grades(algebra: types.ModuleType) -> range:
    """The grades 0 to n of 𝒢ₙ."""
    return range(DIMENSION[algebra] + 1)


def two_elements(algebra: types.ModuleType) -> tuple[AlgebraElement, AlgebraElement]:
    """Two general elements of the algebra, with symbolic coefficients."""
    return (
        algebra.G.symbolic_multivector(prefix="a"),
        algebra.G.symbolic_multivector(prefix="b"),
    )


def total(
    cls: type[AlgebraElement],
    terms: Iterable[AlgebraElement],
) -> AlgebraElement:
    """The sum of the terms, simplified."""
    return sum(terms, start=cls.zero()).simplified()


# twin: GacalcProofs.G2.e_1_mul_e_12
def test_e_1_times_the_plane_is_e_2() -> None:
    assert g2.e_1 * g2.e_12 == g2.e_2


# twin: GacalcProofs.G2.e_2_mul_e_12
def test_e_2_times_the_plane_is_minus_e_1() -> None:
    assert g2.e_2 * g2.e_12 == -g2.e_1


# twin: GacalcProofs.G2.mul_vec_inverse_self
def test_a_vector_times_its_inverse_is_one() -> None:
    a: g2.Vector = g2.G.symbolic_vector(prefix="a")
    assert (a * a.inverse()).simplified() == g2.G.from_real(1)


# twin: GacalcProofs.G2.rotor_eq_expBivector
def test_the_half_angle_rotor_of_the_plane_is_an_exponential() -> None:
    θ: sympy.Symbol = sympy.symbols("theta", positive=True)
    rotor: g2.Versor = g2.G.from_real(sympy.cos(θ / 2)) - g2.e_12 * sympy.sin(θ / 2)
    assert (g2.e_12 * (-θ / 2)).exp().simplified() == rotor


# twin: GacalcProofs.G3.planeRotor_eq_expBivector12
def test_the_half_angle_rotor_of_e_12_in_space_is_an_exponential() -> None:
    θ: sympy.Symbol = sympy.symbols("theta", positive=True)
    rotor: g3.Versor = g3.G.from_real(sympy.cos(θ / 2)) - g3.e_12 * sympy.sin(θ / 2)
    assert (g3.e_12 * (-θ / 2)).exp().simplified() == rotor


# twin: GacalcProofs.G3.planeRotor_eq_expBivectorGeneral
def test_the_half_angle_rotor_of_a_tilted_plane_is_an_exponential() -> None:
    θ: sympy.Symbol = sympy.symbols("theta", positive=True)
    # a unit bivector that is none of the coordinate planes: (2, 1, 2) / 3
    i: g3.Bivector = (2 * g3.e_12 + 1 * g3.e_13 + 2 * g3.e_23) / 3
    rotor: g3.Versor = g3.G.from_real(sympy.cos(θ / 2)) - i * sympy.sin(θ / 2)
    assert (i * (-θ / 2)).exp().simplified() == rotor.simplified()


# twin: GacalcProofs.G3.I_mul_comm
def test_the_pseudoscalar_of_space_commutes_with_every_element() -> None:
    A: g3.G = g3.G.symbolic_multivector(prefix="a")
    assert (g3.G.e_123 * A).simplified() == (A * g3.G.e_123).simplified()


# twin: GacalcProofs.G3.isVector_cross
def test_the_cross_product_of_two_vectors_is_a_vector() -> None:
    a: g3.Vector = g3.G.symbolic_vector(prefix="a")
    b: g3.Vector = g3.G.symbolic_vector(prefix="b")
    assert cross(a, b).is_vector()


# twin: GacalcProofs.G3.reflect_eq_sandwich
def test_reflection_across_a_vector_is_the_sandwich() -> None:
    d: g3.Vector = g3.G.symbolic_vector(prefix="d")
    v: g3.Vector = g3.G.symbolic_vector(prefix="v")
    assert v.reflected_across(d).simplified() == (d * v * d.inverse()).simplified()


# twin: GacalcProofs.G3.reflect_twice
def test_reflecting_twice_across_a_vector_gives_the_vector_back() -> None:
    d: g3.Vector = g3.G.symbolic_vector(prefix="d")
    v: g3.Vector = g3.G.symbolic_vector(prefix="v")
    assert v.reflected_across(d).reflected_across(d).simplified() == v


# twin: GacalcProofs.G3.magnitudeSquared_reflect_of_isBivector
def test_the_mirror_in_a_plane_keeps_length() -> None:
    B: g3.Bivector = g3.G.symbolic_bivector(prefix="B")
    v: g3.Vector = g3.G.symbolic_vector(prefix="v")
    mirrored: g3.Vector = v.reflected_across(B)
    difference: sympy.Expr = sympy.sympify(
        mirrored.magnitude_squared()
    ) - sympy.sympify(v.magnitude_squared())
    assert sympy.simplify(difference) == 0


# twin: GacalcProofs.G1.mul_table
# twin: GacalcProofs.G2.mul_table
# twin: GacalcProofs.G3.mul_table
@every_algebra
def test_the_product_is_the_sum_over_pairs_of_basis_blades(
    algebra: types.ModuleType,
) -> None:
    A: AlgebraElement
    B: AlgebraElement
    A, B = two_elements(algebra)
    cls: type[AlgebraElement] = type(A)
    terms: list[AlgebraElement] = [
        a * b * (cls.from_blade_dict({left: 1}) * cls.from_blade_dict({right: 1}))
        for left, a in A.to_blade_dict().items()
        for right, b in B.to_blade_dict().items()
    ]
    assert (A * B).simplified() == total(cls, terms)


# twin: GacalcProofs.G1.eq_sum_rVectorPart
# twin: GacalcProofs.G2.eq_sum_rVectorPart
# twin: GacalcProofs.G3.eq_sum_rVectorPart
@every_algebra
def test_an_element_is_the_sum_of_its_grade_parts(
    algebra: types.ModuleType,
) -> None:
    A: AlgebraElement = algebra.G.symbolic_multivector(prefix="a")
    assert total(type(A), [A.r_vector_part(r) for r in grades(algebra)]) == A


# twin: GacalcProofs.G1.mul_eq_sum_rVectorPart_mul
# twin: GacalcProofs.G2.mul_eq_sum_rVectorPart_mul
# twin: GacalcProofs.G3.mul_eq_sum_rVectorPart_mul
@every_algebra
def test_the_product_expands_by_grades(
    algebra: types.ModuleType,
) -> None:
    A: AlgebraElement
    B: AlgebraElement
    A, B = two_elements(algebra)
    terms: list[AlgebraElement] = [
        A.r_vector_part(r) * B.r_vector_part(s)
        for r in grades(algebra)
        for s in grades(algebra)
    ]
    assert (A * B).simplified() == total(type(A), terms)


# twin: GacalcProofs.G1.wedge_table
# twin: GacalcProofs.G2.wedge_table
# twin: GacalcProofs.G3.wedge_table
@every_algebra
def test_the_wedge_keeps_the_grade_r_plus_s(
    algebra: types.ModuleType,
) -> None:
    A: AlgebraElement
    B: AlgebraElement
    A, B = two_elements(algebra)
    terms: list[AlgebraElement] = [
        (A.r_vector_part(r) * B.r_vector_part(s)).r_vector_part(r + s)
        for r in grades(algebra)
        for s in grades(algebra)
    ]
    assert (A ^ B).simplified() == total(type(A), terms)


# twin: GacalcProofs.G1.inner_table
# twin: GacalcProofs.G2.inner_table
# twin: GacalcProofs.G3.inner_table
@every_algebra
def test_the_inner_product_keeps_the_grade_r_minus_s(
    algebra: types.ModuleType,
) -> None:
    A: AlgebraElement
    B: AlgebraElement
    A, B = two_elements(algebra)
    terms: list[AlgebraElement] = [
        (A.r_vector_part(r) * B.r_vector_part(s)).r_vector_part(abs(r - s))
        for r in grades(algebra)[1:]
        for s in grades(algebra)[1:]
    ]
    assert A.inner_product(B).simplified() == total(type(A), terms)


# twin: GacalcProofs.G1.reverse_table
# twin: GacalcProofs.G2.reverse_table
# twin: GacalcProofs.G3.reverse_table
@every_algebra
def test_the_reverse_is_the_signed_sum_of_grade_parts(
    algebra: types.ModuleType,
) -> None:
    A: AlgebraElement = algebra.G.symbolic_multivector(prefix="a")
    terms: list[AlgebraElement] = [
        (-1) ** (r * (r - 1) // 2) * A.r_vector_part(r) for r in grades(algebra)
    ]
    assert A.reverse().simplified() == total(type(A), terms)


# twin: GacalcProofs.G1.inner_vec
# twin: GacalcProofs.G2.inner_vec
# twin: GacalcProofs.G3.inner_vec
@every_algebra
def test_the_dot_of_two_vectors_is_their_scalar_product(
    algebra: types.ModuleType,
) -> None:
    a: AlgebraElement = algebra.G.symbolic_vector(prefix="a")
    b: AlgebraElement = algebra.G.symbolic_vector(prefix="b")
    assert (
        a.dot(b).simplified() == algebra.G.from_real(a.scalar_product(b)).simplified()
    )


# twin: GacalcProofs.G3.inner_eq_rVectorPart_one
def test_the_dot_of_a_vector_and_a_plane_is_the_vector_part() -> None:
    a: g3.Vector = g3.G.symbolic_vector(prefix="a")
    B: g3.Bivector = g3.G.symbolic_bivector(prefix="B")
    assert a.inner_product(B).simplified() == (a * B).r_vector_part(1).simplified()


# twin: GacalcProofs.Gn.project_vec
def test_the_projection_on_a_vector_is_a_multiple_of_it() -> None:
    a: g3.Vector = g3.G.symbolic_vector(prefix="a")
    b: g3.Vector = g3.G.symbolic_vector(prefix="b")
    k: sympy.Expr = sympy.sympify(b.dot(a).scalar_part()) / a.magnitude_squared()
    assert g3.Vector.project(onto=a)(b).simplified() == (a * k).simplified()


# twin: GacalcProofs.Gn.project_add_reject
def test_a_vector_is_its_projection_plus_its_rejection() -> None:
    a: g3.Vector = g3.G.symbolic_vector(prefix="a")
    b: g3.Vector = g3.G.symbolic_vector(prefix="b")
    parallel: MultiVectorBase = g3.Vector.project(onto=a)(b)
    perpendicular: MultiVectorBase = g3.Vector.reject(away_from=a)(b)
    assert (parallel + perpendicular).simplified() == b


# twin: GacalcProofs.Gn.reflect_vec
def test_the_reflection_is_twice_the_projection_minus_the_vector() -> None:
    a: g3.Vector = g3.G.symbolic_vector(prefix="a")
    b: g3.Vector = g3.G.symbolic_vector(prefix="b")
    twice: MultiVectorBase = 2 * g3.Vector.project(onto=a)(b)
    assert b.reflected_across(a).simplified() == (twice - b).simplified()


# twin: GacalcProofs.Gn.Dim3.dual_outer_coords
def test_the_dual_of_a_wedge_is_the_cross_product() -> None:
    a: g3.Vector = g3.G.symbolic_vector(prefix="a")
    b: g3.Vector = g3.G.symbolic_vector(prefix="b")
    assert (a ^ b).dual(3).simplified() == cross(a, b).simplified()
