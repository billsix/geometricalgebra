"""The live figures of ``notebooks/reference-wedge-product.py``: the wedge of two
vectors as a parallelogram, its right triangle, and the box of three vectors in space.

CC0, like the other figure helpers.
"""

from __future__ import annotations

__all__: list[str] = ["plane", "space", "triangle"]

from gacalc import g2, g3
from gacalc.epixscene.bootstrap_live import scene_around
from gacalc.epixscene.figures import PlotValues, _frames, point_at
from gacalc.epixscene.frame_scene import (
    PendingFigure,
    Point,
    product_triangle,
    product_triangle_corners,
)


def plane(a: g2.Vector, b: g2.Vector, values: PlotValues) -> PendingFigure:
    """The angle from ``a`` to ``b``, and the parallelogram of their wedge."""
    return _frames.parallelogram(
        a=a,
        b=b,
        values=values,
        label=r"$\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}$",
        label_at=0.5,
    )


def triangle(a: g2.Vector, b: g2.Vector, values: PlotValues) -> PendingFigure:
    """The right triangle of ``b`` over ``a`` scaled by ``|a|``, its leg the wedge."""
    P_A: Point = point_at(value=a, values=values)
    P_B: Point = point_at(value=b, values=values)
    fig: PendingFigure
    with scene_around(
        points=[P_A, P_B, *product_triangle_corners(first=P_A, second=P_B)],
        relative_along=P_A,
    ) as fig:
        product_triangle(first=P_A, second=P_B, dot_leg=False)
    return fig


def space(
    p: g3.Vector,
    q: g3.Vector,
    w: g3.Vector,
    values: PlotValues,
    lower_left: Point,
    upper_right: Point,
) -> PendingFigure:
    """The parallelogram ``p ∧ q`` shaded, and the box that ``w`` sweeps it into."""
    return _frames.box(
        p=p,
        q=q,
        w=w,
        values=values,
        lower_left=lower_left,
        upper_right=upper_right,
        label=r"$\vec{\mathbf{p}} \wedge \vec{\mathbf{q}}$",
    )
