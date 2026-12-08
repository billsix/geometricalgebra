"""The live figures of ``notebooks/reflection-3d.py``: ``x`` reflected across a line
through ``a`` and across a plane ``B``, and the plane's reflection as the one across its
normal ``n`` turned around.

CC0, like the other figure helpers.
"""

from __future__ import annotations

__all__: list[str] = ["across_line", "across_normal", "in_plane"]

from gacalc.epixscene.figures import PlotValues, point_at
from gacalc.epixscene.frame_scene import (
    BLUE,
    GREEN,
    ORIGIN3,
    PURPLE,
    LabelPos,
    PendingFigure,
    Point,
    arrow,
    dashed_arrow,
    patch,
    right_angle,
    scene_3d,
)
from gacalc.g3 import Vector

# the frame of the figure across the line
LOWER_LEFT: Point = Point(x=-3.0, y=-2.4)
UPPER_RIGHT: Point = Point(x=4.0, y=3.0)


def across_line(
    x: Vector,
    a: Vector,
    projection_a: Vector,
    across_a: Vector,
    values: PlotValues,
) -> PendingFigure:
    """The reflection across the line through ``a``: the projection (green) plus the
    rejection turned around (blue)."""
    P_X: Point = point_at(value=x, values=values)
    P_A: Point = point_at(value=a, values=values)
    P_PROJECTION_A: Point = point_at(value=projection_a, values=values)
    P_ACROSS_A: Point = point_at(value=across_a, values=values)
    fig: PendingFigure
    with scene_3d(lower_left=LOWER_LEFT, upper_right=UPPER_RIGHT) as fig:
        dashed_arrow(tail=-1 * P_A, head=P_A)
        arrow(head=P_PROJECTION_A, color=GREEN, width=2.4)
        arrow(head=P_X, tail=P_PROJECTION_A, color=BLUE)
        arrow(head=P_ACROSS_A, tail=P_PROJECTION_A, color=BLUE)
        right_angle(
            corner=P_PROJECTION_A,
            toward_a=P_PROJECTION_A,
            toward_b=P_X - P_PROJECTION_A,
        )
        arrow(head=P_X, text=r"$\vec{\mathbf{x}}$")
        arrow(head=P_A, text=r"$\vec{\mathbf{a}}$", align=LabelPos.b)
        arrow(head=P_ACROSS_A, color=PURPLE, text=r"reflection")
    return fig


def in_plane(
    x: Vector,
    p: Vector,
    q: Vector,
    projection_plane: Vector,
    mirror: Vector,
    values: PlotValues,
) -> PendingFigure:
    """The mirror image in the plane of ``p`` and ``q``: the projection (green) plus
    the rejection turned around (blue)."""
    P_X: Point = point_at(value=x, values=values)
    P_P: Point = point_at(value=p, values=values)
    P_Q: Point = point_at(value=q, values=values)
    P_PROJECTION_B: Point = point_at(value=projection_plane, values=values)
    P_IN_B: Point = point_at(value=mirror, values=values)
    fig: PendingFigure
    with scene_3d(
        lower_left=Point(x=-3.0, y=-3.0),
        upper_right=Point(x=4.0, y=3.0),
    ) as fig:
        patch(corners=[-1 * P_P - P_Q, P_P - P_Q, P_P + P_Q, P_Q - P_P])
        arrow(head=P_PROJECTION_B, color=GREEN, width=2.4)
        arrow(head=P_X, tail=P_PROJECTION_B, color=BLUE)
        arrow(head=P_IN_B, tail=P_PROJECTION_B, color=BLUE)
        right_angle(
            corner=P_PROJECTION_B,
            toward_a=-1 * P_PROJECTION_B,
            toward_b=P_X - P_PROJECTION_B,
        )
        arrow(head=P_X, text=r"$\vec{\mathbf{x}}$")
        arrow(head=P_IN_B, color=PURPLE, text=r"mirror image")
    return fig


def across_normal(
    x: Vector,
    p: Vector,
    q: Vector,
    n: Vector,
    mirror: Vector,
    across_n: Vector,
    values: PlotValues,
) -> PendingFigure:
    """The normal ``n`` (blue) of the plane, the mirror image in the plane (purple),
    and the reflection across ``n`` (green)."""
    P_X: Point = point_at(value=x, values=values)
    P_P: Point = point_at(value=p, values=values)
    P_Q: Point = point_at(value=q, values=values)
    P_IN_B: Point = point_at(value=mirror, values=values)
    P_N: Point = point_at(value=n, values=values)
    P_ACROSS_N: Point = point_at(value=across_n, values=values)
    fig: PendingFigure
    with scene_3d(
        lower_left=Point(x=-3.0, y=-3.0),
        upper_right=Point(x=4.0, y=4.6),
    ) as fig:
        patch(corners=[-1 * P_P - P_Q, P_P - P_Q, P_P + P_Q, P_Q - P_P])
        arrow(head=P_N, color=BLUE, text=r"$\vec{\mathbf{n}}$", align=LabelPos.l)
        right_angle(corner=ORIGIN3, toward_a=P_P, toward_b=P_N)
        right_angle(corner=ORIGIN3, toward_a=P_Q, toward_b=P_N)
        arrow(head=P_X, text=r"$\vec{\mathbf{x}}$")
        arrow(head=P_IN_B, color=PURPLE, text=r"mirror in $B$")
        arrow(head=P_ACROSS_N, color=GREEN, text=r"across $\vec{\mathbf{n}}$")
    return fig
