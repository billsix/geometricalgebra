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

"""Tests for ``gacalc.gl.matrix_stack.rotate_around_axis``.

The oracle for a generic axis is Rodrigues' rotation formula, computed
here independently of the stack: the function under test builds the same
rotation from axis-aligned rotations instead.
"""

import collections.abc
import math

import numpy as np
import pytest

from gacalc.gl.matrix_stack import (
    MatrixStack,
    get_current_matrix,
    rotate_around_axis,
    rotate_x,
    rotate_y,
    rotate_z,
    set_to_identity_matrix,
    translate,
)

THETA: float = 0.7

GENERIC_AXES: list[tuple[float, float, float]] = [
    (1.0, 2.0, 3.0),
    (-0.5, 0.25, 2.0),
    (0.0, -1.0, 1.0),
    (3.0, 0.0, -4.0),
    (0.0, 0.0, -2.0),
]


def _matrix_of(
    build: collections.abc.Callable[[MatrixStack], None],
) -> np.ndarray:
    """The matrix ``build`` post-multiplies onto an identity model stack."""
    set_to_identity_matrix(MatrixStack.model)
    build(MatrixStack.model)
    return get_current_matrix(MatrixStack.model).astype(np.float64)


def _rodrigues(axis: tuple[float, float, float], θ: float) -> np.ndarray:
    """Rodrigues' rotation matrix, as a 4x4 with no translation."""
    k: np.ndarray = np.array(axis, dtype=np.float64)
    k = k / np.linalg.norm(k)
    K: np.ndarray = np.array(
        [
            [0.0, -k[2], k[1]],
            [k[2], 0.0, -k[0]],
            [-k[1], k[0], 0.0],
        ]
    )
    R: np.ndarray = np.identity(3) + math.sin(θ) * K + (1 - math.cos(θ)) * K @ K
    result: np.ndarray = np.identity(4)
    result[:3, :3] = R
    return result


@pytest.mark.parametrize(
    ("axis", "axis_rotation"),
    [
        ((1.0, 0.0, 0.0), rotate_x),
        ((0.0, 1.0, 0.0), rotate_y),
        ((0.0, 0.0, 1.0), rotate_z),
    ],
)
def test_basis_axis_matches_axis_rotation(
    axis: tuple[float, float, float],
    axis_rotation: collections.abc.Callable[[MatrixStack, float], None],
) -> None:
    expected: np.ndarray = _matrix_of(lambda s: axis_rotation(s, THETA))
    actual: np.ndarray = _matrix_of(lambda s: rotate_around_axis(s, axis, THETA))
    np.testing.assert_allclose(actual, expected, atol=1e-6)


@pytest.mark.parametrize("axis", GENERIC_AXES)
def test_matches_rodrigues(axis: tuple[float, float, float]) -> None:
    actual: np.ndarray = _matrix_of(lambda s: rotate_around_axis(s, axis, THETA))
    np.testing.assert_allclose(actual, _rodrigues(axis, THETA), atol=1e-6)


@pytest.mark.parametrize("axis", GENERIC_AXES)
def test_axis_is_left_fixed(axis: tuple[float, float, float]) -> None:
    M: np.ndarray = _matrix_of(lambda s: rotate_around_axis(s, axis, THETA))
    a: np.ndarray = np.array([*axis, 1.0])
    np.testing.assert_allclose(M @ a, a, atol=1e-6)


@pytest.mark.parametrize("axis", GENERIC_AXES)
def test_opposite_angle_undoes_rotation(axis: tuple[float, float, float]) -> None:
    def there_and_back(s: MatrixStack) -> None:
        rotate_around_axis(s, axis, THETA)
        rotate_around_axis(s, axis, -THETA)

    np.testing.assert_allclose(_matrix_of(there_and_back), np.identity(4), atol=1e-6)


def test_axis_length_does_not_matter() -> None:
    short: np.ndarray = _matrix_of(
        lambda s: rotate_around_axis(s, (1.0, 2.0, 3.0), THETA)
    )
    long: np.ndarray = _matrix_of(
        lambda s: rotate_around_axis(s, (10.0, 20.0, 30.0), THETA)
    )
    np.testing.assert_allclose(short, long, atol=1e-6)


def test_post_multiplies_current_matrix() -> None:
    def translate_then_rotate(s: MatrixStack) -> None:
        translate(s, 1.0, 2.0, 3.0)
        rotate_around_axis(s, (1.0, 1.0, 0.0), THETA)

    T: np.ndarray = _matrix_of(lambda s: translate(s, 1.0, 2.0, 3.0))
    np.testing.assert_allclose(
        _matrix_of(translate_then_rotate),
        T @ _rodrigues((1.0, 1.0, 0.0), THETA),
        atol=1e-6,
    )


def test_zero_axis_raises() -> None:
    set_to_identity_matrix(MatrixStack.model)
    with pytest.raises(ValueError, match="non-zero"):
        rotate_around_axis(MatrixStack.model, (0.0, 0.0, 0.0), THETA)
