"""Replace each equality-check cell of the reference notebooks with a stated identity.

Each entry names a notebook and the index of the code cell that calls
``show_difference`` (cells are split at ``# %%``). The Markdown cell before it is
replaced with the new prose, and the code cell with the given code, or removed when
the code is ``None``. One-shot: the indices describe the tree before the run, so a
second run finds no ``show_difference`` call at them and stops.
"""

from __future__ import annotations

import pathlib
import re

NOTEBOOKS: pathlib.Path = pathlib.Path(__file__).resolve().parents[3] / "notebooks"
PROOFS: str = "proofs/GacalcProofs"
TO_WRITE: str = "(proof: to be written)"


def proof(theorem: str, lean_file: str) -> str:
    """The sentence that cites a Lean theorem."""
    return f"Proof: `{theorem}` in `{PROOFS}/{lean_file}`."


def vec(name: str) -> str:
    """A vector in the book's notation."""
    return rf"\vec{{\mathbf{{{name}}}}}"


A: str = vec("a")
B: str = vec("b")
P: str = vec("p")
Q: str = vec("q")
V: str = vec("v")
W: str = vec("w")
E1: str = vec("e") + "_1"
E2: str = vec("e") + "_2"

ENTRIES: dict[str, list[tuple[int, str, str | None]]] = {
    "reference-cross-product": [
        (
            19,
            rf"The cross product is that wedge times $I^{{-1}}$: ${P} \times {Q} = ({P} "
            rf"\wedge {Q}) * I^{{-1}}$. That is its definition in the Lean proofs: `cross` "
            f"in `{PROOFS}/Cross.lean`.",
            None,
        ),
        (
            25,
            rf"Its length is the area of the parallelogram: $|{P} \times {Q}| = |{P} "
            rf"\wedge {Q}|$. " + proof("normSq_dual_of_isBivector", "Reflect.lean"),
            None,
        ),
        (
            29,
            "### With a third vector: the scalar triple product\n\n"
            rf"The dot product of a third vector ${W}$ with the cross product is the "
            rf"signed volume of the box the three span, ${W} \cdot ({P} \times {Q}) = "
            rf"\det({P}, {Q}, {W})$, which gacalc also computes as "
            "`p.signed_volume(q, w)`. "
            + proof("dot_cross_eq_signedVolume", "Cross.lean"),
            'w: g3.Vector = g3.G.symbolic_vector(prefix="w")\nw.dot(cross)',
        ),
    ],
    "reference-dot-product": [
        (
            11,
            rf"It is the plain-number part of the product: ${A} \cdot {B} = \langle {A} "
            rf"* {B} \rangle_0$. "
            + proof("dot_eq_rVectorPart_zero", "GradeProjection.lean"),
            None,
        ),
        (
            13,
            rf"It is also ${A}$ times the projection of ${B}$ onto ${A}$: ${A} \cdot {B} "
            rf"= {A} * \operatorname{{proj}}_{{{A}}}({B})$. "
            + proof("mul_proj_eq_dot", "Bootstrap2D.lean"),
            None,
        ),
        (
            28,
            rf"It is ${V}$ turned a quarter turn, $-v_2 * {E1} + v_1 * {E2}$, times the "
            rf"number in $B$, $a_1 * b_2 - a_2 * b_1$. {TO_WRITE}",
            None,
        ),
        (
            42,
            "As in the plane, it is the plain-number part of the product. "
            + proof("dot_eq_rVectorPart_zero", "GradeProjection.lean"),
            None,
        ),
        (
            50,
            rf"That is $({W} \cdot {P}) * {Q} - ({W} \cdot {Q}) * {P}$. {TO_WRITE}",
            None,
        ),
    ],
    "reference-dual": [
        (
            11,
            rf"That is ${A} * I^{{-1}}$, the definition of the dual. Proof of the "
            f"coordinates: `dual_vec` in `{PROOFS}/G2.lean`.",
            None,
        ),
        (
            29,
            rf"That vector is the cross product ${P} \times {Q}$, which the Lean proofs "
            f"define as this dual: `cross` in `{PROOFS}/Cross.lean`.",
            None,
        ),
    ],
    "reference-exponential": [
        (
            7,
            rf"A vector times that rotor is the vector turned by $\theta$: ${V} * "
            rf"e^{{\theta * ({E1} * {E2})}}$ is `v.rotate(theta)`. Proof: "
            f"`expBivector_eq_fullAngleRotor` in `{PROOFS}/Exp.lean` with "
            f"`vec_mul_fullAngleRotor` in `{PROOFS}/Rotation2D.lean`.",
            'v: g2.Vector = g2.G.symbolic_vector(prefix="v")\n(v * turn).simplified()',
        ),
    ],
    "reference-geometric-product": [
        (
            23,
            rf"The plain number is the dot product and the other part is the wedge: "
            rf"${A} * {B} = {A} \cdot {B} + {A} \wedge {B}$. "
            + proof("mul_eq_dot_add_wedge", "G2.lean"),
            None,
        ),
        (
            32,
            "That is the product of the two squared lengths, Lagrange's identity. "
            + proof("lagrange_2d", "Lagrange.lean"),
            None,
        ),
        (
            48,
            "As in the plane, it is the dot product plus the wedge. "
            + proof("mul_eq_dot_add_wedge", "G3.lean"),
            None,
        ),
        (
            50,
            "The unit of volume commutes with every vector, so with every "
            rf"multivector: $I * {P} = {P} * I$. " + proof("I_mul_comm", "G3.lean"),
            None,
        ),
    ],
    "reference-magnitude": [
        (
            15,
            rf"Take ${A}$ as the base. The height is the rejection of ${B}$ from ${A}$, "
            rf"the part of ${B}$ at a right angle to ${A}$, and ${A}$ times it is the "
            rf"wedge: ${A} * \operatorname{{rej}}_{{{A}}}({B}) = {A} \wedge {B}$. "
            + proof("mul_reject_eq_wedge", "Bootstrap2D.lean"),
            "height: g2.Vector = b.rejected_away_from(a)\nheight",
        ),
        (
            20,
            rf"That is the product of the two lengths, $|{A}| * |{B}|$. "
            + proof("lagrange_2d", "Lagrange.lean"),
            None,
        ),
        (
            30,
            "### A versor\n\n"
            rf"As in the plane, the magnitude of $R = {P} * {Q}$ is $|{P}| * |{Q}|$. "
            + proof("lagrange_3d", "Lagrange.lean"),
            None,
        ),
    ],
    "reference-projection-rejection": [
        (
            11,
            r"Both coordinates share one number, $\frac{a_1 * b_1 + a_2 * b_2}{a_1^2 + "
            rf"a_2^2}}$, so the projection is that number times ${A}$. "
            + proof("proj_eq_dot_mul_inverse", "Bootstrap2D.lean"),
            None,
        ),
        (
            15,
            r"It is the number $\frac{a_1 * b_2 - a_2 * b_1}{a_1^2 + a_2^2}$ times "
            rf"${A}$ turned a quarter turn, $-a_2 * {E1} + a_1 * {E2}$. {TO_WRITE}",
            None,
        ),
        (
            41,
            rf"The projection is what is left of ${W}$, "
            rf"$\operatorname{{proj}}_{{B}}({W}) = {W} - \operatorname{{rej}}_{{B}}({W})$. "
            "Its coordinates are not printed here: with every coordinate a symbol "
            "they fill fourteen lines. The call is `w.projected_onto(B)`. "
            + proof("project_eq_sub_reject", "Projection3D.lean"),
            None,
        ),
    ],
    "reference-reciprocal-frame": [
        (
            13,
            rf"That is ${B} * ({A} \wedge {B})^{{-1}}$. Proof of the coordinates: "
            f"`recip1_vec` in `{PROOFS}/ReciprocalFrame2D.lean`.",
            None,
        ),
        (
            25,
            rf"That is ${Q} \times {W}$ divided by the signed volume. {TO_WRITE}",
            None,
        ),
    ],
    "reference-reflection": [
        (
            11,
            rf"It is twice the projection of ${A}$ onto ${B}$, minus ${A}$: "
            r"$\frac{2 * (a_1 * b_1 + a_2 * b_2)}{b_1^2 + b_2^2} * "
            rf"{B} - {A}$. " + proof("reflectVec_eq", "Reflect.lean"),
            None,
        ),
        (
            13,
            rf"It is also the product ${B} * {A} * {B}^{{-1}}$. "
            + proof("reflectVec_eq_sandwich", "Reflect.lean"),
            None,
        ),
        (
            21,
            rf"Its reflection in the line of ${P}$ is twice the projection minus "
            rf"${W}$. " + proof("reflectVec_eq", "Reflect.lean"),
            "w.reflected_across(p).simplified()",
        ),
        (
            25,
            "### A vector in any plane\n\n"
            rf"The plane of ${P}$ and ${Q}$ is $B = {P} \wedge {Q}$. With every "
            "coordinate a symbol the reflection's coordinates fill many lines, so they "
            "are not printed here. The call is `w.reflected_across(B)`. It is the "
            "projection onto the plane minus the rejection from it, which is how the "
            f"Lean proofs define it: `reflectPlane` in `{PROOFS}/Reflect.lean`.",
            "B: g3.Bivector = (p ^ q).simplified()\n"
            "reflection_in_plane: g3.Vector = w.reflected_across(B).simplified()",
        ),
    ],
    "reference-reverse": [
        (
            15,
            rf"That is the product in the other order, ${B} * {A}$. "
            + proof("reverse_mul_vec", "G2.lean"),
            "b * a",
        ),
        (
            31,
            "### A versor\n\n"
            rf"The reverse of $R = {P} * {Q}$ is ${Q} * {P}$. Proof: `reverse_mul` in "
            f"`{PROOFS}/Sandwich.lean` with `reverse_vec` in `{PROOFS}/G3.lean`.",
            "R_space: g3.Versor = p * q\nR_space.reverse()",
        ),
    ],
    "reference-rotation": [
        (
            9,
            rf"That is ${V}$ times the unit of area, which gacalc names `e_12`. "
            f"{TO_WRITE}",
            "v * g2.e_12",
        ),
        (
            13,
            rf"That is ${V} * (\cos(\theta) + \sin(\theta) * {E1} * {E2})$. "
            + proof("vec_mul_fullAngleRotor", "Rotation2D.lean"),
            "turn: g2.Versor = g2.Scalar(sympy.cos(theta)) + "
            "g2.Scalar(sympy.sin(theta)) * g2.e_12\n(v * turn).simplified()",
        ),
    ],
    "reference-scalar-product-contractions": [
        (
            13,
            "A vector into a bivector gives a vector, the same as their dot product "
            rf"${A} \cdot B$. {TO_WRITE}",
            "(a < B).simplified()",
        ),
        (
            25,
            "### The left contraction\n\n"
            "A vector into a bivector gives a vector, the same as their dot product. "
            f"{TO_WRITE}",
            "(w < B_space).simplified()",
        ),
    ],
    "reference-wedge-product": [
        (
            11,
            rf"It is the grade-2 part of the product ${A} * {B}$. "
            + proof("wedge_eq_rVectorPart_two", "GradeProjection.lean"),
            None,
        ),
        (
            13,
            rf"It is also ${A}$ times the rejection of ${B}$ from ${A}$. "
            + proof("mul_reject_eq_wedge", "Bootstrap2D.lean"),
            None,
        ),
        (
            32,
            "As in the plane, it is the grade-2 part of the product. "
            + proof("wedge_eq_rVectorPart_two", "GradeProjection.lean"),
            None,
        ),
        (
            38,
            "The number in it is the signed volume of the box the three vectors "
            rf"span, the determinant $\det({W}, {P}, {Q})$, which gacalc computes as "
            "`w.signed_volume(p, q)`. Proof that the squares agree: "
            f"`normSq_wedge3_eq_signedVolume_sq` in `{PROOFS}/Measures.lean`; for the "
            "sign, (proof: to be written)",
            "w.signed_volume(p, q)",
        ),
    ],
}


def main() -> None:
    """Rewrite every listed notebook in place."""
    stem: str
    entries: list[tuple[int, str, str | None]]
    for stem, entries in ENTRIES.items():
        path: pathlib.Path = NOTEBOOKS / f"{stem}.py"
        cells: list[str] = re.split(r"(?m)^(?=# %%)", path.read_text())
        index: int
        prose: str
        code: str | None
        # last cell first, so the earlier indices stay valid
        for index, prose, code in sorted(entries, reverse=True):
            if "show_difference(" not in cells[index]:
                raise SystemExit(f"{stem}: cell {index} has no show_difference call")
            commented: str = "\n".join(
                "#" if line == "" else f"# {line}" for line in prose.split("\n")
            )
            cells[index - 1] = f"# %% [markdown]\n{commented}\n\n"
            if code is None:
                del cells[index]
            else:
                cells[index] = f"# %%\n{code}\n\n"
        text: str = "".join(cells)
        if "show_difference(" not in text:
            text = re.sub(r",\s*show_difference\b", "", text)
            text = re.sub(r"\bshow_difference,\s*", "", text)
            text = re.sub(
                r"(?m)^from gacalc\.nbdisplay import show_difference\n", "", text
            )
        path.write_text(text)
        print(f"{stem}: {len(entries)} checks replaced")


if __name__ == "__main__":
    main()
