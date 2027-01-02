"""The live figures of ``notebooks/everything-in-3d.py`` that no other notebook draws.

CC0, like the other figure helpers.
"""

from __future__ import annotations

__all__: list[str] = ["one_vector", "tip_to_tail", "turned_about_normal", "unit_areas"]

from gacalc.base import MultiVectorBase
from gacalc.epixscene.figures import PlotValues, point_at
from gacalc.epixscene.frame_scene import (
    BLUE,
    GREEN,
    ORIGIN3,
    PURPLE,
    LabelPos,
    PendingFigure,
    Point,
    arrow,
    coordinate_grid,
    dashed_arrow,
    line,
    note,
    patch,
    right_angle,
    scene_3d,
)
from gacalc.g3 import Vector

# the frame of every figure
LOWER_LEFT: Point = Point(x=-2.6, y=-2.2)
UPPER_RIGHT: Point = Point(x=5.4, y=3.8)


def one_vector(a: Vector, values: PlotValues) -> PendingFigure:
    """``a`` above its shadow on the floor: the two right triangles of its length."""
    P_A: Point = point_at(value=a, values=values)
    P_FOOT: Point = Point(x=P_A.x1(), y=P_A.x2(), z=0)
    P_ALONG: Point = Point(x=P_A.x1(), y=0, z=0)
    fig: PendingFigure
    with scene_3d(lower_left=LOWER_LEFT, upper_right=UPPER_RIGHT) as fig:
        coordinate_grid()
        dashed_arrow(tail=ORIGIN3, head=P_ALONG, color=GREEN)
        dashed_arrow(tail=P_ALONG, head=P_FOOT, color=GREEN)
        arrow(head=P_FOOT, color=GREEN)
        dashed_arrow(tail=P_FOOT, head=P_A, color=BLUE)
        arrow(head=P_A, text=r"$\vec{\mathbf{a}}$")
        right_angle(corner=P_ALONG, toward_a=-1 * P_ALONG, toward_b=P_FOOT - P_ALONG)
        right_angle(corner=P_FOOT, toward_a=-1 * P_FOOT, toward_b=P_A - P_FOOT)
        note(
            at=0.5 * (P_FOOT + P_A),
            text=r"$a_3$",
            color=BLUE,
            offset=Point(x=6, y=0),
            align=LabelPos.r,
        )
        note(
            at=P_FOOT,
            text="the shadow",
            color=GREEN,
            offset=Point(x=4, y=-6),
            align=LabelPos.br,
        )
    return fig


def tip_to_tail(a: Vector, b: Vector, values: PlotValues) -> PendingFigure:
    """``a``, then ``b`` from its tip, and the sum (purple)."""
    P_A: Point = point_at(value=a, values=values)
    P_B: Point = point_at(value=b, values=values)
    fig: PendingFigure
    with scene_3d(lower_left=LOWER_LEFT, upper_right=UPPER_RIGHT) as fig:
        coordinate_grid()
        arrow(head=P_A, text=r"$\vec{\mathbf{a}}$", align=LabelPos.b)
        arrow(head=P_B, text=r"$\vec{\mathbf{b}}$", align=LabelPos.tl)
        dashed_arrow(tail=P_A, head=P_A + P_B)
        dashed_arrow(tail=P_B, head=P_A + P_B)
        arrow(
            head=P_A + P_B,
            color=PURPLE,
            text=r"$\vec{\mathbf{a}} + \vec{\mathbf{b}}$",
        )
    return fig


def unit_areas() -> PendingFigure:
    """The three unit squares on the basis vectors, each named by its product."""
    E_1: Point = Point(x=1, y=0, z=0)
    E_2: Point = Point(x=0, y=1, z=0)
    E_3: Point = Point(x=0, y=0, z=1)
    first: Point
    second: Point
    text: str
    align: LabelPos
    fig: PendingFigure
    with scene_3d(
        lower_left=Point(x=-1.0, y=-0.8),
        upper_right=Point(x=2.4, y=1.9),
        scale_in=1.4,
    ) as fig:
        for first, second, text, align in (
            (E_1, E_2, r"$\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2$", LabelPos.r),
            (E_1, E_3, r"$\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_3$", LabelPos.r),
            (E_2, E_3, r"$\vec{\mathbf{e}}_2 * \vec{\mathbf{e}}_3$", LabelPos.t),
        ):
            # no fill: each square would hide the one behind it
            line(tail=first, head=first + second, color=BLUE, width=1.4)
            line(tail=second, head=first + second, color=BLUE, width=1.4)
            note(
                at=first + second,
                text=text,
                color=BLUE,
                offset=Point(x=4, y=4),
                align=align,
            )
    return fig


def turned_about_normal(
    x: Vector,
    in_plane: Vector,
    turned_in_plane: MultiVectorBase,
    turned: MultiVectorBase,
    values: PlotValues,
) -> PendingFigure:
    """``x`` and its turned copy (blue) at the same height above the plane they turn in,
    each over its part in the plane (green), which is what turns."""
    P_X: Point = point_at(value=x, values=values)
    P_FLAT: Point = point_at(value=in_plane, values=values)
    P_FLAT_TURNED: Point = point_at(value=turned_in_plane, values=values)
    P_TURNED: Point = point_at(value=turned, values=values)
    P_HEIGHT: Point = P_X - P_FLAT
    fig: PendingFigure
    with scene_3d(lower_left=LOWER_LEFT, upper_right=UPPER_RIGHT) as fig:
        coordinate_grid()
        patch(corners=[ORIGIN3, P_FLAT, P_FLAT + P_FLAT_TURNED, P_FLAT_TURNED])
        arrow(head=P_FLAT, color=GREEN, text=r"$\vec{\mathbf{f}}$", align=LabelPos.b)
        arrow(
            head=P_FLAT_TURNED,
            color=GREEN,
            text=r"$\vec{\mathbf{f}}$, turned",
            offset=Point(x=0, y=-6),
            align=LabelPos.b,
        )
        dashed_arrow(tail=P_FLAT, head=P_X)
        dashed_arrow(tail=P_FLAT_TURNED, head=P_TURNED)
        arrow(head=P_HEIGHT, text=r"$\vec{\mathbf{h}}$", align=LabelPos.l)
        arrow(head=P_X, text=r"$\vec{\mathbf{x}}$", align=LabelPos.tl)
        arrow(head=P_TURNED, color=BLUE, text=r"$\vec{\mathbf{x}}$, turned")
        right_angle(corner=P_FLAT, toward_a=-1 * P_FLAT, toward_b=P_HEIGHT)
        right_angle(
            corner=P_FLAT_TURNED, toward_a=-1 * P_FLAT_TURNED, toward_b=P_HEIGHT
        )
    return fig
