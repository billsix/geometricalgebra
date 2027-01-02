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

"""The checks of ``notebooks/everything-in-2d.py``: one function for each
equality, which shows its two sides and raises an error if they differ.

Each takes the values it is about, in the plane, so a reader can pass others.
"""

from gacalc.g2 import Vector
from gacalc.nbdisplay import show_equal

__all__: list[str] = [
    "gacalc_projection_as_a_product",
    "gacalc_rejection_as_a_product",
]


def gacalc_projection_as_a_product(*, projection: Vector, a: Vector, x: Vector) -> None:
    """gacalc's projection is the dot times the inverse."""
    show_equal(
        r"(\vec{\mathbf{x}} \cdot \vec{\mathbf{a}}) * \vec{\mathbf{a}}^{-1}",
        projection,
        a.project(onto=a)(x),
        r"\text{gacalc's projection}",
    )


def gacalc_rejection_as_a_product(*, rejection: Vector, a: Vector, x: Vector) -> None:
    """gacalc's rejection is the wedge times the inverse."""
    show_equal(
        r"(\vec{\mathbf{x}} \wedge \vec{\mathbf{a}}) *"
        r" \vec{\mathbf{a}}^{-1}",
        rejection,
        a.reject(away_from=a)(x),
        r"\text{gacalc's rejection}",
    )
