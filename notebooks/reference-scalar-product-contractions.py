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
# # Reference: The Scalar Product and the Contractions
#
# These three products are in gacalc but the book does not teach them: it builds
# everything from the geometric product, the dot product and the wedge. They are here so
# that a reader who meets them elsewhere can look them up.
#
# The scalar product is the plain-number part of the geometric product:
#
# $$
# \langle A * B \rangle_0
# $$
#
# The contractions take a part of lower grade out of a part of higher grade. For a part
# of grade $k$ and a part of grade $m$:
#
# $$
# A \rfloor B = \langle \langle A \rangle_k * \langle B \rangle_m \rangle_{m - k},
# \qquad
# A \lfloor B = \langle \langle A \rangle_k * \langle B \rangle_m \rangle_{k - m}
# $$
#
# In gacalc these are `A.scalar_product(B)`, `A.left_contraction(B)` (also `A < B`) and
# `A.right_contraction(B)` (also `A > B`). Their entries in the library reference are
# {py:meth}`~gacalc.base.MultiVectorBase.scalar_product`,
# {py:meth}`~gacalc.base.MultiVectorBase.left_contraction` and
# {py:meth}`~gacalc.base.MultiVectorBase.right_contraction`.
#
# These products sort the terms of a product and draw nothing new, so this page has no
# figure.

# %%
import sympy

from gacalc import g2, g3

# %% [markdown]
# ## The plane
#
# Two vectors and their wedge, the bivector $B = \vec{\mathbf{a}} \wedge
# \vec{\mathbf{b}}$:

# %%
a: g2.Vector = g2.G.symbolic_vector(prefix="a")
b: g2.Vector = g2.G.symbolic_vector(prefix="b")
B: g2.Bivector = a ^ b
B

# %% [markdown]
# ### The scalar product
#
# For two vectors it is the number in their dot product:

# %%
a.scalar_product(b)

# %% [markdown]
# For a bivector with itself it is the negative of the area squared, because the unit of
# area squares to $-1$:

# %%
sympy.factor(B.scalar_product(B))

# %% [markdown]
# ### The left contraction
#
# A vector into a vector gives a plain number, the dot product:

# %%
a < b

# %% [markdown]
# A vector into a bivector gives a vector, the same as their dot product
# $\vec{\mathbf{a}} \cdot B$. Proof: `G2.leftContraction_vec_bivector` in
# `proofs/GacalcProofs/Contractions.lean`.

# %%
(a < B).simplified()

# %% [markdown]
# A bivector into a vector gives zero: there is no part of grade $1 - 2$.

# %%
B < a

# %% [markdown]
# ### The right contraction
#
# The right contraction takes the right-hand factor out of the left-hand one. A vector
# out of a bivector:

# %%
(B > a).simplified()

# %% [markdown]
# That is the negative of the vector contracted into the bivector from the left.

# %% [markdown]
# ## Space
#
# Three vectors, the bivector $B = \vec{\mathbf{p}} \wedge \vec{\mathbf{q}}$ and the
# trivector $V = \vec{\mathbf{p}} \wedge \vec{\mathbf{q}} \wedge \vec{\mathbf{w}}$:

# %%
p: g3.Vector = g3.G.symbolic_vector(prefix="p")
q: g3.Vector = g3.G.symbolic_vector(prefix="q")
w: g3.Vector = g3.G.symbolic_vector(prefix="w")
B_space: g3.Bivector = p ^ q
V: g3.Trivector = (p ^ q ^ w).simplified()
V

# %% [markdown]
# ### The scalar product
#
# For two vectors:

# %%
p.scalar_product(q)

# %% [markdown]
# ### The left contraction
#
# A vector into a bivector gives a vector, the same as their dot product. Proof:
# `G3.leftContraction_vec_bivector` in `proofs/GacalcProofs/Contractions.lean`.

# %%
(w < B_space).simplified()

# %% [markdown]
# A vector into a trivector gives a bivector:

# %%
(w < V).simplified()

# %% [markdown]
# A bivector into a vector gives zero:

# %%
B_space < w
