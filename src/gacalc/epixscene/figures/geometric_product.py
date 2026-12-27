"""The live figures of ``notebooks/geometric-product.py``: rotating ``x`` by
``theta`` is multiplying it by the full-angle rotor ``R``.

CC0, like the other figure helpers.
"""

from __future__ import annotations

__all__: list[str] = ["rotor"]

from gacalc.base import with_basis_names
from gacalc.epixscene.bootstrap_live import (
    BLACK,
    BLUE,
    PURPLE,
    LabelPos,
    PendingFigure,
    Point,
    arrow,
    right_angle,
    scene_around,
)
from gacalc.epixscene.figures import PlotValues, point_at
from gacalc.g2 import Vector


def rotor(
    x: Vector, quarter_turn: Vector, full_angle_result: Vector, values: PlotValues
) -> PendingFigure:
    """``x``, ``x * (e_1 * e_2)`` a quarter turn on (blue), and ``x * R`` (purple)."""
    P_X: Point = point_at(value=x, values=values)
    P_QUARTER: Point = point_at(value=quarter_turn, values=values)
    P_ROTATED: Point = point_at(value=full_angle_result, values=values)
    fig: PendingFigure
    with scene_around(points=[P_X, P_QUARTER, P_ROTATED], unit_circle=True) as fig:
        arrow(head=P_X, color=BLACK, text=r"$\vec{\mathbf{x}}$")
        arrow(
            head=P_QUARTER,
            color=BLUE,
            text=with_basis_names(
                latex=r"$\vec{\mathbf{x}} * (\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2)$"
            ),
            align=LabelPos.l,
        )
        right_angle(corner=Point(x=0, y=0), toward_a=P_X, toward_b=P_QUARTER)
        # the label on the side the arrow points to, so that it is off the arrow
        arrow(
            head=P_ROTATED,
            color=PURPLE,
            text=r"$\vec{\mathbf{x}} * R$",
            align=LabelPos.l if P_ROTATED.x1() < 0 else LabelPos.r,
            offset=Point(x=-6 if P_ROTATED.x1() < 0 else 6, y=0),
        )
    return fig
