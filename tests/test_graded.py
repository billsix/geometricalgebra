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

"""Graded subtype suite.

The graded types (Vector_n, Bivector_n, g3.Trivector, Versor_n, Scalar_n) dispatch a
product by the operand types and return the *grade-correct* type, decided
symbolically at generation time (so it never depends on runtime float values).
Each case asserts both the **return type** and that the **value** equals the same
operation done through the general reference ``Gn``.

Values are built the geometric-algebra way -- linear combinations of a vector
basis, wedges for blades, ``scalar + bivector`` for versors -- which exercises the
narrowing ``+``/``*``/``^`` and stays clear of the ``numbers.Real`` field
annotation (scaling goes through ``__rmul__``, which casts internally).
"""

import typing
from collections.abc import Callable
from types import ModuleType

import pytest
import sympy

import gacalc.g1 as g1
import gacalc.g2 as g2
import gacalc.g3 as g3
import gacalc.gn as gn
from gacalc.base import MultiVectorBase
from gacalc.gn import Gn
from gacalc.transforms import projection_rotation


def widen(x: MultiVectorBase) -> Gn:
    return Gn.from_blade_dict(x.to_blade_dict())


# typed op, and the matching reference op on Gn
OPS: dict[
    str,
    tuple[
        Callable[[MultiVectorBase, MultiVectorBase], MultiVectorBase],
        Callable[[MultiVectorBase, MultiVectorBase], MultiVectorBase],
    ],
] = {
    "*": (lambda a, b: a * b, lambda a, b: a * b),
    "^": (lambda a, b: a ^ b, lambda a, b: a.outer_product(b)),
    ".": (lambda a, b: a.inner_product(b), lambda a, b: a.inner_product(b)),
}

# (lhs, op, rhs, expected return type) -- this table *is* the grade product table.
PRODUCT_TABLE: list[
    tuple[MultiVectorBase, str, MultiVectorBase, type[MultiVectorBase]]
] = [
    # 1D
    (3 * g1.Vector.e_1, "*", 2 * g1.Vector.e_1, g1.Scalar),
    # 2D -- vectors, bivector (5 * the unit bivector), versor (scalar + bivector)
    (
        3 * g2.Vector.e_1 + 4 * g2.Vector.e_2,
        "*",
        1 * g2.Vector.e_1 + 2 * g2.Vector.e_2,
        g2.Versor,
    ),
    (
        3 * g2.Vector.e_1 + 4 * g2.Vector.e_2,
        "^",
        1 * g2.Vector.e_1 + 2 * g2.Vector.e_2,
        g2.Bivector,
    ),
    (
        3 * g2.Vector.e_1 + 4 * g2.Vector.e_2,
        ".",
        1 * g2.Vector.e_1 + 2 * g2.Vector.e_2,
        g2.Scalar,
    ),
    (3 * g2.Vector.e_1 + 4 * g2.Vector.e_2, "*", 5 * g2.Bivector.e_12, g2.Vector),
    (5 * g2.Bivector.e_12, "*", 3 * g2.Vector.e_1 + 4 * g2.Vector.e_2, g2.Vector),
    (2 * g2.Bivector.e_12, "*", 3 * g2.Bivector.e_12, g2.Scalar),
    (2 + 3 * g2.Bivector.e_12, "*", 1 + 1 * g2.Bivector.e_12, g2.Versor),
    (2 + 3 * g2.Bivector.e_12, "*", 3 * g2.Vector.e_1 + 4 * g2.Vector.e_2, g2.Vector),
    (3 * g2.Vector.e_1 + 4 * g2.Vector.e_2, "*", 2 + 3 * g2.Bivector.e_12, g2.Vector),
    (2 * g2.Bivector.e_12, "*", 1 + 1 * g2.Bivector.e_12, g2.Versor),
    # 3D
    (
        1 * g3.Vector.e_1 + 2 * g3.Vector.e_2 + 3 * g3.Vector.e_3,
        "*",
        4 * g3.Vector.e_1 + 5 * g3.Vector.e_2 + 6 * g3.Vector.e_3,
        g3.Versor,
    ),
    (
        1 * g3.Vector.e_1 + 2 * g3.Vector.e_2 + 3 * g3.Vector.e_3,
        "^",
        4 * g3.Vector.e_1 + 5 * g3.Vector.e_2 + 6 * g3.Vector.e_3,
        g3.Bivector,
    ),
    (
        1 * g3.Vector.e_1 + 2 * g3.Vector.e_2 + 3 * g3.Vector.e_3,
        ".",
        4 * g3.Vector.e_1 + 5 * g3.Vector.e_2 + 6 * g3.Vector.e_3,
        g3.Scalar,
    ),
    (
        1 * g3.Bivector.e_12 + 2 * g3.Bivector.e_13 + 3 * g3.Bivector.e_23,
        "*",
        4 * g3.Bivector.e_12 + 5 * g3.Bivector.e_13 + 6 * g3.Bivector.e_23,
        g3.Versor,
    ),
    (
        1 * g3.Vector.e_1 + 2 * g3.Vector.e_2 + 3 * g3.Vector.e_3,
        "*",
        2 * g3.Trivector.e_123,
        g3.Bivector,
    ),
    (2 * g3.Trivector.e_123, "*", 3 * g3.Trivector.e_123, g3.Scalar),
    (
        1 + 1 * g3.Bivector.e_12 + 1 * g3.Bivector.e_13 + 1 * g3.Bivector.e_23,
        "*",
        2 + 1 * g3.Bivector.e_12,
        g3.Versor,
    ),
    (
        1 * g3.Vector.e_1 + 2 * g3.Vector.e_2 + 3 * g3.Vector.e_3,
        "*",
        4 * g3.Bivector.e_12 + 5 * g3.Bivector.e_13 + 6 * g3.Bivector.e_23,
        g3.Odd,
    ),  # Vector * Bivector spans the odd part {1,3} -> Odd (was G3 before it existed)
]


def test_product_table() -> None:
    a: MultiVectorBase
    opname: str
    b: MultiVectorBase
    expected: type[MultiVectorBase]
    for a, opname, b, expected in PRODUCT_TABLE:
        typed_op: typing.Callable
        gn_op: typing.Callable
        typed_op, gn_op = OPS[opname]
        result: MultiVectorBase = typed_op(a, b)
        label: str = f"{type(a).__name__} {opname} {type(b).__name__}"
        assert type(result) is expected, (
            f"{label}: expected {expected.__name__}, got {type(result).__name__}"
        )
        assert result == gn_op(widen(a), widen(b)), f"value mismatch for {label}"


def test_basis_blade_class_constants() -> None:
    # each class exposes its basis blades as class constants of its own type,
    # equal to basis_vector(n) for the vector blades
    assert type(g2.Vector.e_1) is g2.Vector and g2.Vector.e_1 == g2.Vector.basis_vector(
        1
    )
    assert type(g2.Vector.e_2) is g2.Vector and g2.Vector.e_2 == g2.Vector.basis_vector(
        2
    )
    assert type(g2.Bivector.e_12) is g2.Bivector and g2.Bivector.e_12 == (
        g2.Vector.e_1 ^ g2.Vector.e_2
    )
    assert type(g2.G.e_12) is g2.G and g2.G.e_12 == widen(g2.Vector.e_1 ^ g2.Vector.e_2)
    assert type(g3.Vector.e_3) is g3.Vector and g3.Vector.e_3 == g3.Vector.basis_vector(
        3
    )
    assert type(g3.G.e_123) is g3.G
    assert type(g3.Trivector.e_123) is g3.Trivector and g3.Trivector.e_123 == (
        (g3.Vector.e_1 ^ g3.Vector.e_2) ^ g3.Vector.e_3
    )


def test_basis_constant_instance_fallthrough() -> None:
    # the stored field is coeff_e_1, so e_1 is NOT shadowed per-instance: both
    # the class and any instance see the same basis-vector constant, while
    # coeff_e_1 carries the component value
    v: g2.Vector = 5 * g2.Vector.e_1 + 2 * g2.Vector.e_2
    assert v.e_1 is g2.Vector.e_1 and v.e_2 is g2.Vector.e_2
    assert v.coeff_e_1 == 5 and v.coeff_e_2 == 2


def test_linear_combination_construction() -> None:
    # the basis builds each graded type by linear combination / wedge
    assert type(3 * g2.Vector.e_1 + 4 * g2.Vector.e_2) is g2.Vector
    assert (3 * g2.Vector.e_1 + 4 * g2.Vector.e_2) == 3 * gn.e_1 + 4 * gn.e_2
    assert type(g2.Vector.e_1 ^ g2.Vector.e_2) is g2.Bivector
    assert type(2 + 3 * g2.Bivector.e_12) is g2.Versor and (
        2 + 3 * g2.Bivector.e_12
    ) == 2 * gn.one + 3 * (gn.e_1 ^ gn.e_2)
    assert (
        type(2 + 1 * g3.Bivector.e_12) is g3.Versor
    )  # scalar + bivector narrows to the versor type
    assert type((g3.Vector.e_1 ^ g3.Vector.e_2) ^ g3.Vector.e_3) is g3.Trivector
    # reflected ops work too
    assert (5 - 1 * g2.Bivector.e_12) == 5 * gn.one - (gn.e_1 ^ gn.e_2) and type(
        5 - 1 * g2.Bivector.e_12
    ) is g2.Versor


def test_type_is_operation_driven_not_value_driven() -> None:
    # orthogonal vectors: the scalar (dot) part is exactly 0, but the type stays
    # g2.Versor -- we never narrow by inspecting a (possibly float-fuzzy) value.
    R: MultiVectorBase = g2.Vector.e_1 * g2.Vector.e_2
    assert type(R) is g2.Versor and R == gn.e_1 ^ gn.e_2
    # a pure blade is got by *asking* for it (wedge), never by luck of the values
    assert type(g2.Vector.e_1 ^ g2.Vector.e_2) is g2.Bivector


def test_dual_narrows() -> None:
    # left inferred (not annotated MultiVectorBase): the concrete union keeps
    # ``val.dual()`` (dimension-defaulting) and ``val.DIMENSION`` resolvable.
    cases = [
        (
            3 * g2.Vector.e_1 + 4 * g2.Vector.e_2,
            g2.Vector,
        ),  # 2D: vectors are the self-dual grade
        (5 * g2.Bivector.e_12, g2.Scalar),  # 2D: grade 2 -> grade 0
        (
            1 * g3.Vector.e_1 + 2 * g3.Vector.e_2 + 3 * g3.Vector.e_3,
            g3.Bivector,
        ),  # 3D: vector -> bivector
        (
            (1 * g3.Vector.e_1 + 2 * g3.Vector.e_2)
            ^ (3 * g3.Vector.e_1 + 1 * g3.Vector.e_3),
            g3.Vector,
        ),  # 3D: bivector -> vector
    ]
    for val, expected in cases:
        d = val.dual()
        got: str
        want: str
        got, want = type(d).__name__, expected.__name__
        assert type(d) is expected, f"dual({type(val).__name__}) -> {got}, want {want}"
        assert d == widen(val).dual(val.DIMENSION)


def test_grade_projection_narrows() -> None:
    R: MultiVectorBase = (
        1 + 1 * g3.Bivector.e_12 + 2 * g3.Bivector.e_13 + 3 * g3.Bivector.e_23
    )  # a g3.Versor
    assert type(R.r_vector_part(0)) is g3.Scalar
    assert type(R.r_vector_part(2)) is g3.Bivector
    assert type(R.even_part()) is g3.Versor
    assert R.r_vector_part(2) == widen(R).r_vector_part(2)
    # a grade absent from the type projects to the zero scalar
    assert type((1 * g3.Vector.e_1 + 1 * g3.Vector.e_2).r_vector_part(0)) is g3.Scalar
    assert type((1 * g3.Vector.e_1 + 1 * g3.Vector.e_2).even_part()) is g3.Scalar


def test_plane_of_rotation() -> None:
    # the versor that turns e1 -> e2 rotates in the e1-e2 plane
    R2: MultiVectorBase = g2.Vector.versor_from_vectors(
        from_vector=g2.Vector.e_1,
        to_vector=g2.Vector.e_2,
    )
    assert type(R2) is g2.Versor
    assert R2.plane_of_rotation() == -(gn.e_1 ^ gn.e_2)  # the (oriented) unit plane
    R3: MultiVectorBase = g3.Vector.versor_from_vectors(
        from_vector=g3.Vector.e_1,
        to_vector=g3.Vector.e_2,
    )
    assert type(R3) is g3.Versor
    plane: MultiVectorBase = R3.plane_of_rotation()
    assert type(plane) is g3.Bivector and plane == -(gn.e_1 ^ gn.e_2)


def test_exp_narrows_bivector_to_rotor() -> None:
    # the exponential map onto the rotors: exp of a bivector IS a rotor, and
    # the generated narrowing override types it that way.  It comes out unit
    # (cos^2 + sin^2 = 1) without normalizing.
    R2: g2.Versor = g2.Bivector.e_12.exp()
    assert type(R2) is g2.Versor
    assert sympy.simplify(sympy.sympify(R2.magnitude_squared())) == 1
    R3: g3.Versor = (g3.Vector.e_1 ^ g3.Vector.e_2).exp()
    assert type(R3) is g3.Versor
    assert sympy.simplify(sympy.sympify(R3.magnitude_squared())) == 1


def test_scalar_type() -> None:
    s5: g2.Scalar = g2.G.from_real(5)
    v: g2.Vector = 3 * g2.Vector.e_1 + 4 * g2.Vector.e_2
    assert type(s5 * v) is g2.Vector and s5 * v == 15 * gn.e_1 + 20 * gn.e_2
    assert type(3 * v) is g2.Vector and 3 * v == 9 * gn.e_1 + 12 * gn.e_2
    assert type(v * 2) is g2.Vector
    assert (
        type(g2.Bivector.e_12 * g2.Bivector.e_12) is g2.Scalar
    )  # a pure-scalar product result lands in g2.Scalar


def test_widen_fallback() -> None:
    # a sum with no covering graded type widens to the dimension's full type
    s: MultiVectorBase = (3 * g2.Vector.e_1 + 4 * g2.Vector.e_2) + 7 * g2.Bivector.e_12
    assert type(s) is g2.G and s == 3 * gn.e_1 + 4 * gn.e_2 + 7 * (gn.e_1 ^ gn.e_2)
    assert (
        type((3 * g2.Vector.e_1 + 4 * g2.Vector.e_2) * g2.G.from_blade_dict({(1,): 1}))
        is g2.G
    )


def test_cross_type_equality() -> None:
    assert (3 * g2.Vector.e_1 + 4 * g2.Vector.e_2) == 3 * gn.e_1 + 4 * gn.e_2
    assert (3 * g2.Vector.e_1 + 4 * g2.Vector.e_2) == g2.G.from_blade_dict(
        {(1,): 3, (2,): 4}
    )
    assert g3.Bivector.e_12 == gn.e_1 ^ gn.e_2


def test_same_type_eq_fast_path_stays_simplify_aware() -> None:
    # __eq__ takes a field-wise fast path when `type(self) is type(other)`.  It must
    # remain simplify-aware (NOT a structural `==`): the lazy classes store
    # coefficients unreduced, so two same-type values holding mathematically-equal
    # but differently-written symbolic coefficients must still compare EQUAL.
    # (x + 1)**2 vs x**2 + 2*x + 1 is the canonical trap this guards.
    x: sympy.Symbol = sympy.symbols("x")

    # a fielded type (Vector) -- exercises the class_header_stmts eq_method path
    a: g2.Vector = g2.G.from_real((x + 1) ** 2) * g2.Vector.e_1 + 1 * g2.Vector.e_2
    b: g2.Vector = (
        g2.G.from_real(x**2 + 2 * x + 1)
    ) * g2.Vector.e_1 + 1 * g2.Vector.e_2
    assert type(a) is type(b)  # same concrete type -> the fast path fires
    assert a.coeff_e_1 != b.coeff_e_1  # stored unsimplified, structurally different
    assert a == b  # ...yet mathematically equal: the fast path must simplify per field
    # and it must still distinguish genuinely different values (coefficient off by 1)
    assert a != (x**2 + 2 * x + 2) * g2.Vector.e_1 + 1 * g2.Vector.e_2

    # the single-field Scalar type is emitted by a *different* generator path
    # (generate_scalar) -- cover it too
    s1: g2.Scalar = g2.Scalar.from_blade_dict({(): (x + 1) ** 2})
    s2: g2.Scalar = g2.Scalar.from_blade_dict({(): x**2 + 2 * x + 1})
    assert type(s1) is type(s2) and s1.coeff_scalar != s2.coeff_scalar
    assert s1 == s2


def test_versors_are_complex_numbers_2d() -> None:
    # the even subalgebra of g2.G is the complex numbers: e_12^2 == -1
    assert g2.Bivector.e_12 * g2.Bivector.e_12 == -gn.one


def test_versors_are_quaternions_3d() -> None:
    # each unit bivector squares to -1 (the even subalgebra of g3.G is the quaternions).
    # bivector*bivector is *typed* g3.Versor (generally scalar+bivector) -- here the
    # value is a pure scalar, but the type follows the operation, not the value.
    plane: g3.Bivector
    for plane in (1 * g3.Bivector.e_12, 1 * g3.Bivector.e_13, 1 * g3.Bivector.e_23):
        sq: MultiVectorBase = plane * plane
        assert type(sq) is g3.Versor and sq == -gn.one


def test_symbolic_product_matches_gn() -> None:
    a1: sympy.Symbol
    a2: sympy.Symbol
    b1: sympy.Symbol
    b2: sympy.Symbol
    a1, a2, b1, b2 = sympy.symbols("a1 a2 b1 b2")
    got: MultiVectorBase = (
        g2.G.from_real(a1) * g2.Vector.e_1 + g2.G.from_real(a2) * g2.Vector.e_2
    ) * (g2.G.from_real(b1) * g2.Vector.e_1 + g2.G.from_real(b2) * g2.Vector.e_2)
    want: Gn = (gn.Gn.from_real(a1 * b1 + a2 * b2)) * gn.one + (a1 * b2 - a2 * b1) * (
        gn.e_1 ^ gn.e_2
    )
    assert got == want and type(got) is g2.Versor


# --- the versor sandwich equals projection_rotation(from, to) ------------------
# R = versor_from_vectors(from, to) = |from| * |to| + to*from ; for any vector v,
#   R * v * R.inverse()  ==  projection_rotation(from, to)(v)
# (R.inverse() = R.reverse()/|R|^2 divides out the versor's scaling, leaving a
# pure rotation.)


def test_versor_sandwich_equals_rotate_symbolic_2d() -> None:
    # general symbolic vectors -- a real symbolic proof, not just sample points
    a1: sympy.Symbol
    a2: sympy.Symbol
    b1: sympy.Symbol
    b2: sympy.Symbol
    w1: sympy.Symbol
    w2: sympy.Symbol
    a1, a2, b1, b2, w1, w2 = sympy.symbols(
        "a1 a2 b1 b2 w1 w2",
        real=True,
        positive=True,
    )
    frm: Gn = gn.Gn.from_real(a1) * gn.e_1 + gn.Gn.from_real(a2) * gn.e_2
    to: Gn = gn.Gn.from_real(b1) * gn.e_1 + gn.Gn.from_real(b2) * gn.e_2
    w: Gn = gn.Gn.from_real(w1) * gn.e_1 + gn.Gn.from_real(w2) * gn.e_2
    R: MultiVectorBase = Gn.versor_from_vectors(from_vector=frm, to_vector=to)
    assert (R * w * R.inverse()).symbolically_equal(
        projection_rotation(from_vector=frm, to_vector=to)(w)
    )


def test_versor_sandwich_equals_rotate_3d() -> None:
    # 3D, concrete vectors (full symbolic 3D simplify is slow for the suite);
    # magnitudes are sqrt(...), so compare via simplify_equal
    frm: Gn = 1 * gn.e_1 + 2 * gn.e_2 + 3 * gn.e_3
    to: Gn = 4 * gn.e_1 + 5 * gn.e_2 + 6 * gn.e_3
    w: Gn = 7 * gn.e_1 + 1 * gn.e_2 + 2 * gn.e_3  # in-plane and perpendicular parts
    R: MultiVectorBase = Gn.versor_from_vectors(from_vector=frm, to_vector=to)
    assert (R * w * R.inverse()).symbolically_equal(
        projection_rotation(from_vector=frm, to_vector=to)(w)
    )


def test_versor_rotate_across_representations() -> None:
    # the same identity holds (by value) for Gn, g2.G and g3.G; the versor built from
    # vectors of a specialized type is a Versor of that algebra
    w2: g2.Vector = 2 * g2.Vector.e_1 + 1 * g2.Vector.e_2
    R2: MultiVectorBase = g2.Vector.versor_from_vectors(
        from_vector=g2.Vector.e_1,
        to_vector=g2.Vector.e_2,
    )
    assert type(R2) is g2.Versor
    assert R2 * w2 * R2.inverse() == projection_rotation(
        from_vector=g2.Vector.e_1,
        to_vector=g2.Vector.e_2,
    )(w2)

    w3: g3.Vector = 1 * g3.Vector.e_1 + 3 * g3.Vector.e_3
    R3: MultiVectorBase = g3.Vector.versor_from_vectors(
        from_vector=g3.Vector.e_1,
        to_vector=g3.Vector.e_2,
    )
    assert type(R3) is g3.Versor
    assert R3 * w3 * R3.inverse() == projection_rotation(
        from_vector=g3.Vector.e_1,
        to_vector=g3.Vector.e_2,
    )(w3)


def test_unnormalized_versor_scales_then_normalizes() -> None:
    # the bare sandwich R * v * R~ scales by R.magnitude_squared(); inverse divides
    # it out
    frm: g2.Vector
    to: g2.Vector
    w: g2.Vector
    frm, to, w = (
        1 * g2.Vector.e_1,
        1 * g2.Vector.e_2,
        1 * g2.Vector.e_1,
    )  # 90 deg, e1 -> e2
    R: MultiVectorBase = g2.Vector.versor_from_vectors(from_vector=frm, to_vector=to)
    assert R * R.reverse() == 2 * gn.one  # |R|^2
    assert R * w * R.reverse() == 2 * gn.e_2  # scaled rotation
    assert R * w * R.inverse() == gn.e_2  # pure rotation


def test_project_vector_onto_bivector_trivector_subtypes() -> None:
    # g2.Vector onto the 2D bivector -> itself (the bivector spans the whole plane)
    v2: g2.Vector = 3 * g2.Vector.e_1 + 4 * g2.Vector.e_2
    proj2: MultiVectorBase = g2.Vector.project(onto=g2.Bivector.e_12)(v2)
    assert proj2 == v2 and type(proj2) is g2.Vector
    # g3.Vector onto a bivector plane -> the in-plane part, AS a g3.Vector: project is
    # grade-preserving, so it narrows back to the input's type (no widening to g3.G).
    proj3: MultiVectorBase = g3.Vector.project(onto=g3.Bivector.e_12)(
        1 * g3.Vector.e_1 + 1 * g3.Vector.e_3
    )
    assert proj3 == 1 * g3.Vector.e_1 and type(proj3) is g3.Vector
    assert (
        g3.Vector.project(onto=g3.Bivector.e_12)(1 * g3.Vector.e_3) == g3.Vector.zero()
    )
    # g3.Vector onto the trivector (all of 3-space) -> itself
    assert (
        g3.Vector.project(onto=g3.Trivector.e_123)(
            1 * g3.Vector.e_1 + 1 * g3.Vector.e_3
        )
        == 1 * g3.Vector.e_1 + 1 * g3.Vector.e_3
    )


@pytest.mark.parametrize("module", [g1, g2, g3], ids=["g1", "g2", "g3"])
def test_scalar_iteration_yields_its_coefficient(module: ModuleType) -> None:
    # Iteration yields coefficient VALUES in blade order, for every type: a
    # scalar yields its one number, including 0.
    assert list(module.G.from_real(3)) == [3]
    assert list(module.G.from_real(0)) == [0]


@pytest.mark.parametrize(
    "build",
    [
        lambda: g3.Vector.unit_pseudoscalar(3),
        lambda: list(g3.Vector.bases(3)),
        lambda: g3.Vector.symbolic_multivector(3, "a"),
        lambda: g2.Bivector.unit_pseudoscalar(1),
    ],
    ids=["unit_pseudoscalar", "bases", "symbolic_multivector", "bivector-e_1"],
)
def test_graded_type_raises_on_a_blade_it_cannot_hold(
    build: typing.Callable[[], object],
) -> None:
    # A graded type drops the blades it has no field for, so building one there
    # would silently give zero; it raises instead, naming the type.
    with pytest.raises(ValueError, match="cannot hold the basis blade"):
        build()


def test_full_class_builds_every_blade() -> None:
    assert g3.G.unit_pseudoscalar(3) == g3.G.e_123
    assert len(list(g3.G.bases())) == 8


def test_symbolic_factories_return_the_graded_type_with_blade_named_real_symbols() -> (
    None
):
    p: g3.Vector = g3.G.symbolic_vector(prefix="p")
    assert type(p) is g3.Vector
    assert list(p) == [sympy.Symbol(f"p_{i}", real=True) for i in (1, 2, 3)]
    plane: g3.Bivector = g3.G.symbolic_bivector(prefix="B")
    assert type(plane) is g3.Bivector
    assert list(plane) == [
        sympy.Symbol("B_{" + indices + "}", real=True) for indices in ("12", "13", "23")
    ]
    assert list(g3.G.symbolic_scalar(prefix="s")) == [sympy.Symbol("s", real=True)]
    assert type(g3.G.symbolic_trivector(prefix="T")) is g3.Trivector
    assert type(g3.G.symbolic_versor(prefix="R")) is g3.Versor
    assert type(g3.G.symbolic_odd(prefix="o")) is g3.Odd
    assert type(g2.G.symbolic_vector(prefix="a")) is g2.Vector
    assert type(g2.G.symbolic_versor(prefix="R")) is g2.Versor
    assert type(g1.G.symbolic_vector(prefix="a")) is g1.Vector
    # the general multivector uses the same names
    assert g3.G.symbolic_multivector(prefix="p").r_vector_part(1) == p


def test_full_class_grade_projections_return_the_graded_type() -> None:
    space: g3.G = g3.G.symbolic_multivector(prefix="a")
    assert type(space.r_vector_part(0)) is g3.Scalar
    assert type(space.r_vector_part(1)) is g3.Vector
    assert type(space.r_vector_part(2)) is g3.Bivector
    assert type(space.r_vector_part(3)) is g3.Trivector
    assert space.r_vector_part(4) == g3.G.from_real(0)
    assert type(space.even_part()) is g3.Versor
    assert type(space.odd_part()) is g3.Odd
    assert space.even_part() + space.odd_part() == space
    plane: g2.G = g2.G.symbolic_multivector(prefix="a")
    assert type(plane.even_part()) is g2.Versor
    assert type(plane.odd_part()) is g2.Vector
    line: g1.G = g1.G.symbolic_multivector(prefix="a")
    assert type(line.even_part()) is g1.Scalar
    assert type(line.odd_part()) is g1.Vector
