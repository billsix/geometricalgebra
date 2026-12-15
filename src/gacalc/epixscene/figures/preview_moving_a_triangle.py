"""The live figures of ``notebooks/preview-moving-a-triangle.py``: a right triangle
drawn on its own graph paper, the sheet its two legs rule, carried by a function of the
plane and drawn over the standard sheet.

The triangle's sheet steps by the legs themselves, so each of its cells is the
parallelogram the legs make, and the triangle is half of one cell. The cell the
triangle sits in is shaded, so a reader sees that the cell stays a parallelogram
whatever the function does. A corner whose angle is still a right angle gets the
right-angle square; a corner that lost it does not.

CC0, like the other figure helpers.
"""

from __future__ import annotations

__all__: list[str] = ["triangle_sheet"]

import math
from collections.abc import Sequence

from gacalc.epixscene.figures import point_of
from gacalc.epixscene.frame_scene import right_angle
from gacalc.epixscene.paper_scene import PendingFigure, Point, paper_scene
from gacalc.epixscene.scene2d import (
    PURPLE,
    PURPLE_FILL,
    RELATIVE_GRID,
    epix,
)
from gacalc.functions import ComposableFunction
from gacalc.g2 import Vector, e_1, e_2

_CELL_FILL: epix.Color = epix.rgb(r=0.93, g=0.88, b=0.78)  # a light brown
_LINES: range = range(-1, 3)  # the triangle's sheet: three cells each way
_CIRCLE_RADIUS: float = 2.0


def triangle_sheet(
    function: ComposableFunction[Vector],
    corners: Sequence[Vector],
    prime: str = "",
    circle: bool = False,
) -> PendingFigure:
    """The standard sheet faintly, then the triangle with ``corners`` (``A``, ``B``,
    ``C``, right-angled at ``A``) and the sheet its legs rule, both carried by
    ``function``. Each corner is labelled with its letter followed by ``prime``
    (``"'"``, ``"''"``). With ``circle``, the circle of radius 2 about the standard
    origin is carried too: a circle under a slide or a turn, an ellipse under a
    stretch of one axis. The caption is the function."""
    a: Vector
    b: Vector
    c: Vector
    a, b, c = corners
    first_leg: Vector = b - a
    second_leg: Vector = c - a

    def carried(along: float, across: float) -> Point:
        """The spot ``along`` steps of the first leg and ``across`` of the second,
        from ``A``, after the function."""
        return point_of(value=function(a + along * first_leg + across * second_leg))

    ends: list[Point] = [
        carried(along=along, across=across)
        for along in (_LINES[0], _LINES[-1])
        for across in (_LINES[0], _LINES[-1])
    ]
    if circle:
        ends += [
            point_of(value=function(_CIRCLE_RADIUS * e_1 * sign)) for sign in (-1, 1)
        ] + [point_of(value=function(_CIRCLE_RADIUS * e_2 * sign)) for sign in (-1, 1)]
    lower_left: Point = Point(
        x=math.floor(min(end.x1() for end in [*ends, Point(x=0, y=0)])) - 1,
        y=math.floor(min(end.x2() for end in [*ends, Point(x=0, y=0)])) - 1,
    )
    upper_right: Point = Point(
        x=math.ceil(max(end.x1() for end in [*ends, Point(x=0, y=0)])) + 1,
        y=math.ceil(max(end.x2() for end in [*ends, Point(x=0, y=0)])) + 2,
    )
    fig: PendingFigure
    with paper_scene(
        lower_left=lower_left,
        upper_right=upper_right,
        caption=function._repr_latex_(),
    ) as fig:
        cell: list[Point] = [
            carried(along=0, across=0),
            carried(along=1, across=0),
            carried(along=1, across=1),
            carried(along=0, across=1),
        ]
        epix.pen(color=RELATIVE_GRID, width=0.4)
        epix.fill(color=_CELL_FILL)
        epix.Path(data=cell, closed=True, filled=True).draw()
        epix.nofill()
        epix.pen(color=RELATIVE_GRID, width=0.7)
        line: int
        for line in _LINES:
            epix.line(
                tail=carried(along=line, across=_LINES[0]),
                head=carried(along=line, across=_LINES[-1]),
            )
            epix.line(
                tail=carried(along=_LINES[0], across=line),
                head=carried(along=_LINES[-1], across=line),
            )
        epix.pen(color=RELATIVE_GRID, width=1.4)
        epix.Path(data=cell, closed=True, filled=False).draw()
        if circle:
            steps: int = 96
            epix.pen(color=PURPLE, width=0.8)
            epix.Path(
                data=[
                    point_of(
                        value=function(
                            _CIRCLE_RADIUS * math.cos(2 * math.pi * k / steps) * e_1
                            + _CIRCLE_RADIUS * math.sin(2 * math.pi * k / steps) * e_2,
                        ),
                    )
                    for k in range(steps)
                ],
                closed=True,
                filled=False,
            ).draw()
        points: list[Point] = [carried(along=0, across=0), cell[1], cell[3]]
        epix.pen(color=PURPLE, width=0.8)
        epix.fill(color=PURPLE_FILL)
        epix.Path(data=points, closed=True, filled=True).draw()
        epix.nofill()
        index: int
        for index in range(3):
            corner: Point = points[index]
            toward_a: Point = points[(index + 1) % 3] - corner
            toward_b: Point = points[(index + 2) % 3] - corner
            dot: float = toward_a.x1() * toward_b.x1() + toward_a.x2() * toward_b.x2()
            if abs(dot) <= 1e-9 * toward_a.norm() * toward_b.norm():
                right_angle(corner=corner, toward_a=toward_a, toward_b=toward_b)
        epix.label_color(color=PURPLE)
        letter: str
        corner_point: Point
        align: epix.LabelPos
        for letter, corner_point, align in zip(
            ("A", "B", "C"),
            points,
            (epix.LabelPos.bl, epix.LabelPos.br, epix.LabelPos.tl),
            strict=True,
        ):
            epix.dot(at=corner_point)
            epix.label(
                at=corner_point,
                offset=Point(x=0, y=0),
                text=f"${letter}{prime}$",
                align=align,
            )
    return fig
