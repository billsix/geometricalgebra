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

"""The proofs of ``notebooks/everything-in-2d.py``: one function for each, a
chain of equalities with a reason on every line, each line checked.

Each takes the values it is about, in the plane, so a reader can pass others.
"""

from gacalc.base import Real
from gacalc.everything.operations_2d import (
    coordinate_1,
    coordinate_2,
    dot_by_grades,
    project,
    reject,
    wedge_by_grades,
)
from gacalc.g2 import Bivector, G, Vector, Versor, e_1, e_2, e_12
from gacalc.nbdisplay import show_proof

__all__: list[str] = [
    "dot_in_coordinates",
    "dot_keeps_the_part_along",
    "dual_in_coordinates",
    "dual_is_perpendicular",
    "first_factor_times_the_plane",
    "product_in_coordinates",
    "projection_in_coordinates",
    "projection_onto_the_whole_plane",
    "projection_plus_rejection",
    "reflection_in_coordinates",
    "reflection_keeps_one_part_and_flips_the_other",
    "rejection_in_coordinates",
    "sandwich_keeps_the_product",
    "second_factor_times_the_plane",
    "size_in_coordinates",
    "swapping_perpendicular_factors",
    "vector_times_its_inverse",
    "vector_times_itself",
    "wedge_in_coordinates",
    "wedge_keeps_the_part_across",
]


def product_in_coordinates(*, a: Vector, b: Vector) -> None:
    """The product of two vectors, from coordinates."""
    a_1: Real = coordinate_1(a)
    a_2: Real = coordinate_2(a)
    b_1: Real = coordinate_1(b)
    b_2: Real = coordinate_2(b)
    # twin: GacalcProofs.Gn.Dim2.mul_coords
    show_proof(
        r"\vec{\mathbf{a}} * \vec{\mathbf{b}}",
        a * b,
        (
            r"(a_1 * \vec{\mathbf{e}}_1 + a_2 * \vec{\mathbf{e}}_2) * (b_1"
            r" * \vec{\mathbf{e}}_1 + b_2 * \vec{\mathbf{e}}_2)",
            (G.from_real(a_1) * e_1 + G.from_real(a_2) * e_2)
            * (G.from_real(b_1) * e_1 + G.from_real(b_2) * e_2),
            r"each vector in coordinates",
        ),
        (
            r"(a_1 * \vec{\mathbf{e}}_1) * (b_1 * \vec{\mathbf{e}}_1) +"
            r" (a_1 * \vec{\mathbf{e}}_1) * (b_2 * \vec{\mathbf{e}}_2)"
            r" + (a_2 * \vec{\mathbf{e}}_2) * (b_1 * \vec{\mathbf{e}}_1) +"
            r" (a_2 * \vec{\mathbf{e}}_2) * (b_2 * \vec{\mathbf{e}}_2)",
            (G.from_real(a_1) * e_1) * (G.from_real(b_1) * e_1)
            + (G.from_real(a_1) * e_1) * (G.from_real(b_2) * e_2)
            + (G.from_real(a_2) * e_2) * (G.from_real(b_1) * e_1)
            + (G.from_real(a_2) * e_2) * (G.from_real(b_2) * e_2),
            r"the product distributes over a sum",
        ),
        (
            r"a_1 * b_1 * (\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_1) + a_1"
            r" * b_2 * (\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2)"
            r" + a_2 * b_1 * (\vec{\mathbf{e}}_2 * \vec{\mathbf{e}}_1) +"
            r" a_2 * b_2 * (\vec{\mathbf{e}}_2 * \vec{\mathbf{e}}_2)",
            G.from_real(a_1 * b_1) * (e_1 * e_1)
            + G.from_real(a_1 * b_2) * (e_1 * e_2)
            + G.from_real(a_2 * b_1) * (e_2 * e_1)
            + G.from_real(a_2 * b_2) * (e_2 * e_2),
            r"numbers move to the front",
        ),
        (
            r"a_1 * b_1 * 1 + a_1 * b_2 * (\vec{\mathbf{e}}_1 *"
            r" \vec{\mathbf{e}}_2)"
            r" - a_2 * b_1 * (\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2) +"
            r" a_2 * b_2 * 1",
            G.from_real(a_1 * b_1)
            + G.from_real(a_1 * b_2) * (e_1 * e_2)
            - G.from_real(a_2 * b_1) * (e_1 * e_2)
            + G.from_real(a_2 * b_2),
            r"the rules for $\vec{\mathbf{e}}_1$ and $\vec{\mathbf{e}}_2$",
        ),
        (
            r"(a_1 * b_1 + a_2 * b_2) + (a_1 * b_2 - a_2 * b_1) *"
            r" \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2",
            G.from_real(a_1 * b_1 + a_2 * b_2)
            + G.from_real(a_1 * b_2 - a_2 * b_1) * (e_1 * e_2),
            r"collect the numbers, and collect the areas",
        ),
    )


def wedge_in_coordinates(*, a: Vector, b: Vector) -> None:
    """The wedge of two vectors, from Hestenes' definition."""
    a_general: G = G.from_blade_dict(a.to_blade_dict())
    b_general: G = G.from_blade_dict(b.to_blade_dict())
    a_1: Real = coordinate_1(a)
    b_1: Real = coordinate_1(b)
    a_2: Real = coordinate_2(a)
    b_2: Real = coordinate_2(b)
    # twin: GacalcProofs.Gn.Dim2.outer_vec_coords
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
            r"\langle (a_1 * b_1 + a_2 * b_2)"
            r" + (a_1 * b_2 - a_2 * b_1) * \vec{\mathbf{e}}_1 *"
            r" \vec{\mathbf{e}}_2 \rangle_2",
            (
                G.from_real(a_1 * b_1 + a_2 * b_2)
                + G.from_real(a_1 * b_2 - a_2 * b_1) * (e_1 * e_2)
            ).r_vector_part(2),
            r"the product in coordinates",
        ),
        (
            r"(a_1 * b_2 - a_2 * b_1) * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2",
            G.from_real(a_1 * b_2 - a_2 * b_1) * (e_1 * e_2),
            r"keep grade $2$, drop the number",
        ),
    )


def dot_in_coordinates(*, a: Vector, b: Vector) -> None:
    """The dot of two vectors, from Hestenes' definition."""
    a_general: G = G.from_blade_dict(a.to_blade_dict())
    b_general: G = G.from_blade_dict(b.to_blade_dict())
    a_1: Real = coordinate_1(a)
    b_1: Real = coordinate_1(b)
    a_2: Real = coordinate_2(a)
    b_2: Real = coordinate_2(b)
    # twin: GacalcProofs.Gn.Dim2.inner_vec_coords
    # twin: GacalcProofs.Gn.Dim2.scalarProduct_coords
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
            r"\langle (a_1 * b_1 + a_2 * b_2)"
            r" + (a_1 * b_2 - a_2 * b_1) * \vec{\mathbf{e}}_1 *"
            r" \vec{\mathbf{e}}_2 \rangle_0",
            (
                G.from_real(a_1 * b_1 + a_2 * b_2)
                + G.from_real(a_1 * b_2 - a_2 * b_1) * (e_1 * e_2)
            ).r_vector_part(0),
            r"the product in coordinates",
        ),
        (
            r"a_1 * b_1 + a_2 * b_2",
            a_1 * b_1 + a_2 * b_2,
            r"keep the number, drop the area",
        ),
    )


def size_in_coordinates(*, C: G) -> None:
    """The size of any element, from its definition."""
    c_0: Real = C.r_vector_part(0).scalar_part()
    c_1: Real = C.coefficient(G.e_1)
    c_2: Real = C.coefficient(G.e_2)
    c_12: Real = C.coefficient(G.e_12)
    # twin: GacalcProofs.Gn.Dim2.magnitudeSquared_coords
    show_proof(
        r"|C|^2",
        C.magnitude_squared(),
        (
            r"\langle \tilde{C} * C \rangle_0",
            (C.reverse() * C).r_vector_part(0),
            r"the definition",
        ),
        (
            r"c_0 * c_0 + (c_1 * \vec{\mathbf{e}}_1) * (c_1 *"
            r" \vec{\mathbf{e}}_1) + (c_2 * \vec{\mathbf{e}}_2) * (c_2 *"
            r" \vec{\mathbf{e}}_2)"
            r" + (-c_{12} * I) * (c_{12} * I)",
            G.from_real(c_0 * c_0)
            + (G.from_real(c_1) * e_1) * (G.from_real(c_1) * e_1)
            + (G.from_real(c_2) * e_2) * (G.from_real(c_2) * e_2)
            + (G.from_real(-c_12) * (e_1 * e_2)) * (G.from_real(c_12) * (e_1 * e_2)),
            r"only a piece times itself is a number",
        ),
        (
            r"c_0^2 + c_1^2 + c_2^2 + c_{12}^2",
            c_0**2 + c_1**2 + c_2**2 + c_12**2,
            r"$\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_1 ="
            r" \vec{\mathbf{e}}_2 * \vec{\mathbf{e}}_2 = 1$ and $I * I ="
            r" -1$",
        ),
    )


def vector_times_itself(*, a: Vector) -> None:
    """A vector times itself is its length squared."""
    a_1: Real = coordinate_1(a)
    a_2: Real = coordinate_2(a)
    # twin: GacalcProofs.G2.mul_vec_self
    show_proof(
        r"\vec{\mathbf{a}} * \vec{\mathbf{a}}",
        a * a,
        (
            r"(a_1 * a_1 + a_2 * a_2) + (a_1 * a_2 - a_2 * a_1) *"
            r" \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2",
            G.from_real(a_1 * a_1 + a_2 * a_2)
            + G.from_real(a_1 * a_2 - a_2 * a_1) * (e_1 * e_2),
            r"the product in coordinates, with $\vec{\mathbf{b}} ="
            r" \vec{\mathbf{a}}$",
        ),
        (
            r"a_1^2 + a_2^2",
            a_1**2 + a_2**2,
            r"$a_1 * a_2 = a_2 * a_1$, so the area is $0$",
        ),
        (r"|\vec{\mathbf{a}}|^2", a.magnitude_squared(), r"Pythagoras"),
    )


def vector_times_its_inverse(*, a: Vector) -> None:
    """A vector times its inverse is one."""
    # twin: GacalcProofs.Gn.mul_inverse_vec
    # twin: GacalcProofs.Gn.inverse_vec
    show_proof(
        r"\vec{\mathbf{a}} * \vec{\mathbf{a}}^{-1}",
        a * a.inverse(),
        (
            r"\vec{\mathbf{a}} * \left(\frac{1}{|\vec{\mathbf{a}}|^2} *"
            r" \tilde{\vec{\mathbf{a}}}\right)",
            a * (G.from_real(1 / a.magnitude_squared()) * a.reverse()),
            r"the definition of the inverse",
        ),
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
            r"\frac{1}{|\vec{\mathbf{a}}|^2} * |\vec{\mathbf{a}}|^2",
            (1 / a.magnitude_squared()) * a.magnitude_squared(),
            r"$\vec{\mathbf{a}} * \vec{\mathbf{a}} ="
            r" |\vec{\mathbf{a}}|^2$, above",
        ),
        (r"1", 1, r"a number over itself, and $\vec{\mathbf{a}}$ is not zero"),
    )


def projection_plus_rejection(*, x: Vector, a: Vector) -> None:
    """The projection and the rejection add back to ``x``."""
    # twin: GacalcProofs.Gn.project_add_reject
    show_proof(
        r"(\vec{\mathbf{x}} \cdot \vec{\mathbf{a}}) *"
        r" \vec{\mathbf{a}}^{-1} + (\vec{\mathbf{x}} \wedge"
        r" \vec{\mathbf{a}}) * \vec{\mathbf{a}}^{-1}",
        x.dot(a) * a.inverse() + (x ^ a) * a.inverse(),
        (
            r"(\vec{\mathbf{x}} \cdot \vec{\mathbf{a}} + \vec{\mathbf{x}}"
            r" \wedge \vec{\mathbf{a}}) * \vec{\mathbf{a}}^{-1}",
            (x.dot(a) + (x ^ a)) * a.inverse(),
            r"the product distributes over a sum",
        ),
        (
            r"(\vec{\mathbf{x}} * \vec{\mathbf{a}}) * \vec{\mathbf{a}}^{-1}",
            (x * a) * a.inverse(),
            r"the dot plus the wedge is the product",
        ),
        (
            r"\vec{\mathbf{x}} * (\vec{\mathbf{a}} * \vec{\mathbf{a}}^{-1})",
            x * (a * a.inverse()),
            r"grouping does not matter",
        ),
        (r"\vec{\mathbf{x}}", x, r"$\vec{\mathbf{a}} * \vec{\mathbf{a}}^{-1} = 1$"),
    )


def dot_keeps_the_part_along(*, x: Vector, a: Vector) -> None:
    """The dot with ``a`` keeps the part of ``x`` along ``a``."""
    x_along: Vector = project(onto=a)(x)
    x_across: Vector = reject(away_from=a)(x)
    # twin: GacalcProofs.G2.project_line_add
    show_proof(
        r"(\vec{\mathbf{x}} \cdot \vec{\mathbf{a}}) * \vec{\mathbf{a}}^{-1}",
        x.dot(a) * a.inverse(),
        (
            r"((\vec{\mathbf{p}} + \vec{\mathbf{r}}) \cdot"
            r" \vec{\mathbf{a}}) * \vec{\mathbf{a}}^{-1}",
            (x_along + x_across).dot(a) * a.inverse(),
            r"$\vec{\mathbf{x}}$ is the sum of its two parts",
        ),
        (
            r"(\vec{\mathbf{p}} \cdot \vec{\mathbf{a}} + \vec{\mathbf{r}}"
            r" \cdot \vec{\mathbf{a}}) * \vec{\mathbf{a}}^{-1}",
            (x_along.dot(a) + x_across.dot(a)) * a.inverse(),
            r"the dot distributes over a sum",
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
            r"\vec{\mathbf{p}} * (\vec{\mathbf{a}} * \vec{\mathbf{a}}^{-1})",
            x_along * (a * a.inverse()),
            r"grouping does not matter",
        ),
        (
            r"\vec{\mathbf{p}}",
            x_along,
            r"$\vec{\mathbf{a}} * \vec{\mathbf{a}}^{-1} = 1$",
        ),
    )


def wedge_keeps_the_part_across(*, x: Vector, a: Vector) -> None:
    """The wedge with ``a`` keeps the part of ``x`` across ``a``."""
    x_along: Vector = project(onto=a)(x)
    x_across: Vector = reject(away_from=a)(x)
    # twin: GacalcProofs.G2.reject_line_add
    show_proof(
        r"(\vec{\mathbf{x}} \wedge \vec{\mathbf{a}}) *"
        r" \vec{\mathbf{a}}^{-1}",
        (x ^ a) * a.inverse(),
        (
            r"((\vec{\mathbf{p}} + \vec{\mathbf{r}}) \wedge"
            r" \vec{\mathbf{a}}) * \vec{\mathbf{a}}^{-1}",
            ((x_along + x_across) ^ a) * a.inverse(),
            r"$\vec{\mathbf{x}}$ is the sum of its two parts",
        ),
        (
            r"(\vec{\mathbf{p}} \wedge \vec{\mathbf{a}} + \vec{\mathbf{r}}"
            r" \wedge \vec{\mathbf{a}}) * \vec{\mathbf{a}}^{-1}",
            ((x_along ^ a) + (x_across ^ a)) * a.inverse(),
            r"the wedge distributes over a sum",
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
            r"\vec{\mathbf{r}} * (\vec{\mathbf{a}} * \vec{\mathbf{a}}^{-1})",
            x_across * (a * a.inverse()),
            r"grouping does not matter",
        ),
        (
            r"\vec{\mathbf{r}}",
            x_across,
            r"$\vec{\mathbf{a}} * \vec{\mathbf{a}}^{-1} = 1$",
        ),
    )


def projection_in_coordinates(*, x: Vector, a: Vector) -> None:
    """The projection, from its formula to coordinates."""
    x_coordinate_1: Real = coordinate_1(x)
    a_1: Real = coordinate_1(a)
    x_coordinate_2: Real = coordinate_2(x)
    a_2: Real = coordinate_2(a)
    # twin: GacalcProofs.Gn.project_vec
    # twin: GacalcProofs.Gn.Dim2.project_coords
    show_proof(
        r"(\vec{\mathbf{x}} \cdot \vec{\mathbf{a}}) * \vec{\mathbf{a}}^{-1}",
        x.dot(a) * a.inverse(),
        (
            r"(\vec{\mathbf{x}} \cdot \vec{\mathbf{a}}) *"
            r" \left(\frac{1}{|\vec{\mathbf{a}}|^2} *"
            r" \vec{\mathbf{a}}\right)",
            x.dot(a) * (G.from_real(1 / a.magnitude_squared()) * a),
            r"the inverse of a vector",
        ),
        (
            r"\frac{\vec{\mathbf{x}} \cdot"
            r" \vec{\mathbf{a}}}{|\vec{\mathbf{a}}|^2} * \vec{\mathbf{a}}",
            G.from_real(x.dot(a).scalar_part() / a.magnitude_squared()) * a,
            r"two numbers in front make one",
        ),
        (
            r"\frac{x_1 * a_1 + x_2 * a_2}{a_1^2 + a_2^2} * (a_1 *"
            r" \vec{\mathbf{e}}_1 + a_2 * \vec{\mathbf{e}}_2)",
            G.from_real(
                (x_coordinate_1 * a_1 + x_coordinate_2 * a_2) / (a_1**2 + a_2**2)
            )
            * (G.from_real(a_1) * e_1 + G.from_real(a_2) * e_2),
            r"everything in coordinates",
        ),
    )


def rejection_in_coordinates(*, x: Vector, a: Vector) -> None:
    """The rejection, from its formula to coordinates."""
    x_coordinate_1: Real = coordinate_1(x)
    a_2: Real = coordinate_2(a)
    x_coordinate_2: Real = coordinate_2(x)
    a_1: Real = coordinate_1(a)
    # twin: GacalcProofs.Gn.Dim2.reject_coords
    show_proof(
        r"(\vec{\mathbf{x}} \wedge \vec{\mathbf{a}}) *"
        r" \vec{\mathbf{a}}^{-1}",
        (x ^ a) * a.inverse(),
        (
            r"((x_1 * a_2 - x_2 * a_1) * I) *"
            r" \left(\frac{1}{|\vec{\mathbf{a}}|^2} *"
            r" \vec{\mathbf{a}}\right)",
            (G.from_real(x_coordinate_1 * a_2 - x_coordinate_2 * a_1) * e_12)
            * (G.from_real(1 / a.magnitude_squared()) * a),
            r"the wedge in coordinates, and the inverse",
        ),
        (
            r"\frac{x_1 * a_2 - x_2 * a_1}{|\vec{\mathbf{a}}|^2} * (I *"
            r" \vec{\mathbf{a}})",
            G.from_real(
                (x_coordinate_1 * a_2 - x_coordinate_2 * a_1) / a.magnitude_squared()
            )
            * (e_12 * a),
            r"numbers move to the front",
        ),
        (
            r"\frac{x_1 * a_2 - x_2 * a_1}{a_1^2 + a_2^2} * (a_2 *"
            r" \vec{\mathbf{e}}_1 - a_1 * \vec{\mathbf{e}}_2)",
            G.from_real(
                (x_coordinate_1 * a_2 - x_coordinate_2 * a_1) / (a_1**2 + a_2**2)
            )
            * (G.from_real(a_2) * e_1 - G.from_real(a_1) * e_2),
            r"$I * \vec{\mathbf{e}}_1 = -\vec{\mathbf{e}}_2$ and $I *"
            r" \vec{\mathbf{e}}_2 = \vec{\mathbf{e}}_1$",
        ),
    )


def swapping_perpendicular_factors(
    *, x: Vector, u: Vector, v: Vector, b: Vector
) -> None:
    """Swapping two perpendicular neighbors changes the sign."""
    # twin: GacalcProofs.G2.swap_adjacent
    show_proof(
        r"\vec{\mathbf{x}} * (\vec{\mathbf{u}} * \vec{\mathbf{v}}) *"
        r" \vec{\mathbf{b}}",
        x * (u * v) * b,
        (
            r"\vec{\mathbf{x}} * (\vec{\mathbf{u}} \cdot \vec{\mathbf{v}}"
            r" + \vec{\mathbf{u}} \wedge \vec{\mathbf{v}}) *"
            r" \vec{\mathbf{b}}",
            x * (u.dot(v) + (u ^ v)) * b,
            r"the product is the dot plus the wedge",
        ),
        (
            r"\vec{\mathbf{x}} * (\vec{\mathbf{u}} \wedge"
            r" \vec{\mathbf{v}}) * \vec{\mathbf{b}}",
            x * (u ^ v) * b,
            r"perpendicular, so the dot is $0$",
        ),
        (
            r"-1 * (\vec{\mathbf{x}} * (\vec{\mathbf{v}} \wedge"
            r" \vec{\mathbf{u}}) * \vec{\mathbf{b}})",
            -1 * (x * (v ^ u) * b),
            r"swapping flips the sign of the wedge",
        ),
        (
            r"-1 * (\vec{\mathbf{x}} * (\vec{\mathbf{v}} *"
            r" \vec{\mathbf{u}}) * \vec{\mathbf{b}})",
            -1 * (x * (v * u) * b),
            r"the dot is $0$, so the wedge is the product",
        ),
    )


def first_factor_times_the_plane(*, u: Vector, v: Vector) -> None:
    """``u`` times ``u * v`` is a multiple of ``v``."""
    # twin: GacalcProofs.G2.left_mul_mul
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
            r"a vector times itself is its length squared",
        ),
    )


def second_factor_times_the_plane(*, v: Vector, u: Vector) -> None:
    """``v`` times ``u * v`` is a multiple of ``u``."""
    # twin: GacalcProofs.G2.right_mul_mul
    show_proof(
        r"\vec{\mathbf{v}} * (\vec{\mathbf{u}} * \vec{\mathbf{v}})",
        v * (u * v),
        (
            r"-1 * \vec{\mathbf{v}} * (\vec{\mathbf{v}} * \vec{\mathbf{u}})",
            -1 * (v * (v * u)),
            r"swap $\vec{\mathbf{u}}$ and $\vec{\mathbf{v}}$",
        ),
        (
            r"-1 * (\vec{\mathbf{v}} * \vec{\mathbf{v}}) * \vec{\mathbf{u}}",
            -1 * ((v * v) * u),
            r"grouping does not matter",
        ),
        (
            r"-|\vec{\mathbf{v}}|^2 * \vec{\mathbf{u}}",
            G.from_real(-v.magnitude_squared()) * u,
            r"a vector times itself is its length squared",
        ),
    )


def projection_onto_the_whole_plane(*, x: Vector, B: Bivector) -> None:
    """The projection onto the whole plane changes nothing."""
    # twin: GacalcProofs.G2.project_bivector_eq_self
    show_proof(
        r"(\vec{\mathbf{x}} \cdot B) * B^{-1}",
        x.dot(B) * B.inverse(),
        (
            r"(\vec{\mathbf{x}} * B) * B^{-1}",
            (x * B) * B.inverse(),
            r"the product is all dot",
        ),
        (
            r"\vec{\mathbf{x}} * (B * B^{-1})",
            x * (B * B.inverse()),
            r"grouping does not matter",
        ),
        (r"\vec{\mathbf{x}}", x, r"$B * B^{-1} = 1$"),
    )


def reflection_keeps_one_part_and_flips_the_other(*, a: Vector, x: Vector) -> None:
    """``a * x / a`` keeps ``p`` and flips ``r``."""
    x_along: Vector = project(onto=a)(x)
    x_across: Vector = reject(away_from=a)(x)
    # twin: GacalcProofs.Gn.sandwich_vec
    show_proof(
        r"\vec{\mathbf{a}} * \vec{\mathbf{x}} * \vec{\mathbf{a}}^{-1}",
        a * x * a.inverse(),
        (
            r"\vec{\mathbf{a}} * (\vec{\mathbf{p}} + \vec{\mathbf{r}}) *"
            r" \vec{\mathbf{a}}^{-1}",
            a * (x_along + x_across) * a.inverse(),
            r"$\vec{\mathbf{x}}$ is the sum of its two parts",
        ),
        (
            r"(\vec{\mathbf{a}} * \vec{\mathbf{p}} + \vec{\mathbf{a}} *"
            r" \vec{\mathbf{r}}) * \vec{\mathbf{a}}^{-1}",
            (a * x_along + a * x_across) * a.inverse(),
            r"the product distributes over a sum",
        ),
        (
            r"(\vec{\mathbf{p}} * \vec{\mathbf{a}} - \vec{\mathbf{r}} *"
            r" \vec{\mathbf{a}}) * \vec{\mathbf{a}}^{-1}",
            (x_along * a - x_across * a) * a.inverse(),
            r"$\vec{\mathbf{p}}$ passes $\vec{\mathbf{a}}$;"
            r" $\vec{\mathbf{r}}$ swaps with a minus",
        ),
        (
            r"(\vec{\mathbf{p}} - \vec{\mathbf{r}}) * (\vec{\mathbf{a}} *"
            r" \vec{\mathbf{a}}^{-1})",
            (x_along - x_across) * (a * a.inverse()),
            r"take $\vec{\mathbf{a}}$ out on the right, and regroup",
        ),
        (
            r"\vec{\mathbf{p}} - \vec{\mathbf{r}}",
            x_along - x_across,
            r"$\vec{\mathbf{a}} * \vec{\mathbf{a}}^{-1} = 1$",
        ),
    )


def reflection_in_coordinates(*, a: Vector, x: Vector) -> None:
    """The reflection, in coordinates."""
    x_along: Vector = project(onto=a)(x)
    x_across: Vector = reject(away_from=a)(x)
    x_coordinate_1: Real = coordinate_1(x)
    a_1: Real = coordinate_1(a)
    x_coordinate_2: Real = coordinate_2(x)
    a_2: Real = coordinate_2(a)
    # twin: GacalcProofs.Gn.reflect_vec
    # twin: GacalcProofs.Gn.Dim2.reflect_coords
    show_proof(
        r"\vec{\mathbf{p}} - \vec{\mathbf{r}}",
        x_along - x_across,
        (
            r"\vec{\mathbf{p}} - (\vec{\mathbf{x}} - \vec{\mathbf{p}})",
            x_along - (x - x_along),
            r"the rejection is the rest of $\vec{\mathbf{x}}$",
        ),
        (r"2 * \vec{\mathbf{p}} - \vec{\mathbf{x}}", 2 * x_along - x, r"collect"),
        (
            r"2 * \frac{x_1 * a_1 + x_2 * a_2}{a_1^2 + a_2^2}"
            r" * (a_1 * \vec{\mathbf{e}}_1 + a_2 * \vec{\mathbf{e}}_2) -"
            r" (x_1 * \vec{\mathbf{e}}_1 + x_2 * \vec{\mathbf{e}}_2)",
            G.from_real(
                2 * (x_coordinate_1 * a_1 + x_coordinate_2 * a_2) / (a_1**2 + a_2**2)
            )
            * (G.from_real(a_1) * e_1 + G.from_real(a_2) * e_2)
            - (G.from_real(x_coordinate_1) * e_1 + G.from_real(x_coordinate_2) * e_2),
            r"the projection in coordinates",
        ),
    )


def sandwich_keeps_the_product(*, W: Versor, x: Vector, b: Vector) -> None:
    """Turning both vectors does not change their product."""
    # twin: GacalcProofs.G2.sandwich_preserves_scalarProduct
    # twin: GacalcProofs.G2.sandwich_preserves_wedge
    show_proof(
        r"(W * \vec{\mathbf{x}} * W^{-1}) * (W * \vec{\mathbf{b}} * W^{-1})",
        (W * x * W.inverse()) * (W * b * W.inverse()),
        (
            r"W * \vec{\mathbf{x}} * (W^{-1} * W) * \vec{\mathbf{b}} * W^{-1}",
            W * x * (W.inverse() * W) * b * W.inverse(),
            r"grouping does not matter",
        ),
        (
            r"W * (\vec{\mathbf{x}} * \vec{\mathbf{b}}) * W^{-1}",
            W * (x * b) * W.inverse(),
            r"$W^{-1} * W = 1$",
        ),
        (
            r"(\vec{\mathbf{x}} * \vec{\mathbf{b}}) * (W * W^{-1})",
            (x * b) * (W * W.inverse()),
            r"two numbers plus areas commute, as complex numbers do",
        ),
        (r"\vec{\mathbf{x}} * \vec{\mathbf{b}}", x * b, r"$W * W^{-1} = 1$"),
    )


def dual_in_coordinates(*, a: Vector) -> None:
    """The dual of a vector, in coordinates."""
    I_inverse: Bivector = e_12.inverse()
    a_1: Real = coordinate_1(a)
    a_2: Real = coordinate_2(a)
    # twin: GacalcProofs.Gn.Dim2.dual_coords
    show_proof(
        r"\vec{\mathbf{a}} * I^{-1}",
        a * I_inverse,
        (
            r"-1 * (\vec{\mathbf{a}} * I)",
            -1 * (a * e_12),
            r"$I * I = -1$, so $I^{-1} = -I$",
        ),
        (
            r"-1 * (a_1 * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_1 *"
            r" \vec{\mathbf{e}}_2 + a_2 * \vec{\mathbf{e}}_2 *"
            r" \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2)",
            -1
            * (
                G.from_real(a_1) * (e_1 * e_1 * e_2)
                + G.from_real(a_2) * (e_2 * e_1 * e_2)
            ),
            r"$\vec{\mathbf{a}}$ in coordinates, and distribute",
        ),
        (
            r"-1 * (a_1 * \vec{\mathbf{e}}_2 - a_2 * \vec{\mathbf{e}}_1)",
            -1 * (G.from_real(a_1) * e_2 - G.from_real(a_2) * e_1),
            r"$\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_1 = 1$; swap once,"
            r" then $\vec{\mathbf{e}}_2 * \vec{\mathbf{e}}_2 = 1$",
        ),
        (
            r"a_2 * \vec{\mathbf{e}}_1 - a_1 * \vec{\mathbf{e}}_2",
            G.from_real(a_2) * e_1 - G.from_real(a_1) * e_2,
            r"multiply by $-1$",
        ),
    )


def dual_is_perpendicular(*, a: Vector) -> None:
    """A vector and its dual are perpendicular."""
    I_inverse: Bivector = e_12.inverse()
    a_dual: Vector = a * I_inverse
    show_proof(
        r"\vec{\mathbf{a}} \cdot (\vec{\mathbf{a}} * I^{-1})",
        a.dot(a_dual),
        (
            r"\langle \vec{\mathbf{a}} * (\vec{\mathbf{a}} * I^{-1}) \rangle_0",
            (a * (a * I_inverse)).r_vector_part(0),
            r"the dot of two vectors is the grade $0$ part of their product",
        ),
        (
            r"\langle (\vec{\mathbf{a}} * \vec{\mathbf{a}}) * I^{-1} \rangle_0",
            ((a * a) * I_inverse).r_vector_part(0),
            r"grouping does not matter",
        ),
        (
            r"\langle |\vec{\mathbf{a}}|^2 * I^{-1} \rangle_0",
            (G.from_real(a.magnitude_squared()) * I_inverse).r_vector_part(0),
            r"a vector times itself is its length squared",
        ),
        (r"0", 0, r"a number times an area is all area: it has no grade $0$ part"),
    )
