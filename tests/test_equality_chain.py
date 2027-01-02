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

from collections.abc import Sequence

import pytest
import sympy

from gacalc import nbdisplay
from gacalc.g2 import G, Vector, e_1
from gacalc.nbdisplay import equality_chain_latex, show_equal


def test_unequal_values_are_refused() -> None:
    a: sympy.Symbol = sympy.Symbol("a")
    with pytest.raises(ValueError, match="not equal"):
        equality_chain_latex(G.from_real(a) * e_1, G.from_real(2 * a) * e_1)


def test_one_side_is_refused() -> None:
    with pytest.raises(ValueError, match="two sides"):
        equality_chain_latex("x")


def test_ends_that_print_alike_need_a_name() -> None:
    with pytest.raises(ValueError, match="name a side"):
        equality_chain_latex(2 * e_1, 2 * e_1)


def test_ends_that_print_alike_are_shown_once_between_their_names() -> None:
    chain: str = equality_chain_latex("L", 2 * e_1, 2 * e_1, "R")
    assert chain.count("=") == 2
    assert chain.count("2") == 1


def test_one_name_is_enough_when_the_ends_print_alike() -> None:
    assert equality_chain_latex("L", 2 * e_1, 2 * e_1).count("=") == 1


def _too_wide_to_print() -> G:
    """A product of three general elements, whose coefficients fill many lines."""
    left: G
    middle: G
    right: G
    left, middle, right = (
        G.symbolic_multivector(n=2, prefix=letter) for letter in "abc"
    )
    return (left * middle) * right


def test_sides_too_wide_to_print_need_two_names() -> None:
    wide: G = _too_wide_to_print()
    with pytest.raises(ValueError, match="name both sides"):
        equality_chain_latex(wide, wide)
    with pytest.raises(ValueError, match="name both sides"):
        equality_chain_latex("L", wide, wide)


def test_two_names_stand_for_sides_too_wide_to_print() -> None:
    wide: G = _too_wide_to_print()
    assert equality_chain_latex("L", wide, wide, "R") == "L = R"


def test_a_long_chain_is_one_flat_block_with_a_row_for_each_blade() -> None:
    total: sympy.Expr = sum(sympy.symbols("b:z"), start=sympy.Symbol("a"))
    left: Vector = (
        G.from_real(total) * e_1 + G.from_real(total) * e_1.rotate_90_degrees()
    )
    chain: str = equality_chain_latex("L", left, left, "R")
    # one block: a nested one would be centered on the "=" that starts its side
    assert chain.count(r"\begin{aligned}") == 1
    # every "=" starts a row, and the sides stand apart
    assert chain.count("&= ") >= 2
    assert r"\\[1.5ex]" in chain
    # the second blade starts a row of its own, not indented
    assert r"\\ &\phantom{{}={}} + (" in chain


def test_parentheses_around_a_fraction_are_as_tall_as_it() -> None:
    a: sympy.Symbol = sympy.Symbol("a")
    b: sympy.Symbol = sympy.Symbol("b")
    chain: str = equality_chain_latex(
        "L",
        G.from_real(a / b + b / a) * e_1,
        "R",
    )
    assert r"\left(" in chain and r"\right)" in chain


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


def test_a_negative_term_takes_no_plus_sign() -> None:
    chain: str = equality_chain_latex("L", 2 * e_1 - 3 * e_1.rotate_90_degrees(), "R")
    assert "+ -" not in chain and "- 3" in chain


@pytest.fixture
def displayed(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """The LaTeX of every ``Math`` that ``show_equal`` displays during the test."""
    shown: list[str] = []
    monkeypatch.setattr(nbdisplay, "display", lambda math: shown.append(math.data))
    return shown


def test_show_equal_displays_the_chain_once(displayed: Sequence[str]) -> None:
    a: Vector = 2 * e_1
    show_equal(r"2 * \vec{\mathbf{e}}_1", a, e_1 + e_1)
    assert displayed == [equality_chain_latex(r"2 * \vec{\mathbf{e}}_1", a, e_1 + e_1)]


def test_show_equal_displays_nothing_when_the_values_differ(
    displayed: Sequence[str],
) -> None:
    with pytest.raises(ValueError):
        show_equal(1 * e_1, 2 * e_1)
    assert displayed == []


def test_show_equal_with_matched_terms_displays_each_side(
    displayed: Sequence[str],
) -> None:
    a_1: sympy.Symbol
    b_1: sympy.Symbol
    a_1, b_1 = sympy.symbols("a_1 b_1", real=True)
    left: G = G.from_blade_dict({(1,): a_1 + b_1})
    right: G = G.from_blade_dict({(1,): b_1 + a_1})
    show_equal("L", left, right, "R", match_terms=True)
    assert len(displayed) == 2
    assert "L" in displayed[0]
    assert "R" in displayed[1]


def test_matched_terms_of_a_long_product_keep_every_symbol() -> None:
    symbols: list[sympy.Symbol] = [sympy.Symbol(f"q{i}") for i in range(12)]
    product: sympy.Expr = sympy.Mul(
        *[symbols[i] + symbols[i + 1] for i in range(0, 12, 2)],
        evaluate=False,
    )
    sides: list[nbdisplay.Side] = nbdisplay._matched_sides(
        {(1,): product},
        {(1,): sympy.expand(product)},
    )
    left: str = nbdisplay._chain_block([sides[0], sides[0]])
    i: int
    for i in range(12):
        assert f"q_{{{i}}}" in left
