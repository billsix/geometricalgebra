"""The live figure of ``notebooks/dual.py``: a vector in the plane and its dual, a
quarter turn away.

CC0, like the other figure helpers.
"""

from __future__ import annotations

__all__: list[str] = ["dual"]

from gacalc.epixscene.bootstrap_live import (
    BLACK,
    PURPLE,
    PendingFigure,
    Point,
    arrow,
    right_angle,
    scene_around,
)
from gacalc.epixscene.figures import PlotValues, point_at
from gacalc.g2 import Vector


def dual(a: Vector, a_dual: Vector, values: PlotValues) -> PendingFigure:
    """``a`` and its dual (purple), at a right angle to it."""
    P_A: Point = point_at(value=a, values=values)
    P_A_DUAL: Point = point_at(value=a_dual, values=values)
    fig: PendingFigure
    with scene_around(points=[P_A, P_A_DUAL], unit_circle=True) as fig:
        arrow(head=P_A, color=BLACK, text=r"$\vec{\mathbf{a}}$")
        arrow(head=P_A_DUAL, color=PURPLE, text=r"$\vec{\mathbf{a}} * I^{-1}$")
        right_angle(corner=Point(x=0, y=0), toward_a=P_A, toward_b=P_A_DUAL)
    return fig
