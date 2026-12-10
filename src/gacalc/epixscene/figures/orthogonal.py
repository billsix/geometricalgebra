"""The live figures of ``notebooks/orthogonal.py``: ``x`` split into two perpendicular
parts along and across ``a``, and the perpendicular frame built from ``a`` and ``b``.

CC0, like the other figure helpers.
"""

from __future__ import annotations

__all__: list[str] = ["frame", "split"]

from gacalc.base import MultiVectorBase
from gacalc.epixscene.bootstrap_live import (
    BLACK,
    BLUE,
    GREEN,
    ORIGIN2,
    PURPLE,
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


def split(
    x: Vector, a: Vector, projection: Vector, rejection: Vector, values: PlotValues
) -> PendingFigure:
    """``x``, the line through ``a``, and the projection (blue) and rejection (purple)
    of ``x``, drawn from the origin."""
    P_X: Point = point_at(value=x, values=values)
    P_A: Point = point_at(value=a, values=values)
    P_PROJECTION: Point = point_at(value=projection, values=values)
    P_REJECTION: Point = point_at(value=rejection, values=values)
    fig: PendingFigure
    with scene_around(
        points=[P_X, P_A, -1 * P_A, P_PROJECTION, P_REJECTION], relative_along=P_A
    ) as fig:
        dashed_arrow(tail=-1 * P_A, head=P_A, color=BLACK)
        arrow(head=P_X, color=BLACK, text=r"$\vec{\mathbf{x}}$")
        arrow(head=P_A, color=BLACK, text=r"$\vec{\mathbf{a}}$", align=LabelPos.b)
        arrow(head=P_PROJECTION, color=BLUE)
        # under the far half of the projection: clear of the e_1 label near the origin
        # and of the b label at the tip
        note(
            at=0.5 * P_PROJECTION,
            text=r"$\operatorname{proj}_{\vec{\mathbf{a}}}(\vec{\mathbf{x}})$",
            color=BLUE,
            offset=Point(x=10, y=-8),
            align=LabelPos.br,
        )
        # left of its tip, clear of the e_2 label
        arrow(
            head=P_REJECTION,
            color=PURPLE,
            text=r"$\operatorname{rej}_{\vec{\mathbf{a}}}(\vec{\mathbf{x}})$",
            offset=Point(x=-6, y=4),
            align=LabelPos.l,
        )
        right_angle(corner=ORIGIN2, toward_a=P_A, toward_b=P_REJECTION)
    return fig


def frame(
    w_1: MultiVectorBase, w_2: MultiVectorBase, values: PlotValues
) -> PendingFigure:
    """The perpendicular frame ``w_1`` (green) and ``w_2`` (purple)."""
    P_W_1: Point = point_at(value=w_1, values=values)
    P_W_2: Point = point_at(value=w_2, values=values)
    fig: PendingFigure
    with scene_around(points=[P_W_1, P_W_2, -1 * P_W_1, -1 * P_W_2]) as fig:
        arrow(head=P_W_1, color=GREEN, text=r"$\vec{\mathbf{w}}_1$")
        arrow(head=P_W_2, color=PURPLE, text=r"$\vec{\mathbf{w}}_2$")
        right_angle(corner=ORIGIN2, toward_a=P_W_1, toward_b=P_W_2)
    return fig
