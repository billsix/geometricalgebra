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

"""The functions of ``notebooks/everything-in-3d.py``."""

from gacalc.base import MultiVectorBase
from gacalc.g3 import G, Versor

__all__: list[str] = ["dot_by_grades", "sandwich", "wedge_by_grades"]


def wedge_by_grades(first: G, second: G) -> G:
    """Hestenes' definition of the wedge, equation 1.22, in space."""
    return sum(
        (
            G.from_blade_dict(
                (first.r_vector_part(r) * second.r_vector_part(s))
                .r_vector_part(r + s)
                .to_blade_dict()
            )
            for r in range(4)
            for s in range(4)
        ),
        start=G.zero(),
    )


def dot_by_grades(first: G, second: G) -> G:
    """Hestenes' definition of the dot, equation 1.21, in space."""
    return sum(
        (
            G.from_blade_dict(
                (first.r_vector_part(r) * second.r_vector_part(s))
                .r_vector_part(abs(r - s))
                .to_blade_dict()
            )
            for r in range(1, 4)
            for s in range(1, 4)
        ),
        start=G.zero(),
    )


def sandwich(turn: Versor, element: MultiVectorBase) -> MultiVectorBase:
    """``element`` turned by ``turn``: ``turn * element * turn.inverse()``."""
    return turn * element * turn.inverse()
