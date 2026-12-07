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
# # The geometric product from projection and rejection — calculations
#
# Companion to the *Geometric Product from Projection and Rejection* chapter. Measured
# against $\vec{\mathbf{a}}$, the vector $\vec{\mathbf{b}}$ has two numbers: how far it
# reaches along $\vec{\mathbf{a}}$ and how far across. Rotate $\vec{\mathbf{a}}$ onto
# the $\vec{\mathbf{e}}_1$ axis, as in the projection proof, and those are the
# coordinates $(b'_1, b'_2)$ where $\vec{\mathbf{b}}$ lands. This notebook checks, with
# every coordinate a symbol, that
#
# $$\vec{\mathbf{a}} * \vec{\mathbf{b}} = |\vec{\mathbf{a}}| * (b'_1 + b'_2 * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2),$$
#
# and that this is the same product the multiplication rules of the geometric-product
# chapter give. Numbers appear only to draw the figures. Each check shows both sides,
# then their difference.

# %%
# twin: GacalcProofs.G2.wedge_sides_eq_surveyor
import sympy

from gacalc.base import Real
from gacalc.epixscene.bootstrap_live import (
    BLACK,
    BLUE,
    GREEN,
    PURPLE,
    LabelPos,
    PendingFigure,
    Point,
    angle_mark,
    arrow,
    dashed_arrow,
    note,
    point,
    right_angle,
    scene_around,
)
from gacalc.epixscene.frame_scene import line, patch
from gacalc.functions import InvertibleFunction
from gacalc.g2 import Bivector, G, Vector, Versor, e_1, e_2
from gacalc.nbdisplay import at_values, show_difference, show_mult, values_for
from gacalc.standardposition import rotation_from_to

# %% [markdown]
# Two general vectors:

# %%
b_1: sympy.Symbol
b_2: sympy.Symbol
a_1: sympy.Symbol
a_2: sympy.Symbol
b_1, b_2, a_1, a_2 = sympy.symbols("b_1 b_2 a_1 a_2", real=True)
b: Vector = G.from_real(b_1) * e_1 + G.from_real(b_2) * e_2
b

# %% [markdown]
# and $\vec{\mathbf{a}}$:

# %%
a: Vector = G.from_real(a_1) * e_1 + G.from_real(a_2) * e_2
a

# %% [markdown]
# The values used to draw the figures. Change them and rerun.

# %%
values: list[tuple[sympy.Symbol, Real]] = [(b_1, 1), (b_2, 2), (a_1, 2), (a_2, 1)]

# %% [markdown]
# ## Where $\vec{\mathbf{b}}$ lands when $\vec{\mathbf{a}}$ is rotated onto the $\vec{\mathbf{e}}_1$ axis
#
# The rotation is the projection proof's
# $\vec{\mathbf{r}}(\Box; \vec{\mathbf{a}}, \vec{\mathbf{e}}_1)$, from
# $\vec{\mathbf{a}}$'s direction to $\vec{\mathbf{e}}_1$'s (`rotation_from_to`):

# %%
R: InvertibleFunction[Vector] = rotation_from_to(a, e_1)
R

# %% [markdown]
# It carries $\vec{\mathbf{b}}$ to $(b'_1, b'_2)$: $b'_1$, how far $\vec{\mathbf{b}}$
# reaches along $\vec{\mathbf{a}}$ (the projection), and $b'_2$, how far it reaches
# across $\vec{\mathbf{a}}$ (the rejection).

# %%
b_landed: Vector = R(b).simplified()
b_landed

# %% [markdown]
# $b'_1$:

# %%
b_prime_1: Real = b_landed.coefficient(e_1)
b_prime_1

# %% [markdown]
# $b'_2$:

# %%
b_prime_2: Real = b_landed.coefficient(e_2)
b_prime_2

# %% [markdown]
# At the plot values, where $\vec{\mathbf{b}}$ lands:

# %%
at_values(b_landed, values)

# %% [markdown]
# Drawn at the plot values:

# %%
P_B: Point = point(coordinates=list(at_values(b, values)))
P_A: Point = point(coordinates=list(at_values(a, values)))
P_B_LANDED: Point = point(coordinates=list(at_values(b_landed, values)))
P_A_LANDED: Point = point(coordinates=list(at_values(R(a), values)))
P_ALONG: Point = point(
    coordinates=list(at_values(G.from_real(b_prime_1) * e_1, values))
)
fig_landed: PendingFigure
with scene_around(points=[P_B, P_A, P_B_LANDED, P_A_LANDED]) as fig_landed:
    angle_mark(first=P_A_LANDED, second=P_B_LANDED, text=r"$\theta$", turn=True)
    dashed_arrow(
        tail=Point(x=0, y=0),
        head=P_B,
        color=BLACK,
        text=r"$\vec{\mathbf{b}}$",
    )
    dashed_arrow(
        tail=Point(x=0, y=0),
        head=P_A,
        color=BLACK,
        text=r"$\vec{\mathbf{a}}$",
    )
    arrow(
        head=P_A_LANDED,
        color=BLACK,
        text=r"$|\vec{\mathbf{a}}| * \vec{\mathbf{e}}_1$",
        offset=Point(x=0, y=-10),
        align=LabelPos.b,
    )
    arrow(head=P_B_LANDED, color=BLACK, text=r"$\vec{\mathbf{b}}'$")
    arrow(head=P_ALONG, color=GREEN, width=2.4)
    note(
        at=0.5 * P_ALONG,
        text=r"$b'_1$",
        color=GREEN,
        # above the leg: the e_1 label is below it
        offset=Point(x=0, y=8),
        align=LabelPos.t,
    )
    arrow(head=P_B_LANDED, tail=P_ALONG, color=BLUE)
    note(
        at=0.5 * (P_ALONG + P_B_LANDED),
        text=r"$b'_2$",
        color=BLUE,
        offset=Point(x=6, y=0),
        align=LabelPos.r,
    )
    right_angle(corner=P_ALONG, toward_a=P_A_LANDED, toward_b=P_B_LANDED - P_ALONG)
fig_landed

# %% [markdown]
# ## Times $|\vec{\mathbf{a}}|$, they are the dot product and the signed area
#
# $|\vec{\mathbf{a}}| * b'_1$:

# %%
a_times_x: Real = sympy.simplify(sympy.sympify(a.magnitude() * b_prime_1))
a_times_x

# %% [markdown]
# Its difference from $b_1 * a_1 + b_2 * a_2$:

# %%
show_difference(a_times_x, b_1 * a_1 + b_2 * a_2)

# %% [markdown]
# $|\vec{\mathbf{a}}| * b'_2$:

# %%
a_times_y: Real = sympy.simplify(sympy.sympify(a.magnitude() * b_prime_2))
a_times_y

# %% [markdown]
# Its difference from $a_1 * b_2 - a_2 * b_1$:

# %%
show_difference(a_times_y, a_1 * b_2 - a_2 * b_1)

# %% [markdown]
# ## The product built from them is gacalc's geometric product
#
# Put the two numbers into one object, the projection part as a plain number and the
# rejection part as a multiple of $\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2$:

# %%
built: Versor = (
    G.from_real(a.magnitude())
    * (Versor.from_real(b_prime_1) + G.from_real(b_prime_2) * (Vector.e_1 * Vector.e_2))
).simplified()
built

# %% [markdown]
# The same product by the multiplication rules, term by term. First at the plot
# values:

# %%
show_mult(at_values(a, values), at_values(b, values))

# %% [markdown]
# Then with every coordinate a symbol:

# %%
show_mult(a, b)

# %% [markdown]
# $\vec{\mathbf{a}} * \vec{\mathbf{b}}$:

# %%
product: Versor = (a * b).simplified()
product

# %% [markdown]
# Its difference from the built object:

# %%
show_difference(product, built)

# %% [markdown]
# ## The two parts are the dot and the wedge
#
# The plain-number part is the dot product $\vec{\mathbf{a}} \cdot \vec{\mathbf{b}}$:

# %%
dot: Real = a.dot(b).scalar_part()
dot

# %% [markdown]
# Its difference from $|\vec{\mathbf{a}}| * b'_1$:

# %%
show_difference(dot, a.magnitude() * b_prime_1)

# %% [markdown]
# The $\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2$ part is the wedge
# $\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}$:

# %%
wedge: Bivector = a ^ b
wedge

# %% [markdown]
# Its difference from
# $|\vec{\mathbf{a}}| * b'_2 * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2$:

# %%
show_difference(
    wedge, G.from_real(a.magnitude() * b_prime_2) * (Vector.e_1 * Vector.e_2)
)

# %% [markdown]
# Together they are the product.
# $\vec{\mathbf{a}} \cdot \vec{\mathbf{b}} + \vec{\mathbf{a}} \wedge \vec{\mathbf{b}}$:

# %%
(G.from_real(dot) + wedge).simplified()

# %% [markdown]
# Its difference from $\vec{\mathbf{a}} * \vec{\mathbf{b}}$:

# %%
show_difference(product, G.from_real(dot) + wedge)

# %% [markdown]
# ## Angle, area and perpendicular, from the dot and the wedge
#
# The chapter's last section reads a geometry textbook's angle, perpendicular and area
# off the two parts of the product. A third point $\vec{\mathbf{c}}$ makes a triangle
# $\vec{\mathbf{a}}, \vec{\mathbf{b}}, \vec{\mathbf{c}}$:

# %%
c: Vector = G.symbolic_vector(prefix="c")
c

# %% [markdown]
# Its value for the figures, added to the others:

# %%
values_with_c: list[tuple[sympy.Symbol, Real]] = [
    *values,
    *values_for(c, [3, 3]),
]

# %% [markdown]
# ### Perpendicular: the quarter turn of a side has dot product 0 with it
#
# The perpendicular bisector of the segment from $\vec{\mathbf{a}}$ to
# $\vec{\mathbf{b}}$ runs along the quarter turn of
# $\vec{\mathbf{b}} - \vec{\mathbf{a}}$. Before running the cell, predict the dot
# product of the side with its quarter turn.
# $(\vec{\mathbf{b}} - \vec{\mathbf{a}}) \cdot \vec{\mathbf{r}}(\vec{\mathbf{b}} - \vec{\mathbf{a}}; \pi/2)$:

# %%
side_dot_turn: Real = (b - a).dot((b - a).rotate_90_degrees()).scalar_part()
side_dot_turn

# %% [markdown]
# Its difference from $0$, term by term:

# %%
show_difference(side_dot_turn, 0)

# %% [markdown]
# Every point of the perpendicular bisector is as far from $\vec{\mathbf{a}}$ as from
# $\vec{\mathbf{b}}$. A point on it, $t$ steps along the quarter turn from the
# midpoint:

# %%
t: sympy.Symbol = sympy.Symbol("t", real=True)
on_bisector: Vector = (a + b) / 2 + G.from_real(t) * (b - a).rotate_90_degrees()
on_bisector

# %% [markdown]
# Its squared distance from $\vec{\mathbf{a}}$, the dot product of the trip with
# itself:

# %%
from_a: Real = (on_bisector - a).dot(on_bisector - a).scalar_part()
from_a

# %% [markdown]
# Its squared distance from $\vec{\mathbf{b}}$:

# %%
from_b: Real = (on_bisector - b).dot(on_bisector - b).scalar_part()
from_b

# %% [markdown]
# Their difference:

# %%
show_difference(from_a, from_b)

# %% [markdown]
# ### Area: the surveyor's formula
#
# The wedge of two sides from $\vec{\mathbf{a}}$,
# $(\vec{\mathbf{b}} - \vec{\mathbf{a}}) \wedge (\vec{\mathbf{c}} - \vec{\mathbf{a}})$,
# is the parallelogram on those sides; half its size is the triangle's area:

# %%
sides_wedge: Bivector = (b - a) ^ (c - a)
sides_wedge

# %% [markdown]
# Each corner wedged with the next,
# $\vec{\mathbf{a}} \wedge \vec{\mathbf{b}} + \vec{\mathbf{b}} \wedge \vec{\mathbf{c}} + \vec{\mathbf{c}} \wedge \vec{\mathbf{a}}$:

# %%
surveyor: Bivector = (a ^ b) + (b ^ c) + (c ^ a)
surveyor

# %% [markdown]
# Their difference:

# %%
show_difference(sides_wedge, surveyor)

# %% [markdown]
# At the plot values, the triangle's area,
# $\frac{1}{2} * |(\vec{\mathbf{b}} - \vec{\mathbf{a}}) \wedge (\vec{\mathbf{c}} - \vec{\mathbf{a}})|$:

# %%
at_values(sides_wedge.magnitude() / 2, values_with_c)

# %% [markdown]
# Drawn at the plot values: the angle at $\vec{\mathbf{a}}$ between the sides
# toward $\vec{\mathbf{b}}$ and toward $\vec{\mathbf{c}}$, and the triangle they
# close, labelled with its area.

# %%
P_C: Point = point(coordinates=list(at_values(c, values_with_c)))
fig_angle: PendingFigure
with scene_around(points=[P_A, P_B, P_C], basis=False) as fig_angle:
    patch(corners=[P_A, P_B, P_C])
    angle_mark(
        first=P_B - P_A,
        second=P_C - P_A,
        text=r"$\theta$",
        turn=True,
        corner=P_A,
    )
    line(tail=P_B, head=P_C)
    arrow(
        tail=P_A,
        head=P_B,
        color=GREEN,
        text=r"$\vec{\mathbf{b}} - \vec{\mathbf{a}}$",
        align=LabelPos.l,
    )
    arrow(
        tail=P_A,
        head=P_C,
        color=BLUE,
        text=r"$\vec{\mathbf{c}} - \vec{\mathbf{a}}$",
        align=LabelPos.t,
    )
    note(
        at=(1 / 3) * (P_A + P_B + P_C),
        text="$"
        + sympy.latex(at_values(sides_wedge.magnitude() / 2, values_with_c))
        + "$",
        color=PURPLE,
    )
fig_angle
