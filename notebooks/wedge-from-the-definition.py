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
# # The wedge, from coordinates to the definition — calculations
#
# Companion to *The Wedge, from Coordinates to the Definition*. We multiply two vectors
# of the plane out, keep the plane part, and then climb one step at a time to the
# definition that holds for every element in every dimension:
#
# $$ A \wedge B = \sum_{r, s} \langle \langle A \rangle_r * \langle B \rangle_s
# \rangle_{r + s} $$

# %%
from gacalc.base import MultiVectorBase
from gacalc.g2 import G, Vector
from gacalc.nbdisplay import show_equal, show_mult

# %% [markdown]
# ## Multiply the two vectors out
#
# Two vectors, every coordinate a symbol:

# %%
a: Vector = G.symbolic_vector(prefix="a")
a

# %% [markdown]
# and

# %%
b: Vector = G.symbolic_vector(prefix="b")
b

# %% [markdown]
# Their product has a plain number and a plane part:

# %%
# twin: GacalcProofs.Gn.Dim2.mul_coords
show_mult(a, b)

# %% [markdown]
# ## Keep grade 2
#
# The plane part is the wedge in coordinates. `r_vector_part(2)` keeps it and drops the
# plain number:

# %%
(a * b).r_vector_part(2)

# %% [markdown]
# ## A vector is its own grade-1 part
#
# So we may write $\langle \vec{\mathbf{a}} \rangle_1$ where we had $\vec{\mathbf{a}}$.
# It looks like a step backward, and it is the step that turns the calculation into
# something that makes sense for elements that are not vectors.

# %%
show_equal(r"\langle \vec{\mathbf{a}} \rangle_1", a.r_vector_part(1), a)

# %% [markdown]
# ## The other eight terms are 0
#
# The definition adds up nine terms, one for each pair of grades. Predict which of them
# are not $0$. The one with $r = 1$ and $s = 1$ keeps grade $1 + 1 = 2$:

# %%
(a.r_vector_part(1) * b.r_vector_part(1)).r_vector_part(2)

# %% [markdown]
# Each of the others has a factor of $\langle \vec{\mathbf{a}} \rangle_0$, $\langle
# \vec{\mathbf{a}} \rangle_2$, $\langle \vec{\mathbf{b}} \rangle_0$ or $\langle
# \vec{\mathbf{b}} \rangle_2$. A vector has no plain number,

# %%
a.r_vector_part(0)

# %% [markdown]
# and no plane part:

# %%
a.r_vector_part(2)

# %% [markdown]
# ## The whole climb
#
# All nine terms, added up:

# %%
nine_terms: list[MultiVectorBase] = [
    (a.r_vector_part(r) * b.r_vector_part(s)).r_vector_part(r + s)
    for r in range(3)
    for s in range(3)
]

# %% [markdown]
# From the plane part of the product to the definition, and then to gacalc's own wedge:

# %%
# twin: GacalcProofs.Gn.Dim2.outer_vec_coords
show_equal(
    r"\langle \vec{\mathbf{a}} * \vec{\mathbf{b}} \rangle_2",
    (a * b).r_vector_part(2),
    r"\langle \langle \vec{\mathbf{a}} \rangle_1"
    r" * \langle \vec{\mathbf{b}} \rangle_1 \rangle_{1 + 1}",
    (a.r_vector_part(1) * b.r_vector_part(1)).r_vector_part(2),
    r"\sum_{r, s} \langle \langle \vec{\mathbf{a}} \rangle_r"
    r" * \langle \vec{\mathbf{b}} \rangle_s \rangle_{r + s}",
    sum(nine_terms, start=G.zero()),
    a ^ b,
    r"\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}",
)
