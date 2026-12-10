"""The live figures of ``notebooks/projection.py``: ``b`` split into its projection
onto ``a`` and its rejection away from ``a``.

CC0, like the other figure helpers.
"""

from __future__ import annotations

__all__: list[str] = ["parts"]

from gacalc.epixscene.bootstrap_live import (
    BLACK,
    BLUE,
    GREEN,
    LabelPos,
    PendingFigure,
    Point,
    angle_mark,
    arrow,
    note,
    right_angle,
    scene_around,
)
from gacalc.epixscene.figures import PlotValues, point_at
from gacalc.g2 import Vector


def parts(
    a: Vector, b: Vector, projection: Vector, values: PlotValues
) -> PendingFigure:
    """``b`` as its projection onto ``a`` (green) plus its rejection (blue)."""
    P_A: Point = point_at(value=a, values=values)
    P_B: Point = point_at(value=b, values=values)
    P_PROJECTION: Point = point_at(value=projection, values=values)
    fig: PendingFigure
    with scene_around(points=[P_A, P_B], relative_along=P_A) as fig:
        angle_mark(first=P_A, second=P_B, text=r"$\theta$", turn=True)
        arrow(head=P_A, color=BLACK, text=r"$\vec{\mathbf{a}}$", align=LabelPos.b)
        arrow(head=P_B, color=BLACK, text=r"$\vec{\mathbf{b}}$")
        arrow(head=P_PROJECTION, color=GREEN, width=2.4)
        # under the tip of the projection, clear of the e_1 label
        note(
            at=P_PROJECTION,
            text=r"$\operatorname{proj}_{\vec{\mathbf{a}}}(\vec{\mathbf{b}})$",
            color=GREEN,
            offset=Point(x=4, y=-12),
            align=LabelPos.br,
        )
        arrow(head=P_B, tail=P_PROJECTION, color=BLUE)
        note(
            at=0.5 * (P_PROJECTION + P_B),
            text=r"$\operatorname{rej}_{\vec{\mathbf{a}}}(\vec{\mathbf{b}})$",
            color=BLUE,
            offset=Point(x=6, y=0),
            align=LabelPos.r,
        )
        right_angle(corner=P_PROJECTION, toward_a=P_A, toward_b=P_B - P_PROJECTION)
    return fig
