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
# # Proof: Rotate — calculations
#
# Companion to the *Proof: Rotate* chapter, which builds the rotation of a point
# $\vec{\mathbf{x}}$ about the origin by an angle $\theta$ out of the high-school unit
# circle. This notebook follows the chapter step by step with the coordinates of
# $\vec{\mathbf{x}}$ and the angle $\theta$ left as symbols, so every result is a
# formula that holds for every point and every angle:
#
# 1. **the direction of $\vec{\mathbf{x}}$**, $\hat{\mathbf{u}}$, and that direction
#    turned a quarter, $\hat{\mathbf{w}}$, both read off the coordinates;
# 2. **the rotated direction**,
#    $\cos(\theta) * \hat{\mathbf{u}} + \sin(\theta) * \hat{\mathbf{w}}$, scaled back to
#    the length of $\vec{\mathbf{x}}$; and
# 3. **the result**,
#    $R_{\theta}(\vec{\mathbf{x}}) = \cos(\theta) * \vec{\mathbf{x}} + \sin(\theta) * R_{\pi/2}(\vec{\mathbf{x}})$.
#
# The angle $\beta$ of $\vec{\mathbf{x}}$ is never computed: only its cosine and sine
# appear, and those come from the coordinates. Numbers appear only to draw the figures.
# Each check is a chain of equalities from one side to the other.

# %%
import sympy

from gacalc.base import Real
from gacalc.epixscene.figures import proof_rotate as figures
from gacalc.g2 import G, Vector, e_1, e_2
from gacalc.nbdisplay import (
    show_equal,
)

# %% [markdown]
# ## 1. The point, its length, and its direction
#
# A general point $\vec{\mathbf{x}}$, every coordinate a symbol, and the angle
# $\theta$ to rotate it by:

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
values: list[tuple[sympy.Symbol, Real]] = [
    (x_1, 2),
    (x_2, 1),
    (theta, sympy.pi / 4),
]

# %% [markdown]
# Its length, $|\vec{\mathbf{x}}|$:

# %%
length: Real = x.magnitude()
length

# %% [markdown]
# The chapter calls the angle of $\vec{\mathbf{x}}$ $\beta$. On the unit circle,
# $\cos(\beta) = x_1 / |\vec{\mathbf{x}}|$ and $\sin(\beta) = x_2 / |\vec{\mathbf{x}}|$,
# so the direction of $\vec{\mathbf{x}}$,
# $\hat{\mathbf{u}} = (\cos(\beta), \sin(\beta))$, needs no $\beta$ at all:

# %%
u_hat: Vector = G.from_real(x_1 / length) * e_1 + G.from_real(x_2 / length) * e_2
u_hat

# %% [markdown]
# It is on the unit circle: its squared length, against 1:

# %%
show_equal(u_hat.magnitude_squared(), 1)

# %% [markdown]
# The second direction is $\hat{\mathbf{u}}$ turned by $\pi/2$,
# $\hat{\mathbf{w}} = (\cos(\beta + \pi/2), \sin(\beta + \pi/2))$. The angle-addition
# identities give $\cos(\beta + \pi/2) = -\sin(\beta)$ and
# $\sin(\beta + \pi/2) = \cos(\beta)$, so again only the coordinates are needed:

# %%
w_hat: Vector = G.from_real(-x_2 / length) * e_1 + G.from_real(x_1 / length) * e_2
w_hat

# %% [markdown]
# That is the quarter turn $R_{\pi/2}(\hat{\mathbf{u}}) = (-u_2, u_1)$,
# `Vector.rotate_90_degrees`:

# %%
show_equal(
    r"\hat{\mathbf{w}}",
    w_hat,
    u_hat.rotate_90_degrees(),
    r"R_{\pi/2}(\hat{\mathbf{u}})",
)

# %% [markdown]
# Drawn at the plot values: $\vec{\mathbf{x}}$ (black), its direction
# $\hat{\mathbf{u}}$ (green) and the quarter-turned direction $\hat{\mathbf{w}}$
# (blue), both on the unit circle. Tilt your head until $\hat{\mathbf{u}}$ points
# right: $\hat{\mathbf{u}}$ and $\hat{\mathbf{w}}$ are the familiar axes.

# %%
figures.frame(x=x, u_hat=u_hat, w_hat=w_hat, values=values)

# %% [markdown]
# ## 2. Rotate in the new frame, then scale back
#
# In the frame of $\hat{\mathbf{u}}$ and $\hat{\mathbf{w}}$, turning $\hat{\mathbf{u}}$
# by $\theta$ is the high-school picture: the rotated direction is
# $\cos(\theta) * \hat{\mathbf{u}} + \sin(\theta) * \hat{\mathbf{w}}$.

# %%
direction: Vector = (
    G.from_real(sympy.cos(theta)) * u_hat + G.from_real(sympy.sin(theta)) * w_hat
)
direction

# %% [markdown]
# It is still on the unit circle:

# %%
show_equal(direction.magnitude_squared(), 1)

# %% [markdown]
# Scaling it back to the length of $\vec{\mathbf{x}}$ gives the rotated point. Each
# coordinate has $|\vec{\mathbf{x}}|$ above and below, and the two cancel:

# %%
rotated: Vector = (G.from_real(length) * direction).simplified()
rotated

# %% [markdown]
# The two right triangles of the chapter's last figure are the same shape at two
# sizes: the rotated point is as long as $\vec{\mathbf{x}}$. Their squared lengths:

# %%
show_equal(rotated.magnitude_squared(), x.magnitude_squared())

# %% [markdown]
# Drawn at the plot values: the rotated point (purple), $\theta$ further round than
# $\vec{\mathbf{x}}$. The rotated direction is where it crosses the unit circle.

# %%
figures.turned(x=x, rotated=rotated, values=values)

# %% [markdown]
# ## 3. The result
#
# The chapter's formula blends $\vec{\mathbf{x}}$ with its quarter turn,
# $R_{\theta}(\vec{\mathbf{x}}) = \cos(\theta) * \vec{\mathbf{x}} + \sin(\theta) * R_{\pi/2}(\vec{\mathbf{x}})$,
# with $R_{\pi/2}(\vec{\mathbf{x}}) = (-x_2, x_1)$:

# %%
quarter_turn: Vector = G.from_real(-x_2) * e_1 + G.from_real(x_1) * e_2
blend: Vector = (
    G.from_real(sympy.cos(theta)) * x + G.from_real(sympy.sin(theta)) * quarter_turn
)
blend

# %% [markdown]
# The rotation built in sections 1 and 2, against the blend:

# %%
# twin: GacalcProofs.rot_eq_blend
show_equal(r"\text{the rotation built above}", rotated, blend, r"\text{the blend}")

# %% [markdown]
# The blend is how gacalc defines `Vector.rotate`, so from here on the book rotates
# with `x.rotate(theta)`. The Lean proof states the blend as `rot_eq_blend` in
# `proofs/GacalcProofs/Rotation2D.lean`.
