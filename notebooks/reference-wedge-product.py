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
# # Reference: The Wedge Product
#
# The wedge product of two multivectors keeps, from the product of each pair of their
# parts, the part whose grade is the sum of the two grades. In every dimension:
#
# $$
# A \wedge B = \sum_{r, s}
#   \langle \langle A \rangle_r * \langle B \rangle_s \rangle_{r + s}
# $$
#
# In gacalc this is `A ^ B`, or `A.wedge(B)`. The wedge of two vectors is a bivector:
# the parallelogram they span, with its area and the plane it lies in.
#
# This page is for looking things up. For each kind of $A$ and $B$ it gives the formula,
# the gacalc call, the coordinates that call computes, and a figure. The pages that
# teach the wedge product are listed at the end.

# %%
import sympy

from gacalc import g2, g3
from gacalc.base import Real
from gacalc.epixscene.figures import reference_wedge_product as figures
from gacalc.epixscene.frame_scene import Point
from gacalc.nbdisplay import at_values, values_for

# %% [markdown]
# ## The plane
#
# ### Two vectors
#
# $$
# \vec{\mathbf{a}} \wedge \vec{\mathbf{b}}
#   = \langle \vec{\mathbf{a}} * \vec{\mathbf{b}} \rangle_2
#   = \vec{\mathbf{a}} * \operatorname{rej}_{\vec{\mathbf{a}}}(\vec{\mathbf{b}})
# $$
#
# The first vector, $\vec{\mathbf{a}}$:

# %%
a: g2.Vector = g2.G.symbolic_vector(prefix="a")
b: g2.Vector = g2.G.symbolic_vector(prefix="b")
a

# %% [markdown]
# and the second, $\vec{\mathbf{b}}$:

# %%
b

# %% [markdown]
# The wedge product, in coordinates. gacalc prints the unit of area
# $\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2$ as $\mathbf{e}_{12}$:

# %%
a ^ b

# %% [markdown]
# It is the grade-2 part of the product $\vec{\mathbf{a}} * \vec{\mathbf{b}}$. Proof:
# `wedge_eq_rVectorPart_two` in `proofs/GacalcProofs/GradeProjection.lean`.

# %% [markdown]
# It is also $\vec{\mathbf{a}}$ times the rejection of $\vec{\mathbf{b}}$ from
# $\vec{\mathbf{a}}$. Proof: `mul_reject_eq_wedge` in
# `proofs/GacalcProofs/Bootstrap2D.lean`.

# %% [markdown]
# The order matters: $\vec{\mathbf{b}} \wedge \vec{\mathbf{a}}
# = -\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}$.

# %% [markdown]
# The values used to draw the figure. Change them and rerun.

# %%
values_plane: list[tuple[sympy.Symbol, Real]] = [
    *values_for(a, [2, 1]),
    *values_for(b, [0.5, 1.5]),
]

# %% [markdown]
# Drawn at those values. The number in $\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}$ is the
# area of the parallelogram, with a plus sign when the turn from $\vec{\mathbf{a}}$ to
# $\vec{\mathbf{b}}$ is counterclockwise. At these values the wedge is:

# %%
at_values(a ^ b, values_plane)

# %% tags=["remove-input"]
figures.plane(a=a, b=b, values=values_plane)

# %% [markdown]
# The magnitude of the wedge is one leg of a right triangle. Scale the triangle of
# $\vec{\mathbf{b}}$ over $\vec{\mathbf{a}}$ by the length of $\vec{\mathbf{a}}$: the
# blue leg, at a right angle to $\vec{\mathbf{a}}$, has length
# $|\vec{\mathbf{a}}| * |\vec{\mathbf{b}}| * \sin(\theta)$, the area of the
# parallelogram. The other leg, in gray, is the dot product
# ({doc}`reference-dot-product`), and the hypotenuse is
# $|\vec{\mathbf{a}}| * |\vec{\mathbf{b}}|$, the magnitude of the product
# ({doc}`reference-geometric-product`).

# %% tags=["remove-input"]
figures.triangle(a=a, b=b, values=values_plane)

# %% [markdown]
# ### A vector and a bivector
#
# The plane has no grade 3, so the wedge of a vector and a bivector is zero:

# %%
a ^ (a ^ b)

# %% [markdown]
# ## Space
#
# ### Two vectors
#
# $$
# \vec{\mathbf{p}} \wedge \vec{\mathbf{q}}
#   = \langle \vec{\mathbf{p}} * \vec{\mathbf{q}} \rangle_2
# $$
#
# The first vector, $\vec{\mathbf{p}}$:

# %%
p: g3.Vector = g3.G.symbolic_vector(prefix="p")
q: g3.Vector = g3.G.symbolic_vector(prefix="q")
p

# %% [markdown]
# and the second, $\vec{\mathbf{q}}$:

# %%
q

# %% [markdown]
# The wedge product, in coordinates. It has a part in each coordinate plane; each number
# is the signed area of the parallelogram's shadow on that plane:

# %%
B: g3.Bivector = p ^ q
B

# %% [markdown]
# As in the plane, it is the grade-2 part of the product. Proof:
# `wedge_eq_rVectorPart_two` in `proofs/GacalcProofs/GradeProjection.lean`.

# %% [markdown]
# ### A vector and a bivector, and three vectors
#
# With $B = \vec{\mathbf{p}} \wedge \vec{\mathbf{q}}$:
#
# $$
# \vec{\mathbf{w}} \wedge B = \langle \vec{\mathbf{w}} * B \rangle_3
#   = \vec{\mathbf{w}} \wedge \vec{\mathbf{p}} \wedge \vec{\mathbf{q}}
#   = \det(\vec{\mathbf{w}}, \vec{\mathbf{p}}, \vec{\mathbf{q}})
#   * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2 * \vec{\mathbf{e}}_3
# $$
#
# The vector, $\vec{\mathbf{w}}$:

# %%
w: g3.Vector = g3.G.symbolic_vector(prefix="w")
w

# %% [markdown]
# Its wedge with $B$, in coordinates. gacalc prints the unit of volume
# $\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2 * \vec{\mathbf{e}}_3$ as $\mathbf{e}_{123}$:

# %%
volume_element: g3.Trivector = (w ^ B).simplified()
volume_element

# %% [markdown]
# The number in it is the signed volume of the box the three vectors span, the
# determinant $\det(\vec{\mathbf{w}}, \vec{\mathbf{p}}, \vec{\mathbf{q}})$, which gacalc
# computes as `w.signed_volume(p, q)`. Proof that the squares agree:
# `magnitudeSquared_wedge3_eq_signedVolume_sq` in `proofs/GacalcProofs/Measures.lean`;
# for the sign, `wedge_wedge_eq_signedVolume_smul` in the same file.

# %%
w.signed_volume(p, q)

# %% [markdown]
# The values used to draw the figure. Change them and rerun.

# %%
values_space: list[tuple[sympy.Symbol, Real]] = [
    *values_for(p, [2, 0.5, 0]),
    *values_for(q, [0, 2, 0.5]),
    *values_for(w, [0.25, -0.75, 1.5]),
]
LOWER_LEFT: Point = Point(x=-2.6, y=-1.6)
UPPER_RIGHT: Point = Point(x=4.6, y=3.4)

# %% [markdown]
# Drawn at those values: the parallelogram $\vec{\mathbf{p}} \wedge \vec{\mathbf{q}}$
# shaded, and the box that $\vec{\mathbf{w}}$ sweeps it into.

# %% tags=["remove-input"]
figures.space(
    p=p,
    q=q,
    w=w,
    values=values_space,
    lower_left=LOWER_LEFT,
    upper_right=UPPER_RIGHT,
)

# %% [markdown]
# ## Taught in
#
# - The plane: {doc}`../product-from-projection`; and {doc}`../bootstrap-product`,
#   equation {eq}`eq-bootstrap-dot-wedge-proj-rej`.
# - Space: {doc}`../projection-rejection-3d`, {doc}`../dual-3d` and
#   {doc}`../proof-reciprocal-frame`.
