"""The live figures of ``notebooks/reference-cross-product.py``: the cross product
standing straight out of the parallelogram of the wedge.

CC0, like the other figure helpers.
"""

from __future__ import annotations

__all__: list[str] = ["space"]

from gacalc import g3
from gacalc.epixscene.figures import PlotValues, point_at
from gacalc.epixscene.frame_scene import (
    BLUE,
    LabelPos,
    PendingFigure,
    Point,
    angle_mark,
    arrow,
    coordinate_grid,
    note,
    patch,
    right_angle,
    scene_3d,
)

# the frame of the figure
LOWER_LEFT: Point = Point(x=-1.6, y=-1.6)
UPPER_RIGHT: Point = Point(x=4.6, y=3.4)


def space(
    p: g3.Vector, q: g3.Vector, cross: g3.Vector, values: PlotValues
) -> PendingFigure:
    """The parallelogram ``p ^ q`` shaded and ``p x q`` (blue) perpendicular to it."""
    P_P: Point = point_at(value=p, values=values)
    P_Q: Point = point_at(value=q, values=values)
    P_CROSS: Point = point_at(value=cross, values=values)
    fig: PendingFigure
    with scene_3d(lower_left=LOWER_LEFT, upper_right=UPPER_RIGHT) as fig:
        coordinate_grid()
        patch(corners=[Point(x=0, y=0, z=0), P_P, P_P + P_Q, P_Q])
        angle_mark(first=P_P, second=P_Q, text=r"$\theta$", turn=True)
        arrow(
            head=P_P,
            text=r"$\vec{\mathbf{p}}$",
            offset=Point(x=4, y=-6),
            align=LabelPos.b,
        )
        arrow(head=P_Q, text=r"$\vec{\mathbf{q}}$")
        note(
            at=0.5 * (P_P + P_Q),
            text=r"$\vec{\mathbf{p}} \wedge \vec{\mathbf{q}}$",
        )
        arrow(
            head=P_CROSS,
            color=BLUE,
            text=r"$\vec{\mathbf{p}} \times \vec{\mathbf{q}}$",
            offset=Point(x=-6, y=4),
            align=LabelPos.l,
        )
        right_angle(corner=Point(x=0, y=0, z=0), toward_a=P_P, toward_b=P_CROSS)
    return fig
