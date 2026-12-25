"""The live figures of ``notebooks/bootstrap-rotation-from-product.py``: the rotation
from ``a`` to ``b`` applied to ``x`` as a one-sided product and as a sandwich.

CC0, like the other figure helpers.
"""

from __future__ import annotations

__all__: list[str] = ["one_sided", "sandwich"]

from gacalc.base import MultiVectorBase
from gacalc.epixscene.bootstrap_live import (
    BLACK,
    PURPLE,
    LabelPos,
    PendingFigure,
    Point,
    arrow,
    dashed_arrow,
    scene_around,
)
from gacalc.epixscene.figures import PlotValues, point_at
from gacalc.epixscene.frame_scene import equal_turns
from gacalc.g2 import Vector


def one_sided(
    a: Vector, b: Vector, x: Vector, one_sided: MultiVectorBase, values: PlotValues
) -> PendingFigure:
    """``a``, ``b``, ``x`` and ``x * (a_hat * b_hat)`` (purple)."""
    P_A: Point = point_at(value=a, values=values)
    P_B: Point = point_at(value=b, values=values)
    P_X: Point = point_at(value=x, values=values)
    P_ROTATED: Point = point_at(value=one_sided, values=values)
    fig: PendingFigure
    with scene_around(points=[P_A, P_B, P_X, P_ROTATED], unit_circle=True) as fig:
        equal_turns(pairs=[(P_A, P_B), (P_X, P_ROTATED)], text=r"$\theta$")
        arrow(head=P_A, color=BLACK, text=r"$\vec{\mathbf{a}}$")
        arrow(head=P_B, color=BLACK, text=r"$\vec{\mathbf{b}}$")
        arrow(head=P_X, color=BLACK, text=r"$\vec{\mathbf{x}}$")
        arrow(
            head=P_ROTATED,
            color=PURPLE,
            text=r"$\vec{\mathbf{x}} * (\hat{\mathbf{a}} * \hat{\mathbf{b}})$",
            align=LabelPos.l,
            offset=Point(x=-6, y=0),
        )
    return fig


def sandwich(
    a: Vector,
    b: Vector,
    x: Vector,
    h: Vector,
    sandwich: MultiVectorBase,
    values: PlotValues,
) -> PendingFigure:
    """``a``, ``b``, the unit bisector ``h_hat`` (dashed purple), ``x`` and
    ``R * x * R^{-1}`` (purple)."""
    P_A: Point = point_at(value=a, values=values)
    P_B: Point = point_at(value=b, values=values)
    P_X: Point = point_at(value=x, values=values)
    P_H: Point = point_at(value=h.normalize(), values=values)
    P_SANDWICH: Point = point_at(value=sandwich, values=values)
    fig: PendingFigure
    with scene_around(points=[P_A, P_B, P_X, P_SANDWICH], unit_circle=True) as fig:
        equal_turns(pairs=[(P_A, P_B), (P_X, P_SANDWICH)], text=r"$\theta$")
        # the bisector's two halves, inside the mark from a to b
        equal_turns(pairs=[(P_A, P_H), (P_H, P_B)], radius=0.4, step=0)
        arrow(head=P_A, color=BLACK, text=r"$\vec{\mathbf{a}}$")
        arrow(head=P_B, color=BLACK, text=r"$\vec{\mathbf{b}}$")
        dashed_arrow(
            tail=Point(x=0, y=0),
            head=P_H,
            color=PURPLE,
            text=r"$\hat{\mathbf{h}}$",
        )
        arrow(head=P_X, color=BLACK, text=r"$\vec{\mathbf{x}}$")
        arrow(
            head=P_SANDWICH,
            color=PURPLE,
            text=r"$R * \vec{\mathbf{x}} * R^{-1}$",
            align=LabelPos.l,
            offset=Point(x=-6, y=0),
        )
    return fig
