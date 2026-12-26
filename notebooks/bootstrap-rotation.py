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
# # Step 1, rotation — worked example
#
# Companion to *Step 1: Rotation, from Precalculus*. Every step is computed with a
# symbolic vector and angle, so each result is a formula for every vector and angle: the
# quarter turn (the base case), then the rotation by the angle as a blend of the vector
# and its quarter turn. Numbers appear only to draw the figures; change them and rerun.
# Each check is a chain of equalities from one side to the other.

# %%
import sympy

from gacalc.base import Real
from gacalc.epixscene.figures import bootstrap_rotation as figures
from gacalc.g2 import G, Vector, e_1, e_2
from gacalc.nbdisplay import (
    at_values,
    show_equal,
)

# %% [markdown]
# ## The vector and the angle
#
# $\vec{\mathbf{x}}$, every coordinate a symbol, and the angle $\theta$:

# %%
x_1: sympy.Symbol
x_2: sympy.Symbol
theta: sympy.Symbol
x_1, x_2, theta = sympy.symbols("x_1 x_2 theta", real=True)
x: Vector = G.from_real(x_1) * e_1 + G.from_real(x_2) * e_2
x

# %% [markdown]
# The values used to draw the figures. Change them and rerun.

# %%
values: list[tuple[sympy.Symbol, Real]] = [(x_1, 2), (x_2, 1), (theta, sympy.pi / 3)]

# %% [markdown]
# ## The base case: the quarter turn
#
# $R_{\pi/2}(\vec{\mathbf{x}}) = (-x_2, x_1)$: swap the coordinates and
# change the sign of the new first one.

# %%
quarter_turn: Vector = x.rotate_90_degrees()
quarter_turn

# %% [markdown]
# At the plot values:

# %%
at_values(quarter_turn, values)

# %% [markdown]
# Drawn at the plot values:

# %%
figures.quarter(x=x, quarter_turn=quarter_turn, values=values)

# %% [markdown]
# ## The rotation by the angle
#
# $R_{\theta}(\vec{\mathbf{x}}) = \cos(\theta) * \vec{\mathbf{x}} + \sin(\theta) * R_{\pi/2}(\vec{\mathbf{x}})$:
# the cosine part along $\vec{\mathbf{x}}$:

# %%
cos_part: Vector = G.from_real(sympy.cos(theta)) * x
cos_part

# %% [markdown]
# the sine part along its quarter turn:

# %%
sin_part: Vector = G.from_real(sympy.sin(theta)) * quarter_turn
sin_part

# %% [markdown]
# and their sum, the rotated vector:

# %%
rotated: Vector = (cos_part + sin_part).simplified()
rotated

# %% [markdown]
# At the plot values, the cosine part:

# %%
at_values(cos_part, values)

# %% [markdown]
# and the rotated vector:

# %%
at_values(rotated, values)

# %% [markdown]
# Drawn at the plot values:

# %%
figures.blend(
    x=x,
    quarter_turn=quarter_turn,
    cos_part=cos_part,
    rotated=rotated,
    values=values,
)

# %% [markdown]
# ## gacalc's rotation is this blend
#
# `Vector.rotate(θ)` gives:

# %%
x.rotate(theta).simplified()

# %% [markdown]
# The blend gave:

# %%
rotated

# %% [markdown]
# They are equal:

# %%
show_equal(r"\text{gacalc's rotation}", x.rotate(theta), rotated, r"\text{the blend}")

# %% [markdown]
# So from here on the checks use `Vector.rotate`.
#
# ## Checks, for all vectors and angles
#
# ### The base case lands a quarter turn further round
#
# A vector of length $|\vec{\mathbf{x}}|$ at angle $\beta$:

# %%
r: sympy.Symbol
beta: sympy.Symbol
r, beta = sympy.symbols("r beta", real=True)
polar: Vector = (
    G.from_real(r * sympy.cos(beta)) * e_1 + G.from_real(r * sympy.sin(beta)) * e_2
)
polar

# %% [markdown]
# turned a quarter turn:

# %%
polar.rotate_90_degrees()

# %% [markdown]
# The vector of length $|\vec{\mathbf{x}}|$ at angle $\beta + \pi/2$:

# %%
at_quarter_further: Vector = (
    G.from_real(r * sympy.cos(beta + sympy.pi / 2)) * e_1
    + G.from_real(r * sympy.sin(beta + sympy.pi / 2)) * e_2
)
at_quarter_further

# %% [markdown]
# They are equal:

# %%
show_equal(
    r"R_{\pi/2}(\text{the point})",
    polar.rotate_90_degrees(),
    at_quarter_further,
    r"\text{the point a quarter turn on}",
)

# %% [markdown]
# ### The formula lands $\theta$ further round
#
# The polar vector rotated by $\theta$:

# %%
polar.rotate(theta).simplified()

# %% [markdown]
# The vector of length $|\vec{\mathbf{x}}|$ at angle $\beta + \theta$:

# %%
at_theta_further: Vector = (
    G.from_real(r * sympy.cos(beta + theta)) * e_1
    + G.from_real(r * sympy.sin(beta + theta)) * e_2
)
at_theta_further

# %% [markdown]
# They are equal:

# %%
show_equal(polar.rotate(theta), at_theta_further)

# %% [markdown]
# ### A rotation keeps length
#
# The rotated vector's length squared:

# %%
rotated_length_squared: Real = sympy.simplify(
    sympy.sympify(x.rotate(theta).magnitude_squared())
)
rotated_length_squared

# %% [markdown]
# $\vec{\mathbf{x}}$'s length squared:

# %%
x.magnitude_squared()

# %% [markdown]
# They are equal:

# %%
show_equal(
    r"|R_\theta(\vec{\mathbf{x}})|^2",
    rotated_length_squared,
    x.magnitude_squared(),
    r"|\vec{\mathbf{x}}|^2",
)

# %% [markdown]
# ### Rotations add their angles
#
# Rotating by $\theta$ and then by $\phi$:

# %%
phi: sympy.Symbol
phi = sympy.Symbol("phi", real=True)
theta_then_phi: Vector = x.rotate(theta).rotate(phi).simplified()
theta_then_phi

# %% [markdown]
# Rotating by $\theta + \phi$:

# %%
x.rotate(theta + phi).simplified()

# %% [markdown]
# They are equal:

# %%
show_equal(
    r"R_\phi(R_\theta(\vec{\mathbf{x}}))",
    theta_then_phi,
    x.rotate(theta + phi),
    r"R_{\theta + \phi}(\vec{\mathbf{x}})",
)

# %% [markdown]
# ### Rotating by $-\theta$ undoes a rotation
#
# The rotated vector, rotated back by $-\theta$ (the sine negated):

# %%
x.rotate(theta).rotate(-theta).simplified()

# %% [markdown]
# Turning by $\theta$ and then by $-\theta$ gives $\vec{\mathbf{x}}$ back.

# %% [markdown]
# ### A rotation carries sums to sums
#
# A second vector $\vec{\mathbf{w}}$:

# %%
w: Vector = G.symbolic_vector(prefix="w")
w

# %% [markdown]
# The sum, rotated:

# %%
(x + w).rotate(theta).simplified()

# %% [markdown]
# The sum of the rotated vectors:

# %%
(x.rotate(theta) + w.rotate(theta)).simplified()

# %% [markdown]
# They are equal:

# %%
show_equal((x + w).rotate(theta), x.rotate(theta) + w.rotate(theta))

# %% [markdown]
# ### and scalar multiples to scalar multiples
#
# $k * \vec{\mathbf{x}}$, rotated:

# %%
k: sympy.Symbol
k = sympy.Symbol("k", real=True)
(G.from_real(k) * x).rotate(theta).simplified()

# %% [markdown]
# $k$ times the rotated $\vec{\mathbf{x}}$:

# %%
(G.from_real(k) * x.rotate(theta)).simplified()

# %% [markdown]
# They are equal:

# %%
show_equal((G.from_real(k) * x).rotate(theta), G.from_real(k) * x.rotate(theta))
