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
# # How this book writes functions — calculations
#
# Companion to *How This Book Writes Functions*. A function is a machine: the input
# $x$ goes in, the output $y$ comes out. What is left of the semicolon varies, and what
# is right of it is held still. This notebook runs the machines of that page.

# %%
import sympy

from gacalc.functions import InvertibleFunction, inverse
from gacalc.g1 import G, Vector, e_1
from gacalc.nbdisplay import show_difference
from gacalc.transforms import translate, uniform_scale

# %% [markdown]
# ## What varies, and what is held still?
#
# $y = f(x; m, b) = m * x + b$. The input and the two constants, as symbols:

# %%
x: sympy.Symbol
m: sympy.Symbol
b: sympy.Symbol
x, m, b = sympy.symbols("x m b", real=True)
y: sympy.Expr = m * x + b
y

# %% [markdown]
# Choose the constants, and one line is left. $f(x; 2, 1)$:

# %%
line: sympy.Expr = y.subs({m: 2, b: 1})
line

# %% [markdown]
# Other constants make another line. $f(x; 3, 1)$:

# %%
y.subs({m: 3, b: 1})

# %% [markdown]
# Let $x = 4$. Predict $f(x; 2, 1)$ before running the cell.

# %%
line.subs(x, 4)

# %% [markdown]
# ## An empty box
#
# "Add 3" is $\Box + 3$, and "double it" is $2 * \Box$. In code a machine with an
# unnamed input is one of gacalc's functions. The numbers here are arrows on a number
# line, so "add 3" slides by three steps:

# %%
add_3: InvertibleFunction[Vector] = translate(b=3 * e_1)
double: InvertibleFunction[Vector] = uniform_scale(m=2)
five: Vector = 5 * e_1
add_3(five)

# %% [markdown]
# ## One machine after another
#
# $(\Box + 3) \circ (2 * \Box)$ doubles, then adds 3. Read it right to left. Let the
# input be $5$ steps:

# %%
double_then_add: InvertibleFunction[Vector] = add_3 @ double
double_then_add(five)

# %% [markdown]
# The other order, $(2 * \Box) \circ (\Box + 3)$, adds 3, then doubles. Predict it
# first:

# %%
add_then_double: InvertibleFunction[Vector] = double @ add_3
add_then_double(five)

# %% [markdown]
# The order matters. And $m * x + b$ is itself two machines,
# $f(\Box; m, b) = (\Box + b) \circ (m * \Box)$. For any input on the line,
# $\vec{\mathbf{x}} = x * \vec{\mathbf{e}}_1$, the composition gives

# %%
f: InvertibleFunction[Vector] = translate(b=G.from_real(b) * e_1) @ uniform_scale(m=m)
f(G.from_real(x) * e_1)

# %% [markdown]
# Its difference from $m * x + b$ steps:

# %%
show_difference(f(G.from_real(x) * e_1), G.from_real(y) * e_1)

# %% [markdown]
# ## Undoing
#
# "Subtract 3" undoes "add 3": $(\Box + 3)^{-1} = \Box - 3$.

# %%
inverse(add_3)(add_3(five))
