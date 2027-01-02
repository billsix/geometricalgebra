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

"""The proofs of ``notebooks/everything-in-3d.py``: one function for each, a
chain of equalities with a reason on every line, each line checked.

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
    e_12,
    e_13,
    e_23,
    e_123,
)
from gacalc.nbdisplay import show_proof

__all__: list[str] = [
    "carrying_a_vector_past_two",
    "cross_product_in_coordinates",
    "dot_in_coordinates",
    "dot_keeps_the_part_along",
    "dot_keeps_the_part_in_the_plane",
    "dual_is_perpendicular_to_u",
    "dual_is_perpendicular_to_v",
    "first_factor_times_the_plane",
    "half_angle_squared",
    "height_dotted_with_the_plane",
    "height_from_the_normal",
    "length_by_pythagoras_twice",
    "moving_a_basis_vector",
    "one_rotation_after_another",
    "plane_from_perpendicular_vectors",
    "product_in_coordinates",
    "projection_in_coordinates",
    "reflection_across_a_line",
    "reflection_in_a_plane",
    "rotation_keeps_the_height",
    "rotation_keeps_the_product",
    "rotation_moves_the_part_in_the_plane",
    "second_factor_times_the_plane",
    "two_half_turns_as_one_product",
    "unit_volume_squared",
    "vector_times_its_inverse",
    "vector_times_itself",
    "volume_from_the_cross_product",
    "wedge_in_coordinates",
    "wedge_keeps_the_height",
    "wedge_keeps_the_part_across",
]


def length_by_pythagoras_twice(*, a: Vector) -> None:
    """The length of a vector in space, by two right triangles."""
    a_1: Real = a.coefficient(e_1)
    a_2: Real = a.coefficient(e_2)
    shadow: Vector = (
        G.from_real(a_1) * e_1 + G.from_real(a_2) * e_2 + G.from_real(0) * e_3
    )
    a_3: Real = a.coefficient(e_3)
    show_proof(
        r"|\vec{\mathbf{a}}|^2",
        a.magnitude_squared(),
        (
            r"|\text{the shadow}|^2 + a_3^2",
            shadow.magnitude_squared() + a_3**2,
            r"the upright triangle",
        ),
        (
            r"a_1^2 + a_2^2 + a_3^2",
            a_1**2 + a_2**2 + a_3**2,
            r"the triangle on the floor",
        ),
    )


def product_in_coordinates(*, a: Vector, b: Vector) -> None:
    """The product of two vectors, from coordinates."""
    a_1: Real = a.coefficient(e_1)
    a_2: Real = a.coefficient(e_2)
    a_3: Real = a.coefficient(e_3)
    b_1: Real = b.coefficient(e_1)
    b_2: Real = b.coefficient(e_2)
    b_3: Real = b.coefficient(e_3)
    # twin: GacalcProofs.Gn.Dim3.mul_coords
    show_proof(
        r"\vec{\mathbf{a}} * \vec{\mathbf{b}}",
        a * b,
        (
            r"(a_1 * \vec{\mathbf{e}}_1 + a_2 * \vec{\mathbf{e}}_2 + a_3 *"
            r" \vec{\mathbf{e}}_3)"
            "\n"
            r" * (b_1 * \vec{\mathbf{e}}_1 + b_2 * \vec{\mathbf{e}}_2 +"
            r" b_3 * \vec{\mathbf{e}}_3)",
            (G.from_real(a_1) * e_1 + G.from_real(a_2) * e_2 + G.from_real(a_3) * e_3)
            * (
                G.from_real(b_1) * e_1 + G.from_real(b_2) * e_2 + G.from_real(b_3) * e_3
            ),
            r"each vector in coordinates",
        ),
        (
            r"a_1 * b_1 * (\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_1) + a_1"
            r" * b_2 * (\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2)"
            r" + a_1 * b_3 * (\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_3)"
            "\n"
            r" + a_2 * b_1 * (\vec{\mathbf{e}}_2 * \vec{\mathbf{e}}_1) +"
            r" a_2 * b_2 * (\vec{\mathbf{e}}_2 * \vec{\mathbf{e}}_2)"
            r" + a_2 * b_3 * (\vec{\mathbf{e}}_2 * \vec{\mathbf{e}}_3)"
            "\n"
            r" + a_3 * b_1 * (\vec{\mathbf{e}}_3 * \vec{\mathbf{e}}_1) +"
            r" a_3 * b_2 * (\vec{\mathbf{e}}_3 * \vec{\mathbf{e}}_2)"
            r" + a_3 * b_3 * (\vec{\mathbf{e}}_3 * \vec{\mathbf{e}}_3)",
            G.from_real(a_1 * b_1) * (e_1 * e_1)
            + G.from_real(a_1 * b_2) * (e_1 * e_2)
            + G.from_real(a_1 * b_3) * (e_1 * e_3)
            + G.from_real(a_2 * b_1) * (e_2 * e_1)
            + G.from_real(a_2 * b_2) * (e_2 * e_2)
            + G.from_real(a_2 * b_3) * (e_2 * e_3)
            + G.from_real(a_3 * b_1) * (e_3 * e_1)
            + G.from_real(a_3 * b_2) * (e_3 * e_2)
            + G.from_real(a_3 * b_3) * (e_3 * e_3),
            r"distribute, and move the numbers to the front",
        ),
        (
            r"a_1 * b_1 + a_1 * b_2 * (\vec{\mathbf{e}}_1 *"
            r" \vec{\mathbf{e}}_2) + a_1 * b_3 * (\vec{\mathbf{e}}_1 *"
            r" \vec{\mathbf{e}}_3)"
            "\n"
            r" - a_2 * b_1 * (\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2) +"
            r" a_2 * b_2 + a_2 * b_3 * (\vec{\mathbf{e}}_2 *"
            r" \vec{\mathbf{e}}_3)"
            "\n"
            r" - a_3 * b_1 * (\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_3) -"
            r" a_3 * b_2 * (\vec{\mathbf{e}}_2 * \vec{\mathbf{e}}_3) + a_3"
            r" * b_3",
            G.from_real(a_1 * b_1)
            + G.from_real(a_1 * b_2) * (e_1 * e_2)
            + G.from_real(a_1 * b_3) * (e_1 * e_3)
            - G.from_real(a_2 * b_1) * (e_1 * e_2)
            + G.from_real(a_2 * b_2)
            + G.from_real(a_2 * b_3) * (e_2 * e_3)
            - G.from_real(a_3 * b_1) * (e_1 * e_3)
            - G.from_real(a_3 * b_2) * (e_2 * e_3)
            + G.from_real(a_3 * b_3),
            r"the rules for the basis vectors",
        ),
        (
            r"(a_1 * b_1 + a_2 * b_2 + a_3 * b_3)"
            "\n"
            r" + (a_1 * b_2 - a_2 * b_1) * \vec{\mathbf{e}}_1 *"
            r" \vec{\mathbf{e}}_2"
            "\n"
            r" + (a_1 * b_3 - a_3 * b_1) * \vec{\mathbf{e}}_1 *"
            r" \vec{\mathbf{e}}_3"
            "\n"
            r" + (a_2 * b_3 - a_3 * b_2) * \vec{\mathbf{e}}_2 *"
            r" \vec{\mathbf{e}}_3",
            G.from_real(a_1 * b_1 + a_2 * b_2 + a_3 * b_3)
            + G.from_real(a_1 * b_2 - a_2 * b_1) * (e_1 * e_2)
            + G.from_real(a_1 * b_3 - a_3 * b_1) * (e_1 * e_3)
            + G.from_real(a_2 * b_3 - a_3 * b_2) * (e_2 * e_3),
            r"collect the numbers, and collect each area",
        ),
    )


def vector_times_itself(*, a: Vector) -> None:
    """A vector times itself is its length squared."""
    a_1: Real = a.coefficient(e_1)
    a_2: Real = a.coefficient(e_2)
    a_3: Real = a.coefficient(e_3)
    # twin: GacalcProofs.G3.mul_vec_self
    show_proof(
        r"\vec{\mathbf{a}} * \vec{\mathbf{a}}",
        a * a,
        (
            r"\vec{\mathbf{a}} \cdot \vec{\mathbf{a}}",
            a.dot(a),
            r"$\vec{\mathbf{a}} \wedge \vec{\mathbf{a}} = 0$",
        ),
        (r"a_1^2 + a_2^2 + a_3^2", a_1**2 + a_2**2 + a_3**2, r"the dot in coordinates"),
        (r"|\vec{\mathbf{a}}|^2", a.magnitude_squared(), r"Pythagoras, twice"),
    )


def moving_a_basis_vector() -> None:
    """A basis vector moves past two others."""
    show_proof(
        r"\vec{\mathbf{e}}_3 * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2"
        r" * \vec{\mathbf{e}}_3",
        e_3 * e_1 * e_2 * e_3,
        (
            r"-1 * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_3 *"
            r" \vec{\mathbf{e}}_2 * \vec{\mathbf{e}}_3",
            -1 * (e_1 * e_3 * e_2 * e_3),
            r"swap $\vec{\mathbf{e}}_3$ and $\vec{\mathbf{e}}_1$",
        ),
        (
            r"\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2 * \vec{\mathbf{e}}_3"
            r" * \vec{\mathbf{e}}_3",
            e_1 * e_2 * e_3 * e_3,
            r"swap $\vec{\mathbf{e}}_3$ and $\vec{\mathbf{e}}_2$",
        ),
        (
            r"\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2",
            e_1 * e_2,
            r"$\vec{\mathbf{e}}_3 * \vec{\mathbf{e}}_3 = 1$",
        ),
    )


def unit_volume_squared() -> None:
    """``I`` times itself is ``-1``."""
    show_proof(
        r"I * I",
        e_123 * e_123,
        (
            r"\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2 * \vec{\mathbf{e}}_3"
            r" * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2 *"
            r" \vec{\mathbf{e}}_3",
            e_1 * e_2 * e_3 * e_1 * e_2 * e_3,
            r"the definition",
        ),
        (
            r"(\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_1) *"
            r" \vec{\mathbf{e}}_2 * \vec{\mathbf{e}}_3 *"
            r" \vec{\mathbf{e}}_2 * \vec{\mathbf{e}}_3",
            (e_1 * e_1) * e_2 * e_3 * e_2 * e_3,
            r"$\vec{\mathbf{e}}_1$ moves left past two: two changes of sign",
        ),
        (
            r"-1 * (\vec{\mathbf{e}}_2 * \vec{\mathbf{e}}_2) *"
            r" (\vec{\mathbf{e}}_3 * \vec{\mathbf{e}}_3)",
            -1 * ((e_2 * e_2) * (e_3 * e_3)),
            r"$\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_1 = 1$, and one swap",
        ),
        (r"-1", -1, r"each pair is $1$"),
    )


def wedge_in_coordinates(*, a: Vector, b: Vector) -> None:
    """The wedge of two vectors, from Hestenes' definition."""
    a_general: G = G.from_blade_dict(a.to_blade_dict())
    b_general: G = G.from_blade_dict(b.to_blade_dict())
    a_1: Real = a.coefficient(e_1)
    b_2: Real = b.coefficient(e_2)
    a_2: Real = a.coefficient(e_2)
    b_1: Real = b.coefficient(e_1)
    b_3: Real = b.coefficient(e_3)
    a_3: Real = a.coefficient(e_3)
    # twin: GacalcProofs.Gn.Dim3.outer_vec_coords
    show_proof(
        r"\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}",
        a ^ b,
        (
            r"\sum_r \sum_s \langle \langle \vec{\mathbf{a}} \rangle_r"
            r" * \langle \vec{\mathbf{b}} \rangle_s \rangle_{r + s}",
            wedge_by_grades(a_general, b_general),
            r"the definition",
        ),
        (
            r"\langle \langle \vec{\mathbf{a}} \rangle_1 * \langle"
            r" \vec{\mathbf{b}} \rangle_1 \rangle_{1 + 1}",
            (a.r_vector_part(1) * b.r_vector_part(1)).r_vector_part(2),
            r"a vector's other grade parts are $0$",
        ),
        (
            r"\langle \vec{\mathbf{a}} * \vec{\mathbf{b}} \rangle_2",
            (a * b).r_vector_part(2),
            r"a vector is its own grade $1$ part",
        ),
        (
            r"(a_1 * b_2 - a_2 * b_1) * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2"
            "\n"
            r" + (a_1 * b_3 - a_3 * b_1) * \vec{\mathbf{e}}_1 *"
            r" \vec{\mathbf{e}}_3"
            "\n"
            r" + (a_2 * b_3 - a_3 * b_2) * \vec{\mathbf{e}}_2 *"
            r" \vec{\mathbf{e}}_3",
            G.from_real(a_1 * b_2 - a_2 * b_1) * (e_1 * e_2)
            + G.from_real(a_1 * b_3 - a_3 * b_1) * (e_1 * e_3)
            + G.from_real(a_2 * b_3 - a_3 * b_2) * (e_2 * e_3),
            r"the product in coordinates, without its number",
        ),
    )


def dot_in_coordinates(*, a: Vector, b: Vector) -> None:
    """The dot of two vectors, from Hestenes' definition."""
    a_general: G = G.from_blade_dict(a.to_blade_dict())
    b_general: G = G.from_blade_dict(b.to_blade_dict())
    a_1: Real = a.coefficient(e_1)
    b_1: Real = b.coefficient(e_1)
    a_2: Real = a.coefficient(e_2)
    b_2: Real = b.coefficient(e_2)
    a_3: Real = a.coefficient(e_3)
    b_3: Real = b.coefficient(e_3)
    # twin: GacalcProofs.Gn.Dim3.inner_vec_coords
    # twin: GacalcProofs.Gn.Dim3.scalarProduct_coords
    show_proof(
        r"\vec{\mathbf{a}} \cdot \vec{\mathbf{b}}",
        a.dot(b),
        (
            r"\sum_{r \ge 1} \sum_{s \ge 1} \langle \langle"
            r" \vec{\mathbf{a}} \rangle_r"
            r" * \langle \vec{\mathbf{b}} \rangle_s \rangle_{|r - s|}",
            dot_by_grades(a_general, b_general),
            r"the definition",
        ),
        (
            r"\langle \langle \vec{\mathbf{a}} \rangle_1 * \langle"
            r" \vec{\mathbf{b}} \rangle_1 \rangle_{|1 - 1|}",
            (a.r_vector_part(1) * b.r_vector_part(1)).r_vector_part(0),
            r"a vector's other grade parts are $0$",
        ),
        (
            r"\langle \vec{\mathbf{a}} * \vec{\mathbf{b}} \rangle_0",
            (a * b).r_vector_part(0),
            r"a vector is its own grade $1$ part",
        ),
        (
            r"a_1 * b_1 + a_2 * b_2 + a_3 * b_3",
            a_1 * b_1 + a_2 * b_2 + a_3 * b_3,
            r"the number of the product in coordinates",
        ),
    )


def carrying_a_vector_past_two(*, x: Vector, p: Vector, q: Vector) -> None:
    """``x`` carried through ``p * q``, from left to right."""
    x_dot_p: Scalar = G.from_real(x.dot(p).scalar_part())
    x_dot_q: Scalar = G.from_real(x.dot(q).scalar_part())
    show_proof(
        r"\vec{\mathbf{x}} * \vec{\mathbf{p}} * \vec{\mathbf{q}}",
        x * p * q,
        (
            r"(2 * (\vec{\mathbf{x}} \cdot \vec{\mathbf{p}}) -"
            r" \vec{\mathbf{p}} * \vec{\mathbf{x}}) * \vec{\mathbf{q}}",
            (2 * x_dot_p - p * x) * q,
            r"carry $\vec{\mathbf{x}}$ past $\vec{\mathbf{p}}$",
        ),
        (
            r"2 * (\vec{\mathbf{x}} \cdot \vec{\mathbf{p}}) *"
            r" \vec{\mathbf{q}} - \vec{\mathbf{p}} * (\vec{\mathbf{x}} *"
            r" \vec{\mathbf{q}})",
            2 * x_dot_p * q - p * (x * q),
            r"distribute, and regroup",
        ),
        (
            r"2 * (\vec{\mathbf{x}} \cdot \vec{\mathbf{p}}) *"
            r" \vec{\mathbf{q}} - \vec{\mathbf{p}} * (2 *"
            r" (\vec{\mathbf{x}} \cdot \vec{\mathbf{q}}) -"
            r" \vec{\mathbf{q}} * \vec{\mathbf{x}})",
            2 * x_dot_p * q - p * (2 * x_dot_q - q * x),
            r"carry $\vec{\mathbf{x}}$ past $\vec{\mathbf{q}}$",
        ),
        (
            r"2 * (\vec{\mathbf{x}} \cdot \vec{\mathbf{p}}) *"
            r" \vec{\mathbf{q}} - 2 * (\vec{\mathbf{x}} \cdot"
            r" \vec{\mathbf{q}}) * \vec{\mathbf{p}} + \vec{\mathbf{p}} *"
            r" \vec{\mathbf{q}} * \vec{\mathbf{x}}",
            2 * x_dot_p * q - 2 * x_dot_q * p + p * q * x,
            r"distribute, and regroup",
        ),
    )


def vector_times_its_inverse(*, a: Vector) -> None:
    """A vector times its inverse is one."""
    # twin: GacalcProofs.Gn.mul_inverse_vec
    show_proof(
        r"\vec{\mathbf{a}} * \vec{\mathbf{a}}^{-1}",
        a * a.inverse(),
        (
            r"\vec{\mathbf{a}} * \left(\frac{1}{|\vec{\mathbf{a}}|^2} *"
            r" \vec{\mathbf{a}}\right)",
            a * (G.from_real(1 / a.magnitude_squared()) * a),
            r"a vector is its own reverse",
        ),
        (
            r"\frac{1}{|\vec{\mathbf{a}}|^2} * (\vec{\mathbf{a}} *"
            r" \vec{\mathbf{a}})",
            G.from_real(1 / a.magnitude_squared()) * (a * a),
            r"numbers move to the front",
        ),
        (
            r"1",
            1,
            r"$\vec{\mathbf{a}} * \vec{\mathbf{a}} ="
            r" |\vec{\mathbf{a}}|^2$, and $\vec{\mathbf{a}}$ is not zero",
        ),
    )


def dot_keeps_the_part_along(*, x: Vector, a: Vector) -> None:
    """The dot with ``a`` keeps the part of ``x`` along ``a``."""
    x_along: Vector = x.project(onto=a)(x)
    x_across: Vector = x.reject(away_from=a)(x)
    # twin: GacalcProofs.G3.project_line_add
    show_proof(
        r"(\vec{\mathbf{x}} \cdot \vec{\mathbf{a}}) * \vec{\mathbf{a}}^{-1}",
        x.dot(a) * a.inverse(),
        (
            r"(\vec{\mathbf{p}} \cdot \vec{\mathbf{a}} + \vec{\mathbf{r}}"
            r" \cdot \vec{\mathbf{a}}) * \vec{\mathbf{a}}^{-1}",
            (x_along.dot(a) + x_across.dot(a)) * a.inverse(),
            r"$\vec{\mathbf{x}} = \vec{\mathbf{p}} + \vec{\mathbf{r}}$,"
            r" and distribute",
        ),
        (
            r"(\vec{\mathbf{p}} \cdot \vec{\mathbf{a}}) * \vec{\mathbf{a}}^{-1}",
            x_along.dot(a) * a.inverse(),
            r"$\vec{\mathbf{r}}$ is perpendicular to $\vec{\mathbf{a}}$",
        ),
        (
            r"(\vec{\mathbf{p}} * \vec{\mathbf{a}}) * \vec{\mathbf{a}}^{-1}",
            (x_along * a) * a.inverse(),
            r"$\vec{\mathbf{p}}$ is parallel to $\vec{\mathbf{a}}$, so the"
            r" product is all dot",
        ),
        (
            r"\vec{\mathbf{p}}",
            x_along,
            r"regroup, and $\vec{\mathbf{a}} * \vec{\mathbf{a}}^{-1} = 1$",
        ),
    )


def wedge_keeps_the_part_across(*, x: Vector, a: Vector) -> None:
    """The wedge with ``a`` keeps the part of ``x`` across ``a``."""
    x_along: Vector = x.project(onto=a)(x)
    x_across: Vector = x.reject(away_from=a)(x)
    # twin: GacalcProofs.G3.reject_line_add
    show_proof(
        r"(\vec{\mathbf{x}} \wedge \vec{\mathbf{a}}) *"
        r" \vec{\mathbf{a}}^{-1}",
        (x ^ a) * a.inverse(),
        (
            r"(\vec{\mathbf{p}} \wedge \vec{\mathbf{a}} + \vec{\mathbf{r}}"
            r" \wedge \vec{\mathbf{a}}) * \vec{\mathbf{a}}^{-1}",
            ((x_along ^ a) + (x_across ^ a)) * a.inverse(),
            r"$\vec{\mathbf{x}} = \vec{\mathbf{p}} + \vec{\mathbf{r}}$,"
            r" and distribute",
        ),
        (
            r"(\vec{\mathbf{r}} \wedge \vec{\mathbf{a}}) *"
            r" \vec{\mathbf{a}}^{-1}",
            (x_across ^ a) * a.inverse(),
            r"$\vec{\mathbf{p}}$ is parallel to $\vec{\mathbf{a}}$",
        ),
        (
            r"(\vec{\mathbf{r}} * \vec{\mathbf{a}}) * \vec{\mathbf{a}}^{-1}",
            (x_across * a) * a.inverse(),
            r"$\vec{\mathbf{r}}$ is perpendicular to $\vec{\mathbf{a}}$,"
            r" so the product is all wedge",
        ),
        (
            r"\vec{\mathbf{r}}",
            x_across,
            r"regroup, and $\vec{\mathbf{a}} * \vec{\mathbf{a}}^{-1} = 1$",
        ),
    )


def projection_in_coordinates(*, x: Vector, a: Vector) -> None:
    """The projection onto a line, in coordinates."""
    x_1: Real = x.coefficient(e_1)
    a_1: Real = a.coefficient(e_1)
    x_2: Real = x.coefficient(e_2)
    a_2: Real = a.coefficient(e_2)
    x_3: Real = x.coefficient(e_3)
    a_3: Real = a.coefficient(e_3)
    # twin: GacalcProofs.Gn.Dim3.project_coords
    show_proof(
        r"(\vec{\mathbf{x}} \cdot \vec{\mathbf{a}}) * \vec{\mathbf{a}}^{-1}",
        x.dot(a) * a.inverse(),
        (
            r"\frac{\vec{\mathbf{x}} \cdot"
            r" \vec{\mathbf{a}}}{|\vec{\mathbf{a}}|^2} * \vec{\mathbf{a}}",
            G.from_real(x.dot(a).scalar_part() / a.magnitude_squared()) * a,
            r"the inverse of a vector",
        ),
        (
            r"\frac{x_1 * a_1 + x_2 * a_2 + x_3 * a_3}{a_1^2 + a_2^2 + a_3^2}"
            r" * (a_1 * \vec{\mathbf{e}}_1 + a_2 * \vec{\mathbf{e}}_2 +"
            r" a_3 * \vec{\mathbf{e}}_3)",
            G.from_real(
                (x_1 * a_1 + x_2 * a_2 + x_3 * a_3) / (a_1**2 + a_2**2 + a_3**2)
            )
            * (
                G.from_real(a_1) * e_1 + G.from_real(a_2) * e_2 + G.from_real(a_3) * e_3
            ),
            r"in coordinates",
        ),
    )


def plane_from_perpendicular_vectors(
    *, p: Vector, q: Vector, u: Vector, v: Vector
) -> None:
    """A plane is the product of two perpendicular vectors in it."""
    show_proof(
        r"\vec{\mathbf{p}} \wedge \vec{\mathbf{q}}",
        p ^ q,
        (
            r"\vec{\mathbf{u}} \wedge"
            r" (\operatorname{proj}_{\vec{\mathbf{p}}}(\vec{\mathbf{q}}) +"
            r" \vec{\mathbf{v}})",
            u ^ (q.project(onto=p)(q) + v),
            r"$\vec{\mathbf{q}}$ is its projection plus its rejection",
        ),
        (
            r"\vec{\mathbf{u}} \wedge \vec{\mathbf{v}}",
            u ^ v,
            r"the projection is parallel to $\vec{\mathbf{u}}$",
        ),
        (
            r"\vec{\mathbf{u}} * \vec{\mathbf{v}}",
            u * v,
            r"$\vec{\mathbf{u}}$ and $\vec{\mathbf{v}}$ are perpendicular",
        ),
    )


def first_factor_times_the_plane(*, u: Vector, v: Vector) -> None:
    """``u`` times ``u * v`` is a multiple of ``v``."""
    # twin: GacalcProofs.G3.left_mul_mul
    show_proof(
        r"\vec{\mathbf{u}} * (\vec{\mathbf{u}} * \vec{\mathbf{v}})",
        u * (u * v),
        (
            r"(\vec{\mathbf{u}} * \vec{\mathbf{u}}) * \vec{\mathbf{v}}",
            (u * u) * v,
            r"grouping does not matter",
        ),
        (
            r"|\vec{\mathbf{u}}|^2 * \vec{\mathbf{v}}",
            G.from_real(u.magnitude_squared()) * v,
            r"a vector times itself",
        ),
    )


def second_factor_times_the_plane(*, v: Vector, u: Vector) -> None:
    """``v`` times ``u * v`` is a multiple of ``u``."""
    # twin: GacalcProofs.G3.right_mul_mul
    show_proof(
        r"\vec{\mathbf{v}} * (\vec{\mathbf{u}} * \vec{\mathbf{v}})",
        v * (u * v),
        (
            r"-1 * \vec{\mathbf{v}} * (\vec{\mathbf{v}} * \vec{\mathbf{u}})",
            -1 * (v * (v * u)),
            r"swap $\vec{\mathbf{u}}$ and $\vec{\mathbf{v}}$",
        ),
        (
            r"-|\vec{\mathbf{v}}|^2 * \vec{\mathbf{u}}",
            G.from_real(-v.magnitude_squared()) * u,
            r"regroup, a vector times itself",
        ),
    )


def height_dotted_with_the_plane(*, h: Vector, u: Vector, v: Vector) -> None:
    """The height dotted with the plane is zero."""
    show_proof(
        r"\vec{\mathbf{h}} \cdot (\vec{\mathbf{u}} \wedge \vec{\mathbf{v}})",
        h.dot(u ^ v),
        (
            r"(\vec{\mathbf{h}} \cdot \vec{\mathbf{u}}) * \vec{\mathbf{v}}"
            r" - (\vec{\mathbf{h}} \cdot \vec{\mathbf{v}}) *"
            r" \vec{\mathbf{u}}",
            G.from_real(h.dot(u).scalar_part()) * v
            - G.from_real(h.dot(v).scalar_part()) * u,
            r"the dot with an area, above",
        ),
        (r"0", 0, r"$\vec{\mathbf{h}}$ is perpendicular to both"),
    )


def dot_keeps_the_part_in_the_plane(
    *, x: Vector, B: Bivector, f: Vector, h: Vector
) -> None:
    """The dot with ``B`` keeps the part of ``x`` in the plane."""
    # twin: GacalcProofs.G3.project_plane_add
    show_proof(
        r"(\vec{\mathbf{x}} \cdot B) * B^{-1}",
        x.dot(B) * B.inverse(),
        (
            r"(\vec{\mathbf{f}} \cdot B + \vec{\mathbf{h}} \cdot B) * B^{-1}",
            (f.dot(B) + h.dot(B)) * B.inverse(),
            r"$\vec{\mathbf{x}} = \vec{\mathbf{f}} + \vec{\mathbf{h}}$,"
            r" and distribute",
        ),
        (
            r"(\vec{\mathbf{f}} \cdot B) * B^{-1}",
            f.dot(B) * B.inverse(),
            r"$\vec{\mathbf{h}} \cdot B = 0$",
        ),
        (
            r"(\vec{\mathbf{f}} * B) * B^{-1}",
            (f * B) * B.inverse(),
            r"$\vec{\mathbf{f}} * B$ is all dot",
        ),
        (r"\vec{\mathbf{f}}", f, r"regroup, and $B * B^{-1} = 1$"),
    )


def wedge_keeps_the_height(*, x: Vector, B: Bivector, f: Vector, h: Vector) -> None:
    """The wedge with ``B`` keeps the height of ``x`` over the plane."""
    # twin: GacalcProofs.G3.reject_plane_add
    show_proof(
        r"(\vec{\mathbf{x}} \wedge B) * B^{-1}",
        (x ^ B) * B.inverse(),
        (
            r"(\vec{\mathbf{f}} \wedge B + \vec{\mathbf{h}} \wedge B) * B^{-1}",
            ((f ^ B) + (h ^ B)) * B.inverse(),
            r"$\vec{\mathbf{x}} = \vec{\mathbf{f}} + \vec{\mathbf{h}}$,"
            r" and distribute",
        ),
        (
            r"(\vec{\mathbf{h}} \wedge B) * B^{-1}",
            (h ^ B) * B.inverse(),
            r"$\vec{\mathbf{f}} \wedge B = 0$",
        ),
        (
            r"(\vec{\mathbf{h}} * B) * B^{-1}",
            (h * B) * B.inverse(),
            r"$\vec{\mathbf{h}} * B$ is all wedge",
        ),
        (r"\vec{\mathbf{h}}", h, r"regroup, and $B * B^{-1} = 1$"),
    )


def reflection_across_a_line(*, a: Vector, x: Vector) -> None:
    """``a * x / a`` keeps the part along and flips the rest."""
    x_along: Vector = x.project(onto=a)(x)
    x_across: Vector = x.reject(away_from=a)(x)
    # twin: GacalcProofs.Gn.sandwich_vec
    show_proof(
        r"\vec{\mathbf{a}} * \vec{\mathbf{x}} * \vec{\mathbf{a}}^{-1}",
        a * x * a.inverse(),
        (
            r"(\vec{\mathbf{a}} * \vec{\mathbf{p}} + \vec{\mathbf{a}} *"
            r" \vec{\mathbf{r}}) * \vec{\mathbf{a}}^{-1}",
            (a * x_along + a * x_across) * a.inverse(),
            r"$\vec{\mathbf{x}} = \vec{\mathbf{p}} + \vec{\mathbf{r}}$,"
            r" and distribute",
        ),
        (
            r"(\vec{\mathbf{p}} * \vec{\mathbf{a}} - \vec{\mathbf{r}} *"
            r" \vec{\mathbf{a}}) * \vec{\mathbf{a}}^{-1}",
            (x_along * a - x_across * a) * a.inverse(),
            r"parallel, and perpendicular",
        ),
        (
            r"\vec{\mathbf{p}} - \vec{\mathbf{r}}",
            x_along - x_across,
            r"regroup, and $\vec{\mathbf{a}} * \vec{\mathbf{a}}^{-1} = 1$",
        ),
    )


def reflection_in_a_plane(*, B: Bivector, x: Vector, f: Vector, h: Vector) -> None:
    """``-B * x / B`` keeps the part in the plane and flips the height."""
    # twin: GacalcProofs.G3.reflect_eq
    show_proof(
        r"-1 * B * \vec{\mathbf{x}} * B^{-1}",
        -1 * (B * x * B.inverse()),
        (
            r"-1 * (B * \vec{\mathbf{f}} + B * \vec{\mathbf{h}}) * B^{-1}",
            -1 * ((B * f + B * h) * B.inverse()),
            r"$\vec{\mathbf{x}} = \vec{\mathbf{f}} + \vec{\mathbf{h}}$,"
            r" and distribute",
        ),
        (
            r"-1 * (-1 * \vec{\mathbf{f}} * B + \vec{\mathbf{h}} * B) * B^{-1}",
            -1 * ((-1 * (f * B) + h * B) * B.inverse()),
            r"one sign for $\vec{\mathbf{f}}$, two for $\vec{\mathbf{h}}$",
        ),
        (
            r"\vec{\mathbf{f}} - \vec{\mathbf{h}}",
            f - h,
            r"regroup, and $B * B^{-1} = 1$",
        ),
    )


def dual_is_perpendicular_to_u(*, u: Vector, B: Bivector, v: Vector) -> None:
    """The dual of a plane is perpendicular to ``u``."""
    I_inverse: Trivector = e_123.inverse()
    normal: Vector = B * I_inverse
    # twin: GacalcProofs.G3.dual_wedge_perp_left_dot
    show_proof(
        r"\vec{\mathbf{u}} \cdot (B * I^{-1})",
        u.dot(normal),
        (
            r"\langle \vec{\mathbf{u}} * (\vec{\mathbf{u}} *"
            r" \vec{\mathbf{v}} * I^{-1}) \rangle_0",
            (u * (u * v * I_inverse)).r_vector_part(0),
            r"the dot of two vectors is the grade $0$ part",
        ),
        (
            r"\langle (\vec{\mathbf{u}} * \vec{\mathbf{u}}) *"
            r" (\vec{\mathbf{v}} * I^{-1}) \rangle_0",
            ((u * u) * (v * I_inverse)).r_vector_part(0),
            r"grouping does not matter",
        ),
        (
            r"|\vec{\mathbf{u}}|^2 * \langle \vec{\mathbf{v}} * I^{-1}"
            r" \rangle_0",
            G.from_real(u.magnitude_squared()) * (v * I_inverse).r_vector_part(0),
            r"a vector times itself is a number",
        ),
        (r"0", 0, r"$\vec{\mathbf{v}} * I^{-1}$ is a plane: it has no grade $0$ part"),
    )


def dual_is_perpendicular_to_v(*, v: Vector, B: Bivector, u: Vector) -> None:
    """The dual of a plane is perpendicular to ``v``."""
    I_inverse: Trivector = e_123.inverse()
    normal: Vector = B * I_inverse
    # twin: GacalcProofs.G3.dual_wedge_perp_right_dot
    show_proof(
        r"\vec{\mathbf{v}} \cdot (B * I^{-1})",
        v.dot(normal),
        (
            r"\langle \vec{\mathbf{v}} * (\vec{\mathbf{u}} *"
            r" \vec{\mathbf{v}} * I^{-1}) \rangle_0",
            (v * (u * v * I_inverse)).r_vector_part(0),
            r"the dot of two vectors is the grade $0$ part",
        ),
        (
            r"-1 * \langle (\vec{\mathbf{v}} * \vec{\mathbf{v}}) *"
            r" (\vec{\mathbf{u}} * I^{-1}) \rangle_0",
            -1 * ((v * v) * (u * I_inverse)).r_vector_part(0),
            r"swap $\vec{\mathbf{u}}$ and $\vec{\mathbf{v}}$, and regroup",
        ),
        (r"0", 0, r"a number times a plane has no grade $0$ part"),
    )


def cross_product_in_coordinates(*, a: Vector, b: Vector) -> None:
    """The cross product, from its definition to coordinates."""
    I_inverse: Trivector = e_123.inverse()
    a_1: Real = a.coefficient(e_1)
    b_2: Real = b.coefficient(e_2)
    a_2: Real = a.coefficient(e_2)
    b_1: Real = b.coefficient(e_1)
    b_3: Real = b.coefficient(e_3)
    a_3: Real = a.coefficient(e_3)
    # twin: GacalcProofs.Gn.Dim3.dual_outer_coords
    # twin: GacalcProofs.G3.cross_vec
    show_proof(
        r"\vec{\mathbf{a}} \times \vec{\mathbf{b}}",
        a.cross(b),
        (
            r"(\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}) * I^{-1}",
            (a ^ b) * I_inverse,
            r"the definition",
        ),
        (
            r"(a_1 * b_2 - a_2 * b_1) * (\vec{\mathbf{e}}_1 *"
            r" \vec{\mathbf{e}}_2 * I^{-1})"
            "\n"
            r" + (a_1 * b_3 - a_3 * b_1) * (\vec{\mathbf{e}}_1 *"
            r" \vec{\mathbf{e}}_3 * I^{-1})"
            "\n"
            r" + (a_2 * b_3 - a_3 * b_2) * (\vec{\mathbf{e}}_2 *"
            r" \vec{\mathbf{e}}_3 * I^{-1})",
            G.from_real(a_1 * b_2 - a_2 * b_1) * (e_12 * I_inverse)
            + G.from_real(a_1 * b_3 - a_3 * b_1) * (e_13 * I_inverse)
            + G.from_real(a_2 * b_3 - a_3 * b_2) * (e_23 * I_inverse),
            r"the wedge in coordinates, and distribute",
        ),
        (
            r"(a_1 * b_2 - a_2 * b_1) * \vec{\mathbf{e}}_3"
            "\n"
            r" - (a_1 * b_3 - a_3 * b_1) * \vec{\mathbf{e}}_2"
            "\n"
            r" + (a_2 * b_3 - a_3 * b_2) * \vec{\mathbf{e}}_1",
            G.from_real(a_1 * b_2 - a_2 * b_1) * e_3
            - G.from_real(a_1 * b_3 - a_3 * b_1) * e_2
            + G.from_real(a_2 * b_3 - a_3 * b_2) * e_1,
            r"the three duals computed above",
        ),
    )


def height_from_the_normal(*, x: Vector, B: Bivector, normal: Vector) -> None:
    """The rejection from a plane is the projection onto its normal."""
    I_inverse: Trivector = e_123.inverse()
    # twin: GacalcProofs.G3.reject_eq_project_normal
    show_proof(
        r"(\vec{\mathbf{x}} \wedge B) * B^{-1}",
        (x ^ B) * B.inverse(),
        (
            r"((\vec{\mathbf{x}} \cdot \vec{\mathbf{n}}) * I) * B^{-1}",
            (x.dot(normal) * e_123) * B.inverse(),
            r"the wedge of $\vec{\mathbf{x}}$ with $\vec{\mathbf{n}} * I$"
            r" is the dot, times $I$",
        ),
        (
            r"((\vec{\mathbf{x}} \cdot \vec{\mathbf{n}}) * I) * (I^{-1} *"
            r" \vec{\mathbf{n}}^{-1})",
            (x.dot(normal) * e_123) * (I_inverse * normal.inverse()),
            r"the inverse of a product is in the other order",
        ),
        (
            r"(\vec{\mathbf{x}} \cdot \vec{\mathbf{n}}) * \vec{\mathbf{n}}^{-1}",
            x.dot(normal) * normal.inverse(),
            r"$I * I^{-1} = 1$",
        ),
    )


def volume_from_the_cross_product(*, a: Vector, b: Vector, x: Vector) -> None:
    """The signed volume is a dot with a cross product."""
    I_inverse: Trivector = e_123.inverse()
    # twin: GacalcProofs.G3.dot_cross_eq_signedVolume
    show_proof(
        r"(\vec{\mathbf{a}} \wedge \vec{\mathbf{b}} \wedge"
        r" \vec{\mathbf{x}}) * I^{-1}",
        (a ^ b ^ x) * I_inverse,
        (
            r"\vec{\mathbf{x}} \cdot ((\vec{\mathbf{a}} \wedge"
            r" \vec{\mathbf{b}}) * I^{-1})",
            x.dot((a ^ b) * I_inverse),
            r"the wedge with a plane is the dot with its normal, times $I$",
        ),
        (
            r"\vec{\mathbf{x}} \cdot (\vec{\mathbf{a}} \times \vec{\mathbf{b}})",
            x.dot(a.cross(b)),
            r"the definition of the cross product",
        ),
    )


def two_half_turns_as_one_product(*, a: Vector, b: Vector, R: Versor) -> None:
    """The product of the two mirrors is a multiple of ``R``."""
    halfway: Vector = G.halfway_vector(a, b)
    length_b: Real = b.magnitude()
    length_a: Real = a.magnitude()
    show_proof(
        r"\vec{\mathbf{m}} * \vec{\mathbf{a}}",
        halfway * a,
        (
            r"|\vec{\mathbf{b}}| * (\vec{\mathbf{a}} * \vec{\mathbf{a}}) +"
            r" |\vec{\mathbf{a}}| * (\vec{\mathbf{b}} * \vec{\mathbf{a}})",
            G.from_real(length_b) * (a * a) + G.from_real(length_a) * (b * a),
            r"distribute",
        ),
        (
            r"|\vec{\mathbf{b}}| * |\vec{\mathbf{a}}|^2 +"
            r" |\vec{\mathbf{a}}| * (\vec{\mathbf{b}} * \vec{\mathbf{a}})",
            G.from_real(length_b * length_a**2) + G.from_real(length_a) * (b * a),
            r"a vector times itself",
        ),
        (
            r"|\vec{\mathbf{a}}| * (\vec{\mathbf{b}} * \vec{\mathbf{a}} +"
            r" |\vec{\mathbf{a}}| * |\vec{\mathbf{b}}|)",
            G.from_real(length_a) * R,
            r"$|\vec{\mathbf{a}}|$ is in both",
        ),
    )


def rotation_keeps_the_height(*, R: Versor, h: Vector) -> None:
    """A rotation leaves the height over its plane alone."""
    # twin: GacalcProofs.G3.sandwich_fixes_own_normal
    show_proof(
        r"R * \vec{\mathbf{h}} * R^{-1}",
        R * h * R.inverse(),
        (
            r"\vec{\mathbf{h}} * R * R^{-1}",
            h * R * R.inverse(),
            r"$\vec{\mathbf{h}}$ commutes with a number and with the area",
        ),
        (r"\vec{\mathbf{h}}", h, r"$R * R^{-1} = 1$"),
    )


def rotation_moves_the_part_in_the_plane(*, R: Versor, f: Vector) -> None:
    """A rotation turns the part of ``x`` in its plane."""
    show_proof(
        r"R * \vec{\mathbf{f}} * R^{-1}",
        R * f * R.inverse(),
        (
            r"\vec{\mathbf{f}} * \tilde{R} * R^{-1}",
            f * R.reverse() * R.inverse(),
            r"$\vec{\mathbf{f}}$ changes sign passing the area",
        ),
        (
            r"\frac{1}{|R|^2} * \vec{\mathbf{f}} * \tilde{R} * \tilde{R}",
            G.from_real(1 / R.magnitude_squared()) * f * R.reverse() * R.reverse(),
            r"$R^{-1} = \tilde{R} / |R|^2$",
        ),
    )


def half_angle_squared() -> None:
    """Turning by half the angle twice is the whole angle."""
    half: sympy.Symbol = sympy.Symbol("phi", positive=True)
    unit_area: Bivector = e_12
    by_half: Versor = (
        G.from_real(sympy.cos(half)) + G.from_real(sympy.sin(half)) * unit_area
    )
    show_proof(
        r"\tilde{R} * \tilde{R}",
        by_half * by_half,
        (
            r"\cos(\theta / 2)^2 - \sin(\theta / 2)^2"
            r" + 2 * \sin(\theta / 2) * \cos(\theta / 2) * i",
            G.from_real(sympy.cos(half) ** 2 - sympy.sin(half) ** 2)
            + G.from_real(2 * sympy.sin(half) * sympy.cos(half)) * unit_area,
            r"distribute, and $i * i = -1$",
        ),
        (
            r"\cos(\theta) + \sin(\theta) * i",
            G.from_real(sympy.cos(2 * half))
            + G.from_real(sympy.sin(2 * half)) * unit_area,
            r"the double angle",
        ),
    )


def rotation_keeps_the_product(*, R: Versor, a: Vector, b: Vector) -> None:
    """Turning both vectors turns their product."""
    show_proof(
        r"(R * \vec{\mathbf{a}} * R^{-1}) * (R * \vec{\mathbf{b}} * R^{-1})",
        sandwich(R, a) * sandwich(R, b),
        (
            r"R * \vec{\mathbf{a}} * (R^{-1} * R) * \vec{\mathbf{b}} * R^{-1}",
            R * a * (R.inverse() * R) * b * R.inverse(),
            r"grouping does not matter",
        ),
        (
            r"R * (\vec{\mathbf{a}} * \vec{\mathbf{b}}) * R^{-1}",
            sandwich(R, a * b),
            r"$R^{-1} * R = 1$",
        ),
    )


def one_rotation_after_another(*, S: Versor, R: Versor, x: Vector) -> None:
    """One rotation after another is a product."""
    # twin: GacalcProofs.G3.sandwich_comp
    show_proof(
        r"S * (R * \vec{\mathbf{x}} * R^{-1}) * S^{-1}",
        S * (R * x * R.inverse()) * S.inverse(),
        (
            r"(S * R) * \vec{\mathbf{x}} * (R^{-1} * S^{-1})",
            (S * R) * x * (R.inverse() * S.inverse()),
            r"grouping does not matter",
        ),
        (
            r"(S * R) * \vec{\mathbf{x}} * (S * R)^{-1}",
            (S * R) * x * (S * R).inverse(),
            r"the inverse of a product is in the other order",
        ),
    )
