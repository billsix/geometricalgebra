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

"""What each function does with input its construction has no answer for.

Pins one behaviour per case: a ``ValueError`` with a message from the code that finds
the fault, never a bare ``ZeroDivisionError``, a ``RecursionError``, a silent wrong
value or a ``nan``.
"""

import typing

import pytest
import sympy

from gacalc import g2, g3, gn
from gacalc.base import MultiVectorBase
from gacalc.functions import ComposableFunction, identity
from gacalc.naturalbasis import project_nb, reject_nb
from gacalc.transforms import projection_rotation, scale_non_uniform, versor_rotation

#: ``project_nb`` or ``reject_nb``: (the vector split, the vector split against).
Split = typing.Callable[[MultiVectorBase, MultiVectorBase], MultiVectorBase]

OPPOSITE_PAIRS: list[tuple[MultiVectorBase, MultiVectorBase]] = [
    (1 * g3.e_1, -1 * g3.e_1),
    (1.5 * g3.e_2, -0.5 * g3.e_2),
    (1 * g2.e_1 + 2 * g2.e_2, -3 * g2.e_1 - 6 * g2.e_2),
    (1 * gn.e_1, -2 * gn.e_1),
    (g3.G.from_real(sympy.Symbol("p", positive=True)) * g3.e_1, -1 * g3.e_1),
]


@pytest.mark.parametrize(("from_vector", "to_vector"), OPPOSITE_PAIRS)
def test_every_from_to_factory_raises_value_error_on_opposite_vectors(
    from_vector: MultiVectorBase,
    to_vector: MultiVectorBase,
) -> None:
    cls: type[MultiVectorBase] = type(from_vector)
    with pytest.raises(ValueError, match="opposite directions"):
        cls.versor_from_vectors(from_vector=from_vector, to_vector=to_vector)
    with pytest.raises(ValueError, match="opposite directions"):
        cls.rotor_from_vectors(from_vector=from_vector, to_vector=to_vector)
    with pytest.raises(ValueError, match="opposite directions"):
        versor_rotation(from_vector=from_vector, to_vector=to_vector)
    with pytest.raises(ValueError, match="opposite directions"):
        projection_rotation(from_vector=from_vector, to_vector=to_vector)


def test_parallel_vectors_of_unknown_sign_are_not_called_opposite() -> None:
    s: sympy.Symbol = sympy.Symbol("s", real=True)
    t: sympy.Symbol = sympy.Symbol("t", real=True)
    from_vector: g3.Vector = g3.G.from_real(s) * g3.e_1
    to_vector: g3.Vector = g3.G.from_real(t) * g3.e_1
    # the versor is s*t + |s|*|t|, zero only when the signs differ: that is a
    # value, not an error
    versor: MultiVectorBase = g3.Vector.versor_from_vectors(
        from_vector=from_vector,
        to_vector=to_vector,
    )
    assert versor.scalar_part() == s * t + sympy.Abs(s) * sympy.Abs(t)
    with pytest.raises(ValueError, match="cannot tell"):
        projection_rotation(from_vector=from_vector, to_vector=to_vector)


def test_parallel_vectors_the_same_way_are_the_identity() -> None:
    p: sympy.Symbol = sympy.Symbol("p", positive=True)
    from_vector: g3.Vector = g3.G.from_real(p) * g3.e_1
    assert projection_rotation(from_vector, 2 * g3.e_1)(1 * g3.e_2) == 1 * g3.e_2
    assert versor_rotation(from_vector, 2 * g3.e_1)(1 * g3.e_2) == 1 * g3.e_2


def test_a_number_composed_with_a_function_is_a_type_error() -> None:
    f: ComposableFunction[int] = identity()
    with pytest.raises(TypeError):
        3 @ f  # ty: ignore[unsupported-operator]  # the fault under test
    with pytest.raises(TypeError):
        f @ 3  # ty: ignore[unsupported-operator]  # the fault under test


@pytest.mark.parametrize("split", [project_nb, reject_nb])
def test_natural_basis_split_rejects_a_fourth_dimension(split: Split) -> None:
    in_three: MultiVectorBase = 1 * gn.e_1 + 1 * gn.e_2
    in_four: MultiVectorBase = 1 * gn.e_1 + 1 * gn.e_4
    with pytest.raises(ValueError, match="three dimensions"):
        split(in_four, in_three)
    with pytest.raises(ValueError, match="three dimensions"):
        split(in_three, in_four)


@pytest.mark.parametrize("split", [project_nb, reject_nb])
def test_natural_basis_split_rejects_a_plane_only_type(split: Split) -> None:
    with pytest.raises(ValueError, match="three dimensions"):
        split(1 * g2.e_1 + 1 * g2.e_2, 1 * g2.e_1)


def test_normalize_raises_on_a_zero_that_needs_simplifying() -> None:
    x: sympy.Symbol = sympy.Symbol("x", real=True)
    hidden_zero: g2.Vector = (
        g2.G.from_real(sympy.sin(x) ** 2 + sympy.cos(x) ** 2 - 1) * g2.e_1
    )
    with pytest.raises(ZeroDivisionError, match="zero-magnitude"):
        hidden_zero.normalize()


def test_scale_non_uniform_keeps_python_floats() -> None:
    vector: g2.Vector = 1.0 * g2.e_1 + 1.0 * g2.e_2
    scaled: g2.Vector = scale_non_uniform(2.0, 4.0)(vector)
    assert [type(coefficient) for coefficient in scaled] == [float, float]
    assert list(scaled) == [2.0, 4.0]
    back: g2.Vector = scale_non_uniform(2.0, 4.0).inverse(scaled)
    assert [type(coefficient) for coefficient in back] == [float, float]
    assert list(back) == [1.0, 1.0]


def test_scale_non_uniform_keeps_integers_exact() -> None:
    halved: g2.Vector = scale_non_uniform(2, 3).inverse(1 * g2.e_1 + 1 * g2.e_2)
    assert list(halved) == [sympy.Rational(1, 2), sympy.Rational(1, 3)]


@pytest.mark.parametrize(
    ("zero_versor", "vector"),
    [
        (g2.Versor.zero(), 1 * g2.e_1),
        (g3.Versor.zero(), 1 * g3.e_1),
        (g2.Versor(0.0, 0.0), 1 * g2.e_1),
    ],
)
def test_sandwich_with_a_zero_versor_says_what_was_inverted(
    zero_versor: MultiVectorBase,
    vector: MultiVectorBase,
) -> None:
    with pytest.raises(ZeroDivisionError, match="cannot invert a zero magnitude"):
        zero_versor.sandwich(vector)


def test_versor_sandwich_returns_a_general_operand_at_its_own_type() -> None:
    quarter_turn: g2.Versor = g2.Vector.versor_from_vectors(g2.e_1, g2.e_2)
    turned: gn.Gn = quarter_turn.sandwich(2 * gn.e_1)
    assert type(turned) is gn.Gn
    assert turned == 2 * gn.e_2


@pytest.mark.parametrize(
    "value",
    [g2.Scalar.from_real(2), 2 * g2.e_1, 2 * g2.e_12, 2 * g3.e_1 + 3 * g3.e_123],
)
def test_reflected_product_defers_for_a_left_operand_that_is_not_a_number(
    value: MultiVectorBase,
) -> None:
    # Python calls __rmul__ only after the left operand's own __mul__ gave up, so
    # anything but a number is unsupported; `value * left` would be the product in
    # the wrong order.
    assert value.__rmul__(g2.e_12) is NotImplemented
    with pytest.raises(TypeError):
        "a" * value
