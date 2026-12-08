"""The live figure of ``notebooks/three-dimensions.py``: two vectors in space and the
parallelogram they span.

CC0, like the other figure helpers.
"""

from __future__ import annotations

__all__: list[str] = ["pair"]

from gacalc.epixscene.figures import PlotValues, point_at
from gacalc.epixscene.frame_scene import (
    ORIGIN3,
    PLANE_FILL,
    PendingFigure,
    Point,
    angle_mark,
    arrow,
    coordinate_grid,
    patch,
    scene_3d,
)
from gacalc.g3 import Vector


def pair(p: Vector, q: Vector, values: PlotValues) -> PendingFigure:
    """``p``, ``q``, and the parallelogram they span."""
    P_P: Point = point_at(value=p, values=values)
    P_Q: Point = point_at(value=q, values=values)
    fig: PendingFigure
    with scene_3d(
        lower_left=Point(x=-2.6, y=-2.2),
        upper_right=Point(x=5.4, y=3.6),
    ) as fig:
        coordinate_grid()
        patch(corners=[ORIGIN3, P_P, P_P + P_Q, P_Q], color=PLANE_FILL)
        # no label on the angle: the label of e_2 sits there
        angle_mark(first=P_P, second=P_Q, turn=True)
        arrow(head=P_P, text=r"$\vec{\mathbf{p}}$")
        arrow(head=P_Q, text=r"$\vec{\mathbf{q}}$")
    return fig
