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
# # Vector Addition — calculations
#
# You already know that $3 + 5 = 5 + 3$. The chapter's pictures say that
# $\vec{\mathbf{a}} + \vec{\mathbf{b}}$ and $\vec{\mathbf{b}} + \vec{\mathbf{a}}$ land
# on the same corner of the parallelogram. Here is the same fact in coordinates: adding
# two vectors adds their coordinates, and each coordinate is a sum of two ordinary
# numbers, which gives the same answer in either order. The coordinates are left as
# symbols, so every result holds for every $\vec{\mathbf{a}}$ and $\vec{\mathbf{b}}$.
# Numbers appear only to draw the figures. Each equality here is read off two results
# shown one above the other, and said in the sentence under them.

# %%
import sympy

from gacalc.base import Real
from gacalc.epixscene.figures import vector_addition as figures
from gacalc.functions import InvertibleFunction
from gacalc.g2 import G, Vector, e_1, e_2
from gacalc.nbdisplay import at_values, values_for
from gacalc.transforms import translate

# %% [markdown]
# ## The vectors
#
# $\vec{\mathbf{a}}$ and $\vec{\mathbf{b}}$, every coordinate a symbol:

# %%
a: Vector = G.symbolic_vector(prefix="a")
a

# %% [markdown]
# and $\vec{\mathbf{b}}$:

# %%
b: Vector = G.symbolic_vector(prefix="b")
b

# %% [markdown]
# The values used to draw the figures. Change them and rerun.

# %%
values: list[tuple[sympy.Symbol, Real]] = [
    *values_for(a, [2, 1]),
    *values_for(b, [1, 2]),
]

# %% [markdown]
# ## $\vec{\mathbf{a}} + \vec{\mathbf{b}} = \vec{\mathbf{b}} + \vec{\mathbf{a}}$
#
# Before running the next two cells, predict each coordinate of
# $\vec{\mathbf{a}} + \vec{\mathbf{b}}$ and of $\vec{\mathbf{b}} + \vec{\mathbf{a}}$.
# $\vec{\mathbf{a}} + \vec{\mathbf{b}}$:

# %%
a + b

# %% [markdown]
# $\vec{\mathbf{b}} + \vec{\mathbf{a}}$:

# %%
b + a

# %% [markdown]
# Each coordinate is the same two numbers added in the other order, so the two sums are
# equal.

# %% [markdown]
# At the plot values, $\vec{\mathbf{a}} + \vec{\mathbf{b}}$:

# %%
at_values(a + b, values)

# %% [markdown]
# Drawn at the plot values:

# %%
figures.total(a=a, b=b, values=values)

# %% [markdown]
# ## Subtraction
#
# The chapter's second pair of pictures: $\vec{\mathbf{a}} - \vec{\mathbf{b}}$ is what
# you add to $\vec{\mathbf{b}}$ to get back $\vec{\mathbf{a}}$.
# $\vec{\mathbf{a}} - \vec{\mathbf{b}}$:

# %%
a - b

# %% [markdown]
# $(\vec{\mathbf{a}} - \vec{\mathbf{b}}) + \vec{\mathbf{b}}$:

# %%
(a - b) + b

# %% [markdown]
# Subtracting $\vec{\mathbf{b}}$ and adding it back gives $\vec{\mathbf{a}}$ again.

# %% [markdown]
# It is the same as adding the opposite. $\vec{\mathbf{a}} + (-\vec{\mathbf{b}})$:

# %%
a + (-b)

# %% [markdown]
# At the plot values, $\vec{\mathbf{a}} - \vec{\mathbf{b}}$:

# %%
at_values(a - b, values)

# %% [markdown]
# Drawn at the plot values:

# %%
figures.difference(a=a, b=b, values=values)

# %% [markdown]
# ## Translate: adding the same vector to everything
#
# Fix $\vec{\mathbf{b}}$ and let the other input vary, and $+$ becomes a one-input
# machine, `translate(b=b)`: feed it any point $\vec{\mathbf{x}}$, get
# $\vec{\mathbf{x}} + \vec{\mathbf{b}}$. This is **partial binding**: one of the two
# blanks of $+$ filled in. It moves every point the same way, so applying it to the
# whole plane slides the graph paper by $\vec{\mathbf{b}}$.

# %%
t: InvertibleFunction[Vector] = translate(b=b)
t

# %% [markdown]
# Applied to $\vec{\mathbf{a}}$, it gives the one-off sum:

# %%
t(a)

# %% [markdown]
# It moves every point by the same $\vec{\mathbf{b}}$. $\vec{\mathbf{e}}_1$ goes to:

# %%
t(1 * e_1)

# %% [markdown]
# and $\vec{\mathbf{e}}_2$ to:

# %%
t(1 * e_2)

# %% [markdown]
# A whole sheet of graph paper, a 3 by 3 lattice of points, each slid by
# $\vec{\mathbf{b}}$ at the plot values. (No separate check is needed:
# $\vec{\mathbf{a}}$ above is symbolic, so
# $t(\vec{\mathbf{a}}) = \vec{\mathbf{a}} + \vec{\mathbf{b}}$ already covers every
# point.)

# %%
figures.lattice(b=b, values=values)

# %% [markdown]
# Its **inverse** is `translate(b=-b)`: sliding the paper back undoes the slide.
# $T_{\vec{\mathbf{b}}}^{-1}(T_{\vec{\mathbf{b}}}(\vec{\mathbf{a}}))$:

# %%
t.inverse(t(a))

# %% [markdown]
# The inverse undoes the slide, so it gives back $\vec{\mathbf{a}}$.

# %% [markdown]
# `t.at(0.5)` is the paper slid half way.
# $T_{0.5 * \vec{\mathbf{b}}}(\vec{\mathbf{a}})$:

# %%
t.at(0.5)(a)

# %% [markdown]
# $\vec{\mathbf{a}} + 0.5 * \vec{\mathbf{b}}$:

# %%
a + b * 0.5

# %% [markdown]
# It is the same point.
