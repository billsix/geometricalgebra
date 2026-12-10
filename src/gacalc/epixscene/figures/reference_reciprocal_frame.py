"""The live figures of ``notebooks/reference-reciprocal-frame.py``: a frame and its
reciprocal frame in the plane, and one reciprocal vector of a frame in space.

CC0, like the other figure helpers.
"""

from __future__ import annotations

__all__: list[str] = ["plane", "space"]

from gacalc import g2, g3
from gacalc.base import MultiVectorBase
from gacalc.epixscene.bootstrap_live import BLACK, scene_around
from gacalc.epixscene.figures import PlotValues, point_at
from gacalc.epixscene.frame_scene import (
    BLUE,
    LabelPos,
    PendingFigure,
    Point,
    arrow,
    coordinate_grid,
    patch,
    right_angle,
    scene_3d,
)


def plane(
    a: g2.Vector,
    b: g2.Vector,
    a_reciprocal: MultiVectorBase,
    b_reciprocal: MultiVectorBase,
    values: PlotValues,
) -> PendingFigure:
    """The frame ``a``, ``b`` and its reciprocal frame (blue), each reciprocal vector
    at a right angle to the other frame vector."""
    P_A: Point = point_at(value=a, values=values)
    P_B: Point = point_at(value=b, values=values)
    P_A_RECIPROCAL: Point = point_at(value=a_reciprocal, values=values)
    P_B_RECIPROCAL: Point = point_at(value=b_reciprocal, values=values)
    fig: PendingFigure
    with scene_around(
        points=[P_A, P_B, P_A_RECIPROCAL, P_B_RECIPROCAL],
        basis=False,
        unit_circle=True,
        relative_along=P_A,
        relative_across=P_B,
    ) as fig:
        arrow(head=P_A, color=BLACK, text=r"$\vec{\mathbf{a}}$")
        arrow(head=P_B, color=BLACK, text=r"$\vec{\mathbf{b}}$")
        arrow(
            head=P_A_RECIPROCAL,
            color=BLUE,
            text=r"$\vec{\mathbf{a}}^1$",
            align=LabelPos.b,
        )
        arrow(
            head=P_B_RECIPROCAL,
            color=BLUE,
            text=r"$\vec{\mathbf{b}}^1$",
            offset=Point(x=-6, y=4),
            align=LabelPos.l,
        )
        right_angle(corner=Point(x=0, y=0), toward_a=P_A, toward_b=P_B_RECIPROCAL)
        right_angle(corner=Point(x=0, y=0), toward_a=P_A_RECIPROCAL, toward_b=P_B)
    return fig


def space(
    p: g3.Vector,
    q: g3.Vector,
    w: g3.Vector,
    p_reciprocal: MultiVectorBase,
    values: PlotValues,
    lower_left: Point,
    upper_right: Point,
) -> PendingFigure:
    """The frame ``p``, ``q``, ``w``, the parallelogram of ``q`` and ``w`` shaded, and
    ``p_reciprocal`` (blue) standing straight out of it."""
    P_P: Point = point_at(value=p, values=values)
    P_Q: Point = point_at(value=q, values=values)
    P_W: Point = point_at(value=w, values=values)
    P_P_RECIPROCAL: Point = point_at(value=p_reciprocal, values=values)
    fig: PendingFigure
    with scene_3d(
        lower_left=lower_left,
        upper_right=upper_right,
        scale_in=1.4,
        basis=False,
    ) as fig:
        coordinate_grid()
        patch(corners=[Point(x=0, y=0, z=0), P_Q, P_Q + P_W, P_W])
        arrow(
            head=P_Q,
            text=r"$\vec{\mathbf{q}}$",
            offset=Point(x=4, y=-6),
            align=LabelPos.b,
        )
        arrow(head=P_W, text=r"$\vec{\mathbf{w}}$")
        arrow(
            head=P_P,
            text=r"$\vec{\mathbf{p}}$",
            offset=Point(x=-6, y=4),
            align=LabelPos.l,
        )
        arrow(head=P_P_RECIPROCAL, color=BLUE, text=r"$\vec{\mathbf{p}}^1$")
        right_angle(corner=Point(x=0, y=0, z=0), toward_a=P_Q, toward_b=P_P_RECIPROCAL)
    return fig
