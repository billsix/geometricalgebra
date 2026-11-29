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
from gacalc.nbdisplay import show_difference

# %% [markdown]
# ## The plane
#
# Two vectors and their wedge, the bivector $B = \vec{\mathbf{a}} \wedge
# \vec{\mathbf{b}}$:

# %%
a_1: sympy.Symbol
a_2: sympy.Symbol
b_1: sympy.Symbol
b_2: sympy.Symbol
a_1, a_2, b_1, b_2 = sympy.symbols("a_1 a_2 b_1 b_2", real=True)
a: g2.Vector = g2.Scalar(a_1) * g2.e_1 + g2.Scalar(a_2) * g2.e_2
b: g2.Vector = g2.Scalar(b_1) * g2.e_1 + g2.Scalar(b_2) * g2.e_2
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
# $\vec{\mathbf{a}} \cdot B$. The difference between the two:

# %%
show_difference((a < B).simplified(), a.dot(B).simplified())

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
# That is the negative of the vector contracted into the bivector from the left. Their
# sum:

# %%
((B > a) + (a < B)).simplified()

# %% [markdown]
# ## Space
#
# Three vectors, the bivector $B = \vec{\mathbf{p}} \wedge \vec{\mathbf{q}}$ and the
# trivector $V = \vec{\mathbf{p}} \wedge \vec{\mathbf{q}} \wedge \vec{\mathbf{w}}$:

# %%
p_1: sympy.Symbol
p_2: sympy.Symbol
p_3: sympy.Symbol
q_1: sympy.Symbol
q_2: sympy.Symbol
q_3: sympy.Symbol
w_1: sympy.Symbol
w_2: sympy.Symbol
w_3: sympy.Symbol
p_1, p_2, p_3, q_1, q_2, q_3 = sympy.symbols("p_1 p_2 p_3 q_1 q_2 q_3", real=True)
w_1, w_2, w_3 = sympy.symbols("w_1 w_2 w_3", real=True)
p: g3.Vector = (
    g3.Scalar(p_1) * g3.e_1 + g3.Scalar(p_2) * g3.e_2 + g3.Scalar(p_3) * g3.e_3
)
q: g3.Vector = (
    g3.Scalar(q_1) * g3.e_1 + g3.Scalar(q_2) * g3.e_2 + g3.Scalar(q_3) * g3.e_3
)
w: g3.Vector = (
    g3.Scalar(w_1) * g3.e_1 + g3.Scalar(w_2) * g3.e_2 + g3.Scalar(w_3) * g3.e_3
)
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
# A vector into a bivector gives a vector, the same as their dot product. The
# difference between the two:

# %%
show_difference((w < B_space).simplified(), w.dot(B_space).simplified())

# %% [markdown]
# A vector into a trivector gives a bivector:

# %%
(w < V).simplified()

# %% [markdown]
# A bivector into a vector gives zero:

# %%
B_space < w
