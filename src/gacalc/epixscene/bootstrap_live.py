"""Live ePiX helpers for the Part III notebooks (``bootstrap-*.py``).

Each notebook sets its vectors in one cell, computes every step from them with
gacalc, and draws each step **live** in its own cell, as the frame / QR notebooks do
(see :mod:`gacalc.epixscene.frame_scene`, whose primitives this module re-exports). A
reader who changes the vectors and reruns gets new pictures, so :func:`scene_around`
sizes each figure from the points it has to show (with ``epix.fit_bounds``) rather
than from fixed bounds.

The colours follow the Part III figures: the given vectors black, projections and
the cosine parts green, rejections and the sine parts blue, results purple, and every
label in the colour of what it labels. CC0, like the other figure helpers.
"""

from __future__ import annotations

__all__: list[str] = [
    "BLACK",
    "BLUE",
    "GREEN",
    "ORIGIN2",
    "PURPLE",
    "LabelPos",
    "PendingFigure",
    "Point",
    "angle_mark",
    "arrow",
    "dashed_arrow",
    "note",
    "point",
    "right_angle",
    "scene_around",
]


from collections.abc import Generator, Sequence
from contextlib import contextmanager

import epix

from gacalc.epixscene.frame_scene import (
    BLUE,
    GREEN,
    ORIGIN2,
    PURPLE,
    LabelPos,
    PendingFigure,
    Point,
    angle_mark,
    arrow,
    dashed_arrow,
    note,
    point,
    right_angle,
)
from gacalc.epixscene.scene2d import BACKGROUND, COORDINATE_GRID, basis_vectors, grid
from gacalc.epixscene.scene2d import unit_circle as draw_unit_circle

BLACK: epix.Color = epix.black()
_MARGIN: float = 0.18  # fraction of the larger extent left around the points
_WIDTH_IN: float = 3.4  # every figure is this wide, whatever the vectors' size


@contextmanager
def scene_around(
    points: Sequence[Point],
    basis: bool = True,
    ruled: bool = True,
    unit_circle: bool = False,
) -> Generator[PendingFigure]:
    """A 2D figure that fits ``points``, the origin and the basis vectors, with light,
    unlabelled axes and the labelled basis vectors (pass ``basis=False`` for a figure
    that draws them itself).

    The figure is always :data:`_WIDTH_IN` wide with equal scales on both axes, so a
    long vector shrinks the picture instead of overflowing it. ``epix.fit_bounds``
    computes the box and size; the box is needed here too, to draw the axes across
    it. With ``unit_circle`` the box fits the whole circle.

    The box is ruled with the whole-step coordinate grid; pass ``ruled=False`` for a
    figure whose subject is a grid or number line of its own. ``unit_circle=True``
    draws the unit circle, for a figure that compares a length with 1 or turns a
    vector."""
    lower_left: Point
    upper_right: Point
    size: str
    lower_left, upper_right, size = epix.fit_bounds(
        points=[
            ORIGIN2,
            Point(x=1, y=0),
            Point(x=0, y=1),
            *([Point(x=-1, y=0), Point(x=0, y=-1)] if unit_circle else []),
            *points,
        ],
        width=_WIDTH_IN,
        margin=_MARGIN,
    )
    fig: PendingFigure
    with epix.figure(
        lower_left=lower_left,
        upper_right=upper_right,
        size=size,
        background=BACKGROUND,
    ) as fig:
        epix.font_size(size="large")
        if ruled:
            grid(lower_left=lower_left, upper_right=upper_right, color=COORDINATE_GRID)
        if unit_circle:
            draw_unit_circle()
        epix.pen(color=epix.black(intensity=0.5), width=0.8)
        epix.arrow(
            tail=Point(x=lower_left.x1(), y=0),
            head=Point(x=upper_right.x1(), y=0),
            scale=0.6,
        )
        epix.arrow(
            tail=Point(x=0, y=lower_left.x2()),
            head=Point(x=0, y=upper_right.x2()),
            scale=0.6,
        )
        yield fig
        # after the figure's own drawing, so a filled patch cannot hide them
        if basis:
            basis_vectors()
