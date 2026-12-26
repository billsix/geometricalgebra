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
# # The cross product by the natural basis — calculations
#
# Companion to the *Proof: The Cross Product by Reduction to the Natural Basis* chapter.
# The projection chapters made a hard problem easy by turning the picture until one
# vector lay on an axis. The cross product works the same way. Three plane rotations
# turn the pair so that $\vec{\mathbf{a}}$ lies on $\vec{\mathbf{e}}_1$ and
# $\vec{\mathbf{b}}$ in the $\mathbf{e}_{12}$ plane; there the cross product is a
# multiple of $\vec{\mathbf{e}}_3$ you can read off; turning back gives the cross
# product of the original pair. This notebook works each step with symbolic coordinates,
# so every result is a formula for every pair the three turns exist for:
# $\vec{\mathbf{a}}$ not along $\vec{\mathbf{e}}_3$, and $\vec{\mathbf{b}}$ not parallel
# to $\vec{\mathbf{a}}$. The steps say what to do otherwise. The notebook then compares
# the result with gacalc's cross product, `gacalc.vectorcalc.cross`. Numbers appear only
# to draw the figures.
#
# This is the runnable, symbolic twin of the Lean capstone `cross_via_reduction`
# (and its form through `alignNB`, `cross_via_reduction_of_vectors`) in
# `proofs/GacalcProofs/CrossNaturalBasis.lean`, whose engine is the three
# elementary cross-equivariances assembled by `cross_reduceToPlane_equivariant`.

# %%
import sympy

from gacalc import g2
from gacalc.base import Real
from gacalc.epixscene.figures import proof_cross as figures
from gacalc.functions import InvertibleFunction, inverse
from gacalc.g3 import G, Vector, e_1, e_2, e_3
from gacalc.naturalbasis import in_plane, rotation_from_to
from gacalc.nbdisplay import (
    at_values,
    show_equal,
    values_for,
)
from gacalc.vectorcalc import cross

# %% [markdown]
# ## The vectors
#
# $\vec{\mathbf{a}}$ and $\vec{\mathbf{b}}$, every coordinate a symbol:

# %%
a_1: sympy.Symbol
a_2: sympy.Symbol
a_3: sympy.Symbol
a_1, a_2, a_3 = sympy.symbols("a_1 a_2 a_3", real=True)
a: Vector = G.from_real(a_1) * e_1 + G.from_real(a_2) * e_2 + G.from_real(a_3) * e_3
a

# %% [markdown]
# and $\vec{\mathbf{b}}$:

# %%
b: Vector = G.symbolic_vector(prefix="b")
b

# %% [markdown]
# The values used to draw the figures. Change them and rerun.

# %%
values: list[tuple[sympy.Symbol, Real]] = [
    (a_1, 1),
    (a_2, 2),
    (a_3, 2),
    *values_for(b, [0, 2, 1]),
]

# %% [markdown]
# Drawn at the plot values:

# %%
figures.given(a=a, b=b, values=values)

# %% [markdown]
# ## Rotating in a coordinate plane
#
# Each of the three turns is the rotation from one direction to another of *Proof:
# Rotate from the Direction of a to the Direction of b* (`rotation_from_to`), applied in
# one coordinate plane by `in_plane(rotation, first, second, v)`: it copies
# $\vec{\mathbf{x}}$'s coordinates along the two basis vectors into a 2D vector, rotates
# it, and writes the pair back, leaving the third coordinate alone.

# %% [markdown]
# ## Step 1: swing $\vec{\mathbf{a}}$'s shadow in the $\mathbf{e}_{12}$ plane onto the $\vec{\mathbf{e}}_1$ axis
#
# The rotation from $\vec{\mathbf{a}}$'s shadow
# $a_1 * \vec{\mathbf{e}}_1 + a_2 * \vec{\mathbf{e}}_2$ to $\vec{\mathbf{e}}_1$:

# %%
R_xy: InvertibleFunction[g2.Vector] = rotation_from_to(
    g2.G.from_real(a_1) * g2.e_1 + g2.G.from_real(a_2) * g2.e_2,
    g2.e_1,
)
R_xy

# %% [markdown]
# It leaves $\vec{\mathbf{a}}$ in the $\mathbf{e}_{13}$ plane:

# %%
a_step_1: Vector = in_plane(R_xy, e_1, e_2, a).simplified()
a_step_1

# %% [markdown]
# ## Step 2: swing $\vec{\mathbf{a}}$ down onto $\vec{\mathbf{e}}_1$
#
# The rotation, in the $\mathbf{e}_{13}$ plane, from $\vec{\mathbf{a}}$'s new direction
# to $\vec{\mathbf{e}}_1$:

# %%
R_xz: InvertibleFunction[g2.Vector] = rotation_from_to(
    g2.G.from_real(a_step_1.coefficient(e_1)) * g2.e_1
    + g2.G.from_real(a_step_1.coefficient(e_3)) * g2.e_2,
    g2.e_1,
)
R_xz


# %% [markdown]
# Steps 1 and 2 together, applied to any vector:


# %%
def align_a(x: Vector) -> Vector:
    """Steps 1 and 2: the two turns that put ``a`` on ``e_1``."""
    return in_plane(R_xz, e_1, e_3, in_plane(R_xy, e_1, e_2, x))


# %% [markdown]
# $\vec{\mathbf{a}}$ lands on $\vec{\mathbf{e}}_1$ at its length $|\vec{\mathbf{a}}|$:

# %%
a_aligned: Vector = align_a(a).simplified()
a_aligned

# %% [markdown]
# and $\vec{\mathbf{b}}$ rides along to $\vec{\mathbf{b}}'$:

# %%
b_aligned: Vector = align_a(b).simplified()
b_aligned

# %% [markdown]
# At the plot values, $\vec{\mathbf{a}}$ on $\vec{\mathbf{e}}_1$:

# %%
at_values(a_aligned, values)

# %% [markdown]
# and $\vec{\mathbf{b}}'$:

# %%
at_values(b_aligned, values)

# %% [markdown]
# Drawn at the plot values:

# %%
figures.aligned(a=a, b=b, a_aligned=a_aligned, b_aligned=b_aligned, values=values)

# %% [markdown]
# ## Step 3: swing $\vec{\mathbf{b}}'$ into the $\mathbf{e}_{12}$ plane
#
# The rotation, in the $\mathbf{e}_{23}$ plane, from $\vec{\mathbf{b}}'$'s shadow there
# to $\vec{\mathbf{e}}_2$. It leaves the $\vec{\mathbf{e}}_1$ axis, and so
# $\vec{\mathbf{a}}$, where they are.
#
# When $\vec{\mathbf{b}}$ is parallel to $\vec{\mathbf{a}}$, $\vec{\mathbf{b}}'$ lies
# on the $\vec{\mathbf{e}}_1$ axis and has no shadow in the $\mathbf{e}_{23}$ plane, so
# there is nothing to turn and `rotation_from_to` raises a `ValueError`. No turn is
# needed: the two vectors span no parallelogram, and their cross product is the zero
# vector.

# %%
R_yz: InvertibleFunction[g2.Vector] = rotation_from_to(
    g2.G.from_real(b_aligned.coefficient(e_2)) * g2.e_1
    + g2.G.from_real(b_aligned.coefficient(e_3)) * g2.e_2,
    g2.e_1,
)
R_yz

# %% [markdown]
# $\vec{\mathbf{b}}'$ lands in the $\mathbf{e}_{12}$ plane, as $\vec{\mathbf{b}}''$:

# %%
b_reduced: Vector = in_plane(R_yz, e_2, e_3, b_aligned).simplified()
b_reduced

# %% [markdown]
# At the plot values:

# %%
at_values(b_reduced, values)

# %% [markdown]
# ## With $\vec{\mathbf{a}}$ on $\vec{\mathbf{e}}_1$, the cross product is a multiple of $\vec{\mathbf{e}}_3$
#
# With $\vec{\mathbf{a}}$ at $|\vec{\mathbf{a}}| * \vec{\mathbf{e}}_1$ and
# $\vec{\mathbf{b}}''$ in the $\mathbf{e}_{12}$ plane,
# $\vec{\mathbf{a}} \times \vec{\mathbf{b}}''$ is
# $|\vec{\mathbf{a}}| * b''_2 * \vec{\mathbf{e}}_3$:

# %%
cross_reduced: Vector = (
    G.from_real(a_aligned.coefficient(e_1) * b_reduced.coefficient(e_2)) * e_3
).simplified()
cross_reduced

# %% [markdown]
# At the plot values:

# %%
at_values(cross_reduced, values)

# %% [markdown]
# Drawn at the plot values:

# %%
figures.reduced(
    a_aligned=a_aligned,
    b_reduced=b_reduced,
    cross_reduced=cross_reduced,
    values=values,
)

# %% [markdown]
# ## Rotate back
#
# Undo the three turns in reverse order, each by its inverse:

# %%
by_natural_basis: Vector = in_plane(
    inverse(R_xy),
    e_1,
    e_2,
    in_plane(inverse(R_xz), e_1, e_3, in_plane(inverse(R_yz), e_2, e_3, cross_reduced)),
).simplified()
by_natural_basis

# %% [markdown]
# At the plot values:

# %%
at_values(by_natural_basis, values)

# %% [markdown]
# Drawn at the plot values:

# %%
figures.back(a=a, b=b, by_natural_basis=by_natural_basis, values=values)

# %% [markdown]
# ## Check, for every $\vec{\mathbf{a}}$ not along $\vec{\mathbf{e}}_3$ and $\vec{\mathbf{b}}$ not parallel to it
#
# The construction gave:

# %%
by_natural_basis

# %% [markdown]
# gacalc's cross product, $(\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}) * I_3^{-1}$,
# gives:

# %%
cross(a, b).simplified()

# %% [markdown]
# They are equal:

# %%
show_equal(
    r"\text{by the natural basis}",
    by_natural_basis,
    cross(a, b),
    r"\vec{\mathbf{a}} \times \vec{\mathbf{b}}",
)
