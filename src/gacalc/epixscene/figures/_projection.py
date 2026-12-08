"""Drawing shared by the figure modules of the projection notebooks: the plane of ``p``
and ``q`` that several 3D figures draw their vectors in.

CC0, like the other figure helpers.
"""

from __future__ import annotations

__all__: list[str] = ["p_and_q_plane"]

from gacalc.epixscene.figures import PlotValues, point_at
from gacalc.epixscene.frame_scene import (
    LabelPos,
    Point,
    arrow,
    hidden_axes,
    plane_grid,
)
from gacalc.g3 import Vector


def p_and_q_plane(p: Vector, q: Vector, values: PlotValues) -> None:
    """The plane of ``p`` and ``q`` as a grid, the axes hidden, and ``p`` and ``q``."""
    P_P: Point = point_at(value=p, values=values)
    P_Q: Point = point_at(value=q, values=values)
    plane_grid(a=P_P, b=P_Q)
    hidden_axes()
    arrow(
        head=P_P,
        text=r"$\vec{\mathbf{p}}$",
        offset=Point(x=4, y=-6),
        align=LabelPos.b,
    )
    arrow(
        head=P_Q,
        text=r"$\vec{\mathbf{q}}$",
        offset=Point(x=-6, y=4),
        align=LabelPos.l,
    )
