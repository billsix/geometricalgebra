"""The live figures of ``notebooks/reference-reflection.py``: ``x`` reflected across a
line in the plane and across a plane in space.

CC0, like the other figure helpers.
"""

from __future__ import annotations

__all__: list[str] = ["plane", "space"]

from gacalc import g2, g3
from gacalc.epixscene.bootstrap_live import BLACK, scene_around
from gacalc.epixscene.figures import (
    SPACE_LOWER_LEFT,
    SPACE_UPPER_RIGHT,
    PlotValues,
    point_at,
)
from gacalc.epixscene.frame_scene import (
    BLUE,
    LabelPos,
    PendingFigure,
    Point,
    arrow,
    dashed_arrow,
    hidden_axes,
    line,
    plane_grid,
    right_angle,
    scene_3d,
)


def plane(
    x: g2.Vector, a: g2.Vector, reflection: g2.Vector, values: PlotValues
) -> PendingFigure:
    """``x`` and its reflection (blue) across the line through ``a``."""
    P_X: Point = point_at(value=x, values=values)
    P_A: Point = point_at(value=a, values=values)
    P_REFLECTION: Point = point_at(value=reflection, values=values)
    P_FOOT: Point = 0.5 * (P_X + P_REFLECTION)
    fig: PendingFigure
    with scene_around(
        points=[P_X, P_A, P_REFLECTION, -0.3 * P_A],
        unit_circle=True,
        relative_along=P_A,
    ) as fig:
        line(tail=-0.3 * P_A, head=1.2 * P_A)
        arrow(head=P_A, color=BLACK, text=r"$\vec{\mathbf{a}}$", align=LabelPos.b)
        arrow(head=P_X, color=BLACK, text=r"$\vec{\mathbf{x}}$")
        arrow(
            head=P_REFLECTION,
            color=BLUE,
            text=r"$\operatorname{ref}_{\vec{\mathbf{a}}}(\vec{\mathbf{x}})$",
        )
        dashed_arrow(tail=P_X, head=P_REFLECTION)
        right_angle(corner=P_FOOT, toward_a=P_A, toward_b=P_X - P_FOOT)
    return fig


def space(
    p: g3.Vector,
    q: g3.Vector,
    x_space: g3.Vector,
    reflection_in_plane: g3.Vector,
    values: PlotValues,
) -> PendingFigure:
    """``x`` and its reflection (blue) across the plane ``B`` of ``p`` and ``q``."""
    P_P: Point = point_at(value=p, values=values)
    P_Q: Point = point_at(value=q, values=values)
    P_X_SPACE: Point = point_at(value=x_space, values=values)
    P_MIRRORED: Point = point_at(value=reflection_in_plane, values=values)
    fig: PendingFigure
    with scene_3d(lower_left=SPACE_LOWER_LEFT, upper_right=SPACE_UPPER_RIGHT) as fig:
        plane_grid(a=P_P, b=P_Q)
        hidden_axes()
        dashed_arrow(
            tail=Point(x=0, y=0, z=0),
            head=P_MIRRORED,
            color=BLUE,
            text=r"$\operatorname{ref}_{B}(\vec{\mathbf{x}})$",
            offset=Point(x=8, y=-6),
            align=LabelPos.br,
        )
        line(tail=P_X_SPACE, head=P_MIRRORED, color=BLUE, width=0.6)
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
        arrow(head=P_X_SPACE, text=r"$\vec{\mathbf{x}}$")
    return fig
