"""The live figures of ``notebooks/plotting-a-table.py``: a table of a function of the
line, drawn as paired number lines, then each output turned a quarter turn to plot
the familiar graph.

The functions take the notebook's ``output_number`` (the output's coordinate at an
input) and its table of inputs and outputs, the numbers the pictures are drawn from.

CC0, like the other figure helpers.
"""

from __future__ import annotations

__all__: list[str] = ["graph", "mirror", "one_row", "parabola", "point", "turn"]

from collections.abc import Callable, Sequence

import sympy

from gacalc.base import with_basis_names
from gacalc.epixscene.line_scene import (
    BLACK,
    OUTPUT_OFFSET,
    PURPLE,
    PendingFigure,
    Point,
    line_through,
    number_line,
    number_lines_scene,
    plot_row,
    plotted_table_scene,
    step,
    tip,
    turn_picture,
)

# the output's coordinate along e_1 at an input, at the notebook's table values
type OutputNumber = Callable[[int], sympy.Expr]


def one_row(
    output_number: OutputNumber, outputs: Sequence[sympy.Expr]
) -> PendingFigure:
    """The input ``2 * e_1`` on the left number line, its output on the right."""
    low: float = min(0.0, *[float(o) for o in outputs]) - 1
    high: float = max(0.0, *[float(o) for o in outputs]) + 1

    def draw_row(row: int, k: int, labelled: bool) -> None:
        """Row ``row``: the input ``k * e_1`` on the left, the output on the right."""
        result: float = float(output_number(k))
        number_line(row=row, low=-6, high=6)
        step(row=row, tail=0, head=k, color=BLACK)
        tip(row=row, value=k, color=BLACK, text=f"${k}$" if labelled else "")
        number_line(row=row, low=low, high=high, origin=OUTPUT_OFFSET)
        step(row=row, tail=0, head=result, color=PURPLE, origin=OUTPUT_OFFSET)
        tip(
            row=row,
            value=result,
            color=PURPLE,
            text=f"${sympy.latex(sympy.nsimplify(result))}$" if labelled else "",
            origin=OUTPUT_OFFSET,
        )

    fig_row: PendingFigure
    with number_lines_scene(rows=1, low=low, high=high) as fig_row:
        draw_row(row=0, k=2, labelled=True)
    return fig_row


def turn(output_number: OutputNumber) -> PendingFigure:
    """The output at ``2`` along ``e_1``, turned a quarter turn onto ``e_2``."""
    length: float = float(output_number(2))
    fig_turn: PendingFigure
    with plotted_table_scene(
        points=[Point(x=length, y=0), Point(x=0, y=length)]
    ) as fig_turn:
        turn_picture(
            length=length,
            before=with_basis_names(
                latex=rf"${sympy.latex(output_number(2))} * \vec{{\mathbf{{e}}}}_1$"
            ),
            after=with_basis_names(
                latex=rf"${sympy.latex(output_number(2))} * \vec{{\mathbf{{e}}}}_2$"
            ),
        )
    return fig_turn


def point(output_number: OutputNumber) -> PendingFigure:
    """The row of the table at ``2``, plotted as a point."""
    fig_point: PendingFigure
    with plotted_table_scene(
        points=[Point(x=2, y=0), Point(x=2, y=float(output_number(2)))]
    ) as fig_point:
        plot_row(
            input_value=2,
            output_value=float(output_number(2)),
            turn=1.0,
            text=f"$({2}, {sympy.latex(output_number(2))})$",
        )
    return fig_point


def graph(inputs: Sequence[int], outputs: Sequence[sympy.Expr]) -> PendingFigure:
    """Every row of the table plotted: the dots of the graph and the line through
    them."""
    dots: list[Point] = [
        Point(x=k, y=float(o)) for k, o in zip(inputs, outputs, strict=True)
    ]
    fig_graph: PendingFigure
    with plotted_table_scene(points=dots) as fig_graph:
        line_through(start=dots[0], end=dots[-1])
        k: int
        o: sympy.Expr
        for k, o in zip(inputs, outputs, strict=True):
            plot_row(input_value=k, output_value=float(o), turn=1.0, text="")
    return fig_graph


def mirror(inputs: Sequence[int], outputs: Sequence[sympy.Expr]) -> PendingFigure:
    """Every row plotted with the output turned clockwise: the graph mirrored below
    the ``e_1`` axis."""
    mirror_dots: list[Point] = [
        Point(x=k, y=-float(o)) for k, o in zip(inputs, outputs, strict=True)
    ]
    fig_mirror: PendingFigure
    with plotted_table_scene(points=mirror_dots) as fig_mirror:
        line_through(start=mirror_dots[0], end=mirror_dots[-1])
        k: int
        o: sympy.Expr
        for k, o in zip(inputs, outputs, strict=True):
            plot_row(input_value=k, output_value=float(o), turn=-1.0, text="")
    return fig_mirror


def parabola() -> PendingFigure:
    """The squaring function's table, ``-3`` to ``3``, plotted: points on a
    parabola."""
    parabola_inputs: list[int] = list(range(-3, 4))
    parabola_dots: list[Point] = [Point(x=k, y=k * k) for k in parabola_inputs]
    fig_parabola: PendingFigure
    with plotted_table_scene(points=parabola_dots) as fig_parabola:
        k: int
        for k in parabola_inputs:
            plot_row(input_value=k, output_value=k * k, turn=1.0, text="")
    return fig_parabola
