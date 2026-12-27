"""The live figures of ``notebooks/proof-projection.py``: the projection of ``x`` onto
``a`` found by turning ``a`` onto the ``e_1`` axis, splitting there, and turning back.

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
from gacalc.g2 import Vector


def given(x: Vector, a: Vector, values: PlotValues) -> PendingFigure:
    """``x`` and ``a``."""
    P_X: Point = point_at(value=x, values=values)
    P_A: Point = point_at(value=a, values=values)
    fig: PendingFigure
    with scene_around(points=[P_X, P_A], relative_along=P_A) as fig:
        arrow(head=P_X, color=BLACK, text=r"$\vec{\mathbf{x}}$")
        arrow(head=P_A, color=BLACK, text=r"$\vec{\mathbf{a}}$")
    return fig


def rotated(
    x: Vector, a: Vector, x_aligned: Vector, a_aligned: Vector, values: PlotValues
) -> PendingFigure:
    """``x`` and ``a`` (dashed) and the two turned so ``a`` lies on the ``e_1`` axis."""
    P_X: Point = point_at(value=x, values=values)
    P_A: Point = point_at(value=a, values=values)
    P_X_ALIGNED: Point = point_at(value=x_aligned, values=values)
    P_A_ALIGNED: Point = point_at(value=a_aligned, values=values)
    fig: PendingFigure
    with scene_around(points=[P_X, P_A, P_X_ALIGNED, P_A_ALIGNED]) as fig:
        dashed_arrow(
            tail=Point(x=0, y=0),
            head=P_X,
            color=BLACK,
            text=r"$\vec{\mathbf{x}}$",
        )
        dashed_arrow(
            tail=Point(x=0, y=0),
            head=P_A,
            color=BLACK,
            text=r"$\vec{\mathbf{a}}$",
        )
        arrow(head=P_X_ALIGNED, color=BLACK, text=r"$\vec{\mathbf{x}}'$")
        arrow(
            head=P_A_ALIGNED, color=BLACK, text=r"$\vec{\mathbf{a}}'$", align=LabelPos.b
        )
    return fig


def base(
    x_aligned: Vector, a_aligned: Vector, along: Vector, values: PlotValues
) -> PendingFigure:
    """The turned ``x`` split into its ``e_1`` part (green) and its ``e_2`` part
    (blue)."""
    P_X_ALIGNED: Point = point_at(value=x_aligned, values=values)
    P_A_ALIGNED: Point = point_at(value=a_aligned, values=values)
    P_ALONG: Point = point_at(value=along, values=values)
    fig: PendingFigure
    with scene_around(
        points=[P_X_ALIGNED, P_A_ALIGNED], relative_along=P_A_ALIGNED
    ) as fig:
        arrow(head=P_X_ALIGNED, color=BLACK, text=r"$\vec{\mathbf{x}}'$")
        arrow(head=P_ALONG, color=GREEN, width=2.4)
        arrow(
            head=P_A_ALIGNED, color=BLACK, text=r"$\vec{\mathbf{a}}'$", align=LabelPos.t
        )
        note(
            at=0.5 * P_ALONG,
            text=with_basis_names(latex=r"$x'_1 * \vec{\mathbf{e}}_1$"),
            color=GREEN,
            # above the leg, inside the triangle: the e_1 label is below it
            offset=Point(x=0, y=8),
            align=LabelPos.t,
        )
        arrow(head=P_X_ALIGNED, tail=P_ALONG, color=BLUE)
        note(
            at=0.5 * (P_ALONG + P_X_ALIGNED),
            text=with_basis_names(latex=r"$x'_2 * \vec{\mathbf{e}}_2$"),
            color=BLUE,
            offset=Point(x=6, y=0),
            align=LabelPos.r,
        )
        right_angle(
            corner=P_ALONG, toward_a=P_A_ALIGNED, toward_b=P_X_ALIGNED - P_ALONG
        )
    return fig


def back(x: Vector, a: Vector, projection: Vector, values: PlotValues) -> PendingFigure:
    """The two parts turned back: the projection (green) and the rejection (blue)."""
    P_X: Point = point_at(value=x, values=values)
    P_A: Point = point_at(value=a, values=values)
    P_PROJECTION: Point = point_at(value=projection, values=values)
    fig: PendingFigure
    with scene_around(points=[P_X, P_A], relative_along=P_A) as fig:
        arrow(head=P_X, color=BLACK, text=r"$\vec{\mathbf{x}}$")
        arrow(head=P_PROJECTION, color=GREEN, width=2.4)
        arrow(head=P_A, color=BLACK, text=r"$\vec{\mathbf{a}}$", align=LabelPos.t)
        note(
            at=0.5 * P_PROJECTION,
            text=r"$\operatorname{proj}_{\vec{\mathbf{a}}}(\vec{\mathbf{x}})$",
            color=GREEN,
            offset=Point(x=6, y=-6),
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
