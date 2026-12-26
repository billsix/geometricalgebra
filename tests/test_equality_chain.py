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

"""A chain of equalities shows each side and refuses sides that are not equal."""

import pytest
import sympy

from gacalc.g2 import G, e_1
from gacalc.nbdisplay import equality_chain_latex


def test_unequal_values_are_refused() -> None:
    a: sympy.Symbol = sympy.Symbol("a")
    with pytest.raises(ValueError, match="not equal"):
        equality_chain_latex(G.from_real(a) * e_1, G.from_real(2 * a) * e_1)


def test_one_side_is_refused() -> None:
    with pytest.raises(ValueError, match="two sides"):
        equality_chain_latex("x")


def test_sides_that_print_alike_are_still_an_equality() -> None:
    assert equality_chain_latex(2 * e_1, 2 * e_1).count("=") == 1


def test_a_side_is_shown_as_built_and_expanded() -> None:
    a: sympy.Symbol = sympy.Symbol("a")
    b: sympy.Symbol = sympy.Symbol("b")
    chain: str = equality_chain_latex("L", (a + b) ** 2, a**2 + 2 * a * b + b**2, "R")
    assert chain.index("L") < chain.index(r"\left(a + b\right)^{2}") < chain.index("R")
    assert "2 a b" in chain


def test_terms_that_cancel_are_numbered_in_pairs() -> None:
    a: sympy.Symbol = sympy.Symbol("a")
    b: sympy.Symbol = sympy.Symbol("b")
    chain: str = equality_chain_latex((a + b) * (a - b), a**2 - b**2)
    assert chain.count(r"\underbrace") == 2
    assert chain.count("_{1}") == 2


def test_a_law_numbers_each_term_like_its_partner() -> None:
    a: sympy.Symbol = sympy.Symbol("a")
    b: sympy.Symbol = sympy.Symbol("b")
    c: sympy.Symbol = sympy.Symbol("c")
    chain: str = equality_chain_latex(
        "L", a * (b + c), a * b + a * c, "R", match_terms=True
    )
    assert chain.count("_{1}") == 2
    assert chain.count("_{2}") == 2
