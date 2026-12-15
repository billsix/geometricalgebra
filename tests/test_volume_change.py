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

"""The volume change of a slide and a stretch in the plane, for every vector.

The preview page ``notebooks/preview-moving-a-triangle.py`` shows these with numbers;
``proofs/GacalcProofs/VolumeChange2D.lean`` proves them; each test is the symbolic
Python twin of one theorem there. A slide keeps a side vector; a stretch of the axes
multiplies the wedge of two vectors, and so every area, by the product of the
stretches; an even stretch by its square.
"""

import sympy

from gacalc.functions import InvertibleFunction
from gacalc.g2 import Bivector, G, Vector
from gacalc.transforms import scale_non_uniform, translate, uniform_scale

a: Vector = G.symbolic_vector(prefix="a")
b: Vector = G.symbolic_vector(prefix="b")
t: Vector = G.symbolic_vector(prefix="t")
m: sympy.Symbol
m_1: sympy.Symbol
m_2: sympy.Symbol
m, m_1, m_2 = sympy.symbols("m m_1 m_2", real=True)


# twin: GacalcProofs.G2.slide_keeps_side
def test_slide_keeps_side() -> None:
    """Sliding both ends of a side by ``t`` leaves the side vector as it was."""
    slide: InvertibleFunction[Vector] = translate(b=t)
    assert (slide(b) - slide(a)).simplified() == (b - a).simplified()


# twin: GacalcProofs.G2.wedge_scaleNonUniform
def test_wedge_of_stretched_axes() -> None:
    """``S_{m_1, m_2}(a) ∧ S_{m_1, m_2}(b) = (m_1 * m_2) * (a ∧ b)``."""
    stretch: InvertibleFunction[Vector] = scale_non_uniform(m_1, m_2)
    stretched: Bivector = stretch(a) ^ stretch(b)
    expected: Bivector = G.from_real(m_1 * m_2) * (a ^ b)
    assert (stretched - expected).simplified() == G.zero()


# twin: GacalcProofs.G2.wedge_smul_smul
def test_wedge_of_even_stretch() -> None:
    """``S_m(a) ∧ S_m(b) = (m * m) * (a ∧ b)``."""
    stretch: InvertibleFunction[Vector] = uniform_scale(m=m)
    stretched: Bivector = stretch(a) ^ stretch(b)
    expected: Bivector = G.from_real(m * m) * (a ^ b)
    assert (stretched - expected).simplified() == G.zero()
