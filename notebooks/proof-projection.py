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
# # Projection by the natural basis — calculations
#
# Companion to the *Proof: Projection by Reduction to the Natural Basis* chapter.
# Projecting onto the $\vec{\mathbf{e}}_1$ axis is easy: keep the first coordinate. The
# chapter projects onto any nonzero $\vec{\mathbf{a}}$ by making $\vec{\mathbf{a}}$ the
# $\vec{\mathbf{e}}_1$ axis for a moment: rotate so that $\vec{\mathbf{a}}$ lies on the
# $\vec{\mathbf{e}}_1$ axis, keep the first coordinate (the projection) and the second
# coordinate (the rejection), then rotate back.
#
# Every step here is computed with symbolic coordinates $x_1, x_2, a_1, a_2$, so each
# result is a formula that holds for every $\vec{\mathbf{x}}$ and $\vec{\mathbf{a}}$.
# Numbers appear only to draw the figures: one cell sets them, and each step also shows
# its formula with those numbers substituted. The Lean theorem is `projectNB_eq_project`
# in `proofs/GacalcProofs/NaturalBasis2D.lean`.

# %%
# twin: GacalcProofs.G2.projectNB_eq_project
import sympy

from gacalc.base import Real
from gacalc.epixscene.figures import proof_projection as figures
from gacalc.functions import InvertibleFunction, inverse
from gacalc.g2 import G, Vector, e_1, e_2
from gacalc.naturalbasis import rotation_from_to
from gacalc.nbdisplay import (
    at_values,
    show_equal,
    values_for,
)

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
figures.given(x=x, a=a, values=values)

# %% [markdown]
# ## Step 1: rotate $\vec{\mathbf{a}}$ onto the $\vec{\mathbf{e}}_1$ axis, carrying $\vec{\mathbf{x}}$ along
#
# The rotation is the one built in *Proof: Rotate from the Direction of a to the
# Direction of b*: the rotation
# $R_{\vec{\mathbf{a}}}^{\vec{\mathbf{e}}_1}$ from
# $\vec{\mathbf{a}}$'s direction to $\vec{\mathbf{e}}_1$'s. In gacalc it is
# `rotation_from_to`:

# %%
R: InvertibleFunction[Vector] = rotation_from_to(a, e_1)
R

# %% [markdown]
# Its cosine and sine are read straight off $\vec{\mathbf{a}}$'s coordinates, with no
# angle computed: $R_{\vec{\mathbf{a}}}^{\vec{\mathbf{e}}_1}$ sends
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
# $(x_1 * a_1 + x_2 * a_2) / |\vec{\mathbf{a}}|$, how far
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
figures.rotated(x=x, a=a, x_aligned=x_aligned, a_aligned=a_aligned, values=values)

# %% [markdown]
# ## Step 2: on the $\vec{\mathbf{e}}_1$ axis, keep each coordinate
#
# $\operatorname{proj}_{\vec{\mathbf{e}}_1}(\vec{\mathbf{x}}') = x'_1 * \vec{\mathbf{e}}_1$
# keeps $\vec{\mathbf{x}}'$'s first coordinate and
# $\operatorname{rej}_{\vec{\mathbf{e}}_1}(\vec{\mathbf{x}}') = x'_2 * \vec{\mathbf{e}}_2$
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
figures.base(
    x_aligned=x_aligned,
    a_aligned=a_aligned,
    along=G.from_real(x_prime_1) * e_1,
    values=values,
)

# %% [markdown]
# ## Step 3: rotate back
#
# The rotation back is the inverse,
# $(R_{\vec{\mathbf{a}}}^{\vec{\mathbf{e}}_1})^{-1} = R_{\vec{\mathbf{e}}_1}^{\vec{\mathbf{a}}}$,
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
figures.back(x=x, a=a, projection=projection, values=values)

# %% [markdown]
# ## Checks, for every $\vec{\mathbf{x}}$ and every nonzero $\vec{\mathbf{a}}$
#
# Each check is a chain of equalities from one formula to the other. The coordinates are
# symbols, so each equality holds for every $\vec{\mathbf{x}}$ and every nonzero
# $\vec{\mathbf{a}}$.
#
# ### The construction is gacalc's projection
#
# The construction gave:

# %%
projection

# %% [markdown]
# gacalc's projection, `x.projected_onto(a)`, which the library computes another way
# (with the product of later chapters), gives:

# %%
x.projected_onto(a).simplified()

# %% [markdown]
# They are equal:

# %%
show_equal(
    r"\text{the projection built here}",
    projection,
    x.projected_onto(a),
    r"\text{gacalc's projection}",
)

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
# They are equal:

# %%
show_equal(projection + rejection, x)
