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

"""The float predicates judge a product beside its operands' lengths.

``is_orthogonal_to``, ``is_parallel_to`` and ``are_linearly_independent`` give
the same answer for a float figure whatever its size: scaling every vector by
``1e-6`` or ``1e6`` changes no angle, so it changes no answer.
"""

import pytest

from gacalc import g2, g3
from gacalc.frame import Frame, are_linearly_independent, is_frame

SCALES: list[float] = [1e-6, 1e-3, 1.0, 1e3, 1e6]


@pytest.mark.parametrize("scale", SCALES)
def test_orthogonal_at_every_scale(scale: float) -> None:
    a: g2.Vector = scale * g2.e_1
    assert a.is_orthogonal_to(scale * g2.e_2)
    assert not a.is_orthogonal_to(a)
    # 45 degrees apart
    assert not a.is_orthogonal_to(scale * g2.e_1 + scale * g2.e_2)
    # a right angle up to rounding
    b: g2.Vector = (0.1 + 0.2) * scale * g2.e_1 + 0.3 * scale * g2.e_2
    assert b.is_orthogonal_to(-0.3 * scale * g2.e_1 + 0.3 * scale * g2.e_2)


@pytest.mark.parametrize("scale", SCALES)
def test_parallel_at_every_scale(scale: float) -> None:
    a: g2.Vector = scale * g2.e_1
    assert a.is_parallel_to(-2.0 * a)
    assert not a.is_parallel_to(scale * g2.e_2)
    assert not a.is_parallel_to(scale * g2.e_1 + scale * g2.e_2)
    b: g3.Vector = scale * g3.e_1 + (0.1 + 0.2) * scale * g3.e_3
    assert b.is_parallel_to(10.0 * scale * g3.e_1 + 3.0 * scale * g3.e_3)


@pytest.mark.parametrize("scale", SCALES)
def test_independence_at_every_scale(scale: float) -> None:
    assert are_linearly_independent([scale * g3.e_1, scale * g3.e_2])
    assert is_frame([scale * g3.e_1, scale * g3.e_2, scale * g3.e_3])
    assert not are_linearly_independent(
        [scale * g3.e_1, scale * g3.e_2, scale * g3.e_1 + scale * g3.e_2],
    )
    assert not are_linearly_independent([scale * g2.e_1, -3.0 * scale * g2.e_1])
    # a hair apart: dependent within the tolerance at every size
    assert not are_linearly_independent(
        [scale * g2.e_1, scale * g2.e_1 + 1e-9 * scale * g2.e_2],
    )


def test_the_reported_cases() -> None:
    """The three wrong answers of the 2026-12-26 review, section 5.1 F3."""
    assert not (1e-3 * g2.e_1).is_orthogonal_to(1e-3 * g2.e_1)
    assert not (1e-3 * g2.e_1).is_parallel_to(1e-3 * g2.e_2)
    assert is_frame([0.003 * g3.e_1, 0.003 * g3.e_2])
    assert len(Frame((0.003 * g3.e_1, 0.003 * g3.e_2)).vectors) == 2


def test_a_float_zero_operand_keeps_its_answer() -> None:
    """A zero operand answers as it did before the tolerance became relative."""
    zero: g2.Vector = 0.0 * g2.e_1
    with pytest.raises(ValueError, match="undefined for the zero vector"):
        zero.is_orthogonal_to(1.0 * g2.e_1)
    with pytest.raises(ValueError, match="undefined for the zero vector"):
        (1.0 * g2.e_1).is_parallel_to(zero)
    assert not are_linearly_independent([zero, 1.0 * g2.e_2])
    # a vector so short that the product of the lengths rounds to zero
    tiny: g2.Vector = 1e-200 * g2.e_1
    assert tiny.is_orthogonal_to(1e-200 * g2.e_2)
    assert tiny.is_orthogonal_to(tiny)
    assert tiny.is_parallel_to(1e-200 * g2.e_2)
    assert not are_linearly_independent([tiny, 1e-200 * g2.e_2])
