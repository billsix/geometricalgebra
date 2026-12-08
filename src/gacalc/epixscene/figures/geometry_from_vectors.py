"""The live figures of ``notebooks/geometry-from-vectors.py``: a segment and its
midpoint, the whole line through two points, a triangle's midsegment, and a
parallelogram's diagonals.

CC0, like the other figure helpers.
"""

from __future__ import annotations

__all__: list[str] = ["parallelogram", "segment", "triangle", "whole_line"]

import sympy

from gacalc.epixscene.bootstrap_live import (
    BLACK,
    BLUE,
    GREEN,
    PURPLE,
    LabelPos,
    PendingFigure,
    Point,
    arrow,
    note,
    scene_around,
)
from gacalc.epixscene.figures import PlotValues, point_at
from gacalc.epixscene.frame_scene import line
from gacalc.g2 import Vector
from gacalc.nbdisplay import at_values


def segment(a: Vector, b: Vector, m: Vector, values: PlotValues) -> PendingFigure:
    """The segment from ``a`` to ``b`` (purple) and its midpoint ``m``."""
    P_A: Point = point_at(value=a, values=values)
    P_B: Point = point_at(value=b, values=values)
    P_M: Point = point_at(value=m, values=values)
    fig: PendingFigure
    with scene_around(points=[P_A, P_B]) as fig:
        line(tail=P_A, head=P_B, color=PURPLE, width=3.0)
        arrow(head=P_A, color=BLACK, text=r"$\vec{\mathbf{a}}$", align=LabelPos.l)
        arrow(head=P_B, color=BLACK, text=r"$\vec{\mathbf{b}}$")
        note(
            at=P_M,
            text=r"$\vec{\mathbf{m}}$",
            color=PURPLE,
            offset=Point(x=4, y=6),
            align=LabelPos.tr,
        )
    return fig


def whole_line(
    a: Vector, b: Vector, segment_point: Vector, t: sympy.Symbol, values: PlotValues
) -> PendingFigure:
    """The line through ``a`` and ``b``: forward for ``t >= 0`` (green), back for
    ``t <= 0`` (blue)."""
    P_A: Point = point_at(value=a, values=values)
    P_B: Point = point_at(value=b, values=values)
    P_FORWARD: Point = point_at(value=at_values(segment_point, [(t, 2)]), values=values)
    P_BACK: Point = point_at(value=at_values(segment_point, [(t, -1)]), values=values)
    fig: PendingFigure
    with scene_around(points=[P_A, P_B, P_FORWARD, P_BACK], basis=False) as fig:
        arrow(tail=P_A, head=P_FORWARD, color=GREEN, text=r"$t \ge 0$")
        arrow(tail=P_A, head=P_BACK, color=BLUE, text=r"$t \le 0$", align=LabelPos.l)
        note(at=P_A, text=r"$\vec{\mathbf{a}}$", align=LabelPos.tr)
        note(at=P_B, text=r"$\vec{\mathbf{b}}$", align=LabelPos.tr)
    return fig


def triangle(
    a: Vector, b: Vector, c: Vector, m_ab: Vector, m_ac: Vector, values: PlotValues
) -> PendingFigure:
    """The triangle's sides chained tip to tail (green) and its midsegment
    (purple)."""
    P_A: Point = point_at(value=a, values=values)
    P_B: Point = point_at(value=b, values=values)
    P_C: Point = point_at(value=c, values=values)
    P_M_AB: Point = point_at(value=m_ab, values=values)
    P_M_AC: Point = point_at(value=m_ac, values=values)
    fig: PendingFigure
    with scene_around(points=[P_A, P_B, P_C], basis=False) as fig:
        arrow(tail=P_A, head=P_B, color=GREEN)
        arrow(tail=P_B, head=P_C, color=GREEN)
        arrow(tail=P_C, head=P_A, color=GREEN)
        line(tail=P_M_AB, head=P_M_AC, color=PURPLE, width=2.0)
        note(at=P_A, text=r"$\vec{\mathbf{a}}$", align=LabelPos.bl)
        note(at=P_B, text=r"$\vec{\mathbf{b}}$", align=LabelPos.br)
        note(at=P_C, text=r"$\vec{\mathbf{c}}$", align=LabelPos.t)
    return fig


def parallelogram(
    a: Vector, b: Vector, c_parallelogram: Vector, d: Vector, values: PlotValues
) -> PendingFigure:
    """The parallelogram ``a b c d``, its parallel sides green and its diagonals
    purple."""
    P_A: Point = point_at(value=a, values=values)
    P_B: Point = point_at(value=b, values=values)
    P_D: Point = point_at(value=d, values=values)
    P_C_PARALLELOGRAM: Point = point_at(value=c_parallelogram, values=values)
    fig: PendingFigure
    with scene_around(
        points=[P_A, P_B, P_C_PARALLELOGRAM, P_D],
        basis=False,
    ) as fig:
        arrow(tail=P_A, head=P_B, color=GREEN)
        arrow(tail=P_D, head=P_C_PARALLELOGRAM, color=GREEN)
        line(tail=P_B, head=P_C_PARALLELOGRAM)
        line(tail=P_A, head=P_D)
        line(tail=P_A, head=P_C_PARALLELOGRAM, color=PURPLE)
        line(tail=P_B, head=P_D, color=PURPLE)
        note(at=P_A, text=r"$\vec{\mathbf{a}}$", align=LabelPos.bl)
        note(at=P_B, text=r"$\vec{\mathbf{b}}$", align=LabelPos.br)
        note(at=P_C_PARALLELOGRAM, text=r"$\vec{\mathbf{c}}$", align=LabelPos.tr)
        note(at=P_D, text=r"$\vec{\mathbf{d}}$", align=LabelPos.tl)
    return fig
