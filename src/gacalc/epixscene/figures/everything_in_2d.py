"""The live figures of ``notebooks/everything-in-2d.py`` that no other notebook draws:
adding, splitting along a vector, the rotations, a frame, its orthogonal sets, and a
point's coordinates in it.

CC0, like the other figure helpers.
"""

from __future__ import annotations

__all__: list[str] = [
    "coordinates",
    "frame",
    "keep_either",
    "orthogonal_to_a",
    "rotation_from_a_to_b",
    "rotation_from_e_1",
    "split",
    "tip_to_tail",
]

from gacalc.epixscene.bootstrap_live import (
    BLACK,
    BLUE,
    GREEN,
    ORIGIN2,
    PURPLE,
    LabelPos,
    PendingFigure,
    Point,
    arrow,
    dashed_arrow,
    note,
    right_angle,
    scene_around,
)
from gacalc.epixscene.figures import PlotValues, point_at
from gacalc.epixscene.frame_scene import PURPLE_FILL, RED, patch
from gacalc.g2 import Vector


def tip_to_tail(a: Vector, b: Vector, values: PlotValues) -> PendingFigure:
    """``a``, then ``b`` from its tip, and the sum (purple)."""
    P_A: Point = point_at(value=a, values=values)
    P_B: Point = point_at(value=b, values=values)
    fig: PendingFigure
    with scene_around(
        points=[P_A, P_B, P_A + P_B], relative_along=P_A, relative_across=P_B
    ) as fig:
        arrow(
            head=P_A + P_B,
            color=PURPLE,
            text=r"$\vec{\mathbf{a}} + \vec{\mathbf{b}}$",
        )
        arrow(head=P_A, color=BLACK, text=r"$\vec{\mathbf{a}}$")
        arrow(head=P_B, color=BLACK, text=r"$\vec{\mathbf{b}}$")
        dashed_arrow(tail=P_A, head=P_A + P_B, color=BLACK)
    return fig


def split(
    x: Vector,
    onto: Vector,
    projection: Vector,
    name: str,
    values: PlotValues,
) -> PendingFigure:
    """``x`` as its projection onto ``onto`` (green) plus its rejection (blue).
    ``name`` is ``onto``'s LaTeX name."""
    P_X: Point = point_at(value=x, values=values)
    P_ONTO: Point = point_at(value=onto, values=values)
    P_PROJECTION: Point = point_at(value=projection, values=values)
    fig: PendingFigure
    with scene_around(points=[P_X, P_ONTO, P_PROJECTION], relative_along=P_ONTO) as fig:
        arrow(head=P_X, color=BLACK, text=r"$\vec{\mathbf{x}}$")
        # under the projection, so the longer of the two still shows
        arrow(head=P_ONTO, color=BLACK, width=3.6)
        arrow(head=P_PROJECTION, color=GREEN, width=2.0)
        note(
            at=0.62 * P_PROJECTION,
            text=rf"$\operatorname{{proj}}_{{{name}}}(\vec{{\mathbf{{x}}}})$",
            color=GREEN,
            offset=Point(x=8, y=-6),
            align=LabelPos.br,
        )
        arrow(head=P_X, tail=P_PROJECTION, color=BLUE)
        note(
            at=0.5 * (P_PROJECTION + P_X),
            text=rf"$\operatorname{{rej}}_{{{name}}}(\vec{{\mathbf{{x}}}})$",
            color=BLUE,
            offset=Point(x=6, y=6),
            align=LabelPos.tr,
        )
        right_angle(
            corner=P_PROJECTION,
            toward_a=-1 * P_PROJECTION,
            toward_b=P_X - P_PROJECTION,
        )
    return fig


def rotation_from_e_1(
    a: Vector,
    x: Vector,
    y: Vector,
    values: PlotValues,
) -> PendingFigure:
    """The graph paper turned from ``e_1`` to ``a``, and ``x`` (dashed) carried to
    ``y`` (purple)."""
    P_A: Point = point_at(value=a, values=values)
    P_X: Point = point_at(value=x, values=values)
    P_Y: Point = point_at(value=y, values=values)
    fig: PendingFigure
    with scene_around(
        points=[P_A, P_X, P_Y],
        unit_circle=True,
        relative_along=(1 / P_A.norm()) * P_A,
    ) as fig:
        dashed_arrow(tail=ORIGIN2, head=P_X, color=BLACK, text=r"$\vec{\mathbf{x}}$")
        arrow(head=P_A, color=BLACK, text=r"$\vec{\mathbf{a}}$")
        arrow(
            head=P_Y,
            color=PURPLE,
            text=r"$R_{\vec{\mathbf{e}}_1}^{\vec{\mathbf{a}}}(\vec{\mathbf{x}})$",
        )
    return fig


def rotation_from_a_to_b(
    a: Vector,
    b: Vector,
    x: Vector,
    y: Vector,
    values: PlotValues,
) -> PendingFigure:
    """``a`` and ``b``, and ``x`` (dashed) carried to ``y`` (purple) by the rotation
    from one to the other."""
    P_A: Point = point_at(value=a, values=values)
    P_B: Point = point_at(value=b, values=values)
    P_X: Point = point_at(value=x, values=values)
    P_Y: Point = point_at(value=y, values=values)
    fig: PendingFigure
    with scene_around(
        points=[P_A, P_B, P_X, P_Y], unit_circle=True, relative_along=P_B
    ) as fig:
        dashed_arrow(tail=ORIGIN2, head=P_X, color=BLACK, text=r"$\vec{\mathbf{x}}$")
        arrow(head=P_A, color=GREEN, text=r"$\vec{\mathbf{a}}$")
        arrow(head=P_B, color=BLUE, text=r"$\vec{\mathbf{b}}$")
        arrow(
            head=P_Y,
            color=PURPLE,
            text=r"$R_{\vec{\mathbf{a}}}^{\vec{\mathbf{b}}}(\vec{\mathbf{x}})$",
            offset=Point(x=-6, y=4),
            align=LabelPos.l,
        )
    return fig


def frame(a: Vector, b: Vector, values: PlotValues) -> PendingFigure:
    """The graph paper ruled by ``a`` and ``b``, and one cell of it (purple)."""
    P_A: Point = point_at(value=a, values=values)
    P_B: Point = point_at(value=b, values=values)
    fig: PendingFigure
    with scene_around(
        points=[P_A, P_B, P_A + P_B],
        relative_along=P_A,
        relative_across=P_B,
    ) as fig:
        patch(corners=[ORIGIN2, P_A, P_A + P_B, P_B], color=PURPLE_FILL)
        arrow(head=P_A, color=BLACK, text=r"$\vec{\mathbf{a}}$")
        arrow(head=P_B, color=BLACK, text=r"$\vec{\mathbf{b}}$")
    return fig


def orthogonal_to_a(
    a: Vector,
    b: Vector,
    rejection: Vector,
    scaled: Vector,
    quarter_turn: Vector,
    values: PlotValues,
) -> PendingFigure:
    """Three second axes perpendicular to ``a``, on one line: the rejection of ``b``
    (blue), ``a``'s quarter turn (green), and ``a * (a ^ b)`` (purple)."""
    P_A: Point = point_at(value=a, values=values)
    P_B: Point = point_at(value=b, values=values)
    P_REJECTION: Point = point_at(value=rejection, values=values)
    P_SCALED: Point = point_at(value=scaled, values=values)
    P_QUARTER: Point = point_at(value=quarter_turn, values=values)
    fig: PendingFigure
    with scene_around(
        points=[P_A, P_B, P_REJECTION, P_SCALED, P_QUARTER], relative_along=P_A
    ) as fig:
        # the longest first, so the shorter ones on the same line sit on top
        arrow(
            head=P_SCALED,
            color=PURPLE,
            width=1.2,
            text=(r"$\vec{\mathbf{a}} * (\vec{\mathbf{a}} \wedge \vec{\mathbf{b}})$"),
        )
        arrow(
            head=P_QUARTER,
            color=GREEN,
            width=2.0,
            text=r"$R_{\pi/2}(\vec{\mathbf{a}})$",
            offset=Point(x=-6, y=0),
            align=LabelPos.l,
        )
        arrow(
            head=P_REJECTION,
            color=BLUE,
            width=2.8,
            text=r"$\operatorname{rej}_{\vec{\mathbf{a}}}(\vec{\mathbf{b}})$",
            offset=Point(x=-22, y=0),
            align=LabelPos.l,
        )
        dashed_arrow(tail=P_B - P_REJECTION, head=P_B, color=BLUE)
        arrow(head=P_A, color=BLACK, text=r"$\vec{\mathbf{a}}$")
        arrow(head=P_B, color=BLACK, text=r"$\vec{\mathbf{b}}$")
        right_angle(corner=ORIGIN2, toward_a=P_A, toward_b=P_REJECTION)
    return fig


def keep_either(
    a: Vector,
    b: Vector,
    b_rejection: Vector,
    a_rejection: Vector,
    values: PlotValues,
) -> PendingFigure:
    """The two perpendicular pairs: ``a`` kept (blue) and ``b`` kept (green)."""
    P_A: Point = point_at(value=a, values=values)
    P_B: Point = point_at(value=b, values=values)
    P_B_REJECTION: Point = point_at(value=b_rejection, values=values)
    P_A_REJECTION: Point = point_at(value=a_rejection, values=values)
    fig: PendingFigure
    with scene_around(
        points=[P_A, P_B, P_B_REJECTION, P_A_REJECTION], relative_along=P_A
    ) as fig:
        arrow(head=P_A, color=BLUE, text=r"$\vec{\mathbf{a}}$")
        arrow(
            head=P_B_REJECTION,
            color=BLUE,
            text=r"$\operatorname{rej}_{\vec{\mathbf{a}}}(\vec{\mathbf{b}})$",
            offset=Point(x=-6, y=0),
            align=LabelPos.l,
        )
        arrow(head=P_B, color=GREEN, text=r"$\vec{\mathbf{b}}$")
        arrow(
            head=P_A_REJECTION,
            color=GREEN,
            text=r"$\operatorname{rej}_{\vec{\mathbf{b}}}(\vec{\mathbf{a}})$",
        )
        right_angle(corner=ORIGIN2, toward_a=P_A, toward_b=P_B_REJECTION, size=0.2)
        right_angle(corner=ORIGIN2, toward_a=P_B, toward_b=P_A_REJECTION, size=0.35)
    return fig


def coordinates(
    a: Vector,
    b: Vector,
    x: Vector,
    along_a: Vector,
    values: PlotValues,
) -> PendingFigure:
    """``x`` (red) reached by so many of ``a`` (green), then so many of ``b`` (blue),
    on the graph paper the two rule."""
    P_A: Point = point_at(value=a, values=values)
    P_B: Point = point_at(value=b, values=values)
    P_X: Point = point_at(value=x, values=values)
    P_ALONG_A: Point = point_at(value=along_a, values=values)
    fig: PendingFigure
    with scene_around(
        points=[P_A, P_B, P_X, P_ALONG_A],
        relative_along=P_A,
        relative_across=P_B,
    ) as fig:
        arrow(head=P_A, color=BLACK, text=r"$\vec{\mathbf{a}}$")
        arrow(head=P_B, color=BLACK, text=r"$\vec{\mathbf{b}}$")
        arrow(head=P_X, color=RED, text=r"$\vec{\mathbf{x}}$")
        arrow(head=P_ALONG_A, color=GREEN, width=2.8)
        arrow(tail=P_ALONG_A, head=P_X, color=BLUE, width=2.4)
        note(
            at=0.5 * P_ALONG_A,
            text=r"$s * \vec{\mathbf{a}}$",
            color=GREEN,
            offset=Point(x=0, y=-8),
            align=LabelPos.b,
        )
        note(
            at=0.5 * (P_ALONG_A + P_X),
            text=r"$t * \vec{\mathbf{b}}$",
            color=BLUE,
            offset=Point(x=6, y=-4),
            align=LabelPos.r,
        )
    return fig
