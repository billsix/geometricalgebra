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
# License along with this library; if not, see
# <https://www.gnu.org/licenses/>.
r"""Name both sides of each ``show_equal`` call whose two ends print alike.

``NAMES`` holds, for each such call, the notebook, the two values as the call
writes them (enough of each to find the call), and the name of each side. The call
``show_equal(left, right)`` becomes ``show_equal(r"left name", left, right,
r"right name")``. A call that already starts with a string is left alone, so a
second run changes nothing. Run ``ruff format notebooks`` afterwards.

Run from the repository root::

    python tasks/adhoc/equality-chains-readable-layout/name_alike_ends.py
"""

import ast
import pathlib
import sys

REPO: pathlib.Path = pathlib.Path(__file__).resolve().parents[3]

A: str = r"\vec{\mathbf{a}}"
B: str = r"\vec{\mathbf{b}}"
X: str = r"\vec{\mathbf{x}}"
PROJ: str = rf"\operatorname{{proj}}_{{{A}}}"
REJ: str = rf"\operatorname{{rej}}_{{{A}}}"

#: notebook, how the first value starts, the left name, the right name
NAMES: list[tuple[str, str, str, str]] = [
    (
        "angle-in-any-dimension",
        "a_in_5.wedge(b_in_5).magnitude_squared()",
        rf"|{A} \wedge {B}|^2",
        rf"|{A}|^2 * |\vec{{\mathbf{{r}}}}|^2",
    ),
    (
        "bootstrap-projection-from-product",
        "projection, by_rotation_projection",
        r"\text{the projection through the product}",
        r"\text{the projection by rotating}",
    ),
    (
        "bootstrap-projection-from-product",
        "rejection, by_rotation_rejection",
        r"\text{the rejection through the product}",
        r"\text{the rejection by rotating}",
    ),
    (
        "bootstrap-projection",
        "projection, projection_formula",
        r"\text{the projection built here}",
        r"\text{the formula}",
    ),
    (
        "bootstrap-projection",
        "rejection, rejection_formula",
        r"\text{the rejection built here}",
        r"\text{the formula}",
    ),
    (
        "bootstrap-projection",
        "projected_twice, projection",
        r"\text{the projection, projected again}",
        r"\text{the projection}",
    ),
    (
        "bootstrap-projection",
        "projection, x.projected_onto(a)",
        r"\text{the projection built here}",
        r"\text{gacalc's projection}",
    ),
    (
        "bootstrap-projection",
        "rejection, x.rejected_away_from(a)",
        r"\text{the rejection built here}",
        r"\text{gacalc's rejection}",
    ),
    (
        "bootstrap-rotation-from-product",
        "one_sided, by_projection",
        r"\text{the one-sided form}",
        r"\text{the rotation built from projection}",
    ),
    (
        "bootstrap-rotation-from-projection",
        "rescaled, rotated",
        r"\text{from the rescaled vectors}",
        r"\vec{\mathbf{y}}",
    ),
    (
        "bootstrap-rotation",
        "x.rotate(theta), rotated",
        r"\text{gacalc's rotation}",
        r"\text{the blend}",
    ),
    (
        "bootstrap-rotation",
        "theta_then_phi, x.rotate(theta + phi)",
        rf"R_\phi(R_\theta({X}))",
        rf"R_{{\theta + \phi}}({X})",
    ),
    (
        "displaymv",
        "B_squared_value * B_ab.inverse(), B_ab.reverse()",
        r"|B|^2 * B^{-1}",
        r"\tilde{B}",
    ),
    (
        "displaymv",
        "B_squared_value * B.dual(3).inverse(), B_dual",
        r"|B|^2 * (\text{the dual})^{-1}",
        r"\text{the dual}",
    ),
    (
        "displayrotations",
        "R_exp.sandwich(v_exp), f(v_exp)",
        r"\text{the rotor's sandwich}",
        r"\text{the rotation from the plane and the angle}",
    ),
    (
        "dual-3d",
        "product_a, regrouped_a",
        rf"{A} * \vec{{\mathbf{{d}}}}",
        r"\text{the product, regrouped}",
    ),
    (
        "dual-3d",
        "a.cross(b), d",
        rf"{A} \times {B}",
        r"\text{the dual}",
    ),
    (
        "geometric-product",
        "full_angle_result, coordinate_formula",
        rf"{X} * R",
        r"\text{the coordinate formula}",
    ),
    (
        "geometric-product",
        "full_angle_result, x.rotate(theta)",
        rf"{X} * R",
        rf"R_\theta({X})",
    ),
    (
        "geometric-product",
        "x * R, basis_decomposition",
        rf"{X} * R",
        r"x_1 * (\vec{\mathbf{e}}_1 * R) + x_2 * (\vec{\mathbf{e}}_2 * R)",
    ),
    (
        "geometry-from-vectors",
        "length, distance",
        rf"|{B} - {A}|",
        r"\text{the distance formula}",
    ),
    (
        "geometry-from-vectors",
        "midpoint_gap, side_gap",
        r"\text{the gap between the midpoints}",
        r"-\frac{1}{2} * (\text{the gap between the sides})",
    ),
    (
        "projection-rejection-3d",
        "across, a ^ b",
        rf"{A} * \operatorname{{rej}}_{{{A}}}({B})",
        rf"{A} \wedge {B}",
    ),
    (
        "projection-rejection-3d",
        "a * b - along, across",
        rf"{A} * {B} - {A} * \operatorname{{proj}}_{{{A}}}({B})",
        rf"{A} * \operatorname{{rej}}_{{{A}}}({B})",
    ),
    (
        "proof-cross",
        "by_natural_basis, cross(a, b)",
        r"\text{by the natural basis}",
        rf"{A} \times {B}",
    ),
    (
        "proof-projection-3d",
        "projection, x.projected_onto(a)",
        r"\text{the projection built here}",
        r"\text{gacalc's projection}",
    ),
    (
        "proof-projection",
        "projection, x.projected_onto(a)",
        r"\text{the projection built here}",
        r"\text{gacalc's projection}",
    ),
    (
        "proof-rotate-from-a-to-b",
        "first_then_second, second_then_first",
        rf"R_{{\theta_2}}(R_{{\theta_1}}({X}))",
        rf"R_{{\theta_1}}(R_{{\theta_2}}({X}))",
    ),
    (
        "proof-rotate-from-a-to-b",
        "first_then_second, x.rotate(theta_1 + theta_2)",
        rf"R_{{\theta_2}}(R_{{\theta_1}}({X}))",
        rf"R_{{\theta_1 + \theta_2}}({X})",
    ),
    (
        "proof-rotate",
        "rotated, blend",
        r"\text{the rotation built above}",
        r"\text{the blend}",
    ),
    (
        "reflection",
        "sandwich, reflection",
        rf"{A} * {X} * {A}^{{-1}}",
        r"\text{the reflection built by rotating}",
    ),
    (
        "three-dimensions",
        "product_3d.r_vector_part(2), p.outer_product(q)",
        r"\text{the grade 2 part of } \vec{\mathbf{p}} * \vec{\mathbf{q}}",
        r"\vec{\mathbf{p}} \wedge \vec{\mathbf{q}}",
    ),
    (
        "everything-in-2d",
        "rotation_by(theta)(x), blend",
        r"\text{the rotation from the definition}",
        r"\text{the blend}",
    ),
    (
        "everything-in-2d",
        "x.rotate(theta), rotation_by(theta)(x)",
        r"\text{gacalc's rotation}",
        rf"R_\theta({X})",
    ),
    (
        "everything-in-2d",
        "project(onto=a)(project(onto=a)(x)), project(onto=a)(x)",
        rf"{PROJ}({PROJ}({X}))",
        rf"{PROJ}({X})",
    ),
    (
        "everything-in-2d",
        "Vector.project(onto=a)(x), project(onto=a)(x)",
        r"\text{gacalc's projection}",
        rf"{PROJ}({X})",
    ),
    (
        "everything-in-2d",
        "Vector.reject(away_from=a)(x), reject(away_from=a)(x)",
        r"\text{gacalc's rejection}",
        rf"{REJ}({X})",
    ),
    (
        "everything-in-2d",
        "projection, project(onto=a)(x)",
        rf"({X} \cdot {A}) * {A}^{{-1}}",
        rf"{PROJ}({X})",
    ),
    (
        "everything-in-2d",
        "rejection, reject(away_from=a)(x)",
        rf"({X} \wedge {A}) * {A}^{{-1}}",
        rf"{REJ}({X})",
    ),
    (
        "everything-in-2d",
        "reflection, reflect(across=a)(x)",
        rf"{A} * {X} * {A}^{{-1}}",
        rf"\operatorname{{ref}}_{{{A}}}({X})",
    ),
    (
        "everything-in-2d",
        "reflected_twice, G.from_real(1 / (a.magnitude_squared()",
        r"\text{the two reflections}",
        r"\text{the right side}",
    ),
    (
        "everything-in-2d",
        "G.versor_from_vectors(from_vector=a, to_vector=b), R",
        r"\text{gacalc's versor}",
        "R",
    ),
    (
        "everything-in-2d",
        "by_subtracting, by_rotating",
        r"\text{by subtracting}",
        r"\text{by rotating}",
    ),
    (
        "everything-in-2d",
        "by_subtracting, by_dividing",
        r"\text{by subtracting}",
        r"\text{by dividing}",
    ),
    (
        "everything-in-2d",
        "by_multiplying, G.from_real(a.magnitude_squared()) * by_subtracting",
        r"\text{by multiplying}",
        rf"|{A}|^2 * (\text{{by subtracting}})",
    ),
    (
        "everything-in-2d",
        "frame.orthogonal_vectors()[1], by_subtracting",
        r"\text{gacalc's second perpendicular vector}",
        r"\text{the rejection}",
    ),
    (
        "everything-in-2d",
        "inverse(frame.to_invertible_function(inverse_method=InverseMethod.PEEL))(x)",
        r"\text{gacalc's inverse by peeling}",
        r"\text{the peel above}",
    ),
]


def squeezed(text: str) -> str:
    """``text`` without whitespace or a trailing comma, to compare code by."""
    return "".join(text.split()).rstrip(",")


def main() -> None:
    """Add the names of ``NAMES`` to their calls, and report any call not found."""
    missing: list[str] = []
    changed: int = 0
    notebook: str
    for notebook in sorted({name for name, _, _, _ in NAMES}):
        path: pathlib.Path = REPO / "notebooks" / f"{notebook}.py"
        source: str = path.read_text()
        offsets: list[int] = [0]
        line: str
        for line in source.splitlines(keepends=True):
            offsets.append(offsets[-1] + len(line.encode()))
        data: bytes = source.encode()
        calls: list[ast.Call] = [
            node
            for node in ast.walk(ast.parse(source))
            if isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
            and node.func.id == "show_equal"
        ]
        edits: list[tuple[int, int, bytes]] = []
        start_text: str
        left: str
        right: str
        for start_text, left, right in [
            (start, left, right)
            for name, start, left, right in NAMES
            if name == notebook
        ]:
            found: list[ast.Call] = [
                call
                for call in calls
                if squeezed(
                    data[
                        offsets[call.args[0].lineno - 1]
                        + call.args[0].col_offset : offsets[
                            (call.args[-1].end_lineno or 1) - 1
                        ]
                        + (call.args[-1].end_col_offset or 0)
                    ].decode(),
                ).startswith(squeezed(start_text))
            ]
            if len(found) != 1:
                # already named (its first argument is now the name), or ambiguous
                named: bool = any(
                    isinstance(call.args[0], ast.Constant)
                    and call.args[0].value == left
                    for call in calls
                )
                if not named:
                    missing.append(f"{notebook}: {start_text} ({len(found)} calls)")
                continue
            call: ast.Call = found[0]
            first: ast.expr = call.args[0]
            last: ast.expr = call.args[-1]
            edits.append(
                (
                    offsets[(last.end_lineno or 1) - 1] + (last.end_col_offset or 0),
                    offsets[(last.end_lineno or 1) - 1] + (last.end_col_offset or 0),
                    f', r"{right}"'.encode(),
                ),
            )
            edits.append(
                (
                    offsets[first.lineno - 1] + first.col_offset,
                    offsets[first.lineno - 1] + first.col_offset,
                    f'r"{left}", '.encode(),
                ),
            )
        begin: int
        end: int
        text: bytes
        # from the end of the file back, so earlier offsets stay true
        for begin, end, text in sorted(edits, reverse=True):
            data = data[:begin] + text + data[end:]
        if edits:
            path.write_bytes(data)
            changed += len(edits) // 2
    sys.stdout.write(f"{changed} calls named\n")
    if missing:
        sys.exit("not found:\n" + "\n".join(missing))


if __name__ == "__main__":
    main()
