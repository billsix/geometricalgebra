"""The live figures of ``notebooks/reference-dot-product.py``: the dot product of two
vectors as a projection and as a product triangle, and the dot product of a vector with
a bivector in the plane and in space.

CC0, like the other figure helpers.
"""

from __future__ import annotations

__all__: list[str] = ["bivector", "space", "triangle", "vectors"]

from gacalc import g2, g3
from gacalc.epixscene.bootstrap_live import BLACK, scene_around
from gacalc.epixscene.figures import (
    SPACE_LOWER_LEFT,
    SPACE_UPPER_RIGHT,
    PlotValues,
    point_at,
)
from gacalc.epixscene.figures._projection import p_and_q_plane
from gacalc.epixscene.frame_scene import (
    BLUE,
    GREEN,
    LabelPos,
    PendingFigure,
    Point,
    angle_mark,
    arrow,
    dashed_arrow,
    note,
    product_triangle,
    product_triangle_corners,
    right_angle,
    scene_3d,
)


def vectors(
    a: g2.Vector, b: g2.Vector, along: g2.Vector, values: PlotValues
) -> PendingFigure:
    """``a`` and ``b``, the angle between them, and the projection of ``b`` onto ``a``
    (green)."""
    P_A: Point = point_at(value=a, values=values)
    P_B: Point = point_at(value=b, values=values)
    P_ALONG: Point = point_at(value=along, values=values)
    fig: PendingFigure
    with scene_around(points=[P_A, P_B], relative_along=P_A) as fig:
        angle_mark(first=P_A, second=P_B, text=r"$\theta$")
        arrow(head=P_ALONG, color=GREEN, width=3.2)
        arrow(head=P_A, color=BLACK, text=r"$\vec{\mathbf{a}}$", align=LabelPos.b)
        arrow(head=P_B, color=BLACK, text=r"$\vec{\mathbf{b}}$")
        dashed_arrow(tail=P_B, head=P_ALONG)
        note(
            at=P_ALONG,
            text=r"$\operatorname{proj}_{\vec{\mathbf{a}}}(\vec{\mathbf{b}})$",
            color=GREEN,
            offset=Point(x=10, y=-6),
            align=LabelPos.r,
        )
        right_angle(corner=P_ALONG, toward_a=P_A, toward_b=P_B - P_ALONG)
    return fig


def triangle(a: g2.Vector, b: g2.Vector, values: PlotValues) -> PendingFigure:
    """The product triangle of ``a`` and ``b``."""
    P_A: Point = point_at(value=a, values=values)
    P_B: Point = point_at(value=b, values=values)
    fig: PendingFigure
    with scene_around(
        points=[P_A, P_B, *product_triangle_corners(first=P_A, second=P_B)],
        relative_along=P_A,
    ) as fig:
        product_triangle(first=P_A, second=P_B, wedge_leg=False)
    return fig


def bivector(
    v: g2.Vector, dot_with_bivector: g2.Vector, values: PlotValues
) -> PendingFigure:
    """``v`` and ``v`` dotted with the bivector ``B`` (blue), a quarter turn apart."""
    P_V: Point = point_at(value=v, values=values)
    P_V_DOT_B: Point = point_at(value=dot_with_bivector, values=values)
    fig: PendingFigure
    with scene_around(points=[P_V, P_V_DOT_B], unit_circle=True) as fig:
        arrow(head=P_V, color=BLACK, text=r"$\vec{\mathbf{v}}$", align=LabelPos.b)
        arrow(head=P_V_DOT_B, color=BLUE, text=r"$\vec{\mathbf{v}} \cdot B$")
        right_angle(corner=Point(x=0, y=0), toward_a=P_V, toward_b=P_V_DOT_B)
    return fig


def space(
    p: g3.Vector,
    q: g3.Vector,
    w: g3.Vector,
    w_in_plane: g3.Vector,
    dot_with_plane: g3.Vector,
    values: PlotValues,
) -> PendingFigure:
    """``w``, its projection onto the plane of ``p`` and ``q`` (green), and ``w``
    dotted with that plane (blue), a quarter turn from the projection."""
    P_W: Point = point_at(value=w, values=values)
    P_W_IN_PLANE: Point = point_at(value=w_in_plane, values=values)
    P_W_DOT_B: Point = point_at(value=dot_with_plane, values=values)
    fig: PendingFigure
    with scene_3d(lower_left=SPACE_LOWER_LEFT, upper_right=SPACE_UPPER_RIGHT) as fig:
        p_and_q_plane(p=p, q=q, values=values)
        arrow(head=P_W_IN_PLANE, color=GREEN)
        dashed_arrow(tail=P_W, head=P_W_IN_PLANE)
        arrow(
            head=P_W_DOT_B,
            color=BLUE,
            text=r"$\vec{\mathbf{w}} \cdot B$",
            offset=Point(x=-6, y=4),
            align=LabelPos.l,
        )
        right_angle(
            corner=Point(x=0, y=0, z=0), toward_a=P_W_IN_PLANE, toward_b=P_W_DOT_B
        )
        arrow(head=P_W, text=r"$\vec{\mathbf{w}}$")
    return fig
