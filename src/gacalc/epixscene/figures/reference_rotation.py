"""The live figures of ``notebooks/reference-rotation.py``: a rotation by an angle in
the plane, and in a coordinate plane of space.

CC0, like the other figure helpers.
"""

from __future__ import annotations

__all__: list[str] = ["plane", "space"]

from gacalc import g2, g3
from gacalc.base import MultiVectorBase
from gacalc.epixscene.bootstrap_live import BLACK, scene_around
from gacalc.epixscene.figures import (
    SPACE_LOWER_LEFT,
    SPACE_UPPER_RIGHT,
    PlotValues,
    point_at,
)
from gacalc.epixscene.frame_scene import (
    BLUE,
    LabelPos,
    PendingFigure,
    Point,
    angle_mark,
    arrow,
    dashed_arrow,
    hidden_axes,
    plane_grid,
    right_angle,
    scene_3d,
)


def plane(x: g2.Vector, rotated: g2.Vector, values: PlotValues) -> PendingFigure:
    """``x`` and ``x`` turned by ``theta`` (blue), with the angle marked."""
    P_X: Point = point_at(value=x, values=values)
    P_ROTATED: Point = point_at(value=rotated, values=values)
    fig: PendingFigure
    with scene_around(
        points=[P_X, P_ROTATED], unit_circle=True, relative_along=P_X
    ) as fig:
        angle_mark(first=P_X, second=P_ROTATED, text=r"$\theta$", turn=True)
        arrow(head=P_X, color=BLACK, text=r"$\vec{\mathbf{x}}$")
        arrow(
            head=P_ROTATED,
            color=BLUE,
            text=r"$R_{\theta}(\vec{\mathbf{x}})$",
        )
    return fig


def space(
    x_space: g3.Vector, turned: MultiVectorBase, values: PlotValues
) -> PendingFigure:
    """The ``e_12`` plane, ``x`` and ``x`` turned in that plane (blue), each dropped to
    the plane."""
    P_X_SPACE: Point = point_at(value=x_space, values=values)
    P_TURNED: Point = point_at(value=turned, values=values)
    P_X_SPACE_FOOT: Point = Point(x=P_X_SPACE.x1(), y=P_X_SPACE.x2(), z=0)
    P_TURNED_FOOT: Point = Point(x=P_TURNED.x1(), y=P_TURNED.x2(), z=0)
    fig: PendingFigure
    with scene_3d(lower_left=SPACE_LOWER_LEFT, upper_right=SPACE_UPPER_RIGHT) as fig:
        plane_grid(a=Point(x=1, y=0, z=0), b=Point(x=0, y=1, z=0))
        hidden_axes()
        dashed_arrow(tail=P_X_SPACE, head=P_X_SPACE_FOOT)
        dashed_arrow(tail=P_TURNED, head=P_TURNED_FOOT, color=BLUE)
        right_angle(
            corner=P_X_SPACE_FOOT,
            toward_a=-1 * P_X_SPACE_FOOT,
            toward_b=P_X_SPACE - P_X_SPACE_FOOT,
        )
        right_angle(
            corner=P_TURNED_FOOT,
            toward_a=-1 * P_TURNED_FOOT,
            toward_b=P_TURNED - P_TURNED_FOOT,
        )
        arrow(head=P_X_SPACE, text=r"$\vec{\mathbf{x}}$")
        arrow(
            head=P_TURNED,
            color=BLUE,
            text=r"$\vec{\mathbf{x}}$ turned",
            offset=Point(x=-6, y=4),
            align=LabelPos.l,
        )
    return fig
