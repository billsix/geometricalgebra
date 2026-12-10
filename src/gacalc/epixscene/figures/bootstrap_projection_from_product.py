"""The live figures of ``notebooks/bootstrap-projection-from-product.py``: the
projection and rejection of ``x`` read off the product ``x * a`` times the inverse of
``a``.

CC0, like the other figure helpers.
"""

from __future__ import annotations

__all__: list[str] = ["product"]

from gacalc.epixscene.bootstrap_live import (
    BLACK,
    BLUE,
    GREEN,
    PURPLE,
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


def product(
    a: Vector, x: Vector, a_inverse: Vector, projection: Vector, values: PlotValues
) -> PendingFigure:
    """The dot part (green) and the wedge part (blue) of ``x`` against ``a``, each times
    the inverse of ``a`` (purple)."""
    P_A: Point = point_at(value=a, values=values)
    P_X: Point = point_at(value=x, values=values)
    P_INVERSE: Point = point_at(value=a_inverse, values=values)
    P_PROJECTION: Point = point_at(value=projection, values=values)
    fig: PendingFigure
    with scene_around(points=[P_A, P_X], unit_circle=True, relative_along=P_A) as fig:
        # no label on the angle: the label of the inverse of a sits there
        angle_mark(first=P_A, second=P_X, turn=True)
        arrow(head=P_A, color=BLACK, text=r"$\vec{\mathbf{a}}$")
        arrow(head=P_X, color=BLACK, text=r"$\vec{\mathbf{x}}$")
        arrow(head=P_PROJECTION, color=GREEN, width=2.4)
        note(
            at=0.75 * P_PROJECTION,
            text=r"$(\vec{\mathbf{x}} \cdot \vec{\mathbf{a}}) * \vec{\mathbf{a}}^{-1}$",
            color=GREEN,
            offset=Point(x=4, y=-6),
            align=LabelPos.br,
        )
        arrow(head=P_X, tail=P_PROJECTION, color=BLUE)
        note(
            at=0.5 * (P_PROJECTION + P_X),
            text=(
                r"$(\vec{\mathbf{x}} \wedge \vec{\mathbf{a}})"
                r" * \vec{\mathbf{a}}^{-1}$"
            ),
            color=BLUE,
            offset=Point(x=6, y=0),
            align=LabelPos.r,
        )
        right_angle(corner=P_PROJECTION, toward_a=P_A, toward_b=P_X - P_PROJECTION)
        arrow(head=P_INVERSE, color=PURPLE, width=3.0)
        note(
            at=P_INVERSE,
            text=r"$\vec{\mathbf{a}}^{-1}$",
            color=PURPLE,
            offset=Point(x=-2, y=6),
            align=LabelPos.t,
        )
    return fig
