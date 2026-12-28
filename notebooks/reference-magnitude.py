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
# # Reference: Magnitude
#
# The magnitude of a multivector is its size: the length of a vector, the area of a
# bivector, the volume of a trivector. In every dimension:
#
# $$
# |A| = \sqrt{\langle \tilde{A} * A \rangle_0}
# $$
#
# In gacalc it is `A.magnitude()`, or `abs(A)`.
#
# This page is for looking things up. For each kind of value in the plane and in space
# it gives the gacalc call and the coordinates that call computes, with a figure for the
# plane. The pages that teach magnitude are listed at the end.

# %%
import sympy

from gacalc import g2, g3
from gacalc.base import Real
from gacalc.epixscene.figures import reference_magnitude as figures
from gacalc.nbdisplay import values_for

# %% [markdown]
# ## The plane
#
# ### A vector
#
# $$
# |\vec{\mathbf{a}}| = \sqrt{a_1^2 + a_2^2}
# $$

# %%
a: g2.Vector = g2.G.symbolic_vector(prefix="a")
b: g2.Vector = g2.G.symbolic_vector(prefix="b")
a.magnitude()

# %% [markdown]
# Its square is the vector times itself, $\vec{\mathbf{a}} * \vec{\mathbf{a}}$, a plain
# number:

# %%
a * a

# %% [markdown]
# The values used to draw the figures. Change them and rerun.

# %%
values_plane: list[tuple[sympy.Symbol, Real]] = [
    *values_for(a, [2, 1]),
    *values_for(b, [0.5, 1.5]),
]

# %% [markdown]
# Drawn at those values, this is the Pythagorean theorem. Walk $a_1$ along
# $\vec{\mathbf{e}}_1$, in green, then $a_2$ along $\vec{\mathbf{e}}_2$, in blue: the
# two legs of a right triangle. $\vec{\mathbf{a}}$ is its hypotenuse, so
# $|\vec{\mathbf{a}}|^2 = a_1^2 + a_2^2$. The numbers in the figure are computed from
# the values above.

# %% tags=["remove-input"]
figures.pythagoras(a=a, length_a=a.magnitude(), values=values_plane)

# %% [markdown]
# ### A bivector
#
# The magnitude of $B = \vec{\mathbf{a}} \wedge \vec{\mathbf{b}}$ is the area of the
# parallelogram:

# %%
B: g2.Bivector = a ^ b
B.magnitude()

# %% [markdown]
# Take $\vec{\mathbf{a}}$ as the base. The height is the rejection of $\vec{\mathbf{b}}$
# from $\vec{\mathbf{a}}$, the part of $\vec{\mathbf{b}}$ at a right angle to
# $\vec{\mathbf{a}}$, and $\vec{\mathbf{a}}$ times it is the wedge:
# $\vec{\mathbf{a}} * \operatorname{rej}_{\vec{\mathbf{a}}}(\vec{\mathbf{b}}) = \vec{\mathbf{a}} \wedge \vec{\mathbf{b}}$.
# Proof: `mul_reject_eq_wedge` in `proofs/GacalcProofs/Bootstrap2D.lean`.

# %%
height: g2.Vector = b.rejected_away_from(a)
height

# %% [markdown]
# So the area is base times height:
#
# $$
# |\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}|
#   = |\vec{\mathbf{a}} * \operatorname{rej}_{\vec{\mathbf{a}}}(\vec{\mathbf{b}})|
#   = |\vec{\mathbf{a}}| * |\operatorname{rej}_{\vec{\mathbf{a}}}(\vec{\mathbf{b}})|
# $$

# %% [markdown]
# ### A versor
#
# $$
# |R| = \sqrt{\langle R \rangle_0^2 + |\langle R \rangle_2|^2}
# $$
#
# For $R = \vec{\mathbf{a}} * \vec{\mathbf{b}}$:

# %%
R: g2.Versor = a * b
R.magnitude()

# %% [markdown]
# That is the product of the two lengths, $|\vec{\mathbf{a}}| * |\vec{\mathbf{b}}|$.
# Proof: `lagrange_2d` in `proofs/GacalcProofs/Lagrange.lean`.

# %% [markdown]
# Drawn at the plot values: the length of each vector, and the area of the
# parallelogram, the magnitude of $\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}$. The
# rejection, in blue, is the height standing on the base $\vec{\mathbf{a}}$. The
# numbers in the figure are computed from the values above.

# %% tags=["remove-input"]
figures.base_height(
    a=a,
    b=b,
    foot=b.projected_onto(a),
    length_a=a.magnitude(),
    length_b=b.magnitude(),
    length_height=height.magnitude(),
    area=B.magnitude(),
    values=values_plane,
)

# %% [markdown]
# ## Space
#
# ### A vector
#
# $$
# |\vec{\mathbf{p}}| = \sqrt{p_1^2 + p_2^2 + p_3^2}
# $$

# %%
p: g3.Vector = g3.G.symbolic_vector(prefix="p")
q: g3.Vector = g3.G.symbolic_vector(prefix="q")
w: g3.Vector = g3.G.symbolic_vector(prefix="w")
p.magnitude()

# %% [markdown]
# ### A bivector
#
# The magnitude of $B = \vec{\mathbf{p}} \wedge \vec{\mathbf{q}}$ is the area of the
# parallelogram. Each number that is squared is the area of its shadow on a coordinate
# plane:

# %%
B_space: g3.Bivector = p ^ q
B_space.magnitude()

# %% [markdown]
# ### A trivector
#
# The magnitude of $V = \vec{\mathbf{p}} \wedge \vec{\mathbf{q}} \wedge
# \vec{\mathbf{w}}$ is the volume of the box,
# $|\det(\vec{\mathbf{p}}, \vec{\mathbf{q}}, \vec{\mathbf{w}})|$:

# %%
V: g3.Trivector = (p ^ q ^ w).simplified()
V.magnitude()

# %% [markdown]
# ### A versor
#
# As in the plane, the magnitude of $R = \vec{\mathbf{p}} * \vec{\mathbf{q}}$ is
# $|\vec{\mathbf{p}}| * |\vec{\mathbf{q}}|$. Proof: `lagrange_3d` in
# `proofs/GacalcProofs/Lagrange.lean`.

# %% [markdown]
# The figures for area and volume in space are on {doc}`reference-angle-area-volume`.
#
# ## Taught in
#
# - The plane: {doc}`../vectors-as-number-lines` and {doc}`../bootstrap-product`.
# - Space: {doc}`../three-dimensions` and {doc}`../dual-3d`.
