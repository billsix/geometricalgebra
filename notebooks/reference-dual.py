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
# # Reference: The Dual
#
# The dual of a multivector is what is left of the whole space when it is taken out: in
# space, the dual of a plane is the vector perpendicular to it, and the dual of a vector
# is the plane perpendicular to it. In every dimension, with $I$ the unit of area or of
# volume:
#
# $$
# A^{*} = A * I^{-1}
# $$
#
# In gacalc it is `A.dual()`.
#
# This page is for looking things up. For each kind of value in the plane and in space
# it gives the gacalc call, the coordinates that call computes, and a figure. The pages
# that teach the dual are listed at the end.

# %%
import sympy

from gacalc import g2, g3
from gacalc.base import Real
from gacalc.epixscene.bootstrap_live import BLACK, scene_around
from gacalc.epixscene.frame_scene import (
    BLUE,
    LabelPos,
    PendingFigure,
    Point,
    arrow,
    hidden_axes,
    plane_grid,
    point,
    right_angle,
    scene_3d,
)
from gacalc.nbdisplay import at_values, show_difference

# %% [markdown]
# ## The plane
#
# The unit of area is $I = 1 * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2$, which gacalc
# prints as $\mathbf{e}_{12}$. It squares to $-1$, so its inverse is its negative:

# %%
g2.e_12.inverse()

# %% [markdown]
# ### A vector
#
# The vector $\vec{\mathbf{a}}$:

# %%
a_1: sympy.Symbol
a_2: sympy.Symbol
b_1: sympy.Symbol
b_2: sympy.Symbol
a_1, a_2, b_1, b_2 = sympy.symbols("a_1 a_2 b_1 b_2", real=True)
a: g2.Vector = g2.Scalar(a_1) * g2.e_1 + g2.Scalar(a_2) * g2.e_2
b: g2.Vector = g2.Scalar(b_1) * g2.e_1 + g2.Scalar(b_2) * g2.e_2
a

# %% [markdown]
# Its dual is a vector too, $\vec{\mathbf{a}}$ turned a quarter turn clockwise:

# %%
a.dual()

# %% [markdown]
# That is $\vec{\mathbf{a}} * I^{-1}$. The difference between the two:

# %%
show_difference(a.dual(), a * g2.e_12.inverse())

# %% [markdown]
# ### A bivector
#
# The dual of the bivector $B = \vec{\mathbf{a}} \wedge \vec{\mathbf{b}}$ is a plain
# number, the signed area:

# %%
B: g2.Bivector = a ^ b
B.dual()

# %% [markdown]
# ### A plain number
#
# The dual of a plain number $m$ is a bivector:

# %%
m: sympy.Symbol = sympy.Symbol("m", real=True)
g2.Scalar(m).dual()

# %% [markdown]
# The values used to draw the figure. Change them and rerun.

# %%
values_plane: list[tuple[sympy.Symbol, Real]] = [(a_1, 1.5), (a_2, 1)]

# %% [markdown]
# Drawn at those values: $\vec{\mathbf{a}}$ and its dual, in blue, a quarter turn
# clockwise from it and the same length.

# %% tags=["remove-input"]
P_A: Point = point(coordinates=list(at_values(a, values_plane)))
P_DUAL: Point = point(coordinates=list(at_values(a.dual(), values_plane)))
fig_plane: PendingFigure
with scene_around(points=[P_A, P_DUAL]) as fig_plane:
    arrow(head=P_A, color=BLACK, text=r"$\vec{\mathbf{a}}$")
    arrow(head=P_DUAL, color=BLUE, text=r"$\vec{\mathbf{a}}^{*}$")
    right_angle(corner=Point(x=0, y=0), toward_a=P_A, toward_b=P_DUAL)
fig_plane

# %% [markdown]
# ## Space
#
# The unit of volume is
# $I = 1 * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2 * \vec{\mathbf{e}}_3$, which gacalc
# prints as $\mathbf{e}_{123}$. Its inverse is its negative too:

# %%
g3.e_123.inverse()

# %% [markdown]
# ### A vector
#
# The vector $\vec{\mathbf{p}}$:

# %%
p_1: sympy.Symbol
p_2: sympy.Symbol
p_3: sympy.Symbol
q_1: sympy.Symbol
q_2: sympy.Symbol
q_3: sympy.Symbol
w_1: sympy.Symbol
w_2: sympy.Symbol
w_3: sympy.Symbol
p_1, p_2, p_3, q_1, q_2, q_3 = sympy.symbols("p_1 p_2 p_3 q_1 q_2 q_3", real=True)
w_1, w_2, w_3 = sympy.symbols("w_1 w_2 w_3", real=True)
p: g3.Vector = (
    g3.Scalar(p_1) * g3.e_1 + g3.Scalar(p_2) * g3.e_2 + g3.Scalar(p_3) * g3.e_3
)
q: g3.Vector = (
    g3.Scalar(q_1) * g3.e_1 + g3.Scalar(q_2) * g3.e_2 + g3.Scalar(q_3) * g3.e_3
)
w: g3.Vector = (
    g3.Scalar(w_1) * g3.e_1 + g3.Scalar(w_2) * g3.e_2 + g3.Scalar(w_3) * g3.e_3
)
p

# %% [markdown]
# Its dual is a bivector, the plane perpendicular to it. Each coordinate of the vector
# moves to the coordinate plane that does not contain its axis:

# %%
p.dual()

# %% [markdown]
# ### A bivector
#
# The dual of the bivector $B = \vec{\mathbf{p}} \wedge \vec{\mathbf{q}}$ is a vector,
# perpendicular to its plane:

# %%
B_space: g3.Bivector = p ^ q
B_space.dual()

# %% [markdown]
# That vector is the cross product
# $\vec{\mathbf{p}} \times \vec{\mathbf{q}}$. The difference between the two:

# %%
show_difference(B_space.dual(), p.cross(q))

# %% [markdown]
# ### A trivector
#
# The dual of the trivector $V = \vec{\mathbf{p}} \wedge \vec{\mathbf{q}} \wedge
# \vec{\mathbf{w}}$ is a plain number, the signed volume
# $\det(\vec{\mathbf{p}}, \vec{\mathbf{q}}, \vec{\mathbf{w}})$:

# %%
V: g3.Trivector = (p ^ q ^ w).simplified()
V.dual()

# %% [markdown]
# The values used to draw the figure. Change them and rerun.

# %%
values_space: list[tuple[sympy.Symbol, Real]] = [
    (p_1, 1.5),
    (p_2, 0),
    (p_3, 0.5),
    (q_1, 0),
    (q_2, 1.5),
    (q_3, 0.5),
]
LOWER_LEFT: Point = Point(x=-3.2, y=-2.2)
UPPER_RIGHT: Point = Point(x=4.6, y=3.4)

# %% [markdown]
# Drawn at those values: the plane of $B = \vec{\mathbf{p}} \wedge \vec{\mathbf{q}}$,
# and its dual in blue, the vector standing straight out of it.

# %% tags=["remove-input"]
P_P: Point = point(coordinates=list(at_values(p, values_space)))
P_Q: Point = point(coordinates=list(at_values(q, values_space)))
P_NORMAL: Point = point(coordinates=list(at_values(B_space.dual(), values_space)))
fig_space: PendingFigure
with scene_3d(lower_left=LOWER_LEFT, upper_right=UPPER_RIGHT) as fig_space:
    plane_grid(a=P_P, b=P_Q, extent=1)
    hidden_axes()
    arrow(
        head=P_P,
        text=r"$\vec{\mathbf{p}}$",
        offset=Point(x=4, y=-6),
        align=LabelPos.b,
    )
    arrow(head=P_Q, text=r"$\vec{\mathbf{q}}$")
    arrow(
        head=P_NORMAL,
        color=BLUE,
        text=r"$B^{*}$",
        offset=Point(x=-6, y=4),
        align=LabelPos.l,
    )
    right_angle(corner=Point(x=0, y=0, z=0), toward_a=P_P, toward_b=P_NORMAL)
fig_space

# %% [markdown]
# ## Taught in
#
# - The plane: {doc}`../dual`, equation {eq}`eq-dual`.
# - Space: {doc}`../dual-3d`, equation {eq}`eq-dual-of-plane`.
