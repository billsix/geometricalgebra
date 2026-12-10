"""The live figures of ``notebooks/reference-projection-rejection.py``: the projection
and rejection of ``x`` in the plane, onto a vector in space, and onto a plane in space.

CC0, like the other figure helpers.
"""

from __future__ import annotations

__all__: list[str] = ["onto_plane", "onto_vector", "plane"]

from gacalc import g2, g3
from gacalc.epixscene.bootstrap_live import BLACK, scene_around
from gacalc.epixscene.figures import PlotValues, point_at
from gacalc.epixscene.figures._projection import p_and_q_plane
from gacalc.epixscene.frame_scene import (
    BLUE,
    GREEN,
    LabelPos,
    PendingFigure,
    Point,
    arrow,
    coordinate_grid,
    note,
    right_angle,
    scene_3d,
)

# the frame of both figures in space
LOWER_LEFT: Point = Point(x=-3.0, y=-2.4)
UPPER_RIGHT: Point = Point(x=4.6, y=3.6)


def plane(
    a: g2.Vector, x: g2.Vector, projection: g2.Vector, values: PlotValues
) -> PendingFigure:
    """``x`` in the plane as its projection onto ``a`` (green) plus its rejection
    (blue)."""
    P_A: Point = point_at(value=a, values=values)
    P_X: Point = point_at(value=x, values=values)
    P_PROJECTION: Point = point_at(value=projection, values=values)
    fig: PendingFigure
    with scene_around(points=[P_A, P_X], relative_along=P_A) as fig:
        arrow(head=P_A, color=BLACK, text=r"$\vec{\mathbf{a}}$", align=LabelPos.b)
        arrow(head=P_X, color=BLACK, text=r"$\vec{\mathbf{x}}$")
        arrow(head=P_PROJECTION, color=GREEN, width=2.4)
        note(
            at=0.8 * P_PROJECTION,
            text=r"$\operatorname{proj}_{\vec{\mathbf{a}}}(\vec{\mathbf{x}})$",
            color=GREEN,
            offset=Point(x=12, y=-12),
            align=LabelPos.br,
        )
        arrow(head=P_X, tail=P_PROJECTION, color=BLUE)
        note(
            at=0.5 * (P_PROJECTION + P_X),
            text=r"$\operatorname{rej}_{\vec{\mathbf{a}}}(\vec{\mathbf{x}})$",
            color=BLUE,
            offset=Point(x=6, y=0),
            align=LabelPos.r,
        )
        right_angle(corner=P_PROJECTION, toward_a=P_A, toward_b=P_X - P_PROJECTION)
    return fig


def onto_vector(
    p: g3.Vector,
    x_space: g3.Vector,
    projection_onto_vector: g3.Vector,
    values: PlotValues,
) -> PendingFigure:
    """``x`` in space as its projection onto ``p`` (green) plus its rejection (blue)."""
    P_P: Point = point_at(value=p, values=values)
    P_X_SPACE: Point = point_at(value=x_space, values=values)
    P_ONTO_VECTOR: Point = point_at(value=projection_onto_vector, values=values)
    fig: PendingFigure
    with scene_3d(lower_left=LOWER_LEFT, upper_right=UPPER_RIGHT) as fig:
        coordinate_grid()
        arrow(head=P_ONTO_VECTOR, color=GREEN, width=2.4)
        arrow(
            head=P_P,
            text=r"$\vec{\mathbf{p}}$",
            offset=Point(x=0, y=8),
            align=LabelPos.t,
        )
        arrow(head=P_X_SPACE, text=r"$\vec{\mathbf{x}}$")
        note(
            at=P_ONTO_VECTOR,
            text=r"$\operatorname{proj}_{\vec{\mathbf{p}}}(\vec{\mathbf{x}})$",
            color=GREEN,
            offset=Point(x=0, y=-10),
            align=LabelPos.br,
        )
        arrow(head=P_X_SPACE, tail=P_ONTO_VECTOR, color=BLUE)
        note(
            at=0.5 * (P_ONTO_VECTOR + P_X_SPACE),
            text=r"$\operatorname{rej}_{\vec{\mathbf{p}}}(\vec{\mathbf{x}})$",
            color=BLUE,
            offset=Point(x=8, y=0),
            align=LabelPos.r,
        )
        right_angle(
            corner=P_ONTO_VECTOR, toward_a=P_P, toward_b=P_X_SPACE - P_ONTO_VECTOR
        )
    return fig


def onto_plane(
    p: g3.Vector,
    q: g3.Vector,
    x_space: g3.Vector,
    projection_onto_plane: g3.Vector,
    values: PlotValues,
) -> PendingFigure:
    """``x`` in space as its projection onto the plane ``B`` of ``p`` and ``q``
    (green) plus its rejection (blue)."""
    P_X_SPACE: Point = point_at(value=x_space, values=values)
    P_ONTO_PLANE: Point = point_at(value=projection_onto_plane, values=values)
    fig: PendingFigure
    with scene_3d(lower_left=LOWER_LEFT, upper_right=UPPER_RIGHT) as fig:
        p_and_q_plane(p=p, q=q, values=values)
        arrow(
            head=P_ONTO_PLANE,
            color=GREEN,
            text=r"$\operatorname{proj}_{B}(\vec{\mathbf{x}})$",
            offset=Point(x=8, y=-6),
            align=LabelPos.br,
        )
        arrow(head=P_X_SPACE, tail=P_ONTO_PLANE, color=BLUE)
        note(
            at=0.5 * (P_X_SPACE + P_ONTO_PLANE),
            text=r"$\operatorname{rej}_{B}(\vec{\mathbf{x}})$",
            color=BLUE,
            offset=Point(x=8, y=0),
            align=LabelPos.r,
        )
        right_angle(
            corner=P_ONTO_PLANE,
            toward_a=-1 * P_ONTO_PLANE,
            toward_b=P_X_SPACE - P_ONTO_PLANE,
        )
        arrow(head=P_X_SPACE, text=r"$\vec{\mathbf{x}}$")
    return fig
