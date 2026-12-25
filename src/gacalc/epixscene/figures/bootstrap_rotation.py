"""The live figures of ``notebooks/bootstrap-rotation.py``: the quarter turn, and the
rotation by ``theta`` as a blend of ``x`` and its quarter turn.

CC0, like the other figure helpers.
"""

from __future__ import annotations

__all__: list[str] = ["blend", "quarter"]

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
from gacalc.epixscene.frame_scene import equal_turns
from gacalc.g2 import Vector


def quarter(x: Vector, quarter_turn: Vector, values: PlotValues) -> PendingFigure:
    """``x`` and its quarter turn, at a right angle."""
    P_X: Point = point_at(value=x, values=values)
    P_QUARTER: Point = point_at(value=quarter_turn, values=values)
    fig: PendingFigure
    with scene_around(points=[P_X, P_QUARTER], unit_circle=True) as fig:
        arrow(head=P_X, color=BLACK, text=r"$\vec{\mathbf{x}}$")
        arrow(
            head=P_QUARTER,
            color=BLACK,
            text=r"$R_{\pi/2}(\vec{\mathbf{x}})$",
            align=LabelPos.l,
            offset=Point(x=-6, y=4),
        )
        right_angle(corner=Point(x=0, y=0), toward_a=P_X, toward_b=P_QUARTER)
    return fig


def blend(
    x: Vector,
    quarter_turn: Vector,
    cos_part: Vector,
    rotated: Vector,
    values: PlotValues,
) -> PendingFigure:
    """The rotated ``x`` (purple) as the cosine part along ``x`` (green) plus the sine
    part along its quarter turn (blue)."""
    P_X: Point = point_at(value=x, values=values)
    P_QUARTER: Point = point_at(value=quarter_turn, values=values)
    P_COS: Point = point_at(value=cos_part, values=values)
    P_ROTATED: Point = point_at(value=rotated, values=values)
    fig: PendingFigure
    with scene_around(
        points=[P_X, P_QUARTER, P_ROTATED], unit_circle=True, relative_along=P_X
    ) as fig:
        equal_turns(pairs=[(P_X, P_ROTATED)], text=r"$\theta$")
        arrow(head=P_X, color=BLACK, text=r"$\vec{\mathbf{x}}$")
        arrow(
            head=P_QUARTER,
            color=BLACK,
            text=r"$R_{\pi/2}(\vec{\mathbf{x}})$",
            align=LabelPos.l,
            offset=Point(x=-6, y=4),
        )
        arrow(
            head=P_ROTATED,
            color=PURPLE,
            text=r"$R_{\theta}(\vec{\mathbf{x}})$",
        )
        arrow(head=P_COS, color=GREEN, width=2.4)
        # at the tip of the green arrow, clear of the e_1 label under its middle
        note(
            at=P_COS,
            text=r"$\cos(\theta) * \vec{\mathbf{x}}$",
            color=GREEN,
            offset=Point(x=6, y=-10),
            align=LabelPos.br,
        )
        arrow(head=P_ROTATED, tail=P_COS, color=BLUE)
        note(
            at=0.5 * (P_COS + P_ROTATED),
            text=r"$\sin(\theta) * R_{\pi/2}(\vec{\mathbf{x}})$",
            color=BLUE,
            offset=Point(x=6, y=0),
            align=LabelPos.r,
        )
    return fig
