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

r"""Custom blade **display** symbols (``set_blade_symbols`` / ``blade_latex`` /
``blade_dict_latex``'s ``symbols`` parameter) -- LaTeX rendering only.

The layered design (``tasks/archive/2026/08/31/custom-symbols-and-vector-calc.md``):
a pure ``symbols`` parameter underneath (what these tests mostly use, so they stay
deterministic), one module-global session map on top -- required because Jupyter
invokes ``_repr_latex_()`` with no arguments, so plain cell output can only be
customized through state the method can reach.  Rename-only, canonical keys,
``__repr__`` and the blade-tuple interchange format untouched.
"""

from collections.abc import Iterator

import pytest

from gacalc.base import (
    blade_dict_latex,
    blade_latex,
    set_basis_names,
    set_blade_symbols,
    with_basis_names,
)
from gacalc.gn import e_1, e_2

IJK: dict[tuple[int, ...], str] = {
    (1,): r"\mathbf{i}",
    (2,): r"\mathbf{j}",
    (3,): r"\mathbf{k}",
}


@pytest.fixture(autouse=True)
def _reset_session_symbols() -> Iterator[None]:
    """Every test leaves the session map as it found it: empty (the default)."""
    yield
    set_blade_symbols({})


def test_session_map_applies_to_repr_latex() -> None:
    """The top-of-notebook workflow: set once, every later display honors it."""
    set_blade_symbols(IJK)
    assert (2 * e_1 + 3 * e_2)._repr_latex_() == r"$2\mathbf{i} +  3\mathbf{j}$"


def test_reset_restores_default_rendering() -> None:
    set_blade_symbols(IJK)
    set_blade_symbols({})
    assert (
        2 * e_1 + 3 * e_2
    )._repr_latex_() == r"$2\vec{\mathbf{e}}_{1} +  3\vec{\mathbf{e}}_{2}$"


def test_explicit_parameter_bypasses_session_map() -> None:
    """``symbols={}`` means "no custom symbols" even while the session map is
    set -- the pure layer tests lean on exactly this."""
    set_blade_symbols(IJK)
    assert blade_dict_latex({(1,): 2}, symbols={}) == r"$2\vec{\mathbf{e}}_{1}$"


def test_non_canonical_key_raises() -> None:
    with pytest.raises(ValueError, match="not canonical"):
        set_blade_symbols({(2, 1): "x"})


def test_plain_repr_is_untouched() -> None:
    """Display-only: ``__repr__`` (and the stored value) never see the symbols."""
    set_blade_symbols(IJK)
    assert r"\mathbf" not in repr(2 * e_1 + 3 * e_2)


def test_basis_names_cover_every_blade_of_the_named_vectors() -> None:
    set_basis_names("time", "distance", "mass")
    assert blade_latex((2,)) == r"\mathrm{distance}"
    assert blade_latex((1, 3)) == r"\mathrm{time} * \mathrm{mass}"
    assert blade_latex((4,)) == r"\vec{\mathbf{e}}_{4}"


def test_basis_name_with_latex_in_it_raises() -> None:
    with pytest.raises(ValueError, match="not a plain basis name"):
        set_basis_names(r"\alpha")


def test_with_basis_names_leaves_unnamed_blades() -> None:
    set_basis_names("time")
    assert with_basis_names(r"\vec{\mathbf{e}}_1 \mathbf{e}_{12}") == (
        r"\mathrm{time} \mathbf{e}_{12}"
    )
