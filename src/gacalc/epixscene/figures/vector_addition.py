"""The live figures of ``notebooks/vector-addition.py``: a sum as two paths around a
parallelogram, a difference, and a translation sliding the graph paper.

CC0, like the other figure helpers.
"""

from __future__ import annotations

__all__: list[str] = ["difference", "lattice", "total"]

from gacalc.epixscene.bootstrap_live import (
    BLACK,
    BLUE,
    GREEN,
    PURPLE,
    LabelPos,
    PendingFigure,
    Point,
    arrow,
    dashed_arrow,
    scene_around,
)
from gacalc.epixscene.figures import PlotValues, point_at
from gacalc.epixscene.frame_scene import GRAY_EDGE, line
from gacalc.g2 import Vector


def total(a: Vector, b: Vector, values: PlotValues) -> PendingFigure:
    """``a + b`` (purple), reached by ``a`` then ``b`` or by ``b`` then ``a``."""
    P_A: Point = point_at(value=a, values=values)
    P_B: Point = point_at(value=b, values=values)
    P_SUM: Point = point_at(value=a + b, values=values)
    fig: PendingFigure
    with scene_around(points=[P_A, P_B, P_SUM]) as fig:
        arrow(head=P_SUM, color=PURPLE, text=r"$\vec{\mathbf{a}} + \vec{\mathbf{b}}$")
        arrow(head=P_A, color=GREEN, text=r"$\vec{\mathbf{a}}$")
        arrow(head=P_SUM, tail=P_A, color=BLUE)
        arrow(head=P_B, color=BLUE, text=r"$\vec{\mathbf{b}}$", align=LabelPos.l)
        arrow(head=P_SUM, tail=P_B, color=GREEN)
    return fig


def difference(a: Vector, b: Vector, values: PlotValues) -> PendingFigure:
    """``a - b`` (purple), the arrow from ``b``'s tip to ``a``'s moved to the
    origin."""
    P_A: Point = point_at(value=a, values=values)
    P_B: Point = point_at(value=b, values=values)
    P_DIFFERENCE: Point = point_at(value=a - b, values=values)
    fig: PendingFigure
    with scene_around(points=[P_A, P_B, P_DIFFERENCE]) as fig:
        arrow(head=P_A, color=BLACK, text=r"$\vec{\mathbf{a}}$")
        arrow(head=P_B, color=BLUE, text=r"$\vec{\mathbf{b}}$", align=LabelPos.l)
        arrow(
            head=P_DIFFERENCE,
            color=PURPLE,
            text=r"$\vec{\mathbf{a}} - \vec{\mathbf{b}}$",
        )
        dashed_arrow(tail=P_B, head=P_A, color=PURPLE)
    return fig


def lattice(b: Vector, values: PlotValues) -> PendingFigure:
    """A patch of graph paper (gray) and the same patch slid by ``b`` (blue)."""
    P_SHIFT: Point = point_at(value=b, values=values)

    fig: PendingFigure
    with scene_around(
        points=[Point(x=2, y=2), Point(x=2, y=2) + P_SHIFT, P_SHIFT],
        ruled=False,
    ) as fig:
        k: int
        for k in range(3):
            line(tail=Point(x=k, y=0), head=Point(x=k, y=2), color=GRAY_EDGE)
            line(tail=Point(x=0, y=k), head=Point(x=2, y=k), color=GRAY_EDGE)
            line(
                tail=Point(x=k, y=0) + P_SHIFT,
                head=Point(x=k, y=2) + P_SHIFT,
                color=BLUE,
            )
            line(
                tail=Point(x=0, y=k) + P_SHIFT,
                head=Point(x=2, y=k) + P_SHIFT,
                color=BLUE,
            )
        arrow(head=P_SHIFT, color=PURPLE, text=r"$\vec{\mathbf{b}}$", align=LabelPos.l)
    return fig
