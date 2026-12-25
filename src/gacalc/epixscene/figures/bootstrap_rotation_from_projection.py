"""The live figures of ``notebooks/bootstrap-rotation-from-projection.py``: one right
triangle drawn twice, ``b`` measured against ``a`` and the same angle on ``x``.

CC0, like the other figure helpers.
"""

from __future__ import annotations

__all__: list[str] = ["first", "second"]

from gacalc.epixscene.bootstrap_live import (
    BLACK,
    BLUE,
    GREEN,
    PURPLE,
    LabelPos,
    PendingFigure,
    Point,
    arrow,
    note,
    right_angle,
    scene_around,
)
from gacalc.epixscene.figures import PlotValues, point_at
from gacalc.epixscene.figures._rotation import measured_legs
from gacalc.epixscene.frame_scene import equal_turns
from gacalc.g2 import Vector


def first(a: Vector, b: Vector, foot: Vector, values: PlotValues) -> PendingFigure:
    """``b`` measured against ``a``: the legs ``b'_1`` (green) and ``b'_2`` (blue), and
    the angle ``theta``."""
    P_A: Point = point_at(value=a, values=values)
    P_B: Point = point_at(value=b, values=values)
    P_FOOT: Point = point_at(value=foot, values=values)
    fig: PendingFigure
    with scene_around(points=[P_A, P_B], relative_along=P_A) as fig:
        equal_turns(pairs=[(P_A, P_B)], text=r"$\theta$")
        arrow(head=P_B, color=BLACK, text=r"$\vec{\mathbf{b}}$")
        arrow(head=P_A, color=BLACK, text=r"$\vec{\mathbf{a}}$")
        measured_legs(p_a=P_A, p_b=P_B, p_foot=P_FOOT)
    return fig


def second(
    x: Vector, cos_part: Vector, rotated: Vector, values: PlotValues
) -> PendingFigure:
    """The same triangle on ``x``: the cosine part (green) plus the sine part (blue) is
    ``y`` (purple)."""
    P_X: Point = point_at(value=x, values=values)
    P_COS: Point = point_at(value=cos_part, values=values)
    P_ROTATED: Point = point_at(value=rotated, values=values)
    fig: PendingFigure
    with scene_around(
        points=[P_X, P_ROTATED], unit_circle=True, relative_along=P_X
    ) as fig:
        arrow(head=P_ROTATED, color=PURPLE)
        note(
            at=0.5 * P_ROTATED,
            text=r"$\vec{\mathbf{y}}$",
            color=PURPLE,
            offset=Point(x=0, y=-10),
            align=LabelPos.b,
        )
        arrow(head=P_X, color=BLACK, text=r"$\vec{\mathbf{x}}$")
        arrow(head=P_COS, color=GREEN, width=2.4)
        note(
            at=0.5 * P_COS,
            text=r"$\cos(\theta) * \vec{\mathbf{x}}$",
            color=GREEN,
            # lower and further right, clear of the e_2 label
            offset=Point(x=12, y=-10),
            align=LabelPos.br,
        )
        arrow(head=P_ROTATED, tail=P_COS, color=BLUE)
        note(
            at=0.5 * (P_COS + P_ROTATED),
            text=r"$\sin(\theta) * R_{\pi/2}(\vec{\mathbf{x}})$",
            color=BLUE,
            offset=Point(x=-4, y=18),
            align=LabelPos.tl,
        )
        right_angle(corner=P_COS, toward_a=P_X, toward_b=P_ROTATED - P_COS)
        note(at=0.22 * (P_X + P_ROTATED), text=r"$\theta$")
    return fig
