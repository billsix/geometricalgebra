"""The live figures of ``notebooks/everything-in-2d.py`` that no other notebook draws
with its labels: adding, scaling, splitting along a vector, the turns and rotations
and the steps that derive them, grid points turned with their graph paper, areas in
either order, projections adding, two mirrors, a frame, its orthogonal sets, the cell
made a rectangle, the steps of QR, and the steps that read a point's coordinates in
the frame.

CC0, like the other figure helpers.
"""

from __future__ import annotations

__all__: list[str] = [
    "area",
    "difference",
    "multiples_line",
    "one_vector",
    "stretched",
    "turn_back",
    "turn_to_b",
    "turn_to_axis",
    "twice_projection",
    "cell_turned",
    "coordinates",
    "frame",
    "half_area",
    "keep_either",
    "angle_triangle",
    "angle_triangles",
    "quarter_turn_legs",
    "length_and_angle",
    "orthogonal_sets",
    "orthogonal_to_a",
    "parallel_and_perpendicular",
    "peel_heights",
    "peel_setup",
    "peel_slide",
    "points_turned",
    "rotation_from_a_to_b",
    "rotation_from_e_1",
    "scaled",
    "shadows",
    "sheared",
    "sheet_turned",
    "split",
    "temperatures",
    "time_and_distance",
    "time_distance_lines",
    "tip_to_tail",
    "turn_in_frame",
    "turned_frame",
    "turns",
    "half_turns",
    "half_vector",
    "two_mirrors",
    "unit_square_to",
    "unit_triangle",
]

import math
from collections.abc import Callable, Sequence

import epix

from gacalc.base import blade_latex, with_basis_names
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
from gacalc.epixscene.frame_scene import (
    GRAY_FILL,
    PURPLE_FILL,
    RED,
    angle_mark,
    equal_turns,
    line,
    patch,
    turn_mark,
)
from gacalc.epixscene.line_scene import (
    count_across,
    relative_lines_scene,
    relative_number_line,
    slanted_number_line,
)
from gacalc.epixscene.scene2d import NO_LENGTH, RELATIVE_GRID
from gacalc.g2 import Vector, e_1, e_2


def temperatures(celsius: float, fahrenheit: float, kelvin: float) -> PendingFigure:
    """One temperature on three relative number lines, counted straight across: Celsius
    (black, at the bottom), Fahrenheit (green) and Kelvin (blue). A position is ten
    degrees Celsius. ``celsius``, ``fahrenheit`` and ``kelvin`` are the one temperature
    read on each."""
    position: float = celsius / 10
    fig: PendingFigure
    with relative_lines_scene(low=-5, high=11, lines=3) as fig:
        relative_number_line(
            line=0,
            origin=0,
            unit=1 / 10,
            low=-40,
            high=100,
            color=BLACK,
            text="",
            step=20,
        )
        relative_number_line(
            line=1,
            origin=-32 / 18,
            unit=1 / 18,
            low=-40,
            high=200,
            color=GREEN,
            text="",
            step=40,
        )
        relative_number_line(
            line=2,
            origin=-27.315,
            unit=1 / 10,
            low=240,
            high=380,
            color=BLUE,
            text="",
            step=20,
        )
        count_across(
            top_line=2,
            top_at=position,
            bottom_line=0,
            bottom_at=position,
            color=PURPLE,
        )
        line_number: int
        reading: float
        color: epix.Color
        for line_number, reading, color in (
            (0, celsius, BLACK),
            (1, fahrenheit, GREEN),
            (2, kelvin, BLUE),
        ):
            note(
                at=Point(x=position + 0.9, y=line_number * 1.4 + 0.35),
                text=f"${reading:g}$",
                color=color,
            )
    return fig


def time_distance_lines(speed: int, start: int, time: int) -> PendingFigure:
    """The time line (black) and, relative to it, the distance line (purple): the
    distance ``speed * time + start`` sits straight above its time. Each line is named
    by its basis vector's current display symbol."""
    reach: int = speed * time + start
    fig: PendingFigure
    with relative_lines_scene(low=-1, high=time + 1, lines=2) as fig:
        relative_number_line(
            line=0,
            origin=0,
            unit=1,
            low=0,
            high=time + 1,
            color=BLACK,
            text=f"${blade_latex(blade=(1,))}$",
        )
        relative_number_line(
            line=1,
            origin=-start / speed,
            unit=1 / speed,
            low=0,
            high=reach + speed,
            color=PURPLE,
            text=f"${blade_latex(blade=(2,))}$",
        )
        count_across(
            top_line=1,
            top_at=time,
            bottom_line=0,
            bottom_at=time,
            color=RED,
        )
    return fig


def time_and_distance(speed: int, start: int, time: int) -> PendingFigure:
    """``speed * time + start`` in the plane: the time along the first basis vector,
    the distance along the second, each arrow labelled with its current name."""
    reach: int = speed * time + start
    fig: PendingFigure
    with scene_around(points=[Point(x=time, y=0), Point(x=0, y=reach)]) as fig:
        line(
            tail=Point(x=0, y=start),
            head=Point(x=time, y=reach),
            color=PURPLE,
            width=1.4,
        )
        dashed_arrow(tail=Point(x=time, y=0), head=Point(x=time, y=reach), color=RED)
    return fig


def one_vector(vector: Vector, name: str, values: PlotValues) -> PendingFigure:
    """One vector from the origin, labelled ``name``."""
    P_V: Point = point_at(value=vector, values=values)
    fig: PendingFigure
    with scene_around(points=[P_V, Point(x=-1, y=-1)]) as fig:
        arrow(head=P_V, color=BLACK, text=name)
    return fig


def difference(a: Vector, b: Vector, values: PlotValues) -> PendingFigure:
    """``a - b`` (purple) from the origin, the same arrow from ``b``'s tip to ``a``'s
    (dashed), and ``-1 * b`` (blue) from ``a``'s tip to the difference's."""
    P_A: Point = point_at(value=a, values=values)
    P_B: Point = point_at(value=b, values=values)
    P_DIFFERENCE: Point = point_at(value=a - b, values=values)
    fig: PendingFigure
    with scene_around(points=[P_A, P_B, P_DIFFERENCE]) as fig:
        arrow(head=P_A, color=BLACK, text=r"$\vec{\mathbf{a}}$")
        arrow(head=P_B, color=BLACK, text=r"$\vec{\mathbf{b}}$", align=LabelPos.l)
        arrow(
            head=P_DIFFERENCE,
            color=PURPLE,
            text=r"$\vec{\mathbf{a}} - \vec{\mathbf{b}}$",
        )
        dashed_arrow(tail=P_B, head=P_A, color=PURPLE)
        note(
            at=0.5 * (P_A + P_B),
            text=r"$\vec{\mathbf{a}} - \vec{\mathbf{b}}$",
            color=PURPLE,
            offset=Point(x=8, y=8),
            align=LabelPos.tr,
        )
        arrow(tail=P_A, head=P_DIFFERENCE, color=BLUE)
        note(
            at=0.5 * (P_A + P_DIFFERENCE),
            text=r"$-1 * \vec{\mathbf{b}}$",
            color=BLUE,
            offset=Point(x=8, y=-4),
            align=LabelPos.br,
        )
    return fig


def multiples_line(a: Vector, values: PlotValues) -> PendingFigure:
    """The relative number line along ``a``: a tick at each of ``-3 * a`` to
    ``3 * a``, and the arrow ``1 * a``."""
    P_A: Point = point_at(value=a, values=values)
    fig: PendingFigure
    with scene_around(points=[-3 * P_A, 3 * P_A]) as fig:
        slanted_number_line(
            unit=P_A,
            low=-3,
            high=3,
            color=PURPLE,
            labels=(-3, -2, -1, 0, 1, 2, 3),
        )
        arrow(head=P_A, color=BLACK, width=2.0)
        note(
            at=0.5 * P_A,
            text=r"$1 * \vec{\mathbf{a}}$",
            offset=Point(x=8, y=-8),
            align=LabelPos.br,
        )
    return fig


def stretched(
    a: Vector, b: Vector, point: Vector, image: Vector, values: PlotValues
) -> PendingFigure:
    """The graph paper of ``a`` and ``b``, with ``point`` (blue) and its image
    ``image`` (purple): each is counted along ``a`` and then along ``b``.

    Raises ``ValueError`` when ``a`` and ``b`` are parallel at the plot values, since
    they then rule no graph paper to count on."""
    P_A: Point = point_at(value=a, values=values)
    P_B: Point = point_at(value=b, values=values)
    P_POINT: Point = point_at(value=point, values=values)
    P_IMAGE: Point = point_at(value=image, values=values)
    # the area of the cell of the graph paper, signed
    cell: float = P_A.x1() * P_B.x2() - P_A.x2() * P_B.x1()
    if abs(cell) < NO_LENGTH:
        raise ValueError(
            "the graph paper needs two vectors that are not parallel; change the "
            "plot values"
        )

    def along_a(p: Point) -> Point:
        """The part of ``p`` counted along ``a`` on the graph paper of ``a`` and
        ``b``."""
        return ((p.x1() * P_B.x2() - p.x2() * P_B.x1()) / cell) * P_A

    fig: PendingFigure
    with scene_around(
        points=[P_A, P_B, P_POINT, P_IMAGE, along_a(p=P_IMAGE)],
        relative_along=P_A,
        relative_across=P_B,
    ) as fig:
        arrow(tail=along_a(p=P_POINT), head=P_POINT, color=BLUE)
        arrow(tail=along_a(p=P_IMAGE), head=P_IMAGE, color=PURPLE)
        dashed_arrow(tail=ORIGIN2, head=along_a(p=P_IMAGE), color=PURPLE)
        arrow(head=P_IMAGE, color=PURPLE, text=r"$f(\vec{\mathbf{p}})$")
        arrow(head=P_POINT, color=BLUE, text=r"$\vec{\mathbf{p}}$")
        arrow(head=P_A, color=BLACK, text=r"$\vec{\mathbf{a}}$", align=LabelPos.b)
        arrow(head=P_B, color=BLACK, text=r"$\vec{\mathbf{b}}$", align=LabelPos.l)
    return fig


def turn_to_axis(
    a: Vector,
    b: Vector,
    x: Vector,
    a_turned: Vector,
    b_turned: Vector,
    x_turned: Vector,
    values: PlotValues,
) -> PendingFigure:
    """Turn 1: ``a``, ``b`` and ``x`` (dashed) turned together, until ``a`` lies on the
    ``e_1`` axis."""
    P_A: Point = point_at(value=a, values=values)
    P_B: Point = point_at(value=b, values=values)
    P_X: Point = point_at(value=x, values=values)
    P_A_TURNED: Point = point_at(value=a_turned, values=values)
    P_B_TURNED: Point = point_at(value=b_turned, values=values)
    P_X_TURNED: Point = point_at(value=x_turned, values=values)
    fig: PendingFigure
    with scene_around(
        points=[P_A, P_B, P_X, P_A_TURNED, P_B_TURNED, P_X_TURNED]
    ) as fig:
        equal_turns(pairs=[(P_A, P_A_TURNED), (P_B, P_B_TURNED), (P_X, P_X_TURNED)])
        dashed_arrow(tail=ORIGIN2, head=P_A, color=BLACK, text=r"$\vec{\mathbf{a}}$")
        dashed_arrow(tail=ORIGIN2, head=P_B, color=BLUE, text=r"$\vec{\mathbf{b}}$")
        dashed_arrow(tail=ORIGIN2, head=P_X, color=GREEN, text=r"$\vec{\mathbf{x}}$")
        arrow(
            head=P_A_TURNED,
            color=BLACK,
            text=r"$\vec{\mathbf{a}}'$",
            align=LabelPos.b,
        )
        arrow(head=P_B_TURNED, color=BLUE, text=r"$\vec{\mathbf{b}}'$")
        arrow(head=P_X_TURNED, color=GREEN, text=r"$\vec{\mathbf{x}}'$")
    return fig


def turn_to_b(
    a_turned: Vector,
    b_turned: Vector,
    x_turned: Vector,
    a_second: Vector,
    x_second: Vector,
    values: PlotValues,
) -> PendingFigure:
    """Turn 2: the angle from ``e_1`` to ``b'``, carrying ``a'`` and ``x'`` (dashed) to
    ``a''``, along ``b'``, and ``x''``."""
    P_A_TURNED: Point = point_at(value=a_turned, values=values)
    P_B_TURNED: Point = point_at(value=b_turned, values=values)
    P_X_TURNED: Point = point_at(value=x_turned, values=values)
    P_A_SECOND: Point = point_at(value=a_second, values=values)
    P_X_SECOND: Point = point_at(value=x_second, values=values)
    fig: PendingFigure
    with scene_around(
        points=[P_A_TURNED, P_B_TURNED, P_X_TURNED, P_A_SECOND, P_X_SECOND]
    ) as fig:
        equal_turns(pairs=[(P_A_TURNED, P_A_SECOND), (P_X_TURNED, P_X_SECOND)])
        dashed_arrow(tail=ORIGIN2, head=P_B_TURNED, color=BLUE)
        note(
            at=P_B_TURNED,
            text=r"$\vec{\mathbf{b}}'$",
            color=BLUE,
            offset=Point(x=6, y=-8),
            align=LabelPos.br,
        )
        dashed_arrow(
            tail=ORIGIN2,
            head=P_A_TURNED,
            color=BLACK,
            text=r"$\vec{\mathbf{a}}'$",
        )
        dashed_arrow(
            tail=ORIGIN2, head=P_X_TURNED, color=GREEN, text=r"$\vec{\mathbf{x}}'$"
        )
        arrow(head=P_A_SECOND, color=BLACK)
        note(
            at=P_A_SECOND,
            text=r"$\vec{\mathbf{a}}''$",
            offset=Point(x=-4, y=10),
            align=LabelPos.tl,
        )
        arrow(head=P_X_SECOND, color=GREEN, text=r"$\vec{\mathbf{x}}''$")
    return fig


def turn_back(
    a_second: Vector,
    b_turned: Vector,
    x_second: Vector,
    a_end: Vector,
    b: Vector,
    x_end: Vector,
    values: PlotValues,
) -> PendingFigure:
    """Turn 3: the first turn undone, carrying ``a''``, ``b'`` and ``x''`` (dashed)
    together: ``b'`` returns to ``b``, ``a''`` lands along it and ``x''`` at the
    result."""
    P_A_SECOND: Point = point_at(value=a_second, values=values)
    P_B_TURNED: Point = point_at(value=b_turned, values=values)
    P_X_SECOND: Point = point_at(value=x_second, values=values)
    P_A_END: Point = point_at(value=a_end, values=values)
    P_B: Point = point_at(value=b, values=values)
    P_X_END: Point = point_at(value=x_end, values=values)
    fig: PendingFigure
    with scene_around(
        points=[P_A_SECOND, P_B_TURNED, P_X_SECOND, P_A_END, P_B, P_X_END]
    ) as fig:
        equal_turns(
            pairs=[(P_B_TURNED, P_B), (P_A_SECOND, P_A_END), (P_X_SECOND, P_X_END)]
        )
        dashed_arrow(
            tail=ORIGIN2, head=P_B_TURNED, color=BLUE, text=r"$\vec{\mathbf{b}}'$"
        )
        dashed_arrow(
            tail=ORIGIN2, head=P_X_SECOND, color=GREEN, text=r"$\vec{\mathbf{x}}''$"
        )
        dashed_arrow(tail=ORIGIN2, head=P_A_SECOND, color=BLACK)
        arrow(head=P_B, color=BLUE, text=r"$\vec{\mathbf{b}}$")
        arrow(head=P_A_END, color=BLACK)
        arrow(
            head=P_X_END,
            color=PURPLE,
            text=r"$R_{\vec{\mathbf{a}}}^{\vec{\mathbf{b}}}(\vec{\mathbf{x}})$",
            align=LabelPos.l,
            offset=Point(x=-6, y=0),
        )
    return fig


def twice_projection(
    x: Vector, a: Vector, projection: Vector, reflection: Vector, values: PlotValues
) -> PendingFigure:
    """The reflection as ``2 * proj_a(x) - x``: twice the projection (green), and then
    ``-1 * x`` (blue) from its tip."""
    P_X: Point = point_at(value=x, values=values)
    P_A: Point = point_at(value=a, values=values)
    P_PROJECTION: Point = point_at(value=projection, values=values)
    P_REFLECTION: Point = point_at(value=reflection, values=values)
    P_TWICE: Point = 2 * P_PROJECTION
    fig: PendingFigure
    with scene_around(
        points=[P_X, P_A, -1 * P_A, P_TWICE, P_REFLECTION], relative_along=P_A
    ) as fig:
        dashed_arrow(tail=-1 * P_A, head=P_A, color=BLACK)
        arrow(head=P_TWICE, color=GREEN, width=2.4)
        note(
            at=P_TWICE,
            text=r"$2 * \operatorname{proj}_{\vec{\mathbf{a}}}(\vec{\mathbf{x}})$",
            color=GREEN,
            offset=Point(x=10, y=0),
            align=LabelPos.r,
        )
        arrow(head=P_X, color=BLACK, text=r"$\vec{\mathbf{x}}$")
        arrow(tail=P_TWICE, head=P_REFLECTION, color=BLUE)
        note(
            at=0.5 * (P_TWICE + P_REFLECTION),
            text=r"$-1 * \vec{\mathbf{x}}$",
            color=BLUE,
            offset=Point(x=8, y=-4),
            align=LabelPos.br,
        )
        arrow(head=P_REFLECTION, color=PURPLE, text=r"reflection")
    return fig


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
        equal_turns(pairs=[(Point(x=1, y=0), P_A), (P_X, P_Y)], text=r"$\theta$")
        dashed_arrow(tail=ORIGIN2, head=P_X, color=BLACK, text=r"$\vec{\mathbf{x}}$")
        arrow(head=P_A, color=BLACK, text=r"$\vec{\mathbf{a}}$")
        arrow(
            head=P_Y,
            color=PURPLE,
            text=with_basis_names(
                latex=r"$R_{\vec{\mathbf{e}}_1}^{\vec{\mathbf{a}}}(\vec{\mathbf{x}})$"
            ),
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
        equal_turns(pairs=[(P_A, P_B), (P_X, P_Y)], text=r"$\theta$")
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


def scaled(
    a: Vector,
    doubled: Vector,
    halved: Vector,
    negated: Vector,
    values: PlotValues,
) -> PendingFigure:
    """``a`` and three multiples of it, all on one line: twice (purple), half (green)
    and minus one times (blue)."""
    P_A: Point = point_at(value=a, values=values)
    P_DOUBLED: Point = point_at(value=doubled, values=values)
    P_HALVED: Point = point_at(value=halved, values=values)
    P_NEGATED: Point = point_at(value=negated, values=values)
    fig: PendingFigure
    with scene_around(points=[P_A, P_DOUBLED, P_HALVED, P_NEGATED]) as fig:
        # the longest first, so the shorter ones on the same line sit on top
        arrow(
            head=P_DOUBLED,
            color=PURPLE,
            width=1.2,
            text=r"$2 * \vec{\mathbf{a}}$",
        )
        arrow(head=P_A, color=BLACK, width=2.0)
        note(
            at=P_A,
            text=r"$\vec{\mathbf{a}}$",
            offset=Point(x=0, y=-8),
            align=LabelPos.b,
        )
        arrow(head=P_HALVED, color=GREEN, width=2.8)
        note(
            at=P_HALVED,
            text=r"$\frac{1}{2} * \vec{\mathbf{a}}$",
            color=GREEN,
            offset=Point(x=-2, y=8),
            align=LabelPos.t,
        )
        arrow(
            head=P_NEGATED,
            color=BLUE,
            text=r"$-1 * \vec{\mathbf{a}}$",
            offset=Point(x=-6, y=0),
            align=LabelPos.l,
        )
    return fig


def turns(
    x: Vector,
    quarter_turn: Vector,
    half_turn: Vector,
    values: PlotValues,
) -> PendingFigure:
    """``x``, its quarter turn (blue) at a right angle to it, and its half turn
    (purple)."""
    P_X: Point = point_at(value=x, values=values)
    P_QUARTER: Point = point_at(value=quarter_turn, values=values)
    P_HALF: Point = point_at(value=half_turn, values=values)
    fig: PendingFigure
    with scene_around(points=[P_X, P_QUARTER, P_HALF], unit_circle=True) as fig:
        arrow(head=P_X, color=BLACK, text=r"$\vec{\mathbf{x}}$")
        arrow(
            head=P_QUARTER,
            color=BLUE,
            text=r"$R_{\pi/2}(\vec{\mathbf{x}})$",
            offset=Point(x=-6, y=4),
            align=LabelPos.l,
        )
        arrow(
            head=P_HALF,
            color=PURPLE,
            text=r"$R_{\pi/2}(R_{\pi/2}(\vec{\mathbf{x}}))$",
            offset=Point(x=-6, y=-4),
            align=LabelPos.l,
        )
        right_angle(corner=ORIGIN2, toward_a=P_X, toward_b=P_QUARTER)
        right_angle(corner=ORIGIN2, toward_a=P_QUARTER, toward_b=P_HALF)
    return fig


def area(
    first: Vector,
    second: Vector,
    first_name: str,
    second_name: str,
    values: PlotValues,
) -> PendingFigure:
    """The parallelogram of ``first`` (green) and ``second`` (blue), with the turn from
    the first to the second marked. The two names are the vectors' LaTeX names."""
    P_FIRST: Point = point_at(value=first, values=values)
    P_SECOND: Point = point_at(value=second, values=values)
    fig: PendingFigure
    with scene_around(
        points=[P_FIRST, P_SECOND, P_FIRST + P_SECOND], basis=False
    ) as fig:
        patch(corners=[ORIGIN2, P_FIRST, P_FIRST + P_SECOND, P_SECOND])
        angle_mark(first=P_FIRST, second=P_SECOND, turn=True)
        arrow(head=P_FIRST, color=GREEN, text=rf"${first_name}$")
        arrow(head=P_SECOND, color=BLUE, text=rf"${second_name}$")
        note(
            at=0.5 * (P_FIRST + P_SECOND),
            text=rf"${first_name} \wedge {second_name}$",
        )
    return fig


def shadows(
    a: Vector,
    b: Vector,
    x: Vector,
    b_projection: Vector,
    sum_projection: Vector,
    values: PlotValues,
) -> PendingFigure:
    """``b``, then ``x`` from its tip, and their sum (purple), each dropped onto
    ``a``'s line: the projection of ``b`` (green) and then that of ``x`` (blue) reach
    the projection of the sum."""
    P_A: Point = point_at(value=a, values=values)
    P_B: Point = point_at(value=b, values=values)
    P_SUM: Point = point_at(value=b + x, values=values)
    P_B_PROJECTION: Point = point_at(value=b_projection, values=values)
    P_SUM_PROJECTION: Point = point_at(value=sum_projection, values=values)
    fig: PendingFigure
    with scene_around(
        points=[P_A, P_B, P_SUM, P_B_PROJECTION, P_SUM_PROJECTION],
        relative_along=P_A,
    ) as fig:
        arrow(tail=P_B_PROJECTION, head=P_SUM_PROJECTION, color=BLUE, width=3.6)
        arrow(head=P_B_PROJECTION, color=GREEN, width=3.6)
        arrow(head=P_A, color=BLACK, width=1.2)
        note(
            at=P_A,
            text=r"$\vec{\mathbf{a}}$",
            offset=Point(x=4, y=-10),
            align=LabelPos.b,
        )
        arrow(
            head=P_B,
            color=GREEN,
            text=r"$\vec{\mathbf{b}}$",
            offset=Point(x=-6, y=4),
            align=LabelPos.l,
        )
        arrow(tail=P_B, head=P_SUM, color=BLUE)
        note(
            at=0.5 * (P_B + P_SUM),
            text=r"$\vec{\mathbf{x}}$",
            color=BLUE,
            offset=Point(x=-6, y=6),
            align=LabelPos.tl,
        )
        arrow(
            head=P_SUM,
            color=PURPLE,
            text=r"$\vec{\mathbf{b}} + \vec{\mathbf{x}}$",
        )
        dashed_arrow(tail=P_B, head=P_B_PROJECTION, color=GREEN)
        dashed_arrow(tail=P_SUM, head=P_SUM_PROJECTION, color=PURPLE)
        right_angle(
            corner=P_B_PROJECTION,
            toward_a=-1 * P_B_PROJECTION,
            toward_b=P_B - P_B_PROJECTION,
        )
        right_angle(
            corner=P_SUM_PROJECTION,
            toward_a=-1 * P_SUM_PROJECTION,
            toward_b=P_SUM - P_SUM_PROJECTION,
        )
    return fig


def two_mirrors(
    a: Vector,
    b: Vector,
    x: Vector,
    once: Vector,
    twice: Vector,
    values: PlotValues,
) -> PendingFigure:
    """``x`` reflected across ``a``'s line (green), and that reflected across ``b``'s
    line (blue), which lands on ``x`` turned by twice the angle from ``a`` to ``b``
    (purple)."""
    P_A: Point = point_at(value=a, values=values)
    P_B: Point = point_at(value=b, values=values)
    P_X: Point = point_at(value=x, values=values)
    P_ONCE: Point = point_at(value=once, values=values)
    P_TWICE: Point = point_at(value=twice, values=values)
    reach: float = P_X.norm()
    fig: PendingFigure
    with scene_around(points=[P_A, P_B, P_X, P_ONCE, P_TWICE]) as fig:
        line(
            tail=(-0.5 / P_A.norm()) * P_A,
            head=(reach / P_A.norm()) * P_A,
            color=GREEN,
        )
        line(
            tail=(-0.5 / P_B.norm()) * P_B,
            head=(reach / P_B.norm()) * P_B,
            color=BLUE,
        )
        # twice the signed angle from a to b, from x: it can pass a half turn
        turn_mark(
            start=P_X,
            angle=2
            * math.atan2(
                P_A.x1() * P_B.x2() - P_A.x2() * P_B.x1(),
                P_A.x1() * P_B.x1() + P_A.x2() * P_B.x2(),
            ),
            text=r"$2 * \theta$",
            radius=1.3,
            label_at=0.85,
        )
        angle_mark(first=P_A, second=P_B, text=r"$\theta$", turn=True)
        arrow(head=P_A, color=GREEN, text=r"$\vec{\mathbf{a}}$", align=LabelPos.b)
        arrow(head=P_B, color=BLUE, text=r"$\vec{\mathbf{b}}$")
        arrow(head=P_X, color=BLACK, text=r"$\vec{\mathbf{x}}$")
        dashed_arrow(tail=P_X, head=P_ONCE, color=GREEN)
        arrow(head=P_ONCE, color=GREEN, width=1.2)
        dashed_arrow(tail=P_ONCE, head=P_TWICE, color=BLUE)
        arrow(
            head=P_TWICE,
            color=PURPLE,
            text=r"$R_{2 * \theta}(\vec{\mathbf{x}})$",
            offset=Point(x=-6, y=4),
            align=LabelPos.l,
        )
    return fig


def half_vector(
    a: Vector,
    b: Vector,
    a_scaled: Vector,
    b_scaled: Vector,
    h: Vector,
    values: PlotValues,
) -> PendingFigure:
    """``a`` and ``b``, each scaled by the other's length (green, blue), and their sum
    ``h`` (purple): the diagonal of a rhombus, half the angle from each."""
    P_A: Point = point_at(value=a, values=values)
    P_B: Point = point_at(value=b, values=values)
    P_A_SCALED: Point = point_at(value=a_scaled, values=values)
    P_B_SCALED: Point = point_at(value=b_scaled, values=values)
    P_H: Point = point_at(value=h, values=values)
    fig: PendingFigure
    with scene_around(points=[P_A_SCALED, P_B_SCALED, P_H]) as fig:
        equal_turns(
            pairs=[(P_A_SCALED, P_H), (P_H, P_B_SCALED)],
            text=r"$\theta / 2$",
            radius=0.45 * P_H.norm(),
            step=0,
        )
        # the rhombus's two far sides
        line(tail=P_A_SCALED, head=P_H, color=BLUE)
        line(tail=P_B_SCALED, head=P_H, color=GREEN)
        arrow(
            head=P_A_SCALED,
            color=GREEN,
            text=r"$|\vec{\mathbf{b}}| * \vec{\mathbf{a}}$",
            offset=Point(x=8, y=-10),
        )
        arrow(
            head=P_B_SCALED,
            color=BLUE,
            text=r"$|\vec{\mathbf{a}}| * \vec{\mathbf{b}}$",
            align=LabelPos.l,
            offset=Point(x=-6, y=0),
        )
        arrow(head=P_A, color=BLACK, text=r"$\vec{\mathbf{a}}$", align=LabelPos.b)
        arrow(
            head=P_B,
            color=BLACK,
            text=r"$\vec{\mathbf{b}}$",
            align=LabelPos.l,
            offset=Point(x=-6, y=0),
        )
        arrow(head=P_H, color=PURPLE, text=r"$\vec{\mathbf{h}}$")
    return fig


def half_turns(
    a: Vector,
    b: Vector,
    h: Vector,
    x: Vector,
    half: Vector,
    whole: Vector,
    values: PlotValues,
) -> PendingFigure:
    """``x`` turned by half the angle from ``a`` to ``b`` (blue), and by that again
    (purple), beside ``a``, the bisector's direction (dashed) and ``b``."""
    P_A: Point = point_at(value=a, values=values)
    P_B: Point = point_at(value=b, values=values)
    P_H: Point = point_at(value=h, values=values)
    P_H_HAT: Point = (1 / P_H.norm()) * P_H
    P_X: Point = point_at(value=x, values=values)
    P_HALF: Point = point_at(value=half, values=values)
    P_WHOLE: Point = point_at(value=whole, values=values)
    fig: PendingFigure
    with scene_around(points=[P_A, P_B, P_X, P_HALF, P_WHOLE], unit_circle=True) as fig:
        equal_turns(pairs=[(P_A, P_H_HAT), (P_H_HAT, P_B)], radius=0.5, step=0)
        equal_turns(
            pairs=[(P_X, P_HALF), (P_HALF, P_WHOLE)],
            text=r"$\theta / 2$",
            radius=1.0,
            step=0.6,
        )
        arrow(head=P_A, color=BLACK, text=r"$\vec{\mathbf{a}}$", align=LabelPos.b)
        arrow(head=P_B, color=BLACK, text=r"$\vec{\mathbf{b}}$")
        dashed_arrow(
            tail=Point(x=0, y=0),
            head=P_H_HAT,
            color=PURPLE,
            text=r"$\hat{\mathbf{h}}$",
        )
        arrow(head=P_X, color=BLACK, text=r"$\vec{\mathbf{x}}$")
        arrow(head=P_HALF, color=BLUE, text=r"half turn")
        arrow(
            head=P_WHOLE,
            color=PURPLE,
            text=r"$R_{\vec{\mathbf{a}}}^{\vec{\mathbf{b}}}(\vec{\mathbf{x}})$",
            align=LabelPos.r,
            offset=Point(x=6, y=0),
        )
    return fig


def parallel_and_perpendicular(
    a: Vector,
    along: Vector,
    across: Vector,
    b: Vector,
    projection: Vector,
    values: PlotValues,
) -> PendingFigure:
    """``a``; a vector parallel to it (green), all projection; one perpendicular to it
    (blue), all rejection; and a general ``b`` with both parts (dashed)."""
    P_A: Point = point_at(value=a, values=values)
    P_ALONG: Point = point_at(value=along, values=values)
    P_ACROSS: Point = point_at(value=across, values=values)
    P_B: Point = point_at(value=b, values=values)
    P_FOOT: Point = point_at(value=projection, values=values)
    fig: PendingFigure
    with scene_around(points=[P_ALONG, P_ACROSS, P_B]) as fig:
        right_angle(corner=Point(x=0, y=0), toward_a=P_A, toward_b=P_ACROSS)
        right_angle(corner=P_FOOT, toward_a=(-1) * P_FOOT, toward_b=P_B - P_FOOT)
        arrow(head=P_ALONG, color=GREEN, text=r"parallel")
        arrow(head=P_A, color=BLACK, text=r"$\vec{\mathbf{a}}$", align=LabelPos.b)
        arrow(
            head=P_ACROSS,
            color=BLUE,
            text=r"perpendicular",
            align=LabelPos.l,
            offset=Point(x=-6, y=0),
        )
        dashed_arrow(tail=Point(x=0, y=0), head=P_FOOT, color=GREEN)
        dashed_arrow(tail=P_FOOT, head=P_B, color=BLUE)
        arrow(head=P_B, color=PURPLE, text=r"$\vec{\mathbf{b}}$")
    return fig


def sheared(
    a: Vector,
    b: Vector,
    rejection: Vector,
    values: PlotValues,
) -> PendingFigure:
    """The cell of ``a`` and ``b`` (purple) and the rectangle of ``a`` and ``b``'s
    rejection (blue outline): the same base and the same height."""
    P_A: Point = point_at(value=a, values=values)
    P_B: Point = point_at(value=b, values=values)
    P_REJECTION: Point = point_at(value=rejection, values=values)
    fig: PendingFigure
    with scene_around(
        points=[P_A, P_B, P_A + P_B, P_REJECTION, P_A + P_REJECTION],
        relative_along=P_A,
    ) as fig:
        patch(corners=[ORIGIN2, P_A, P_A + P_B, P_B], color=PURPLE_FILL)
        # the top edge's line, along which the cell slides
        line(tail=P_REJECTION - 0.25 * P_A, head=P_B + 1.25 * P_A)
        line(tail=P_REJECTION, head=P_A + P_REJECTION, color=BLUE, width=1.6)
        line(tail=P_A, head=P_A + P_REJECTION, color=BLUE, width=1.6)
        arrow(head=P_A, color=BLACK, text=r"$\vec{\mathbf{a}}$", align=LabelPos.b)
        arrow(head=P_B, color=BLACK, text=r"$\vec{\mathbf{b}}$")
        arrow(
            head=P_REJECTION,
            color=BLUE,
            text=r"$\operatorname{rej}_{\vec{\mathbf{a}}}(\vec{\mathbf{b}})$",
            offset=Point(x=-6, y=0),
            align=LabelPos.l,
        )
        right_angle(corner=ORIGIN2, toward_a=P_A, toward_b=P_REJECTION)
    return fig


def turned_frame(
    a: Vector,
    b: Vector,
    a_turned: Vector,
    b_turned: Vector,
    values: PlotValues,
) -> PendingFigure:
    """The frame ``a``, ``b`` (dashed) and the same frame turned until ``a`` lies on
    the ``e_1`` axis (blue): the two columns of the triangle ``R``."""
    P_A: Point = point_at(value=a, values=values)
    P_B: Point = point_at(value=b, values=values)
    P_A_TURNED: Point = point_at(value=a_turned, values=values)
    P_B_TURNED: Point = point_at(value=b_turned, values=values)
    P_FOOT: Point = Point(x=P_B_TURNED.x1(), y=0)
    fig: PendingFigure
    with scene_around(points=[P_A, P_B, P_A_TURNED, P_B_TURNED]) as fig:
        equal_turns(pairs=[(P_A, P_A_TURNED), (P_B, P_B_TURNED)])
        dashed_arrow(tail=ORIGIN2, head=P_A, color=BLACK, text=r"$\vec{\mathbf{a}}$")
        dashed_arrow(tail=ORIGIN2, head=P_B, color=BLACK, text=r"$\vec{\mathbf{b}}$")
        arrow(
            head=P_A_TURNED,
            color=BLUE,
            text=with_basis_names(latex=r"$R(\vec{\mathbf{e}}_1) = \vec{\mathbf{a}}'$"),
            offset=Point(x=0, y=-8),
            align=LabelPos.b,
        )
        arrow(
            head=P_B_TURNED,
            color=BLUE,
            text=with_basis_names(latex=r"$R(\vec{\mathbf{e}}_2) = \vec{\mathbf{b}}'$"),
        )
        dashed_arrow(tail=P_B_TURNED, head=P_FOOT, color=BLUE)
        right_angle(
            corner=P_FOOT,
            toward_a=Point(x=-1 if P_FOOT.x1() > 0 else 1, y=0),
            toward_b=P_B_TURNED - P_FOOT,
        )
    return fig


def length_and_angle(x: Vector, u_hat: Vector, values: PlotValues) -> PendingFigure:
    """``x`` by its length and its angle ``beta`` from the ``e_1`` axis, and its
    direction ``u_hat`` (green) on the unit circle."""
    P_X: Point = point_at(value=x, values=values)
    P_U: Point = point_at(value=u_hat, values=values)
    fig: PendingFigure
    with scene_around(points=[P_X], unit_circle=True) as fig:
        angle_mark(first=Point(x=1, y=0), second=P_X, text=r"$\beta$", turn=True)
        arrow(head=P_X, color=BLACK, text=r"$\vec{\mathbf{x}}$")
        arrow(
            head=P_U,
            color=GREEN,
            width=2.8,
            text=r"$\hat{\mathbf{u}}$",
            offset=Point(x=8, y=-4),
        )
        note(
            at=0.55 * P_X,
            text=r"$|\vec{\mathbf{x}}|$",
            offset=Point(x=-8, y=-6),
            align=LabelPos.bl,
        )
    return fig


def _triangle_on(
    base_tip: Point,
    tip: Point,
    base_text: str,
    height_text: str,
    base_offset: Point,
    height_offset: Point,
) -> None:
    """The right triangle from the origin along its base to ``base_tip`` (green), then
    up its other leg to ``tip`` (blue), each leg labelled, with the right-angle square
    at ``base_tip``. Scene already open."""
    arrow(head=base_tip, color=GREEN, width=3.2)
    note(at=0.6 * base_tip, text=base_text, color=GREEN, offset=base_offset)
    arrow(tail=base_tip, head=tip, color=BLUE, width=3.2)
    note(at=0.5 * (base_tip + tip), text=height_text, color=BLUE, offset=height_offset)
    if base_tip.norm() > 0 and (tip - base_tip).norm() > 0:
        right_angle(
            corner=base_tip,
            toward_a=-1 * base_tip,
            toward_b=tip - base_tip,
            size=0.08 * max(1.0, tip.norm()),
        )


def _quarter_further(tip: Point) -> Point:
    """The point at ``tip``'s distance from the origin and at its angle plus a quarter
    turn, found from the angle itself."""
    angle: float = math.atan2(tip.x2(), tip.x1()) + math.pi / 2
    return tip.norm() * Point(x=math.cos(angle), y=math.sin(angle))


def _side(positive: bool) -> int:
    """``1`` when ``positive`` and ``-1`` otherwise: which side a label goes on."""
    return 1 if positive else -1


def _triangle_at_angle(tip: Point, base_text: str, height_text: str) -> None:
    """The triangle of the point ``tip``, standing on the ``e_1`` axis: base
    ``base_text`` along the axis, height ``height_text`` up to ``tip``."""
    _triangle_on(
        base_tip=Point(x=tip.x1(), y=0),
        tip=tip,
        base_text=base_text,
        height_text=height_text,
        # under the axis, unless the triangle a quarter turn on is there
        base_offset=Point(x=0, y=-12 * _side(positive=tip.x1() >= 0)),
        height_offset=Point(x=22 * _side(positive=tip.x1() >= 0), y=0),
    )


def _triangle_a_quarter_on(tip: Point, base_text: str, height_text: str) -> None:
    """The same triangle a quarter turn on, standing on the ``e_2`` axis: its base
    along that axis and its other leg across to ``tip``."""
    _triangle_on(
        base_tip=Point(x=0, y=tip.x2()),
        tip=tip,
        base_text=base_text,
        height_text=height_text,
        # beside the axis, on the side the first triangle is not on
        base_offset=Point(
            x=22
            * _side(
                positive=(
                    tip.x2() < 0 if (tip.x2() >= 0) != (tip.x1() >= 0) else tip.x1() < 0
                )
            ),
            y=0,
        ),
        height_offset=Point(x=0, y=12 * _side(positive=tip.x2() >= 0)),
    )


def angle_triangle(u_hat: Vector, values: PlotValues) -> PendingFigure:
    """The direction ``u_hat`` on the unit circle at its angle ``beta``, with the
    triangle that defines the cosine (green, along ``e_1``) and the sine (blue)."""
    P_U: Point = point_at(value=u_hat, values=values)
    fig: PendingFigure
    with scene_around(
        points=[P_U, -1 * P_U, _quarter_further(tip=P_U)], unit_circle=True
    ) as fig:
        angle_mark(
            first=Point(x=1, y=0), second=P_U, text=r"$\beta$", radius=0.35, turn=True
        )
        _triangle_at_angle(
            tip=P_U, base_text=r"$\cos(\beta)$", height_text=r"$\sin(\beta)$"
        )
        arrow(head=P_U, color=BLACK, text=r"$\hat{\mathbf{u}}$")
    return fig


def angle_triangles(u_hat: Vector, values: PlotValues) -> PendingFigure:
    """The triangle of ``u_hat`` at the angle ``beta``, and the triangle of the point a
    quarter turn further round the unit circle: the same triangle, standing on the
    ``e_2`` axis. Its cosine leg (green) points along ``e_2`` and its sine leg (blue)
    points back along ``e_1``, which is the two shifted-angle identities."""
    P_U: Point = point_at(value=u_hat, values=values)
    P_W: Point = _quarter_further(tip=P_U)
    fig: PendingFigure
    with scene_around(points=[P_U, -1 * P_U, P_W], unit_circle=True) as fig:
        angle_mark(
            first=Point(x=1, y=0), second=P_U, text=r"$\beta$", radius=0.35, turn=True
        )
        angle_mark(
            first=Point(x=0, y=1), second=P_W, text=r"$\beta$", radius=0.35, turn=True
        )
        _triangle_at_angle(
            tip=P_U, base_text=r"$\cos(\beta)$", height_text=r"$\sin(\beta)$"
        )
        _triangle_a_quarter_on(
            tip=P_W, base_text=r"$\cos(\beta)$", height_text=r"$\sin(\beta)$"
        )
        arrow(head=P_U, color=BLACK, text=r"$\hat{\mathbf{u}}$")
        arrow(
            head=P_W,
            color=BLACK,
            text=r"$\beta + \pi/2$",
            offset=Point(x=-6, y=6),
            align=LabelPos.l,
        )
        right_angle(corner=ORIGIN2, toward_a=P_U, toward_b=P_W, size=0.08)
    return fig


def quarter_turn_legs(
    x: Vector, quarter_turn: Vector, values: PlotValues
) -> PendingFigure:
    """The two triangles at ``x``'s length: ``x`` with legs ``x_1`` and ``x_2``, and its
    quarter turn with the same two legs, ``x_1`` now along ``e_2`` and ``x_2`` pointing
    back along ``e_1``."""
    P_X: Point = point_at(value=x, values=values)
    P_QUARTER: Point = point_at(value=quarter_turn, values=values)
    fig: PendingFigure
    with scene_around(points=[P_X, P_QUARTER], basis=False) as fig:
        angle_mark(
            first=Point(x=1, y=0), second=P_X, text=r"$\beta$", radius=0.5, turn=True
        )
        angle_mark(
            first=Point(x=0, y=1),
            second=P_QUARTER,
            text=r"$\beta$",
            radius=0.5,
            turn=True,
        )
        _triangle_at_angle(tip=P_X, base_text=r"$x_1$", height_text=r"$x_2$")
        _triangle_a_quarter_on(tip=P_QUARTER, base_text=r"$x_1$", height_text=r"$x_2$")
        arrow(head=P_X, color=BLACK, text=r"$\vec{\mathbf{x}}$")
        arrow(
            head=P_QUARTER,
            color=BLACK,
            text=r"$R_{\pi/2}(\vec{\mathbf{x}})$",
            offset=Point(x=-6, y=6),
            align=LabelPos.l,
        )
        right_angle(
            corner=ORIGIN2, toward_a=P_X, toward_b=P_QUARTER, size=0.08 * P_X.norm()
        )
    return fig


def _tilted_frame(toward_u: Point, toward_w: Point, toward_turned: Point) -> None:
    """The directions ``u_hat`` (green) and ``w_hat`` (blue), and ``u_hat`` turned by
    ``theta`` (purple), inside a scene that is already open."""
    angle_mark(first=toward_u, second=toward_turned, text=r"$\theta$", turn=True)
    arrow(head=toward_u, color=GREEN, text=r"$\hat{\mathbf{u}}$")
    arrow(
        head=toward_w,
        color=BLUE,
        text=r"$\hat{\mathbf{w}}$",
        offset=Point(x=-6, y=4),
        align=LabelPos.l,
    )
    arrow(head=toward_turned, color=PURPLE, width=2.4)
    right_angle(corner=ORIGIN2, toward_a=toward_u, toward_b=toward_w, size=0.08)


def turn_in_frame(
    u_hat: Vector,
    w_hat: Vector,
    turned: Vector,
    values: PlotValues,
) -> PendingFigure:
    """The graph paper of ``u_hat`` and ``w_hat``, and ``u_hat`` turned by ``theta``
    on it (purple): the unit circle read on tilted axes."""
    P_U: Point = point_at(value=u_hat, values=values)
    P_W: Point = point_at(value=w_hat, values=values)
    P_TURNED: Point = point_at(value=turned, values=values)
    fig: PendingFigure
    with scene_around(
        points=[P_U, P_W, P_TURNED, -1 * P_U, -1 * P_W],
        basis=False,
        unit_circle=True,
        relative_along=P_U,
    ) as fig:
        _tilted_frame(toward_u=P_U, toward_w=P_W, toward_turned=P_TURNED)
    return fig


def unit_triangle(
    u_hat: Vector,
    w_hat: Vector,
    cos_part: Vector,
    turned: Vector,
    values: PlotValues,
) -> PendingFigure:
    """The turned direction (purple) as its leg along ``u_hat`` (green) plus its leg
    along ``w_hat`` (blue)."""
    P_U: Point = point_at(value=u_hat, values=values)
    P_W: Point = point_at(value=w_hat, values=values)
    P_COS: Point = point_at(value=cos_part, values=values)
    P_TURNED: Point = point_at(value=turned, values=values)
    fig: PendingFigure
    with scene_around(
        points=[P_U, P_W, P_TURNED, -1 * P_U, -1 * P_W],
        basis=False,
        unit_circle=True,
        relative_along=P_U,
    ) as fig:
        _tilted_frame(toward_u=P_U, toward_w=P_W, toward_turned=P_TURNED)
        arrow(head=P_COS, color=GREEN, width=3.6)
        note(
            at=0.5 * P_COS,
            text=r"$\cos(\theta) * \hat{\mathbf{u}}$",
            color=GREEN,
            offset=Point(x=10, y=-8),
            align=LabelPos.br,
        )
        arrow(tail=P_COS, head=P_TURNED, color=BLUE, width=3.6)
        note(
            at=P_TURNED,
            text=r"$\sin(\theta) * \hat{\mathbf{w}}$",
            color=BLUE,
            offset=Point(x=-8, y=8),
            align=LabelPos.tl,
        )
        right_angle(
            corner=P_COS, toward_a=-1 * P_COS, toward_b=P_TURNED - P_COS, size=0.08
        )
    return fig


def _marks(points: Sequence[Point], hollow: bool) -> None:
    """A mark at each of ``points``: a ring when ``hollow``, a dot otherwise."""
    epix.pen(color=BLACK, width=1.0)
    at: Point
    for at in points:
        if hollow:
            epix.circ(at=at)
        else:
            epix.dot(at=at)


def _grid() -> list[Vector]:
    """The sixteen grid points with coordinates 0 to 3, the sample the sheet figures
    turn."""
    return [i * e_1 + j * e_2 for i in range(4) for j in range(4)]


def _addresses(
    pairs: Sequence[tuple[int, int]],
    at: Sequence[Point],
    color: epix.Color,
    below: bool,
) -> None:
    """Each point of ``at`` labelled with its coordinate pair from ``pairs``, under the
    point when ``below`` and over it otherwise. The labels are small and masked, so
    the grid lines under them do not cross the digits. The mask colour stays set: ePiX
    applies one mask colour to the whole figure, and its default is white."""
    epix.font_size(size="footnotesize")
    # 0.949 is 242 / 255: the figures' background, scene2d.BACKGROUND, as a color
    epix.label_mask(color=epix.rgb(r=0.949, g=0.949, b=0.949))
    epix.label_color(color=color)
    pair: tuple[int, int]
    point: Point
    for pair, point in zip(pairs, at, strict=True):
        epix.masklabel(
            at=point,
            offset=Point(x=0, y=-7 if below else 7),
            text=f"$({pair[0]}, {pair[1]})$",
            align=LabelPos.b if below else LabelPos.t,
        )
    epix.label_color(color=BLACK)
    epix.font_size(size="large")  # the size the scene set


def points_turned(
    turn: Callable[[Vector], Vector],
    values: PlotValues,
) -> PendingFigure:
    """Sixteen grid points (rings) and where ``turn`` sends each (dots), with an arrow
    for three of them: the points turned one at a time. Those three carry their
    coordinate pair at both ends, black at the ring and blue at the dot."""
    P_POINTS: list[Point] = [point_at(value=v, values=values) for v in _grid()]
    P_TURNED: list[Point] = [point_at(value=turn(v), values=values) for v in _grid()]
    LABELLED: list[tuple[int, int]] = [(3, 0), (0, 3), (2, 2)]
    MOVES: list[tuple[Point, Point]] = [
        (point_at(value=v, values=values), point_at(value=turn(v), values=values))
        for v in (i * e_1 + j * e_2 for i, j in LABELLED)
    ]
    fig: PendingFigure
    with scene_around(points=[*P_POINTS, *P_TURNED]) as fig:
        equal_turns(pairs=MOVES, text=r"$\theta$")
        _marks(points=P_POINTS, hollow=True)
        _marks(points=P_TURNED, hollow=False)
        start: Point
        end: Point
        for start, end in MOVES:
            dashed_arrow(tail=start, head=end, color=BLUE)
        _addresses(
            pairs=LABELLED, at=[start for start, _ in MOVES], color=BLACK, below=True
        )
        _addresses(
            pairs=LABELLED, at=[end for _, end in MOVES], color=BLUE, below=False
        )
    return fig


def sheet_turned(
    turn: Callable[[Vector], Vector],
    values: PlotValues,
) -> PendingFigure:
    """The same points (rings) and where ``turn`` sends them (dots), with the graph
    paper turned too, along where ``turn`` sends ``e_1``: every point rode with its
    sheet. Three points carry their coordinate pair at both ends, black at the ring and
    in the turned sheet's brown at the dot: the same pair, read on each sheet."""
    P_POINTS: list[Point] = [point_at(value=v, values=values) for v in _grid()]
    P_TURNED: list[Point] = [point_at(value=turn(v), values=values) for v in _grid()]
    P_ALONG: Point = point_at(value=turn(1 * e_1), values=values)
    LABELLED: list[tuple[int, int]] = [(3, 0), (0, 3), (2, 2)]
    LABELLED_VECTORS: list[Vector] = [i * e_1 + j * e_2 for i, j in LABELLED]
    fig: PendingFigure
    with scene_around(points=[*P_POINTS, *P_TURNED], relative_along=P_ALONG) as fig:
        equal_turns(pairs=[(Point(x=1, y=0), P_ALONG)], text=r"$\theta$", radius=1.6)
        _marks(points=P_POINTS, hollow=True)
        _marks(points=P_TURNED, hollow=False)
        arrow(
            head=P_ALONG,
            color=BLUE,
            width=2.4,
            text=with_basis_names(latex=r"$R(\vec{\mathbf{e}}_1)$"),
            offset=Point(x=8, y=4),
        )
        _addresses(
            pairs=LABELLED,
            at=[point_at(value=v, values=values) for v in LABELLED_VECTORS],
            color=BLACK,
            below=True,
        )
        _addresses(
            pairs=LABELLED,
            at=[point_at(value=turn(v), values=values) for v in LABELLED_VECTORS],
            color=RELATIVE_GRID,
            below=False,
        )
    return fig


def half_area(a: Vector, b: Vector, values: PlotValues) -> PendingFigure:
    """The parallelogram of ``a`` and ``b`` cut by the segment between their tips:
    the triangle of the two vectors (purple) is half of it."""
    P_A: Point = point_at(value=a, values=values)
    P_B: Point = point_at(value=b, values=values)
    fig: PendingFigure
    with scene_around(points=[P_A, P_B, P_A + P_B], basis=False) as fig:
        patch(corners=[ORIGIN2, P_A, P_A + P_B, P_B])
        patch(corners=[ORIGIN2, P_A, P_B], color=PURPLE_FILL)
        line(tail=P_A, head=P_B)
        arrow(head=P_A, color=BLACK, text=r"$\vec{\mathbf{a}}$", align=LabelPos.b)
        arrow(
            head=P_B,
            color=BLACK,
            text=r"$\vec{\mathbf{b}}$",
            offset=Point(x=-6, y=4),
            align=LabelPos.l,
        )
        note(
            at=(1 / 3) * (P_A + P_B),
            text=r"$\frac{1}{2} * |\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}|$",
        )
    return fig


def unit_square_to(
    first: Vector,
    second: Vector,
    first_name: str,
    second_name: str,
    values: PlotValues,
) -> PendingFigure:
    """The unit square (gray) and the cell of ``first`` and ``second`` (purple) that a
    frame's map carries it to. The two names are the vectors' LaTeX names."""
    P_FIRST: Point = point_at(value=first, values=values)
    P_SECOND: Point = point_at(value=second, values=values)
    P_E1: Point = Point(x=1, y=0)
    P_E2: Point = Point(x=0, y=1)
    fig: PendingFigure
    with scene_around(
        points=[P_FIRST, P_SECOND, P_FIRST + P_SECOND, P_E1 + P_E2], basis=False
    ) as fig:
        patch(
            corners=[ORIGIN2, P_FIRST, P_FIRST + P_SECOND, P_SECOND], color=PURPLE_FILL
        )
        patch(corners=[ORIGIN2, P_E1, P_E1 + P_E2, P_E2], color=GRAY_FILL)
        arrow(
            head=P_E1,
            text=with_basis_names(latex=r"$\vec{\mathbf{e}}_1$"),
            offset=Point(x=0, y=-8),
            align=LabelPos.b,
        )
        arrow(
            head=P_E2,
            text=with_basis_names(latex=r"$\vec{\mathbf{e}}_2$"),
            offset=Point(x=-6, y=0),
            align=LabelPos.l,
        )
        arrow(head=P_FIRST, color=BLUE, text=rf"${first_name}$")
        arrow(head=P_SECOND, color=BLUE, text=rf"${second_name}$")
    return fig


def cell_turned(
    a: Vector,
    b: Vector,
    a_turned: Vector,
    b_turned: Vector,
    values: PlotValues,
) -> PendingFigure:
    """The cell of the turned frame (gray), which is ``R``'s, turned by ``Q`` onto the
    cell of ``a`` and ``b`` (purple)."""
    P_A: Point = point_at(value=a, values=values)
    P_B: Point = point_at(value=b, values=values)
    P_A_TURNED: Point = point_at(value=a_turned, values=values)
    P_B_TURNED: Point = point_at(value=b_turned, values=values)
    fig: PendingFigure
    with scene_around(
        points=[
            P_A,
            P_B,
            P_A + P_B,
            P_A_TURNED,
            P_B_TURNED,
            P_A_TURNED + P_B_TURNED,
        ],
        basis=False,
    ) as fig:
        patch(
            corners=[ORIGIN2, P_A_TURNED, P_A_TURNED + P_B_TURNED, P_B_TURNED],
            color=GRAY_FILL,
        )
        patch(corners=[ORIGIN2, P_A, P_A + P_B, P_B], color=PURPLE_FILL)
        equal_turns(
            pairs=[(P_A_TURNED, P_A), (P_B_TURNED, P_B)], text=r"$Q$", radius=1.0
        )
        arrow(
            head=P_A_TURNED,
            color=BLACK,
            text=r"$\vec{\mathbf{a}}'$",
            offset=Point(x=0, y=-8),
            align=LabelPos.b,
        )
        arrow(head=P_B_TURNED, color=BLACK, text=r"$\vec{\mathbf{b}}'$")
        arrow(
            head=P_A,
            color=BLUE,
            text=r"$Q(\vec{\mathbf{a}}') = \vec{\mathbf{a}}$",
        )
        arrow(
            head=P_B,
            color=BLUE,
            text=r"$Q(\vec{\mathbf{b}}') = \vec{\mathbf{b}}$",
            offset=Point(x=0, y=8),
            align=LabelPos.t,
        )
    return fig


def orthogonal_sets(
    a: Vector,
    b: Vector,
    rejection: Vector,
    u_1: Vector,
    u_2: Vector,
    values: PlotValues,
) -> PendingFigure:
    """The frame (black), its perpendicular pair ``a`` and ``b``'s rejection (green),
    and that pair at length 1 (purple)."""
    P_A: Point = point_at(value=a, values=values)
    P_B: Point = point_at(value=b, values=values)
    P_REJECTION: Point = point_at(value=rejection, values=values)
    P_U1: Point = point_at(value=u_1, values=values)
    P_U2: Point = point_at(value=u_2, values=values)
    fig: PendingFigure
    with scene_around(
        points=[P_A, P_B, P_REJECTION, P_U1, P_U2], unit_circle=True
    ) as fig:
        arrow(head=P_A, color=BLACK, text=r"$\vec{\mathbf{a}}$")
        arrow(head=P_B, color=BLACK, text=r"$\vec{\mathbf{b}}$")
        arrow(
            head=P_REJECTION,
            color=GREEN,
            text=r"$\operatorname{rej}_{\vec{\mathbf{a}}}(\vec{\mathbf{b}})$",
            offset=Point(x=-6, y=0),
            align=LabelPos.l,
        )
        dashed_arrow(tail=P_B, head=P_B - P_REJECTION, color=GREEN)
        right_angle(corner=ORIGIN2, toward_a=P_A, toward_b=P_REJECTION)
        # the unit vectors last, so they sit on top of the longer ones they lie along
        arrow(
            head=P_U1,
            color=PURPLE,
            width=3.0,
            text=r"$\hat{\mathbf{u}}_1$",
            offset=Point(x=4, y=-10),
        )
        arrow(
            head=P_U2,
            color=PURPLE,
            width=3.0,
            text=r"$\hat{\mathbf{u}}_2$",
            offset=Point(x=-8, y=-8),
            align=LabelPos.bl,
        )
    return fig


def peel_setup(
    a: Vector,
    b: Vector,
    x: Vector,
    rejection: Vector,
    values: PlotValues,
) -> PendingFigure:
    """The frame and its cell, ``x`` (red), and ``b``'s rejection from ``a`` (green),
    the direction heights above ``a``'s line are measured along."""
    P_A: Point = point_at(value=a, values=values)
    P_B: Point = point_at(value=b, values=values)
    P_X: Point = point_at(value=x, values=values)
    P_REJECTION: Point = point_at(value=rejection, values=values)
    fig: PendingFigure
    with scene_around(
        points=[P_A, P_B, P_A + P_B, P_X, P_REJECTION],
        relative_along=P_A,
        relative_across=P_B,
    ) as fig:
        patch(corners=[ORIGIN2, P_A, P_A + P_B, P_B], color=PURPLE_FILL)
        arrow(head=P_A, color=BLACK, text=r"$\vec{\mathbf{a}}$", align=LabelPos.b)
        arrow(head=P_B, color=BLACK, text=r"$\vec{\mathbf{b}}$")
        arrow(
            head=P_REJECTION,
            color=GREEN,
            width=2.2,
            text=r"$\operatorname{rej}_{\vec{\mathbf{a}}}(\vec{\mathbf{b}})$",
            offset=Point(x=-6, y=0),
            align=LabelPos.l,
        )
        right_angle(corner=ORIGIN2, toward_a=P_A, toward_b=P_REJECTION)
        arrow(head=P_X, color=RED, text=r"$\vec{\mathbf{x}}$")
    return fig


def peel_heights(
    a: Vector,
    b: Vector,
    x: Vector,
    b_foot: Vector,
    x_foot: Vector,
    values: PlotValues,
) -> PendingFigure:
    """Reading ``t``: the height of ``x`` above ``a``'s line (red, dashed) over the
    height of ``b`` above it (blue, dashed)."""
    P_A: Point = point_at(value=a, values=values)
    P_B: Point = point_at(value=b, values=values)
    P_X: Point = point_at(value=x, values=values)
    P_B_FOOT: Point = point_at(value=b_foot, values=values)
    P_X_FOOT: Point = point_at(value=x_foot, values=values)
    fig: PendingFigure
    with scene_around(
        points=[P_A, P_B, P_X, P_B_FOOT, P_X_FOOT], relative_along=P_A
    ) as fig:
        line(tail=P_B_FOOT, head=P_X_FOOT)
        arrow(head=P_A, color=BLACK, text=r"$\vec{\mathbf{a}}$", align=LabelPos.b)
        arrow(head=P_B, color=BLUE, text=r"$\vec{\mathbf{b}}$")
        arrow(head=P_X, color=RED, text=r"$\vec{\mathbf{x}}$")
        dashed_arrow(tail=P_B, head=P_B_FOOT, color=BLUE)
        dashed_arrow(tail=P_X, head=P_X_FOOT, color=RED)
        right_angle(corner=P_B_FOOT, toward_a=P_A, toward_b=P_B - P_B_FOOT, size=0.12)
        right_angle(corner=P_X_FOOT, toward_a=P_A, toward_b=P_X - P_X_FOOT, size=0.12)
    return fig


def peel_slide(
    a: Vector,
    b: Vector,
    x: Vector,
    along_a: Vector,
    values: PlotValues,
) -> PendingFigure:
    """``x`` (red) slid back along ``b`` (dashed, blue) onto ``a``'s line: what is
    left (green) is a multiple of ``a``."""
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
        arrow(head=P_A, color=BLACK, width=1.2)
        note(
            at=P_A,
            text=r"$\vec{\mathbf{a}}$",
            offset=Point(x=4, y=-10),
            align=LabelPos.b,
        )
        arrow(head=P_B, color=BLACK, text=r"$\vec{\mathbf{b}}$")
        arrow(head=P_X, color=RED, text=r"$\vec{\mathbf{x}}$")
        dashed_arrow(tail=P_X, head=P_ALONG_A, color=BLUE)
        note(
            at=0.5 * (P_X + P_ALONG_A),
            text=r"$-t * \vec{\mathbf{b}}$",
            color=BLUE,
            offset=Point(x=8, y=0),
            align=LabelPos.r,
        )
        arrow(head=P_ALONG_A, color=GREEN, width=2.8)
        note(
            at=P_ALONG_A,
            text=r"$\vec{\mathbf{x}} - t * \vec{\mathbf{b}}$",
            color=GREEN,
            offset=Point(x=6, y=-12),
            align=LabelPos.br,
        )
    return fig
