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

"""A displayed proof has a reason on every line and refuses a line that is false."""

import pytest
import sympy

from gacalc.g2 import G, Vector
from gacalc.nbdisplay import proof_latex

a: Vector = G.symbolic_vector(prefix="a")


def test_every_line_has_its_equals_sign_and_its_reason() -> None:
    proof: str = proof_latex(
        "a * a^{-1}",
        a * a.inverse(),
        (
            "(a * a) / |a|^2",
            G.from_real(1 / a.magnitude_squared()) * (a * a),
            "the inverse of a vector",
        ),
        ("1", 1, "a vector times itself is its length squared"),
    )
    assert proof.count("&= ") == 2
    assert proof.count(r"&& \text{") == 2
    assert proof.startswith(r"\begin{aligned}a * a^{-1} &= (a * a) / |a|^2")


def test_a_false_line_is_refused_and_named() -> None:
    k: sympy.Symbol = sympy.Symbol("k")
    with pytest.raises(ValueError, match="the line '2 k' .*not equal"):
        proof_latex("k", k, ("k", k, "nothing"), ("2 k", 2 * k, "a mistake"))


def test_a_proof_needs_a_line() -> None:
    with pytest.raises(ValueError, match="at least one line"):
        proof_latex("k", 1)


def test_reasons_go_above_the_lines_when_a_line_is_wide() -> None:
    wide: str = " + ".join(["k"] * 40)
    proof: str = proof_latex("40 k", 40, (wide, 40, "add them"), ("40", 40, "count"))
    assert "&&" not in proof
    assert proof.index("add them") < proof.index(wide)


def test_a_newline_starts_another_row_of_the_same_line() -> None:
    proof: str = proof_latex("2", 2, ("1\n + 1", 2, "count"))
    assert proof.count("&= ") == 1
    assert r"\\ & \phantom{{}={}} \quad  + 1" in proof
