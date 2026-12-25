"""The live figures of ``notebooks/proof-rotate.py``: rotating ``x`` by ``theta`` in
the frame of its direction and that direction turned a quarter.

CC0, like the other figure helpers.
"""

from __future__ import annotations

__all__: list[str] = ["frame", "turned"]

from gacalc.epixscene.bootstrap_live import (
    BLACK,
    BLUE,
    GREEN,
    PURPLE,
    LabelPos,
    PendingFigure,
    Point,
    arrow,
    scene_around,
)
from gacalc.epixscene.figures import PlotValues, point_at
from gacalc.epixscene.frame_scene import ORIGIN2, right_angle
from gacalc.g2 import Vector


def frame(x: Vector, u_hat: Vector, w_hat: Vector, values: PlotValues) -> PendingFigure:
    """``x``, its direction ``u_hat`` (green) and that direction turned a quarter,
    ``w_hat`` (blue)."""
    P_X: Point = point_at(value=x, values=values)
    P_U: Point = point_at(value=u_hat, values=values)
    P_W: Point = point_at(value=w_hat, values=values)
    fig: PendingFigure
    with scene_around(
        points=[P_X, P_U, P_W], unit_circle=True, relative_along=P_X
    ) as fig:
        arrow(head=P_X, color=BLACK, text=r"$\vec{\mathbf{x}}$")
        arrow(head=P_U, color=GREEN, text=r"$\hat{\mathbf{u}}$", align=LabelPos.br)
        arrow(head=P_W, color=BLUE, text=r"$\hat{\mathbf{w}}$", align=LabelPos.bl)
        right_angle(corner=ORIGIN2, toward_a=P_U, toward_b=P_W, size=0.08)
    return fig


def turned(x: Vector, rotated: Vector, values: PlotValues) -> PendingFigure:
    """``x`` and ``x`` rotated by ``theta`` (purple)."""
    P_X: Point = point_at(value=x, values=values)
    P_ROTATED: Point = point_at(value=rotated, values=values)
    fig: PendingFigure
    with scene_around(
        points=[P_X, P_ROTATED], unit_circle=True, relative_along=P_X
    ) as fig:
        arrow(head=P_X, color=BLACK, text=r"$\vec{\mathbf{x}}$")
        arrow(
            head=P_ROTATED,
            color=PURPLE,
            text=r"$R_{\theta}(\vec{\mathbf{x}})$",
            align=LabelPos.r,
        )
    return fig
