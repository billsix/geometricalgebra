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
# # Reference: The Dot Product
#
# The dot product of two multivectors keeps, from the product of each pair of their
# parts, the part whose grade is the difference of the two grades. In every dimension:
#
# $$
# A \cdot B = \sum_{r, s \geq 1}
#   \langle \langle A \rangle_r * \langle B \rangle_s \rangle_{|r - s|}
#   \quad \text{(a scalar part contributes } 0\text{)}
# $$
#
# In gacalc this is `A.dot(B)`. The dot product of two vectors is a plain number;
# `a.dot(b).scalar_part()` reads that number out.
#
# This page is for looking things up. For each kind of $A$ and $B$ it gives the formula,
# the gacalc call, the coordinates that call computes, and a figure. The pages that
# teach the dot product are listed at the end.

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
    angle_mark,
    arrow,
    dashed_arrow,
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
# ### Two vectors
#
# $$
# \vec{\mathbf{a}} \cdot \vec{\mathbf{b}}
#   = \langle \vec{\mathbf{a}} * \vec{\mathbf{b}} \rangle_0
#   = \vec{\mathbf{a}} * \operatorname{proj}_{\vec{\mathbf{a}}}(\vec{\mathbf{b}})
# $$
#
# The first vector, $\vec{\mathbf{a}}$:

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
# and the second, $\vec{\mathbf{b}}$:

# %%
b

# %% [markdown]
# The dot product, in coordinates:

# %%
a.dot(b)

# %% [markdown]
# It is the plain-number part of the product $\vec{\mathbf{a}} * \vec{\mathbf{b}}$. The
# difference between the two:

# %%
show_difference((a * b).scalar_part(), a.dot(b).scalar_part())

# %% [markdown]
# It is also $\vec{\mathbf{a}}$ times the projection of $\vec{\mathbf{b}}$ onto
# $\vec{\mathbf{a}}$. The difference:

# %%
show_difference(
    (a * b.projected_onto(a)).simplified().scalar_part(), a.dot(b).scalar_part()
)

# %% [markdown]
# The values used to draw the figures of the plane. Change them and rerun.
# $\vec{\mathbf{v}}$ is a third vector, used in the next section.

# %%
v_1: sympy.Symbol
v_2: sympy.Symbol
v_1, v_2 = sympy.symbols("v_1 v_2", real=True)
values_plane: list[tuple[sympy.Symbol, Real]] = [
    (a_1, 2),
    (a_2, 1),
    (b_1, 0.5),
    (b_2, 1.5),
    (v_1, 1),
    (v_2, 0.5),
]

# %% [markdown]
# Drawn at those values. The dot product is the length of $\vec{\mathbf{a}}$ times the
# length of the green arrow, the part of $\vec{\mathbf{b}}$ along $\vec{\mathbf{a}}$
# (with a minus sign when the green arrow points against $\vec{\mathbf{a}}$). At these
# values it is:

# %%
at_values(a.dot(b), values_plane)

# %% tags=["remove-input"]
P_A: Point = point(coordinates=list(at_values(a, values_plane)))
P_B: Point = point(coordinates=list(at_values(b, values_plane)))
P_ALONG: Point = point(coordinates=list(at_values(b.projected_onto(a), values_plane)))
fig_vectors: PendingFigure
with scene_around(points=[P_A, P_B]) as fig_vectors:
    angle_mark(first=P_A, second=P_B, text=r"$\theta$")
    arrow(head=P_ALONG, color=GREEN, width=3.2)
    arrow(head=P_A, color=BLACK, text=r"$\vec{\mathbf{a}}$", align=LabelPos.b)
    arrow(head=P_B, color=BLACK, text=r"$\vec{\mathbf{b}}$")
    dashed_arrow(tail=P_B, head=P_ALONG)
    note(
        at=P_ALONG,
        text=r"$\operatorname{proj}_{\vec{\mathbf{a}}}(\vec{\mathbf{b}})$",
        color=GREEN,
        offset=Point(x=10, y=-6),
        align=LabelPos.r,
    )
    right_angle(corner=P_ALONG, toward_a=P_A, toward_b=P_B - P_ALONG)
fig_vectors

# %% [markdown]
# ### A vector and a bivector
#
# In the plane every bivector is a number times $\vec{\mathbf{e}}_1 *
# \vec{\mathbf{e}}_2$. With $B = \vec{\mathbf{a}} \wedge \vec{\mathbf{b}}$:
#
# $$
# \vec{\mathbf{v}} \cdot B = \langle \vec{\mathbf{v}} * B \rangle_1
# $$
#
# The bivector:

# %%
B: g2.Bivector = a ^ b
B

# %% [markdown]
# and the vector, $\vec{\mathbf{v}}$:

# %%
v: g2.Vector = g2.Scalar(v_1) * g2.e_1 + g2.Scalar(v_2) * g2.e_2
v

# %% [markdown]
# Their dot product, in coordinates:

# %%
dot_with_bivector: g2.Vector = v.dot(B).simplified()
dot_with_bivector

# %% [markdown]
# It is $\vec{\mathbf{v}}$ turned a quarter turn,
# $-v_2 * \vec{\mathbf{e}}_1 + v_1 * \vec{\mathbf{e}}_2$, times the number in $B$,
# $a_1 * b_2 - a_2 * b_1$. The difference:

# %%
show_difference(dot_with_bivector, g2.Scalar(a.signed_area(b)) * v.rotate_90_degrees())

# %% [markdown]
# The order matters: $B \cdot \vec{\mathbf{v}}$ is the negative,
# $B \cdot \vec{\mathbf{v}} = -\vec{\mathbf{v}} \cdot B$. Their sum:

# %%
(B.dot(v) + v.dot(B)).simplified()

# %% [markdown]
# Drawn at the values above: $\vec{\mathbf{v}}$, and $\vec{\mathbf{v}} \cdot B$ in blue,
# a quarter turn from it.

# %% tags=["remove-input"]
P_V: Point = point(coordinates=list(at_values(v, values_plane)))
P_V_DOT_B: Point = point(coordinates=list(at_values(dot_with_bivector, values_plane)))
fig_bivector: PendingFigure
with scene_around(points=[P_V, P_V_DOT_B]) as fig_bivector:
    arrow(head=P_V, color=BLACK, text=r"$\vec{\mathbf{v}}$", align=LabelPos.b)
    arrow(head=P_V_DOT_B, color=BLUE, text=r"$\vec{\mathbf{v}} \cdot B$")
    right_angle(corner=Point(x=0, y=0), toward_a=P_V, toward_b=P_V_DOT_B)
fig_bivector

# %% [markdown]
# ## Space
#
# ### Two vectors
#
# $$
# \vec{\mathbf{p}} \cdot \vec{\mathbf{q}}
#   = \langle \vec{\mathbf{p}} * \vec{\mathbf{q}} \rangle_0
# $$
#
# The first vector, $\vec{\mathbf{p}}$:

# %%
p_1: sympy.Symbol
p_2: sympy.Symbol
p_3: sympy.Symbol
q_1: sympy.Symbol
q_2: sympy.Symbol
q_3: sympy.Symbol
p_1, p_2, p_3, q_1, q_2, q_3 = sympy.symbols("p_1 p_2 p_3 q_1 q_2 q_3", real=True)
p: g3.Vector = (
    g3.Scalar(p_1) * g3.e_1 + g3.Scalar(p_2) * g3.e_2 + g3.Scalar(p_3) * g3.e_3
)
q: g3.Vector = (
    g3.Scalar(q_1) * g3.e_1 + g3.Scalar(q_2) * g3.e_2 + g3.Scalar(q_3) * g3.e_3
)
p

# %% [markdown]
# and the second, $\vec{\mathbf{q}}$:

# %%
q

# %% [markdown]
# The dot product, in coordinates:

# %%
p.dot(q)

# %% [markdown]
# As in the plane, it is the plain-number part of the product. The difference:

# %%
show_difference((p * q).scalar_part(), p.dot(q).scalar_part())

# %% [markdown]
# ### A vector and a bivector
#
# With $B = \vec{\mathbf{p}} \wedge \vec{\mathbf{q}}$, the plane of $\vec{\mathbf{p}}$
# and $\vec{\mathbf{q}}$:
#
# $$
# \vec{\mathbf{w}} \cdot B = \langle \vec{\mathbf{w}} * B \rangle_1
#   = (\vec{\mathbf{w}} \cdot \vec{\mathbf{p}}) * \vec{\mathbf{q}}
#   - (\vec{\mathbf{w}} \cdot \vec{\mathbf{q}}) * \vec{\mathbf{p}}
# $$
#
# The bivector:

# %%
B_space: g3.Bivector = p ^ q
B_space

# %% [markdown]
# and the vector, $\vec{\mathbf{w}}$:

# %%
w_1: sympy.Symbol
w_2: sympy.Symbol
w_3: sympy.Symbol
w_1, w_2, w_3 = sympy.symbols("w_1 w_2 w_3", real=True)
w: g3.Vector = (
    g3.Scalar(w_1) * g3.e_1 + g3.Scalar(w_2) * g3.e_2 + g3.Scalar(w_3) * g3.e_3
)
w

# %% [markdown]
# Their dot product, in coordinates:

# %%
dot_with_plane: g3.Vector = w.dot(B_space).simplified()
dot_with_plane

# %% [markdown]
# The difference between that and
# $(\vec{\mathbf{w}} \cdot \vec{\mathbf{p}}) * \vec{\mathbf{q}}
# - (\vec{\mathbf{w}} \cdot \vec{\mathbf{q}}) * \vec{\mathbf{p}}$:

# %%
show_difference(
    dot_with_plane,
    g3.Scalar(w.dot(p).scalar_part()) * q - g3.Scalar(w.dot(q).scalar_part()) * p,
)

# %% [markdown]
# The values used to draw the figure of space. Change them and rerun.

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
# Drawn at those values. $\vec{\mathbf{w}} \cdot B$, in blue, lies in the plane of $B$.
# It is the part of $\vec{\mathbf{w}}$ in the plane, in green, turned a quarter turn in
# the plane and scaled by the size of $B$. The part of $\vec{\mathbf{w}}$ that sticks
# out of the plane contributes nothing.

# %% tags=["remove-input"]
P_P: Point = point(coordinates=list(at_values(p, values_space)))
P_Q: Point = point(coordinates=list(at_values(q, values_space)))
P_W: Point = point(coordinates=list(at_values(w, values_space)))
P_W_IN_PLANE: Point = point(
    coordinates=list(at_values(w.projected_onto(B_space), values_space))
)
P_W_DOT_B: Point = point(coordinates=list(at_values(dot_with_plane, values_space)))
fig_space: PendingFigure
with scene_3d(lower_left=LOWER_LEFT, upper_right=UPPER_RIGHT) as fig_space:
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
    arrow(head=P_W_IN_PLANE, color=GREEN)
    dashed_arrow(tail=P_W, head=P_W_IN_PLANE)
    arrow(
        head=P_W_DOT_B,
        color=BLUE,
        text=r"$\vec{\mathbf{w}} \cdot B$",
        offset=Point(x=-6, y=4),
        align=LabelPos.l,
    )
    right_angle(corner=Point(x=0, y=0, z=0), toward_a=P_W_IN_PLANE, toward_b=P_W_DOT_B)
    arrow(head=P_W, text=r"$\vec{\mathbf{w}}$")
fig_space

# %% [markdown]
# ## Taught in
#
# - The plane: {doc}`../product-from-projection`, equation
#   {eq}`eq-product-from-projection`; and {doc}`../bootstrap-product`, equation
#   {eq}`eq-bootstrap-dot-wedge-proj-rej`.
# - Space: {doc}`../projection-rejection-3d` and {doc}`../dual-3d`.
