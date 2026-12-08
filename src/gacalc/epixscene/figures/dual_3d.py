"""The live figure of ``notebooks/dual-3d.py``: the plane of two vectors in space and
the dual of their wedge, standing straight out of it.

CC0, like the other figure helpers.
"""

from __future__ import annotations

__all__: list[str] = ["dual"]

from gacalc.epixscene.figures import PlotValues, point_at
from gacalc.epixscene.frame_scene import (
    BLUE,
    ORIGIN3,
    PURPLE,
    LabelPos,
    PendingFigure,
    Point,
    angle_mark,
    arrow,
    coordinate_grid,
    patch,
    right_angle,
    scene_3d,
)
from gacalc.g3 import Vector


def dual(
    a: Vector,
    b: Vector,
    r: Vector,
    d: Vector,
    values: PlotValues,
    lower_left: Point,
    upper_right: Point,
) -> PendingFigure:
    """The plane of ``a`` and ``b``, ``r`` (blue), and the dual ``d`` (purple)."""
    P_A: Point = point_at(value=a, values=values)
    P_B: Point = point_at(value=b, values=values)
    P_R: Point = point_at(value=r, values=values)
    P_D: Point = point_at(value=d, values=values)
    fig: PendingFigure
    with scene_3d(lower_left=lower_left, upper_right=upper_right) as fig:
        coordinate_grid()
        patch(corners=[Point(x=0, y=0, z=0), P_A, P_A + P_B, P_B])
        angle_mark(first=P_A, second=P_B, text=r"$\theta$", turn=True)
        arrow(head=P_A, text=r"$\vec{\mathbf{a}}$", align=LabelPos.b)
        arrow(head=P_B, text=r"$\vec{\mathbf{b}}$")
        arrow(head=P_R, color=BLUE, text=r"$\vec{\mathbf{r}}$", align=LabelPos.l)
        arrow(head=P_D, color=PURPLE, text=r"$\vec{\mathbf{d}}$")
        right_angle(corner=ORIGIN3, toward_a=P_A, toward_b=P_D)
        right_angle(corner=ORIGIN3, toward_a=P_B, toward_b=P_D)
        right_angle(corner=ORIGIN3, toward_a=P_A, toward_b=P_R)
    return fig
