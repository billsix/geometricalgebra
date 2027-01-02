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
# # Reference: Projection and Rejection
#
# The projection of $A$ onto a blade $B$ is the part of $A$ that lies in $B$; the
# rejection is the part that sticks out of it. The two parts add back to $A$. For any
# blade $B$, in every dimension:
#
# $$
# \operatorname{proj}_{B}(A) = (A \cdot B) * B^{-1}, \qquad
# \operatorname{rej}_{B}(A) = (A \wedge B) * B^{-1}
# $$
#
# In gacalc these are `A.projected_onto(B)` and `A.rejected_away_from(B)`.
#
# This page is for looking things up. For each kind of $A$ and $B$ it gives the formula,
# the gacalc call, the coordinates that call computes, and a figure. The pages that
# teach projection and rejection are listed at the end.

# %%
import sympy

from gacalc import g2, g3
from gacalc.base import Real
from gacalc.epixscene.figures import reference_projection_rejection as figures
from gacalc.nbdisplay import values_for

# %% [markdown]
# ## The plane
#
# ### A vector onto a vector
#
# $$
# \operatorname{proj}_{\vec{\mathbf{a}}}(\vec{\mathbf{x}})
#   = (\vec{\mathbf{x}} \cdot \vec{\mathbf{a}}) * \vec{\mathbf{a}}^{-1}, \qquad
# \operatorname{rej}_{\vec{\mathbf{a}}}(\vec{\mathbf{x}})
#   = (\vec{\mathbf{x}} \wedge \vec{\mathbf{a}}) * \vec{\mathbf{a}}^{-1}
# $$
#
# The vector to project onto, $\vec{\mathbf{a}}$:

# %%
a_1: sympy.Symbol
a_2: sympy.Symbol
x_1: sympy.Symbol
x_2: sympy.Symbol
a_1, a_2, x_1, x_2 = sympy.symbols("a_1 a_2 x_1 x_2", real=True)
a: g2.Vector = g2.G.from_real(a_1) * g2.e_1 + g2.G.from_real(a_2) * g2.e_2
x: g2.Vector = g2.G.from_real(x_1) * g2.e_1 + g2.G.from_real(x_2) * g2.e_2
a

# %% [markdown]
# and the vector to project, $\vec{\mathbf{x}}$:

# %%
x

# %% [markdown]
# The projection, in coordinates:

# %%
projection: g2.Vector = x.projected_onto(a).simplified()
projection

# %% [markdown]
# Both coordinates share one number, $\frac{a_1 * x_1 + a_2 * x_2}{a_1^2 + a_2^2}$, so
# the projection is that number times $\vec{\mathbf{a}}$. Proof:
# `project_eq_dot_mul_inverse` in `proofs/GacalcProofs/Bootstrap2D.lean`.

# %% [markdown]
# The rejection, in coordinates:

# %%
rejection: g2.Vector = x.rejected_away_from(a).simplified()
rejection

# %% [markdown]
# It is the number $\frac{a_1 * x_2 - a_2 * x_1}{a_1^2 + a_2^2}$ times
# $\vec{\mathbf{a}}$ turned a quarter turn,
# $-a_2 * \vec{\mathbf{e}}_1 + a_1 * \vec{\mathbf{e}}_2$. Proof:
# `reject_eq_signedArea_div_smul_rot90` in `proofs/GacalcProofs/Measures.lean`.

# %% [markdown]
# The values used to draw the figure. Change them and rerun.

# %%
values_plane: list[tuple[sympy.Symbol, Real]] = [
    (a_1, 3),
    (a_2, 1),
    (x_1, 1),
    (x_2, 3),
]

# %% [markdown]
# Drawn at those values: the projection in green along $\vec{\mathbf{a}}$, the
# rejection in blue across it.

# %% tags=["remove-input"]
figures.plane(a=a, x=x, projection=projection, values=values_plane)

# %% [markdown]
# ## Space
#
# ### A vector onto a vector
#
# The formulas are the plane's, with a third coordinate:
#
# $$
# \operatorname{proj}_{\vec{\mathbf{p}}}(\vec{\mathbf{x}})
#   = (\vec{\mathbf{x}} \cdot \vec{\mathbf{p}}) * \vec{\mathbf{p}}^{-1}, \qquad
# \operatorname{rej}_{\vec{\mathbf{p}}}(\vec{\mathbf{x}})
#   = (\vec{\mathbf{x}} \wedge \vec{\mathbf{p}}) * \vec{\mathbf{p}}^{-1}
# $$
#
# The vector to project onto, $\vec{\mathbf{p}}$:

# %%
p: g3.Vector = g3.G.symbolic_vector(prefix="p")
x_space: g3.Vector = g3.G.symbolic_vector(prefix="x")
p

# %% [markdown]
# and the vector to project, $\vec{\mathbf{x}}$:

# %%
x_space

# %% [markdown]
# The projection, in coordinates. As in the plane, it is the number
# $\frac{\vec{\mathbf{x}} \cdot \vec{\mathbf{p}}}{|\vec{\mathbf{p}}|^2}$ times
# $\vec{\mathbf{p}}$:

# %%
projection_onto_vector: g3.Vector = x_space.projected_onto(p).simplified()
projection_onto_vector

# %% [markdown]
# The rejection, in coordinates:

# %%
rejection_from_vector: g3.Vector = x_space.rejected_away_from(p).simplified()
rejection_from_vector

# %% [markdown]
# The values used to draw the figures of space. Change them and rerun.
# $\vec{\mathbf{q}}$ is a second vector, used in the next section.

# %%
values_space: list[tuple[sympy.Symbol, Real]] = [
    *values_for(p, [1, 0.5, 0]),
    *values_for(x_space, [1.25, 1, 1.5]),
]

# %% [markdown]
# Drawn at those values: the projection in green along $\vec{\mathbf{p}}$, the
# rejection in blue across it.

# %% tags=["remove-input"]
figures.onto_vector(
    p=p,
    x_space=x_space,
    projection_onto_vector=projection_onto_vector,
    values=values_space,
)

# %% [markdown]
# ### A vector onto a coordinate plane
#
# A plane through the origin is a bivector $B$:
#
# $$
# \operatorname{proj}_{B}(\vec{\mathbf{x}}) = (\vec{\mathbf{x}} \cdot B) * B^{-1},
# \qquad \operatorname{rej}_{B}(\vec{\mathbf{x}}) = (\vec{\mathbf{x}} \wedge B) * B^{-1}
# $$
#
# When $B$ is a coordinate plane, the projection keeps two coordinates and the rejection
# keeps the third. Onto the plane of $\vec{\mathbf{e}}_1$ and $\vec{\mathbf{e}}_2$,
# which gacalc names `e_12`:

# %%
x_space.projected_onto(g3.e_12)

# %% [markdown]
# and the rejection from it:

# %%
x_space.rejected_away_from(g3.e_12)

# %% [markdown]
# ### A vector onto any plane
#
# The plane of two vectors $\vec{\mathbf{p}}$ and $\vec{\mathbf{q}}$ is their wedge,
# $B = \vec{\mathbf{p}} \wedge \vec{\mathbf{q}}$:

# %%
q: g3.Vector = g3.G.symbolic_vector(prefix="q")
B: g3.Bivector = (p ^ q).simplified()
B

# %% [markdown]
# The rejection, in coordinates. The denominator is $|B|^2$, and each coordinate carries
# the same second factor, the number in
# $\vec{\mathbf{x}} \wedge B = \det(\vec{\mathbf{x}}, \vec{\mathbf{p}}, \vec{\mathbf{q}}) * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2 * \vec{\mathbf{e}}_3$:

# %%
rejection_from_plane: g3.Vector = x_space.rejected_away_from(B).simplified()
rejection_from_plane

# %% [markdown]
# The projection is what is left of $\vec{\mathbf{x}}$,
# $\operatorname{proj}_{B}(\vec{\mathbf{x}}) = \vec{\mathbf{x}} - \operatorname{rej}_{B}(\vec{\mathbf{x}})$.
# Its coordinates are not printed here: with every coordinate a symbol they fill
# fourteen lines. The call is `w.projected_onto(B)`. Proof: `project_eq_sub_reject` in
# `proofs/GacalcProofs/Projection3D.lean`.

# %%
projection_onto_plane: g3.Vector = x_space.projected_onto(B).simplified()

# %% [markdown]
# The values of $\vec{\mathbf{q}}$ used to draw the figure, added to the ones above:

# %%
values_with_q: list[tuple[sympy.Symbol, Real]] = [
    *values_space,
    *values_for(q, [0, 1, 0.5]),
]

# %% [markdown]
# Drawn at those values. The plane is ruled with its own graph paper, a line at
# every whole step of $\vec{\mathbf{p}}$ and of $\vec{\mathbf{q}}$, so the projection,
# in green, can be read off as so many $\vec{\mathbf{p}}$ plus so many
# $\vec{\mathbf{q}}$. The rejection, in blue, stands straight out of the plane. The
# dashed lines are the axes seen through the plane.

# %% tags=["remove-input"]
figures.onto_plane(
    p=p,
    q=q,
    x_space=x_space,
    projection_onto_plane=projection_onto_plane,
    values=values_with_q,
)

# %% [markdown]
# ## Taught in
#
# - The plane: {doc}`../projection`; {doc}`../bootstrap-projection`, equations
#   {eq}`eq-bootstrap-projection` and {eq}`eq-bootstrap-rejection`; and
#   {doc}`../bootstrap-projection-from-product`, equations
#   {eq}`eq-bootstrap-projection-product` and {eq}`eq-bootstrap-rejection-product`.
# - Space: {doc}`../projection-rejection-3d` and {doc}`../proof-projection-3d`.
