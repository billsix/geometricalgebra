"""The live figure of ``notebooks/reference-scaling-translation.py``: a vector scaled
by ``m`` and then translated by ``b``, in the plane.

CC0, like the other figure helpers.
"""

from __future__ import annotations

__all__: list[str] = ["plane"]

from gacalc import g2
from gacalc.epixscene.bootstrap_live import BLACK, scene_around
from gacalc.epixscene.figures import PlotValues, point_at
from gacalc.epixscene.frame_scene import (
    BLUE,
    GREEN,
    LabelPos,
    PendingFigure,
    Point,
    arrow,
)


def plane(
    x: g2.Vector, scaled: g2.Vector, moved: g2.Vector, values: PlotValues
) -> PendingFigure:
    """``x``, ``m * x`` (green), and the step ``+ b`` to the translated result
    (blue)."""
    P_X: Point = point_at(value=x, values=values)
    P_SCALED: Point = point_at(value=scaled, values=values)
    P_MOVED: Point = point_at(value=moved, values=values)
    fig: PendingFigure
    with scene_around(points=[P_X, P_SCALED, P_MOVED]) as fig:
        arrow(
            head=P_SCALED,
            color=GREEN,
            text=r"$m * \vec{\mathbf{x}}$",
            offset=Point(x=8, y=-8),
            align=LabelPos.br,
        )
        arrow(
            head=P_X,
            color=BLACK,
            text=r"$\vec{\mathbf{x}}$",
            offset=Point(x=-4, y=8),
            align=LabelPos.tl,
        )
        arrow(head=P_MOVED, tail=P_SCALED, color=BLUE, text=r"$+ \vec{\mathbf{b}}$")
    return fig
