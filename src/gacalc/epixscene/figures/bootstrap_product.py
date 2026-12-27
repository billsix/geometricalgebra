"""The live figures of ``notebooks/bootstrap-product.py``: the product of ``a`` and
``b`` from ``b`` measured against ``a``, and the quarter turn as a product.

CC0, like the other figure helpers.
"""

from __future__ import annotations

__all__: list[str] = ["product", "quarter"]

from gacalc.base import with_basis_names
from gacalc.epixscene.bootstrap_live import (
    BLACK,
    LabelPos,
    PendingFigure,
    Point,
    angle_mark,
    arrow,
    dashed_arrow,
    right_angle,
    scene_around,
)
from gacalc.epixscene.figures import PlotValues, point_at
from gacalc.epixscene.figures._rotation import measured_legs
from gacalc.g2 import Vector


def product(a: Vector, b: Vector, foot: Vector, values: PlotValues) -> PendingFigure:
    """The parallelogram of ``a`` and ``b``, and ``b`` measured against ``a``: the legs
    ``b'_1`` (green) and ``b'_2`` (blue)."""
    P_A: Point = point_at(value=a, values=values)
    P_B: Point = point_at(value=b, values=values)
    P_FOOT: Point = point_at(value=foot, values=values)
    fig: PendingFigure
    with scene_around(points=[P_A, P_B, P_A + P_B], relative_along=P_A) as fig:
        angle_mark(first=P_A, second=P_B, text=r"$\theta$", turn=True)
        dashed_arrow(tail=P_A, head=P_A + P_B, color=BLACK)
        dashed_arrow(tail=P_B, head=P_A + P_B, color=BLACK)
        arrow(head=P_A, color=BLACK, text=r"$\vec{\mathbf{a}}$")
        arrow(head=P_B, color=BLACK, text=r"$\vec{\mathbf{b}}$")
        measured_legs(p_a=P_A, p_b=P_B, p_foot=P_FOOT)
    return fig


def quarter(b: Vector, quarter_turn: Vector, values: PlotValues) -> PendingFigure:
    """``b`` and ``b * (e_1 * e_2)``, at a right angle."""
    P_B: Point = point_at(value=b, values=values)
    P_QUARTER: Point = point_at(value=quarter_turn, values=values)
    fig: PendingFigure
    with scene_around(points=[P_B, P_QUARTER], unit_circle=True) as fig:
        arrow(head=P_B, color=BLACK, text=r"$\vec{\mathbf{b}}$")
        arrow(
            head=P_QUARTER,
            color=BLACK,
            text=with_basis_names(
                latex=r"$\vec{\mathbf{b}} * (\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2)$"
            ),
            align=LabelPos.l,
            offset=Point(x=-6, y=0),
        )
        right_angle(corner=Point(x=0, y=0), toward_a=P_B, toward_b=P_QUARTER)
    return fig
