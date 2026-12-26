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
# # Reference: Reflection
#
# Reflecting $A$ in a blade $B$ keeps the part of $A$ that lies in $B$ and turns the
# part that sticks out of it around. In every dimension:
#
# $$
# \operatorname{ref}_{B}(A)
#   = \operatorname{proj}_{B}(A) - \operatorname{rej}_{B}(A)
# $$
#
# In gacalc it is `A.reflected_across(B)`.
#
# This page is for looking things up. For each kind of $A$ and $B$ it gives the formula,
# the gacalc call, the coordinates that call computes, and a figure. The pages that
# teach reflection are listed at the end.

# %%
import sympy

from gacalc import g2, g3
from gacalc.base import Real
from gacalc.epixscene.figures import reference_reflection as figures
from gacalc.nbdisplay import values_for

# %% [markdown]
# ## The plane
#
# ### A vector in the line of a vector
#
# $$
# \operatorname{ref}_{\vec{\mathbf{a}}}(\vec{\mathbf{x}})
#   = \vec{\mathbf{a}} * \vec{\mathbf{x}} * \vec{\mathbf{a}}^{-1}
# $$
#
# The vector to reflect, $\vec{\mathbf{x}}$:

# %%
x_1: sympy.Symbol
x_2: sympy.Symbol
a_1: sympy.Symbol
a_2: sympy.Symbol
x_1, x_2, a_1, a_2 = sympy.symbols("x_1 x_2 a_1 a_2", real=True)
x: g2.Vector = g2.G.from_real(x_1) * g2.e_1 + g2.G.from_real(x_2) * g2.e_2
a: g2.Vector = g2.G.from_real(a_1) * g2.e_1 + g2.G.from_real(a_2) * g2.e_2
x

# %% [markdown]
# and the vector whose line is the mirror, $\vec{\mathbf{a}}$:

# %%
a

# %% [markdown]
# The reflection, in coordinates:

# %%
reflection: g2.Vector = x.reflected_across(a).simplified()
reflection

# %% [markdown]
# It is twice the projection of $\vec{\mathbf{x}}$ onto $\vec{\mathbf{a}}$, minus
# $\vec{\mathbf{x}}$:
# $\frac{2 * (x_1 * a_1 + x_2 * a_2)}{a_1^2 + a_2^2} * \vec{\mathbf{a}} - \vec{\mathbf{x}}$.
# Proof: `reflectVec_eq` in `proofs/GacalcProofs/Reflect.lean`.

# %% [markdown]
# It is also the product $\vec{\mathbf{a}} * \vec{\mathbf{x}} * \vec{\mathbf{a}}^{-1}$.
# Proof: `reflectVec_eq_sandwich` in `proofs/GacalcProofs/Reflect.lean`.

# %% [markdown]
# The values used to draw the figure. Change them and rerun.

# %%
values_plane: list[tuple[sympy.Symbol, Real]] = [
    (x_1, 0.5),
    (x_2, 1.75),
    (a_1, 2),
    (a_2, 1),
]

# %% [markdown]
# Drawn at those values: the line of $\vec{\mathbf{a}}$ is the mirror, and the
# reflection is in blue. The dashed line from $\vec{\mathbf{x}}$ to its reflection
# crosses the mirror at a right angle, at the projection of $\vec{\mathbf{x}}$.

# %% tags=["remove-input"]
figures.plane(x=x, a=a, reflection=reflection, values=values_plane)

# %% [markdown]
# ## Space
#
# ### A vector in the line of a vector
#
# The formula is the plane's:
#
# $$
# \operatorname{ref}_{\vec{\mathbf{p}}}(\vec{\mathbf{x}})
#   = \vec{\mathbf{p}} * \vec{\mathbf{x}} * \vec{\mathbf{p}}^{-1}
#   = \frac{2 * (\vec{\mathbf{x}} \cdot \vec{\mathbf{p}})}{|\vec{\mathbf{p}}|^2}
#     * \vec{\mathbf{p}} - \vec{\mathbf{x}}
# $$
#
# The vector to reflect, $\vec{\mathbf{x}}$:

# %%
p: g3.Vector = g3.G.symbolic_vector(prefix="p")
q: g3.Vector = g3.G.symbolic_vector(prefix="q")
x_space: g3.Vector = g3.G.symbolic_vector(prefix="x")
x_space

# %% [markdown]
# Its reflection in the line of $\vec{\mathbf{p}}$ is twice the projection minus
# $\vec{\mathbf{x}}$. Proof: `reflectVec_eq` in `proofs/GacalcProofs/Reflect.lean`.

# %%
x_space.reflected_across(p).simplified()

# %% [markdown]
# ### A vector in a coordinate plane
#
# A plane through the origin is a bivector $B$, and reflecting in it is
#
# $$
# \operatorname{ref}_{B}(\vec{\mathbf{x}}) = -B * \vec{\mathbf{x}} * B^{-1}
# $$
#
# In the plane of $\vec{\mathbf{e}}_1$ and $\vec{\mathbf{e}}_2$, which gacalc names
# `e_12`, the reflection changes the sign of the third coordinate:

# %%
x_space.reflected_across(g3.e_12)

# %% [markdown]
# ### A vector in any plane
#
# The plane of $\vec{\mathbf{p}}$ and $\vec{\mathbf{q}}$ is
# $B = \vec{\mathbf{p}} \wedge \vec{\mathbf{q}}$. With every coordinate a symbol the
# reflection's coordinates fill many lines, so they are not printed here. The call is
# `w.reflected_across(B)`. It is the projection onto the plane minus the rejection from
# it, which is how the Lean proofs define it: `reflectPlane` in
# `proofs/GacalcProofs/Reflect.lean`.

# %%
B: g3.Bivector = (p ^ q).simplified()
reflection_in_plane: g3.Vector = x_space.reflected_across(B).simplified()

# %% [markdown]
# The values used to draw the figure. Change them and rerun.

# %%
values_space: list[tuple[sympy.Symbol, Real]] = [
    *values_for(p, [1, 0.5, 0]),
    *values_for(q, [0, 1, 0.5]),
    *values_for(x_space, [1.25, 1, 1.5]),
]

# %% [markdown]
# Drawn at those values: the plane is the mirror, ruled with a line at every whole step
# of $\vec{\mathbf{p}}$ and of $\vec{\mathbf{q}}$. The reflection is in blue, dashed
# because it is behind the plane, as far behind as $\vec{\mathbf{x}}$ is in front. The
# thin line from $\vec{\mathbf{x}}$ to its reflection passes straight through the
# plane.

# %% tags=["remove-input"]
figures.space(
    p=p,
    q=q,
    x_space=x_space,
    reflection_in_plane=reflection_in_plane,
    values=values_space,
)

# %% [markdown]
# ## Taught in
#
# - The plane: {doc}`../reflection`, equations {eq}`eq-reflect-vector` and
#   {eq}`eq-reflect-sandwich`.
# - Space: {doc}`../reflection-3d`, equation {eq}`eq-reflect-plane`.
