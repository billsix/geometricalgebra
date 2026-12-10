"""The live figures of ``notebooks/projection-rejection-3d.py``: ``x`` in space split
into its projection onto the plane of ``p`` and ``q`` and its rejection away from it.

CC0, like the other figure helpers.
"""

from __future__ import annotations

__all__: list[str] = ["onto_plane"]

from gacalc.epixscene.figures import (
    SPACE_LOWER_LEFT,
    SPACE_UPPER_RIGHT,
    PlotValues,
    point_at,
)
from gacalc.epixscene.figures._projection import p_and_q_plane
from gacalc.epixscene.frame_scene import (
    BLUE,
    GREEN,
    LabelPos,
    PendingFigure,
    Point,
    arrow,
    note,
    right_angle,
    scene_3d,
)
from gacalc.g3 import Vector


def onto_plane(
    x: Vector, p: Vector, q: Vector, projection_plane: Vector, values: PlotValues
) -> PendingFigure:
    """``x`` as its projection onto the plane ``B`` of ``p`` and ``q`` (green) plus its
    rejection (blue)."""
    P_X: Point = point_at(value=x, values=values)
    P_PROJECTION: Point = point_at(value=projection_plane, values=values)
    fig: PendingFigure
    with scene_3d(lower_left=SPACE_LOWER_LEFT, upper_right=SPACE_UPPER_RIGHT) as fig:
        p_and_q_plane(p=p, q=q, values=values)
        arrow(
            head=P_PROJECTION,
            color=GREEN,
            text=r"$\operatorname{proj}_{B}(\vec{\mathbf{x}})$",
            offset=Point(x=6, y=-6),
            align=LabelPos.br,
        )
        arrow(head=P_X, tail=P_PROJECTION, color=BLUE)
        note(
            at=0.5 * (P_X + P_PROJECTION),
            text=r"$\operatorname{rej}_{B}(\vec{\mathbf{x}})$",
            color=BLUE,
            offset=Point(x=8, y=0),
            align=LabelPos.r,
        )
        right_angle(
            corner=P_PROJECTION,
            toward_a=-1 * P_PROJECTION,
            toward_b=P_X - P_PROJECTION,
        )
        arrow(head=P_X, text=r"$\vec{\mathbf{x}}$")
    return fig
