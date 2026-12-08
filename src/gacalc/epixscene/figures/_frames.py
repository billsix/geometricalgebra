"""Drawing shared by the figure modules of the frame and measure notebooks
(``frame_qr_2d``, ``frame_qr_3d``, ``reference_angle_area_volume``,
``reference_wedge_product``).

CC0, like the other figure helpers.
"""

from __future__ import annotations

__all__: list[str] = ["box", "parallelogram"]


from gacalc.base import MultiVectorBase
from gacalc.epixscene.bootstrap_live import BLACK, scene_around
from gacalc.epixscene.figures import PlotValues, point_at
from gacalc.epixscene.frame_scene import (
    GRAY_EDGE,
    LabelPos,
    PendingFigure,
    Point,
    angle_mark,
    arrow,
    box_edges,
    coordinate_grid,
    note,
    patch,
    scene_3d,
)


def parallelogram(
    a: MultiVectorBase,
    b: MultiVectorBase,
    values: PlotValues,
    label: str,
    label_at: float,
) -> PendingFigure:
    """The angle from ``a`` to ``b`` and their parallelogram, ``label`` inside it at
    ``label_at`` times the far corner."""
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
        note(at=label_at * (P_A + P_B), text=label)
    return fig


def box(
    p: MultiVectorBase,
    q: MultiVectorBase,
    w: MultiVectorBase,
    values: PlotValues,
    lower_left: Point,
    upper_right: Point,
    label: str,
) -> PendingFigure:
    """The parallelogram of ``p`` and ``q`` shaded, ``label`` inside it, and the box
    that ``w`` sweeps it into."""
    P_P: Point = point_at(value=p, values=values)
    P_Q: Point = point_at(value=q, values=values)
    P_W: Point = point_at(value=w, values=values)
    fig: PendingFigure
    with scene_3d(lower_left=lower_left, upper_right=upper_right) as fig:
        coordinate_grid()
        patch(corners=[Point(x=0, y=0, z=0), P_P, P_P + P_Q, P_Q])
        angle_mark(first=P_P, second=P_Q, text=r"$\theta$", turn=True)
        box_edges(a=P_P, b=P_Q, c=P_W, color=GRAY_EDGE)
        arrow(
            head=P_P,
            text=r"$\vec{\mathbf{p}}$",
            offset=Point(x=4, y=-6),
            align=LabelPos.b,
        )
        arrow(head=P_Q, text=r"$\vec{\mathbf{q}}$")
        arrow(
            head=P_W,
            text=r"$\vec{\mathbf{w}}$",
            offset=Point(x=0, y=8),
            align=LabelPos.t,
        )
        note(at=0.5 * (P_P + P_Q), text=label)
    return fig
