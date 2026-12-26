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
# # A Rotation from Two Vectors — No Angle
#
# In precalculus,
#
# $$\cos(\beta - \alpha) = \cos(\alpha) * \cos(\beta) + \sin(\alpha) * \sin(\beta)$$
#
# is an identity to memorize. The chapter claims that the geometric product of two
# vectors *is* the rotation from one to the other, with no angle ever named, and that
# identity falls out of the multiplication. This notebook checks it with gacalc and
# sympy, every coordinate a symbol: the product of two unit vectors is the full-angle
# rotor, multiplying the first by it on the right lands on the second, and the versor,
# projection and three-turn routes to a rotation agree. Numbers appear only to draw the
# figures. Each check is a chain of equalities from one side to the other.

# %%
import sympy

from gacalc.base import MultiVectorBase, Real
from gacalc.epixscene.figures import rotation_from_vectors as figures
from gacalc.g2 import G, Vector, Versor
from gacalc.naturalbasis import rotation_from_to
from gacalc.nbdisplay import (
    at_values,
    show_equal,
    show_mult,
    values_for,
)
from gacalc.transforms import projection_rotation, versor_rotation

# %% [markdown]
# ## Two unit vectors
#
# $\hat{\mathbf{a}}$ at angle $\alpha$ from the $\vec{\mathbf{e}}_1$ axis:

# %%
alpha: sympy.Symbol
beta: sympy.Symbol
alpha, beta = sympy.symbols("alpha beta", real=True)
a_hat: Vector = (
    G.from_real(sympy.cos(alpha)) * Vector.e_1
    + G.from_real(sympy.sin(alpha)) * Vector.e_2
)
a_hat

# %% [markdown]
# and $\hat{\mathbf{b}}$ at angle $\beta$:

# %%
b_hat: Vector = (
    G.from_real(sympy.cos(beta)) * Vector.e_1
    + G.from_real(sympy.sin(beta)) * Vector.e_2
)
b_hat

# %% [markdown]
# The values used to draw the first figure. Change them and rerun.

# %%
angle_values: list[tuple[sympy.Symbol, Real]] = [
    (alpha, sympy.pi / 6),
    (beta, sympy.pi / 2),
]

# %% [markdown]
# ## Their product
#
# A plain number plus a bivector, the dot and the wedge. The product term by term: the
# plain-number rows add to $\cos(\alpha) * \cos(\beta) + \sin(\alpha) * \sin(\beta)$,
# which is $\cos(\beta - \alpha)$, and the $\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2$
# rows to $\sin(\beta - \alpha)$: the angle-difference identities, from multiplying.

# %%
show_mult(a_hat, b_hat)

# %% [markdown]
# Before running the next cell, predict the sum: it is the full-angle rotor
# $\cos(\theta) + \sin(\theta) * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2$ with
# $\theta = \beta - \alpha$. We multiplied the vectors, and the cosine and sine
# appeared.

# %%
R: Versor = (a_hat * b_hat).simplified()
R

# %% [markdown]
# ## The rotor carries $\hat{\mathbf{a}}$ to $\hat{\mathbf{b}}$
#
# Multiply $\hat{\mathbf{a}}$ on the right by $\hat{\mathbf{a}} * \hat{\mathbf{b}}$. By
# associativity and $\hat{\mathbf{a}} * \hat{\mathbf{a}} = 1$ (a unit vector squares to
# one), the first vector cancels and $\hat{\mathbf{b}}$ is left:
# $\hat{\mathbf{a}} * (\hat{\mathbf{a}} * \hat{\mathbf{b}}) = \hat{\mathbf{b}}$. No
# angle is named. $\hat{\mathbf{a}} * R$:

# %%
a_hat_rotated: MultiVectorBase = (a_hat * R).simplified()
a_hat_rotated

# %% [markdown]
# It equals $\hat{\mathbf{b}}$:

# %%
show_equal(a_hat * R, b_hat)

# %% [markdown]
# Drawn at the plot values:

# %%
figures.unit(a_hat=a_hat, b_hat=b_hat, values=angle_values)

# %% [markdown]
# ## Vectors of any length
#
# Three routes build a rotation from two vectors alone, with no angle argument:
# `versor_rotation` (the versor sandwich $R * \vec{\mathbf{x}} * R^{-1}$),
# `projection_rotation` (projection, rejection and the geometric product), and
# `rotation_from_to` (the three turns of *Proof: Rotate from a to b*). They give the
# same rotation whatever the lengths of the inputs. Take $\vec{\mathbf{a}}$,
# $\vec{\mathbf{b}}$ and $\vec{\mathbf{x}}$, every coordinate a symbol:

# %%
a: Vector = G.symbolic_vector(prefix="a")
a

# %% [markdown]
# and $\vec{\mathbf{b}}$:

# %%
b: Vector = G.symbolic_vector(prefix="b")
b

# %% [markdown]
# and $\vec{\mathbf{x}}$:

# %%
x: Vector = G.symbolic_vector(prefix="x")
x

# %% [markdown]
# The values used to draw the second figure. Change them and rerun.

# %%
values: list[tuple[sympy.Symbol, Real]] = [
    *values_for(a, [2, 0]),
    *values_for(b, [1, 1]),
    *values_for(x, [1, 0]),
]

# %% [markdown]
# The versor route on $\vec{\mathbf{x}}$:

# %%
rotated_versor: Vector = versor_rotation(from_vector=a, to_vector=b)(x).simplified()
rotated_versor

# %% [markdown]
# the projection route:

# %%
rotated_projection: MultiVectorBase = projection_rotation(from_vector=a, to_vector=b)(
    x
).simplified()
rotated_projection

# %% [markdown]
# and the three turns:

# %%
rotated_three_turns: Vector = rotation_from_to(a, b)(x).simplified()
rotated_three_turns

# %% [markdown]
# The versor route and the projection route give the same vector:

# %%
show_equal(
    r"\text{versor}",
    rotated_versor,
    rotated_projection,
    r"\text{projection}",
)

# %% [markdown]
# and so do the versor route and the three turns:

# %%
show_equal(
    r"\text{versor}",
    rotated_versor,
    rotated_three_turns,
    r"\text{three turns}",
)

# %% [markdown]
# At the plot values, the rotated $\vec{\mathbf{x}}$:

# %%
at_values(rotated_versor, values)

# %% [markdown]
# Drawn at the plot values:

# %%
figures.any_length(a=a, b=b, x=x, rotated_versor=rotated_versor, values=values)

# %% [markdown]
# ## It carries $\vec{\mathbf{a}}$ onto the direction of $\vec{\mathbf{b}}$
#
# Applied to $\vec{\mathbf{a}}$ itself, the rotation gives:

# %%
carried: MultiVectorBase = projection_rotation(from_vector=a, to_vector=b)(
    a
).simplified()
carried

# %% [markdown]
# $\vec{\mathbf{b}}$'s direction with $\vec{\mathbf{a}}$'s length,
# $(|\vec{\mathbf{a}}| / |\vec{\mathbf{b}}|) * \vec{\mathbf{b}}$ (the Lean
# `projRotation_carries_from_to`):

# %%
expected: Vector = (G.from_real(a.magnitude() / b.magnitude()) * b).simplified()
expected

# %% [markdown]
# They are equal:

# %%
show_equal(
    r"\text{the carried vector}", carried, expected, r"\text{the expected vector}"
)

# %% [markdown]
# So the versor route, the projection route, and the angle-free three-turn
# construction of *Proof: Rotate from a to b* are one and the same rotation, a fact the
# Lean proofs state directly: the product route is `rotPlane_fromTo_eq_vec_mul`
# (`Bootstrap2D.lean`), the projection route is `projRotation_eq_vec_mul` and
# `projRotation_eq_sandwich` (`ProjectionRotation2D.lean`). The angle was
# scaffolding; the two vectors, multiplied, are the rotation.
