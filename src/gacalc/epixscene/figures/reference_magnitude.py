"""The live figures of ``notebooks/reference-magnitude.py``: the length of a vector as
the Pythagorean theorem, and the area of a parallelogram as base times height.

CC0, like the other figure helpers.
"""

from __future__ import annotations

__all__: list[str] = ["pythagoras", "base_height"]

import sympy

from gacalc import g2
from gacalc.base import Real
from gacalc.epixscene.bootstrap_live import BLACK, scene_around
from gacalc.epixscene.figures import PlotValues, point_at
from gacalc.epixscene.frame_scene import (
    BLUE,
    GREEN,
    LabelPos,
    PendingFigure,
    Point,
    angle_mark,
    arrow,
    note,
    patch,
    right_angle,
)
from gacalc.nbdisplay import at_values


def pythagoras(a: g2.Vector, length_a: Real, values: PlotValues) -> PendingFigure:
    """``a`` as the hypotenuse of its legs ``a_1`` (green) and ``a_2`` (blue), each
    labelled with its length at the plot values."""
    P_A: Point = point_at(value=a, values=values)
    P_CORNER: Point = Point(x=P_A.x1(), y=0)
    length: str = sympy.latex(sympy.nsimplify(at_values(length_a, values)))
    leg_1: str = sympy.latex(sympy.nsimplify(P_A.x1()))
    leg_2: str = sympy.latex(sympy.nsimplify(P_A.x2()))
    fig: PendingFigure
    with scene_around(points=[P_A], basis=False, unit_circle=True) as fig:
        arrow(head=P_CORNER, color=GREEN)
        arrow(head=P_A, tail=P_CORNER, color=BLUE)
        right_angle(corner=P_CORNER, toward_a=-1 * P_CORNER, toward_b=P_A - P_CORNER)
        arrow(head=P_A, color=BLACK)
        note(
            at=0.5 * P_CORNER,
            text=rf"$a_1 = {leg_1}$",
            color=GREEN,
            offset=Point(x=0, y=-8),
            align=LabelPos.b,
        )
        note(
            at=0.5 * (P_CORNER + P_A),
            text=rf"$a_2 = {leg_2}$",
            color=BLUE,
            offset=Point(x=8, y=0),
            align=LabelPos.r,
        )
        note(
            at=0.5 * P_A,
            text=rf"$|\vec{{\mathbf{{a}}}}| = {length}$",
            offset=Point(x=-6, y=8),
            align=LabelPos.tl,
        )
    return fig


def base_height(
    a: g2.Vector,
    b: g2.Vector,
    foot: g2.Vector,
    length_a: Real,
    length_b: Real,
    length_height: Real,
    area: Real,
    values: PlotValues,
) -> PendingFigure:
    """The parallelogram of ``a`` and ``b`` with the height (blue) standing on ``a``
    at ``foot``, each length and the area labelled at the plot values."""
    P_A: Point = point_at(value=a, values=values)
    P_B: Point = point_at(value=b, values=values)
    P_FOOT: Point = point_at(value=foot, values=values)
    length_a_tex: str = sympy.latex(sympy.nsimplify(at_values(length_a, values)))
    length_b_tex: str = sympy.latex(sympy.nsimplify(at_values(length_b, values)))
    length_height_tex: str = sympy.latex(
        sympy.nsimplify(at_values(length_height, values))
    )
    area_tex: str = sympy.latex(sympy.nsimplify(at_values(area, values)))
    fig: PendingFigure
    with scene_around(
        points=[P_A, P_B, P_A + P_B, Point(x=-1.2, y=0)],
        basis=False,
        unit_circle=True,
        relative_along=P_A,
    ) as fig:
        patch(corners=[Point(x=0, y=0), P_A, P_A + P_B, P_B])
        angle_mark(first=P_A, second=P_B, turn=True)
        arrow(head=P_A, color=BLACK)
        arrow(head=P_B, color=BLACK)
        arrow(head=P_B, tail=P_FOOT, color=BLUE)
        right_angle(corner=P_FOOT, toward_a=P_A - P_FOOT, toward_b=P_B - P_FOOT)
        note(
            # above the tip, clear of the area label inside the parallelogram
            at=P_B,
            text=(
                r"$|\operatorname{rej}_{\vec{\mathbf{a}}}(\vec{\mathbf{b}})| = "
                rf"{length_height_tex}$"
            ),
            color=BLUE,
            offset=Point(x=0, y=10),
            align=LabelPos.t,
        )
        note(
            at=0.5 * P_A,
            text=rf"$|\vec{{\mathbf{{a}}}}| = {length_a_tex}$",
            offset=Point(x=10, y=-10),
            align=LabelPos.br,
        )
        note(
            at=0.5 * P_B,
            text=rf"$|\vec{{\mathbf{{b}}}}| = {length_b_tex}$",
            offset=Point(x=-8, y=0),
            align=LabelPos.l,
        )
        note(
            at=0.65 * P_A + 0.5 * P_B,
            text=rf"$|\vec{{\mathbf{{a}}}} \wedge \vec{{\mathbf{{b}}}}|"
            rf" = {area_tex}$",
        )
    return fig
