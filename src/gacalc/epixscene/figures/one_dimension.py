"""The live figures of ``notebooks/one-dimension.py``: a function of the line drawn as
inputs and outputs on paired number lines, as the familiar graph, and as relative
number lines.

The functions take the notebook's ``output_at`` (the output's coordinate at an input)
and its table of outputs, the numbers the pictures are drawn from.

CC0, like the other figure helpers.
"""

from __future__ import annotations

__all__: list[str] = ["habit", "one", "relative", "stack", "three"]

import math
from collections.abc import Callable, Sequence

import sympy

from gacalc.base import Real
from gacalc.epixscene.figures import PlotValues
from gacalc.epixscene.line_scene import (
    BLACK,
    BLUE,
    GREEN,
    OUTPUT_OFFSET,
    PURPLE,
    PendingFigure,
    Point,
    count_across,
    graph_line,
    graph_paper_scene,
    number_line,
    number_lines_scene,
    relative_lines_scene,
    relative_number_line,
    tip,
)

# the output's coordinate at an input, with the notebook's plot values put in
type OutputAt = Callable[[Real], float]


def _output_range(outputs: Sequence[float]) -> tuple[float, float]:
    """The outputs' number line: from below the least output (and 0) to above the
    greatest."""
    low: float = min(0.0, *outputs) - 1
    high: float = max(0.0, *outputs) + 1
    return low, high


def _draw_row(
    row: int, k: int, labelled: bool, output_at: OutputAt, low: float, high: float
) -> None:
    """Row ``row``: the input ``k`` on the left line and its output on the right."""
    number_line(row=row, low=-4, high=4)
    tip(row=row, value=k, color=BLACK, text=f"${k}$" if labelled else "")
    number_line(row=row, low=low, high=high, origin=OUTPUT_OFFSET)
    tip(
        row=row,
        value=output_at(k),
        color=PURPLE,
        text=f"${sympy.latex(sympy.nsimplify(output_at(k)))}$" if labelled else "",
        origin=OUTPUT_OFFSET,
    )


def one(output_at: OutputAt, outputs: Sequence[float]) -> PendingFigure:
    """The input ``1`` and its output, on a pair of number lines."""
    low: float
    high: float
    low, high = _output_range(outputs=outputs)
    fig_one: PendingFigure
    with number_lines_scene(rows=1, low=low, high=high) as fig_one:
        _draw_row(row=0, k=1, labelled=True, output_at=output_at, low=low, high=high)
    return fig_one


def three(output_at: OutputAt, outputs: Sequence[float]) -> PendingFigure:
    """The inputs ``-1``, ``0`` and ``1`` and their outputs, a row each."""
    low: float
    high: float
    low, high = _output_range(outputs=outputs)
    fig_three: PendingFigure
    with number_lines_scene(rows=3, low=low, high=high) as fig_three:
        row: int
        k: int
        for row, k in enumerate([-1, 0, 1]):
            _draw_row(
                row=row, k=k, labelled=True, output_at=output_at, low=low, high=high
            )
    return fig_three


def stack(
    inputs: Sequence[int], output_at: OutputAt, outputs: Sequence[float]
) -> PendingFigure:
    """Every input of the table and its output, a row each, unlabelled."""
    low: float
    high: float
    low, high = _output_range(outputs=outputs)
    fig_stack: PendingFigure
    with number_lines_scene(rows=len(inputs), low=low, high=high) as fig_stack:
        row: int
        k: int
        for row, k in enumerate(inputs):
            _draw_row(
                row=row, k=k, labelled=False, output_at=output_at, low=low, high=high
            )
    return fig_stack


def habit(
    inputs: Sequence[int], outputs: Sequence[float], values: PlotValues
) -> PendingFigure:
    """The table drawn the familiar way, as a line on graph paper, labelled with the
    line's equation at the plot values of ``m`` and ``b``."""
    M: float = float(values[0][1])
    B: float = float(values[1][1])
    fig_habit: PendingFigure
    with graph_paper_scene(
        lower_left=Point(x=-5, y=-7),
        upper_right=Point(x=10, y=9),
    ) as fig_habit:
        graph_line(
            start=Point(x=inputs[0], y=outputs[0]),
            end=Point(x=inputs[-1], y=outputs[-1]),
            color=PURPLE,
            text=f"$y = {M:g} * x + {B:g}$",
        )
    return fig_habit


def relative(output_at: OutputAt, values: PlotValues) -> PendingFigure:
    """The input line, the line scaled by ``m`` (green) and that line translated by
    ``b`` (blue), with one input counted across to its output.

    Raises ``ValueError`` when ``m`` is zero at the plot values: the scaled line then
    has every number at one point, and nothing can be counted on it."""
    M: float = float(values[0][1])
    B: float = float(values[1][1])
    if M == 0:
        raise ValueError(
            "the scaled number line needs a scale m that is not zero; change the "
            "plot values"
        )
    LOW: int = -7
    HIGH: int = 9

    def marks(origin: float) -> tuple[int, int]:
        """The first and last whole numbers of the line with its ``0`` at ``origin``
        and its unit ``M`` that lie between the scene's ``LOW`` and ``HIGH``."""
        ends: tuple[float, float] = ((LOW - origin) / M, (HIGH - origin) / M)
        return math.ceil(min(ends)), math.floor(max(ends))

    scaled: tuple[int, int] = marks(origin=0)
    translated: tuple[int, int] = marks(origin=B)
    example: int = 2
    fig_relative: PendingFigure
    with relative_lines_scene(low=LOW, high=HIGH, lines=3) as fig_relative:
        relative_number_line(
            line=0,
            origin=0,
            unit=1,
            low=LOW,
            high=HIGH,
            color=BLACK,
            text="input",
        )
        relative_number_line(
            line=1,
            origin=0,
            unit=M,
            low=scaled[0],
            high=scaled[1],
            color=GREEN,
            text="$S_{m}$",
        )
        relative_number_line(
            line=2,
            origin=B,
            unit=M,
            low=translated[0],
            high=translated[1],
            color=BLUE,
            text="$T_{\\vec{\\mathbf{b}}} \\circ S_{m}$",
        )
        count_across(
            top_line=2,
            top_at=output_at(example),
            bottom_line=0,
            bottom_at=output_at(example),
            color=PURPLE,
        )
    return fig_relative
