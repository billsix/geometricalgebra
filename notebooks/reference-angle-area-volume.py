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
# # Reference: Angle, Area, Volume and the Unit Bivector
#
# The dot product of two vectors carries the cosine of the angle between them, and the
# wedge carries the sine and the area of the parallelogram they span. In every
# dimension, for vectors $\vec{\mathbf{a}}$ and $\vec{\mathbf{b}}$ with the angle
# $\theta$ between them:
#
# $$
# \cos(\theta)
#   = \frac{\vec{\mathbf{a}} \cdot \vec{\mathbf{b}}}
#          {|\vec{\mathbf{a}}| * |\vec{\mathbf{b}}|}, \qquad
# |\sin(\theta)|
#   = \frac{|\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}|}
#          {|\vec{\mathbf{a}}| * |\vec{\mathbf{b}}|}, \qquad
# \text{area} = |\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}|
# $$
#
# The unit bivector of their plane is the wedge divided by its size:
#
# $$
# i(\vec{\mathbf{a}}, \vec{\mathbf{b}})
#   = \frac{\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}}
#          {|\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}|}, \qquad i * i = -1
# $$
#
# In gacalc these are `a.cosine(b)`, `a.abs_sin(b)`, `a.area(b)` and `(a ^ b).i()`.
#
# This page is for looking things up. For the plane and for space it gives the gacalc
# call for each, the coordinates that call computes, and a figure. The pages that teach
# them are listed at the end.

# %%
import math

import sympy

from gacalc import g2, g3
from gacalc.base import Real
from gacalc.epixscene.bootstrap_live import BLACK, scene_around
from gacalc.epixscene.frame_scene import (
    GRAY_EDGE,
    LabelPos,
    PendingFigure,
    Point,
    arrow,
    box_edges,
    note,
    patch,
    point,
    scene_3d,
)
from gacalc.epixscene.scene2d import wedge
from gacalc.nbdisplay import at_values

# %% [markdown]
# ## The plane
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
# ### The cosine and the sine of the angle
#
# The cosine, in coordinates:

# %%
a.cosine(b)

# %% [markdown]
# In the plane the sine has a sign: plus when the turn from $\vec{\mathbf{a}}$ to
# $\vec{\mathbf{b}}$ is counterclockwise. In coordinates:

# %%
a.sine(b)

# %% [markdown]
# Its absolute value is the form that holds in every dimension:

# %%
a.abs_sin(b)

# %% [markdown]
# The squares of the cosine and the sine add to $1$, as for any angle:

# %%
sympy.simplify(sympy.sympify(a.cosine(b)) ** 2 + sympy.sympify(a.sine(b)) ** 2)

# %% [markdown]
# ### The area
#
# The area of the parallelogram, in coordinates:

# %%
a.area(b)

# %% [markdown]
# The signed area is the same number without the absolute value, the number in
# $\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}$:

# %%
a.signed_area(b)

# %% [markdown]
# ### The unit bivector
#
# The plane has one unit bivector up to sign, $\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2$,
# which gacalc prints as $\mathbf{e}_{12}$. The unit bivector of $\vec{\mathbf{a}}$ and
# $\vec{\mathbf{b}}$ is plus or minus that, with the sign of the signed area:

# %%
(a ^ b).i()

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
# Drawn at those values: the angle $\theta$ from $\vec{\mathbf{a}}$ to
# $\vec{\mathbf{b}}$, and the parallelogram whose area is
# $|\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}|$. At these values the area is:

# %%
at_values(a.area(b), values_plane)

# %% tags=["remove-input"]
P_A: Point = point(coordinates=list(at_values(a, values_plane)))
P_B: Point = point(coordinates=list(at_values(b, values_plane)))
fig_plane: PendingFigure
with scene_around(points=[P_A, P_B, P_A + P_B]) as fig_plane:
    patch(corners=[Point(x=0, y=0), P_A, P_A + P_B, P_B])
    wedge(
        start=math.atan2(P_A.x2(), P_A.x1()),
        finish=math.atan2(P_B.x2(), P_B.x1()),
        text=r"$\theta$",
        radius=0.6,
    )
    arrow(head=P_A, color=BLACK, text=r"$\vec{\mathbf{a}}$", align=LabelPos.b)
    arrow(
        head=P_B,
        color=BLACK,
        text=r"$\vec{\mathbf{b}}$",
        offset=Point(x=-6, y=4),
        align=LabelPos.l,
    )
    note(at=0.6 * (P_A + P_B), text="area")
fig_plane

# %% [markdown]
# ## Space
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
# ### The cosine and the sine of the angle
#
# The cosine, in coordinates:

# %%
p.cosine(q)

# %% [markdown]
# In space the turn from $\vec{\mathbf{p}}$ to $\vec{\mathbf{q}}$ has no sign of its
# own (seen from the other side of their plane it goes the other way), so the sine comes
# as an absolute value:

# %%
p.abs_sin(q)

# %% [markdown]
# Their squares add to $1$ here too:

# %%
sympy.simplify(sympy.sympify(p.cosine(q)) ** 2 + sympy.sympify(p.abs_sin(q)) ** 2)

# %% [markdown]
# ### The area
#
# The area of the parallelogram, in coordinates. The three squared numbers are the
# areas of its shadows on the three coordinate planes:

# %%
p.area(q)

# %% [markdown]
# ### The unit bivector
#
# The unit bivector of the plane of $\vec{\mathbf{p}}$ and $\vec{\mathbf{q}}$: the wedge
# with each number divided by the area.

# %%
(p ^ q).i()

# %% [markdown]
# ### The volume
#
# Three vectors span a box. With a third vector, $\vec{\mathbf{w}}$:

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
# the volume is the size of the wedge of the three,
#
# $$
# \text{volume}
#   = |\vec{\mathbf{p}} \wedge \vec{\mathbf{q}} \wedge \vec{\mathbf{w}}|
#   = |\det(\vec{\mathbf{p}}, \vec{\mathbf{q}}, \vec{\mathbf{w}})|
# $$
#
# In coordinates:

# %%
p.volume(q, w)

# %% [markdown]
# The signed volume is the determinant itself, plus when the three vectors are
# right-handed in that order:

# %%
p.signed_volume(q, w)

# %% [markdown]
# The values used to draw the figure. Change them and rerun.

# %%
values_space: list[tuple[sympy.Symbol, Real]] = [
    (p_1, 2),
    (p_2, 0.5),
    (p_3, 0),
    (q_1, 0),
    (q_2, 2),
    (q_3, 0.5),
    (w_1, 0.25),
    (w_2, -0.75),
    (w_3, 1.5),
]
LOWER_LEFT: Point = Point(x=-2.6, y=-1.6)
UPPER_RIGHT: Point = Point(x=4.6, y=3.4)

# %% [markdown]
# Drawn at those values: the parallelogram of $\vec{\mathbf{p}}$ and $\vec{\mathbf{q}}$
# shaded, and the box the three vectors span. At these values the volume is:

# %%
at_values(p.volume(q, w), values_space)

# %% tags=["remove-input"]
P_P: Point = point(coordinates=list(at_values(p, values_space)))
P_Q: Point = point(coordinates=list(at_values(q, values_space)))
P_W: Point = point(coordinates=list(at_values(w, values_space)))
fig_space: PendingFigure
with scene_3d(lower_left=LOWER_LEFT, upper_right=UPPER_RIGHT) as fig_space:
    patch(corners=[Point(x=0, y=0, z=0), P_P, P_P + P_Q, P_Q])
    box_edges(a=P_P, b=P_Q, c=P_W, color=GRAY_EDGE)
    arrow(
        head=P_P,
        text=r"$\vec{\mathbf{p}}$",
        offset=Point(x=4, y=-6),
        align=LabelPos.b,
    )
    arrow(head=P_Q, text=r"$\vec{\mathbf{q}}$")
    arrow(
        head=P_W,
        text=r"$\vec{\mathbf{w}}$",
        offset=Point(x=0, y=8),
        align=LabelPos.t,
    )
    note(at=0.5 * (P_P + P_Q), text="area")
fig_space

# %% [markdown]
# ## Taught in
#
# - The plane: {doc}`../bootstrap-product`, equation {eq}`eq-bootstrap-unit-product`;
#   {doc}`../bootstrap-rotation-from-projection`, equation
#   {eq}`eq-bootstrap-from-projection-cos-sin`; and {doc}`../product-from-projection`.
# - Space: {doc}`../three-dimensions`, {doc}`../dual-3d` and
#   {doc}`../blade-square-sign`.
