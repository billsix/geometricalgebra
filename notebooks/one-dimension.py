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
# Companion to *One Dimension: m·x + b*. You have graphed $y = m * x + b$ many times:
# $x$ across, $y$ up, a straight line. This notebook builds the same function from two
# simpler ones, a **uniform scale** by $m$ and a **translate** by $b$, and then draws it
# a second way, with the input and the output on number lines that point the same way.
# The second picture is the one the rest of the book uses.
#
# Every formula is computed with symbols; numbers appear only to draw the figures.

# %%
import sympy
from IPython.display import display

from gacalc.base import Real
from gacalc.epixscene.line_scene import (
    BLACK,
    BLUE,
    GREEN,
    OUTPUT_OFFSET,
    PURPLE,
    Color,
    PendingFigure,
    Point,
    graph_line,
    graph_paper_scene,
    number_line,
    number_lines_scene,
    step,
    tip,
)
from gacalc.functions import InvertibleFunction
from gacalc.g1 import Scalar, Vector, e_1
from gacalc.nbdisplay import at_values, show_difference
from gacalc.transforms import translate, uniform_scale

# %% [markdown]
# ## The function, from two pieces
#
# The input is an arrow on a number line, $\vec{\mathbf{x}} = x_1 * \vec{\mathbf{e}}_1$:
# $x_1$ steps along the number line's direction, $\vec{\mathbf{e}}_1$. (The chapter
# *Vectors as Number Lines* says more about that arrow; for now it just means "this way
# along the line".) The input is:

# %%
m: sympy.Symbol
b_1: sympy.Symbol
x_1: sympy.Symbol
m, b_1, x_1 = sympy.symbols("m b_1 x_1", real=True)
x: Vector = Scalar(x_1) * e_1
x

# %% [markdown]
# and the arrow to slide by, $\vec{\mathbf{b}} = b_1 * \vec{\mathbf{e}}_1$:

# %%
b: Vector = Scalar(b_1) * e_1
b

# %% [markdown]
# **Uniform scale**, $s(\vec{\mathbf{x}}; m)$, stretches the input by the factor $m$
# (and flips it if $m$ is negative):

# %%
uniform_scale(m=m)(x)

# %% [markdown]
# **Translate**, $t(\vec{\mathbf{x}}; \vec{\mathbf{b}})$, slides it by
# $\vec{\mathbf{b}}$ along the line:

# %%
translate(b=b)(x)

# %% [markdown]
# Scale first, then translate. The composition
# $f(\Box; m, \vec{\mathbf{b}}) = t(\Box; \vec{\mathbf{b}}) \circ s(\Box; m)$ is read
# right to left, the inner function first.

# %%
f: InvertibleFunction[Vector] = translate(b=b) @ uniform_scale(m=m)
f

# %% [markdown]
# The output, $\vec{\mathbf{y}} = f(\vec{\mathbf{x}}; m, \vec{\mathbf{b}})$, is the
# familiar $m * \vec{\mathbf{x}} + \vec{\mathbf{b}}$, pointing along the same line:

# %%
f(x)

# %% [markdown]
# The output's number, its coordinate $y_1$ along $\vec{\mathbf{e}}_1$:

# %%
f(x).coefficient(e_1)

# %% [markdown]
# ## The familiar picture: graph paper
#
# To draw the graph you know, put each input $x$ across and its output up, and join the
# points. A line is fixed by two points, so the inputs $-6$ and $6$ are enough. The
# helper below reads the output number from $f$ itself, at chosen values of $m$ and
# $b_1$:


# %%
def output_at(m_value: Real, b_value: Real, x_value: Real) -> float:
    """The output's coordinate, with ``m``, ``b_1`` and ``x_1`` set to the given values."""
    output: Vector = at_values(f(x), [(m, m_value), (b_1, b_value), (x_1, x_value)])
    return float(output.coefficient(e_1))


def label(m_value: Real, b_value: Real) -> str:
    """The equation ``y = m * x + b`` at the given values, as LaTeX."""
    expression: sympy.Expr = sympy.sympify(f(x).coefficient(e_1)).subs(
        {m: m_value, b_1: b_value, x_1: sympy.Symbol("x")}
    )
    return f"$y = {sympy.latex(expression, mul_symbol='*')}$"


# %% [markdown]
# ### Changing the slope: $\vec{\mathbf{b}} = 0$
#
# With $\vec{\mathbf{b}} = 0$ only the scale acts, and every line passes through the
# origin. Before running the cell, predict which line is steepest, and which one falls.

# %%
slopes: list[Real] = [2, 1, sympy.Rational(1, 2), -1]
fig_slopes: PendingFigure
with graph_paper_scene(
    lower_left=Point(x=-7, y=-13), upper_right=Point(x=11, y=13)
) as fig_slopes:
    slope: Real
    color: Color
    for slope, color in zip(slopes, [PURPLE, GREEN, BLUE, BLACK], strict=True):
        graph_line(
            start=Point(x=-6, y=output_at(slope, 0, -6)),
            end=Point(x=6, y=output_at(slope, 0, 6)),
            color=color,
            text=label(slope, 0),
        )
fig_slopes

# %% [markdown]
# ### Changing the intercept: $m = 1$
#
# With $m = 1$ the scale does nothing, and only the translate acts: each line is the
# line $y = x$ slid up or down by $b_1$.

# %%
intercepts: list[Real] = [3, 1, 0, -2]
fig_intercepts: PendingFigure
with graph_paper_scene(
    lower_left=Point(x=-7, y=-9), upper_right=Point(x=11, y=10)
) as fig_intercepts:
    intercept: Real
    color: Color
    for intercept, color in zip(intercepts, [PURPLE, GREEN, BLUE, BLACK], strict=True):
        graph_line(
            start=Point(x=-6, y=output_at(1, intercept, -6)),
            end=Point(x=6, y=output_at(1, intercept, 6)),
            color=color,
            text=label(1, intercept),
        )
fig_intercepts

# %% [markdown]
# ### Both at once
#
# The values used for the rest of the notebook. Change them and rerun.

# %%
values: list[tuple[sympy.Symbol, Real]] = [(m, 2), (b_1, 1)]

# %% [markdown]
# The function at those values:

# %%
at_values(f(x), values)

# %% [markdown]
# and its graph:

# %%
M: Real = values[0][1]
B: Real = values[1][1]
fig_line: PendingFigure
with graph_paper_scene(
    lower_left=Point(x=-7, y=-12), upper_right=Point(x=11, y=14)
) as fig_line:
    graph_line(
        start=Point(x=-6, y=output_at(M, B, -6)),
        end=Point(x=6, y=output_at(M, B, 6)),
        color=PURPLE,
        text=label(M, B),
    )
fig_line

# %% [markdown]
# ## The same function, along one direction
#
# The graph paper puts the output on a second axis, but nothing in $f$ points up: the
# input points along $\vec{\mathbf{e}}_1$ and so does the output. So draw it that way.
# For each input, a number line on the left shows $\vec{\mathbf{x}}$ (black), and
# a number line on the right, pointing the same way, shows the output: the scale step
# $m * \vec{\mathbf{x}}$ in green, then the translate step
# $\vec{\mathbf{b}}$ in blue, landing on the output (the purple dot).
#
# One input at a time, from $x_1 = -5$ to $x_1 = 5$:

# %%
inputs: list[int] = list(range(-5, 6))
outputs: list[float] = [output_at(M, B, k) for k in inputs]
low: float = min(0.0, *outputs) - 1
high: float = max(0.0, *outputs) + 1


def draw_row(row: int, k: int, labelled: bool) -> None:
    """Row ``row``: the input ``k * e_1`` on the left, and its scale and translate
    steps on the right, landing on the output."""
    scaled: float = output_at(M, 0, k)
    result: float = output_at(M, B, k)
    number_line(row=row, low=-6, high=6)
    step(row=row, tail=0, head=k, color=BLACK)
    tip(row=row, value=k, color=BLACK, text=f"${k}$" if labelled else "")
    number_line(row=row, low=low, high=high, origin=OUTPUT_OFFSET)
    step(row=row, tail=0, head=scaled, color=GREEN, origin=OUTPUT_OFFSET)
    step(row=row, tail=scaled, head=result, color=BLUE, origin=OUTPUT_OFFSET, lift=0.6)
    tip(
        row=row,
        value=result,
        color=PURPLE,
        text=f"${sympy.latex(sympy.nsimplify(result))}$" if labelled else "",
        origin=OUTPUT_OFFSET,
    )


k: int
for k in inputs:
    fig_k: PendingFigure
    with number_lines_scene(rows=1, low=low, high=high) as fig_k:
        draw_row(row=0, k=k, labelled=True)
    display(fig_k)

# %% [markdown]
# ## Turn your head
#
# Now stack all eleven rows in one picture, $x_1 = -5$ at the top and $x_1 = 5$ at the
# bottom. Before running the cell, predict: if you tilt your head to the right, so the
# top of the picture points left, what shape do the purple output dots make?

# %%
fig_stack: PendingFigure
with number_lines_scene(rows=len(inputs), low=low, high=high) as fig_stack:
    row: int
    for row, k in enumerate(inputs):
        draw_row(row=row, k=k, labelled=False)
fig_stack

# %% [markdown]
# Tilted, the rows run left to right from $x_1 = -5$ to $x_1 = 5$, and each output dot
# sits as far "up" as its output is large. The dots fall on a straight line: the graph
# of $y = m * x + b$ from the graph-paper picture. Nothing about the function changed.
# The graph paper spread the outputs out sideways, one column per input, so they could
# be seen all at once; along one direction, each input and its output share a line.
#
# The check, at every input at once: the output number is $m * x_1 + b_1$, the
# difference is

# %%
show_difference(f(x).coefficient(e_1), m * x_1 + b_1)

# %% [markdown]
# This one-direction picture is the one to keep. In the plane, inputs and outputs are
# both arrows in the same plane, and there is no spare direction to plot an output
# "up" into. Functions are drawn as motions of arrows, like the green and blue steps
# here.
