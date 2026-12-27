"""The live figures of ``notebooks/proof-cross.py``: the cross product of ``a`` and
``b`` by turning them onto ``e_1`` and back.

CC0, like the other figure helpers.
"""

from __future__ import annotations

__all__: list[str] = ["aligned", "back", "given", "reduced"]

from gacalc.base import with_basis_names
from gacalc.epixscene.figures import PlotValues, point_at
from gacalc.epixscene.frame_scene import (
    ORIGIN3,
    PURPLE,
    LabelPos,
    PendingFigure,
    Point,
    arrow,
    coordinate_grid,
    dashed_arrow,
    right_angle,
    scene_3d,
)
from gacalc.g3 import Vector

# the frame of every figure
LOWER_LEFT: Point = Point(x=-2.6, y=-2.2)
UPPER_RIGHT: Point = Point(x=5.4, y=3.6)


def given(a: Vector, b: Vector, values: PlotValues) -> PendingFigure:
    """``a`` and ``b`` in space."""
    P_A: Point = point_at(value=a, values=values)
    P_B: Point = point_at(value=b, values=values)
    fig: PendingFigure
    with scene_3d(lower_left=LOWER_LEFT, upper_right=UPPER_RIGHT) as fig:
        coordinate_grid()
        arrow(head=P_A, text=r"$\vec{\mathbf{a}}$")
        arrow(head=P_B, text=r"$\vec{\mathbf{b}}$")
    return fig


def aligned(
    a: Vector, b: Vector, a_aligned: Vector, b_aligned: Vector, values: PlotValues
) -> PendingFigure:
    """``a`` turned onto ``e_1`` and ``b`` riding along to ``b'``."""
    P_A: Point = point_at(value=a, values=values)
    P_B: Point = point_at(value=b, values=values)
    P_A_ALIGNED: Point = point_at(value=a_aligned, values=values)
    P_B_ALIGNED: Point = point_at(value=b_aligned, values=values)
    fig: PendingFigure
    with scene_3d(lower_left=LOWER_LEFT, upper_right=UPPER_RIGHT) as fig:
        coordinate_grid()
        dashed_arrow(tail=ORIGIN3, head=P_A, text=r"$\vec{\mathbf{a}}$")
        dashed_arrow(tail=ORIGIN3, head=P_B, text=r"$\vec{\mathbf{b}}$")
        arrow(
            head=P_A_ALIGNED,
            text=with_basis_names(latex=r"$|\vec{\mathbf{a}}| * \vec{\mathbf{e}}_1$"),
            offset=Point(x=-4, y=-10),
            align=LabelPos.bl,
        )
        arrow(head=P_B_ALIGNED, text=r"$\vec{\mathbf{b}}'$")
    return fig


def reduced(
    a_aligned: Vector, b_reduced: Vector, cross_reduced: Vector, values: PlotValues
) -> PendingFigure:
    """With ``a`` on ``e_1``, the cross product (purple) is a multiple of ``e_3``."""
    P_A_ALIGNED: Point = point_at(value=a_aligned, values=values)
    P_B_REDUCED: Point = point_at(value=b_reduced, values=values)
    P_CROSS_REDUCED: Point = point_at(value=cross_reduced, values=values)
    fig: PendingFigure
    with scene_3d(lower_left=LOWER_LEFT, upper_right=UPPER_RIGHT) as fig:
        coordinate_grid()
        arrow(
            head=P_A_ALIGNED,
            text=with_basis_names(latex=r"$|\vec{\mathbf{a}}| * \vec{\mathbf{e}}_1$"),
            offset=Point(x=-4, y=-10),
            align=LabelPos.bl,
        )
        arrow(head=P_B_REDUCED, text=r"$\vec{\mathbf{b}}''$")
        arrow(
            head=P_CROSS_REDUCED,
            color=PURPLE,
            text=with_basis_names(
                latex=r"$|\vec{\mathbf{a}}| * b''_2 * \vec{\mathbf{e}}_3$"
            ),
            align=LabelPos.l,
        )
        right_angle(corner=ORIGIN3, toward_a=P_A_ALIGNED, toward_b=P_CROSS_REDUCED)
        right_angle(corner=ORIGIN3, toward_a=P_B_REDUCED, toward_b=P_CROSS_REDUCED)
    return fig


def back(
    a: Vector, b: Vector, by_natural_basis: Vector, values: PlotValues
) -> PendingFigure:
    """``a``, ``b`` and their cross product (purple), turned back."""
    P_A: Point = point_at(value=a, values=values)
    P_B: Point = point_at(value=b, values=values)
    P_CROSS: Point = point_at(value=by_natural_basis, values=values)
    fig: PendingFigure
    with scene_3d(lower_left=LOWER_LEFT, upper_right=UPPER_RIGHT) as fig:
        coordinate_grid()
        arrow(head=P_A, text=r"$\vec{\mathbf{a}}$")
        arrow(head=P_B, text=r"$\vec{\mathbf{b}}$")
        arrow(
            head=P_CROSS,
            color=PURPLE,
            text=r"$\vec{\mathbf{a}} \times \vec{\mathbf{b}}$",
            align=LabelPos.l,
        )
        right_angle(corner=ORIGIN3, toward_a=P_A, toward_b=P_CROSS)
        right_angle(corner=ORIGIN3, toward_a=P_B, toward_b=P_CROSS)
    return fig
