"""The live figures of ``notebooks/bootstrap-projection.py``: projection and rejection
built from the base cases on the ``e_1`` axis, by turning ``a`` there and back.

CC0, like the other figure helpers.
"""

from __future__ import annotations

__all__: list[str] = ["back", "base", "given", "rotated"]

from gacalc.base import with_basis_names
from gacalc.epixscene.bootstrap_live import (
    BLACK,
    BLUE,
    GREEN,
    LabelPos,
    PendingFigure,
    Point,
    arrow,
    dashed_arrow,
    note,
    right_angle,
    scene_around,
)
from gacalc.epixscene.figures import PlotValues, point_at
from gacalc.epixscene.frame_scene import equal_turns
from gacalc.g2 import Vector


def given(a: Vector, x: Vector, values: PlotValues) -> PendingFigure:
    """``a`` and ``x``."""
    P_A: Point = point_at(value=a, values=values)
    P_X: Point = point_at(value=x, values=values)
    fig: PendingFigure
    with scene_around(points=[P_A, P_X], relative_along=P_A) as fig:
        arrow(head=P_A, color=BLACK, text=r"$\vec{\mathbf{a}}$")
        arrow(head=P_X, color=BLACK, text=r"$\vec{\mathbf{x}}$")
    return fig


def rotated(
    a: Vector, x: Vector, a_rotated: Vector, x_rotated: Vector, values: PlotValues
) -> PendingFigure:
    """``a`` and ``x`` (dashed) and the two turned so ``a`` lies on the ``e_1`` axis."""
    P_A: Point = point_at(value=a, values=values)
    P_X: Point = point_at(value=x, values=values)
    P_A_ROTATED: Point = point_at(value=a_rotated, values=values)
    P_X_ROTATED: Point = point_at(value=x_rotated, values=values)
    fig: PendingFigure
    with scene_around(points=[P_A, P_X, P_A_ROTATED, P_X_ROTATED]) as fig:
        equal_turns(pairs=[(P_A, P_A_ROTATED), (P_X, P_X_ROTATED)])
        dashed_arrow(
            tail=Point(x=0, y=0),
            head=P_A,
            color=BLACK,
            text=r"$\vec{\mathbf{a}}$",
        )
        dashed_arrow(
            tail=Point(x=0, y=0),
            head=P_X,
            color=BLACK,
            text=r"$\vec{\mathbf{x}}$",
        )
        arrow(
            head=P_A_ROTATED, color=BLACK, text=r"$\vec{\mathbf{a}}'$", align=LabelPos.b
        )
        arrow(head=P_X_ROTATED, color=BLACK, text=r"$\vec{\mathbf{x}}'$")
    return fig


def base(
    a_rotated: Vector, x_rotated: Vector, along: Vector, values: PlotValues
) -> PendingFigure:
    """The turned ``x`` split into its ``e_1`` part (green) and its ``e_2`` part
    (blue)."""
    P_A_ROTATED: Point = point_at(value=a_rotated, values=values)
    P_X_ROTATED: Point = point_at(value=x_rotated, values=values)
    P_ALONG: Point = point_at(value=along, values=values)
    fig: PendingFigure
    with scene_around(
        points=[P_A_ROTATED, P_X_ROTATED], relative_along=P_A_ROTATED
    ) as fig:
        arrow(head=P_X_ROTATED, color=BLACK, text=r"$\vec{\mathbf{x}}'$")
        arrow(head=P_ALONG, color=GREEN, width=2.4)
        arrow(
            head=P_A_ROTATED, color=BLACK, text=r"$\vec{\mathbf{a}}'$", align=LabelPos.b
        )
        note(
            at=0.5 * P_ALONG,
            text=with_basis_names(latex=r"$x'_1 * \vec{\mathbf{e}}_1$"),
            color=GREEN,
            # above the leg, inside the triangle: the e_1 label is below it
            offset=Point(x=0, y=8),
            align=LabelPos.t,
        )
        arrow(head=P_X_ROTATED, tail=P_ALONG, color=BLUE)
        note(
            at=0.5 * (P_ALONG + P_X_ROTATED),
            text=with_basis_names(latex=r"$x'_2 * \vec{\mathbf{e}}_2$"),
            color=BLUE,
            offset=Point(x=6, y=0),
            align=LabelPos.r,
        )
        right_angle(
            corner=P_ALONG, toward_a=P_A_ROTATED, toward_b=P_X_ROTATED - P_ALONG
        )
    return fig


def back(a: Vector, x: Vector, projection: Vector, values: PlotValues) -> PendingFigure:
    """The two parts turned back: the projection (green) and the rejection (blue)."""
    P_A: Point = point_at(value=a, values=values)
    P_X: Point = point_at(value=x, values=values)
    P_PROJECTION: Point = point_at(value=projection, values=values)
    fig: PendingFigure
    with scene_around(points=[P_A, P_X], relative_along=P_A) as fig:
        arrow(head=P_X, color=BLACK, text=r"$\vec{\mathbf{x}}$")
        arrow(head=P_PROJECTION, color=GREEN, width=2.4)
        arrow(head=P_A, color=BLACK, text=r"$\vec{\mathbf{a}}$")
        note(
            at=0.5 * P_PROJECTION,
            text=r"$\operatorname{proj}_{\vec{\mathbf{a}}}(\vec{\mathbf{x}})$",
            color=GREEN,
            offset=Point(x=4, y=-6),
            align=LabelPos.br,
        )
        arrow(head=P_X, tail=P_PROJECTION, color=BLUE)
        note(
            at=0.5 * (P_PROJECTION + P_X),
            text=r"$\operatorname{rej}_{\vec{\mathbf{a}}}(\vec{\mathbf{x}})$",
            color=BLUE,
            offset=Point(x=6, y=0),
            align=LabelPos.r,
        )
        right_angle(corner=P_PROJECTION, toward_a=P_A, toward_b=P_X - P_PROJECTION)
    return fig
