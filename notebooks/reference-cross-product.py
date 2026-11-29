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
# # Reference: The Cross Product
#
# The cross product belongs to space only. It is the dual of the wedge: the wedge of two
# vectors is the parallelogram they span, and the cross product is the vector
# perpendicular to that parallelogram whose length is its area.
#
# $$
# \vec{\mathbf{p}} \times \vec{\mathbf{q}}
#   = (\vec{\mathbf{p}} \wedge \vec{\mathbf{q}}) * I^{-1}, \qquad
# I = 1 * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2 * \vec{\mathbf{e}}_3
# $$
#
# In gacalc this is `p.cross(q)`.
#
# This page is for looking things up. It gives the formula, the gacalc call, the
# coordinates that call computes, and a figure. The pages that teach the cross product
# are listed at the end.

# %%
import sympy

from gacalc import g3
from gacalc.base import Real
from gacalc.epixscene.frame_scene import (
    BLUE,
    LabelPos,
    PendingFigure,
    Point,
    angle_mark,
    arrow,
    coordinate_grid,
    note,
    patch,
    point,
    right_angle,
    scene_3d,
)
from gacalc.nbdisplay import at_values, show_difference

# %% [markdown]
# ## Space
#
# ### The basis
#
# The basis vectors go round in a cycle: the cross product of each two, in order, is the
# third.

# %%
g3.e_1.cross(g3.e_2)

# %% [markdown]
# and

# %%
g3.e_2.cross(g3.e_3)

# %% [markdown]
# and

# %%
g3.e_3.cross(g3.e_1)

# %% [markdown]
# ### Two vectors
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
# The cross product, in coordinates:

# %%
cross: g3.Vector = p.cross(q)
cross

# %% [markdown]
# The wedge of the same two vectors has the same three numbers, each on a coordinate
# plane instead of on the axis perpendicular to it:

# %%
p ^ q

# %% [markdown]
# The cross product is that wedge times $I^{-1}$. The difference between the two:

# %%
show_difference(cross, ((p ^ q) * g3.e_123.inverse()).simplified())

# %% [markdown]
# It is perpendicular to both vectors. Its dot product with $\vec{\mathbf{p}}$:

# %%
sympy.simplify(sympy.sympify(cross.dot(p).scalar_part()))

# %% [markdown]
# and with $\vec{\mathbf{q}}$:

# %%
sympy.simplify(sympy.sympify(cross.dot(q).scalar_part()))

# %% [markdown]
# Its length is the area of the parallelogram. The difference between the squares of the
# two:

# %%
show_difference(cross.magnitude() ** 2, p.area(q) ** 2)

# %% [markdown]
# The order matters: $\vec{\mathbf{q}} \times \vec{\mathbf{p}}
# = -\vec{\mathbf{p}} \times \vec{\mathbf{q}}$. Their sum:

# %%
(q.cross(p) + cross).simplified()

# %% [markdown]
# ### With a third vector: the scalar triple product
#
# The dot product of a third vector $\vec{\mathbf{w}}$ with the cross product is the
# signed volume of the box the three span,
# $\vec{\mathbf{w}} \cdot (\vec{\mathbf{p}} \times \vec{\mathbf{q}})
# = \det(\vec{\mathbf{p}}, \vec{\mathbf{q}}, \vec{\mathbf{w}})$, which gacalc
# computes as `p.signed_volume(q, w)`. The difference between the two:

# %%
w_1: sympy.Symbol
w_2: sympy.Symbol
w_3: sympy.Symbol
w_1, w_2, w_3 = sympy.symbols("w_1 w_2 w_3", real=True)
w: g3.Vector = (
    g3.Scalar(w_1) * g3.e_1 + g3.Scalar(w_2) * g3.e_2 + g3.Scalar(w_3) * g3.e_3
)
show_difference(w.dot(cross).scalar_part(), p.signed_volume(q, w))

# %% [markdown]
# The values used to draw the figure. Change them and rerun.

# %%
values_space: list[tuple[sympy.Symbol, Real]] = [
    (p_1, 1.5),
    (p_2, 0.5),
    (p_3, 0),
    (q_1, 0),
    (q_2, 1.5),
    (q_3, 0.5),
]
LOWER_LEFT: Point = Point(x=-1.6, y=-1.6)
UPPER_RIGHT: Point = Point(x=4.6, y=3.4)

# %% [markdown]
# Drawn at those values: the parallelogram $\vec{\mathbf{p}} \wedge \vec{\mathbf{q}}$
# shaded, and the cross product in blue, standing straight out of it. Turning
# $\vec{\mathbf{p}}$ toward $\vec{\mathbf{q}}$ with the fingers of the right hand, the
# thumb points along it.

# %% tags=["remove-input"]
P_P: Point = point(coordinates=list(at_values(p, values_space)))
P_Q: Point = point(coordinates=list(at_values(q, values_space)))
P_CROSS: Point = point(coordinates=list(at_values(cross, values_space)))
fig_space: PendingFigure
with scene_3d(lower_left=LOWER_LEFT, upper_right=UPPER_RIGHT) as fig_space:
    coordinate_grid()
    patch(corners=[Point(x=0, y=0, z=0), P_P, P_P + P_Q, P_Q])
    angle_mark(first=P_P, second=P_Q, text=r"$\theta$", turn=True)
    arrow(
        head=P_P,
        text=r"$\vec{\mathbf{p}}$",
        offset=Point(x=4, y=-6),
        align=LabelPos.b,
    )
    arrow(head=P_Q, text=r"$\vec{\mathbf{q}}$")
    note(
        at=0.5 * (P_P + P_Q),
        text=r"$\vec{\mathbf{p}} \wedge \vec{\mathbf{q}}$",
    )
    arrow(
        head=P_CROSS,
        color=BLUE,
        text=r"$\vec{\mathbf{p}} \times \vec{\mathbf{q}}$",
        offset=Point(x=-6, y=4),
        align=LabelPos.l,
    )
    right_angle(corner=Point(x=0, y=0, z=0), toward_a=P_P, toward_b=P_CROSS)
fig_space

# %% [markdown]
# ## Taught in
#
# {doc}`../dual-3d`, equation {eq}`eq-dual-of-plane`; and {doc}`../proof-cross`.
