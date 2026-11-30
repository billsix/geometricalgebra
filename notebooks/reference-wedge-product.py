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
# # Reference: The Wedge Product
#
# The wedge product of two multivectors keeps, from the product of each pair of their
# parts, the part whose grade is the sum of the two grades. In every dimension:
#
# $$
# A \wedge B = \sum_{r, s}
#   \langle \langle A \rangle_r * \langle B \rangle_s \rangle_{r + s}
# $$
#
# In gacalc this is `A ^ B`, or `A.wedge(B)`. The wedge of two vectors is a bivector:
# the parallelogram they span, with its area and the plane it lies in.
#
# This page is for looking things up. For each kind of $A$ and $B$ it gives the formula,
# the gacalc call, the coordinates that call computes, and a figure. The pages that
# teach the wedge product are listed at the end.

# %%
import sympy

from gacalc import g2, g3
from gacalc.base import MultiVectorBase, Real
from gacalc.epixscene.bootstrap_live import BLACK, scene_around
from gacalc.epixscene.frame_scene import (
    GRAY_EDGE,
    LabelPos,
    PendingFigure,
    Point,
    angle_mark,
    arrow,
    box_edges,
    coordinate_grid,
    note,
    patch,
    point,
    product_triangle,
    product_triangle_corners,
    scene_3d,
)
from gacalc.nbdisplay import at_values, show_difference, values_for

# %% [markdown]
# ## The plane
#
# ### Two vectors
#
# $$
# \vec{\mathbf{a}} \wedge \vec{\mathbf{b}}
#   = \langle \vec{\mathbf{a}} * \vec{\mathbf{b}} \rangle_2
#   = \vec{\mathbf{a}} * \operatorname{rej}_{\vec{\mathbf{a}}}(\vec{\mathbf{b}})
# $$
#
# The first vector, $\vec{\mathbf{a}}$:

# %%
a: g2.Vector = g2.G.symbolic_vector(prefix="a")
b: g2.Vector = g2.G.symbolic_vector(prefix="b")
a

# %% [markdown]
# and the second, $\vec{\mathbf{b}}$:

# %%
b

# %% [markdown]
# The wedge product, in coordinates. gacalc prints the unit of area
# $\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2$ as $\mathbf{e}_{12}$:

# %%
a ^ b

# %% [markdown]
# It is the grade-2 part of the product $\vec{\mathbf{a}} * \vec{\mathbf{b}}$. The
# difference between the two:

# %%
grade_2_part: MultiVectorBase = (a * b).r_vector_part(2)
show_difference(grade_2_part, a ^ b)

# %% [markdown]
# It is also $\vec{\mathbf{a}}$ times the rejection of $\vec{\mathbf{b}}$ from
# $\vec{\mathbf{a}}$. The difference:

# %%
show_difference((a * b.rejected_away_from(a)).simplified(), a ^ b)

# %% [markdown]
# The order matters: $\vec{\mathbf{b}} \wedge \vec{\mathbf{a}}
# = -\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}$. Their sum:

# %%
(b ^ a) + (a ^ b)

# %% [markdown]
# The values used to draw the figure. Change them and rerun.

# %%
values_plane: list[tuple[sympy.Symbol, Real]] = [
    *values_for(a, [2, 1]),
    *values_for(b, [0.5, 1.5]),
]

# %% [markdown]
# Drawn at those values. The number in $\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}$ is the
# area of the parallelogram, with a plus sign when the turn from $\vec{\mathbf{a}}$ to
# $\vec{\mathbf{b}}$ is counterclockwise. At these values the wedge is:

# %%
at_values(a ^ b, values_plane)

# %% tags=["remove-input"]
P_A: Point = point(coordinates=list(at_values(a, values_plane)))
P_B: Point = point(coordinates=list(at_values(b, values_plane)))
fig_plane: PendingFigure
with scene_around(points=[P_A, P_B, P_A + P_B]) as fig_plane:
    patch(corners=[Point(x=0, y=0), P_A, P_A + P_B, P_B])
    angle_mark(first=P_A, second=P_B, text=r"$\theta$", turn=True)
    arrow(head=P_A, color=BLACK, text=r"$\vec{\mathbf{a}}$", align=LabelPos.b)
    arrow(
        head=P_B,
        color=BLACK,
        text=r"$\vec{\mathbf{b}}$",
        offset=Point(x=-6, y=4),
        align=LabelPos.l,
    )
    note(
        at=0.5 * (P_A + P_B),
        text=r"$\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}$",
    )
fig_plane

# %% [markdown]
# The magnitude of the wedge is one leg of a right triangle. Scale the triangle of
# $\vec{\mathbf{b}}$ over $\vec{\mathbf{a}}$ by the length of $\vec{\mathbf{a}}$: the
# blue leg, at a right angle to $\vec{\mathbf{a}}$, has length
# $|\vec{\mathbf{a}}| * |\vec{\mathbf{b}}| * \sin\theta$, the area of the
# parallelogram. The other leg, in gray, is the dot product
# ({doc}`reference-dot-product`), and the hypotenuse is
# $|\vec{\mathbf{a}}| * |\vec{\mathbf{b}}|$, the magnitude of the product
# ({doc}`reference-geometric-product`).

# %% tags=["remove-input"]
fig_triangle: PendingFigure
with scene_around(
    points=[P_A, P_B, *product_triangle_corners(first=P_A, second=P_B)]
) as fig_triangle:
    product_triangle(first=P_A, second=P_B, dot_leg=False)
fig_triangle

# %% [markdown]
# ### A vector and a bivector
#
# The plane has no grade 3, so the wedge of a vector and a bivector is zero:

# %%
a ^ (a ^ b)

# %% [markdown]
# ## Space
#
# ### Two vectors
#
# $$
# \vec{\mathbf{p}} \wedge \vec{\mathbf{q}}
#   = \langle \vec{\mathbf{p}} * \vec{\mathbf{q}} \rangle_2
# $$
#
# The first vector, $\vec{\mathbf{p}}$:

# %%
p: g3.Vector = g3.G.symbolic_vector(prefix="p")
q: g3.Vector = g3.G.symbolic_vector(prefix="q")
p

# %% [markdown]
# and the second, $\vec{\mathbf{q}}$:

# %%
q

# %% [markdown]
# The wedge product, in coordinates. It has a part in each coordinate plane; each number
# is the signed area of the parallelogram's shadow on that plane:

# %%
B: g3.Bivector = p ^ q
B

# %% [markdown]
# As in the plane, it is the grade-2 part of the product. The difference:

# %%
grade_2_part_space: MultiVectorBase = (p * q).r_vector_part(2)
show_difference(grade_2_part_space, B)

# %% [markdown]
# ### A vector and a bivector, and three vectors
#
# With $B = \vec{\mathbf{p}} \wedge \vec{\mathbf{q}}$:
#
# $$
# \vec{\mathbf{w}} \wedge B = \langle \vec{\mathbf{w}} * B \rangle_3
#   = \vec{\mathbf{w}} \wedge \vec{\mathbf{p}} \wedge \vec{\mathbf{q}}
#   = \det(\vec{\mathbf{w}}, \vec{\mathbf{p}}, \vec{\mathbf{q}})
#   * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2 * \vec{\mathbf{e}}_3
# $$
#
# The vector, $\vec{\mathbf{w}}$:

# %%
w: g3.Vector = g3.G.symbolic_vector(prefix="w")
w

# %% [markdown]
# Its wedge with $B$, in coordinates. gacalc prints the unit of volume
# $\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2 * \vec{\mathbf{e}}_3$ as $\mathbf{e}_{123}$:

# %%
volume_element: g3.Trivector = (w ^ B).simplified()
volume_element

# %% [markdown]
# The number in it is the signed volume of the box the three vectors span, the
# determinant $\det(\vec{\mathbf{w}}, \vec{\mathbf{p}}, \vec{\mathbf{q}})$, which gacalc
# computes as `w.signed_volume(p, q)`. The difference:

# %%
show_difference(volume_element, g3.Scalar(w.signed_volume(p, q)) * g3.e_123)

# %% [markdown]
# The values used to draw the figure. Change them and rerun.

# %%
values_space: list[tuple[sympy.Symbol, Real]] = [
    *values_for(p, [2, 0.5, 0]),
    *values_for(q, [0, 2, 0.5]),
    *values_for(w, [0.25, -0.75, 1.5]),
]
LOWER_LEFT: Point = Point(x=-2.6, y=-1.6)
UPPER_RIGHT: Point = Point(x=4.6, y=3.4)

# %% [markdown]
# Drawn at those values: the parallelogram $\vec{\mathbf{p}} \wedge \vec{\mathbf{q}}$
# shaded, and the box that $\vec{\mathbf{w}}$ sweeps it into.

# %% tags=["remove-input"]
P_P: Point = point(coordinates=list(at_values(p, values_space)))
P_Q: Point = point(coordinates=list(at_values(q, values_space)))
P_W: Point = point(coordinates=list(at_values(w, values_space)))
fig_space: PendingFigure
with scene_3d(lower_left=LOWER_LEFT, upper_right=UPPER_RIGHT) as fig_space:
    coordinate_grid()
    patch(corners=[Point(x=0, y=0, z=0), P_P, P_P + P_Q, P_Q])
    angle_mark(first=P_P, second=P_Q, text=r"$\theta$", turn=True)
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
    note(
        at=0.5 * (P_P + P_Q),
        text=r"$\vec{\mathbf{p}} \wedge \vec{\mathbf{q}}$",
    )
fig_space

# %% [markdown]
# ## Taught in
#
# - The plane: {doc}`../product-from-projection`; and {doc}`../bootstrap-product`,
#   equation {eq}`eq-bootstrap-dot-wedge-proj-rej`.
# - Space: {doc}`../projection-rejection-3d`, {doc}`../dual-3d` and
#   {doc}`../proof-reciprocal-frame`.
