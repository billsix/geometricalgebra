"""The live figures of ``notebooks/rotation-from-vectors.py``: the product of two
vectors as the rotation from one to the other, with no angle.

CC0, like the other figure helpers.
"""

from __future__ import annotations

__all__: list[str] = ["any_length", "unit"]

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


def unit(a_hat: Vector, b_hat: Vector, values: PlotValues) -> PendingFigure:
    """``a_hat`` and ``a_hat * R``, which is ``b_hat`` (purple)."""
    P_A_HAT: Point = point_at(value=a_hat, values=values)
    P_B_HAT: Point = point_at(value=b_hat, values=values)
    fig: PendingFigure
    with scene_around(points=[P_A_HAT, P_B_HAT], unit_circle=True) as fig:
        arrow(head=P_A_HAT, color=BLACK, text=r"$\hat{\mathbf{a}}$")
        arrow(
            head=P_B_HAT,
            color=PURPLE,
            text=r"$\hat{\mathbf{a}} * R = \hat{\mathbf{b}}$",
            # right of the tip: the e_2 label is on its left
            align=LabelPos.tr,
        )
    return fig


def any_length(
    a: Vector, b: Vector, x: Vector, rotated_versor: Vector, values: PlotValues
) -> PendingFigure:
    """``a``, ``b``, ``x`` and ``x`` rotated from ``a``'s direction to ``b``'s
    (purple)."""
    P_A: Point = point_at(value=a, values=values)
    P_B: Point = point_at(value=b, values=values)
    P_X: Point = point_at(value=x, values=values)
    P_X_ROTATED: Point = point_at(value=rotated_versor, values=values)
    fig: PendingFigure
    with scene_around(
        points=[P_A, P_B, P_X, P_X_ROTATED],
        unit_circle=True,
    ) as fig:
        arrow(head=P_A, color=BLACK, text=r"$\vec{\mathbf{a}}$")
        arrow(head=P_B, color=BLACK, text=r"$\vec{\mathbf{b}}$")
        arrow(
            head=P_X,
            color=BLACK,
            text=r"$\vec{\mathbf{x}}$",
            # above the tip: the e_1 label is below it
            offset=Point(x=4, y=8),
            align=LabelPos.t,
        )
        arrow(
            head=P_X_ROTATED,
            color=PURPLE,
            text=(
                r"$\vec{\mathbf{r}}(\vec{\mathbf{x}}; "
                r"\vec{\mathbf{a}}, \vec{\mathbf{b}})$"
            ),
            offset=Point(x=-6, y=4),
            align=LabelPos.l,
        )
    return fig
