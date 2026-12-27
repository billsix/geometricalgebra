"""The live figures of ``notebooks/vectors-as-number-lines.py``: a vector as the unit
of a slanted number line, two number lines along the same direction, and the axes as
number lines.

CC0, like the other figure helpers.
"""

from __future__ import annotations

from gacalc.epixscene.figures import point_of

__all__: list[str] = ["axes", "number_line", "two_lines"]

from gacalc.base import with_basis_names
from gacalc.epixscene.bootstrap_live import (
    BLACK,
    BLUE,
    GREEN,
    PURPLE,
    PendingFigure,
    Point,
    arrow,
    right_angle,
    scene_around,
)
from gacalc.epixscene.figures import PlotValues, point_at
from gacalc.epixscene.line_scene import slanted_number_line
from gacalc.g2 import Vector, e_1, e_2


def number_line(v: Vector, values: PlotValues) -> PendingFigure:
    """``v`` and the number line it is the unit of (green)."""
    P_V: Point = point_at(value=v, values=values)
    fig: PendingFigure
    with scene_around(points=[-2 * P_V, 3 * P_V], ruled=False) as fig:
        slanted_number_line(
            unit=P_V, low=-2, high=3, color=GREEN, labels=(-2, -1, 2, 3)
        )
        arrow(head=P_V, color=BLACK, text=r"$\vec{\mathbf{v}}$")
    return fig


def two_lines(v: Vector, p: Vector, values: PlotValues) -> PendingFigure:
    """The point ``p`` (purple) read on the number line of ``v`` (green) and on the
    one of ``2 * v`` (blue)."""
    P_V: Point = point_at(value=v, values=values)
    P_P: Point = point_at(value=p, values=values)
    # a unit step across the line, to set the two number lines either side of it
    ACROSS: Point = (1 / P_V.norm()) * Point(x=-P_V.x2(), y=P_V.x1())
    fig: PendingFigure
    with scene_around(points=[-1 * P_V, 4 * P_V], ruled=False) as fig:
        slanted_number_line(
            unit=P_V,
            low=-1,
            high=4,
            color=GREEN,
            labels=(1, 2, 3),
            side=1,
            offset=0.3 * ACROSS,
        )
        slanted_number_line(
            unit=2 * P_V,
            low=0,
            high=2,
            color=BLUE,
            labels=(1, 2),
            side=-1,
            offset=-0.3 * ACROSS,
        )
        arrow(head=P_P, color=PURPLE, text=r"$3 * \vec{\mathbf{v}}$")
    return fig


def axes() -> PendingFigure:
    """The ``e_1`` axis (green) and the ``e_2`` axis (blue) as number lines."""
    P_E1: Point = point_of(value=e_1)
    P_E2: Point = point_of(value=e_2)
    fig: PendingFigure
    with scene_around(
        points=[-3 * P_E1, 3 * P_E1, -3 * P_E2, 3 * P_E2],
        basis=False,
        ruled=False,
    ) as fig:
        slanted_number_line(
            unit=P_E1, low=-3, high=3, color=GREEN, labels=(-2, 2), side=-1
        )
        slanted_number_line(
            unit=P_E2, low=-3, high=3, color=BLUE, labels=(-2, 2), side=1
        )
        arrow(
            head=P_E1, color=GREEN, text=with_basis_names(latex=r"$\vec{\mathbf{e}}_1$")
        )
        arrow(
            head=P_E2, color=BLUE, text=with_basis_names(latex=r"$\vec{\mathbf{e}}_2$")
        )
        right_angle(corner=Point(x=0, y=0), toward_a=P_E1, toward_b=P_E2)
    return fig
