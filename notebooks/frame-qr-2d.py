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
# # Frames and QR in two dimensions — calculations
#
# Companion to the *Frames and QR* chapter. On graph paper the two axes are
# perpendicular, and a point's coordinates are read straight off them. A frame is a pair
# of slanted axes $\vec{\mathbf{v}}_1, \vec{\mathbf{v}}_2$; this notebook builds
# perpendicular axes $\vec{\mathbf{w}}_1, \vec{\mathbf{w}}_2$ from them, then uses those
# to read a point's coordinates in the slanted frame.
#
# Each section computes with gacalc's `Frame` (`gacalc.frame`) on symbolic coordinates,
# so every result is a formula for every frame, then draws it with ePiX, live, at the
# plot values. The colors are the same throughout: the frame $\vec{\mathbf{v}}_i$ is
# blue, the orthogonal $\vec{\mathbf{w}}_i$ green, the unit $\vec{\mathbf{u}}_i$ purple,
# and the target $\vec{\mathbf{y}}$ and its remainders red. The axes are drawn light and
# unlabelled: here $\vec{\mathbf{x}}$ and $\vec{\mathbf{y}}$ are vectors, the
# coordinates and the target of the frame's map. Each check is a chain of equalities
# from one side to the other.

# %%
import sympy

from gacalc.base import MultiVectorBase, Real
from gacalc.epixscene.figures import frame_qr_2d as figures
from gacalc.frame import Frame
from gacalc.functions import InvertibleFunction, MatrixBackend, inverse
from gacalc.g2 import G, Vector, e_1, e_2
from gacalc.nbdisplay import (
    at_values,
    show_equal,
)

# %% [markdown]
# ## A frame and its orthogonal set
#
# Two vectors, every coordinate a symbol. `Frame` keeps them as they are:

# %%
p: sympy.Symbol
q: sympy.Symbol
r: sympy.Symbol
t: sympy.Symbol
p, q, r, t = sympy.symbols("p q r t", real=True)
v_1: Vector = G.from_real(p) * e_1 + G.from_real(q) * e_2
v_1

# %% [markdown]
# and $\vec{\mathbf{v}}_2$:

# %%
v_2: Vector = G.from_real(r) * e_1 + G.from_real(t) * e_2
v_2

# %% [markdown]
# The values used to draw the figures in the first part of the notebook; the figures'
# frames are sized for these values. They are neither perpendicular nor of unit length.

# %%
values: list[tuple[sympy.Symbol, Real]] = [(p, 2), (q, 1), (r, 1), (t, 2)]

# %% [markdown]
# `orthogonal_vectors()` computes the orthogonal set:
# $\vec{\mathbf{w}}_1 = \vec{\mathbf{v}}_1$, and $\vec{\mathbf{w}}_2$ is
# $\vec{\mathbf{v}}_2$ with its part along $\vec{\mathbf{v}}_1$ rejected.
# $\vec{\mathbf{w}}_1$:

# %%
frame: Frame = Frame((v_1, v_2))
w_1: MultiVectorBase
w_2: MultiVectorBase
w_1, w_2 = frame.orthogonal_vectors()
w_1

# %% [markdown]
# $\vec{\mathbf{w}}_2$:

# %%
w_2 = w_2.simplified()
w_2

# %% [markdown]
# They are perpendicular, $\vec{\mathbf{w}}_1 \cdot \vec{\mathbf{w}}_2 = 0$:

# %%
sympy.simplify(sympy.sympify(w_1.dot(w_2).scalar_part()))

# %% [markdown]
# The unit vectors $\vec{\mathbf{u}}_i = \vec{\mathbf{w}}_i / |\vec{\mathbf{w}}_i|$
# (purple, short) are the orthonormal set. $\hat{\mathbf{u}}_1$:

# %%
u_1: MultiVectorBase
u_2: MultiVectorBase
u_1, u_2 = frame.orthonormal_vectors()
u_1 = u_1.simplified()
u_1

# %% [markdown]
# $\hat{\mathbf{u}}_2$:

# %%
u_2 = u_2.simplified()
u_2

# %% [markdown]
# Drawn at the plot values:

# %%
figures.orthogonal(v_1=v_1, v_2=v_2, w_2=w_2, u_1=u_1, u_2=u_2, values=values)

# %% [markdown]
# ## The coefficients are shadows
#
# `coefficients()` is the table
# $(\vec{\mathbf{w}}_j \cdot \vec{\mathbf{v}}_i) / |\vec{\mathbf{w}}_j|^2$: row $i$ says
# how much of each $\vec{\mathbf{w}}_j$ it takes to rebuild $\vec{\mathbf{v}}_i$. It is
# triangular, because $\vec{\mathbf{v}}_1 = \vec{\mathbf{w}}_1$ uses no
# $\vec{\mathbf{w}}_2$, and its diagonal is all ones, because each $\vec{\mathbf{v}}_i$
# is $\vec{\mathbf{w}}_i$ plus a part in the earlier directions.

# %%
table: sympy.Matrix = sympy.Matrix(frame.coefficients()).applyfunc(sympy.simplify)
table

# %% [markdown]
# The entry below the diagonal is the length of $\vec{\mathbf{v}}_2$'s shadow on
# $\vec{\mathbf{w}}_1$, in units of $|\vec{\mathbf{w}}_1|$:

# %%
c_21: Real = table.row(1)[0]
c_21

# %% [markdown]
# Rebuilding $\vec{\mathbf{v}}_2$ from the table,
# $c_{21} * \vec{\mathbf{w}}_1 + 1 * \vec{\mathbf{w}}_2$:

# %%
rebuilt_v_2: MultiVectorBase = (G.from_real(c_21) * w_1 + 1 * w_2).simplified()
rebuilt_v_2

# %% [markdown]
# It equals $\vec{\mathbf{v}}_2$:

# %%
show_equal(r"\vec{\mathbf{v}}_2", v_2, rebuilt_v_2, r"\text{rebuilt from the table}")

# %% [markdown]
# At the plot values, $c_{21}$:

# %%
at_values(c_21, values)

# %% [markdown]
# Drawn at the plot values:

# %%
figures.shadow(
    v_1=v_1,
    v_2=v_2,
    w_2=w_2,
    v_2_shadow=G.from_real(c_21) * w_1,
    c_21=c_21,
    values=values,
)

# %% [markdown]
# ## Area is base times height
#
# The parallelogram of $\vec{\mathbf{v}}_1$ and $\vec{\mathbf{v}}_2$ has base
# $|\vec{\mathbf{w}}_1|$ along $\vec{\mathbf{v}}_1$ and height $|\vec{\mathbf{w}}_2|$,
# the part of $\vec{\mathbf{v}}_2$ that sticks out of $\vec{\mathbf{v}}_1$'s line. Their
# product is the area, the magnitude of $\vec{\mathbf{v}}_1 \wedge \vec{\mathbf{v}}_2$.
# The base:

# %%
base: Real = w_1.magnitude()
base

# %% [markdown]
# the height:

# %%
height: Real = sympy.simplify(sympy.sympify(w_2.magnitude()))
height

# %% [markdown]
# base times height:

# %%
base_times_height: Real = sympy.simplify(sympy.sympify(base * height))
base_times_height

# %% [markdown]
# The area $|\vec{\mathbf{v}}_1 \wedge \vec{\mathbf{v}}_2|$:

# %%
area: Real = (v_1 ^ v_2).magnitude()
area

# %% [markdown]
# They are equal:

# %%
show_equal(r"\text{base} * \text{height}", base_times_height, area, r"\text{area}")

# %% [markdown]
# Drawn at the plot values:

# %%
figures.base_height(
    v_1=v_1,
    v_2=v_2,
    w_2=w_2,
    v_2_shadow=G.from_real(c_21) * w_1,
    base=base,
    height=height,
    area=area,
    values=values,
)

# %% [markdown]
# ## The forward map sends $\vec{\mathbf{e}}_i$ to $\vec{\mathbf{v}}_i$
#
# `to_invertible_function()` is the linear map
# $\vec{\mathbf{y}} = f(\vec{\mathbf{x}}) = x_1 * \vec{\mathbf{v}}_1 + x_2 * \vec{\mathbf{v}}_2$:
# it sends $\vec{\mathbf{e}}_1$ to $\vec{\mathbf{v}}_1$ and $\vec{\mathbf{e}}_2$ to
# $\vec{\mathbf{v}}_2$, so the unit square (gray) lands on the frame's parallelogram
# (purple). Its matrix has the $\vec{\mathbf{v}}_i$ as columns:

# %%
f: InvertibleFunction[MultiVectorBase] = frame.to_invertible_function()
F: sympy.Matrix = sympy.Matrix(
    f.to_matrix(G, n=2, backend=MatrixBackend.SYMPY)
).extract([0, 1], [0, 1])
F

# %% [markdown]
# Let $\vec{\mathbf{x}} = \vec{\mathbf{e}}_1$. Then $\vec{\mathbf{y}}$ is

# %%
f(1 * e_1 + 0 * e_2)

# %% [markdown]
# which is $\vec{\mathbf{v}}_1$:

# %%
show_equal(
    r"f(\vec{\mathbf{e}}_1)",
    f(1 * e_1 + 0 * e_2),
    v_1,
    r"\vec{\mathbf{v}}_1",
)

# %% [markdown]
# Let $\vec{\mathbf{x}} = \vec{\mathbf{e}}_2$. Then $\vec{\mathbf{y}}$ is

# %%
f(0 * e_1 + 1 * e_2)

# %% [markdown]
# which is $\vec{\mathbf{v}}_2$:

# %%
show_equal(
    r"f(\vec{\mathbf{e}}_2)",
    f(0 * e_1 + 1 * e_2),
    v_2,
    r"\vec{\mathbf{v}}_2",
)

# %% [markdown]
# Drawn at the plot values:

# %%
figures.forward(v_1=v_1, v_2=v_2, values=values)

# %% [markdown]
# ## $f = Q \circ R$
#
# QR splits $f$ into two steps. $R$ writes each $\vec{\mathbf{v}}_i$ in the orthonormal
# coordinates $\vec{\mathbf{u}}_j \cdot \vec{\mathbf{v}}_i$: it keeps
# $\vec{\mathbf{e}}_1$'s line, and its matrix is upper triangular because
# $\vec{\mathbf{v}}_1$ has no $\hat{\mathbf{u}}_2$ part. $Q$ then moves the plane so the
# $\vec{\mathbf{e}}_j$ land on the $\vec{\mathbf{u}}_j$. When the turn from
# $\vec{\mathbf{v}}_1$ to $\vec{\mathbf{v}}_2$ is counterclockwise, as in the figures,
# $Q$ is a rotation; when it is clockwise, $Q$ is a rotation and a flip. $Q$ is itself a
# frame's function, the frame of the $\vec{\mathbf{u}}_j$, and $R = Q^{-1} \circ f$.
# $R$'s matrix:

# %%
Q: InvertibleFunction[MultiVectorBase] = Frame((u_1, u_2)).to_invertible_function()
R: InvertibleFunction[MultiVectorBase] = inverse(Q) @ f
R_matrix: sympy.Matrix = (
    sympy.Matrix(R.to_matrix(G, n=2, backend=MatrixBackend.SYMPY))
    .extract([0, 1], [0, 1])
    .applyfunc(sympy.simplify)
)
R_matrix

# %% [markdown]
# $Q$'s matrix:

# %%
Q_matrix: sympy.Matrix = (
    sympy.Matrix(Q.to_matrix(G, n=2, backend=MatrixBackend.SYMPY))
    .extract([0, 1], [0, 1])
    .applyfunc(sympy.simplify)
)
Q_matrix

# %% [markdown]
# Whether $Q$ flips is the sign of the area its two columns span,
# $\hat{\mathbf{u}}_1 \wedge \hat{\mathbf{u}}_2$: $+1 * \vec{\mathbf{e}}_{12}$ for a
# rotation and $-1 * \vec{\mathbf{e}}_{12}$ for a rotation and a flip. It is the signed
# area $\vec{\mathbf{v}}_1 \wedge \vec{\mathbf{v}}_2$ over its own size:

# %%
(u_1 ^ u_2).simplified()

# %% [markdown]
# The frame of the figures is counterclockwise:

# %%
at_values(u_1 ^ u_2, values)

# %% [markdown]
# and with its two vectors exchanged it is clockwise:

# %%
clockwise_u_1: MultiVectorBase
clockwise_u_2: MultiVectorBase
clockwise_u_1, clockwise_u_2 = Frame((v_2, v_1)).orthonormal_vectors()
at_values(clockwise_u_1 ^ clockwise_u_2, values)

# %% [markdown]
# Their product $Q * R$:

# %%
QR_product: sympy.Matrix = (Q_matrix * R_matrix).applyfunc(sympy.simplify)
QR_product

# %% [markdown]
# beside $f$'s matrix, entry for entry the same:

# %%
sympy.Eq(QR_product, F.applyfunc(sympy.simplify), evaluate=False)

# %% [markdown]
# Drawn at the plot values:

# %%
figures.r_map(r_e_1=R(1 * e_1 + 0 * e_2), r_e_2=R(0 * e_1 + 1 * e_2), values=values)

# %% [markdown]
# Drawn at the plot values:

# %%
figures.qr(
    r_e_1=R(1 * e_1 + 0 * e_2),
    r_e_2=R(0 * e_1 + 1 * e_2),
    v_1=v_1,
    v_2=v_2,
    u_1=u_1,
    u_2=u_2,
    values=values,
)

# %% [markdown]
# ## The inverse, one peel at a time
#
# `f.inverse` recovers the coordinates $\vec{\mathbf{x}}$ from
# $\vec{\mathbf{y}} = f(\vec{\mathbf{x}})$ by
# peeling the frame from its last vector. The steps below use a second frame
# $\vec{\mathbf{v}}_1, \vec{\mathbf{v}}_2$ and a target $\vec{\mathbf{y}}$, every
# coordinate a symbol:

# %%
m_1: sympy.Symbol
m_2: sympy.Symbol
n_1: sympy.Symbol
n_2: sympy.Symbol
y_1: sympy.Symbol
y_2: sympy.Symbol
m_1, m_2, n_1, n_2, y_1, y_2 = sympy.symbols("m_1 m_2 n_1 n_2 y_1 y_2", real=True)
a_1: Vector = G.from_real(m_1) * e_1 + G.from_real(m_2) * e_2
a_1

# %% [markdown]
# and $\vec{\mathbf{a}}_2$:

# %%
a_2: Vector = G.from_real(n_1) * e_1 + G.from_real(n_2) * e_2
a_2

# %% [markdown]
# and $\vec{\mathbf{y}}$:

# %%
y: Vector = G.from_real(y_1) * e_1 + G.from_real(y_2) * e_2
y

# %% [markdown]
# The plot values for this part are the frame
# $\vec{\mathbf{v}}_1 = 2 * \vec{\mathbf{e}}_1$ and
# $\vec{\mathbf{v}}_2 = 1 * \vec{\mathbf{e}}_1 + 3 * \vec{\mathbf{e}}_2$, with
# $\vec{\mathbf{y}} = 3 * \vec{\mathbf{e}}_1 + 3 * \vec{\mathbf{e}}_2$, so every number
# in the figures is small and exact; the figures' frames are sized for them.

# %%
peel_values: list[tuple[sympy.Symbol, Real]] = [
    (m_1, 2),
    (m_2, 0),
    (n_1, 1),
    (n_2, 3),
    (y_1, 3),
    (y_2, 3),
]

# %% [markdown]
# The orthogonal set of this frame: $\vec{\mathbf{w}}_1$,

# %%
peel_frame: Frame = Frame((a_1, a_2))
b_1: MultiVectorBase
b_2: MultiVectorBase
b_1, b_2 = peel_frame.orthogonal_vectors()
b_1

# %% [markdown]
# and $\vec{\mathbf{w}}_2$:

# %%
b_2 = b_2.simplified()
b_2

# %% [markdown]
# $\vec{\mathbf{w}}_2$ is perpendicular to *every other* frame vector,
# $\vec{\mathbf{w}}_2 \cdot \vec{\mathbf{v}}_1 = 0$, so it can read off $x_2$ alone:

# %%
sympy.simplify(sympy.sympify(b_2.dot(a_1).scalar_part()))

# %% [markdown]
# $\vec{\mathbf{w}}_1$ is not perpendicular to $\vec{\mathbf{v}}_2$, so
# $\vec{\mathbf{w}}_1 \cdot \vec{\mathbf{y}}$ mixes both coordinates: the peel cannot
# start with $x_1$. $\vec{\mathbf{w}}_1 \cdot \vec{\mathbf{v}}_2$:

# %%
w_1_dot_v_2: Real = b_1.dot(a_2).scalar_part()
w_1_dot_v_2

# %% [markdown]
# **Step 0, the setup.** The frame (blue) and its parallelogram, the target
# $\vec{\mathbf{y}}$ (red), and the orthogonal set (green):
# $\vec{\mathbf{w}}_1 = \vec{\mathbf{v}}_1$, and $\vec{\mathbf{w}}_2$ at a right angle
# to $\vec{\mathbf{v}}_1$'s line.

# %%
figures.step_0(
    a_1=a_1, a_2=a_2, b_2=b_2, y=y, w_1_dot_v_2=w_1_dot_v_2, values=peel_values
)

# %% [markdown]
# **Step 1, read $x_2$.** Project $\vec{\mathbf{y}}$ onto $\vec{\mathbf{w}}_2$. Every
# earlier frame vector is perpendicular to $\vec{\mathbf{w}}_2$ and drops out, so the
# projection is $x_2$ copies of $\vec{\mathbf{w}}_2$: dividing it by
# $\vec{\mathbf{w}}_2$ reads $x_2$. The projection's length is $\vec{\mathbf{y}}$'s
# height above $\vec{\mathbf{v}}_1$'s line, and $|\vec{\mathbf{w}}_2|$ is
# $\vec{\mathbf{v}}_2$'s own height, so $x_2$ is two heights, one divided by the other.
# The projection:

# %%
y_onto_w_2: MultiVectorBase = y.projected_onto(onto=b_2).simplified()
y_onto_w_2

# %% [markdown]
# $x_2$:

# %%
x_2: Real = sympy.simplify(sympy.sympify((y_onto_w_2 / b_2).scalar_part()))
x_2

# %% [markdown]
# At the plot values:

# %%
at_values(x_2, peel_values)

# %% [markdown]
# Drawn at the plot values:

# %%
figures.step_1(a_1=a_1, a_2=a_2, b_2=b_2, y=y, x_2=x_2, values=peel_values)

# %% [markdown]
# **Step 2, remove $x_2 * \vec{\mathbf{v}}_2$.** Subtract $\vec{\mathbf{v}}_2$'s share:
# $\vec{\mathbf{y}}$ slides back along $\vec{\mathbf{v}}_2$ (dashed) and lands on
# $\vec{\mathbf{v}}_1$'s line. The remainder
# $\vec{\mathbf{r}} = \vec{\mathbf{y}} - x_2 * \vec{\mathbf{v}}_2$ is built from
# $\vec{\mathbf{v}}_1$ alone:

# %%
remainder: Vector = (y - G.from_real(x_2) * a_2).simplified()
remainder

# %% [markdown]
# At the plot values:

# %%
at_values(remainder, peel_values)

# %% [markdown]
# Drawn at the plot values:

# %%
figures.step_2(a_2=a_2, y=y, remainder=remainder, values=peel_values)

# %% [markdown]
# **Step 3, read $x_1$.** The one-vector frame $\vec{\mathbf{v}}_1$ is left, and its
# last orthogonal vector $\vec{\mathbf{w}}_1$ is perpendicular to every *other* vector
# in it (there are none). The same rule reads $x_1$:

# %%
x_1: Real = sympy.simplify(
    sympy.sympify((remainder.projected_onto(onto=b_1) / b_1).scalar_part())
)
x_1

# %% [markdown]
# The recovered coordinates $\vec{\mathbf{x}}$:

# %%
x: Vector = G.from_real(x_1) * e_1 + G.from_real(x_2) * e_2
x

# %% [markdown]
# At the plot values:

# %%
at_values(x, peel_values)

# %% [markdown]
# gacalc's inverse of the frame's map, applied to $\vec{\mathbf{y}}$:

# %%
g: InvertibleFunction[MultiVectorBase] = peel_frame.to_invertible_function()
g.inverse(y).simplified()

# %% [markdown]
# It equals the peeled $\vec{\mathbf{x}}$:

# %%
show_equal(g.inverse(y), x)

# %% [markdown]
# The map sends $\vec{\mathbf{x}}$ back to:

# %%
g(x).simplified()

# %% [markdown]
# That is $\vec{\mathbf{y}}$ again.

# %% [markdown]
# The recovered $\vec{\mathbf{x}}$ (black) is the point $f$ sends to $\vec{\mathbf{y}}$:
# $x_1 * \vec{\mathbf{v}}_1 + x_2 * \vec{\mathbf{v}}_2$, drawn tip to tail in blue, ends
# on $\vec{\mathbf{y}}$.

# %%
figures.step_3(
    a_1=a_1,
    a_2=a_2,
    b_1=b_1,
    y=y,
    remainder=remainder,
    x=x,
    x_1=x_1,
    x_2=x_2,
    values=peel_values,
)

# %% [markdown]
# ## The round trip, for every input
#
# For a symbolic $\vec{\mathbf{x}}$, `inverse(f) @ f` gives $\vec{\mathbf{x}}$ back
# unchanged, and `f @ inverse(f)` does the same for a symbolic $\vec{\mathbf{y}}$: the
# peel is exact, with no rounding. A general $\vec{\mathbf{x}}$:

# %%
general: Vector = G.symbolic_vector(prefix="x")
general

# %% [markdown]
# $f^{-1}(f(\vec{\mathbf{x}}))$, for the first
# frame:

# %%
(inverse(f) @ f)(general).simplified()

# %% [markdown]
# which is $\vec{\mathbf{x}}$:

# %%
show_equal(
    r"(f^{-1} \circ f)(\vec{\mathbf{x}})",
    (inverse(f) @ f)(general),
    general,
    r"\vec{\mathbf{x}}",
)

# %% [markdown]
# $f(f^{-1}(\vec{\mathbf{y}}))$, for a general $\vec{\mathbf{y}}$:

# %%
(f @ inverse(f))(general).simplified()

# %% [markdown]
# which is $\vec{\mathbf{y}}$:

# %%
show_equal(
    r"(f \circ f^{-1})(\vec{\mathbf{y}})",
    (f @ inverse(f))(general),
    general,
    r"\vec{\mathbf{y}}",
)

# %% [markdown]
# ## The last reciprocal vector
#
# $\vec{\mathbf{v}}^2 = \vec{\mathbf{w}}_2 / |\vec{\mathbf{w}}_2|^2$ dots to 0 with
# $\vec{\mathbf{v}}_1$ and to 1 with $\vec{\mathbf{v}}_2$: it reads $x_2$ in a single
# dot product, which is exactly step 1. The whole reciprocal frame, one such vector per
# coordinate, comes from Hestenes and is a separate chapter. $\vec{\mathbf{v}}^2$:

# %%
reciprocal_2: MultiVectorBase = (b_2 / b_2.magnitude_squared()).simplified()
reciprocal_2

# %% [markdown]
# $\vec{\mathbf{v}}^2 \cdot \vec{\mathbf{v}}_1$:

# %%
sympy.simplify(sympy.sympify(reciprocal_2.dot(a_1).scalar_part()))

# %% [markdown]
# $\vec{\mathbf{v}}^2 \cdot \vec{\mathbf{v}}_2$:

# %%
sympy.simplify(sympy.sympify(reciprocal_2.dot(a_2).scalar_part()))

# %% [markdown]
# Drawn at the plot values:

# %%
figures.reciprocal(
    a_1=a_1, a_2=a_2, b_2=b_2, reciprocal_2=reciprocal_2, values=peel_values
)
