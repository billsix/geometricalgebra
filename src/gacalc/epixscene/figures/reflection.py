"""The live figures of ``notebooks/reflection.py``: reflecting ``x`` in the line
through ``a``, by rotating ``a`` onto the ``e_1`` axis, flipping, and rotating back.

CC0, like the other figure helpers.
"""

from __future__ import annotations

__all__: list[str] = ["back", "flip", "given", "parts"]

from gacalc.base import with_basis_names
from gacalc.epixscene.bootstrap_live import (
    BLACK,
    BLUE,
    GREEN,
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
from gacalc.epixscene.frame_scene import equal_turns
from gacalc.g2 import Vector


def given(x: Vector, a: Vector, values: PlotValues) -> PendingFigure:
    """``x`` and the mirror line through ``a``."""
    P_X: Point = point_at(value=x, values=values)
    P_A: Point = point_at(value=a, values=values)
    fig: PendingFigure
    with scene_around(points=[P_X, P_A, -1 * P_A], relative_along=P_A) as fig:
        dashed_arrow(tail=-1 * P_A, head=P_A, color=BLACK)
        arrow(head=P_X, color=BLACK, text=r"$\vec{\mathbf{x}}$")
        arrow(head=P_A, color=BLACK, text=r"$\vec{\mathbf{a}}$", align=LabelPos.b)
    return fig


def flip(
    x_aligned: Vector, a_aligned: Vector, flipped: Vector, values: PlotValues
) -> PendingFigure:
    """``x`` and ``a`` turned so ``a`` lies on the ``e_1`` axis, and the flip there."""
    P_X_ALIGNED: Point = point_at(value=x_aligned, values=values)
    P_A_ALIGNED: Point = point_at(value=a_aligned, values=values)
    P_FLIPPED: Point = point_at(value=flipped, values=values)
    fig: PendingFigure
    with scene_around(
        points=[P_X_ALIGNED, P_A_ALIGNED, P_FLIPPED],
        unit_circle=True,
        relative_along=P_A_ALIGNED,
    ) as fig:
        equal_turns(
            pairs=[(P_X_ALIGNED, P_A_ALIGNED), (P_A_ALIGNED, P_FLIPPED)], step=0
        )
        arrow(head=P_X_ALIGNED, color=BLACK, text=r"$\vec{\mathbf{x}}'$")
        arrow(
            head=P_A_ALIGNED, color=BLACK, text=r"$\vec{\mathbf{a}}'$", align=LabelPos.b
        )
        arrow(
            head=P_FLIPPED,
            color=PURPLE,
            text=with_basis_names(
                latex=r"$x'_1 * \vec{\mathbf{e}}_1 - x'_2 * \vec{\mathbf{e}}_2$"
            ),
        )
    return fig


def back(x: Vector, a: Vector, reflection: Vector, values: PlotValues) -> PendingFigure:
    """The reflection turned back, beside ``x`` and the mirror line."""
    P_X: Point = point_at(value=x, values=values)
    P_A: Point = point_at(value=a, values=values)
    P_REFLECTION: Point = point_at(value=reflection, values=values)
    fig: PendingFigure
    with scene_around(
        points=[P_X, P_A, -1 * P_A, P_REFLECTION], unit_circle=True, relative_along=P_A
    ) as fig:
        equal_turns(pairs=[(P_X, P_A), (P_A, P_REFLECTION)], step=0)
        dashed_arrow(tail=-1 * P_A, head=P_A, color=BLACK)
        arrow(head=P_X, color=BLACK, text=r"$\vec{\mathbf{x}}$")
        arrow(head=P_A, color=BLACK, text=r"$\vec{\mathbf{a}}$", align=LabelPos.b)
        arrow(head=P_REFLECTION, color=PURPLE, text=r"reflection")
    return fig


def parts(
    x: Vector, a: Vector, projection: Vector, reflection: Vector, values: PlotValues
) -> PendingFigure:
    """The reflection as the projection (green) plus the rejection turned around
    (blue)."""
    P_X: Point = point_at(value=x, values=values)
    P_A: Point = point_at(value=a, values=values)
    P_REFLECTION: Point = point_at(value=reflection, values=values)
    P_PROJECTION: Point = point_at(value=projection, values=values)
    fig: PendingFigure
    with scene_around(
        points=[P_X, P_A, -1 * P_A, P_REFLECTION], unit_circle=True, relative_along=P_A
    ) as fig:
        equal_turns(pairs=[(P_X, P_A), (P_A, P_REFLECTION)], step=0)
        dashed_arrow(tail=-1 * P_A, head=P_A, color=BLACK)
        arrow(head=P_PROJECTION, color=GREEN, width=2.4)
        # right of the projection's tip, under the mirror line, clear of e_2's label
        note(
            at=P_PROJECTION,
            text=r"$\operatorname{proj}_{\vec{\mathbf{a}}}(\vec{\mathbf{x}})$",
            color=GREEN,
            offset=Point(x=16, y=-4),
            align=LabelPos.br,
        )
        arrow(head=P_X, tail=P_PROJECTION, color=BLUE)
        arrow(head=P_REFLECTION, tail=P_PROJECTION, color=BLUE)
        right_angle(
            corner=P_PROJECTION, toward_a=P_PROJECTION, toward_b=P_X - P_PROJECTION
        )
        note(
            at=0.5 * (P_PROJECTION + P_X),
            text=r"$\operatorname{rej}_{\vec{\mathbf{a}}}(\vec{\mathbf{x}})$",
            color=BLUE,
            offset=Point(x=6, y=0),
            align=LabelPos.r,
        )
        arrow(head=P_X, color=BLACK, text=r"$\vec{\mathbf{x}}$")
        arrow(head=P_REFLECTION, color=PURPLE, text=r"reflection")
    return fig
