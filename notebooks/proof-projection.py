# ---
# jupyter:
#   jupytext:
#     text_representation:
#       extension: .py
#       format_name: percent
#       format_version: '1.3'
#       jupytext_version: 1.19.6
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
# # Projection by standard position — calculations
#
# Companion to the *Proof: Projection by Rotating to Standard Position* chapter.
# Projecting onto the $\vec{\mathbf{e}}_1$ axis is easy: keep the first coordinate. The
# chapter projects onto any nonzero $\vec{\mathbf{a}}$ by making $\vec{\mathbf{a}}$ the
# $\vec{\mathbf{e}}_1$ axis for a moment: rotate so that $\vec{\mathbf{a}}$ lies on the
# $\vec{\mathbf{e}}_1$ axis, keep the first coordinate (the projection) and the second
# coordinate (the rejection), then rotate back.
#
# Every step here is computed with symbolic coordinates $x_1, x_2, a_1, a_2$, so each
# result is a formula that holds for every $\vec{\mathbf{x}}$ and $\vec{\mathbf{a}}$.
# Numbers appear only to draw the figures: one cell sets them, and each step also shows
# its formula with those numbers substituted. The Lean theorem is `projectSP_eq_proj` in
# `proofs/GacalcProofs/StandardPosition2D.lean`.

# %%
# twin: GacalcProofs.G2.projectSP_eq_proj
import sympy

from gacalc.base import Real
from gacalc.epixscene.bootstrap_live import (
    BLACK,
    BLUE,
    GREEN,
    LabelPos,
    PendingFigure,
    Point,
    arrow,
    dashed_arrow,
    note,
    point,
    right_angle,
    scene_around,
)
from gacalc.functions import InvertibleFunction, inverse
from gacalc.g2 import G, Vector, e_1, e_2
from gacalc.nbdisplay import at_values, show_difference, values_for
from gacalc.standardposition import rotation_from_to

# %% [markdown]
# ## The vectors
#
# $\vec{\mathbf{x}}$ and $\vec{\mathbf{a}}$ have symbolic coordinates:

# %%
x: Vector = G.symbolic_vector(prefix="x")
a: Vector = G.symbolic_vector(prefix="a")
x

# %% [markdown]
# and $\vec{\mathbf{a}}$:

# %%
a

# %% [markdown]
# The values used to draw the figures. Change them and rerun; the formulas do not
# change, only the pictures and the substituted results.

# %%
values: list[tuple[sympy.Symbol, Real]] = [
    *values_for(x, [1, 4]),
    *values_for(a, [2, 1]),
]

# %% [markdown]
# Drawn at the plot values:

# %%
P_X: Point = point(coordinates=list(at_values(x, values)))
P_A: Point = point(coordinates=list(at_values(a, values)))
fig_given: PendingFigure
with scene_around(points=[P_X, P_A]) as fig_given:
    arrow(head=P_X, color=BLACK, text=r"$\vec{\mathbf{x}}$")
    arrow(head=P_A, color=BLACK, text=r"$\vec{\mathbf{a}}$")
fig_given

# %% [markdown]
# ## Step 1: rotate $\vec{\mathbf{a}}$ onto the $\vec{\mathbf{e}}_1$ axis, carrying $\vec{\mathbf{x}}$ along
#
# The rotation is the one built in *Proof: Rotate from the Direction of a to the
# Direction of b*: the rotation
# $\vec{\mathbf{r}}(\Box; \vec{\mathbf{a}}, \vec{\mathbf{e}}_1)$ from
# $\vec{\mathbf{a}}$'s direction to $\vec{\mathbf{e}}_1$'s. In gacalc it is
# `rotation_from_to`:

# %%
R: InvertibleFunction[Vector] = rotation_from_to(a, e_1)
R

# %% [markdown]
# Its cosine and sine are read straight off $\vec{\mathbf{a}}$'s coordinates, with no
# angle computed: $\vec{\mathbf{r}}(\Box; \vec{\mathbf{a}}, \vec{\mathbf{e}}_1)$ sends
# $\vec{\mathbf{e}}_1$ to
# $\cos(-\theta) * \vec{\mathbf{e}}_1 + \sin(-\theta) * \vec{\mathbf{e}}_2$, with
# $\theta$ the angle of $\vec{\mathbf{a}}$:

# %%
R(1 * e_1).simplified()

# %% [markdown]
# $\vec{\mathbf{a}}$ lands on the $\vec{\mathbf{e}}_1$ axis at its length
# $|\vec{\mathbf{a}}|$:

# %%
a_aligned: Vector = R(a).simplified()
a_aligned

# %% [markdown]
# At the plot values:

# %%
at_values(a_aligned, values)

# %% [markdown]
# $\vec{\mathbf{x}}$ rides along. Its first coordinate there is
# $\vec{\mathbf{x}} \cdot \vec{\mathbf{a}} / |\vec{\mathbf{a}}|$, how far
# $\vec{\mathbf{x}}$ reaches along $\vec{\mathbf{a}}$, and its second coordinate is
# $(x_2 * a_1 - x_1 * a_2) / |\vec{\mathbf{a}}|$, how far across:

# %%
x_aligned: Vector = R(x).simplified()
x_aligned

# %% [markdown]
# At the plot values:

# %%
at_values(x_aligned, values)

# %% [markdown]
# Drawn at the plot values:

# %%
P_X_ALIGNED: Point = point(coordinates=list(at_values(x_aligned, values)))
P_A_ALIGNED: Point = point(coordinates=list(at_values(a_aligned, values)))
fig_rotated: PendingFigure
with scene_around(points=[P_X, P_A, P_X_ALIGNED, P_A_ALIGNED]) as fig_rotated:
    dashed_arrow(
        tail=Point(x=0, y=0),
        head=P_X,
        color=BLACK,
        text=r"$\vec{\mathbf{x}}$",
    )
    dashed_arrow(
        tail=Point(x=0, y=0),
        head=P_A,
        color=BLACK,
        text=r"$\vec{\mathbf{a}}$",
    )
    arrow(head=P_X_ALIGNED, color=BLACK, text=r"$\vec{\mathbf{x}}'$")
    arrow(head=P_A_ALIGNED, color=BLACK, text=r"$\vec{\mathbf{a}}'$", align=LabelPos.b)
fig_rotated

# %% [markdown]
# ## Step 2: on the $\vec{\mathbf{e}}_1$ axis, keep each coordinate
#
# $\operatorname{proj}(\vec{\mathbf{x}}'; \vec{\mathbf{e}}_1) = x'_1 * \vec{\mathbf{e}}_1$
# keeps $\vec{\mathbf{x}}'$'s first coordinate and
# $\operatorname{rej}(\vec{\mathbf{x}}'; \vec{\mathbf{e}}_1) = x'_2 * \vec{\mathbf{e}}_2$
# keeps its second coordinate:

# %%
x_prime_1: Real = x_aligned.coefficient(e_1)
x_prime_2: Real = x_aligned.coefficient(e_2)
x_prime_1

# %% [markdown]
# and its $x'_2$-coordinate:

# %%
x_prime_2

# %% [markdown]
# At the plot values:

# %%
at_values(x_prime_1, values)

# %% [markdown]
# and $x'_2$ at the plot values:

# %%
at_values(x_prime_2, values)

# %% [markdown]
# Drawn at the plot values:

# %%
P_ALONG: Point = point(
    coordinates=list(at_values(G.from_real(x_prime_1) * e_1, values))
)
fig_base: PendingFigure
with scene_around(points=[P_X_ALIGNED, P_A_ALIGNED]) as fig_base:
    arrow(head=P_X_ALIGNED, color=BLACK, text=r"$\vec{\mathbf{x}}'$")
    arrow(head=P_ALONG, color=GREEN, width=2.4)
    arrow(head=P_A_ALIGNED, color=BLACK, text=r"$\vec{\mathbf{a}}'$", align=LabelPos.t)
    note(
        at=0.5 * P_ALONG,
        text=r"$x'_1 * \vec{\mathbf{e}}_1$",
        color=GREEN,
        # above the leg, inside the triangle: the e_1 label is below it
        offset=Point(x=0, y=8),
        align=LabelPos.t,
    )
    arrow(head=P_X_ALIGNED, tail=P_ALONG, color=BLUE)
    note(
        at=0.5 * (P_ALONG + P_X_ALIGNED),
        text=r"$x'_2 * \vec{\mathbf{e}}_2$",
        color=BLUE,
        offset=Point(x=6, y=0),
        align=LabelPos.r,
    )
    right_angle(corner=P_ALONG, toward_a=P_A_ALIGNED, toward_b=P_X_ALIGNED - P_ALONG)
fig_base

# %% [markdown]
# ## Step 3: rotate back
#
# The rotation back is the inverse,
# $\vec{\mathbf{r}}^{-1}(\Box; \vec{\mathbf{a}}, \vec{\mathbf{e}}_1) = \vec{\mathbf{r}}(\Box; \vec{\mathbf{e}}_1, \vec{\mathbf{a}})$,
# from $\vec{\mathbf{e}}_1$'s direction to $\vec{\mathbf{a}}$'s:

# %%
inverse(R)

# %% [markdown]
# It carries $x'_1 * \vec{\mathbf{e}}_1$ to the projection of $\vec{\mathbf{x}}$ onto
# $\vec{\mathbf{a}}$:

# %%
projection: Vector = inverse(R)(G.from_real(x_prime_1) * e_1).simplified()
projection

# %% [markdown]
# At the plot values:

# %%
at_values(projection, values)

# %% [markdown]
# and $x'_2 * \vec{\mathbf{e}}_2$ to the rejection:

# %%
rejection: Vector = inverse(R)(G.from_real(x_prime_2) * e_2).simplified()
rejection

# %% [markdown]
# At the plot values:

# %%
at_values(rejection, values)

# %% [markdown]
# Drawn at the plot values:

# %%
P_PROJECTION: Point = point(coordinates=list(at_values(projection, values)))
fig_back: PendingFigure
with scene_around(points=[P_X, P_A]) as fig_back:
    arrow(head=P_X, color=BLACK, text=r"$\vec{\mathbf{x}}$")
    arrow(head=P_PROJECTION, color=GREEN, width=2.4)
    arrow(head=P_A, color=BLACK, text=r"$\vec{\mathbf{a}}$", align=LabelPos.t)
    note(
        at=0.5 * P_PROJECTION,
        text=r"$\operatorname{proj}(\vec{\mathbf{x}}; \vec{\mathbf{a}})$",
        color=GREEN,
        offset=Point(x=6, y=-6),
        align=LabelPos.br,
    )
    arrow(head=P_X, tail=P_PROJECTION, color=BLUE)
    note(
        at=0.5 * (P_PROJECTION + P_X),
        text=r"$\operatorname{rej}(\vec{\mathbf{x}}; \vec{\mathbf{a}})$",
        color=BLUE,
        offset=Point(x=6, y=0),
        align=LabelPos.r,
    )
    right_angle(corner=P_PROJECTION, toward_a=P_A, toward_b=P_X - P_PROJECTION)
fig_back

# %% [markdown]
# ## Checks, for every $\vec{\mathbf{x}}$ and $\vec{\mathbf{a}}$
#
# Each check shows both formulas, then their difference. The coordinates are symbols, so
# a difference of $0$ holds for every $\vec{\mathbf{x}}$ and every nonzero
# $\vec{\mathbf{a}}$.
#
# ### The construction is gacalc's projection
#
# The construction gave:

# %%
projection

# %% [markdown]
# gacalc's projection,
# $(\vec{\mathbf{x}} \cdot \vec{\mathbf{a}}) * \vec{\mathbf{a}}^{-1}$, gives:

# %%
x.projected_onto(a).simplified()

# %% [markdown]
# Their difference:

# %%
show_difference(projection, x.projected_onto(a))

# %% [markdown]
# ### The projection plus the rejection is $\vec{\mathbf{x}}$
#
# The sum of the two parts:

# %%
(projection + rejection).simplified()

# %% [markdown]
# and $\vec{\mathbf{x}}$:

# %%
x

# %% [markdown]
# Their difference:

# %%
show_difference(projection + rejection, x)
