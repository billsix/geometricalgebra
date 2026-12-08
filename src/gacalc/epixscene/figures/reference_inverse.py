"""The live figure of ``notebooks/reference-inverse.py``: a vector and its inverse,
along the same line, either side of the unit circle.

CC0, like the other figure helpers.
"""

from __future__ import annotations

__all__: list[str] = ["plane"]

from gacalc import g2
from gacalc.epixscene.bootstrap_live import BLACK, scene_around
from gacalc.epixscene.figures import PlotValues, point_at
from gacalc.epixscene.frame_scene import (
    BLUE,
    LabelPos,
    PendingFigure,
    Point,
    arrow,
)


def plane(a: g2.Vector, inverse: g2.Vector, values: PlotValues) -> PendingFigure:
    """``a`` and its inverse (blue), with the unit circle."""
    P_A: Point = point_at(value=a, values=values)
    P_INVERSE: Point = point_at(value=inverse, values=values)
    fig: PendingFigure
    with scene_around(points=[P_A, P_INVERSE], unit_circle=True) as fig:
        arrow(head=P_A, color=BLACK, text=r"$\vec{\mathbf{a}}$")
        arrow(
            head=P_INVERSE,
            color=BLUE,
            width=2.4,
            text=r"$\vec{\mathbf{a}}^{-1}$",
            offset=Point(x=-4, y=8),
            align=LabelPos.tl,
        )
    return fig
