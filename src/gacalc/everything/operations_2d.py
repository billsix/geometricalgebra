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

"""The functions of ``notebooks/everything-in-2d.py``, each built from the ones before.

They are the notebook's own derivations, kept apart from gacalc's methods of the same
names so that the notebook can compare the two: ``project(onto=a)(x)`` here turns ``a``
to ``e_1``, projects there and turns back, and ``Vector.project(onto=a)(x)`` is the
library's.
"""

from collections.abc import Callable

import sympy

from gacalc.base import Real
from gacalc.functions import (
    ROTATION_NAME,
    ComposableFunction,
    InvertibleFunction,
    Linearity,
    compose,
    function_label,
    inverse,
)
from gacalc.g2 import Bivector, G, Vector, e_1, e_2
from gacalc.nbdisplay import at_values
from gacalc.transforms import coordinate_along

__all__: list[str] = [
    "by_areas",
    "by_peeling",
    "by_reciprocal_frame",
    "by_triangle",
    "coordinate_1",
    "coordinate_2",
    "dot_by_grades",
    "frame_map",
    "invertible_frame_map",
    "is_parallel",
    "is_perpendicular",
    "matrix_of_columns",
    "output_at_of",
    "output_number_of",
    "project",
    "project_onto_e_1",
    "project_onto_e_2",
    "ratio",
    "read_coordinate",
    "reflect",
    "reject",
    "reject_from_e_1",
    "reject_from_e_2",
    "rotate_90_degrees",
    "rotation_by",
    "rotation_from_e_1",
    "rotation_from_to",
    "rotation_to_b_turned",
    "rotation_to_e_1",
    "shear",
    "square",
    "wedge_by_grades",
]


def output_at_of(
    f: InvertibleFunction[Vector], values: list[tuple[sympy.Symbol, Real]]
) -> Callable[[Real], float]:
    """The function from an input's number to the output's, with ``values`` in ``f``."""

    def output_at(x_value: Real) -> float:
        output: Vector = at_values(f(G.from_real(x_value) * e_1), values)
        return float(output.coefficient(e_1))

    return output_at


def output_number_of(
    f: InvertibleFunction[Vector], values: list[tuple[sympy.Symbol, Real]]
) -> Callable[[int], sympy.Expr]:
    """``output_at_of``, with each output as a sympy number, for a figure's labels."""
    return lambda input_number: sympy.sympify(output_at_of(f, values)(input_number))


project_onto_e_1: ComposableFunction[Vector] = ComposableFunction(
    lambda x: G.from_real(x.coefficient(e_1)) * e_1,
    latex_repr=function_label(r"\operatorname{proj}", [r"\vec{\mathbf{e}}_1"]),
    linearity=Linearity.LINEAR,
)


reject_from_e_1: ComposableFunction[Vector] = ComposableFunction(
    lambda x: x - project_onto_e_1(x),
    latex_repr=function_label(r"\operatorname{rej}", [r"\vec{\mathbf{e}}_1"]),
    linearity=Linearity.LINEAR,
)


project_onto_e_2: ComposableFunction[Vector] = ComposableFunction(
    lambda x: reject_from_e_1(x),
    latex_repr=function_label(r"\operatorname{proj}", [r"\vec{\mathbf{e}}_2"]),
    linearity=Linearity.LINEAR,
)


reject_from_e_2: ComposableFunction[Vector] = ComposableFunction(
    lambda x: project_onto_e_1(x),
    latex_repr=function_label(r"\operatorname{rej}", [r"\vec{\mathbf{e}}_2"]),
    linearity=Linearity.LINEAR,
)


def coordinate_1(x: Vector) -> Real:
    """The coordinate of ``x`` along ``e_1``, read off its projection."""
    return coordinate_along(project_onto_e_1(x), along=e_1)


def coordinate_2(x: Vector) -> Real:
    """The coordinate of ``x`` along ``e_2``, read off its projection."""
    return coordinate_along(project_onto_e_2(x), along=e_2)


def rotate_90_degrees() -> InvertibleFunction[Vector]:
    """The quarter turn: ``e_1`` goes to ``e_2``, and ``e_2`` to ``-e_1``."""
    return InvertibleFunction(
        func=lambda x: (
            G.from_real(coordinate_1(x)) * e_2 - G.from_real(coordinate_2(x)) * e_1
        ),
        latex_repr=function_label(ROTATION_NAME, [r"\pi/2"]),
        inverse=lambda x: (
            G.from_real(coordinate_2(x)) * e_1 - G.from_real(coordinate_1(x)) * e_2
        ),
        latex_repr_inv=function_label(ROTATION_NAME, [r"\pi/2"], inverse=True),
        linearity=Linearity.LINEAR,
    )


def square(vector: Vector) -> Vector:
    """The vector whose coordinate along ``e_1`` is the square of ``vector``'s."""
    number: Real = coordinate_1(vector)
    return G.from_real(number * number) * e_1


def rotation_from_e_1(a: Vector) -> InvertibleFunction[Vector]:
    """The rotation that takes the direction of ``e_1`` to that of ``a``."""

    def turn(to: Vector, x: Vector) -> Vector:
        # factored under the root, so that a turned vector shows the length it had
        length: Real = sympy.sqrt(
            sympy.factor(sympy.simplify(sympy.sympify(to.magnitude_squared())))
        )
        return (
            G.from_real(coordinate_1(x) / length) * to
            + G.from_real(coordinate_2(x) / length) * rotate_90_degrees()(to)
        ).simplified()

    a_negated: Vector = project_onto_e_1(a) - reject_from_e_1(a)
    constants: list[str] = [r"\vec{\mathbf{e}}_1"]
    superscript: str = a._repr_latex_().strip("$")
    return InvertibleFunction(
        func=lambda x: turn(to=a, x=x),
        latex_repr=function_label(ROTATION_NAME, constants, superscript=superscript),
        inverse=lambda x: turn(to=a_negated, x=x),
        latex_repr_inv=function_label(
            ROTATION_NAME, constants, superscript=superscript, inverse=True
        ),
        linearity=Linearity.LINEAR,
    )


def rotation_by(theta: Real) -> InvertibleFunction[Vector]:
    """The rotation by the angle ``theta``."""
    R: InvertibleFunction[Vector] = rotation_from_e_1(
        G.from_real(sympy.cos(theta)) * e_1 + G.from_real(sympy.sin(theta)) * e_2
    )
    return InvertibleFunction(
        func=lambda x: R(x),
        latex_repr=function_label(ROTATION_NAME, [sympy.latex(theta)]),
        inverse=lambda x: inverse(R)(x),
        latex_repr_inv=function_label(
            ROTATION_NAME, [sympy.latex(theta)], inverse=True
        ),
        linearity=Linearity.LINEAR,
    )


def rotation_to_e_1(a: Vector) -> InvertibleFunction[Vector]:
    """The rotation that takes the direction of ``a`` to that of ``e_1``."""
    R: InvertibleFunction[Vector] = rotation_from_e_1(a)
    constants: list[str] = [a._repr_latex_().strip("$")]
    superscript: str = r"\vec{\mathbf{e}}_1"
    return InvertibleFunction(
        func=inverse(R),
        latex_repr=function_label(ROTATION_NAME, constants, superscript=superscript),
        inverse=R,
        latex_repr_inv=function_label(
            ROTATION_NAME, constants, superscript=superscript, inverse=True
        ),
        linearity=Linearity.LINEAR,
    )


def rotation_to_b_turned(a: Vector, b: Vector) -> InvertibleFunction[Vector]:
    """The rotation from ``e_1`` to ``b``, after both were turned by ``a``."""
    R: InvertibleFunction[Vector] = rotation_from_e_1(rotation_to_e_1(a)(b))
    constants: list[str] = [r"\vec{\mathbf{e}}_1"]
    superscript: str = r"\vec{\mathbf{b}}'"
    return InvertibleFunction(
        func=R,
        latex_repr=function_label(ROTATION_NAME, constants, superscript=superscript),
        inverse=inverse(R),
        latex_repr_inv=function_label(
            ROTATION_NAME, constants, superscript=superscript, inverse=True
        ),
        linearity=Linearity.LINEAR,
    )


def rotation_from_to(
    from_vector: Vector, to_vector: Vector
) -> InvertibleFunction[Vector]:
    """The rotation from one vector's direction to another's, through ``e_1``."""
    return compose(
        [
            inverse(rotation_to_e_1(from_vector)),
            rotation_to_b_turned(from_vector, to_vector),
            rotation_to_e_1(from_vector),
        ]
    )


def project(onto: Vector) -> ComposableFunction[Vector]:
    """Projection onto ``onto``: turn to ``e_1``, project there, and turn back."""
    R: InvertibleFunction[Vector] = rotation_from_e_1(onto)
    return ComposableFunction(
        lambda x: R(project_onto_e_1(inverse(R)(x))),
        latex_repr=function_label(
            r"\operatorname{proj}", [onto._repr_latex_().strip("$")]
        ),
        linearity=Linearity.LINEAR,
    )


def reject(away_from: Vector) -> ComposableFunction[Vector]:
    """Rejection from ``away_from``: turn to ``e_1``, reject there, and turn back."""
    R: InvertibleFunction[Vector] = rotation_from_e_1(away_from)
    return ComposableFunction(
        lambda x: R(reject_from_e_1(inverse(R)(x))),
        latex_repr=function_label(
            r"\operatorname{rej}", [away_from._repr_latex_().strip("$")]
        ),
        linearity=Linearity.LINEAR,
    )


def is_parallel(a: Vector, b: Vector) -> bool:
    """Whether ``b`` is parallel to ``a``: its rejection is zero."""
    return reject(away_from=a)(b).simplified() == Vector.zero()


def is_perpendicular(a: Vector, b: Vector) -> bool:
    """Whether ``b`` is perpendicular to ``a``: its projection is zero."""
    return project(onto=a)(b).simplified() == Vector.zero()


def reflect(across: Vector) -> InvertibleFunction[Vector]:
    """Reflection across ``across``: the projection minus the rejection."""
    label: str = function_label(
        r"\operatorname{ref}", [across._repr_latex_().strip("$")]
    )
    return InvertibleFunction(
        func=lambda x: (
            project(onto=across)(x) - reject(away_from=across)(x)
        ).simplified(),
        latex_repr=label,
        inverse=lambda x: (
            project(onto=across)(x) - reject(away_from=across)(x)
        ).simplified(),
        latex_repr_inv=label,
        linearity=Linearity.LINEAR,
    )


def wedge_by_grades(first: G, second: G) -> G:
    """Hestenes' definition of the wedge, equation 1.22, in the plane."""
    return sum(
        (
            G.from_blade_dict(
                (first.r_vector_part(r) * second.r_vector_part(s))
                .r_vector_part(r + s)
                .to_blade_dict()
            )
            for r in range(3)
            for s in range(3)
        ),
        start=G.zero(),
    )


def dot_by_grades(first: G, second: G) -> G:
    """Hestenes' definition of the dot, equation 1.21, in the plane."""
    return sum(
        (
            G.from_blade_dict(
                (first.r_vector_part(r) * second.r_vector_part(s))
                .r_vector_part(abs(r - s))
                .to_blade_dict()
            )
            for r in range(1, 3)
            for s in range(1, 3)
        ),
        start=G.zero(),
    )


def frame_map(a: Vector, b: Vector) -> ComposableFunction[Vector]:
    """The map that sends ``e_1`` to ``a`` and ``e_2`` to ``b``."""
    return ComposableFunction(
        lambda x: G.from_real(coordinate_1(x)) * a + G.from_real(coordinate_2(x)) * b,
        latex_repr="f",
        linearity=Linearity.LINEAR,
    )


def matrix_of_columns(first: Vector, second: Vector) -> sympy.Matrix:
    """The matrix whose columns are the two vectors."""
    return sympy.Matrix(
        [
            [coordinate_1(first), coordinate_1(second)],
            [coordinate_2(first), coordinate_2(second)],
        ]
    )


def shear(k: Real) -> InvertibleFunction[Vector]:
    """The shear by ``k``: each point slides sideways by ``k`` times its height."""
    return InvertibleFunction(
        func=lambda x: x + G.from_real(k * coordinate_2(x)) * e_1,
        latex_repr=function_label("H", [sympy.latex(k)]),
        inverse=lambda x: x - G.from_real(k * coordinate_2(x)) * e_1,
        latex_repr_inv=function_label("H", [sympy.latex(k)], inverse=True),
        linearity=Linearity.LINEAR,
    )


def read_coordinate(x: Vector, along: Vector, normal: Vector) -> Real:
    """The coordinate of ``x`` along ``along``, by a ``normal`` to the other."""
    return sympy.simplify(
        sympy.sympify(normal.dot(x).scalar_part() / normal.dot(along).scalar_part())
    )


def ratio(numerator: Bivector, denominator: Bivector) -> Real:
    """One area over another, as a number."""
    return sympy.simplify(
        sympy.sympify((numerator * denominator.inverse()).scalar_part())
    )


def by_peeling(a: Vector, b: Vector) -> Callable[[Vector], Vector]:
    """The frame's inverse, one coordinate at a time, from the last vector."""
    w: Vector = (b - project(onto=a)(b)).simplified()

    def coordinates(x: Vector) -> Vector:
        t: Real = read_coordinate(x, along=b, normal=w)
        s: Real = read_coordinate(x - G.from_real(t) * b, along=a, normal=a)
        return G.from_real(s) * e_1 + G.from_real(t) * e_2

    return coordinates


def by_reciprocal_frame(a: Vector, b: Vector) -> Callable[[Vector], Vector]:
    """The frame's inverse, by dotting with the reciprocal vectors."""
    A_inverse: Bivector = (a ^ b).inverse()
    a_1: Vector = b * A_inverse
    b_1: Vector = -1 * (a * A_inverse)
    return lambda x: (
        G.from_real(a_1.dot(x).scalar_part()) * e_1
        + G.from_real(b_1.dot(x).scalar_part()) * e_2
    )


def by_areas(a: Vector, b: Vector) -> Callable[[Vector], Vector]:
    """The frame's inverse, by ratios of areas."""
    return lambda x: (
        G.from_real(ratio(x ^ b, a ^ b)) * e_1 + G.from_real(ratio(a ^ x, a ^ b)) * e_2
    )


def by_triangle(a: Vector, b: Vector) -> Callable[[Vector], Vector]:
    """The frame's inverse, by turning the frame onto ``e_1`` first."""
    Q_inverse: InvertibleFunction[Vector] = inverse(rotation_from_e_1(a))
    a_turned: Vector = Q_inverse(a)
    b_turned: Vector = Q_inverse(b)

    def coordinates(x: Vector) -> Vector:
        x_turned: Vector = Q_inverse(x)
        t: Real = coordinate_2(x_turned) / coordinate_2(b_turned)
        s: Real = (coordinate_1(x_turned) - t * coordinate_1(b_turned)) / coordinate_1(
            a_turned
        )
        return G.from_real(s) * e_1 + G.from_real(t) * e_2

    return coordinates


def invertible_frame_map(
    a: Vector,
    b: Vector,
    method: Callable[[Vector, Vector], Callable[[Vector], Vector]],
) -> InvertibleFunction[Vector]:
    """The frame's map, with the inverse that ``method`` gives."""
    return InvertibleFunction(
        func=frame_map(a, b),
        latex_repr="f",
        inverse=method(a, b),
        latex_repr_inv="f^{-1}",
        linearity=Linearity.LINEAR,
    )
