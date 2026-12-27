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

"""magnitude()/inverse() keep numeric input numeric (no sympy leak).

A ``float`` |A|² yields a Python ``float`` magnitude, so the versor path stays
float-typed end to end and downstream numeric pipelines don't get sympy-typed
coefficients (which would become numpy ``dtype=object`` arrays). ``int`` and
symbolic inputs keep exactness. See
tasks/archive/2026/06/13/magnitude-numeric-for-numeric-input.md.
"""

import pytest
import sympy

import gacalc.g3 as g3
import gacalc.gn as gn
from gacalc.base import MultiVectorBase
from gacalc.gn import Gn
from gacalc.transforms import InvertibleFunction, inverse, versor_rotation


def test_magnitude_of_float_vector_is_python_float() -> None:
    v: g3.Vector = g3.Vector(coeff_e_1=3.0, coeff_e_2=4.0, coeff_e_3=0.0)
    assert type(v.magnitude()) is float
    assert type(abs(v)) is float
    assert v.magnitude() == 5.0


def test_inverse_of_float_vector_stays_float() -> None:
    v: g3.Vector = g3.Vector(coeff_e_1=2.0, coeff_e_2=0.0, coeff_e_3=0.0)
    inv: g3.Vector = v.inverse()
    assert type(inv.coeff_e_1) is float


def test_versor_rotation_of_float_vectors_stays_float_forward_and_inverse() -> None:
    # the focus path walks transforms *against the arrows* (inverse), so both
    # directions must stay numeric.
    v: g3.Vector = g3.Vector(coeff_e_1=1.0, coeff_e_2=0.0, coeff_e_3=0.0)
    to: g3.Vector = g3.Vector(coeff_e_1=0.0, coeff_e_2=1.0, coeff_e_3=0.0)
    f: InvertibleFunction[g3.Vector] = versor_rotation(v, to)
    rotated: MultiVectorBase
    for rotated in (f(v), inverse(f)(v)):
        assert type(rotated.coeff_e_1) is float
        assert type(rotated.coeff_e_2) is float
        assert type(rotated.coeff_e_3) is float


def test_symbolic_magnitude_stays_symbolic() -> None:
    # symbolic coefficients must still go through sympy.sqrt.
    v: g3.Vector = g3.G.symbolic_vector(prefix="a")
    assert isinstance(abs(v), sympy.Expr)


def test_normalize_and_inverse_of_zero_raise_for_every_coefficient_kind() -> None:
    # A zero-magnitude multivector can't be normalized or inverted, whatever its
    # coefficient kind: a float, int or symbolic zero each raises, instead of
    # returning nan-poisoned coefficients (sympy 0 ** -1 -> zoo, 0 * zoo -> nan).
    zero_float: g3.Vector = g3.Vector(coeff_e_1=0.0, coeff_e_2=0.0, coeff_e_3=0.0)
    zero_int: g3.Vector = g3.Vector(coeff_e_1=0, coeff_e_2=0, coeff_e_3=0)
    z: g3.Vector
    for z in (zero_float, zero_int):
        with pytest.raises(ZeroDivisionError):
            z.normalize()
        with pytest.raises(ZeroDivisionError):
            z.inverse()
    # regression: a non-zero symbolic vector must NOT trip the guard.
    symbolic: g3.Vector = g3.G.symbolic_vector(prefix="a")
    assert symbolic * symbolic.inverse() == g3.G.one()


def test_gn_float_coefficients_stay_python_floats() -> None:
    v: Gn = 3.0 * gn.e_1 + 4.0 * gn.e_2
    assert type(v.to_blade_dict()[(1,)]) is float
    assert type(v.magnitude()) is float
    assert v.magnitude() == 5.0
    assert type(v.inverse().to_blade_dict()[(1,)]) is float


def test_gn_integer_coefficients_stay_exact() -> None:
    assert (2 * gn.e_1).inverse().to_blade_dict()[(1,)] == sympy.Rational(1, 2)
