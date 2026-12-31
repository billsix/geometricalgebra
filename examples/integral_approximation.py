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

"""Plot functions and the rectangle approximation of one's integral.

Run it with ``python examples/integral_approximation.py`` (needs the ``gl`` extra
and a display; ``make shell`` provides both).  The window is the 2D graphing
calculator, :func:`gacalc.gl.grapher2d.run`, with one layer added,
:func:`gacalc.gl.integral_approximation.layer`: rectangles under the chosen
function over ``[a, b]``.  Each function below is ordinary Python built on gacalc;
add one to ``FUNCTIONS`` to plot it too.
"""

from gacalc.g2 import Vector, e_1, e_2
from gacalc.gl import grapher2d, integral_approximation


def magnitude_of_x_e_1_plus_e_2(x: float) -> float:
    """|x * e_1 + 1 * e_2|, the distance from the origin to (x, 1): never negative."""
    v: Vector = x * e_1 + 1.0 * e_2
    return float(v.magnitude())


def e_2_coefficient_of_rotated_e_1(θ: float) -> float:
    """The e_2 coefficient of e_1 rotated by θ: sin(θ), negative from π to 2 * π."""
    return float((1.0 * e_1 + 0.0 * e_2).rotate(θ).coefficient(e_2))


def squared_magnitude_of_x_e_1(x: float) -> float:
    """|x * e_1|², which is x * x."""
    v: Vector = x * e_1 + 0.0 * e_2
    return float(v.dot(v).scalar_part())


FUNCTIONS: list[grapher2d.PlottedFunction] = [
    grapher2d.PlottedFunction(
        fn=magnitude_of_x_e_1_plus_e_2,
        label="|x * e_1 + 1 * e_2|",
        color=(0.55, 0.9, 0.5),
        latex=r"|x * e_1 + 1 * e_2|",
    ),
    grapher2d.PlottedFunction(
        fn=e_2_coefficient_of_rotated_e_1,
        label="e_2 coefficient of rotate(e_1, x)",
        color=(0.35, 0.75, 0.95),
        latex=r"\sin(x)",
    ),
    grapher2d.PlottedFunction(
        fn=squared_magnitude_of_x_e_1,
        label="|x * e_1|^2",
        color=(0.95, 0.35, 0.35),
        latex=r"x * x",
    ),
]

if __name__ == "__main__":
    grapher2d.run(
        FUNCTIONS,
        title="gacalc: integral approximation",
        layers=[integral_approximation.layer()],
    )
