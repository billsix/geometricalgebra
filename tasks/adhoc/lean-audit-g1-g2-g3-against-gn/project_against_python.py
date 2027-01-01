# Copyright (c) 2025-2026 William Emerison Six
#
# This library is free software; you can redistribute it and/or
# modify it under the terms of the GNU Lesser General Public
# License as published by the Free Software Foundation; version 2.1.
#
# This library is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the GNU
# Lesser General Public License for more details.
#
# You should have received a copy of the GNU Lesser General Public
# License along with this library; if not, write to the Free Software
# Foundation, Inc., 51 Franklin Street, Fifth Floor, Boston, MA  02110-1301  USA
"""Compare Python's ``project`` with the formula the Lean definitions state.

The Lean ``project`` of ``Gn``, ``G2`` and ``G3`` is ``(A·B)*B⁻¹`` for every ``A``.
Python's ``MultiVectorBase.project`` works grade by grade: a scalar is kept, a grade
above the blade's gives zero, and a grade ``r`` from 1 to the blade's gives the
grade-``r`` part of ``(A_r·B)*B⁻¹``.  This prints, for several ``A`` and blades ``B`` of
𝒢₃, Python's value, the Lean formula's value, and the value of ``(A⌋B)*B⁻¹`` (the left
contraction in place of the inner product), and counts where each differs from Python.

Run in the project's container: ``python tasks/adhoc/lean-audit-g1-g2-g3-against-gn/project_against_python.py``
"""

from __future__ import annotations

import itertools

from gacalc.gn import Gn, e_1, e_2, e_3


def main() -> None:
    """Print the comparison."""
    one: Gn = Gn.one()
    e_12: Gn = e_1 * e_2
    e_13: Gn = e_1 * e_3
    e_23: Gn = e_2 * e_3
    e_123: Gn = e_1 * e_2 * e_3
    blades: dict[str, Gn] = {
        "e_1": 1 * e_1,
        "2e_1+e_2": 2 * e_1 + 1 * e_2,
        "e_12": e_12,
        "(e_1+e_3)^(e_2)": (1 * e_1 + 1 * e_3) ^ (1 * e_2),
        "e_123": e_123,
    }
    values: dict[str, Gn] = {
        "scalar 5": 5 * one,
        "vector": 3 * e_1 + 4 * e_2 + 5 * e_3,
        "bivector": 2 * e_12 + 3 * e_13 + 7 * e_23,
        "trivector": 4 * e_123,
        "mixed": 5 * one + 3 * e_1 + 4 * e_2 + 5 * e_3 + 2 * e_12 + 3 * e_13 + 7 * e_23 + 4 * e_123,
    }
    lean_differs: int = 0
    contraction_differs: int = 0
    blade_name: str
    value_name: str
    for blade_name, value_name in itertools.product(blades, values):
        B: Gn = blades[blade_name]
        A: Gn = values[value_name]
        python: Gn = Gn.project(onto=B)(A)
        lean: Gn = A.dot(B) * B.inverse()
        contraction: Gn = A.left_contraction(B) * B.inverse()
        lean_differs += python != lean
        contraction_differs += python != contraction
        if python != lean or python != contraction:
            print(f"onto {blade_name}, {value_name}:")
            print(f"    Python          {python}")
            print(f"    (A·B)*B⁻¹       {lean}")
            print(f"    (A⌋B)*B⁻¹       {contraction}")
    total: int = len(blades) * len(values)
    print(f"{total} cases: (A·B)*B⁻¹ differs from Python in {lean_differs}, (A⌋B)*B⁻¹ in {contraction_differs}")
    a: Gn = 3 * e_1 + 4 * e_2 + 5 * e_3
    name: str
    for name in ("reject", "reflect"):
        try:
            getattr(Gn, name)(1 * e_1 if name == "reject" else 1 * e_1)(e_12 + a)
        except ValueError as error:
            print(f"{name} of a non-vector raises: {str(error)[:90]}")


if __name__ == "__main__":
    main()
