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
# # Reference: The Exponential
#
# The exponential of a bivector is a rotor. For a unit bivector $i$, which squares to
# $-1$, and an angle $\theta$:
#
# $$
# e^{\theta * i} = \cos(\theta) + \sin(\theta) * i
# $$
#
# It is the same series as the exponential of a number, and it comes out as a cosine
# and a sine because $i * i = -1$. For any bivector $A$ the angle is its size:
# $e^{A} = \cos(|A|) + \sin(|A|) * A / |A|$.
#
# In gacalc it is `A.exp()`, for a plain number or a bivector. A vector has no
# exponential here: it squares to a positive number, and gacalc raises an error for
# one. {doc}`../geometric-product` names it, where the rotor of the plane is introduced;
# its entry in the library reference is {py:meth}`~gacalc.base.MultiVectorBase.exp`.
#
# The rotor it makes turns vectors as {doc}`reference-rotation` shows, and the figures
# are there.

# %%
import sympy

from gacalc import g2, g3

# %% [markdown]
# ## The plane
#
# $$
# e^{\theta * (\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2)}
#   = \cos(\theta) + \sin(\theta) * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2
# $$
#
# With $\theta$ a positive angle, the exponential of $\theta$ times the unit of area,
# which gacalc prints as $\mathbf{e}_{12}$:

# %%
theta: sympy.Symbol = sympy.Symbol("theta", positive=True)
turn: g2.Versor = (g2.G.from_real(theta) * g2.e_12).exp()
turn

# %% [markdown]
# A vector times that rotor is the vector turned by $\theta$:
# $\vec{\mathbf{v}} * e^{\theta * (\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2)}$ is
# `v.rotate(theta)`. Proof: `expBivector_eq_fullAngleRotor` in
# `proofs/GacalcProofs/Exp.lean` with `vec_mul_fullAngleRotor` in
# `proofs/GacalcProofs/Rotation2D.lean`.

# %%
v: g2.Vector = g2.G.symbolic_vector(prefix="v")
(v * turn).simplified()

# %% [markdown]
# ## Space
#
# The rotor that turns by $\theta$ in the plane of a unit bivector $i$ is the
# exponential of half the angle, with a minus sign:
#
# $$
# e^{-i * \theta / 2} = \cos(\theta / 2) - \sin(\theta / 2) * i
# $$
#
# In the plane of $\vec{\mathbf{e}}_1$ and $\vec{\mathbf{e}}_2$:

# %%
rotor: g3.Versor = (g3.G.from_real(-theta / 2) * g3.e_12).exp()
rotor

# %% [markdown]
# A rotor has magnitude $1$:

# %%
sympy.simplify(sympy.sympify(rotor.magnitude()))
