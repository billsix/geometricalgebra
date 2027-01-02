# ---
# jupyter:
#   jupytext:
#     text_representation:
#       extension: .py
#       format_name: percent
#       format_version: '1.3'
#       jupytext_version: 1.19.6
#   kernelspec:
#     display_name: Python 3 (ipykernel)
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
# # Plotting a table — calculations
#
# Companion to *Plotting a Table*. As a child you plotted a function by filling in a
# table of inputs and outputs and marking the points. *One Dimension* drew each row of
# that table on one line: the input $\vec{\mathbf{x}}$ and the output
# $\vec{\mathbf{y}} = f(\vec{\mathbf{x}})$. This notebook takes the next step. The
# quarter turn of *Proof: Rotate* points the output along $\vec{\mathbf{e}}_2$, and the
# input plus the turned output is the point $(x_1, y_1)$ you used to mark on graph
# paper. The notebook computes the table, the turn and the plot with symbols.
#
# Every formula is computed with symbols; numbers appear only to draw the figures.

# %%
# twin: GacalcProofs.G2.plotted_point_eq_rot90
# twin: GacalcProofs.G2.plotted_point_eq
import sympy

from gacalc.base import Real
from gacalc.epixscene.figures import plotting_a_table as figures
from gacalc.functions import InvertibleFunction
from gacalc.g2 import G, Vector, Versor, e_1, e_2
from gacalc.nbdisplay import (
    at_values,
    show_equal,
)
from gacalc.transforms import translate, uniform_scale

# %% [markdown]
# ## The function and its table
#
# The function of *One Dimension*,
# $\vec{\mathbf{y}} = f(\vec{\mathbf{x}}) = m * \vec{\mathbf{x}} + \vec{\mathbf{b}}$:
# scale by $m$, then translate by $\vec{\mathbf{b}}$. This time the vectors live in the
# plane, because the output is about to be turned. The input is
# $\vec{\mathbf{x}} = x_1 * \vec{\mathbf{e}}_1$:

# %%
m: sympy.Symbol
b_1: sympy.Symbol
x_1: sympy.Symbol
m, b_1, x_1 = sympy.symbols("m b_1 x_1", real=True)
x: Vector = G.from_real(x_1) * e_1
x

# %% [markdown]
# and the arrow to slide by, $\vec{\mathbf{b}} = b_1 * \vec{\mathbf{e}}_1$:

# %%
b: Vector = G.from_real(b_1) * e_1
b

# %% [markdown]
# The function:

# %%
f: InvertibleFunction[Vector] = translate(b=b) @ uniform_scale(m=m)
f

# %% [markdown]
# and the output, $\vec{\mathbf{y}}$:

# %%
f(x)

# %% [markdown]
# The values used to fill in the table and draw the figures. Change them and rerun.

# %%
values: list[tuple[sympy.Symbol, Real]] = [(m, 1), (b_1, 2)]
at_values(f(x), values)


# %% [markdown]
# The table a child makes, read from $f$ itself: the inputs $x_1$ on the top row and the
# outputs $y_1$ below them.


# %%
def output_number(input_number: int) -> sympy.Expr:
    """The output's coordinate along ``e_1``, at the table's values."""
    output: Vector = at_values(f(x), [*values, (x_1, input_number)])
    return sympy.sympify(output.coefficient(e_1))


inputs: list[int] = list(range(-5, 6))
outputs: list[sympy.Expr] = [output_number(k) for k in inputs]
table: sympy.Matrix = sympy.Matrix([inputs, outputs])
table

# %% [markdown]
# ## The same table as vectors, along one direction
#
# *One Dimension* drew each row on one line. Here is the row $x_1 = 2$: the input
# $2 * \vec{\mathbf{e}}_1$ in black on the left, and the output on a number line
# on the right, in purple. Both point the same way.

# %%
figures.one_row(output_number=output_number, outputs=outputs)

# %% [markdown]
# ## Turn the output
#
# The output is an arrow along $\vec{\mathbf{e}}_1$. Its quarter turn,
# $R_{\pi/2}(\vec{\mathbf{y}})$ (*Proof: Rotate*):

# %%
turned: Vector = f(x).rotate_90_degrees()
turned

# %% [markdown]
# The same number, $y_1 = m * x_1 + b_1$, now sits on $\vec{\mathbf{e}}_2$. Why: the
# quarter turn trades the two coordinates and changes one sign,

# %%
x_general: Vector = G.symbolic_vector(prefix="x")
x_general.rotate_90_degrees()

# %% [markdown]
# and the output's $\vec{\mathbf{e}}_2$ coordinate is $0$.
#
# The length did not change. The square of the output's length:

# %%
f(x).magnitude_squared()

# %% [markdown]
# and of the turned output:

# %%
turned.magnitude_squared()

# %% [markdown]
# They are equal. At the row $x_1 = 2$, drawn: the output, dashed green along
# $\vec{\mathbf{e}}_1$, and the output after the turn, purple along
# $\vec{\mathbf{e}}_2$, a quarter turn counterclockwise.

# %%
figures.turn(output_number=output_number)

# %% [markdown]
# ## Plot the table
#
# Put the turned output at the tip of its input, with vector addition. The point
# $p(\vec{\mathbf{x}})$:

# %%
plotted: Vector = x + f(x).rotate_90_degrees()
plotted

# %% [markdown]
# It is the pair $(x_1, m * x_1 + b_1)$ on graph paper: $x_1$ steps along
# $\vec{\mathbf{e}}_1$, $m * x_1 + b_1$ steps along $\vec{\mathbf{e}}_2$. The check,
# against the point written out directly:

# %%
graph_paper_point: Vector = x + G.from_real(m * x_1 + b_1) * e_2
graph_paper_point

# %% [markdown]
# They are equal:

# %%
show_equal(
    r"\text{the plotted point}",
    plotted,
    graph_paper_point,
    r"\text{the graph paper's point}",
)

# %% [markdown]
# At the row $x = 2$:

# %%
at_values(plotted, [*values, (x_1, 2)])

# %% [markdown]
# Drawn for that one row: the input in black along $\vec{\mathbf{e}}_1$, the turned
# output in purple from its tip, and the purple dot at the point.

# %%
figures.point(output_number=output_number)

# %% [markdown]
# Now every row of the table, $x = -5$ to $x = 5$. The purple dots are the graph of
# $y = m * x + b$ that you plotted by hand, drawn here as inputs plus turned outputs.
# No head-tilting is needed: the quarter turn did it.

# %%
figures.graph(inputs=inputs, outputs=outputs)

# %% [markdown]
# ## The other way
#
# The direction of the turn matters. Turned clockwise instead, the output points along
# $-\vec{\mathbf{e}}_2$, so the graph comes out upside down:

# %%
plotted_clockwise: Vector = x - f(x).rotate_90_degrees()
plotted_clockwise

# %% [markdown]
# Drawn for the whole table, each turned output pointing down from its input:

# %%
figures.mirror(inputs=inputs, outputs=outputs)

# %% [markdown]
# ## A table that is not a line
#
# Nothing above used $m * \vec{\mathbf{x}} + \vec{\mathbf{b}}$. The same four steps for
# $f(\vec{\mathbf{x}}) = x_1 * \vec{\mathbf{x}}$, the parabola
# you plotted next as a child: the input, the output along $\vec{\mathbf{e}}_1$, the
# turn, the plot.


# %%
def square(vector: Vector) -> Vector:
    """The vector whose number along ``e_1`` is the square of ``vector``'s."""
    number: Real = vector.coefficient(e_1)
    return G.from_real(number * number) * e_1


square(x)

# %% [markdown]
# Turned a quarter turn and put at the tip of the input:

# %%
parabola_point: Vector = x + square(x).rotate_90_degrees()
parabola_point

# %% [markdown]
# It is $x_1 * \vec{\mathbf{e}}_1 + x_1 * x_1 * \vec{\mathbf{e}}_2$. The table for
# $x_1 = -3$ to $x_1 = 3$, drawn:

# %%
figures.parabola()

# %% [markdown]
# ## The same turn, as a product
#
# The next page, *The Geometric Product*, writes the quarter turn as a multiplication on
# the right by $\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2$. The plotted point in that form
# is the same point:

# %%
i: Versor = e_1 * e_2
show_equal(
    r"\vec{\mathbf{x}} + R_{\pi/2}(f(\vec{\mathbf{x}}))",
    plotted,
    x + f(x) * i,
    r"\vec{\mathbf{x}} + f(\vec{\mathbf{x}}) * (\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2)",
)
