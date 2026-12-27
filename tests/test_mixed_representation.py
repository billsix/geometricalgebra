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

"""A graded value combined with a value of another representation.

A graded type of one dimension (``g2.Vector``) cannot hold every blade of a
``Gn`` value or of a higher dimension's value (``e_3``).  Combining the two
gives the ``Gn`` result of the same computation done wholly in ``Gn``, in both
operand orders, as the full class ``G`` does.
"""

import operator
from collections.abc import Callable

import pytest

from gacalc import g2, g3
from gacalc.base import MultiVectorBase
from gacalc.gn import Gn

Operation = Callable[[MultiVectorBase, MultiVectorBase], MultiVectorBase]

OPERATIONS: dict[str, Operation] = {
    "add": operator.add,
    "sub": operator.sub,
    "mul": operator.mul,
    "wedge": operator.xor,
    "dot": lambda a, b: a.dot(b),
    "inner_product": lambda a, b: a.inner_product(b),
    "left_contraction": lambda a, b: a.left_contraction(b),
    "right_contraction": lambda a, b: a.right_contraction(b),
}

# one value of every type of g2 and of g3, each with all its blades nonzero
G2_VALUES: dict[str, MultiVectorBase] = {
    "g2.Scalar": g2.Scalar.from_blade_dict({(): 2}),
    "g2.Vector": g2.Vector.from_blade_dict({(1,): 2, (2,): 3}),
    "g2.Bivector": g2.Bivector.from_blade_dict({(1, 2): 4}),
    "g2.Versor": g2.Versor.from_blade_dict({(): 3, (1, 2): 5}),
    "g2.G": g2.G.from_blade_dict({(): 7, (1,): 2, (2,): 3, (1, 2): 5}),
}
G3_VALUES: dict[str, MultiVectorBase] = {
    "g3.Scalar": g3.Scalar.from_blade_dict({(): 2}),
    "g3.Vector": g3.Vector.from_blade_dict({(1,): 2, (2,): 3, (3,): 5}),
    "g3.Bivector": g3.Bivector.from_blade_dict(
        {(1, 2): 4, (1, 3): 7, (2, 3): 3},
    ),
    "g3.Trivector": g3.Trivector.from_blade_dict({(1, 2, 3): 6}),
    "g3.Versor": g3.Versor.from_blade_dict(
        {(): 3, (1, 2): 5, (1, 3): 2, (2, 3): 7},
    ),
    "g3.Odd": g3.Odd.from_blade_dict(
        {(1,): 2, (2,): 3, (3,): 5, (1, 2, 3): 4},
    ),
    "g3.G": g3.G.from_blade_dict(
        {
            (): 7,
            (1,): 2,
            (2,): 3,
            (3,): 5,
            (1, 2): 4,
            (1, 3): 6,
            (2, 3): 9,
            (1, 2, 3): 8,
        },
    ),
}
# Gn values with a blade that the dimension beside them cannot hold
GN_BEYOND_G2: Gn = Gn.from_blade_dict({(): 3, (1,): 5, (3,): 2, (1, 3): 7})
GN_BEYOND_G3: Gn = Gn.from_blade_dict({(): 3, (1,): 5, (4,): 2, (1, 4): 7})

# (name of the pair, graded value, the value of another representation)
PAIRS: list[tuple[str, MultiVectorBase, MultiVectorBase]] = [
    *((f"{name}, Gn", a, GN_BEYOND_G2) for name, a in G2_VALUES.items()),
    *((f"{name}, Gn", a, GN_BEYOND_G3) for name, a in G3_VALUES.items()),
    *(
        (f"{name_2}, {name_3}", a, b)
        for name_2, a in G2_VALUES.items()
        for name_3, b in G3_VALUES.items()
    ),
]


def in_gn(value: MultiVectorBase) -> Gn:
    return Gn.from_blade_dict(value.to_blade_dict())


@pytest.mark.parametrize("operation", OPERATIONS)
@pytest.mark.parametrize(
    ("a", "b"),
    [pytest.param(a, b, id=name) for name, a, b in PAIRS],
)
def test_mixed_operation_equals_the_gn_computation(
    operation: str,
    a: MultiVectorBase,
    b: MultiVectorBase,
) -> None:
    """Both operand orders give what the same operation gives wholly in Gn."""
    op: Operation = OPERATIONS[operation]
    assert in_gn(op(a, b)) == op(in_gn(a), in_gn(b))
    assert in_gn(op(b, a)) == op(in_gn(b), in_gn(a))


@pytest.mark.parametrize(
    ("a", "b"),
    [pytest.param(a, b, id=name) for name, a, b in PAIRS],
)
def test_mixed_sum_keeps_every_blade(
    a: MultiVectorBase,
    b: MultiVectorBase,
) -> None:
    """No blade of either operand is dropped: the sum holds the union."""
    total: MultiVectorBase = a + b
    assert set(total.to_blade_dict()) >= set(b.to_blade_dict()) - set(
        a.to_blade_dict(),
    )


def test_the_reported_cases() -> None:
    """The three wrong answers of the 2026-12-26 review, section 5.1 F1."""
    e_3: Gn = Gn.from_blade_dict({(3,): 1})
    assert in_gn((1 * g2.Vector.e_1) * e_3) == Gn.from_blade_dict({(1, 3): 1})
    assert in_gn((1 * g2.Vector.e_1) + e_3) == Gn.from_blade_dict(
        {(1,): 1, (3,): 1},
    )
    assert in_gn(
        g2.Scalar.from_blade_dict({(): 2}) * (1 * g3.Vector.e_3)
    ) == Gn.from_blade_dict({(3,): 2})
