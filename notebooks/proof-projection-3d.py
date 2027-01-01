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
# # Projection in space, one plane at a time — calculations
#
# Companion to the *Proof: Projection in Space, One Plane at a Time* chapter. In the
# plane, projecting $\vec{\mathbf{x}}$ onto $\vec{\mathbf{a}}$ took one rotation: turn
# $\vec{\mathbf{a}}$ onto the $\vec{\mathbf{e}}_1$ axis, keep the first coordinate, turn
# back. In space one rotation is not enough, so the construction turns one plane at a
# time: first the shadow of $\vec{\mathbf{a}}$ in the plane of $\vec{\mathbf{e}}_1$ and
# $\vec{\mathbf{e}}_2$ onto the $\vec{\mathbf{e}}_1$ axis, then the $\vec{\mathbf{e}}_3$
# part down. This notebook works each step with symbolic coordinates, so every result is
# a formula for every $\vec{\mathbf{x}}$ and every $\vec{\mathbf{a}}$ that does not lie
# along $\vec{\mathbf{e}}_3$, and checks that the result is the projection and that
# projection and rejection add back to $\vec{\mathbf{x}}$. Numbers appear only to draw
# the figures. The Lean theorems are `projectNB_eq_project` and `rejectNB_eq_reject` in
# `proofs/GacalcProofs/NaturalBasis.lean`.

# %%
import sympy

from gacalc import g2
from gacalc.base import Real
from gacalc.epixscene.figures import proof_projection_3d as figures
from gacalc.functions import InvertibleFunction, inverse
from gacalc.g3 import G, Vector, e_1, e_2, e_3
from gacalc.naturalbasis import in_plane, rotation_from_to
from gacalc.nbdisplay import (
    at_values,
    show_equal,
    values_for,
)

# %% [markdown]
# ## The vectors
#
# $\vec{\mathbf{x}}$ and $\vec{\mathbf{a}}$, every coordinate a symbol:

# %%
a_1: sympy.Symbol
a_2: sympy.Symbol
a_3: sympy.Symbol
a_1, a_2, a_3 = sympy.symbols("a_1 a_2 a_3", real=True)
x: Vector = G.symbolic_vector(prefix="x")
x

# %% [markdown]
# and $\vec{\mathbf{a}}$:

# %%
a: Vector = G.from_real(a_1) * e_1 + G.from_real(a_2) * e_2 + G.from_real(a_3) * e_3
a

# %% [markdown]
# The values used to draw the figures. Change them and rerun.

# %%
values: list[tuple[sympy.Symbol, Real]] = [
    *values_for(x, [1, 3, 3]),
    (a_1, 2),
    (a_2, 1),
    (a_3, 2),
]

# %% [markdown]
# Drawn at the plot values:

# %%
figures.given(x=x, a=a, values=values)

# %% [markdown]
# ## Step 1: swing $\vec{\mathbf{a}}$'s shadow in the $\mathbf{e}_{12}$ plane onto the $\vec{\mathbf{e}}_1$ axis
#
# Each turn is the rotation from one direction to another of *Proof: Rotate from the
# Direction of a to the Direction of b* (`rotation_from_to`), applied in one coordinate
# plane by `in_plane(rotation, first, second, v)`, which leaves the third coordinate
# alone. The first is the rotation from $\vec{\mathbf{a}}$'s shadow
# $a_1 * \vec{\mathbf{e}}_1 + a_2 * \vec{\mathbf{e}}_2$ to $\vec{\mathbf{e}}_1$.
#
# This step needs a shadow to turn. When $\vec{\mathbf{a}}$ lies along
# $\vec{\mathbf{e}}_3$ its shadow is the zero vector, which has no direction, and
# `rotation_from_to` raises a `ValueError`. Skip the step in that case:
# $\vec{\mathbf{a}}$ is already in the $\mathbf{e}_{13}$ plane, and step 2 alone brings
# it onto the axis. (The Lean proof does the same, taking no turn for step 1.) The zero
# vector itself has no line to project onto.

# %%
R_12: InvertibleFunction[g2.Vector] = rotation_from_to(
    g2.G.from_real(a_1) * g2.e_1 + g2.G.from_real(a_2) * g2.e_2,
    g2.e_1,
)
R_12

# %% [markdown]
# It leaves $\vec{\mathbf{a}}$ in the $\mathbf{e}_{13}$ plane, at
# $k * \vec{\mathbf{e}}_1 + a_3 * \vec{\mathbf{e}}_3$ with $k$ the length of the shadow:

# %%
a_step_1: Vector = in_plane(R_12, e_1, e_2, a).simplified()
a_step_1

# %% [markdown]
# ## Step 2: swing $\vec{\mathbf{a}}$ down onto $\vec{\mathbf{e}}_1$
#
# The rotation, in the $\mathbf{e}_{13}$ plane, from $\vec{\mathbf{a}}$'s new direction
# to $\vec{\mathbf{e}}_1$:

# %%
R_13: InvertibleFunction[g2.Vector] = rotation_from_to(
    g2.G.from_real(a_step_1.coefficient(e_1)) * g2.e_1
    + g2.G.from_real(a_step_1.coefficient(e_3)) * g2.e_2,
    g2.e_1,
)
R_13


# %% [markdown]
# The two turns together, applied to any vector:


# %%
def align(v: Vector) -> Vector:
    """Steps 1 and 2: the two turns that put ``b`` on ``e_1``."""
    return in_plane(R_13, e_1, e_3, in_plane(R_12, e_1, e_2, v))


# %% [markdown]
# $\vec{\mathbf{a}}$ lands on $\vec{\mathbf{e}}_1$ at its length $|\vec{\mathbf{a}}|$:

# %%
a_aligned: Vector = align(a).simplified()
a_aligned

# %% [markdown]
# and $\vec{\mathbf{x}}$ rides along to $\vec{\mathbf{x}}'$:

# %%
x_aligned: Vector = align(x).simplified()
x_aligned

# %% [markdown]
# At the plot values, $\vec{\mathbf{a}}$ on $\vec{\mathbf{e}}_1$:

# %%
at_values(a_aligned, values)

# %% [markdown]
# and $\vec{\mathbf{x}}'$:

# %%
at_values(x_aligned, values)

# %% [markdown]
# Drawn at the plot values:

# %%
figures.aligned(x=x, a=a, x_aligned=x_aligned, a_aligned=a_aligned, values=values)

# %% [markdown]
# ## Step 3: on the $\vec{\mathbf{e}}_1$ axis, keep the first coordinate
#
# Projecting onto $\vec{\mathbf{e}}_1$ keeps $\vec{\mathbf{x}}'$'s first coordinate
# times $\vec{\mathbf{e}}_1$, $x'_1 * \vec{\mathbf{e}}_1$; the rest, the
# $\vec{\mathbf{e}}_2$ and $\vec{\mathbf{e}}_3$ parts, is the rejection there:

# %%
x_part: Vector = (G.from_real(x_aligned.coefficient(e_1)) * e_1).simplified()
x_part

# %% [markdown]
# and the part across it:

# %%
across_part: Vector = (
    G.from_real(x_aligned.coefficient(e_2)) * e_2
    + G.from_real(x_aligned.coefficient(e_3)) * e_3
)
across_part

# %% [markdown]
# At the plot values, $x'_1 * \vec{\mathbf{e}}_1$:

# %%
at_values(x_part, values)

# %% [markdown]
# and the rest:

# %%
at_values(across_part, values)

# %% [markdown]
# Drawn at the plot values:

# %%
figures.keep_x(x_aligned=x_aligned, x_part=x_part, values=values)

# %% [markdown]
# ## Step 4: rotate back
#
# Undo the two turns in reverse order, each by its inverse:


# %%
def rotate_back(v: Vector) -> Vector:
    """Undo steps 2 and 1, in that order."""
    return in_plane(inverse(R_12), e_1, e_2, in_plane(inverse(R_13), e_1, e_3, v))


# %% [markdown]
# The kept first coordinate goes back to the projection of $\vec{\mathbf{x}}$ onto
# $\vec{\mathbf{a}}$:

# %%
projection: Vector = rotate_back(x_part).simplified()
projection

# %% [markdown]
# and the rest to the rejection:

# %%
rejection: Vector = rotate_back(across_part).simplified()
rejection

# %% [markdown]
# At the plot values, the projection:

# %%
at_values(projection, values)

# %% [markdown]
# and the rejection:

# %%
at_values(rejection, values)

# %% [markdown]
# Drawn at the plot values:

# %%
figures.back(x=x, a=a, projection=projection, values=values)

# %% [markdown]
# ## Checks, for every $\vec{\mathbf{x}}$ and every $\vec{\mathbf{a}}$ not along $\vec{\mathbf{e}}_3$
#
# ### The construction is the projection
#
# The construction gave:

# %%
projection

# %% [markdown]
# The projection
# $\operatorname{proj}_{\vec{\mathbf{a}}}(\vec{\mathbf{x}}) = (\vec{\mathbf{x}} \cdot \vec{\mathbf{a}}) * \vec{\mathbf{a}}^{-1}$
# is:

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
# The sum:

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
