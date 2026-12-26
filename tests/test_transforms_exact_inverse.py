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

"""The inverse of a scale keeps numbers as they came: exact stays exact."""

import numpy as np
import sympy

from gacalc.functions import inverse
from gacalc.g2 import Vector, e_1, e_2
from gacalc.transforms import scale_non_uniform, uniform_scale


def test_symbolic_factor_leaves_no_float() -> None:
    m: sympy.Symbol = sympy.Symbol("m", real=True)
    x: Vector = 3 * e_1 + 4 * e_2
    back: Vector = inverse(uniform_scale(m=m))(uniform_scale(m=m)(x)).simplified()
    assert not sympy.sympify(back.coefficient(e_1)).atoms(sympy.Float)


def test_integer_factor_is_exact() -> None:
    back: Vector = inverse(uniform_scale(m=3))(1 * e_1)
    assert back.coefficient(e_1) == sympy.Rational(1, 3)
    assert not sympy.sympify(back.coefficient(e_1)).atoms(sympy.Float)


def test_float_stays_float() -> None:
    back: Vector = inverse(uniform_scale(m=2))(3.0 * e_1)
    assert type(back.coefficient(e_1)) is float


def test_numpy_factor() -> None:
    # a numpy scalar is outside Real, but callers holding arrays pass them
    factor: np.float32 = np.float32(2.0)
    back: Vector = inverse(uniform_scale(m=factor))(  # ty: ignore[invalid-argument-type]
        3.0 * e_1
    )
    assert back.coefficient(e_1) == 1.5


def test_non_uniform_integer_factors_are_exact() -> None:
    back: Vector = inverse(scale_non_uniform(3, 7))(1 * e_1 + 1 * e_2)
    assert back.coefficient(e_1) == sympy.Rational(1, 3)
    assert back.coefficient(e_2) == sympy.Rational(1, 7)
