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

"""Shared helpers for the gacalc test suite."""

import importlib
import os
import random
from types import ModuleType

import pytest

from gacalc.gn import Gn, e_1, e_2, e_3

#: The dimensions whose modules (``gacalc.g4``, ``gacalc.g5``) only a release
#: build generates (``GACALC_DIMS=1,2,3,4,5``).
RELEASE_ONLY_DIMENSIONS: tuple[int, ...] = (4, 5)


def release_only_modules() -> dict[int, ModuleType]:
    """The release-only generated modules that are present, by dimension.

    A test file builds its 𝒢₄ and 𝒢₅ cases from these, so the everyday suite
    covers g1 to g3 and a tree with all five generated covers g4 and g5 too.
    Each such file also calls :func:`require_release_only_dimension`, so an
    absent dimension shows in the summary as a skip.
    """
    modules: dict[int, ModuleType] = {}
    n: int
    for n in RELEASE_ONLY_DIMENSIONS:
        try:
            modules[n] = importlib.import_module(f"gacalc.g{n}")
        except ModuleNotFoundError:
            pass
    return modules


def require_release_only_dimension(n: int) -> None:
    """Skip the calling test, or fail it, when ``gacalc.g<n>`` is not generated.

    The file's 𝒢ₙ cases were not collected, so the test that calls this says
    so: a skip in the everyday suite, and a failure when the environment
    variable ``GACALC_REQUIRE_DIMS`` (a comma-separated list, set by
    ``make dist`` and ``make test-all-dims``) names ``n``.
    """
    if n in release_only_modules():
        return
    reason: str = (
        f"gacalc.g{n} is not generated, so this file's g{n} cases did not run "
        "(make generate-all, or make test-all-dims)"
    )
    if str(n) in os.environ.get("GACALC_REQUIRE_DIMS", "").split(","):
        pytest.fail(reason)
    pytest.skip(reason)


def random_vector(dim: int) -> Gn:
    """A random ``dim``-D vector with float coefficients in ``[-5, 5)``.

    For the float-tolerant numeric conformance checks; ``random`` is fine here --
    these are test vectors, not cryptographic material.  Seed ``random`` in the
    caller for reproducibility.
    """
    basis: list[Gn] = [1 * e_1, 1 * e_2, 1 * e_3][:dim]
    return sum(
        (random.uniform(-5.0, 5.0) * basis_vector for basis_vector in basis),  # noqa: S311
        start=Gn.zero(),
    )
