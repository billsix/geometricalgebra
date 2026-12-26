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

"""Rewrite the notebook cells that display ``left - right = 0`` as equality chains.

Each entry names a notebook, the last line or lines of the Markdown above the cell
(unique in the file), the Markdown to put there, and the new code of the cell that
follows. The entries were written by hand from each cell and its prose; this script
only applies them. It is not idempotent: an applied entry's old Markdown is gone, and
a second run stops at the first one.

Run from anywhere: ``python tasks/adhoc/convert-subtraction-cells-to-chains/convert.py``.
"""

import pathlib
import sys
from typing import NamedTuple

REPOSITORY: pathlib.Path = pathlib.Path(__file__).resolve().parents[3]
A: str = r"\vec{\mathbf{a}}"
B: str = r"\vec{\mathbf{b}}"
X: str = r"\vec{\mathbf{x}}"
Y: str = r"\vec{\mathbf{y}}"
R: str = r"\vec{\mathbf{r}}"
MIRROR: str = r"\text{mirror}"
ROUND_TRIP: str = "inverse(rotate(sympy.pi / 2))(rotate(sympy.pi / 2)(w))"
LAGRANGE: str = (
    "dot: Real = a.inner_product(b).scalar_part()\n"
    "show_equal(\n"
    f'    r"|{A}|^2 * |{B}|^2 - ({A} \\cdot {B})^2",\n'
    "    a.magnitude_squared() * b.magnitude_squared() - dot**2,\n"
    "    (a ^ b).magnitude_squared(),\n"
    f'    r"|{A} \\wedge {B}|^2",\n'
    ")"
)
SIZES: str = (
    "show_equal(\n"
    f'    r"|{A} * {B}|^2",\n'
    "    (a * b).magnitude_squared(),\n"
    "    a.magnitude_squared() * b.magnitude_squared(),\n"
    f'    r"|{A}|^2 * |{B}|^2",\n'
    ")"
)


class Entry(NamedTuple):
    """One cell: where it is, the Markdown that replaces its lead-in, its new code."""

    notebook: str
    old_markdown: str
    new_markdown: str
    new_code: str


def chain(left_name: str, left: str, right: str, right_name: str) -> str:
    """The source of a four-argument ``show_equal`` call, one argument a line."""
    return (
        "show_equal(\n"
        f'    r"{left_name}",\n'
        f"    {left},\n"
        f"    {right},\n"
        f'    r"{right_name}",\n'
        ")"
    )


ENTRIES: list[Entry] = [
    Entry(
        "levels-of-abstraction",
        "# Rung 1 minus rung 2:\n\n# %%\ndot_coordinate - dot_fixed_grade",
        "# Rung 1 equals rung 2:",
        chain(r"\text{rung 1}", "dot_coordinate", "dot_fixed_grade", r"\text{rung 2}"),
    ),
    Entry(
        "levels-of-abstraction",
        "# and rung 2 minus rung 3:",
        "# and rung 2 equals rung 3:",
        chain(
            r"\text{rung 2}",
            "dot_fixed_grade",
            "dot_coordinate_free",
            r"\text{rung 3}",
        ),
    ),
    Entry(
        "levels-of-abstraction",
        "# Rung 1 minus rung 2:\n\n# %%\nwedge_coordinate - wedge_fixed_grade",
        "# Rung 1 equals rung 2:",
        chain(
            r"\text{rung 1}",
            "wedge_coordinate",
            "wedge_fixed_grade",
            r"\text{rung 2}",
        ),
    ),
    Entry(
        "levels-of-abstraction",
        "# rung 2 minus rung 3:",
        "# rung 2 equals rung 3:",
        chain(
            r"\text{rung 2}",
            "wedge_fixed_grade",
            "wedge_coordinate_free",
            r"\text{rung 3}",
        ),
    ),
    Entry(
        "levels-of-abstraction",
        "# minus rung 3:",
        "# equals rung 3:",
        chain(rf"{A} \wedge {B}", "a ^ b", "wedge_coordinate_free", r"\text{rung 3}"),
    ),
    Entry(
        "levels-of-abstraction",
        "# Swapping the vectors negates it. Their sum:",
        "# Swapping the vectors negates it:",
        chain(
            rf"\text{{the sine from }} {B} \text{{ to }} {A}",
            "b.sine(a)",
            "-a.sine(b)",
            rf"-(\text{{the sine from }} {A} \text{{ to }} {B})",
        ),
    ),
    Entry(
        "levels-of-abstraction",
        "# The signed and unsigned sines agree in size. $|\\sin(\\theta)|$ minus the unsigned sine:",
        "# The signed and unsigned sines agree in size:",
        chain(
            r"|\sin(\theta)|",
            "abs(a.sine(b))",
            "a.abs_sin(b)",
            r"\text{the unsigned sine}",
        ),
    ),
    Entry(
        "reflection-3d",
        "# The first: the rejection from the plane minus the projection onto the normal is",
        "# The first:",
        chain(
            rf"\operatorname{{rej}}_{{B}}({X})",
            "rejection_plane",
            "x.projected_onto(n)",
            rf"\operatorname{{proj}}_{{\vec{{\mathbf{{n}}}}}}({X})",
        ),
    ),
    Entry(
        "reflection-3d",
        "# The second: the projection onto the plane minus the rejection from the normal is",
        "# The second:",
        chain(
            rf"\operatorname{{proj}}_{{B}}({X})",
            "projection_plane",
            "x.rejected_away_from(n)",
            rf"\operatorname{{rej}}_{{\vec{{\mathbf{{n}}}}}}({X})",
        ),
    ),
    Entry(
        "reflection-3d",
        "# The mirror image plus the reflection across the normal:",
        "# The mirror image is minus the reflection across the normal:",
        chain(
            MIRROR,
            "mirror",
            "-across_n",
            rf"-\operatorname{{ref}}_{{\vec{{\mathbf{{n}}}}}}({X})",
        ),
    ),
    Entry(
        "reflection-3d",
        "# either one. The mirror image plus $B * \\vec{\\mathbf{x}} * B^{-1}$:",
        "# either one:",
        chain(MIRROR, "mirror", "-(B * x * B.inverse())", rf"-B * {X} * B^{{-1}}"),
    ),
    Entry(
        "reflection-3d",
        "# The squared length of the mirror image minus that of $\\vec{\\mathbf{x}}$:",
        "# The squared length of the mirror image is that of $\\vec{\\mathbf{x}}$:",
        chain(
            rf"|{MIRROR}|^2",
            "mirror.magnitude_squared()",
            "x.magnitude_squared()",
            rf"|{X}|^2",
        ),
    ),
    Entry(
        "reflection-3d",
        "# The mirror image of the mirror image, minus $\\vec{\\mathbf{x}}$:",
        "# The mirror image of the mirror image is $\\vec{\\mathbf{x}}$:",
        chain(
            r"\text{mirror of the mirror}",
            "mirror.reflected_across(B)",
            "x",
            X,
        ),
    ),
    Entry(
        "frame-qr-2d",
        "# minus $\\vec{\\mathbf{v}}_1$:",
        "# which is $\\vec{\\mathbf{v}}_1$:",
        chain(
            r"f(\vec{\mathbf{e}}_1)",
            "f(1 * e_1 + 0 * e_2)",
            "v_1",
            r"\vec{\mathbf{v}}_1",
        ),
    ),
    Entry(
        "frame-qr-2d",
        "# minus $\\vec{\\mathbf{v}}_2$:",
        "# which is $\\vec{\\mathbf{v}}_2$:",
        chain(
            r"f(\vec{\mathbf{e}}_2)",
            "f(0 * e_1 + 1 * e_2)",
            "v_2",
            r"\vec{\mathbf{v}}_2",
        ),
    ),
    Entry(
        "frame-qr-2d",
        "# minus $f$'s matrix:",
        "# beside $f$'s matrix, entry for entry the same:",
        "sympy.Eq(QR_product, F.applyfunc(sympy.simplify), evaluate=False)",
    ),
    Entry(
        "proof-reciprocal-frame",
        "# They are equal:\n\n# %%\ndelta_table - sympy.eye(2)",
        "# Side by side, entry for entry the same:",
        "sympy.Eq(delta_table, sympy.eye(2), evaluate=False)",
    ),
    Entry(
        "proof-reciprocal-frame",
        "# It equals the identity:\n\n# %%\nspace_delta_table - sympy.eye(3)",
        "# Beside the identity, entry for entry the same:",
        "sympy.Eq(space_delta_table, sympy.eye(3), evaluate=False)",
    ),
    Entry(
        "projection",
        "# minus the two pieces:",
        "# which is the two pieces added:",
        chain(
            rf"{A} * {B}",
            "a * b",
            "along + across",
            r"\text{the plain number} + \text{the piece of plane}",
        ),
    ),
    Entry(
        "projection",
        "# $\\vec{\\mathbf{b}}$. The plain number is the same:",
        "# $\\vec{\\mathbf{b}}$. The plain number is the same:",
        chain(
            rf"{B} * \operatorname{{proj}}_{{{B}}}({A})",
            "b * a.projected_onto(b)",
            "along",
            rf"{A} * \operatorname{{proj}}_{{{A}}}({B})",
        ),
    ),
    Entry(
        "projection",
        "# $\\vec{\\mathbf{a}}$ goes the other way. The sum of the two:",
        "# $\\vec{\\mathbf{a}}$ goes the other way:",
        chain(
            rf"{B} * \operatorname{{rej}}_{{{B}}}({A})",
            "b * a.rejected_away_from(b)",
            "-across",
            rf"-{A} * \operatorname{{rej}}_{{{A}}}({B})",
        ),
    ),
    Entry(
        "rotation-from-vectors",
        "# The versor and projection routes differ by:",
        "# The versor route and the projection route give the same vector:",
        chain(
            r"\text{versor}",
            "rotated_versor",
            "rotated_projection",
            r"\text{projection}",
        ),
    ),
    Entry(
        "rotation-from-vectors",
        "# and the versor route and the three turns by:",
        "# and so do the versor route and the three turns:",
        chain(
            r"\text{versor}",
            "rotated_versor",
            "rotated_three_turns",
            r"\text{three turns}",
        ),
    ),
    Entry(
        "dual-3d",
        "# $\\vec{\\mathbf{a}} * \\vec{\\mathbf{r}} = \\vec{\\mathbf{a}} \\wedge \\vec{\\mathbf{r}}$:",
        "# $\\vec{\\mathbf{a}} * \\vec{\\mathbf{r}} = \\vec{\\mathbf{a}} \\wedge \\vec{\\mathbf{r}}$:",
        chain(rf"{A} * {R}", "a * r", "a ^ r", rf"{A} \wedge {R}"),
    ),
    Entry(
        "dual-3d",
        "# $\\vec{\\mathbf{r}} * \\vec{\\mathbf{a}} = -\\vec{\\mathbf{a}} * \\vec{\\mathbf{r}}$. Their\n# sum:",
        "# $\\vec{\\mathbf{r}} * \\vec{\\mathbf{a}} = -\\vec{\\mathbf{a}} * \\vec{\\mathbf{r}}$:",
        chain(rf"{R} * {A}", "r * a", "-(a * r)", rf"-{A} * {R}"),
    ),
    Entry(
        "bootstrap-product",
        "# Its sum with $\\vec{\\mathbf{a}} \\wedge \\vec{\\mathbf{b}}$:",
        "# It is minus $\\vec{\\mathbf{a}} \\wedge \\vec{\\mathbf{b}}$:",
        chain(
            rf"{B} * \operatorname{{rej}}_{{{B}}}({A})",
            "b * a.rejected_away_from(b)",
            "-a.wedge(b)",
            rf"-{A} \wedge {B}",
        ),
    ),
    Entry(
        "displayg2",
        "# and a vector times its inverse is $1$, so their product minus $1$ is $0$:",
        "# and a vector times its inverse is $1$:",
        chain(r"m * m^{-1}", "m * m.inverse()", "G.from_real(1)", "1"),
    ),
    Entry(
        "displayg3",
        "# A vector times its inverse, minus $1$, is $0$:",
        "# A vector times its inverse is $1$:",
        chain(r"m * m^{-1}", "m * m.inverse()", "G.from_real(1)", "1"),
    ),
    Entry(
        "displayg3",
        "# The dot plus the wedge, minus the product, is $0$:",
        "# The dot plus the wedge is the product:",
        chain(
            rf"{A} \cdot {B} + {A} \wedge {B}",
            "a_vec.dot(b_vec) + a_vec.wedge(b_vec)",
            "a_vec * b_vec",
            rf"{A} * {B}",
        ),
    ),
    Entry(
        "displayg3",
        "# and the two add back up to $\\vec{\\mathbf{b}}$ (their sum minus $\\vec{\\mathbf{b}}$ is\n# $0$):",
        "# and the two add back up to $\\vec{\\mathbf{b}}$:",
        chain(r"\text{along} + \text{across}", "b_par + b_perp", "b_num", B),
    ),
    Entry(
        "displayg3",
        "# **Putting it back together.** The two products add up to the whole product. Their sum\n# minus $\\vec{\\mathbf{a}} * \\vec{\\mathbf{b}}$:",
        "# **Putting it back together.** The two products add up to the whole product:",
        chain(
            r"\text{the two products added}",
            "a_num * b_par + a_num * b_perp",
            "a_num * b_num",
            rf"{A} * {B}",
        ),
    ),
    Entry(
        "displayg2areas",
        "# The left side minus the right side, simplified:",
        "# The left side equals the right side:",
        LAGRANGE,
    ),
    Entry(
        "displayg2areas",
        "# The two sides, subtracted:",
        "# The two sides are equal:",
        chain(
            rf"|{A}| * |{B}| * \sin(\theta)",
            "wedge_magnitude_from_sin",
            "(a ^ b).magnitude()",
            rf"|{A} \wedge {B}|",
        ),
    ),
    Entry(
        "displayg2areas",
        "# and $|\\vec{\\mathbf{a}} * \\vec{\\mathbf{b}}|^2 - |\\vec{\\mathbf{a}}|^2 *\n# |\\vec{\\mathbf{b}}|^2$, simplified:",
        "# and its squared size is the product of the squared lengths:",
        SIZES,
    ),
    Entry(
        "displayg2areas",
        "# The two orders, subtracted:",
        "# The two orders give the same area:",
        chain(
            r"\text{area}(a, b)",
            "area(a, b)",
            "area(b, a)",
            r"\text{area}(b, a)",
        ),
    ),
    Entry(
        "displayg2areas",
        "# so `signed_area(b, a) + signed_area(a, b)` is $0$,",
        "# so `signed_area(b, a)` is minus `signed_area(a, b)`,",
        chain(
            r"\text{signed area}(b, a)",
            "signed_area(b, a)",
            "-signed_area(a, b)",
            r"-\text{signed area}(a, b)",
        ),
    ),
    Entry(
        "displayg2areas",
        "# and the two add back up to $\\vec{\\mathbf{a}}$ (their sum minus $\\vec{\\mathbf{a}}$ is\n# $0$):",
        "# and the two add back up to $\\vec{\\mathbf{a}}$:",
        chain(r"\text{along} + \text{across}", "a_par + a_perp", "a_num", A),
    ),
    Entry(
        "displayg2areas",
        "# $\\vec{\\mathbf{a}} * \\vec{\\mathbf{b}}$. Their sum minus the product:",
        "# $\\vec{\\mathbf{a}} * \\vec{\\mathbf{b}}$:",
        chain(
            r"\text{the two products added}",
            "a_par * b_num + a_perp * b_num",
            "a_num * b_num",
            rf"{A} * {B}",
        ),
    ),
    Entry(
        "displayg2transforms",
        "# A transform followed by its inverse is back where it started, so the round trip\n# minus $\\vec{\\mathbf{w}}$ is $0$:",
        "# A transform followed by its inverse is back where it started:",
        chain(r"\text{the round trip}", ROUND_TRIP, "w", r"\vec{\mathbf{w}}"),
    ),
    Entry(
        "displaygraded",
        "# The versor sandwich minus `projection_rotation`'s answer is $0$:",
        "# The versor sandwich is `projection_rotation`'s answer:",
        chain(
            r"R * \vec{\mathbf{w}} * R^{-1}",
            "R * w * R.inverse()",
            "projection_rotation(from_vector=frm, to_vector=to)(w)",
            r"\text{the projection rotation}",
        ),
    ),
    Entry(
        "displayg3measures",
        "# The two are negatives of each other, so their sum simplifies to $0$:",
        "# The two are negatives of each other:",
        chain(
            r"\text{signed volume}(b, a, c)",
            "signed_volume(b_vec, a_vec, c_vec)",
            "-signed_volume(a_vec, b_vec, c_vec)",
            r"-\text{signed volume}(a, b, c)",
        ),
    ),
    Entry(
        "displayg3measures",
        "# Lagrange's identity, left side minus right side, simplified:",
        "# Lagrange's identity, the left side equal to the right:",
        LAGRANGE,
    ),
    Entry(
        "displayg3measures",
        "# and the squared sizes, subtracted:",
        "# and its squared size is the product of the squared lengths:",
        SIZES,
    ),
]
# The four round trips of the two frame notebooks share their wording.
ENTRIES += [
    entry
    for notebook in ("frame-qr-2d", "frame-qr-3d")
    for entry in (
        Entry(
            notebook,
            "# minus $\\vec{\\mathbf{x}}$:",
            "# which is $\\vec{\\mathbf{x}}$:",
            chain(
                rf"(f^{{-1}} \circ f)({X})",
                "(inverse(f) @ f)(general)",
                "general",
                X,
            ),
        ),
        Entry(
            notebook,
            "# minus $\\vec{\\mathbf{y}}$:",
            "# which is $\\vec{\\mathbf{y}}$:",
            chain(
                rf"(f \circ f^{{-1}})({Y})",
                "(f @ inverse(f))(general)",
                "general",
                Y,
            ),
        ),
    )
]


def apply(entry: Entry) -> None:
    """Replace one entry's Markdown and the code cell that follows it."""
    path: pathlib.Path = REPOSITORY / "notebooks" / f"{entry.notebook}.py"
    text: str = path.read_text()
    if text.count(entry.old_markdown) != 1:
        raise SystemExit(
            f"{path.name}: found {text.count(entry.old_markdown)} of "
            f"{entry.old_markdown[:60]!r}",
        )
    start: int = text.index(entry.old_markdown)
    # an old_markdown that already runs into its code cell names the cell exactly
    code_marker: str = "\n# %%\n"
    code_start: int = (
        start + entry.old_markdown.index(code_marker) + len(code_marker)
        if code_marker in entry.old_markdown
        else text.index(code_marker, start) + len(code_marker)
    )
    following: int = text.find("\n# %%", code_start)
    code_end: int = len(text) if following == -1 else following
    path.write_text(
        text[:start]
        + entry.new_markdown
        + "\n\n# %%\n"
        + entry.new_code
        + "\n"
        + text[code_end:],
    )


def main() -> int:
    """Apply every entry, in order."""
    entry: Entry
    # every marker is checked before any file is written
    missing: list[str] = [
        f"{entry.notebook}: {count} of {entry.old_markdown[:60]!r}"
        for entry in ENTRIES
        if (
            count := (REPOSITORY / "notebooks" / f"{entry.notebook}.py")
            .read_text()
            .count(entry.old_markdown)
        )
        != 1
    ]
    if missing:
        raise SystemExit("\n".join(missing))
    for entry in ENTRIES:
        apply(entry)
    print(f"{len(ENTRIES)} cells rewritten")  # noqa: T201 -- the tool's summary
    return 0


if __name__ == "__main__":
    sys.exit(main())
