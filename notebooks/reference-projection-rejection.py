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
# # Reference: Projection and Rejection
#
# The projection of $A$ onto a blade $B$ is the part of $A$ that lies in $B$; the
# rejection is the part that sticks out of it. The two parts add back to $A$. For any
# blade $B$, in every dimension:
#
# $$
# \operatorname{proj}_{B}(A) = (A \cdot B) * B^{-1}, \qquad
# \operatorname{rej}_{B}(A) = (A \wedge B) * B^{-1}
# $$
#
# In gacalc these are `A.projected_onto(B)` and `A.rejected_away_from(B)`.
#
# This page is for looking things up. For each kind of $A$ and $B$ it gives the formula,
# the gacalc call, the coordinates that call computes, and a figure. The pages that
# teach projection and rejection are listed at the end.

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
    hidden_axes,
    note,
    plane_grid,
    point,
    right_angle,
    scene_3d,
)
from gacalc.nbdisplay import at_values, show_difference

# %% [markdown]
# ## The plane
#
# ### A vector onto a vector
#
# $$
# \operatorname{proj}_{\vec{\mathbf{a}}}(\vec{\mathbf{b}})
#   = (\vec{\mathbf{b}} \cdot \vec{\mathbf{a}}) * \vec{\mathbf{a}}^{-1}, \qquad
# \operatorname{rej}_{\vec{\mathbf{a}}}(\vec{\mathbf{b}})
#   = (\vec{\mathbf{b}} \wedge \vec{\mathbf{a}}) * \vec{\mathbf{a}}^{-1}
# $$
#
# The vector to project onto, $\vec{\mathbf{a}}$:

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
# and the vector to project, $\vec{\mathbf{b}}$:

# %%
b

# %% [markdown]
# The projection, in coordinates:

# %%
projection: g2.Vector = b.projected_onto(a).simplified()
projection

# %% [markdown]
# Both coordinates share one number,
# $\frac{a_1 * b_1 + a_2 * b_2}{a_1^2 + a_2^2}$, so the projection is that number times
# $\vec{\mathbf{a}}$. The difference between the two ways of writing it:

# %%
show_difference(
    projection,
    g2.Scalar((a_1 * b_1 + a_2 * b_2) / (a_1**2 + a_2**2)) * a,
)

# %% [markdown]
# The rejection, in coordinates:

# %%
rejection: g2.Vector = b.rejected_away_from(a).simplified()
rejection

# %% [markdown]
# It is the number $\frac{a_1 * b_2 - a_2 * b_1}{a_1^2 + a_2^2}$ times
# $\vec{\mathbf{a}}$ turned a quarter turn,
# $-a_2 * \vec{\mathbf{e}}_1 + a_1 * \vec{\mathbf{e}}_2$. The difference:

# %%
show_difference(
    rejection,
    g2.Scalar((a_1 * b_2 - a_2 * b_1) / (a_1**2 + a_2**2)) * a.rotate_90_degrees(),
)

# %% [markdown]
# The values used to draw the figure. Change them and rerun.

# %%
values_plane: list[tuple[sympy.Symbol, Real]] = [
    (a_1, 3),
    (a_2, 1),
    (b_1, 1),
    (b_2, 3),
]

# %% [markdown]
# Drawn at those values: the projection in green along $\vec{\mathbf{a}}$, the
# rejection in blue across it.

# %% tags=["remove-input"]
P_A: Point = point(coordinates=list(at_values(a, values_plane)))
P_B: Point = point(coordinates=list(at_values(b, values_plane)))
P_PROJECTION: Point = point(coordinates=list(at_values(projection, values_plane)))
fig_plane: PendingFigure
with scene_around(points=[P_A, P_B]) as fig_plane:
    arrow(head=P_A, color=BLACK, text=r"$\vec{\mathbf{a}}$", align=LabelPos.b)
    arrow(head=P_B, color=BLACK, text=r"$\vec{\mathbf{b}}$")
    arrow(head=P_PROJECTION, color=GREEN, width=2.4)
    note(
        at=0.8 * P_PROJECTION,
        text=r"$\operatorname{proj}_{\vec{\mathbf{a}}}(\vec{\mathbf{b}})$",
        color=GREEN,
        offset=Point(x=12, y=-12),
        align=LabelPos.br,
    )
    arrow(head=P_B, tail=P_PROJECTION, color=BLUE)
    note(
        at=0.5 * (P_PROJECTION + P_B),
        text=r"$\operatorname{rej}_{\vec{\mathbf{a}}}(\vec{\mathbf{b}})$",
        color=BLUE,
        offset=Point(x=6, y=0),
        align=LabelPos.r,
    )
    right_angle(corner=P_PROJECTION, toward_a=P_A, toward_b=P_B - P_PROJECTION)
fig_plane

# %% [markdown]
# ## Space
#
# ### A vector onto a vector
#
# The formulas are the plane's, with a third coordinate:
#
# $$
# \operatorname{proj}_{\vec{\mathbf{p}}}(\vec{\mathbf{v}})
#   = (\vec{\mathbf{v}} \cdot \vec{\mathbf{p}}) * \vec{\mathbf{p}}^{-1}, \qquad
# \operatorname{rej}_{\vec{\mathbf{p}}}(\vec{\mathbf{v}})
#   = (\vec{\mathbf{v}} \wedge \vec{\mathbf{p}}) * \vec{\mathbf{p}}^{-1}
# $$
#
# The vector to project onto, $\vec{\mathbf{p}}$:

# %%
p_1: sympy.Symbol
p_2: sympy.Symbol
p_3: sympy.Symbol
v_1: sympy.Symbol
v_2: sympy.Symbol
v_3: sympy.Symbol
p_1, p_2, p_3, v_1, v_2, v_3 = sympy.symbols("p_1 p_2 p_3 v_1 v_2 v_3", real=True)
p: g3.Vector = (
    g3.Scalar(p_1) * g3.e_1 + g3.Scalar(p_2) * g3.e_2 + g3.Scalar(p_3) * g3.e_3
)
v: g3.Vector = (
    g3.Scalar(v_1) * g3.e_1 + g3.Scalar(v_2) * g3.e_2 + g3.Scalar(v_3) * g3.e_3
)
p

# %% [markdown]
# and the vector to project, $\vec{\mathbf{v}}$:

# %%
v

# %% [markdown]
# The projection, in coordinates. As in the plane, it is the number
# $\frac{\vec{\mathbf{v}} \cdot \vec{\mathbf{p}}}{|\vec{\mathbf{p}}|^2}$ times
# $\vec{\mathbf{p}}$:

# %%
projection_onto_vector: g3.Vector = v.projected_onto(p).simplified()
projection_onto_vector

# %% [markdown]
# The rejection, in coordinates:

# %%
rejection_from_vector: g3.Vector = v.rejected_away_from(p).simplified()
rejection_from_vector

# %% [markdown]
# The values used to draw the figures of space. Change them and rerun.
# $\vec{\mathbf{q}}$ is a second vector, used in the next section.

# %%
q_1: sympy.Symbol
q_2: sympy.Symbol
q_3: sympy.Symbol
q_1, q_2, q_3 = sympy.symbols("q_1 q_2 q_3", real=True)
values_space: list[tuple[sympy.Symbol, Real]] = [
    (p_1, 1),
    (p_2, 0.5),
    (p_3, 0),
    (q_1, 0),
    (q_2, 1),
    (q_3, 0.5),
    (v_1, 1.25),
    (v_2, 1),
    (v_3, 1.5),
]
LOWER_LEFT: Point = Point(x=-3.0, y=-2.4)
UPPER_RIGHT: Point = Point(x=4.6, y=3.6)

# %% [markdown]
# Drawn at those values: the projection in green along $\vec{\mathbf{p}}$, the
# rejection in blue across it.

# %% tags=["remove-input"]
P_P: Point = point(coordinates=list(at_values(p, values_space)))
P_V: Point = point(coordinates=list(at_values(v, values_space)))
P_ONTO_VECTOR: Point = point(
    coordinates=list(at_values(projection_onto_vector, values_space))
)
fig_space_vector: PendingFigure
with scene_3d(lower_left=LOWER_LEFT, upper_right=UPPER_RIGHT) as fig_space_vector:
    arrow(head=P_ONTO_VECTOR, color=GREEN, width=2.4)
    arrow(
        head=P_P,
        text=r"$\vec{\mathbf{p}}$",
        offset=Point(x=0, y=8),
        align=LabelPos.t,
    )
    arrow(head=P_V, text=r"$\vec{\mathbf{v}}$")
    note(
        at=P_ONTO_VECTOR,
        text=r"$\operatorname{proj}_{\vec{\mathbf{p}}}(\vec{\mathbf{v}})$",
        color=GREEN,
        offset=Point(x=0, y=-10),
        align=LabelPos.br,
    )
    arrow(head=P_V, tail=P_ONTO_VECTOR, color=BLUE)
    note(
        at=0.5 * (P_ONTO_VECTOR + P_V),
        text=r"$\operatorname{rej}_{\vec{\mathbf{p}}}(\vec{\mathbf{v}})$",
        color=BLUE,
        offset=Point(x=8, y=0),
        align=LabelPos.r,
    )
    right_angle(corner=P_ONTO_VECTOR, toward_a=P_P, toward_b=P_V - P_ONTO_VECTOR)
fig_space_vector

# %% [markdown]
# ### A vector onto a coordinate plane
#
# A plane through the origin is a bivector $B$:
#
# $$
# \operatorname{proj}_{B}(\vec{\mathbf{v}}) = (\vec{\mathbf{v}} \cdot B) * B^{-1},
# \qquad \operatorname{rej}_{B}(\vec{\mathbf{v}}) = (\vec{\mathbf{v}} \wedge B) * B^{-1}
# $$
#
# When $B$ is a coordinate plane, the projection keeps two coordinates and the rejection
# keeps the third. Onto the plane of $\vec{\mathbf{e}}_1$ and $\vec{\mathbf{e}}_2$,
# which gacalc names `e_12`:

# %%
v.projected_onto(g3.e_12)

# %% [markdown]
# and the rejection from it:

# %%
v.rejected_away_from(g3.e_12)

# %% [markdown]
# ### A vector onto any plane
#
# The plane of two vectors $\vec{\mathbf{p}}$ and $\vec{\mathbf{q}}$ is their wedge,
# $B = \vec{\mathbf{p}} \wedge \vec{\mathbf{q}}$:

# %%
q: g3.Vector = (
    g3.Scalar(q_1) * g3.e_1 + g3.Scalar(q_2) * g3.e_2 + g3.Scalar(q_3) * g3.e_3
)
B: g3.Bivector = (p ^ q).simplified()
B

# %% [markdown]
# The rejection, in coordinates. The denominator is $|B|^2$, and each coordinate carries
# the same second factor, the number in
# $\vec{\mathbf{v}} \wedge B = \det(\vec{\mathbf{v}}, \vec{\mathbf{p}}, \vec{\mathbf{q}}) * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2 * \vec{\mathbf{e}}_3$:

# %%
rejection_from_plane: g3.Vector = v.rejected_away_from(B).simplified()
rejection_from_plane

# %% [markdown]
# The projection is what is left of $\vec{\mathbf{v}}$,
# $\operatorname{proj}_{B}(\vec{\mathbf{v}}) = \vec{\mathbf{v}} -
# \operatorname{rej}_{B}(\vec{\mathbf{v}})$. Its coordinates are not printed here: with
# every coordinate a symbol they fill fourteen lines. The call is
# `v.projected_onto(B)`; the difference between it and $\vec{\mathbf{v}}$ minus the
# rejection:

# %%
projection_onto_plane: g3.Vector = v.projected_onto(B).simplified()
show_difference(projection_onto_plane, v - rejection_from_plane)

# %% [markdown]
# Drawn at the values above. The plane is ruled with its own graph paper, a line at
# every whole step of $\vec{\mathbf{p}}$ and of $\vec{\mathbf{q}}$, so the projection,
# in green, can be read off as so many $\vec{\mathbf{p}}$ plus so many
# $\vec{\mathbf{q}}$. The rejection, in blue, stands straight out of the plane. The
# dashed lines are the axes seen through the plane.

# %% tags=["remove-input"]
P_Q: Point = point(coordinates=list(at_values(q, values_space)))
P_ONTO_PLANE: Point = point(
    coordinates=list(at_values(projection_onto_plane, values_space))
)
fig_space_plane: PendingFigure
with scene_3d(lower_left=LOWER_LEFT, upper_right=UPPER_RIGHT) as fig_space_plane:
    plane_grid(a=P_P, b=P_Q)
    hidden_axes()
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
    arrow(
        head=P_ONTO_PLANE,
        color=GREEN,
        text=r"$\operatorname{proj}_{B}(\vec{\mathbf{v}})$",
        offset=Point(x=8, y=-6),
        align=LabelPos.br,
    )
    arrow(head=P_V, tail=P_ONTO_PLANE, color=BLUE)
    note(
        at=0.5 * (P_V + P_ONTO_PLANE),
        text=r"$\operatorname{rej}_{B}(\vec{\mathbf{v}})$",
        color=BLUE,
        offset=Point(x=8, y=0),
        align=LabelPos.r,
    )
    right_angle(
        corner=P_ONTO_PLANE, toward_a=-1 * P_ONTO_PLANE, toward_b=P_V - P_ONTO_PLANE
    )
    arrow(head=P_V, text=r"$\vec{\mathbf{v}}$")
fig_space_plane

# %% [markdown]
# ## Taught in
#
# - The plane: {doc}`../projection`; {doc}`../bootstrap-projection`, equations
#   {eq}`eq-bootstrap-projection` and {eq}`eq-bootstrap-rejection`; and
#   {doc}`../bootstrap-projection-from-product`, equations
#   {eq}`eq-bootstrap-projection-product` and {eq}`eq-bootstrap-rejection-product`.
# - Space: {doc}`../projection-rejection-3d` and {doc}`../proof-projection-3d`.
