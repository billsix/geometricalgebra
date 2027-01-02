# Copyright (c) 2025-2027 William Emerison Six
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

"""The checks of ``notebooks/everything-in-3d.py``: one function for each
equality, which shows its two sides and raises an error if they differ.

Each takes the values it is about, in space, so a reader can pass others.
"""

import sympy

from gacalc.base import Real
from gacalc.everything.operations_3d import dot_by_grades, sandwich, wedge_by_grades
from gacalc.g3 import (
    Bivector,
    G,
    Scalar,
    Trivector,
    Vector,
    Versor,
    e_1,
    e_2,
    e_3,
    e_123,
)
from gacalc.nbdisplay import show_equal

__all__: list[str] = [
    "area_squared",
    "coordinates_from_the_reciprocal_frame",
    "dot_and_wedge_make_the_lengths",
    "dot_by_its_definition",
    "dot_with_an_area",
    "gacalc_reflection_in_a_plane",
    "grouping_does_not_matter",
    "height_is_perpendicular_to_p",
    "height_is_perpendicular_to_q",
    "length_of_a_sum",
    "length_of_the_cross_product",
    "product_distributes",
    "reciprocal_ignores_the_others",
    "reciprocal_reads_its_own_vector",
    "reflection_by_the_normal",
    "reverse_flips_two_grades",
    "rotation_carries_a_to_b",
    "rotation_keeps_the_dot",
    "unit_volume_commutes",
    "volume_is_base_times_height",
    "volume_of_vectors_in_one_plane",
    "wedge_by_its_definition",
    "wedge_groups_either_way",
    "wedge_of_parallel_vectors",
]


def length_of_a_sum(*, a: Vector, b: Vector) -> None:
    """The length of a sum holds the dot of the two vectors."""
    a_1: Real = a.coefficient(e_1)
    b_1: Real = b.coefficient(e_1)
    a_2: Real = a.coefficient(e_2)
    b_2: Real = b.coefficient(e_2)
    a_3: Real = a.coefficient(e_3)
    b_3: Real = b.coefficient(e_3)
    show_equal(
        r"|\vec{\mathbf{a}} + \vec{\mathbf{b}}|^2",
        (a + b).magnitude_squared(),
        a.magnitude_squared()
        + b.magnitude_squared()
        + 2 * (a_1 * b_1 + a_2 * b_2 + a_3 * b_3),
    )


def wedge_of_parallel_vectors(*, a: Vector, k: sympy.Symbol) -> None:
    """The wedge of parallel vectors is zero."""
    show_equal(
        r"\vec{\mathbf{a}} \wedge (k * \vec{\mathbf{a}})", a ^ (G.from_real(k) * a), 0
    )


def dot_and_wedge_make_the_lengths(*, a: Vector, b: Vector) -> None:
    """The dot and the wedge, squared, add to the lengths, squared."""
    # twin: GacalcProofs.lagrange_3d
    show_equal(
        r"(\vec{\mathbf{a}} \cdot \vec{\mathbf{b}})^2 +"
        r" |\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}|^2",
        a.dot(b).scalar_part() ** 2 + (a ^ b).magnitude_squared(),
        a.magnitude_squared() * b.magnitude_squared(),
        r"|\vec{\mathbf{a}}|^2 * |\vec{\mathbf{b}}|^2",
    )


def unit_volume_commutes(*, x: Vector) -> None:
    """``I`` may be on either side of a vector."""
    # twin: GacalcProofs.G3.dual_vec
    show_equal(r"\vec{\mathbf{x}} * I", x * e_123, e_123 * x, r"I * \vec{\mathbf{x}}")


def product_distributes(*, C: G, D: G, L: G) -> None:
    """The product distributes over a sum."""
    # twin: GacalcProofs.G3.mul_add
    show_equal("C * (D + L)", C * (D + L), C * D + C * L, "C * D + C * L")


def grouping_does_not_matter(*, C: G, D: G, L: G) -> None:
    """The product may be grouped either way."""
    # twin: GacalcProofs.G3.mul_assoc
    show_equal("(C * D) * L", (C * D) * L, C * (D * L), "C * (D * L)")


def wedge_by_its_definition(*, C: G, D: G) -> None:
    """Hestenes' sum over grades is the wedge, for any elements."""
    # twin: GacalcProofs.G3.wedge_table
    show_equal(r"\text{sixteen terms}", wedge_by_grades(C, D), C ^ D, r"C \wedge D")


def dot_by_its_definition(*, C: G, D: G) -> None:
    """Hestenes' sum over grades is the dot, for any elements."""
    # twin: GacalcProofs.G3.inner_table
    show_equal(r"\text{nine terms}", dot_by_grades(C, D), C.dot(D), r"C \cdot D")


def dot_with_an_area(*, x: Vector, B: Bivector, p: Vector, q: Vector) -> None:
    """The dot of a vector with an area, as two dots of vectors."""
    x_dot_p: Scalar = G.from_real(x.dot(p).scalar_part())
    x_dot_q: Scalar = G.from_real(x.dot(q).scalar_part())
    show_equal(
        r"\vec{\mathbf{x}} \cdot (\vec{\mathbf{p}} \wedge \vec{\mathbf{q}})",
        x.dot(B),
        x_dot_p * q - x_dot_q * p,
        r"(\vec{\mathbf{x}} \cdot \vec{\mathbf{p}}) * \vec{\mathbf{q}}"
        r" - (\vec{\mathbf{x}} \cdot \vec{\mathbf{q}}) *"
        r" \vec{\mathbf{p}}",
    )


def wedge_groups_either_way(*, a: Vector, b: Vector, x: Vector) -> None:
    """The wedge may be grouped either way."""
    # twin: GacalcProofs.G3.wedge_assoc
    show_equal(
        r"(\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}) \wedge"
        r" \vec{\mathbf{x}}",
        (a ^ b) ^ x,
        a ^ (b ^ x),
        r"\vec{\mathbf{a}} \wedge (\vec{\mathbf{b}} \wedge"
        r" \vec{\mathbf{x}})",
    )


def reverse_flips_two_grades(*, C: G) -> None:
    """The reverse changes the sign of the areas and the volume."""
    # twin: GacalcProofs.G3.reverse_table
    show_equal(
        r"\tilde{C}",
        C.reverse(),
        C.r_vector_part(0)
        + C.r_vector_part(1)
        - C.r_vector_part(2)
        - C.r_vector_part(3),
        r"\langle C \rangle_0 + \langle C \rangle_1"
        r" - \langle C \rangle_2 - \langle C \rangle_3",
    )


def area_squared(*, B: Bivector) -> None:
    """An area times itself is minus its size squared."""
    show_equal(r"B * B", B * B, -B.magnitude_squared(), r"-|B|^2")


def height_is_perpendicular_to_p(*, height_scaled: Vector, p: Vector) -> None:
    """The height is perpendicular to ``p``."""
    show_equal(
        r"|B|^2 * (\vec{\mathbf{h}} \cdot \vec{\mathbf{p}})",
        height_scaled.dot(p).scalar_part(),
        0,
    )


def height_is_perpendicular_to_q(*, height_scaled: Vector, q: Vector) -> None:
    """The height is perpendicular to ``q``."""
    show_equal(
        r"|B|^2 * (\vec{\mathbf{h}} \cdot \vec{\mathbf{q}})",
        height_scaled.dot(q).scalar_part(),
        0,
    )


def gacalc_reflection_in_a_plane(
    *, f: Vector, h: Vector, x: Vector, B: Bivector
) -> None:
    """gacalc's reflection in a plane is the one built here."""
    show_equal(
        r"\vec{\mathbf{f}} - \vec{\mathbf{h}}",
        (f - h).simplified(),
        x.reflect(across=B)(x),
        r"\text{gacalc's reflection}",
    )


def length_of_the_cross_product(*, a: Vector, b: Vector) -> None:
    """The cross product is as long as the area is large."""
    show_equal(
        r"|\vec{\mathbf{a}} \times \vec{\mathbf{b}}|^2",
        a.cross(b).magnitude_squared(),
        (a ^ b).magnitude_squared(),
        r"|\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}|^2",
    )


def reflection_by_the_normal(*, B: Bivector, x: Vector, normal: Vector) -> None:
    """Reflecting in a plane uses its normal in the same way."""
    # twin: GacalcProofs.G3.reflect_eq_neg_reflect_dual
    show_equal(
        r"-1 * B * \vec{\mathbf{x}} * B^{-1}",
        -1 * (B * x * B.inverse()),
        -1 * (normal * x * normal.inverse()),
        r"-1 * \vec{\mathbf{n}} * \vec{\mathbf{x}} * \vec{\mathbf{n}}^{-1}",
    )


def volume_is_base_times_height(*, B: Bivector, x: Vector, h: Vector) -> None:
    """The volume is the base times the height."""
    show_equal(
        r"|B \wedge \vec{\mathbf{x}}|^2",
        (B ^ x).magnitude_squared(),
        B.magnitude_squared() * h.magnitude_squared(),
        r"|B|^2 * |\vec{\mathbf{h}}|^2",
    )


def volume_of_vectors_in_one_plane(*, a: Vector, b: Vector, k: sympy.Symbol) -> None:
    """Three vectors in one plane have no volume."""
    show_equal(
        r"\vec{\mathbf{a}} \wedge \vec{\mathbf{b}} \wedge (k *"
        r" \vec{\mathbf{a}} + \vec{\mathbf{b}})",
        a ^ b ^ (G.from_real(k) * a + b),
        0,
    )


def rotation_carries_a_to_b(*, R: Versor, a: Vector, b: Vector) -> None:
    """The rotation carries ``a`` to the direction of ``b``."""
    length_a: Real = a.magnitude()
    length_b: Real = b.magnitude()
    # twin: GacalcProofs.G3.sandwich_carries_from_to
    show_equal(
        r"R * \vec{\mathbf{a}} * R^{-1}",
        R * a * R.inverse(),
        G.from_real(length_a / length_b) * b,
        r"\frac{|\vec{\mathbf{a}}|}{|\vec{\mathbf{b}}|} * \vec{\mathbf{b}}",
    )


def rotation_keeps_the_dot(*, R: Versor, a: Vector, b: Vector) -> None:
    """A rotation keeps the dot."""
    # twin: GacalcProofs.G3.sandwich_preserves_scalarProduct
    show_equal(
        r"(R * \vec{\mathbf{a}} * R^{-1}) \cdot (R * \vec{\mathbf{b}}"
        r" * R^{-1})",
        sandwich(R, a).dot(sandwich(R, b)).scalar_part(),
        a.dot(b).scalar_part(),
        r"\vec{\mathbf{a}} \cdot \vec{\mathbf{b}}",
    )


def reciprocal_reads_its_own_vector(
    *, p: Vector, q: Vector, w: Vector, volume: Trivector
) -> None:
    """``p`` against its reciprocal, before dividing."""
    I_inverse: Trivector = e_123.inverse()
    # twin: GacalcProofs.G3.dot_recip_kronecker
    show_equal(
        r"\vec{\mathbf{p}} \cdot ((\vec{\mathbf{q}} \wedge"
        r" \vec{\mathbf{w}}) * I^{-1})",
        p.dot((q ^ w) * I_inverse).scalar_part(),
        (volume * I_inverse).scalar_part(),
        "V",
    )


def reciprocal_ignores_the_others(*, q: Vector, w: Vector) -> None:
    """``q`` against the reciprocal of ``p`` is zero."""
    I_inverse: Trivector = e_123.inverse()
    show_equal(
        r"\vec{\mathbf{q}} \cdot ((\vec{\mathbf{q}} \wedge"
        r" \vec{\mathbf{w}}) * I^{-1})",
        q.dot((q ^ w) * I_inverse).scalar_part(),
        0,
    )


def coordinates_from_the_reciprocal_frame(
    *, x: Vector, q: Vector, w: Vector, p: Vector
) -> None:
    """The three coordinates rebuild ``x``."""
    volume: Trivector = p ^ q ^ w
    reciprocal_p: Vector = (q ^ w) * volume.inverse()
    reciprocal_q: Vector = (w ^ p) * volume.inverse()
    reciprocal_w: Vector = (p ^ q) * volume.inverse()
    # twin: GacalcProofs.G3.reconstruct
    show_equal(
        r"(\vec{\mathbf{x}} \cdot \vec{\mathbf{p}}^1) *"
        r" \vec{\mathbf{p}} + (\vec{\mathbf{x}} \cdot"
        r" \vec{\mathbf{q}}^1) * \vec{\mathbf{q}} + (\vec{\mathbf{x}}"
        r" \cdot \vec{\mathbf{w}}^1) * \vec{\mathbf{w}}",
        G.from_real(x.dot(reciprocal_p).scalar_part()) * p
        + G.from_real(x.dot(reciprocal_q).scalar_part()) * q
        + G.from_real(x.dot(reciprocal_w).scalar_part()) * w,
        x,
        r"\vec{\mathbf{x}}",
    )
