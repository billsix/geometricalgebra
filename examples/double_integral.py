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

"""Integrate functions of two variables over a rectangle, as sums of prisms.

Run it with ``python examples/double_integral.py`` (needs the ``gl`` extra and a
display; ``make shell`` provides both).  Each integrand below is ordinary Python
built on gacalc, with no ``float`` casts, so SymPy can integrate it exactly; the
Surface menu switches between them.  The window is
:func:`gacalc.gl.double_integral.run`: the 3D grapher with the prisms on the
right, and on the left the 2D grapher with the inner integral and the outer
sum's rectangles.
"""

from gacalc.base import Real
from gacalc.g2 import Vector, e_1, e_2
from gacalc.gl import double_integral, grapher3d


def product(x: Real, y: Real) -> Real:
    """x * y: a hyperbolic paraboloid, negative in the second quadrant."""
    return x * y


def cone(x: Real, y: Real) -> Real:
    """|x * e_1 + y * e_2|: a cone with its tip at the origin."""
    v: Vector = x * e_1 + y * e_2
    return v.magnitude()


def bowl(x: Real, y: Real) -> Real:
    """x² + y²: a paraboloid bowl."""
    return x * x + y * y


INTEGRANDS: list[grapher3d.Surface] = [
    grapher3d.Surface(
        fn=product,
        label="product: x * y",
        color=(0.45, 0.8, 0.95),
        latex=r"f(x, y) = x * y",
    ),
    grapher3d.Surface(
        fn=cone,
        label="cone: |x * e_1 + y * e_2|",
        color=(0.95, 0.55, 0.35),
        latex=r"f(x, y) = |x * e_1 + y * e_2|",
    ),
    grapher3d.Surface(
        fn=bowl,
        label="bowl: x² + y²",
        color=(0.6, 0.9, 0.5),
        latex=r"f(x, y) = x^2 + y^2",
    ),
]

if __name__ == "__main__":
    double_integral.run(INTEGRANDS, title="gacalc: double integral grapher")
