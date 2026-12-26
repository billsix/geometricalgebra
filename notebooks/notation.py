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
# # How this book writes functions — calculations
#
# Companion to *How This Book Writes Functions*. A function is a machine: the input
# $x$ goes in, the output $y$ comes out. A constant is written as a subscript on the
# machine's name and held still. This notebook runs the machines of that page.

# %%
import sympy

from gacalc.functions import InvertibleFunction, inverse
from gacalc.g1 import G, Vector, e_1
from gacalc.nbdisplay import (
    show_equal,
)
from gacalc.transforms import translate, uniform_scale

# %% [markdown]
# ## What varies, and what is held still?
#
# $y = f(x) = m * x + b$. The input and the two constants, as symbols:

# %%
x: sympy.Symbol
m: sympy.Symbol
b: sympy.Symbol
x, m, b = sympy.symbols("x m b", real=True)
y: sympy.Expr = m * x + b
y

# %% [markdown]
# Choose the constants, $m = 2$ and $b = 1$, and one line is left:

# %%
line: sympy.Expr = y.subs({m: 2, b: 1})
line

# %% [markdown]
# Other constants, $m = 3$ and $b = 1$, make another line:

# %%
y.subs({m: 3, b: 1})

# %% [markdown]
# Let $x = 4$. Predict $f(x)$ before running the cell.

# %%
line.subs(x, 4)

# %% [markdown]
# ## Machines with their constants in the subscript
#
# "Add 3" is $T_3$, and "double it" is $S_2$. In code each machine is one of gacalc's
# functions, with its constant passed by name. The numbers here are arrows on a number
# line, so "add 3" slides by three steps:

# %%
add_3: InvertibleFunction[Vector] = translate(b=3 * e_1)
double: InvertibleFunction[Vector] = uniform_scale(m=2)
five: Vector = 5 * e_1
add_3(five)

# %% [markdown]
# ## One machine after another
#
# $T_3 \circ S_2$ doubles, then adds 3. Read it right to left. Let the input be $5$
# steps:

# %%
double_then_add: InvertibleFunction[Vector] = add_3 @ double
double_then_add(five)

# %% [markdown]
# The other order, $S_2 \circ T_3$, adds 3, then doubles. Predict it first:

# %%
add_then_double: InvertibleFunction[Vector] = double @ add_3
add_then_double(five)

# %% [markdown]
# The order matters. And $m * x + b$ is itself two machines,
# $f = T_b \circ S_m$. For any input on the line,
# $\vec{\mathbf{x}} = x * \vec{\mathbf{e}}_1$, the composition gives

# %%
f: InvertibleFunction[Vector] = translate(b=G.from_real(b) * e_1) @ uniform_scale(m=m)
f(G.from_real(x) * e_1)

# %% [markdown]
# It equals $m * x + b$ steps:

# %%
show_equal(
    r"f(x * \vec{\mathbf{e}}_1)",
    f(G.from_real(x) * e_1),
    G.from_real(y) * e_1,
    r"y * \vec{\mathbf{e}}_1",
)

# %% [markdown]
# ## Undoing
#
# "Subtract 3" undoes "add 3": $T_3^{-1} = T_{-3}$.

# %%
inverse(add_3)(add_3(five))
