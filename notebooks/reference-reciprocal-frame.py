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
# # Reference: The Reciprocal Frame
#
# A frame is a set of vectors that can serve as axes: two vectors of the plane that are
# not parallel, or three vectors of space that are not in one plane. Its reciprocal
# frame reads coordinates off it. Each reciprocal vector has dot product $1$ with its
# own frame vector and $0$ with the others, so the dot product of any vector with a
# reciprocal vector is that vector's coordinate along the matching frame vector.
#
# In gacalc the reciprocal frame of a list of vectors is
# `reciprocal_frame([a, b])`, in `gacalc.frame`.
#
# This page is for looking things up. For the plane and for space it gives the formula,
# the gacalc call, the coordinates that call computes, and a figure. The pages that
# teach the reciprocal frame are listed at the end.

# %%
import sympy

from gacalc import g2, g3
from gacalc.base import MultiVectorBase, Real
from gacalc.epixscene.bootstrap_live import BLACK, scene_around
from gacalc.epixscene.frame_scene import (
    BLUE,
    LabelPos,
    PendingFigure,
    Point,
    arrow,
    coordinate_grid,
    patch,
    point,
    right_angle,
    scene_3d,
)
from gacalc.frame import reciprocal_frame
from gacalc.nbdisplay import at_values, show_difference

# %% [markdown]
# ## The plane
#
# For a frame $\vec{\mathbf{a}}, \vec{\mathbf{b}}$, the reciprocal frame is
# $\vec{\mathbf{a}}^1, \vec{\mathbf{b}}^1$:
#
# $$
# \vec{\mathbf{a}}^1
#   = \vec{\mathbf{b}} * (\vec{\mathbf{a}} \wedge \vec{\mathbf{b}})^{-1}, \qquad
# \vec{\mathbf{b}}^1
#   = -\vec{\mathbf{a}} * (\vec{\mathbf{a}} \wedge \vec{\mathbf{b}})^{-1}
# $$
#
# The first frame vector, $\vec{\mathbf{a}}$:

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
# The first reciprocal vector, $\vec{\mathbf{a}}^1$, in coordinates. The denominator is
# the signed area of the frame:

# %%
reciprocal: list[MultiVectorBase] = reciprocal_frame([a, b])
a_reciprocal: MultiVectorBase = reciprocal[0].simplified()
a_reciprocal

# %% [markdown]
# and the second, $\vec{\mathbf{b}}^1$:

# %%
b_reciprocal: MultiVectorBase = reciprocal[1].simplified()
b_reciprocal

# %% [markdown]
# The difference between $\vec{\mathbf{a}}^1$ and
# $\vec{\mathbf{b}} * (\vec{\mathbf{a}} \wedge \vec{\mathbf{b}})^{-1}$:

# %%
show_difference(a_reciprocal, (b * (a ^ b).inverse()).simplified())

# %% [markdown]
# $\vec{\mathbf{a}}^1$ has dot product $1$ with $\vec{\mathbf{a}}$:

# %%
a_reciprocal.dot(a).simplified()

# %% [markdown]
# and $0$ with $\vec{\mathbf{b}}$:

# %%
a_reciprocal.dot(b).simplified()

# %% [markdown]
# The values used to draw the figure. Change them and rerun.

# %%
values_plane: list[tuple[sympy.Symbol, Real]] = [
    (a_1, 2),
    (a_2, 0.5),
    (b_1, 0.5),
    (b_2, 1.5),
]

# %% [markdown]
# Drawn at those values: the frame in black and the reciprocal frame in blue.
# $\vec{\mathbf{a}}^1$ is at a right angle to $\vec{\mathbf{b}}$, and
# $\vec{\mathbf{b}}^1$ to $\vec{\mathbf{a}}$.

# %% tags=["remove-input"]
P_A: Point = point(coordinates=list(at_values(a, values_plane)))
P_B: Point = point(coordinates=list(at_values(b, values_plane)))
P_A_RECIPROCAL: Point = point(coordinates=list(at_values(a_reciprocal, values_plane)))
P_B_RECIPROCAL: Point = point(coordinates=list(at_values(b_reciprocal, values_plane)))
fig_plane: PendingFigure
with scene_around(
    points=[P_A, P_B, P_A_RECIPROCAL, P_B_RECIPROCAL], basis=False
) as fig_plane:
    arrow(head=P_A, color=BLACK, text=r"$\vec{\mathbf{a}}$")
    arrow(head=P_B, color=BLACK, text=r"$\vec{\mathbf{b}}$")
    arrow(
        head=P_A_RECIPROCAL,
        color=BLUE,
        text=r"$\vec{\mathbf{a}}^1$",
        align=LabelPos.b,
    )
    arrow(
        head=P_B_RECIPROCAL,
        color=BLUE,
        text=r"$\vec{\mathbf{b}}^1$",
        offset=Point(x=-6, y=4),
        align=LabelPos.l,
    )
    right_angle(corner=Point(x=0, y=0), toward_a=P_A, toward_b=P_B_RECIPROCAL)
    right_angle(corner=Point(x=0, y=0), toward_a=P_A_RECIPROCAL, toward_b=P_B)
fig_plane

# %% [markdown]
# ## Space
#
# For a frame $\vec{\mathbf{p}}, \vec{\mathbf{q}}, \vec{\mathbf{w}}$, with
# $V = \vec{\mathbf{p}} \wedge \vec{\mathbf{q}} \wedge \vec{\mathbf{w}}$:
#
# $$
# \vec{\mathbf{p}}^1 = (\vec{\mathbf{q}} \wedge \vec{\mathbf{w}}) * V^{-1}
#   = \frac{\vec{\mathbf{q}} \times \vec{\mathbf{w}}}
#          {\det(\vec{\mathbf{p}}, \vec{\mathbf{q}}, \vec{\mathbf{w}})}, \qquad
# \vec{\mathbf{q}}^1
#   = \frac{\vec{\mathbf{w}} \times \vec{\mathbf{p}}}
#          {\det(\vec{\mathbf{p}}, \vec{\mathbf{q}}, \vec{\mathbf{w}})}, \qquad
# \vec{\mathbf{w}}^1
#   = \frac{\vec{\mathbf{p}} \times \vec{\mathbf{q}}}
#          {\det(\vec{\mathbf{p}}, \vec{\mathbf{q}}, \vec{\mathbf{w}})}
# $$
#
# The first reciprocal vector, $\vec{\mathbf{p}}^1$, in coordinates. The denominator is
# the signed volume of the frame:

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
p_reciprocal: MultiVectorBase = reciprocal_frame([p, q, w])[0].simplified()
p_reciprocal

# %% [markdown]
# The difference between that and $\vec{\mathbf{q}} \times \vec{\mathbf{w}}$ divided by
# the signed volume:

# %%
show_difference(
    p_reciprocal,
    (g3.Scalar(1 / p.signed_volume(q, w)) * q.cross(w)).simplified(),
)

# %% [markdown]
# It has dot product $1$ with $\vec{\mathbf{p}}$:

# %%
p_reciprocal.dot(p).simplified()

# %% [markdown]
# and $0$ with $\vec{\mathbf{q}}$:

# %%
p_reciprocal.dot(q).simplified()

# %% [markdown]
# The values used to draw the figure. Change them and rerun.

# %%
values_space: list[tuple[sympy.Symbol, Real]] = [
    (p_1, 1),
    (p_2, -0.5),
    (p_3, 1),
    (q_1, 1),
    (q_2, 0.25),
    (q_3, 0),
    (w_1, 0),
    (w_2, 1),
    (w_3, 0.25),
]
LOWER_LEFT: Point = Point(x=-1.4, y=-1.0)
UPPER_RIGHT: Point = Point(x=2.6, y=2.0)

# %% [markdown]
# Drawn at those values: the frame in black, the parallelogram of $\vec{\mathbf{q}}$ and
# $\vec{\mathbf{w}}$ shaded, and $\vec{\mathbf{p}}^1$ in blue, standing straight out of
# that parallelogram.

# %% tags=["remove-input"]
P_P: Point = point(coordinates=list(at_values(p, values_space)))
P_Q: Point = point(coordinates=list(at_values(q, values_space)))
P_W: Point = point(coordinates=list(at_values(w, values_space)))
P_P_RECIPROCAL: Point = point(coordinates=list(at_values(p_reciprocal, values_space)))
fig_space: PendingFigure
with scene_3d(
    lower_left=LOWER_LEFT, upper_right=UPPER_RIGHT, scale_in=1.4, basis=False
) as fig_space:
    coordinate_grid()
    patch(corners=[Point(x=0, y=0, z=0), P_Q, P_Q + P_W, P_W])
    arrow(
        head=P_Q,
        text=r"$\vec{\mathbf{q}}$",
        offset=Point(x=4, y=-6),
        align=LabelPos.b,
    )
    arrow(head=P_W, text=r"$\vec{\mathbf{w}}$")
    arrow(
        head=P_P,
        text=r"$\vec{\mathbf{p}}$",
        offset=Point(x=-6, y=4),
        align=LabelPos.l,
    )
    arrow(head=P_P_RECIPROCAL, color=BLUE, text=r"$\vec{\mathbf{p}}^1$")
    right_angle(corner=Point(x=0, y=0, z=0), toward_a=P_Q, toward_b=P_P_RECIPROCAL)
fig_space

# %% [markdown]
# ## Taught in
#
# {doc}`../frames-qr` and {doc}`../proof-reciprocal-frame` (in space; the plane is the
# same with two vectors).
