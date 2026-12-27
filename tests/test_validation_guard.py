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

"""``base.validation_guard`` and ``base.describe_caller``: an error raised by a guard
names the function that called the guard, however many guards the call passed
through, and the place it called from."""

import re

import pytest

from gacalc.base import MultiVectorBase, describe_caller, validation_guard
from gacalc.g2 import G, e_1


def test_a_guard_names_the_function_that_called_it() -> None:
    def builds_a_triangle() -> None:
        MultiVectorBase.require_vector(G.from_blade_dict({(): 1}))

    # "builds_a_triangle (test_validation_guard.py:26)": the name, the file, a line
    named: re.Pattern[str] = re.compile(
        r"builds_a_triangle \(test_validation_guard\.py:\d+\) takes a vector",
    )
    with pytest.raises(ValueError, match=named):
        builds_a_triangle()


def test_a_guard_that_calls_a_guard_still_names_the_real_caller() -> None:
    def measures_a_side() -> None:
        # require_vectors is a guard that calls the guard require_vector
        MultiVectorBase.require_vectors([1 * e_1, G.from_blade_dict({(): 1})])

    with pytest.raises(ValueError, match=r"measures_a_side \(test_validation_guard"):
        measures_a_side()


def test_validation_guard_returns_the_function_unchanged() -> None:
    def a_guard() -> str:
        return describe_caller()

    assert validation_guard(a_guard) is a_guard


def test_describe_caller_skips_a_new_guard() -> None:
    @validation_guard
    def require_something() -> str:
        return describe_caller()

    def asks() -> str:
        return require_something()

    named: str = asks()
    assert named.startswith("test_describe_caller_skips_a_new_guard.<locals>.asks (")
    assert "test_validation_guard.py:" in named
