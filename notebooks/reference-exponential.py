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
# one. The book does not teach the exponential by name; its entry in the library
# reference is {py:meth}`~gacalc.base.MultiVectorBase.exp`.
#
# The rotor it makes turns vectors as {doc}`reference-rotation` shows, and the figures
# are there.

# %%
import sympy

from gacalc import g2, g3
from gacalc.nbdisplay import show_difference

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
turn: g2.Versor = (g2.Scalar(theta) * g2.e_12).exp()
turn

# %% [markdown]
# A vector times that rotor is the vector turned by $\theta$. For a vector
# $\vec{\mathbf{v}}$, the difference between $\vec{\mathbf{v}} * e^{\theta *
# (\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2)}$ and `v.rotate(theta)`:

# %%
v_1: sympy.Symbol
v_2: sympy.Symbol
v_1, v_2 = sympy.symbols("v_1 v_2", real=True)
v: g2.Vector = g2.Scalar(v_1) * g2.e_1 + g2.Scalar(v_2) * g2.e_2
show_difference((v * turn).simplified(), v.rotate(theta))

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
rotor: g3.Versor = (g3.Scalar(-theta / 2) * g3.e_12).exp()
rotor

# %% [markdown]
# A rotor has magnitude $1$:

# %%
sympy.simplify(sympy.sympify(rotor.magnitude()))
