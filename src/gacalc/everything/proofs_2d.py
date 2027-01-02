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
from gacalc.everything.operations_2d import coordinate_1, coordinate_2, project, reject
from gacalc.g2 import G, Vector, e_1, e_2, e_12
from gacalc.nbdisplay import show_proof

__all__: list[str] = [
    "dot_keeps_the_part_along",
    "projection_in_coordinates",
    "projection_plus_rejection",
    "rejection_in_coordinates",
    "wedge_keeps_the_part_across",
]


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
