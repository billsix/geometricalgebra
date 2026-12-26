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
# # Frames and QR in three dimensions — calculations
#
# The two-dimensional notebook, one dimension up. Each section computes with gacalc's
# `Frame`, then draws the result with ePiX, live, from one fixed camera so a reader can
# follow a vector from figure to figure. The colours match the 2D notebook: the frame
# $\vec{\mathbf{v}}_i$ is blue, the orthogonal $\vec{\mathbf{w}}_i$ green, and the
# target $\vec{\mathbf{y}}$ and its remainders red. The axes are drawn light and
# unlabelled: here $\vec{\mathbf{x}}$ and $\vec{\mathbf{y}}$ are vectors, the
# coordinates and the target of the frame's map.
#
# The frame here has numbers, not symbols: with all nine frame coordinates symbolic,
# each check takes minutes (`tasks/reference/frames-qr-and-reciprocal-frames.md`). The
# target $\vec{\mathbf{y}}$ of the peel is symbolic, so the peel's steps are formulas
# for every $\vec{\mathbf{y}}$, and numbers for $\vec{\mathbf{y}}$ appear only to draw
# the figures. Each check is a chain of equalities from one side to the other.

# %%
import sympy

from gacalc.base import MultiVectorBase, Real
from gacalc.epixscene.figures import frame_qr_3d as figures
from gacalc.frame import Frame
from gacalc.functions import InvertibleFunction, MatrixBackend, inverse
from gacalc.g3 import G, Vector, e_1, e_2, e_3
from gacalc.nbdisplay import (
    at_values,
    show_equal,
)

# %% [markdown]
# ## A frame and its orthogonal set
#
# $\vec{\mathbf{v}}_1$ lies along $\vec{\mathbf{e}}_1$, $\vec{\mathbf{v}}_2$ leans over
# it in the $\mathbf{e}_{12}$ plane, and $\vec{\mathbf{v}}_3$ leans over that plane.
# Orthogonalizing in frame order rejects from each vector its part in the span of the
# earlier ones: $\vec{\mathbf{w}}_2$ is $\vec{\mathbf{v}}_2$ with its
# $\vec{\mathbf{v}}_1$ part removed, and $\vec{\mathbf{w}}_3$ is $\vec{\mathbf{v}}_3$
# with its part in the plane of $\vec{\mathbf{v}}_1, \vec{\mathbf{v}}_2$ removed, so
# $\vec{\mathbf{w}}_3$ is normal to that plane.

# %%
v_1: Vector = 2 * e_1 + 0 * e_2 + 0 * e_3
v_2: Vector = 1 * e_1 + 2 * e_2 + 0 * e_3
v_3: Vector = 1 * e_1 + 1 * e_2 + 2 * e_3
frame: Frame = Frame((v_1, v_2, v_3))
w_1: MultiVectorBase
w_2: MultiVectorBase
w_3: MultiVectorBase
w_1, w_2, w_3 = frame.orthogonal_vectors()
w_1

# %% [markdown]
# $\vec{\mathbf{w}}_2$:

# %%
w_2

# %% [markdown]
# $\vec{\mathbf{w}}_3$:

# %%
w_3

# %% [markdown]
# The coefficient table
# $(\vec{\mathbf{w}}_j \cdot \vec{\mathbf{v}}_i) / |\vec{\mathbf{w}}_j|^2$, triangular
# with ones on the diagonal:

# %%
sympy.Matrix(frame.coefficients())

# %% [markdown]
# Drawn at the plot values:

# %%
figures.orthogonal(v_1=v_1, v_2=v_2, v_3=v_3, w_2=w_2, w_3=w_3)

# %% [markdown]
# ## Volume is base times height times height
#
# The parallelepiped of $\vec{\mathbf{v}}_1, \vec{\mathbf{v}}_2, \vec{\mathbf{v}}_3$ has
# a parallelogram base of area $|\vec{\mathbf{w}}_1| * |\vec{\mathbf{w}}_2|$ (the 2D
# result) and height $|\vec{\mathbf{w}}_3|$ above it. The product is the volume, the
# magnitude of $\vec{\mathbf{v}}_1 \wedge \vec{\mathbf{v}}_2 \wedge \vec{\mathbf{v}}_3$.

# %%
base_area: Real = w_1.magnitude() * w_2.magnitude()
base_area

# %% [markdown]
# The height $|\vec{\mathbf{w}}_3|$:

# %%
height: Real = w_3.magnitude()
height

# %% [markdown]
# Base times height:

# %%
base_area * height

# %% [markdown]
# The volume $|\vec{\mathbf{v}}_1 \wedge \vec{\mathbf{v}}_2 \wedge \vec{\mathbf{v}}_3|$:

# %%
volume: Real = (v_1 ^ v_2 ^ v_3).magnitude()
volume

# %% [markdown]
# They are equal:

# %%
show_equal(
    r"\text{base area} * \text{height}", base_area * height, volume, r"\text{volume}"
)

# %% [markdown]
# Drawn at the plot values:

# %%
figures.volume(v_1=v_1, v_2=v_2, v_3=v_3, w_3=w_3, height=height, base_area=base_area)

# %% [markdown]
# ## The forward map sends the unit cube to the parallelepiped
#
# $\vec{\mathbf{y}} = f(\vec{\mathbf{x}}) = x_1 * \vec{\mathbf{v}}_1 + x_2 * \vec{\mathbf{v}}_2 + x_3 * \vec{\mathbf{v}}_3$
# sends each $\vec{\mathbf{e}}_i$ to $\vec{\mathbf{v}}_i$, so the unit cube (gray) lands
# on the frame's parallelepiped (blue). Its matrix has the $\vec{\mathbf{v}}_i$ as
# columns.

# %%
f: InvertibleFunction[MultiVectorBase] = frame.to_invertible_function()
sympy.Matrix(f.to_matrix(G, n=3, backend=MatrixBackend.SYMPY))[:3, :3]

# %% [markdown]
# Drawn at the plot values:

# %%
figures.forward(v_1=v_1, v_2=v_2, v_3=v_3)


# %% [markdown]
# ## The inverse, one peel at a time
#
# Recover $\vec{\mathbf{x}}$ from
# $\vec{\mathbf{y}} = f(\vec{\mathbf{x}})$
# by peeling the frame from its last vector. The target $\vec{\mathbf{y}}$, every
# coordinate a symbol:

# %%
y_1: sympy.Symbol
y_2: sympy.Symbol
y_3: sympy.Symbol
y_1, y_2, y_3 = sympy.symbols("y_1 y_2 y_3", real=True)
y: Vector = G.from_real(y_1) * e_1 + G.from_real(y_2) * e_2 + G.from_real(y_3) * e_3
y

# %% [markdown]
# The plot values make
# $\vec{\mathbf{y}} = \vec{\mathbf{v}}_1 + \vec{\mathbf{v}}_2 + \vec{\mathbf{v}}_3$, so
# every coordinate comes out 1 in the figures. Change them and rerun; the figures'
# scenes are sized for these values.

# %%
values: list[tuple[sympy.Symbol, Real]] = [(y_1, 4), (y_2, 3), (y_3, 2)]

# %% [markdown]
# $\vec{\mathbf{w}}_3$ is normal to the plane of
# $\vec{\mathbf{v}}_1, \vec{\mathbf{v}}_2$, so it is perpendicular to every frame vector
# but $\vec{\mathbf{v}}_3$: it reads $x_3$ alone. $\vec{\mathbf{w}}_1$ and
# $\vec{\mathbf{w}}_2$ are not perpendicular to $\vec{\mathbf{v}}_3$, so the peel cannot
# start with them. $\vec{\mathbf{w}}_1 \cdot \vec{\mathbf{v}}_3$:

# %%
w_1.dot(v_3).scalar_part()

# %% [markdown]
# $\vec{\mathbf{w}}_2 \cdot \vec{\mathbf{v}}_3$:

# %%
w_2.dot(v_3).scalar_part()

# %% [markdown]
# **Step 0, the setup.** The plane of $\vec{\mathbf{v}}_1, \vec{\mathbf{v}}_2$ (shaded),
# $\vec{\mathbf{v}}_3$ leaning over it, and the target $\vec{\mathbf{y}}$.

# %%
figures.step_0(v_1=v_1, v_2=v_2, v_3=v_3, w_3=w_3, y=y, values=values)

# %% [markdown]
# **Step 1, read $x_3$.** Project $\vec{\mathbf{y}}$ onto $\vec{\mathbf{w}}_3$:
# $\vec{\mathbf{v}}_1$ and $\vec{\mathbf{v}}_2$ drop out, and the projection is $x_3$
# copies of $\vec{\mathbf{w}}_3$. Its length is $\vec{\mathbf{y}}$'s height above the
# plane and $|\vec{\mathbf{w}}_3|$ is $\vec{\mathbf{v}}_3$'s height, so $x_3$ is two
# heights, one divided by the other. The projection:

# %%
y_onto_w_3: MultiVectorBase = y.projected_onto(onto=w_3).simplified()
y_onto_w_3

# %% [markdown]
# $x_3$:

# %%
x_3: Real = sympy.simplify(sympy.sympify((y_onto_w_3 / w_3).scalar_part()))
x_3

# %% [markdown]
# At the plot values:

# %%
at_values(x_3, values)

# %% [markdown]
# Drawn at the plot values:

# %%
figures.step_1(
    v_1=v_1,
    v_2=v_2,
    v_3=v_3,
    w_3=w_3,
    y=y,
    height=height,
    x_3=x_3,
    values=values,
)

# %% [markdown]
# **Step 2, remove $x_3 * \vec{\mathbf{v}}_3$.** $\vec{\mathbf{y}}$ slides back along
# $\vec{\mathbf{v}}_3$ (dashed) into the plane of
# $\vec{\mathbf{v}}_1, \vec{\mathbf{v}}_2$. What is left, $\vec{\mathbf{r}}_1$, is a 2D
# problem in that plane:

# %%
r_1: Vector = (y - G.from_real(x_3) * v_3).simplified()
r_1

# %% [markdown]
# At the plot values:

# %%
at_values(r_1, values)

# %% [markdown]
# Drawn at the plot values:

# %%
figures.step_2(v_1=v_1, v_2=v_2, v_3=v_3, y=y, r_1=r_1, values=values)

# %% [markdown]
# **Steps 3 and 4, the 2D peel inside the plane.** The camera stays put.
# $\vec{\mathbf{w}}_2$ is the normal to $\vec{\mathbf{v}}_1$'s line within the plane, so
# projecting $\vec{\mathbf{r}}_1$ onto it reads $x_2$:

# %%
x_2: Real = sympy.simplify(
    sympy.sympify((r_1.projected_onto(onto=w_2) / w_2).scalar_part())
)
x_2

# %% [markdown]
# Removing $x_2 * \vec{\mathbf{v}}_2$ leaves $\vec{\mathbf{r}}_2$ on
# $\vec{\mathbf{v}}_1$'s line:

# %%
r_2: Vector = (r_1 - G.from_real(x_2) * v_2).simplified()
r_2

# %% [markdown]
# and projecting $\vec{\mathbf{r}}_2$ onto $\vec{\mathbf{w}}_1$ reads $x_1$:

# %%
x_1: Real = sympy.simplify(
    sympy.sympify((r_2.projected_onto(onto=w_1) / w_1).scalar_part())
)
x_1

# %% [markdown]
# At the plot values, $\vec{\mathbf{r}}_2$:

# %%
at_values(r_2, values)

# %% [markdown]
# Drawn at the plot values:

# %%
figures.step_3(
    v_1=v_1,
    v_2=v_2,
    w_1=w_1,
    w_2=w_2,
    r_1=r_1,
    r_2=r_2,
    x_1=x_1,
    x_2=x_2,
    values=values,
)

# %% [markdown]
# **The result.** The recovered coordinates $\vec{\mathbf{x}}$:

# %%
x: Vector = G.from_real(x_1) * e_1 + G.from_real(x_2) * e_2 + G.from_real(x_3) * e_3
x

# %% [markdown]
# gacalc's inverse of the frame's map, applied to $\vec{\mathbf{y}}$:

# %%
f.inverse(y).simplified()

# %% [markdown]
# It equals the peeled $\vec{\mathbf{x}}$:

# %%
show_equal(r"f^{-1}(\vec{\mathbf{y}})", f.inverse(y), x, r"\vec{\mathbf{x}}")

# %% [markdown]
# The map sends $\vec{\mathbf{x}}$ back to:

# %%
f(x).simplified()

# %% [markdown]
# That is $\vec{\mathbf{y}}$ again.

# %% [markdown]
# At the plot values, $\vec{\mathbf{x}}$ (black);
# $x_1 * \vec{\mathbf{v}}_1 + x_2 * \vec{\mathbf{v}}_2 + x_3 * \vec{\mathbf{v}}_3$, tip
# to tail (blue), ends on $\vec{\mathbf{y}}$:

# %%
at_values(x, values)

# %% [markdown]
# Drawn at the plot values:

# %%
figures.result(v_1=v_1, v_2=v_2, y=y, x=x, x_1=x_1, x_2=x_2, values=values)

# %% [markdown]
# ## The round trip, for every input
#
# For a symbolic $\vec{\mathbf{x}}$, `inverse(f) @ f` gives $\vec{\mathbf{x}}$ back
# unchanged, and `f @ inverse(f)` does the same for a symbolic $\vec{\mathbf{y}}$. A
# general $\vec{\mathbf{x}}$:

# %%
general: Vector = G.symbolic_vector(prefix="x")
general

# %% [markdown]
# $f^{-1}(f(\vec{\mathbf{x}}))$:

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
# $\vec{\mathbf{v}}^3 = \vec{\mathbf{w}}_3 / |\vec{\mathbf{w}}_3|^2$ dots to 0 with
# $\vec{\mathbf{v}}_1$ and $\vec{\mathbf{v}}_2$ and to 1 with $\vec{\mathbf{v}}_3$: step
# 1 as a single dot product. $\vec{\mathbf{v}}^3$:

# %%
reciprocal_3: MultiVectorBase = w_3 / w_3.magnitude_squared()
reciprocal_3

# %% [markdown]
# $\vec{\mathbf{v}}^3 \cdot \vec{\mathbf{v}}_1$:

# %%
reciprocal_3.dot(v_1).scalar_part()

# %% [markdown]
# $\vec{\mathbf{v}}^3 \cdot \vec{\mathbf{v}}_2$:

# %%
reciprocal_3.dot(v_2).scalar_part()

# %% [markdown]
# $\vec{\mathbf{v}}^3 \cdot \vec{\mathbf{v}}_3$:

# %%
reciprocal_3.dot(v_3).scalar_part()

# %% [markdown]
# Drawn at the plot values:

# %%
figures.reciprocal(v_1=v_1, v_2=v_2, v_3=v_3, reciprocal_3=reciprocal_3)
