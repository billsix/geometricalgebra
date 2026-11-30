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
# # Reference: The Geometric Product
#
# The geometric product is the one multiplication every other operation in this book is
# built from. In every dimension it is fixed by three rules:
#
# $$
# \vec{\mathbf{e}}_i * \vec{\mathbf{e}}_i = 1, \qquad
# \vec{\mathbf{e}}_i * \vec{\mathbf{e}}_j = -\vec{\mathbf{e}}_j * \vec{\mathbf{e}}_i
# \ (i \neq j), \qquad \text{distributive and associative}
# $$
#
# In gacalc it is `A * B`.
#
# This page is for looking things up. For the plane and for space it gives the products
# of the basis, the product of two vectors in coordinates, and a figure. The pages that
# teach the product are listed at the end.

# %%
import sympy

from gacalc import g2, g3
from gacalc.base import Real
from gacalc.epixscene.bootstrap_live import BLACK, scene_around
from gacalc.epixscene.frame_scene import (
    GREEN,
    LabelPos,
    PendingFigure,
    Point,
    angle_mark,
    arrow,
    dashed_arrow,
    note,
    patch,
    point,
    product_triangle,
    product_triangle_corners,
    right_angle,
)
from gacalc.nbdisplay import at_values, show_difference, show_mult, values_for

# %% [markdown]
# ## The plane
#
# ### The basis
#
# Two different basis vectors multiply to the unit of area,
# $\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2$, which gacalc prints as $\mathbf{e}_{12}$:

# %%
g2.e_1 * g2.e_2

# %% [markdown]
# In the other order the sign changes:

# %%
g2.e_2 * g2.e_1

# %% [markdown]
# The unit of area times itself is $-1$:

# %%
g2.e_12 * g2.e_12

# %% [markdown]
# A basis vector times the unit of area is the other basis vector, a quarter turn away:

# %%
g2.e_1 * g2.e_12

# %% [markdown]
# and

# %%
g2.e_2 * g2.e_12

# %% [markdown]
# ### Two vectors
#
# $$
# \vec{\mathbf{a}} * \vec{\mathbf{b}}
#   = \vec{\mathbf{a}} \cdot \vec{\mathbf{b}} + \vec{\mathbf{a}} \wedge \vec{\mathbf{b}}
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
# Their product, term by term: each term of $\vec{\mathbf{a}}$ times each term of
# $\vec{\mathbf{b}}$, reduced with the rules above.

# %%
show_mult(a, b)

# %% [markdown]
# The product, in coordinates: a plain number and a multiple of the unit of area.

# %%
a * b

# %% [markdown]
# The plain number is the dot product and the other part is the wedge. The difference
# between the product and their sum:

# %%
show_difference(a * b, a.dot(b) + (a ^ b))

# %% [markdown]
# The values used to draw the figure. Change them and rerun.

# %%
values_plane: list[tuple[sympy.Symbol, Real]] = [
    *values_for(a, [2, 1]),
    *values_for(b, [0.5, 1.5]),
]

# %% [markdown]
# Drawn at those values. The plain number in the product is the length of
# $\vec{\mathbf{a}}$ times the length of the green arrow, the part of
# $\vec{\mathbf{b}}$ along $\vec{\mathbf{a}}$. The other number is the area of the
# shaded parallelogram. At these values the product is:

# %%
at_values(a * b, values_plane)

# %% tags=["remove-input"]
P_A: Point = point(coordinates=list(at_values(a, values_plane)))
P_B: Point = point(coordinates=list(at_values(b, values_plane)))
P_ALONG: Point = point(coordinates=list(at_values(b.projected_onto(a), values_plane)))
fig_plane: PendingFigure
with scene_around(points=[P_A, P_B, P_A + P_B]) as fig_plane:
    patch(corners=[Point(x=0, y=0), P_A, P_A + P_B, P_B])
    angle_mark(first=P_A, second=P_B, text=r"$\theta$", turn=True)
    arrow(head=P_ALONG, color=GREEN, width=3.2)
    arrow(head=P_A, color=BLACK, text=r"$\vec{\mathbf{a}}$", align=LabelPos.b)
    arrow(
        head=P_B,
        color=BLACK,
        text=r"$\vec{\mathbf{b}}$",
        offset=Point(x=-6, y=4),
        align=LabelPos.l,
    )
    dashed_arrow(tail=P_B, head=P_ALONG)
    right_angle(corner=P_ALONG, toward_a=-1 * P_ALONG, toward_b=P_B - P_ALONG)
    note(
        at=0.5 * (P_A + P_B) + Point(x=0.3, y=0.3),
        text=r"$\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}$",
    )
fig_plane

# %% [markdown]
# ### The size of the product
#
# The two parts of the product are the two legs of a right triangle, and the lengths of
# the vectors multiplied are its hypotenuse:
#
# $$
# |\vec{\mathbf{a}} * \vec{\mathbf{b}}|^2
#   = (\vec{\mathbf{a}} \cdot \vec{\mathbf{b}})^2
#     + |\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}|^2
#   = |\vec{\mathbf{a}}|^2 * |\vec{\mathbf{b}}|^2 * (\cos^2\theta + \sin^2\theta)
#   = |\vec{\mathbf{a}}|^2 * |\vec{\mathbf{b}}|^2
# $$
#
# The square of the dot product plus the square of the wedge's magnitude, in
# coordinates:

# %%
parts_squared: sympy.Expr = sympy.expand(
    sympy.sympify(a.dot(b).scalar_part()) ** 2 + (a ^ b).magnitude() ** 2
)
parts_squared

# %% [markdown]
# That is the product of the two squared lengths. The difference between the two:

# %%
show_difference(parts_squared, a.magnitude() ** 2 * b.magnitude() ** 2)

# %% [markdown]
# Drawn at the plot values. Scale the triangle of $\vec{\mathbf{b}}$ over
# $\vec{\mathbf{a}}$ by the length of $\vec{\mathbf{a}}$. Its green leg, along
# $\vec{\mathbf{a}}$, is the dot product. Its blue leg, at a right angle to
# $\vec{\mathbf{a}}$, is the magnitude of the wedge. Its hypotenuse, in purple, is
# $|\vec{\mathbf{a}}| * |\vec{\mathbf{b}}|$. The Pythagorean theorem on this triangle
# is the formula above, and it is $\cos^2\theta + \sin^2\theta = 1$ scaled by
# $|\vec{\mathbf{a}}|^2 * |\vec{\mathbf{b}}|^2$. The same triangle is drawn on
# {doc}`reference-dot-product`, which is about the green leg, and on
# {doc}`reference-wedge-product`, which is about the blue one.

# %% tags=["remove-input"]
fig_size: PendingFigure
with scene_around(
    points=[P_A, P_B, *product_triangle_corners(first=P_A, second=P_B)]
) as fig_size:
    product_triangle(first=P_A, second=P_B)
fig_size

# %% [markdown]
# ## Space
#
# ### The basis
#
# Each pair of different basis vectors multiplies to the unit of area of a coordinate
# plane, and each of those squares to $-1$:

# %%
g3.e_12 * g3.e_12

# %% [markdown]
# The product of all three basis vectors is the unit of volume,
# $I = 1 * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2 * \vec{\mathbf{e}}_3$, which gacalc
# prints as $\mathbf{e}_{123}$:

# %%
g3.e_1 * g3.e_2 * g3.e_3

# %% [markdown]
# It also squares to $-1$:

# %%
g3.e_123 * g3.e_123

# %% [markdown]
# ### Two vectors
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
# Their product, in coordinates: a plain number and a part in each coordinate plane.

# %%
p * q

# %% [markdown]
# As in the plane, it is the dot product plus the wedge. The difference:

# %%
show_difference(p * q, p.dot(q) + (p ^ q))

# %% [markdown]
# The unit of volume commutes with every vector, so with every multivector. The
# difference between $I * \vec{\mathbf{p}}$ and $\vec{\mathbf{p}} * I$:

# %%
show_difference(g3.e_123 * p, p * g3.e_123)

# %% [markdown]
# The figures for the two parts in space are on {doc}`reference-dot-product` and
# {doc}`reference-wedge-product`.
#
# ## Taught in
#
# - The plane: {doc}`../geometric-product`; {doc}`../defining-g2`; and
#   {doc}`../bootstrap-product`, equation {eq}`eq-bootstrap-product`.
# - Space: {doc}`../three-dimensions` and {doc}`../blade-square-sign`.
