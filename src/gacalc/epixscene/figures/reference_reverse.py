"""The live figures of ``notebooks/reference-reverse.py``: the product of two vectors
and its reverse, the same parallelogram with the angle turning the other way.

CC0, like the other figure helpers.
"""

from __future__ import annotations

__all__: list[str] = ["product", "reverse"]

from gacalc import g2
from gacalc.epixscene.bootstrap_live import BLACK, scene_around
from gacalc.epixscene.figures import PlotValues, point_at
from gacalc.epixscene.frame_scene import (
    LabelPos,
    PendingFigure,
    Point,
    angle_mark,
    arrow,
    note,
    patch,
)


def product(a: g2.Vector, b: g2.Vector, values: PlotValues) -> PendingFigure:
    """``a * b``: the parallelogram of ``a`` and ``b``, the angle from ``a`` to
    ``b``."""
    P_A: Point = point_at(value=a, values=values)
    P_B: Point = point_at(value=b, values=values)
    fig: PendingFigure
    with scene_around(points=[P_A, P_B, P_A + P_B]) as fig:
        patch(corners=[Point(x=0, y=0), P_A, P_A + P_B, P_B])
        angle_mark(first=P_A, second=P_B, text=r"$\theta$", turn=True)
        arrow(head=P_A, color=BLACK, text=r"$\vec{\mathbf{a}}$", align=LabelPos.b)
        arrow(
            head=P_B,
            color=BLACK,
            text=r"$\vec{\mathbf{b}}$",
            offset=Point(x=-6, y=4),
            align=LabelPos.l,
        )
        note(
            at=0.5 * (P_A + P_B),
            text=r"$\vec{\mathbf{a}} * \vec{\mathbf{b}}$",
        )
    return fig


def reverse(a: g2.Vector, b: g2.Vector, values: PlotValues) -> PendingFigure:
    """``b * a``, the reverse: the same parallelogram, the angle from ``b`` to
    ``a``."""
    P_A: Point = point_at(value=a, values=values)
    P_B: Point = point_at(value=b, values=values)
    fig: PendingFigure
    with scene_around(points=[P_A, P_B, P_A + P_B]) as fig:
        patch(corners=[Point(x=0, y=0), P_A, P_A + P_B, P_B])
        angle_mark(first=P_B, second=P_A, text=r"$\theta$", turn=True)
        arrow(head=P_A, color=BLACK, text=r"$\vec{\mathbf{a}}$", align=LabelPos.b)
        arrow(
            head=P_B,
            color=BLACK,
            text=r"$\vec{\mathbf{b}}$",
            offset=Point(x=-6, y=4),
            align=LabelPos.l,
        )
        note(
            at=0.5 * (P_A + P_B),
            text=r"$\vec{\mathbf{b}} * \vec{\mathbf{a}}$",
        )
    return fig
