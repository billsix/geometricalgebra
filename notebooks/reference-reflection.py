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
# \operatorname{ref}(A; B)
#   = \operatorname{proj}(A; B) - \operatorname{rej}(A; B)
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
from gacalc.nbdisplay import at_values, values_for

# %% [markdown]
# ## The plane
#
# ### A vector in the line of a vector
#
# $$
# \operatorname{ref}(\vec{\mathbf{x}}; \vec{\mathbf{a}})
#   = \vec{\mathbf{a}} * \vec{\mathbf{x}} * \vec{\mathbf{a}}^{-1}
# $$
#
# The vector to reflect, $\vec{\mathbf{x}}$:

# %%
x_1: sympy.Symbol
x_2: sympy.Symbol
a_1: sympy.Symbol
a_2: sympy.Symbol
x_1, x_2, a_1, a_2 = sympy.symbols("x_1 x_2 a_1 a_2", real=True)
x: g2.Vector = g2.G.from_real(x_1) * g2.e_1 + g2.G.from_real(x_2) * g2.e_2
a: g2.Vector = g2.G.from_real(a_1) * g2.e_1 + g2.G.from_real(a_2) * g2.e_2
x

# %% [markdown]
# and the vector whose line is the mirror, $\vec{\mathbf{a}}$:

# %%
a

# %% [markdown]
# The reflection, in coordinates:

# %%
reflection: g2.Vector = x.reflected_across(a).simplified()
reflection

# %% [markdown]
# It is twice the projection of $\vec{\mathbf{x}}$ onto $\vec{\mathbf{a}}$, minus
# $\vec{\mathbf{x}}$:
# $\frac{2 * (x_1 * a_1 + x_2 * a_2)}{a_1^2 + a_2^2} * \vec{\mathbf{a}} - \vec{\mathbf{x}}$.
# Proof: `reflectVec_eq` in `proofs/GacalcProofs/Reflect.lean`.

# %% [markdown]
# It is also the product $\vec{\mathbf{a}} * \vec{\mathbf{x}} * \vec{\mathbf{a}}^{-1}$.
# Proof: `reflectVec_eq_sandwich` in `proofs/GacalcProofs/Reflect.lean`.

# %% [markdown]
# The values used to draw the figure. Change them and rerun.

# %%
values_plane: list[tuple[sympy.Symbol, Real]] = [
    (x_1, 0.5),
    (x_2, 1.75),
    (a_1, 2),
    (a_2, 1),
]

# %% [markdown]
# Drawn at those values: the line of $\vec{\mathbf{a}}$ is the mirror, and the
# reflection is in blue. The dashed line from $\vec{\mathbf{x}}$ to its reflection
# crosses the mirror at a right angle, at the projection of $\vec{\mathbf{x}}$.

# %% tags=["remove-input"]
P_X: Point = point(coordinates=list(at_values(x, values_plane)))
P_A: Point = point(coordinates=list(at_values(a, values_plane)))
P_REFLECTION: Point = point(coordinates=list(at_values(reflection, values_plane)))
P_FOOT: Point = 0.5 * (P_X + P_REFLECTION)
fig_plane: PendingFigure
with scene_around(
    points=[P_X, P_A, P_REFLECTION, -0.3 * P_A],
    unit_circle=True,
) as fig_plane:
    line(tail=-0.3 * P_A, head=1.2 * P_A)
    arrow(head=P_A, color=BLACK, text=r"$\vec{\mathbf{a}}$", align=LabelPos.b)
    arrow(head=P_X, color=BLACK, text=r"$\vec{\mathbf{x}}$")
    arrow(
        head=P_REFLECTION,
        color=BLUE,
        text=r"$\operatorname{ref}(\vec{\mathbf{x}}; \vec{\mathbf{a}})$",
    )
    dashed_arrow(tail=P_X, head=P_REFLECTION)
    right_angle(corner=P_FOOT, toward_a=P_A, toward_b=P_X - P_FOOT)
fig_plane

# %% [markdown]
# ## Space
#
# ### A vector in the line of a vector
#
# The formula is the plane's:
#
# $$
# \operatorname{ref}(\vec{\mathbf{x}}; \vec{\mathbf{p}})
#   = \vec{\mathbf{p}} * \vec{\mathbf{x}} * \vec{\mathbf{p}}^{-1}
#   = \frac{2 * (\vec{\mathbf{x}} \cdot \vec{\mathbf{p}})}{|\vec{\mathbf{p}}|^2}
#     * \vec{\mathbf{p}} - \vec{\mathbf{x}}
# $$
#
# The vector to reflect, $\vec{\mathbf{x}}$:

# %%
p: g3.Vector = g3.G.symbolic_vector(prefix="p")
q: g3.Vector = g3.G.symbolic_vector(prefix="q")
x_space: g3.Vector = g3.G.symbolic_vector(prefix="x")
x_space

# %% [markdown]
# Its reflection in the line of $\vec{\mathbf{p}}$ is twice the projection minus
# $\vec{\mathbf{x}}$. Proof: `reflectVec_eq` in `proofs/GacalcProofs/Reflect.lean`.

# %%
x_space.reflected_across(p).simplified()

# %% [markdown]
# ### A vector in a coordinate plane
#
# A plane through the origin is a bivector $B$, and reflecting in it is
#
# $$
# \operatorname{ref}(\vec{\mathbf{x}}; B) = -B * \vec{\mathbf{x}} * B^{-1}
# $$
#
# In the plane of $\vec{\mathbf{e}}_1$ and $\vec{\mathbf{e}}_2$, which gacalc names
# `e_12`, the reflection changes the sign of the third coordinate:

# %%
x_space.reflected_across(g3.e_12)

# %% [markdown]
# ### A vector in any plane
#
# The plane of $\vec{\mathbf{p}}$ and $\vec{\mathbf{q}}$ is
# $B = \vec{\mathbf{p}} \wedge \vec{\mathbf{q}}$. With every coordinate a symbol the
# reflection's coordinates fill many lines, so they are not printed here. The call is
# `w.reflected_across(B)`. It is the projection onto the plane minus the rejection from
# it, which is how the Lean proofs define it: `reflectPlane` in
# `proofs/GacalcProofs/Reflect.lean`.

# %%
B: g3.Bivector = (p ^ q).simplified()
reflection_in_plane: g3.Vector = x_space.reflected_across(B).simplified()

# %% [markdown]
# The values used to draw the figure. Change them and rerun.

# %%
values_space: list[tuple[sympy.Symbol, Real]] = [
    *values_for(p, [1, 0.5, 0]),
    *values_for(q, [0, 1, 0.5]),
    *values_for(x_space, [1.25, 1, 1.5]),
]
LOWER_LEFT: Point = Point(x=-3.2, y=-2.2)
UPPER_RIGHT: Point = Point(x=4.6, y=3.4)

# %% [markdown]
# Drawn at those values: the plane is the mirror, ruled with a line at every whole step
# of $\vec{\mathbf{p}}$ and of $\vec{\mathbf{q}}$. The reflection is in blue, dashed
# because it is behind the plane, as far behind as $\vec{\mathbf{x}}$ is in front. The
# thin line from $\vec{\mathbf{x}}$ to its reflection passes straight through the
# plane.

# %% tags=["remove-input"]
P_P: Point = point(coordinates=list(at_values(p, values_space)))
P_Q: Point = point(coordinates=list(at_values(q, values_space)))
P_X_SPACE: Point = point(coordinates=list(at_values(x_space, values_space)))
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
        text=r"$\operatorname{ref}(\vec{\mathbf{x}}; B)$",
        offset=Point(x=8, y=-6),
        align=LabelPos.br,
    )
    line(tail=P_X_SPACE, head=P_MIRRORED, color=BLUE, width=0.6)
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
    arrow(head=P_X_SPACE, text=r"$\vec{\mathbf{x}}$")
fig_space

# %% [markdown]
# ## Taught in
#
# - The plane: {doc}`../reflection`, equations {eq}`eq-reflect-vector` and
#   {eq}`eq-reflect-sandwich`.
# - Space: {doc}`../reflection-3d`, equation {eq}`eq-reflect-plane`.
