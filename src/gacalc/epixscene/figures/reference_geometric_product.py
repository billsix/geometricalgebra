"""The live figures of ``notebooks/reference-geometric-product.py``: the product of
two vectors in the plane as the dot product and the wedge.

CC0, like the other figure helpers.
"""

from __future__ import annotations

__all__: list[str] = ["plane", "size"]

from gacalc import g2
from gacalc.epixscene.bootstrap_live import BLACK, scene_around
from gacalc.epixscene.figures import PlotValues, point_at
from gacalc.epixscene.frame_scene import (
    GREEN,
    LabelPos,
    PendingFigure,
    Point,
    angle_mark,
    arrow,
    dashed_arrow,
    note,
    patch,
    product_triangle,
    product_triangle_corners,
    right_angle,
)


def plane(
    a: g2.Vector, b: g2.Vector, along: g2.Vector, values: PlotValues
) -> PendingFigure:
    """``a`` and ``b``, ``b``'s part along ``a`` (green), and their parallelogram
    shaded."""
    P_A: Point = point_at(value=a, values=values)
    P_B: Point = point_at(value=b, values=values)
    P_ALONG: Point = point_at(value=along, values=values)
    fig: PendingFigure
    with scene_around(points=[P_A, P_B, P_A + P_B], relative_along=P_A) as fig:
        patch(corners=[Point(x=0, y=0), P_A, P_A + P_B, P_B])
        angle_mark(first=P_A, second=P_B, text=r"$\theta$", turn=True)
        arrow(head=P_ALONG, color=GREEN, width=3.2)
        arrow(head=P_A, color=BLACK, text=r"$\vec{\mathbf{a}}$", align=LabelPos.b)
        arrow(
            head=P_B,
            color=BLACK,
            text=r"$\vec{\mathbf{b}}$",
            offset=Point(x=-6, y=4),
            align=LabelPos.l,
        )
        dashed_arrow(tail=P_B, head=P_ALONG)
        right_angle(corner=P_ALONG, toward_a=-1 * P_ALONG, toward_b=P_B - P_ALONG)
        note(
            at=0.5 * (P_A + P_B) + Point(x=0.3, y=0.3),
            text=r"$\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}$",
        )
    return fig


def size(a: g2.Vector, b: g2.Vector, values: PlotValues) -> PendingFigure:
    """The triangle of ``b`` over ``a`` scaled by ``|a|``: the dot product and the
    wedge's magnitude as its legs."""
    P_A: Point = point_at(value=a, values=values)
    P_B: Point = point_at(value=b, values=values)
    fig: PendingFigure
    with scene_around(
        points=[P_A, P_B, *product_triangle_corners(first=P_A, second=P_B)]
    ) as fig:
        product_triangle(first=P_A, second=P_B)
    return fig
