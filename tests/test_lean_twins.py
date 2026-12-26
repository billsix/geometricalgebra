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

import sympy

from gacalc import g2, g3
from gacalc.vectorcalc import cross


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


# twin: GacalcProofs.G3.reflectVec_eq_sandwich
def test_reflection_across_a_vector_is_the_sandwich() -> None:
    d: g3.Vector = g3.G.symbolic_vector(prefix="d")
    v: g3.Vector = g3.G.symbolic_vector(prefix="v")
    assert v.reflected_across(d).simplified() == (d * v * d.inverse()).simplified()


# twin: GacalcProofs.G3.reflectVec_twice
def test_reflecting_twice_across_a_vector_gives_the_vector_back() -> None:
    d: g3.Vector = g3.G.symbolic_vector(prefix="d")
    v: g3.Vector = g3.G.symbolic_vector(prefix="v")
    assert v.reflected_across(d).reflected_across(d).simplified() == v


# twin: GacalcProofs.G3.normSq_reflectPlane
def test_the_mirror_in_a_plane_keeps_length() -> None:
    B: g3.Bivector = g3.G.symbolic_bivector(prefix="B")
    v: g3.Vector = g3.G.symbolic_vector(prefix="v")
    mirrored: g3.Vector = v.reflected_across(B)
    difference: sympy.Expr = sympy.sympify(
        mirrored.magnitude_squared()
    ) - sympy.sympify(v.magnitude_squared())
    assert sympy.simplify(difference) == 0
