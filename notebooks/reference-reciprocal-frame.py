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
# # Reference: The Reciprocal Frame
#
# A frame is a set of vectors that can serve as axes: two vectors of the plane that are
# not parallel, or three vectors of space that are not in one plane. Its reciprocal
# frame reads coordinates off it. Each reciprocal vector has dot product $1$ with its
# own frame vector and $0$ with the others, so the dot product of any vector with a
# reciprocal vector is that vector's coordinate along the matching frame vector.
#
# In gacalc the reciprocal frame of a list of vectors is
# `reciprocal_frame([a, b])`, in `gacalc.frame`.
#
# This page is for looking things up. For the plane and for space it gives the formula,
# the gacalc call, the coordinates that call computes, and a figure. The pages that
# teach the reciprocal frame are listed at the end.

# %%
import sympy

from gacalc import g2, g3
from gacalc.base import MultiVectorBase, Real
from gacalc.epixscene.figures import reference_reciprocal_frame as figures
from gacalc.epixscene.frame_scene import Point
from gacalc.frame import reciprocal_frame
from gacalc.nbdisplay import values_for

# %% [markdown]
# ## The plane
#
# For a frame $\vec{\mathbf{a}}, \vec{\mathbf{b}}$, the reciprocal frame is
# $\vec{\mathbf{a}}^1, \vec{\mathbf{b}}^1$:
#
# $$
# \vec{\mathbf{a}}^1
#   = \vec{\mathbf{b}} * (\vec{\mathbf{a}} \wedge \vec{\mathbf{b}})^{-1}, \qquad
# \vec{\mathbf{b}}^1
#   = -\vec{\mathbf{a}} * (\vec{\mathbf{a}} \wedge \vec{\mathbf{b}})^{-1}
# $$
#
# The first frame vector, $\vec{\mathbf{a}}$:

# %%
a: g2.Vector = g2.G.symbolic_vector(prefix="a")
b: g2.Vector = g2.G.symbolic_vector(prefix="b")
a

# %% [markdown]
# and the second, $\vec{\mathbf{b}}$:

# %%
b

# %% [markdown]
# The first reciprocal vector, $\vec{\mathbf{a}}^1$, in coordinates. The denominator is
# the signed area of the frame:

# %%
reciprocal: list[MultiVectorBase] = reciprocal_frame([a, b])
a_reciprocal: MultiVectorBase = reciprocal[0].simplified()
a_reciprocal

# %% [markdown]
# That is $\vec{\mathbf{b}} * (\vec{\mathbf{a}} \wedge \vec{\mathbf{b}})^{-1}$. Proof of
# the coordinates: `recip1_vec` in `proofs/GacalcProofs/ReciprocalFrame2D.lean`.

# %% [markdown]
# and the second, $\vec{\mathbf{b}}^1$:

# %%
b_reciprocal: MultiVectorBase = reciprocal[1].simplified()
b_reciprocal

# %% [markdown]
# That is $-\vec{\mathbf{a}} * (\vec{\mathbf{a}} \wedge \vec{\mathbf{b}})^{-1}$. Proof
# of the coordinates: `recip2_vec` in the same file.

# %% [markdown]
# $\vec{\mathbf{a}}^1$ has dot product $1$ with $\vec{\mathbf{a}}$:

# %%
a_reciprocal.dot(a).simplified()

# %% [markdown]
# and $0$ with $\vec{\mathbf{b}}$:

# %%
a_reciprocal.dot(b).simplified()

# %% [markdown]
# The values used to draw the figure. Change them and rerun.

# %%
values_plane: list[tuple[sympy.Symbol, Real]] = [
    *values_for(a, [2, 0.5]),
    *values_for(b, [0.5, 1.5]),
]

# %% [markdown]
# Drawn at those values: the frame in black and the reciprocal frame in blue.
# $\vec{\mathbf{a}}^1$ is at a right angle to $\vec{\mathbf{b}}$, and
# $\vec{\mathbf{b}}^1$ to $\vec{\mathbf{a}}$.

# %% tags=["remove-input"]
figures.plane(
    a=a,
    b=b,
    a_reciprocal=a_reciprocal,
    b_reciprocal=b_reciprocal,
    values=values_plane,
)

# %% [markdown]
# ## Space
#
# For a frame $\vec{\mathbf{p}}, \vec{\mathbf{q}}, \vec{\mathbf{w}}$, with
# $V = \vec{\mathbf{p}} \wedge \vec{\mathbf{q}} \wedge \vec{\mathbf{w}}$:
#
# $$
# \vec{\mathbf{p}}^1 = (\vec{\mathbf{q}} \wedge \vec{\mathbf{w}}) * V^{-1}
#   = \frac{\vec{\mathbf{q}} \times \vec{\mathbf{w}}}
#          {\det(\vec{\mathbf{p}}, \vec{\mathbf{q}}, \vec{\mathbf{w}})}, \qquad
# \vec{\mathbf{q}}^1
#   = \frac{\vec{\mathbf{w}} \times \vec{\mathbf{p}}}
#          {\det(\vec{\mathbf{p}}, \vec{\mathbf{q}}, \vec{\mathbf{w}})}, \qquad
# \vec{\mathbf{w}}^1
#   = \frac{\vec{\mathbf{p}} \times \vec{\mathbf{q}}}
#          {\det(\vec{\mathbf{p}}, \vec{\mathbf{q}}, \vec{\mathbf{w}})}
# $$
#
# The first reciprocal vector, $\vec{\mathbf{p}}^1$, in coordinates. The denominator is
# the signed volume of the frame:

# %%
p: g3.Vector = g3.G.symbolic_vector(prefix="p")
q: g3.Vector = g3.G.symbolic_vector(prefix="q")
w: g3.Vector = g3.G.symbolic_vector(prefix="w")
p_reciprocal: MultiVectorBase = reciprocal_frame([p, q, w])[0].simplified()
p_reciprocal

# %% [markdown]
# That is $\vec{\mathbf{q}} \times \vec{\mathbf{w}}$ divided by the signed volume.
# Proof: `recip1_eq_smul_cross` in `proofs/GacalcProofs/ReciprocalFrame3D.lean`.

# %% [markdown]
# It has dot product $1$ with $\vec{\mathbf{p}}$:

# %%
p_reciprocal.dot(p).simplified()

# %% [markdown]
# and $0$ with $\vec{\mathbf{q}}$:

# %%
p_reciprocal.dot(q).simplified()

# %% [markdown]
# The values used to draw the figure. Change them and rerun.

# %%
values_space: list[tuple[sympy.Symbol, Real]] = [
    *values_for(p, [1, -0.5, 1]),
    *values_for(q, [1, 0.25, 0]),
    *values_for(w, [0, 1, 0.25]),
]
LOWER_LEFT: Point = Point(x=-1.4, y=-1.0)
UPPER_RIGHT: Point = Point(x=2.6, y=2.0)

# %% [markdown]
# Drawn at those values: the frame in black, the parallelogram of $\vec{\mathbf{q}}$ and
# $\vec{\mathbf{w}}$ shaded, and $\vec{\mathbf{p}}^1$ in blue, standing straight out of
# that parallelogram.

# %% tags=["remove-input"]
figures.space(
    p=p,
    q=q,
    w=w,
    p_reciprocal=p_reciprocal,
    values=values_space,
    lower_left=LOWER_LEFT,
    upper_right=UPPER_RIGHT,
)

# %% [markdown]
# ## Taught in
#
# {doc}`../frames-qr` and {doc}`../proof-reciprocal-frame` (in space; the plane is the
# same with two vectors).
