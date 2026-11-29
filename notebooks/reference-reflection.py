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
# # Reference: Reflection
#
# Reflecting $A$ in a blade $B$ keeps the part of $A$ that lies in $B$ and turns the
# part that sticks out of it around. In every dimension:
#
# $$
# \operatorname{ref}_{B}(A)
#   = \operatorname{proj}_{B}(A) - \operatorname{rej}_{B}(A)
# $$
#
# In gacalc it is `A.reflected_across(B)`.
#
# This page is for looking things up. For each kind of $A$ and $B$ it gives the formula,
# the gacalc call, the coordinates that call computes, and a figure. The pages that
# teach reflection are listed at the end.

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
    dashed_arrow,
    hidden_axes,
    line,
    plane_grid,
    point,
    right_angle,
    scene_3d,
)
from gacalc.nbdisplay import at_values, show_difference

# %% [markdown]
# ## The plane
#
# ### A vector in the line of a vector
#
# $$
# \operatorname{ref}_{\vec{\mathbf{b}}}(\vec{\mathbf{a}})
#   = \vec{\mathbf{b}} * \vec{\mathbf{a}} * \vec{\mathbf{b}}^{-1}
# $$
#
# The vector to reflect, $\vec{\mathbf{a}}$:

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
# and the vector whose line is the mirror, $\vec{\mathbf{b}}$:

# %%
b

# %% [markdown]
# The reflection, in coordinates:

# %%
reflection: g2.Vector = a.reflected_across(b).simplified()
reflection

# %% [markdown]
# It is twice the projection of $\vec{\mathbf{a}}$ onto $\vec{\mathbf{b}}$, minus
# $\vec{\mathbf{a}}$:
# $\frac{2 * (a_1 * b_1 + a_2 * b_2)}{b_1^2 + b_2^2} * \vec{\mathbf{b}}
# - \vec{\mathbf{a}}$. The difference between the two:

# %%
show_difference(
    reflection,
    g2.Scalar(2 * (a_1 * b_1 + a_2 * b_2) / (b_1**2 + b_2**2)) * b - a,
)

# %% [markdown]
# It is also the product $\vec{\mathbf{b}} * \vec{\mathbf{a}} *
# \vec{\mathbf{b}}^{-1}$. The difference:

# %%
show_difference(reflection, (b * a * b.inverse()).simplified())

# %% [markdown]
# The values used to draw the figure. Change them and rerun.

# %%
values_plane: list[tuple[sympy.Symbol, Real]] = [
    (a_1, 0.5),
    (a_2, 1.75),
    (b_1, 2),
    (b_2, 1),
]

# %% [markdown]
# Drawn at those values: the line of $\vec{\mathbf{b}}$ is the mirror, and the
# reflection is in blue. The dashed line from $\vec{\mathbf{a}}$ to its reflection
# crosses the mirror at a right angle, at the projection of $\vec{\mathbf{a}}$.

# %% tags=["remove-input"]
P_A: Point = point(coordinates=list(at_values(a, values_plane)))
P_B: Point = point(coordinates=list(at_values(b, values_plane)))
P_REFLECTION: Point = point(coordinates=list(at_values(reflection, values_plane)))
P_FOOT: Point = 0.5 * (P_A + P_REFLECTION)
fig_plane: PendingFigure
with scene_around(points=[P_A, P_B, P_REFLECTION, -0.3 * P_B]) as fig_plane:
    line(tail=-0.3 * P_B, head=1.2 * P_B)
    arrow(head=P_B, color=BLACK, text=r"$\vec{\mathbf{b}}$", align=LabelPos.b)
    arrow(head=P_A, color=BLACK, text=r"$\vec{\mathbf{a}}$")
    arrow(
        head=P_REFLECTION,
        color=BLUE,
        text=r"$\operatorname{ref}_{\vec{\mathbf{b}}}(\vec{\mathbf{a}})$",
    )
    dashed_arrow(tail=P_A, head=P_REFLECTION)
    right_angle(corner=P_FOOT, toward_a=P_B, toward_b=P_A - P_FOOT)
fig_plane

# %% [markdown]
# ## Space
#
# ### A vector in the line of a vector
#
# The formula is the plane's:
#
# $$
# \operatorname{ref}_{\vec{\mathbf{p}}}(\vec{\mathbf{w}})
#   = \vec{\mathbf{p}} * \vec{\mathbf{w}} * \vec{\mathbf{p}}^{-1}
#   = \frac{2 * (\vec{\mathbf{w}} \cdot \vec{\mathbf{p}})}{|\vec{\mathbf{p}}|^2}
#     * \vec{\mathbf{p}} - \vec{\mathbf{w}}
# $$
#
# The vector to reflect, $\vec{\mathbf{w}}$:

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
w

# %% [markdown]
# Its reflection in the line of $\vec{\mathbf{p}}$, compared with twice the projection
# minus $\vec{\mathbf{w}}$. The difference:

# %%
show_difference(
    w.reflected_across(p).simplified(),
    (g3.Scalar(2) * w.projected_onto(p) - w).simplified(),
)

# %% [markdown]
# ### A vector in a coordinate plane
#
# A plane through the origin is a bivector $B$, and reflecting in it is
#
# $$
# \operatorname{ref}_{B}(\vec{\mathbf{w}}) = -B * \vec{\mathbf{w}} * B^{-1}
# $$
#
# In the plane of $\vec{\mathbf{e}}_1$ and $\vec{\mathbf{e}}_2$, which gacalc names
# `e_12`, the reflection changes the sign of the third coordinate:

# %%
w.reflected_across(g3.e_12)

# %% [markdown]
# ### A vector in any plane
#
# The plane of $\vec{\mathbf{p}}$ and $\vec{\mathbf{q}}$ is
# $B = \vec{\mathbf{p}} \wedge \vec{\mathbf{q}}$. With every coordinate a symbol the
# reflection's coordinates fill many lines, so they are not printed here. The call is
# `w.reflected_across(B)`; the difference between it and the projection onto the plane
# minus the rejection from it:

# %%
B: g3.Bivector = (p ^ q).simplified()
reflection_in_plane: g3.Vector = w.reflected_across(B).simplified()
show_difference(
    reflection_in_plane,
    (w.projected_onto(B) - w.rejected_away_from(B)).simplified(),
)

# %% [markdown]
# The values used to draw the figure. Change them and rerun.

# %%
values_space: list[tuple[sympy.Symbol, Real]] = [
    (p_1, 1),
    (p_2, 0.5),
    (p_3, 0),
    (q_1, 0),
    (q_2, 1),
    (q_3, 0.5),
    (w_1, 1.25),
    (w_2, 1),
    (w_3, 1.5),
]
LOWER_LEFT: Point = Point(x=-3.2, y=-2.2)
UPPER_RIGHT: Point = Point(x=4.6, y=3.4)

# %% [markdown]
# Drawn at those values: the plane is the mirror, ruled with a line at every whole step
# of $\vec{\mathbf{p}}$ and of $\vec{\mathbf{q}}$. The reflection is in blue, dashed
# because it is behind the plane, as far behind as $\vec{\mathbf{w}}$ is in front. The
# thin line from $\vec{\mathbf{w}}$ to its reflection passes straight through the
# plane.

# %% tags=["remove-input"]
P_P: Point = point(coordinates=list(at_values(p, values_space)))
P_Q: Point = point(coordinates=list(at_values(q, values_space)))
P_W: Point = point(coordinates=list(at_values(w, values_space)))
P_MIRRORED: Point = point(
    coordinates=list(at_values(reflection_in_plane, values_space))
)
fig_space: PendingFigure
with scene_3d(lower_left=LOWER_LEFT, upper_right=UPPER_RIGHT) as fig_space:
    plane_grid(a=P_P, b=P_Q)
    hidden_axes()
    dashed_arrow(
        tail=Point(x=0, y=0, z=0),
        head=P_MIRRORED,
        color=BLUE,
        text=r"$\operatorname{ref}_{B}(\vec{\mathbf{w}})$",
        offset=Point(x=8, y=-6),
        align=LabelPos.br,
    )
    line(tail=P_W, head=P_MIRRORED, color=BLUE, width=0.6)
    arrow(
        head=P_P,
        text=r"$\vec{\mathbf{p}}$",
        offset=Point(x=4, y=-6),
        align=LabelPos.b,
    )
    arrow(
        head=P_Q,
        text=r"$\vec{\mathbf{q}}$",
        offset=Point(x=-6, y=4),
        align=LabelPos.l,
    )
    arrow(head=P_W, text=r"$\vec{\mathbf{w}}$")
fig_space

# %% [markdown]
# ## Taught in
#
# - The plane: {doc}`../reflection`, equations {eq}`eq-reflect-vector` and
#   {eq}`eq-reflect-sandwich`.
# - Space: {doc}`../reflection-3d`, equation {eq}`eq-reflect-plane`.
