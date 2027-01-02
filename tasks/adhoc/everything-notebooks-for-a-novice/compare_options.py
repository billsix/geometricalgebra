# Copyright (c) 2025-2027 William Emerison Six
# SPDX-License-Identifier: LGPL-2.1-only
"""Write one proof of ``everything-in-2d`` as the task's options B and D would.

The proof is "the dot keeps p and loses r". The notebook's cell as it is now gives the
LaTeX that both have to reproduce. Run with ``python`` in the
project's container (``make shell-exec``), from the repository root.
"""

import dataclasses
import pathlib

from gacalc.base import MultiVectorBase
from gacalc.g2 import G, Vector, e_1, e_2
from gacalc.nbdisplay import proof_latex

A: str = r"\vec{\mathbf{a}}"
P: str = r"\vec{\mathbf{p}}"
R: str = r"\vec{\mathbf{r}}"
X: str = r"\vec{\mathbf{x}}"
INVERSE: str = rf"{A}^{{-1}}"


def dot_keeps_the_part_along(*, x: Vector, a: Vector) -> str:
    """Option B: the whole proof, from the two vectors it is about."""
    p: Vector = (x.dot(a) * a.inverse()).simplified()
    r: Vector = (x - p).simplified()
    return proof_latex(
        rf"({X} \cdot {A}) * {INVERSE}",
        x.dot(a) * a.inverse(),
        (
            rf"(({P} + {R}) \cdot {A}) * {INVERSE}",
            (p + r).dot(a) * a.inverse(),
            rf"${X}$ is the sum of its two parts",
        ),
        (
            rf"({P} \cdot {A} + {R} \cdot {A}) * {INVERSE}",
            (p.dot(a) + r.dot(a)) * a.inverse(),
            r"the dot distributes over a sum",
        ),
        (
            rf"({P} \cdot {A}) * {INVERSE}",
            p.dot(a) * a.inverse(),
            rf"${R}$ is perpendicular to ${A}$",
        ),
        (
            rf"({P} * {A}) * {INVERSE}",
            (p * a) * a.inverse(),
            rf"${P}$ is parallel to ${A}$, so the product is all dot",
        ),
        (
            rf"{P} * ({A} * {INVERSE})",
            p * (a * a.inverse()),
            r"grouping does not matter",
        ),
        (P, p, rf"${A} * {INVERSE} = 1$"),
    )


@dataclasses.dataclass(frozen=True)
class Written:
    """Option D: a value that remembers how it was written."""

    tex: str
    value: MultiVectorBase
    # "atom" needs no parentheses, "sum" needs them everywhere but in a sum
    shape: str = "atom"

    def _inside(self, *bare: str) -> str:
        return self.tex if self.shape in ("atom", *bare) else f"({self.tex})"

    def __add__(self, other: "Written") -> "Written":
        tex: str = f"{self.tex} + {other.tex}"
        return Written(tex, self.value + other.value, "sum")

    def __mul__(self, other: "Written") -> "Written":
        tex: str = f"{self._inside()} * {other._inside()}"
        return Written(tex, self.value * other.value, "product")

    def dot(self, other: "Written") -> "Written":
        tex: str = rf"{self._inside()} \cdot {other._inside()}"
        return Written(tex, self.value.dot(other.value), "product")

    def inverse(self) -> "Written":
        return Written(f"{self._inside()}^{{-1}}", self.value.inverse())


def written_proof(start: Written, *lines: tuple[Written, str]) -> str:
    """Option D's display: the LaTeX of each line comes from the line itself."""
    return proof_latex(
        start.tex,
        start.value,
        *((line.tex, line.value, reason) for line, reason in lines),
    )


def main() -> None:
    """Print whether each option displays what the notebook displays now."""
    x: Vector = G.symbolic_vector(prefix="x")
    a: Vector = G.symbolic_vector(prefix="a")
    named: str = dot_keeps_the_part_along(x=x, a=a)
    p_value: Vector = (x.dot(a) * a.inverse()).simplified()
    wx: Written = Written(X, x)
    wa: Written = Written(A, a)
    p: Written = Written(P, p_value)
    r: Written = Written(R, (x - p_value).simplified())
    written: str = written_proof(
        wx.dot(wa) * wa.inverse(),
        ((p + r).dot(wa) * wa.inverse(), rf"${X}$ is the sum of its two parts"),
        ((p.dot(wa) + r.dot(wa)) * wa.inverse(), "the dot distributes over a sum"),
        (p.dot(wa) * wa.inverse(), rf"${R}$ is perpendicular to ${A}$"),
        (
            (p * wa) * wa.inverse(),
            rf"${P}$ is parallel to ${A}$, so the product is all dot",
        ),
        (p * (wa * wa.inverse()), "grouping does not matter"),
        (p, rf"${A} * {INVERSE} = 1$"),
    )
    # the notebook's own cell, run as it is written there
    shown: list[str] = []
    source: str = pathlib.Path("notebooks/everything-in-2d.py").read_text()
    cell: str = source.split("# twin: GacalcProofs.G2.project_line_add\n")[-1]
    exec(  # noqa: S102 (the repository's own notebook cell)
        cell.split("\n# %%")[0],
        {
            "show_proof": lambda *args: shown.append(proof_latex(*args)),
            "x": x,
            "a": a,
            "x_along": p.value,
            "x_across": r.value,
        },
    )
    print("named function == notebook cell:", named == shown[0])
    print("written values == notebook cell:", written == shown[0])
    other: str = dot_keeps_the_part_along(x=2 * e_1 + 3 * e_2, a=e_1 + e_2)
    print("named function also proves it for a reader's own vectors:", other == named)
    q: Written = Written(r"\vec{\mathbf{q}}", a)
    print("x * p * q, as written values print it:", (wx * p * q).tex)


if __name__ == "__main__":
    main()
