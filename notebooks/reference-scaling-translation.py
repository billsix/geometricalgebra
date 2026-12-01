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
# # Reference: Scaling and Translation
#
# Scaling multiplies a vector by a number, and translation adds a vector to it. Together
# they are the $m * x + b$ of a line, for vectors. In every dimension:
#
# $$
# s(\vec{\mathbf{x}}; m) = m * \vec{\mathbf{x}}, \qquad
# t(\vec{\mathbf{x}}; \vec{\mathbf{b}}) = \vec{\mathbf{x}} + \vec{\mathbf{b}}
# $$
#
# In gacalc these are functions built by `uniform_scale(m=m)`,
# `scale_non_uniform(m_1, m_2)` and `translate(b=b)`, in `gacalc.transforms`. Each is
# applied by calling it, composed with `@`, and undone with `inverse`.
#
# This page is for looking things up. For the plane and for space it gives each call
# and the coordinates it computes, with a figure for the plane. The pages that teach
# scaling and translation are listed at the end.

# %%
import sympy

from gacalc import g2, g3
from gacalc.base import Real
from gacalc.epixscene.bootstrap_live import BLACK, scene_around
from gacalc.epixscene.frame_scene import (
    BLUE,
    GREEN,
    LabelPos,
    PendingFigure,
    Point,
    arrow,
    point,
)
from gacalc.functions import InvertibleFunction
from gacalc.nbdisplay import at_values, values_for
from gacalc.transforms import inverse, scale_non_uniform, translate, uniform_scale

# %% [markdown]
# ## The plane
#
# The vector to move, $\vec{\mathbf{x}}$:

# %%
x: g2.Vector = g2.G.symbolic_vector(prefix="x")
b: g2.Vector = g2.G.symbolic_vector(prefix="b")
x

# %% [markdown]
# ### Uniform scale
#
# Every coordinate is multiplied by the same number $m$:

# %%
m: sympy.Symbol = sympy.Symbol("m", real=True)
scale: InvertibleFunction[g2.Vector] = uniform_scale(m=m)
scale(x)

# %% [markdown]
# ### Scale each axis
#
# Each coordinate is multiplied by its own number:

# %%
m_1: sympy.Symbol
m_2: sympy.Symbol
m_3: sympy.Symbol
m_1, m_2, m_3 = sympy.symbols("m_1 m_2 m_3", real=True)
scale_axes: InvertibleFunction[g2.Vector] = scale_non_uniform(m_1, m_2)
scale_axes(x)

# %% [markdown]
# ### Translation
#
# The vector $\vec{\mathbf{b}}$ is added:

# %%
shift: InvertibleFunction[g2.Vector] = translate(b=b)
shift(x)

# %% [markdown]
# ### Scale, then translate
#
# `@` composes two functions; the one on the right is applied first. Scaling and then
# translating is $m * \vec{\mathbf{x}} + \vec{\mathbf{b}}$:

# %%
scale_then_shift: InvertibleFunction[g2.Vector] = shift @ scale
scale_then_shift(x)

# %% [markdown]
# Its inverse undoes the translation first and then the scale,
# $(\vec{\mathbf{x}} - \vec{\mathbf{b}}) / m$:

# %%
inverse(scale_then_shift)(x)

# %% [markdown]
# The values used to draw the figure. Change them and rerun.

# %%
values_plane: list[tuple[sympy.Symbol, Real]] = [
    *values_for(x, [1, 0.5]),
    (m, 2),
    *values_for(b, [-0.5, 1.5]),
]

# %% [markdown]
# Drawn at those values: $\vec{\mathbf{x}}$; in green, $\vec{\mathbf{x}}$ scaled by $m$,
# along the same line; and in blue, $\vec{\mathbf{b}}$ added at the head of the scaled
# vector, which ends at $m * \vec{\mathbf{x}} + \vec{\mathbf{b}}$.

# %% tags=["remove-input"]
P_X: Point = point(coordinates=list(at_values(x, values_plane)))
P_SCALED: Point = point(coordinates=list(at_values(scale(x), values_plane)))
P_MOVED: Point = point(coordinates=list(at_values(scale_then_shift(x), values_plane)))
fig_plane: PendingFigure
with scene_around(points=[P_X, P_SCALED, P_MOVED]) as fig_plane:
    arrow(
        head=P_SCALED,
        color=GREEN,
        text=r"$m * \vec{\mathbf{x}}$",
        offset=Point(x=8, y=-8),
        align=LabelPos.br,
    )
    arrow(
        head=P_X,
        color=BLACK,
        text=r"$\vec{\mathbf{x}}$",
        offset=Point(x=-4, y=8),
        align=LabelPos.tl,
    )
    arrow(head=P_MOVED, tail=P_SCALED, color=BLUE, text=r"$+ \vec{\mathbf{b}}$")
fig_plane

# %% [markdown]
# ## Space
#
# The same calls work in space, with a third coordinate. The vector to move,
# $\vec{\mathbf{x}}$:

# %%
x_space: g3.Vector = g3.G.symbolic_vector(prefix="x")
c: g3.Vector = g3.G.symbolic_vector(prefix="c")
x_space

# %% [markdown]
# ### Uniform scale

# %%
scale_space: InvertibleFunction[g3.Vector] = uniform_scale(m=m)
scale_space(x_space)

# %% [markdown]
# ### Scale each axis

# %%
scale_axes_space: InvertibleFunction[g3.Vector] = scale_non_uniform(m_1, m_2, m_3)
scale_axes_space(x_space)

# %% [markdown]
# ### Translation
#
# The vector $\vec{\mathbf{c}}$ is added:

# %%
shift_space: InvertibleFunction[g3.Vector] = translate(b=c)
shift_space(x_space)

# %% [markdown]
# ## Taught in
#
# {doc}`../one-dimension`, equation {eq}`eq-mx-plus-b`; {doc}`../vector-addition`; and
# {doc}`../relative-graph-paper`.
