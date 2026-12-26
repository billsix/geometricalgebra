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
# # Orthogonal — calculations
#
# Companion to *Orthogonal*. Two vectors are **orthogonal** when their dot product
# is zero, which is the right angle of *Angle, area and perpendicular*:
# $\cos(\theta) = 0$. This notebook checks, with symbolic coordinates, the three facts
# the page builds on that definition.
#
# 1. The quarter turn of a vector is orthogonal to it.
# 2. The rejection of $\vec{\mathbf{x}}$ from $\vec{\mathbf{a}}$ is orthogonal to
#    $\vec{\mathbf{a}}$, so $\vec{\mathbf{x}}$ splits into two orthogonal parts, and
#    their squared lengths add up (Pythagoras).
# 3. Two orthogonal vectors form a frame, and the projections onto them put any vector
#    back together.
#
# Every step is computed with symbolic coordinates; numbers appear only to draw the
# figures.

# %%
# twin: GacalcProofs.G2.normSq_eq_proj_add_reject
# twin: GacalcProofs.G2.eq_add_proj_of_perp
import sympy

from gacalc.base import MultiVectorBase, Real
from gacalc.epixscene.figures import orthogonal as figures
from gacalc.frame import make_orthogonal_frame
from gacalc.g2 import G, Vector
from gacalc.nbdisplay import (
    show_equal,
    values_for,
)

# %% [markdown]
# ## The vectors
#
# $\vec{\mathbf{x}}$ is the vector to split, and $\vec{\mathbf{a}}$ is the direction to
# split it along. A second direction, $\vec{\mathbf{b}}$, is for the frame at the end.
# All have symbolic coordinates:

# %%
x: Vector = G.symbolic_vector(prefix="x")
a: Vector = G.symbolic_vector(prefix="a")
b: Vector = G.symbolic_vector(prefix="b")
x

# %% [markdown]
# and $\vec{\mathbf{a}}$:

# %%
a

# %% [markdown]
# The values used to draw the figures. Change them and rerun.

# %%
values: list[tuple[sympy.Symbol, Real]] = [
    *values_for(x, [3, 3]),
    *values_for(a, [4, 1]),
    *values_for(b, [3, 3]),
]

# %% [markdown]
# ## 1. The quarter turn is orthogonal
#
# The quarter turn of $\vec{\mathbf{a}}$ from *Proof: Rotate by an Angle* points a
# right angle away from it. Its dot product with $\vec{\mathbf{a}}$:

# %%
a_turned: Vector = a.rotate_90_degrees()
a_turned

# %% [markdown]
# The dot product, read out as a number:

# %%
turn_dot: Real = a.dot(a_turned).scalar_part()
turn_dot

# %% [markdown]
# It is zero:

# %%
show_equal(r"\text{the turn} \cdot \vec{\mathbf{x}}", turn_dot, 0, r"0")

# %% [markdown]
# ## 2. The rejection is orthogonal to what it was rejected from
#
# *The Geometric Product from Projection and Rejection* split $\vec{\mathbf{x}}$ into
# its projection onto $\vec{\mathbf{a}}$ and its rejection from $\vec{\mathbf{a}}$:

# %%
projection: Vector = x.projected_onto(a).simplified()
projection

# %% [markdown]
# and the rejection:

# %%
rejection: Vector = x.rejected_away_from(a).simplified()
rejection

# %% [markdown]
# Drawn at the plot values, with the projection in blue and the rejection in purple:

# %%
figures.split(x=x, a=a, projection=projection, rejection=rejection, values=values)

# %% [markdown]
# The rejection's dot product with $\vec{\mathbf{a}}$, the check that the two are
# orthogonal:

# %%
rejection_dot: Real = rejection.dot(a).simplified().scalar_part()
rejection_dot

# %% [markdown]
# It is zero:

# %%
show_equal(r"\text{the rejection} \cdot \vec{\mathbf{a}}", rejection_dot, 0, r"0")

# %% [markdown]
# So the two parts are orthogonal, and Pythagoras applies. The squared length of
# $\vec{\mathbf{x}}$, which is its dot product with itself:

# %%
x_squared: Real = x.dot(x).scalar_part()
x_squared

# %% [markdown]
# The squared lengths of the projection and the rejection, added:

# %%
parts_squared: Real = (
    (projection.dot(projection) + rejection.dot(rejection)).simplified().scalar_part()
)
parts_squared

# %% [markdown]
# They are equal:

# %%
show_equal(
    r"|\vec{\mathbf{x}}|^2", x_squared, parts_squared, r"\text{the parts squared}"
)

# %% [markdown]
# ## 3. An orthogonal frame
#
# Start with two vectors that are not parallel, $\vec{\mathbf{a}}$ and
# $\vec{\mathbf{b}}$. Keep the first, and replace the second by its rejection from the
# first. That is what `make_orthogonal_frame` does:

# %%
frame: list[MultiVectorBase] = make_orthogonal_frame([a, b])
w_1: MultiVectorBase = frame[0].simplified()
w_2: MultiVectorBase = frame[1].simplified()
w_1

# %% [markdown]
# and the second vector of the frame:

# %%
w_2

# %% [markdown]
# They are orthogonal. Their dot product:

# %%
frame_dot: Real = w_1.dot(w_2).simplified().scalar_part()
frame_dot

# %% [markdown]
# It is zero:

# %%
show_equal(r"\vec{\mathbf{w}}_1 \cdot \vec{\mathbf{w}}_2", frame_dot, 0, r"0")

# %% [markdown]
# Drawn at the plot values:

# %%
figures.frame(w_1=w_1, w_2=w_2, values=values)

# %% [markdown]
# Because the frame is orthogonal, any vector $\vec{\mathbf{x}}$ is the sum of its
# projections onto the two vectors, with no cross terms:

# %%
put_back: MultiVectorBase = (x.projected_onto(w_1) + x.projected_onto(w_2)).simplified()
put_back

# %% [markdown]
# It equals $\vec{\mathbf{x}}$:

# %%
show_equal(r"\text{the parts added}", put_back, x, r"\vec{\mathbf{x}}")
