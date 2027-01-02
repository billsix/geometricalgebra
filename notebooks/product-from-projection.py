# ---
# jupyter:
#   jupytext:
#     text_representation:
#       extension: .py
#       format_name: percent
#       format_version: '1.3'
#       jupytext_version: 1.19.6
#   kernelspec:
#     display_name: Python 3 (ipykernel)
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
# chapter give. Numbers appear only to draw the figures. Each check is a chain of
# equalities from one side to the other.

# %%
# twin: GacalcProofs.G2.wedge_sides_eq_surveyor
import sympy

from gacalc.base import Real
from gacalc.epixscene.figures import product_from_projection as figures
from gacalc.functions import InvertibleFunction
from gacalc.g2 import Bivector, G, Vector, Versor, e_1, e_2
from gacalc.naturalbasis import rotation_from_to
from gacalc.nbdisplay import (
    at_values,
    show_equal,
    show_mult,
    values_for,
)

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
# $R_{\vec{\mathbf{a}}}^{\vec{\mathbf{e}}_1}$, from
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
figures.landed(
    b=b,
    a=a,
    b_landed=b_landed,
    a_landed=R(a),
    along=G.from_real(b_prime_1) * e_1,
    values=values,
)

# %% [markdown]
# ## Times $|\vec{\mathbf{a}}|$, they are the dot product and the signed area
#
# $|\vec{\mathbf{a}}| * b'_1$:

# %%
a_times_x: Real = sympy.simplify(sympy.sympify(a.magnitude() * b_prime_1))
a_times_x

# %% [markdown]
# It equals $b_1 * a_1 + b_2 * a_2$:

# %%
show_equal(
    r"|\vec{\mathbf{a}}| * b'_1",
    a_times_x,
    b_1 * a_1 + b_2 * a_2,
    r"b_1 * a_1 + b_2 * a_2",
)

# %% [markdown]
# $|\vec{\mathbf{a}}| * b'_2$:

# %%
a_times_y: Real = sympy.simplify(sympy.sympify(a.magnitude() * b_prime_2))
a_times_y

# %% [markdown]
# It equals $a_1 * b_2 - a_2 * b_1$:

# %%
show_equal(
    r"|\vec{\mathbf{a}}| * b'_2",
    a_times_y,
    a_1 * b_2 - a_2 * b_1,
    r"a_1 * b_2 - a_2 * b_1",
)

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
# It equals the built object:

# %%
show_equal(
    r"\vec{\mathbf{a}} * \vec{\mathbf{b}}",
    product,
    built,
    r"\text{the product built here}",
)

# %% [markdown]
# ## The two parts are the dot and the wedge
#
# The plain-number part is the dot product $\vec{\mathbf{a}} \cdot \vec{\mathbf{b}}$:

# %%
dot: Real = a.dot(b).scalar_part()
dot

# %% [markdown]
# It equals $|\vec{\mathbf{a}}| * b'_1$:

# %%
show_equal(
    r"\vec{\mathbf{a}} \cdot \vec{\mathbf{b}}",
    dot,
    a.magnitude() * b_prime_1,
    r"|\vec{\mathbf{a}}| * b'_1",
)

# %% [markdown]
# The $\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2$ part is the wedge
# $\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}$:

# %%
wedge: Bivector = a ^ b
wedge

# %% [markdown]
# It equals $|\vec{\mathbf{a}}| * b'_2 * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2$:

# %%
show_equal(
    r"\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}",
    wedge,
    G.from_real(a.magnitude() * b_prime_2) * (Vector.e_1 * Vector.e_2),
    r"|\vec{\mathbf{a}}| * b'_2 * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2",
)

# %% [markdown]
# Together they are the product.
# $\vec{\mathbf{a}} \cdot \vec{\mathbf{b}} + \vec{\mathbf{a}} \wedge \vec{\mathbf{b}}$:

# %%
(G.from_real(dot) + wedge).simplified()

# %% [markdown]
# It equals $\vec{\mathbf{a}} * \vec{\mathbf{b}}$:

# %%
show_equal(
    r"\vec{\mathbf{a}} * \vec{\mathbf{b}}",
    product,
    G.from_real(dot) + wedge,
    r"\vec{\mathbf{a}} \cdot \vec{\mathbf{b}} + \vec{\mathbf{a}} \wedge \vec{\mathbf{b}}",
)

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
# ### The angle: one point of the unit circle
#
# The dot product over $|\vec{\mathbf{a}}| * |\vec{\mathbf{b}}|$ is the cosine of the
# angle from $\vec{\mathbf{a}}$ to $\vec{\mathbf{b}}$:

# %%
cosine: Real = a.dot(b).scalar_part() / (a.magnitude() * b.magnitude())
cosine

# %% [markdown]
# and the wedge's number over the same lengths is its sine, with a sign:

# %%
sine: Real = a.wedge(b).coefficient(Bivector.e_12) / (a.magnitude() * b.magnitude())
sine

# %% [markdown]
# Their squares add to $1$, so the two numbers are a point of the unit circle, which is
# at exactly one angle:

# %%
show_equal(
    r"\cos(\theta)^2 + \sin(\theta)^2",
    sympy.simplify(sympy.sympify(cosine**2 + sine**2)),
    sympy.Integer(1),
)

# %% [markdown]
# `atan2` reads that angle from the two numbers. At the plot values, from
# $\vec{\mathbf{a}}$ to $\vec{\mathbf{b}}$:

# %%
at_values(sympy.atan2(sine, cosine), values)

# %% [markdown]
# and from $\vec{\mathbf{b}}$ to $\vec{\mathbf{a}}$, the same turn the other way:

# %%
at_values(sympy.atan2(-sine, cosine), values)

# %% [markdown]
# ### Perpendicular: the quarter turn of a side has dot product 0 with it
#
# The perpendicular bisector of the segment from $\vec{\mathbf{a}}$ to
# $\vec{\mathbf{b}}$ runs along the quarter turn of
# $\vec{\mathbf{b}} - \vec{\mathbf{a}}$. Before running the cell, predict the dot
# product of the side with its quarter turn.
# $(\vec{\mathbf{b}} - \vec{\mathbf{a}}) \cdot R_{\pi/2}(\vec{\mathbf{b}} - \vec{\mathbf{a}})$:

# %%
side_dot_turn: Real = (b - a).dot((b - a).rotate_90_degrees()).scalar_part()
side_dot_turn

# %% [markdown]
# It is $0$:

# %%
show_equal(side_dot_turn, 0)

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
# They are equal:

# %%
show_equal(from_a, from_b)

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
# They are equal:

# %%
show_equal(sides_wedge, surveyor)

# %% [markdown]
# At the plot values, the triangle's area,
# $\frac{1}{2} * |(\vec{\mathbf{b}} - \vec{\mathbf{a}}) \wedge (\vec{\mathbf{c}} - \vec{\mathbf{a}})|$:

# %%
at_values(sides_wedge.magnitude() / 2, values_with_c)

# %% [markdown]
# Drawn at the plot values: the angle at $\vec{\mathbf{a}}$ between the sides
# toward $\vec{\mathbf{b}}$ and toward $\vec{\mathbf{c}}$, and the triangle they
# close, labeled with its area.

# %%
figures.triangle(a=a, b=b, c=c, area=sides_wedge.magnitude() / 2, values=values_with_c)
