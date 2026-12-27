"""The live figures of ``notebooks/product-from-projection.py``: ``b`` turned with ``a``
onto the ``e_1`` axis, where its two coordinates give the dot product and the wedge,
and a triangle whose area the wedge of two of its sides gives.

CC0, like the other figure helpers.
"""

from __future__ import annotations

from gacalc.epixscene.figures import tex

__all__: list[str] = ["landed", "triangle"]


from gacalc.base import Real, with_basis_names
from gacalc.epixscene.bootstrap_live import (
    BLACK,
    BLUE,
    GREEN,
    PURPLE,
    LabelPos,
    PendingFigure,
    Point,
    angle_mark,
    arrow,
    dashed_arrow,
    note,
    right_angle,
    scene_around,
)
from gacalc.epixscene.figures import PlotValues, point_at
from gacalc.epixscene.frame_scene import line, patch
from gacalc.g2 import Vector


def landed(
    b: Vector,
    a: Vector,
    b_landed: Vector,
    a_landed: Vector,
    along: Vector,
    values: PlotValues,
) -> PendingFigure:
    """``b`` and ``a`` (dashed), the two turned so ``a`` lies on the ``e_1`` axis, and
    the turned ``b``'s coordinates ``b'_1`` (green) and ``b'_2`` (blue)."""
    P_B: Point = point_at(value=b, values=values)
    P_A: Point = point_at(value=a, values=values)
    P_B_LANDED: Point = point_at(value=b_landed, values=values)
    P_A_LANDED: Point = point_at(value=a_landed, values=values)
    P_ALONG: Point = point_at(value=along, values=values)
    fig: PendingFigure
    with scene_around(points=[P_B, P_A, P_B_LANDED, P_A_LANDED]) as fig:
        angle_mark(first=P_A_LANDED, second=P_B_LANDED, text=r"$\theta$", turn=True)
        dashed_arrow(
            tail=Point(x=0, y=0),
            head=P_B,
            color=BLACK,
            text=r"$\vec{\mathbf{b}}$",
        )
        dashed_arrow(
            tail=Point(x=0, y=0),
            head=P_A,
            color=BLACK,
            text=r"$\vec{\mathbf{a}}$",
        )
        arrow(
            head=P_A_LANDED,
            color=BLACK,
            text=with_basis_names(latex=r"$|\vec{\mathbf{a}}| * \vec{\mathbf{e}}_1$"),
            offset=Point(x=0, y=-10),
            align=LabelPos.b,
        )
        arrow(head=P_B_LANDED, color=BLACK, text=r"$\vec{\mathbf{b}}'$")
        arrow(head=P_ALONG, color=GREEN, width=2.4)
        note(
            at=0.5 * P_ALONG,
            text=r"$b'_1$",
            color=GREEN,
            # above the leg: the e_1 label is below it
            offset=Point(x=0, y=8),
            align=LabelPos.t,
        )
        arrow(head=P_B_LANDED, tail=P_ALONG, color=BLUE)
        note(
            at=0.5 * (P_ALONG + P_B_LANDED),
            text=r"$b'_2$",
            color=BLUE,
            offset=Point(x=6, y=0),
            align=LabelPos.r,
        )
        right_angle(corner=P_ALONG, toward_a=P_A_LANDED, toward_b=P_B_LANDED - P_ALONG)
    return fig


def triangle(
    a: Vector, b: Vector, c: Vector, area: Real, values: PlotValues
) -> PendingFigure:
    """The triangle ``a``, ``b``, ``c`` with its sides from ``a`` (green, blue), the
    angle between them, and its ``area`` at the plot values (purple)."""
    P_A: Point = point_at(value=a, values=values)
    P_B: Point = point_at(value=b, values=values)
    P_C: Point = point_at(value=c, values=values)
    fig: PendingFigure
    with scene_around(points=[P_A, P_B, P_C], basis=False) as fig:
        patch(corners=[P_A, P_B, P_C])
        angle_mark(
            first=P_B - P_A,
            second=P_C - P_A,
            text=r"$\theta$",
            turn=True,
            corner=P_A,
        )
        line(tail=P_B, head=P_C)
        arrow(
            tail=P_A,
            head=P_B,
            color=GREEN,
            text=r"$\vec{\mathbf{b}} - \vec{\mathbf{a}}$",
            align=LabelPos.l,
        )
        arrow(
            tail=P_A,
            head=P_C,
            color=BLUE,
            text=r"$\vec{\mathbf{c}} - \vec{\mathbf{a}}$",
            align=LabelPos.t,
        )
        note(
            at=(1 / 3) * (P_A + P_B + P_C),
            text="$" + tex(value=area, values=values) + "$",
            color=PURPLE,
        )
    return fig
