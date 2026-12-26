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
# # Reference: The Dual
#
# The dual of a multivector is what is left of the whole space when it is taken out: in
# space, the dual of a plane is the vector perpendicular to it, and the dual of a vector
# is the plane perpendicular to it. In every dimension, with $I$ the unit of area or of
# volume:
#
# $$
# A^{*} = A * I^{-1}
# $$
#
# In gacalc it is `A.dual()`.
#
# This page is for looking things up. For each kind of value in the plane and in space
# it gives the gacalc call, the coordinates that call computes, and a figure. The pages
# that teach the dual are listed at the end.

# %%
import sympy

from gacalc import g2, g3
from gacalc.base import Real
from gacalc.epixscene.figures import reference_dual as figures
from gacalc.epixscene.frame_scene import Point
from gacalc.nbdisplay import values_for

# %% [markdown]
# ## The plane
#
# The unit of area is $I = 1 * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2$, which gacalc
# prints as $\mathbf{e}_{12}$. It squares to $-1$, so its inverse is its negative:

# %%
g2.e_12.inverse()

# %% [markdown]
# ### A vector
#
# The vector $\vec{\mathbf{a}}$:

# %%
a: g2.Vector = g2.G.symbolic_vector(prefix="a")
b: g2.Vector = g2.G.symbolic_vector(prefix="b")
a

# %% [markdown]
# Its dual is a vector too, $\vec{\mathbf{a}}$ turned a quarter turn clockwise:

# %%
a.dual()

# %% [markdown]
# That is $\vec{\mathbf{a}} * I^{-1}$, the definition of the dual. Proof of the
# coordinates: `dual_vec` in `proofs/GacalcProofs/G2.lean`.

# %% [markdown]
# ### A bivector
#
# The dual of the bivector $B = \vec{\mathbf{a}} \wedge \vec{\mathbf{b}}$ is a plain
# number, the signed area:

# %%
B: g2.Bivector = a ^ b
B.dual()

# %% [markdown]
# ### A plain number
#
# The dual of a plain number $m$ is a bivector:

# %%
m: sympy.Symbol = sympy.Symbol("m", real=True)
g2.G.from_real(m).dual()

# %% [markdown]
# The values used to draw the figure. Change them and rerun.

# %%
values_plane: list[tuple[sympy.Symbol, Real]] = [
    *values_for(a, [1.5, 1]),
]

# %% [markdown]
# Drawn at those values: $\vec{\mathbf{a}}$ and its dual, in blue, a quarter turn
# clockwise from it and the same length.

# %% tags=["remove-input"]
figures.plane(a=a, a_dual=a.dual(), values=values_plane)

# %% [markdown]
# ## Space
#
# The unit of volume is
# $I = 1 * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2 * \vec{\mathbf{e}}_3$, which gacalc
# prints as $\mathbf{e}_{123}$. Its inverse is its negative too:

# %%
g3.e_123.inverse()

# %% [markdown]
# ### A vector
#
# The vector $\vec{\mathbf{p}}$:

# %%
p: g3.Vector = g3.G.symbolic_vector(prefix="p")
q: g3.Vector = g3.G.symbolic_vector(prefix="q")
w: g3.Vector = g3.G.symbolic_vector(prefix="w")
p

# %% [markdown]
# Its dual is a bivector, the plane perpendicular to it. Each coordinate of the vector
# moves to the coordinate plane that does not contain its axis:

# %%
p.dual()

# %% [markdown]
# ### A bivector
#
# The dual of the bivector $B = \vec{\mathbf{p}} \wedge \vec{\mathbf{q}}$ is a vector,
# perpendicular to its plane:

# %%
B_space: g3.Bivector = p ^ q
B_space.dual()

# %% [markdown]
# That vector is the cross product $\vec{\mathbf{p}} \times \vec{\mathbf{q}}$, which the
# Lean proofs define as this dual: `cross` in `proofs/GacalcProofs/Cross.lean`.

# %% [markdown]
# ### A trivector
#
# The dual of the trivector $V = \vec{\mathbf{p}} \wedge \vec{\mathbf{q}} \wedge
# \vec{\mathbf{w}}$ is a plain number, the signed volume
# $\det(\vec{\mathbf{p}}, \vec{\mathbf{q}}, \vec{\mathbf{w}})$:

# %%
V: g3.Trivector = (p ^ q ^ w).simplified()
V.dual()

# %% [markdown]
# The values used to draw the figure. Change them and rerun.

# %%
values_space: list[tuple[sympy.Symbol, Real]] = [
    *values_for(p, [1.5, 0, 0.5]),
    *values_for(q, [0, 1.5, 0.5]),
]
LOWER_LEFT: Point = Point(x=-3.2, y=-2.2)
UPPER_RIGHT: Point = Point(x=4.6, y=3.4)

# %% [markdown]
# Drawn at those values: the plane of $B = \vec{\mathbf{p}} \wedge \vec{\mathbf{q}}$,
# and its dual in blue, the vector standing straight out of it.

# %% tags=["remove-input"]
figures.space(
    p=p,
    q=q,
    normal=B_space.dual(),
    values=values_space,
    lower_left=LOWER_LEFT,
    upper_right=UPPER_RIGHT,
)

# %% [markdown]
# ## Taught in
#
# - The plane: {doc}`../dual`, equation {eq}`eq-dual`.
# - Space: {doc}`../dual-3d`, equation {eq}`eq-dual-of-plane`.
