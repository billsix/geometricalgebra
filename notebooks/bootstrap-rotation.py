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
# # Step 1, rotation — worked example
#
# Companion to *Step 1: Rotation, from Precalculus*. Every step is computed with a
# symbolic vector and angle, so each result is a formula for every vector and angle:
# the quarter turn (the base case), then the rotation by the angle as a blend of the
# vector and its quarter turn. Numbers appear only to draw the figures; change them and
# rerun. Each check shows both sides, then their difference.

# %%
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
    arrow,
    note,
    point,
    right_angle,
    scene_around,
)
from gacalc.g2 import G, Vector, e_1, e_2
from gacalc.nbdisplay import at_values, show_difference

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
# $\vec{\mathbf{r}}(\vec{\mathbf{x}}; \pi/2) = (-x_2, x_1)$: swap the coordinates and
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
P_X: Point = point(coordinates=list(at_values(x, values)))
P_QUARTER: Point = point(coordinates=list(at_values(quarter_turn, values)))
fig_quarter: PendingFigure
with scene_around(points=[P_X, P_QUARTER], unit_circle=True) as fig_quarter:
    arrow(head=P_X, color=BLACK, text=r"$\vec{\mathbf{x}}$")
    arrow(
        head=P_QUARTER,
        color=BLACK,
        text=r"$\vec{\mathbf{r}}(\vec{\mathbf{x}}; \pi/2)$",
        align=LabelPos.l,
        offset=Point(x=-6, y=4),
    )
    right_angle(corner=Point(x=0, y=0), toward_a=P_X, toward_b=P_QUARTER)
fig_quarter

# %% [markdown]
# ## The rotation by the angle
#
# $\vec{\mathbf{r}}(\vec{\mathbf{x}}; \theta) = \cos(\theta) * \vec{\mathbf{x}} + \sin(\theta) * \vec{\mathbf{r}}(\vec{\mathbf{x}}; \pi/2)$:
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
P_COS: Point = point(coordinates=list(at_values(cos_part, values)))
P_ROTATED: Point = point(coordinates=list(at_values(rotated, values)))
fig_rotated: PendingFigure
with scene_around(points=[P_X, P_QUARTER, P_ROTATED], unit_circle=True) as fig_rotated:
    arrow(head=P_X, color=BLACK, text=r"$\vec{\mathbf{x}}$")
    arrow(
        head=P_QUARTER,
        color=BLACK,
        text=r"$\vec{\mathbf{r}}(\vec{\mathbf{x}}; \pi/2)$",
        align=LabelPos.l,
        offset=Point(x=-6, y=4),
    )
    arrow(
        head=P_ROTATED,
        color=PURPLE,
        text=r"$\vec{\mathbf{r}}(\vec{\mathbf{x}}; \theta)$",
    )
    arrow(head=P_COS, color=GREEN, width=2.4)
    # at the tip of the green arrow, clear of the e_1 label under its middle
    note(
        at=P_COS,
        text=r"$\cos(\theta) * \vec{\mathbf{x}}$",
        color=GREEN,
        offset=Point(x=6, y=-10),
        align=LabelPos.br,
    )
    arrow(head=P_ROTATED, tail=P_COS, color=BLUE)
    note(
        at=0.5 * (P_COS + P_ROTATED),
        text=r"$\sin(\theta) * \vec{\mathbf{r}}(\vec{\mathbf{x}}; \pi/2)$",
        color=BLUE,
        offset=Point(x=6, y=0),
        align=LabelPos.r,
    )
fig_rotated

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
# Their difference:

# %%
show_difference(x.rotate(theta), rotated)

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
# Their difference:

# %%
show_difference(polar.rotate_90_degrees(), at_quarter_further)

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
# Their difference:

# %%
show_difference(polar.rotate(theta), at_theta_further)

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
# Their difference:

# %%
show_difference(rotated_length_squared, x.magnitude_squared())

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
# Their difference:

# %%
show_difference(theta_then_phi, x.rotate(theta + phi))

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
w_1: sympy.Symbol
w_2: sympy.Symbol
w_1, w_2 = sympy.symbols("w_1 w_2", real=True)
w: Vector = G.from_real(w_1) * e_1 + G.from_real(w_2) * e_2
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
# Their difference:

# %%
show_difference((x + w).rotate(theta), x.rotate(theta) + w.rotate(theta))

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
# Their difference:

# %%
show_difference((G.from_real(k) * x).rotate(theta), G.from_real(k) * x.rotate(theta))
