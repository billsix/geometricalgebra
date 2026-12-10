"""The live figure of ``notebooks/levels-of-abstraction.py``: the two parts of the
product of two vectors, the shadow of one on the other and the parallelogram they
span.

CC0, like the other figure helpers.
"""

from __future__ import annotations

__all__: list[str] = ["parts"]

from gacalc.epixscene.bootstrap_live import (
    BLACK,
    GREEN,
    LabelPos,
    PendingFigure,
    Point,
    angle_mark,
    arrow,
    dashed_arrow,
    note,
    scene_around,
)
from gacalc.epixscene.figures import PlotValues, point_at
from gacalc.g2 import Vector


def parts(a: Vector, b: Vector, shadow: Vector, values: PlotValues) -> PendingFigure:
    """``a`` and ``b`` with the angle between them, ``b``'s shadow on ``a`` (green),
    and the parallelogram of ``a ^ b``."""
    P_A: Point = point_at(value=a, values=values)
    P_B: Point = point_at(value=b, values=values)
    P_SHADOW: Point = point_at(value=shadow, values=values)
    fig: PendingFigure
    with scene_around(points=[P_A, P_B, P_A + P_B], relative_along=P_A) as fig:
        angle_mark(first=P_A, second=P_B, text=r"$\theta$", turn=True)
        dashed_arrow(tail=P_A, head=P_A + P_B, color=BLACK)
        dashed_arrow(tail=P_B, head=P_A + P_B, color=BLACK)
        arrow(head=P_A, color=BLACK, text=r"$\vec{\mathbf{a}}$")
        arrow(head=P_B, color=BLACK, text=r"$\vec{\mathbf{b}}$", align=LabelPos.l)
        arrow(head=P_SHADOW, color=GREEN, width=2.4)
        note(
            at=0.5 * P_SHADOW,
            text=r"$\operatorname{proj}_{\vec{\mathbf{a}}}(\vec{\mathbf{b}})$",
            color=GREEN,
            offset=Point(x=4, y=-6),
            align=LabelPos.br,
        )
        note(at=0.5 * (P_A + P_B), text=r"$\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}$")
    return fig
