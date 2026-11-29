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
# S_m(\vec{\mathbf{v}}) = m * \vec{\mathbf{v}}, \qquad
# T_{\vec{\mathbf{b}}}(\vec{\mathbf{v}}) = \vec{\mathbf{v}} + \vec{\mathbf{b}}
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
from gacalc.nbdisplay import at_values
from gacalc.transforms import inverse, scale_non_uniform, translate, uniform_scale

# %% [markdown]
# ## The plane
#
# The vector to move, $\vec{\mathbf{v}}$:

# %%
v_1: sympy.Symbol
v_2: sympy.Symbol
b_1: sympy.Symbol
b_2: sympy.Symbol
v_1, v_2, b_1, b_2 = sympy.symbols("v_1 v_2 b_1 b_2", real=True)
v: g2.Vector = g2.Scalar(v_1) * g2.e_1 + g2.Scalar(v_2) * g2.e_2
b: g2.Vector = g2.Scalar(b_1) * g2.e_1 + g2.Scalar(b_2) * g2.e_2
v

# %% [markdown]
# ### Uniform scale
#
# Every coordinate is multiplied by the same number $m$:

# %%
m: sympy.Symbol = sympy.Symbol("m", real=True)
scale: InvertibleFunction[g2.Vector] = uniform_scale(m=m)
scale(v)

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
scale_axes(v)

# %% [markdown]
# ### Translation
#
# The vector $\vec{\mathbf{b}}$ is added:

# %%
shift: InvertibleFunction[g2.Vector] = translate(b=b)
shift(v)

# %% [markdown]
# ### Scale, then translate
#
# `@` composes two functions; the one on the right is applied first. Scaling and then
# translating is $m * \vec{\mathbf{v}} + \vec{\mathbf{b}}$:

# %%
scale_then_shift: InvertibleFunction[g2.Vector] = shift @ scale
scale_then_shift(v)

# %% [markdown]
# Its inverse undoes the translation first and then the scale,
# $(\vec{\mathbf{v}} - \vec{\mathbf{b}}) / m$:

# %%
inverse(scale_then_shift)(v)

# %% [markdown]
# The values used to draw the figure. Change them and rerun.

# %%
values_plane: list[tuple[sympy.Symbol, Real]] = [
    (v_1, 1),
    (v_2, 0.5),
    (m, 2),
    (b_1, -0.5),
    (b_2, 1.5),
]

# %% [markdown]
# Drawn at those values: $\vec{\mathbf{v}}$; in green, $\vec{\mathbf{v}}$ scaled by $m$,
# along the same line; and in blue, $\vec{\mathbf{b}}$ added at the head of the scaled
# vector, which ends at $m * \vec{\mathbf{v}} + \vec{\mathbf{b}}$.

# %% tags=["remove-input"]
P_V: Point = point(coordinates=list(at_values(v, values_plane)))
P_SCALED: Point = point(coordinates=list(at_values(scale(v), values_plane)))
P_MOVED: Point = point(coordinates=list(at_values(scale_then_shift(v), values_plane)))
fig_plane: PendingFigure
with scene_around(points=[P_V, P_SCALED, P_MOVED]) as fig_plane:
    arrow(
        head=P_SCALED,
        color=GREEN,
        text=r"$m * \vec{\mathbf{v}}$",
        offset=Point(x=8, y=-8),
        align=LabelPos.br,
    )
    arrow(
        head=P_V,
        color=BLACK,
        text=r"$\vec{\mathbf{v}}$",
        offset=Point(x=-4, y=8),
        align=LabelPos.tl,
    )
    arrow(head=P_MOVED, tail=P_SCALED, color=BLUE, text=r"$+ \vec{\mathbf{b}}$")
fig_plane

# %% [markdown]
# ## Space
#
# The same calls work in space, with a third coordinate. The vector to move,
# $\vec{\mathbf{w}}$:

# %%
w_1: sympy.Symbol
w_2: sympy.Symbol
w_3: sympy.Symbol
c_1: sympy.Symbol
c_2: sympy.Symbol
c_3: sympy.Symbol
w_1, w_2, w_3, c_1, c_2, c_3 = sympy.symbols("w_1 w_2 w_3 c_1 c_2 c_3", real=True)
w: g3.Vector = (
    g3.Scalar(w_1) * g3.e_1 + g3.Scalar(w_2) * g3.e_2 + g3.Scalar(w_3) * g3.e_3
)
c: g3.Vector = (
    g3.Scalar(c_1) * g3.e_1 + g3.Scalar(c_2) * g3.e_2 + g3.Scalar(c_3) * g3.e_3
)
w

# %% [markdown]
# ### Uniform scale

# %%
scale_space: InvertibleFunction[g3.Vector] = uniform_scale(m=m)
scale_space(w)

# %% [markdown]
# ### Scale each axis

# %%
scale_axes_space: InvertibleFunction[g3.Vector] = scale_non_uniform(m_1, m_2, m_3)
scale_axes_space(w)

# %% [markdown]
# ### Translation
#
# The vector $\vec{\mathbf{c}}$ is added:

# %%
shift_space: InvertibleFunction[g3.Vector] = translate(b=c)
shift_space(w)

# %% [markdown]
# ## Taught in
#
# {doc}`../one-dimension`, equation {eq}`eq-mx-plus-b`; {doc}`../vector-addition`; and
# {doc}`../relative-graph-paper`.
