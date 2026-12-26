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
# # Reference: Even and Odd Parts
#
# The even part of a multivector is its parts of even grade, and the odd part is its
# parts of odd grade:
#
# $$
# A^{+} = \langle A \rangle_0 + \langle A \rangle_2 + \cdots, \qquad
# A^{-} = \langle A \rangle_1 + \langle A \rangle_3 + \cdots
# $$
#
# A product of an even number of vectors is even, and a product of an odd number of
# vectors is odd. In gacalc these are `A.even_part()` and `A.odd_part()`. The book does
# not teach them by name; their entries in the library reference are
# {py:meth}`~gacalc.base.MultiVectorBase.even_part` and
# {py:meth}`~gacalc.base.MultiVectorBase.odd_part`.
#
# These sort the terms of a multivector and draw nothing, so this page has no figure.

# %%

from gacalc import g2, g3

# %% [markdown]
# ## The plane
#
# $$
# A^{+} = \langle A \rangle_0 + \langle A \rangle_2, \qquad A^{-} = \langle A \rangle_1
# $$
#
# A multivector of the plane, every number a symbol. gacalc prints the unit of area
# $\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2$ as $\mathbf{e}_{12}$:

# %%
A: g2.G = g2.G.symbolic_multivector()
A

# %% [markdown]
# Its even part, a plain number and a bivector:

# %%
A.even_part()

# %% [markdown]
# and its odd part, a vector:

# %%
A.odd_part()

# %% [markdown]
# The product of two vectors is even: its odd part is zero.

# %%
a: g2.Vector = g2.G.symbolic_vector(prefix="a")
b: g2.Vector = g2.G.symbolic_vector(prefix="b")
(a * b).odd_part()

# %% [markdown]
# ## Space
#
# $$
# A^{+} = \langle A \rangle_0 + \langle A \rangle_2, \qquad
# A^{-} = \langle A \rangle_1 + \langle A \rangle_3
# $$
#
# A multivector of space, every number a symbol:

# %%
A_space: g3.G = g3.G.symbolic_multivector()
A_space

# %% [markdown]
# Its even part, a plain number and a bivector:

# %%
A_space.even_part()

# %% [markdown]
# and its odd part, a vector and a trivector:

# %%
A_space.odd_part()

# %% [markdown]
# The product of three vectors is odd: its even part is zero.

# %%
p: g3.Vector = g3.G.symbolic_vector(prefix="p")
q: g3.Vector = g3.G.symbolic_vector(prefix="q")
w: g3.Vector = g3.G.symbolic_vector(prefix="w")
(p * q * w).even_part()
