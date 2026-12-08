"""The live figures of ``notebooks/rotate.py``: the rotation from ``a``'s direction to
``b``'s, applied to ``a`` itself.

CC0, like the other figure helpers.
"""

from __future__ import annotations

__all__: list[str] = ["a_to_b"]

from gacalc.epixscene.bootstrap_live import (
    BLACK,
    PURPLE,
    LabelPos,
    PendingFigure,
    Point,
    arrow,
    scene_around,
)
from gacalc.epixscene.figures import PlotValues, point_at
from gacalc.g2 import Vector


def a_to_b(a: Vector, b: Vector, rotated: Vector, values: PlotValues) -> PendingFigure:
    """``a`` and ``b``, and ``a`` rotated onto ``b``'s direction (purple)."""
    P_A: Point = point_at(value=a, values=values)
    P_B: Point = point_at(value=b, values=values)
    P_ROTATED: Point = point_at(value=rotated, values=values)
    fig: PendingFigure
    with scene_around(points=[P_A, P_B, P_ROTATED], unit_circle=True) as fig:
        arrow(head=P_A, color=BLACK, text=r"$\vec{\mathbf{a}}$")
        arrow(
            head=P_ROTATED,
            color=PURPLE,
            text=(
                r"$\vec{\mathbf{r}}(\vec{\mathbf{a}}; "
                r"\vec{\mathbf{a}}, \vec{\mathbf{b}})$"
            ),
        )
        arrow(
            head=P_B,
            color=BLACK,
            text=r"$\vec{\mathbf{b}}$",
            offset=Point(x=8, y=-6),
            align=LabelPos.br,
        )
    return fig
