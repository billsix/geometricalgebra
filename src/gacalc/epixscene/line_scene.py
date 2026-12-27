"""Live ePiX helpers for the number-line notebooks (``one-dimension.py``,
``vectors-as-number-lines.py``).

Three kinds of picture:

- **graph paper**: the familiar high-school plot of ``y = m * x + b``, input across and
  output up, with a light unit grid (:func:`graph_paper_scene`, :func:`graph_line`);
- **one direction**: the input ``x * e_1`` on a number line on the left and the output
  on a number line on the right, both pointing the same way
  (:func:`number_lines_scene`, :func:`number_line`, :func:`step`). Stacked one row per
  input, the output tips trace the familiar line when the page is turned sideways;
- **relative number lines**: the input's number line with, above it, one number line
  per step of a composition, each the line the step leaves behind (its origin moved,
  its unit stretched), so a point can be counted on any of them, as skip counting is
  taught (:func:`relative_lines_scene`, :func:`relative_number_line`,
  :func:`count_across`);
- **a multivector's coefficients**, one number line per blade with a dot at the
  coefficient (:func:`multivector_lines`), for the explorations ``displaymv.py`` and
  ``displayg3.py``;
- **a vector's number line** in the plane, its multiples ``t * v`` with a tick at each
  integer (:func:`slanted_number_line`), for ``vectors-as-number-lines.py``;
- **a table plotted in the plane**: each input ``x * e_1`` with its output ``y * e_1``
  turned a quarter turn by the product ``e_1 * e_2`` and drawn from the input's tip
  (:func:`plotted_table_scene`, :func:`plot_row`, :func:`turn_picture`,
  :func:`line_through`), for ``plotting-a-table.py``.

The colours follow the book's figures: inputs black, the scaling step green, the
translation step blue, outputs purple, and every label in the colour of what it labels.
Every call passes its arguments by keyword (the ``check_epix_keywords``
gate). CC0, like the other figure helpers.
"""

from __future__ import annotations

__all__: list[str] = [
    "BLACK",
    "BLUE",
    "Color",
    "GREEN",
    "OUTPUT_OFFSET",
    "PURPLE",
    "PendingFigure",
    "Point",
    "count_across",
    "graph_line",
    "graph_paper_scene",
    "line_through",
    "multivector_lines",
    "number_line",
    "number_lines_scene",
    "plot_row",
    "plotted_table_scene",
    "relative_lines_scene",
    "relative_number_line",
    "slanted_number_line",
    "step",
    "tip",
    "turn_picture",
]


import math
import random
from collections.abc import Generator, Mapping, Sequence
from contextlib import contextmanager

import sympy

from gacalc.base import Blade, MultiVectorBase, Real, blade_latex
from gacalc.epixscene.scene2d import (
    BACKGROUND,
    BLUE,
    GREEN,
    GRID,
    NO_LENGTH,
    ORIGIN,
    PURPLE,
    PendingFigure,
    Point,
    basis_vectors,
    epix,
    grid,
    wedge,
)

type Color = epix.Color  # the colour type, for annotating a loop over colours
BLACK: epix.Color = epix.black()
GRAPH_UNIT_IN: float = 0.2  # inches per unit on the graph paper
LINES_UNIT_IN: float = 0.13  # inches per unit on the number lines
TABLE_WIDTH_IN: float = 3.4  # a plotted-table figure is this wide, whatever the table
TABLE_MARGIN: float = 0.12  # fraction of the larger extent left around the points
OUTPUT_OFFSET: float = 22.0  # how far right the output number line's 0 sits
_TICK: float = 0.18
_NO_SHIFT: Point = Point(x=0, y=0)


@contextmanager
def graph_paper_scene(
    lower_left: Point,
    upper_right: Point,
) -> Generator[PendingFigure]:
    """Graph paper with a unit grid and axes labelled ``x`` and ``y``: the high-school
    graph of ``y = m * x + b``.

    The ``x`` axis is the input and the ``y`` axis the output. This is the one scene
    whose axes say ``x`` and ``y``: ``one-dimension`` draws it to show how the reader
    has graphed a line before, beside the book's number lines. Every other scene names
    its directions with the basis vectors (``scene2d.basis_vectors``).
    """
    width: float = upper_right.x1() - lower_left.x1()
    height: float = upper_right.x2() - lower_left.x2()
    size: str = f"{width * GRAPH_UNIT_IN:.2f}x{height * GRAPH_UNIT_IN:.2f}in"
    fig: PendingFigure
    with epix.figure(
        lower_left=lower_left,
        upper_right=upper_right,
        size=size,
        background=BACKGROUND,
    ) as fig:
        epix.font_size(size="small")
        grid(lower_left=lower_left, upper_right=upper_right, color=GRID, width=0.3)
        epix.pen(color=epix.black(), width=0.9)
        x_end: Point = Point(x=upper_right.x1(), y=0)
        y_end: Point = Point(x=0, y=upper_right.x2())
        epix.arrow(tail=Point(x=lower_left.x1(), y=0), head=x_end, scale=0.6)
        epix.arrow(tail=Point(x=0, y=lower_left.x2()), head=y_end, scale=0.6)
        epix.label_color(color=epix.black())
        epix.label(at=x_end, offset=Point(x=4, y=0), text="$x$", align=epix.LabelPos.r)
        epix.label(at=y_end, offset=Point(x=0, y=4), text="$y$", align=epix.LabelPos.t)
        mark: int
        for mark in (-5, 5):
            epix.label(
                at=Point(x=mark, y=0),
                offset=Point(x=0, y=-4),
                text=f"${mark}$",
                align=epix.LabelPos.b,
            )
            epix.label(
                at=Point(x=0, y=mark),
                offset=Point(x=-4, y=0),
                text=f"${mark}$",
                align=epix.LabelPos.l,
            )
        yield fig


def graph_line(start: Point, end: Point, color: epix.Color, text: str) -> None:
    """One plotted line from ``start`` to ``end``, labelled at ``end``."""
    epix.pen(color=color, width=1.4)
    epix.line(tail=start, head=end)
    epix.label_color(color=color)
    epix.label(at=end, offset=Point(x=4, y=0), text=text, align=epix.LabelPos.r)
    epix.label_color(color=epix.black())


@contextmanager
def number_lines_scene(rows: int, low: float, high: float) -> Generator[PendingFigure]:
    """A figure tall enough for ``rows`` pairs of number lines, one unit apart.

    "input" and "output" are written over the two columns. Row 0 is at the top, at
    ``y = 0``; row ``k`` is at ``y = -k``. ``low`` and ``high`` bound the output line.
    """
    lower_left: Point = Point(x=-7.0, y=-rows + 0.3)
    upper_right: Point = Point(x=OUTPUT_OFFSET + high + 2.0, y=1.7)
    width: float = upper_right.x1() - lower_left.x1()
    height: float = upper_right.x2() - lower_left.x2()
    size: str = f"{width * LINES_UNIT_IN:.2f}x{height * LINES_UNIT_IN * 2.6:.2f}in"
    fig: PendingFigure
    with epix.figure(
        lower_left=lower_left,
        upper_right=upper_right,
        size=size,
        background=BACKGROUND,
    ) as fig:
        epix.font_size(size="footnotesize")
        epix.label_color(color=epix.black())
        epix.label(
            at=Point(x=0, y=1.35),
            offset=Point(x=0, y=0),
            text="input",
            align=epix.LabelPos.c,
        )
        epix.label(
            at=Point(x=OUTPUT_OFFSET + 0.5 * (low + high), y=1.35),
            offset=Point(x=0, y=0),
            text="output",
            align=epix.LabelPos.c,
        )
        yield fig


def number_line(row: int, low: float, high: float, origin: float = 0.0) -> None:
    """A horizontal number line in ``row`` from ``low`` to ``high`` (in the line's own
    numbers), its ``0`` at ``x = origin``, with a tick at every integer and the ``0``
    tick labelled."""
    y: float = -row
    epix.pen(color=epix.black(intensity=0.55), width=0.6)
    epix.arrow(
        tail=Point(x=origin + low, y=y),
        head=Point(x=origin + high + 0.6, y=y),
        scale=0.5,
    )
    mark: int
    for mark in range(math.ceil(low), math.floor(high) + 1):
        epix.line(
            tail=Point(x=origin + mark, y=y - _TICK),
            head=Point(x=origin + mark, y=y + _TICK),
        )
    epix.pen(color=epix.black(), width=0.9)
    epix.line(
        tail=Point(x=origin, y=y - 2 * _TICK),
        head=Point(x=origin, y=y + 2 * _TICK),
    )


def step(
    row: int,
    tail: float,
    head: float,
    color: epix.Color,
    origin: float = 0.0,
    lift: float = 0.3,
) -> None:
    """An arrow along ``row``'s number line from the number ``tail`` to ``head``,
    raised by ``lift`` so it sits above the line rather than over its ticks."""
    if tail == head:
        return
    y: float = -row + lift
    epix.pen(color=color, width=1.5)
    epix.arrow(
        tail=Point(x=origin + tail, y=y),
        head=Point(x=origin + head, y=y),
        scale=0.5,
    )


def tip(
    row: int,
    value: float,
    color: epix.Color,
    text: str,
    origin: float = 0.0,
) -> None:
    """A dot at ``value`` on ``row``'s number line, labelled above it."""
    y: float = -row + 0.3
    epix.pen(color=color, width=1.0)
    epix.label_color(color=color)
    epix.dot(at=Point(x=origin + value, y=y))
    if text:
        epix.label(
            at=Point(x=origin + value, y=y),
            offset=Point(x=0, y=5),
            text=text,
            align=epix.LabelPos.t,
        )
    epix.label_color(color=epix.black())


RELATIVE_SPACING: float = 1.4  # the height between two relative number lines


@contextmanager
def relative_lines_scene(
    low: float,
    high: float,
    lines: int,
) -> Generator[PendingFigure]:
    """A figure for ``lines`` horizontal number lines, ``RELATIVE_SPACING`` apart, the
    first at height 0, spanning the positions ``low`` to ``high``."""
    lower_left: Point = Point(x=low - 3.0, y=-0.9)
    upper_right: Point = Point(x=high + 1.5, y=(lines - 1) * RELATIVE_SPACING + 0.9)
    width: float = upper_right.x1() - lower_left.x1()
    height: float = upper_right.x2() - lower_left.x2()
    size: str = f"{width * GRAPH_UNIT_IN:.2f}x{height * GRAPH_UNIT_IN * 1.6:.2f}in"
    fig: PendingFigure
    with epix.figure(
        lower_left=lower_left,
        upper_right=upper_right,
        size=size,
        background=BACKGROUND,
    ) as fig:
        epix.font_size(size="footnotesize")
        yield fig


def relative_number_line(
    line: int,
    origin: float,
    unit: float,
    low: int,
    high: int,
    color: epix.Color,
    text: str,
    step: int = 1,
) -> None:
    """Number line ``line`` of a :func:`relative_lines_scene`: its ``0`` at the position
    ``origin``, its ``1`` one ``unit`` further, a tick and a label at every ``step``-th
    integer from ``low`` to ``high``, and its name ``text`` (none when empty) at the
    left end, all in ``color``."""
    y: float = line * RELATIVE_SPACING
    start: float = origin + low * unit
    end: float = origin + high * unit
    epix.pen(color=color, width=0.9)
    epix.arrow(
        tail=Point(x=min(start, end), y=y),
        head=Point(x=max(start, end) + 0.6, y=y),
        scale=0.5,
    )
    epix.label_color(color=color)
    mark: int
    for mark in range(low, high + 1, step):
        at: float = origin + mark * unit
        epix.pen(color=color, width=1.4 if mark == 0 else 0.9)
        tick: float = 2 * _TICK if mark == 0 else _TICK
        epix.line(tail=Point(x=at, y=y - tick), head=Point(x=at, y=y + tick))
        epix.label(
            at=Point(x=at, y=y),
            offset=Point(x=0, y=-6),
            text=f"${mark}$",
            align=epix.LabelPos.b,
        )
    if text:
        epix.label(
            at=Point(x=min(start, end), y=y),
            offset=Point(x=-8, y=0),
            text=text,
            align=epix.LabelPos.l,
        )
    epix.label_color(color=epix.black())


def count_across(
    top_line: int,
    top_at: float,
    bottom_line: int,
    bottom_at: float,
    color: epix.Color,
) -> None:
    """A dashed line from the position ``top_at`` on relative line ``top_line`` down to
    ``bottom_at`` on ``bottom_line``, with a dot at each end: one point, counted on two
    lines."""
    top: Point = Point(x=top_at, y=top_line * RELATIVE_SPACING)
    bottom: Point = Point(x=bottom_at, y=bottom_line * RELATIVE_SPACING)
    epix.pen(color=color, width=0.9)
    epix.dashed()
    epix.line(tail=top, head=bottom)
    epix.line_style(style="-")
    epix.label_color(color=color)  # a dot is drawn in the label colour
    epix.dot(at=top)
    epix.dot(at=bottom)
    epix.label_color(color=epix.black())


def multivector_lines(
    value: MultiVectorBase,
    symbolic_reach: float = 0.8,
    random_seed: int = 0,
) -> PendingFigure:
    """``value`` drawn as one horizontal number line per blade, stacked by grade.

    Each line carries a dot at that blade's coefficient, labelled with it, and the
    blade's name at its left end; the multivector itself is the caption. A numeric
    coefficient is a blue dot at its value. A symbolic one has no value to mark, so
    its purple dot sits at a seeded random position within ``symbolic_reach`` of 0,
    labelled with the symbol, so the rows do not all stack at 0 (``random_seed`` makes
    the picture the same on every run). Works on any representation, through
    ``to_blade_dict``.
    """
    coefficients: Mapping[Blade, Real] = value.to_blade_dict()
    blades: list[Blade] = sorted(coefficients, key=lambda blade: (len(blade), blade))
    if not blades:
        blades = [()]
    # S311: these numbers only place dots in a picture; nothing depends on them
    # being unpredictable.
    chooser: random.Random = random.Random(x=random_seed)  # noqa: S311

    def position(coefficient: Real) -> float | None:
        """The coefficient as a number, or None when it is symbolic."""
        try:
            return float(coefficient)
        except TypeError, ValueError:
            return None

    # the empty multivector has no blades; its one line, the scalar, is at 0
    known: dict[Blade, Real] = {(): 0, **coefficients}
    numbers: list[float | None] = [position(coefficient=known[b]) for b in blades]
    places: list[float] = [
        number
        if number is not None
        else chooser.uniform(a=-symbolic_reach, b=symbolic_reach)
        for number in numbers
    ]
    reach: float = 1.2 * max(1.0, *(abs(place) for place in places))
    rows: int = len(blades)
    lower_left: Point = Point(x=-1.45 * reach, y=-0.6)
    upper_right: Point = Point(x=1.1 * reach, y=rows + 0.2)
    width: float = upper_right.x1() - lower_left.x1()
    size: str = f"4.20x{(rows + 0.8) * 0.42:.2f}in"
    fig: PendingFigure
    with epix.figure(
        lower_left=lower_left,
        upper_right=upper_right,
        size=size,
        background=BACKGROUND,
    ) as fig:
        epix.font_size(size="small")
        epix.label_color(color=epix.black())
        epix.label(
            at=Point(x=lower_left.x1() + 0.5 * width, y=rows - 0.2),
            offset=Point(x=0, y=0),
            text=value._repr_latex_(),
            align=epix.LabelPos.c,
        )
        row: int
        blade: Blade
        number: float | None
        place: float
        for row, (blade, number, place) in enumerate(
            zip(blades, numbers, places, strict=True)
        ):
            y: float = rows - 1 - row
            epix.pen(color=GRID, width=0.6)
            epix.line(tail=Point(x=-reach, y=y), head=Point(x=reach, y=y))
            epix.pen(color=epix.black(), width=0.9)
            epix.line(tail=Point(x=0, y=y - _TICK), head=Point(x=0, y=y + _TICK))
            epix.label_color(color=epix.black())
            epix.label(
                at=Point(x=-reach, y=y),
                offset=Point(x=-6, y=0),
                text=f"${blade_latex(blade=blade)}$" if blade else "$1$",
                align=epix.LabelPos.l,
            )
            color: epix.Color = BLUE if number is not None else PURPLE
            epix.pen(color=color, width=1.0)
            epix.label_color(color=color)
            epix.dot(at=Point(x=place, y=y))
            epix.label(
                at=Point(x=place, y=y),
                offset=Point(x=0, y=5),
                text=(
                    f"${number:g}$"
                    if number is not None
                    else f"${sympy.latex(expr=known[blade])}$"
                ),
                align=epix.LabelPos.t,
            )
    return fig


def slanted_number_line(
    unit: Point,
    low: int,
    high: int,
    color: epix.Color,
    labels: tuple[int, ...] = (),
    side: float = 1.0,
    offset: Point = _NO_SHIFT,
) -> None:
    """The number line along the vector ``unit``: its points ``t * unit`` for ``t`` from
    ``low`` to ``high``, a tick at every integer ``t``, and the integers in ``labels``
    written beside their ticks, on the side ``side`` (``1`` or ``-1``) of the line. The
    whole line is shifted by ``offset``, to set two lines side by side.

    Raises ``ValueError`` for a ``unit`` of no length, which has no direction to
    draw the line along."""
    length: float = math.hypot(unit.x1(), unit.x2())
    if length < NO_LENGTH:
        raise ValueError(
            "a number line needs a unit vector that is not zero; change the plot values"
        )
    across: Point = Point(x=-unit.x2() / length, y=unit.x1() / length)
    epix.pen(color=color, width=0.9)
    epix.line(tail=offset + low * unit, head=offset + high * unit)
    mark: int
    for mark in range(low, high + 1):
        epix.line(
            tail=offset + mark * unit - 0.12 * across,
            head=offset + mark * unit + 0.12 * across,
        )
    epix.label_color(color=color)
    for mark in labels:
        epix.label(
            at=offset + mark * unit + side * 0.45 * across,
            offset=Point(x=0, y=0),
            text=f"${mark}$",
            align=epix.LabelPos.c,
        )
    epix.label_color(color=epix.black())


@contextmanager
def plotted_table_scene(points: Sequence[Point]) -> Generator[PendingFigure]:
    """Graph paper fitted around ``points``, the origin and the basis vectors, for a
    table plotted in the plane.

    A light unit grid and light axes, with the two directions named by the labelled
    basis vectors (:func:`scene2d.basis_vectors`), not by ``x`` and ``y``. The figure
    is always :data:`TABLE_WIDTH_IN` wide with equal scales on both axes, so a long
    table shrinks the picture instead of overflowing it."""
    lower_left: Point
    upper_right: Point
    size: str
    lower_left, upper_right, size = epix.fit_bounds(
        points=[ORIGIN, Point(x=1, y=0), Point(x=0, y=1), *points],
        width=TABLE_WIDTH_IN,
        margin=TABLE_MARGIN,
    )
    fig: PendingFigure
    with epix.figure(
        lower_left=lower_left,
        upper_right=upper_right,
        size=size,
        background=BACKGROUND,
    ) as fig:
        epix.font_size(size="small")
        grid(lower_left=lower_left, upper_right=upper_right, color=GRID, width=0.3)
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
        basis_vectors()


def plot_row(input_value: float, output_value: float, turn: float, text: str) -> None:
    """One row of the table as a point: the input ``input_value * e_1`` in black from
    the origin, then the output turned a quarter turn and drawn from the input's tip in
    purple, ending in a purple dot labelled ``text`` (empty for no label).

    ``turn`` is ``1`` when the output was multiplied on the right by ``e_1 * e_2``
    (counterclockwise: up for a positive output) and ``-1`` when it was multiplied
    on the left (clockwise: down)."""
    tip_point: Point = Point(x=input_value, y=turn * output_value)
    epix.pen(color=BLACK, width=1.4)
    epix.arrow(tail=ORIGIN, head=Point(x=input_value, y=0), scale=0.5)
    epix.pen(color=PURPLE, width=1.4)
    epix.arrow(tail=Point(x=input_value, y=0), head=tip_point, scale=0.5)
    epix.label_color(color=PURPLE)  # a dot is drawn in the label colour
    epix.dot(at=tip_point)
    if text:
        epix.label(
            at=tip_point,
            offset=Point(x=5, y=0),
            text=text,
            align=epix.LabelPos.r,
        )
    epix.label_color(color=epix.black())


def turn_picture(length: float, before: str, after: str) -> None:
    """An output of the given ``length`` along ``e_1`` (green, dashed) and the same
    output after the product ``e_1 * e_2`` has turned it a quarter turn, along ``e_2``
    (purple), with the quarter turn between them as a wedge whose arc ends in an
    arrowhead. ``before`` and ``after`` label the two arrows."""
    start: Point = Point(x=length, y=0)
    end: Point = Point(x=0, y=length)
    epix.pen(color=GREEN, width=1.6)
    epix.dashed()
    epix.arrow(tail=ORIGIN, head=start, scale=0.6)
    epix.line_style(style="-")  # back to solid for whatever draws next
    epix.label_color(color=GREEN)
    epix.label(at=start, offset=Point(x=0, y=6), text=before, align=epix.LabelPos.t)
    epix.pen(color=PURPLE, width=1.8)
    epix.arrow(tail=ORIGIN, head=end, scale=0.6)
    epix.label_color(color=PURPLE)
    epix.label(at=end, offset=Point(x=-5, y=0), text=after, align=epix.LabelPos.l)
    wedge(
        start=0.0,
        finish=math.pi / 2,
        text=r"$90^\circ$",
        turn=True,
        shorter_side=length,
    )
    epix.label_color(color=epix.black())


def line_through(start: Point, end: Point) -> None:
    """A thin purple line from ``start`` to ``end``: where the plotted dots fall."""
    epix.pen(color=PURPLE, width=0.6)
    epix.line(tail=start, head=end)
