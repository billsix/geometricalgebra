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
# # Reference: Rotation
#
# A rotation turns every vector through the same angle in the same plane. There are two
# ways to say which rotation: by its plane and angle, or by one vector and where it
# should end up. In every dimension, for a unit bivector $i$ of the plane and an angle
# $\theta$:
#
# $$
# R_{\theta}(\vec{\mathbf{x}}) = R * \vec{\mathbf{x}} * \tilde{R}, \qquad
# R = \cos(\theta / 2) - \sin(\theta / 2) * i
# $$
#
# and from the direction of $\vec{\mathbf{a}}$ to the direction of $\vec{\mathbf{b}}$:
#
# $$
# R_{\vec{\mathbf{a}}}^{\vec{\mathbf{b}}}(\vec{\mathbf{x}}) = R *
# \vec{\mathbf{x}} * R^{-1}, \qquad R = \vec{\mathbf{b}} * \vec{\mathbf{a}} +
# |\vec{\mathbf{a}}| * |\vec{\mathbf{b}}|
# $$
#
# for two nonzero vectors that do not point in opposite directions. For an opposite
# pair $R$ is zero and has no inverse: a half turn does not say which plane to turn in.
#
# In gacalc these are `plane_rotation(a, b)(θ)` and
# `versor_rotation(from_vector=a, to_vector=b)`, both in `gacalc.transforms`. In the
# plane there are also `v.rotate(θ)` and `v.rotate_90_degrees()`.
#
# This page is for looking things up. For the plane and for space it gives each way of
# rotating, the gacalc call, the coordinates that call computes, and a figure. The pages
# that teach rotation are listed at the end.

# %%

import sympy

from gacalc import g2, g3
from gacalc.base import MultiVectorBase, Real
from gacalc.epixscene.figures import reference_rotation as figures
from gacalc.naturalbasis import rotation_from_to
from gacalc.nbdisplay import values_for
from gacalc.transforms import plane_rotation

# %% [markdown]
# ## The plane
#
# ### The quarter turn
#
# $$
# R_{\pi/2}(\vec{\mathbf{x}})
#   = \vec{\mathbf{x}} * (\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2)
# $$
#
# The vector to turn, $\vec{\mathbf{x}}$:

# %%
x: g2.Vector = g2.G.symbolic_vector(prefix="x")
x

# %% [markdown]
# Turned a quarter turn counterclockwise, in coordinates:

# %%
x.rotate_90_degrees()

# %% [markdown]
# That is $\vec{\mathbf{x}}$ times the unit of area, which gacalc names `e_12`. Proof:
# `rot90_eq_mul_e12` in `proofs/GacalcProofs/NaturalBasis2D.lean`.

# %%
x * g2.e_12

# %% [markdown]
# ### By an angle
#
# $$
# R_{\theta}(\vec{\mathbf{x}})
#   = \cos(\theta) * \vec{\mathbf{x}}
#   + \sin(\theta) * R_{\pi/2}(\vec{\mathbf{x}})
#   = \vec{\mathbf{x}} * (\cos(\theta)
#   + \sin(\theta) * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2)
# $$
#
# In coordinates:

# %%
theta: sympy.Symbol = sympy.Symbol("theta", real=True)
rotated: g2.Vector = x.rotate(theta)
rotated

# %% [markdown]
# That is
# $\vec{\mathbf{x}} * (\cos(\theta) + \sin(\theta) * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2)$.
# Proof: `vec_mul_fullAngleRotor` in `proofs/GacalcProofs/Rotation2D.lean`.

# %% [markdown]
# ### From the direction of one vector to the direction of another
#
# The rotation that carries the direction of $\vec{\mathbf{a}}$ to the direction of
# $\vec{\mathbf{b}}$ needs no angle: the cosine and the sine of its angle are in
# $\vec{\mathbf{a}} \cdot \vec{\mathbf{b}}$ and $\vec{\mathbf{a}} \wedge
# \vec{\mathbf{b}}$.
#
# $$
# R_{\vec{\mathbf{a}}}^{\vec{\mathbf{b}}}(\vec{\mathbf{x}})
#   = \frac{(a_1 * b_1 + a_2 * b_2) * \vec{\mathbf{x}}
#   + (a_1 * b_2 - a_2 * b_1) * R_{\pi/2}(\vec{\mathbf{x}})}
#   {|\vec{\mathbf{a}}| * |\vec{\mathbf{b}}|}
# $$
#
# In coordinates:

# %%
a: g2.Vector = g2.G.symbolic_vector(prefix="a")
b: g2.Vector = g2.G.symbolic_vector(prefix="b")
carried: g2.Vector = rotation_from_to(from_vector=a, to_vector=b)(x).simplified()
carried

# %% [markdown]
# The same rotation as a versor, $R = \vec{\mathbf{b}} * \vec{\mathbf{a}} +
# |\vec{\mathbf{a}}| * |\vec{\mathbf{b}}|$:

# %%
R: MultiVectorBase = g2.Vector.versor_from_vectors(from_vector=a, to_vector=b)
R

# %% [markdown]
# $R * \vec{\mathbf{x}} * R^{-1}$ has the coordinates above.

# %% [markdown]
# The values used to draw the figure. Change them and rerun.

# %%
values_plane: list[tuple[sympy.Symbol, Real]] = [
    *values_for(x, [2, 0.5]),
    (theta, sympy.pi / 3),
]

# %% [markdown]
# Drawn at those values: $\vec{\mathbf{x}}$ and, in blue, $\vec{\mathbf{x}}$ turned by
# $\theta$. The two have the same length.

# %% tags=["remove-input"]
figures.plane(x=x, rotated=rotated, values=values_plane)

# %% [markdown]
# ## Space
#
# ### In a coordinate plane, by an angle
#
# A rotation in the plane of $\vec{\mathbf{e}}_1$ and $\vec{\mathbf{e}}_2$ turns the
# first two coordinates as the plane's rotation does and leaves the third alone. The
# vector to turn, $\vec{\mathbf{x}}$:

# %%
x_space: g3.Vector = g3.G.symbolic_vector(prefix="x")
x_space


# %% [markdown]
# Turned by $\theta$ in that plane, in coordinates:


# %%
turned: MultiVectorBase = plane_rotation(g3.e_1, g3.e_2)(theta)(x_space).simplified()
turned

# %% [markdown]
# That is `plane_rotation(g3.e_1, g3.e_2)(theta)`, the rotation as a function, for any
# two vectors that span the plane. With the rotor $R = \cos(\theta / 2) -
# \sin(\theta / 2) * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2$, the product
# $R * \vec{\mathbf{x}} * \tilde{R}$ has the same coordinates.

# %% [markdown]
# ### From the direction of one vector to the direction of another
#
# In space the rotation from $\vec{\mathbf{p}}$ to $\vec{\mathbf{q}}$ turns in their
# plane. Its versor, $R = \vec{\mathbf{q}} * \vec{\mathbf{p}} + |\vec{\mathbf{p}}| *
# |\vec{\mathbf{q}}|$:

# %%
p: g3.Vector = g3.G.symbolic_vector(prefix="p")
q: g3.Vector = g3.G.symbolic_vector(prefix="q")
g3.Vector.versor_from_vectors(from_vector=p, to_vector=q)

# %% [markdown]
# `versor_rotation(from_vector=p, to_vector=q)` is the rotation as a function. With
# every coordinate a symbol, what it does to a vector fills many lines, so that is not
# printed here. It carries $\vec{\mathbf{p}}$ to the direction of $\vec{\mathbf{q}}$:
# the wedge of the result with $\vec{\mathbf{q}}$ is zero.

# %% [markdown]
# The values used to draw the figure. Change them and rerun.

# %%
values_space: list[tuple[sympy.Symbol, Real]] = [
    *values_for(x_space, [1.5, 0, 1.5]),
    (theta, sympy.pi / 2),
]

# %% [markdown]
# Drawn at those values: the plane of $\vec{\mathbf{e}}_1$ and $\vec{\mathbf{e}}_2$,
# $\vec{\mathbf{x}}$, and in blue $\vec{\mathbf{x}}$ turned by $\theta$ in that plane.
# The dashed lines drop each one to the plane: the foot turns, the height stays.

# %% tags=["remove-input"]
figures.space(x_space=x_space, turned=turned, values=values_space)

# %% [markdown]
# ## Taught in
#
# - The plane: {doc}`../rotate`, equation {eq}`eq-rotate-formula`;
#   {doc}`../bootstrap-rotation`, equation {eq}`eq-bootstrap-rotation`;
#   {doc}`../bootstrap-rotation-from-projection`, equation
#   {eq}`eq-bootstrap-rotation-from-to`; {doc}`../bootstrap-rotation-from-product`,
#   equation {eq}`eq-bootstrap-rotation-sandwich`; and
#   {doc}`../rotation-from-vectors`.
# - Space: {doc}`../rotation-from-vectors` and {doc}`../blade-square-sign`.
