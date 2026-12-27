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

"""``project`` is linear over a value of several grades and refuses a bad ``onto``."""

import pytest

from gacalc import g2, g3, gn
from gacalc.base import MultiVectorBase


def test_project_mixed_grades_gn_numeric() -> None:
    value: gn.Gn = 2 + 1 * gn.e_1 + 3 * gn.e_2 + 5 * (gn.e_1 ^ gn.e_2)
    assert gn.Gn.project(onto=gn.e_1)(value) == 2 + 1 * gn.e_1


def test_project_mixed_grades_gn_symbolic() -> None:
    value: gn.Gn = gn.a_1 + gn.a_2 * gn.e_1 + gn.b_1 * gn.e_2
    assert gn.Gn.project(onto=gn.e_1)(value) == gn.a_1 + gn.a_2 * gn.e_1


def test_project_vector_plus_bivector_onto_a_vector_gn() -> None:
    value: gn.Gn = 1 * gn.e_1 + (gn.e_1 ^ gn.e_2)
    assert gn.Gn.project(onto=gn.e_1)(value) == 1 * gn.e_1


def test_project_mixed_grades_is_the_sum_of_the_parts_g2() -> None:
    value: MultiVectorBase = 2 + 3 * g2.e_1 + 4 * g2.e_2 + 5 * g2.e_12
    onto: MultiVectorBase = 1 * g2.e_1 + 1 * g2.e_2
    function = type(value).project(onto=onto)
    parts: list[MultiVectorBase] = [value.r_vector_part(r) for r in value.grades()]
    total: MultiVectorBase = function(parts[0])
    part: MultiVectorBase
    for part in parts[1:]:
        total = total + function(part)
    assert function(value) == total
    assert function(value) != type(value).zero()


def test_project_mixed_grades_onto_a_plane_g3() -> None:
    value: MultiVectorBase = 7 + 1 * g3.e_1 + 2 * g3.e_3 + 3 * g3.e_12 + 4 * g3.e_23
    plane: MultiVectorBase = 1 * g3.e_12
    assert type(value).project(onto=plane)(value) == 7 + 1 * g3.e_1 + 3 * g3.e_12


def test_project_refuses_a_zero_onto() -> None:
    with pytest.raises(ValueError, match="nonzero blade"):
        gn.Gn.project(onto=gn.Gn.zero())


def test_project_refuses_a_plain_number_onto() -> None:
    with pytest.raises(ValueError, match="nonzero blade"):
        gn.Gn.project(onto=gn.Gn.from_real(5))


def test_project_refuses_an_onto_of_several_grades() -> None:
    with pytest.raises(ValueError, match="nonzero blade"):
        gn.Gn.project(onto=1 + 1 * gn.e_1)


def test_project_refuses_an_empty_sequence() -> None:
    with pytest.raises(ValueError):
        gn.Gn.project(onto=[])


def test_project_refuses_a_sequence_holding_a_bivector() -> None:
    with pytest.raises(ValueError, match="vector"):
        gn.Gn.project(onto=[1 * gn.e_1, gn.e_2 ^ gn.e_3])
