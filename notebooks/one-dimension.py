# ---
# jupyter:
#   kernelspec:
#     display_name: Python 3
#     language: python
#     name: python3
# ---

# %% tags=["remove-cell"]
# Copyright (c) 2025-2026 William Emerison Six
# SPDX-License-Identifier: LGPL-2.1-only
#
# This library is free software; you can redistribute it and/or modify
# it under the terms of the GNU Lesser General Public License, version
# 2.1, as published by the Free Software Foundation.
#
# This library is distributed in the hope that it will be useful, but
# WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the GNU
# Lesser General Public License (the LICENSE file in this repository)
# for more details.

# %% [markdown]
# # One dimension: m * x + b — calculations
#
# Companion to *One Dimension: m·x + b*. This notebook plots a function from nothing:
# a table first, then each row of the table on two number lines, then all the rows at
# once. Only after that does it take the function apart into a scale and a translate,
# drawn as number lines that are moved and stretched.
#
# Every formula is computed with symbols; numbers appear only to fill in the table and
# draw the figures.

# %%
import sympy
from IPython.display import Math, display

from gacalc.base import Real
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
from gacalc.functions import InvertibleFunction
from gacalc.g1 import G, Vector, e_1
from gacalc.nbdisplay import at_values, show_difference
from gacalc.transforms import translate, uniform_scale

# %% [markdown]
# ## The function
#
# The input is an arrow on a number line, $\vec{\mathbf{x}} = x_1 * \vec{\mathbf{e}}_1$:
# $x_1$ steps along the line's direction $\vec{\mathbf{e}}_1$. The function is
# $\vec{\mathbf{y}} = f(\vec{\mathbf{x}}; m, \vec{\mathbf{b}}) = m * \vec{\mathbf{x}} +
# \vec{\mathbf{b}}$, with the constants $m$ and $\vec{\mathbf{b}} = b_1 *
# \vec{\mathbf{e}}_1$ after the semicolon.

# %%
m: sympy.Symbol
b_1: sympy.Symbol
x_1: sympy.Symbol
m, b_1, x_1 = sympy.symbols("m b_1 x_1", real=True)
x: Vector = G.from_real(x_1) * e_1
b: Vector = G.from_real(b_1) * e_1
x

# %% [markdown]
# The function, built from gacalc's scale and translate (the next sections take it
# apart; for now it is one machine), and its output:

# %%
f: InvertibleFunction[Vector] = translate(b=b) @ uniform_scale(m=m)
f(x)

# %% [markdown]
# ## A table
#
# Pick the constants $m = 2$ and $\vec{\mathbf{b}} = 1 * \vec{\mathbf{e}}_1$, and fill
# in the table the way you did as a child: each input $x_1$, and beneath it the output
# $y_1$ worked out from the formula. Change the values and rerun.

# %%
values: list[tuple[sympy.Symbol, Real]] = [(m, 2), (b_1, 1)]
inputs: list[int] = list(range(-3, 4))


def output_at(x_value: Real) -> float:
    """The output's coordinate at the input ``x_value``, with ``m`` and ``b_1`` set to
    ``values``."""
    output: Vector = at_values(f(x), [*values, (x_1, x_value)])
    return float(output.coefficient(e_1))


outputs: list[float] = [output_at(k) for k in inputs]


def number(value: float) -> str:
    """``value`` as LaTeX, a whole number without a decimal point."""
    return sympy.latex(sympy.nsimplify(value))


display(
    Math(
        r"\begin{array}{c|"
        + "c" * len(inputs)
        + "}"
        + r"x_1 & "
        + " & ".join(str(k) for k in inputs)
        + r" \\ \hline "
        + r"y_1 & "
        + " & ".join(number(y) for y in outputs)
        + r"\end{array}"
    )
)

# %% [markdown]
# ## One row, on two number lines
#
# Draw one column of the table. The input goes on a number line on the left, a black
# dot at $x_1$. The output goes on a second number line on the right, pointing the same
# way, a purple dot at $y_1$. That is all the picture says: this input goes to this
# output.


# %%
low: float = min(0.0, *outputs) - 1
high: float = max(0.0, *outputs) + 1


def draw_row(row: int, k: int, labelled: bool) -> None:
    """Row ``row``: the input ``k`` on the left line and its output on the right."""
    number_line(row=row, low=-4, high=4)
    tip(row=row, value=k, color=BLACK, text=f"${k}$" if labelled else "")
    number_line(row=row, low=low, high=high, origin=OUTPUT_OFFSET)
    tip(
        row=row,
        value=output_at(k),
        color=PURPLE,
        text=f"${number(output_at(k))}$" if labelled else "",
        origin=OUTPUT_OFFSET,
    )


fig_one: PendingFigure
with number_lines_scene(rows=1, low=low, high=high) as fig_one:
    draw_row(row=0, k=1, labelled=True)
fig_one

# %% [markdown]
# Three columns, one row each:

# %%
fig_three: PendingFigure
with number_lines_scene(rows=3, low=low, high=high) as fig_three:
    row: int
    k: int
    for row, k in enumerate([-1, 0, 1]):
        draw_row(row=row, k=k, labelled=True)
fig_three

# %% [markdown]
# ## All the rows at once
#
# Now every column of the table, $x_1 = -3$ at the top and $x_1 = 3$ at the bottom.
# Before running the cell, predict: if you tilt your head to the right, so that the top
# of the picture points left, what shape do the purple dots make?

# %%
fig_stack: PendingFigure
with number_lines_scene(rows=len(inputs), low=low, high=high) as fig_stack:
    for row, k in enumerate(inputs):
        draw_row(row=row, k=k, labelled=False)
fig_stack

# %% [markdown]
# Tilted, the rows run left to right from $x_1 = -3$ to $x_1 = 3$, and each purple dot
# sits as far "up" as its output is large: a straight line. But the dots on their own
# are not a graph yet, any more than the table is. They are a list of outputs, one per
# row. The line appeared only because the rows were stacked in order, one step apart,
# in a second direction the function knows nothing about.
#
# That second direction is the habit. On graph paper you put each output up, at a right
# angle to the input, and the dots made the same line:

# %%
fig_habit: PendingFigure
with graph_paper_scene(
    lower_left=Point(x=-5, y=-7),
    upper_right=Point(x=10, y=9),
) as fig_habit:
    graph_line(
        start=Point(x=inputs[0], y=outputs[0]),
        end=Point(x=inputs[-1], y=outputs[-1]),
        color=PURPLE,
        text="$y = 2 * x + 1$",
    )
fig_habit

# %% [markdown]
# Nothing in $f$ points up: its input and its output both point along
# $\vec{\mathbf{e}}_1$. "Up" was a choice. The chapter *Plotting a Table* makes that
# choice with a multiplication, once the book has a second direction to point in.
#
# ## Two steps, counted on relative number lines
#
# Now take the function apart. It is two simpler functions, one after the other.
#
# **Uniform scale**, $s(\vec{\mathbf{x}}; m)$, stretches the input by the factor $m$:

# %%
uniform_scale(m=m)(x)

# %% [markdown]
# **Translate**, $t(\vec{\mathbf{x}}; \vec{\mathbf{b}})$, slides it by
# $\vec{\mathbf{b}}$:

# %%
translate(b=b)(x)

# %% [markdown]
# Scale first, then translate. The composition is read right to left, the inner
# function first, and gacalc writes it the same way:

# %%
f

# %% [markdown]
# Think of each step as moving the number line itself, the way skip counting is taught:
# a second line whose marks are $m$ apart. The scale leaves behind a number line with
# its $0$ where it was and its marks $m$ apart (green). The translate then slides that
# line by $\vec{\mathbf{b}}$, so its $0$ sits at $b_1$ (blue). One relative number line
# per step, stacked above the input's line (black).
#
# A point can be counted on any of them. Pick an input, $x_1 = 2$: count $2$ marks on
# the top line, and look straight down. You land on the output, $y_1$, on the input's
# line.

# %%
M: float = float(values[0][1])
B: float = float(values[1][1])
example: int = 2
fig_relative: PendingFigure
with relative_lines_scene(low=-7, high=9, lines=3) as fig_relative:
    relative_number_line(
        line=0,
        origin=0,
        unit=1,
        low=-7,
        high=9,
        color=BLACK,
        text="input",
    )
    relative_number_line(
        line=1,
        origin=0,
        unit=M,
        low=-3,
        high=4,
        color=GREEN,
        text="$s(\\Box; m)$",
    )
    relative_number_line(
        line=2,
        origin=B,
        unit=M,
        low=-4,
        high=3,
        color=BLUE,
        text="$t(\\Box; \\vec{\\mathbf{b}}) \\circ s(\\Box; m)$",
    )
    count_across(
        top_line=2,
        top_at=output_at(example),
        bottom_line=0,
        bottom_at=output_at(example),
        color=PURPLE,
    )
fig_relative

# %% [markdown]
# There are two ways to read it (*Relative Graph Paper* reads a whole sheet of graph
# paper the same two ways, later). Right to left, every step is measured on the input's
# line: stretch $2$ to $4$, then slide by $1$ to $5$. Left to right, every step is
# measured on the line the earlier steps left behind: on the top line the point is
# simply $2$ marks from its $0$.
#
# The check, with symbols: the mark $x_1$ on the top line sits at $b_1 + x_1 * m$ on
# the input's line (its $0$ is at $b_1$, and its marks are $m$ apart). That is the
# output of $f$:

# %%
show_difference(f(x).coefficient(e_1), b_1 + x_1 * m)

# %% [markdown]
# Every output of the table is a mark on the top line. The function moved the number
# line; the point stayed on its mark.
