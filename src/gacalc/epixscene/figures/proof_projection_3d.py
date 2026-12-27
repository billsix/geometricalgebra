"""The live figures of ``notebooks/proof-projection-3d.py``: the projection of ``x``
onto ``a`` in space, found by turning ``a`` onto the ``e_1`` axis, keeping the ``e_1``
part, and turning back.

CC0, like the other figure helpers.
"""

from __future__ import annotations

__all__: list[str] = ["aligned", "back", "given", "keep_x"]

from gacalc.base import with_basis_names
from gacalc.epixscene.figures import PlotValues, point_at
from gacalc.epixscene.frame_scene import (
    BLUE,
    GREEN,
    ORIGIN3,
    LabelPos,
    PendingFigure,
    Point,
    arrow,
    coordinate_grid,
    dashed_arrow,
    note,
    right_angle,
    scene_3d,
)
from gacalc.g3 import Vector

# the frame of every figure
LOWER_LEFT: Point = Point(x=-2.6, y=-2.2)
UPPER_RIGHT: Point = Point(x=5.4, y=3.6)


def given(x: Vector, a: Vector, values: PlotValues) -> PendingFigure:
    """``x`` and ``a`` in space."""
    P_X: Point = point_at(value=x, values=values)
    P_A: Point = point_at(value=a, values=values)
    fig: PendingFigure
    with scene_3d(lower_left=LOWER_LEFT, upper_right=UPPER_RIGHT) as fig:
        coordinate_grid()
        arrow(head=P_X, text=r"$\vec{\mathbf{x}}$")
        arrow(head=P_A, text=r"$\vec{\mathbf{a}}$")
    return fig


def aligned(
    x: Vector, a: Vector, x_aligned: Vector, a_aligned: Vector, values: PlotValues
) -> PendingFigure:
    """``x`` and ``a`` (dashed) and the two turned so ``a`` lies on the ``e_1`` axis."""
    P_X: Point = point_at(value=x, values=values)
    P_A: Point = point_at(value=a, values=values)
    P_X_ALIGNED: Point = point_at(value=x_aligned, values=values)
    P_A_ALIGNED: Point = point_at(value=a_aligned, values=values)
    fig: PendingFigure
    with scene_3d(lower_left=LOWER_LEFT, upper_right=UPPER_RIGHT) as fig:
        coordinate_grid()
        dashed_arrow(tail=ORIGIN3, head=P_X, text=r"$\vec{\mathbf{x}}$")
        dashed_arrow(tail=ORIGIN3, head=P_A, text=r"$\vec{\mathbf{a}}$")
        arrow(head=P_X_ALIGNED, text=r"$\vec{\mathbf{x}}'$")
        arrow(
            head=P_A_ALIGNED,
            text=with_basis_names(latex=r"$|\vec{\mathbf{a}}| * \vec{\mathbf{e}}_1$"),
            offset=Point(x=-4, y=-10),
            align=LabelPos.bl,
        )
    return fig


def keep_x(x_aligned: Vector, x_part: Vector, values: PlotValues) -> PendingFigure:
    """The turned ``x`` split into its ``e_1`` part (green) and the rest (blue)."""
    P_X_ALIGNED: Point = point_at(value=x_aligned, values=values)
    P_ALONG: Point = point_at(value=x_part, values=values)
    fig: PendingFigure
    with scene_3d(lower_left=LOWER_LEFT, upper_right=UPPER_RIGHT) as fig:
        coordinate_grid()
        arrow(head=P_X_ALIGNED, text=r"$\vec{\mathbf{x}}'$")
        arrow(
            head=P_ALONG,
            color=GREEN,
            width=2.4,
            text=with_basis_names(latex=r"$x * \vec{\mathbf{e}}_1$"),
            offset=Point(x=-4, y=-10),
            align=LabelPos.bl,
        )
        arrow(head=P_X_ALIGNED, tail=P_ALONG, color=BLUE)
        right_angle(
            corner=P_ALONG, toward_a=-1 * P_ALONG, toward_b=P_X_ALIGNED - P_ALONG
        )
    return fig


def back(x: Vector, a: Vector, projection: Vector, values: PlotValues) -> PendingFigure:
    """The two parts turned back: the projection (green) and the rejection (blue)."""
    P_X: Point = point_at(value=x, values=values)
    P_A: Point = point_at(value=a, values=values)
    P_PROJECTION: Point = point_at(value=projection, values=values)
    fig: PendingFigure
    with scene_3d(lower_left=LOWER_LEFT, upper_right=UPPER_RIGHT) as fig:
        coordinate_grid()
        arrow(head=P_X, text=r"$\vec{\mathbf{x}}$")
        arrow(
            head=P_PROJECTION,
            color=GREEN,
            width=2.4,
            text=r"$\operatorname{proj}_{\vec{\mathbf{a}}}(\vec{\mathbf{x}})$",
        )
        arrow(head=P_A, text=r"$\vec{\mathbf{a}}$", align=LabelPos.b)
        arrow(head=P_X, tail=P_PROJECTION, color=BLUE)
        right_angle(
            corner=P_PROJECTION,
            toward_a=-1 * P_PROJECTION,
            toward_b=P_X - P_PROJECTION,
        )
        note(
            at=0.5 * (P_PROJECTION + P_X),
            text=r"$\operatorname{rej}_{\vec{\mathbf{a}}}(\vec{\mathbf{x}})$",
            color=BLUE,
            offset=Point(x=6, y=0),
            align=LabelPos.r,
        )
    return fig
