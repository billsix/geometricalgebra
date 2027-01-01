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

The Lean ``project`` of ``Gn``, ``G2`` and ``G3`` and Python's
``MultiVectorBase.project`` work grade by grade: the scalar part is kept, a part of
grade ``r`` from 1 to the blade's goes to ``(A_r·B)*B⁻¹``, and a part above the blade's
grade goes to zero.  This evaluates, for several ``A`` and blades ``B`` of 𝒢₃, that
definition as Lean states it, the one line ``(A·B)*B⁻¹`` (right for a vector ``A``), and
``(A⌋B)*B⁻¹`` (the left contraction), and counts where each differs from Python.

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
    cases_differ: int = 0
    one_line_differs: int = 0
    contraction_differs: int = 0
    blade_name: str
    value_name: str
    for blade_name, value_name in itertools.product(blades, values):
        B: Gn = blades[blade_name]
        A: Gn = values[value_name]
        python: Gn = Gn.project(onto=B)(A)
        cases: Gn = A.r_vector_part(0)
        r: int
        for r in range(1, B.max_grade() + 1):
            cases += A.r_vector_part(r).dot(B) * B.inverse()
        one_line: Gn = A.dot(B) * B.inverse()
        contraction: Gn = A.left_contraction(B) * B.inverse()
        cases_differ += python != cases
        one_line_differs += python != one_line
        contraction_differs += python != contraction
        if python != cases or python != one_line or python != contraction:
            print(f"onto {blade_name}, {value_name}:")
            print(f"    Python          {python}")
            print(f"    Lean, by grade  {cases}")
            print(f"    (A·B)*B⁻¹       {one_line}")
            print(f"    (A⌋B)*B⁻¹       {contraction}")
    total: int = len(blades) * len(values)
    print(f"{total} cases that differ from Python: Lean by grade {cases_differ}, (A·B)*B⁻¹ {one_line_differs}, "
          f"(A⌋B)*B⁻¹ {contraction_differs}")
    a: Gn = 3 * e_1 + 4 * e_2 + 5 * e_3
    name: str
    for name in ("reject", "reflect"):
        try:
            getattr(Gn, name)(1 * e_1 if name == "reject" else 1 * e_1)(e_12 + a)
        except ValueError as error:
            print(f"{name} of a non-vector raises: {str(error)[:90]}")


if __name__ == "__main__":
    main()
