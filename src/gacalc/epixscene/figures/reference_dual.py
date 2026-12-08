"""The live figures of ``notebooks/reference-dual.py``: the dual of a vector in the
plane, and the dual of a bivector in space.

CC0, like the other figure helpers.
"""

from __future__ import annotations

__all__: list[str] = ["plane", "space"]

from gacalc import g2, g3
from gacalc.epixscene.bootstrap_live import BLACK, scene_around
from gacalc.epixscene.figures import PlotValues, point_at
from gacalc.epixscene.frame_scene import (
    BLUE,
    LabelPos,
    PendingFigure,
    Point,
    arrow,
    hidden_axes,
    plane_grid,
    right_angle,
    scene_3d,
)


def plane(a: g2.Vector, a_dual: g2.Vector, values: PlotValues) -> PendingFigure:
    """``a`` and its dual (blue), a quarter turn clockwise from it."""
    P_A: Point = point_at(value=a, values=values)
    P_DUAL: Point = point_at(value=a_dual, values=values)
    fig: PendingFigure
    with scene_around(points=[P_A, P_DUAL], unit_circle=True) as fig:
        arrow(head=P_A, color=BLACK, text=r"$\vec{\mathbf{a}}$")
        arrow(head=P_DUAL, color=BLUE, text=r"$\vec{\mathbf{a}}^{*}$")
        right_angle(corner=Point(x=0, y=0), toward_a=P_A, toward_b=P_DUAL)
    return fig


def space(
    p: g3.Vector,
    q: g3.Vector,
    normal: g3.Vector,
    values: PlotValues,
    lower_left: Point,
    upper_right: Point,
) -> PendingFigure:
    """The plane of ``p`` and ``q``, and the dual of their wedge (blue) standing out of
    it."""
    P_P: Point = point_at(value=p, values=values)
    P_Q: Point = point_at(value=q, values=values)
    P_NORMAL: Point = point_at(value=normal, values=values)
    fig: PendingFigure
    with scene_3d(lower_left=lower_left, upper_right=upper_right) as fig:
        plane_grid(a=P_P, b=P_Q, extent=1)
        hidden_axes()
        arrow(
            head=P_P,
            text=r"$\vec{\mathbf{p}}$",
            offset=Point(x=4, y=-6),
            align=LabelPos.b,
        )
        arrow(head=P_Q, text=r"$\vec{\mathbf{q}}$")
        arrow(
            head=P_NORMAL,
            color=BLUE,
            text=r"$B^{*}$",
            offset=Point(x=-6, y=4),
            align=LabelPos.l,
        )
        right_angle(corner=Point(x=0, y=0, z=0), toward_a=P_P, toward_b=P_NORMAL)
    return fig
