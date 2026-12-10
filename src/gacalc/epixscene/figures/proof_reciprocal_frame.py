"""The live figures of ``notebooks/proof-reciprocal-frame.py``: a frame and its
reciprocal frame in the plane, a vector rebuilt from its coordinates, and a frame and
its reciprocal frame in space.

CC0, like the other figure helpers.
"""

from __future__ import annotations

from gacalc.epixscene.figures import point_of

__all__: list[str] = ["frame", "rebuilt", "space"]

from collections.abc import Sequence

from gacalc.base import MultiVectorBase, Real
from gacalc.epixscene.bootstrap_live import (
    BLACK,
    BLUE,
    GREEN,
    ORIGIN2,
    PURPLE,
    LabelPos,
    PendingFigure,
    Point,
    arrow,
    dashed_arrow,
    note,
    right_angle,
    scene_around,
)
from gacalc.epixscene.figures import PlotValues, point_at
from gacalc.epixscene.frame_scene import coordinate_grid, scene_3d
from gacalc.g2 import G


def frame(
    a_1: MultiVectorBase,
    a_2: MultiVectorBase,
    reciprocal: Sequence[MultiVectorBase],
    values: PlotValues,
) -> PendingFigure:
    """The frame ``a_1``, ``a_2`` and its reciprocal frame, each reciprocal vector at a
    right angle to the other frame vector."""
    P_A_1: Point = point_at(value=a_1, values=values)
    P_A_2: Point = point_at(value=a_2, values=values)
    P_UPPER_1: Point = point_at(value=reciprocal[0], values=values)
    P_UPPER_2: Point = point_at(value=reciprocal[1], values=values)
    fig: PendingFigure
    with scene_around(
        points=[P_A_1, P_A_2, P_UPPER_1, P_UPPER_2],
        unit_circle=True,
        relative_along=P_A_1,
        relative_across=P_A_2,
    ) as fig:
        arrow(head=P_A_1, color=BLACK, text=r"$\vec{\mathbf{a}}_1$")
        arrow(head=P_A_2, color=BLACK, text=r"$\vec{\mathbf{a}}_2$", align=LabelPos.l)
        # below its arrowhead, clear of the e_1 label
        arrow(
            head=P_UPPER_1,
            color=GREEN,
            text=r"$\vec{\mathbf{a}}^1$",
            offset=Point(x=0, y=-8),
            align=LabelPos.b,
        )
        arrow(
            head=P_UPPER_2, color=BLUE, text=r"$\vec{\mathbf{a}}^2$", align=LabelPos.l
        )
        right_angle(corner=ORIGIN2, toward_a=P_A_2, toward_b=P_UPPER_1)
        right_angle(corner=ORIGIN2, toward_a=P_A_1, toward_b=P_UPPER_2)
    return fig


def rebuilt(
    a_1: MultiVectorBase,
    a_2: MultiVectorBase,
    y: MultiVectorBase,
    x_1: Real,
    values: PlotValues,
) -> PendingFigure:
    """``y`` (purple) as ``x_1 * a_1`` (green) plus ``x_2 * a_2`` (blue)."""
    P_A_1: Point = point_at(value=a_1, values=values)
    P_A_2: Point = point_at(value=a_2, values=values)
    P_Y: Point = point_at(value=y, values=values)
    P_X1_A1: Point = point_at(value=G.from_real(x_1) * a_1, values=values)
    fig: PendingFigure
    with scene_around(
        points=[P_A_1, P_A_2, P_Y],
        unit_circle=True,
        relative_along=P_A_1,
        relative_across=P_A_2,
    ) as fig:
        arrow(head=P_Y, color=PURPLE, text=r"$\vec{\mathbf{y}}$")
        arrow(head=P_X1_A1, color=GREEN, text=r"$x_1 * \vec{\mathbf{a}}_1$")
        arrow(head=P_Y, tail=P_X1_A1, color=BLUE)
        note(
            at=0.5 * (P_X1_A1 + P_Y),
            text=r"$x_2 * \vec{\mathbf{a}}_2$",
            color=BLUE,
            offset=Point(x=6, y=0),
            align=LabelPos.r,
        )
        dashed_arrow(
            tail=Point(x=0, y=0),
            head=P_A_2,
            color=BLACK,
            text=r"$\vec{\mathbf{a}}_2$",
        )
    return fig


def space(
    space_frame: Sequence[MultiVectorBase],
    space_reciprocal: Sequence[MultiVectorBase],
) -> PendingFigure:
    """A frame in space (black) and its reciprocal frame (green), drawn from their
    numbers."""
    P_B: list[Point] = [point_of(value=lower) for lower in space_frame]
    P_B_UPPER: list[Point] = [point_of(value=upper) for upper in space_reciprocal]
    fig: PendingFigure
    with scene_3d(
        lower_left=Point(x=-1.0, y=-1.6),
        upper_right=Point(x=5.4, y=3.6),
    ) as fig:
        coordinate_grid()
        # the reciprocal vectors are short: each label goes where its arrow leaves room
        upper_labels: list[tuple[Point, LabelPos]] = [
            (Point(x=4, y=-8), LabelPos.br),
            (Point(x=-14, y=0), LabelPos.l),
            (Point(x=0, y=6), LabelPos.t),
        ]
        index: int
        for index in range(3):
            arrow(
                head=P_B[index],
                color=BLACK,
                text=rf"$\vec{{\mathbf{{b}}}}_{index + 1}$",
            )
            arrow(
                head=P_B_UPPER[index],
                color=GREEN,
                text=rf"$\vec{{\mathbf{{b}}}}^{index + 1}$",
                offset=upper_labels[index][0],
                align=upper_labels[index][1],
            )
    return fig
