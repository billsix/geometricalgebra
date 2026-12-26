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
# # Reference: Grade Projection
#
# Every multivector is a sum of parts, one of each grade: a plain number (grade 0), a
# vector (grade 1), a bivector (grade 2), and so on up to the dimension. Grade
# projection picks one part out. In every dimension:
#
# $$
# \langle A \rangle_r = \text{the terms of } A \text{ of grade } r, \qquad
# A = \langle A \rangle_0 + \langle A \rangle_1 + \cdots + \langle A \rangle_n
# $$
#
# In gacalc it is `A.r_vector_part(r)`; the plain number alone is `A.scalar_part()`.
#
# This page is for looking things up. For the plane and for space it gives the parts of
# each kind of value and of a product of vectors. Grade projection sorts terms and
# draws nothing, so this page has no figure. The pages that teach it are listed at the
# end.

# %%

from gacalc import g2, g3
from gacalc.base import MultiVectorBase

# %% [markdown]
# ## The plane
#
# ### Any multivector
#
# A multivector of the plane has four numbers: one of grade 0, two of grade 1 and one of
# grade 2. gacalc prints the unit of area
# $\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2$ as $\mathbf{e}_{12}$:

# %%
A: g2.G = g2.G.symbolic_multivector()
A

# %% [markdown]
# Its grade-0 part:

# %%
A.r_vector_part(0)

# %% [markdown]
# its grade-1 part:

# %%
A.r_vector_part(1)

# %% [markdown]
# and its grade-2 part:

# %%
A.r_vector_part(2)

# %% [markdown]
# ### A product of two vectors
#
# $$
# \langle \vec{\mathbf{a}} * \vec{\mathbf{b}} \rangle_0
#   = \vec{\mathbf{a}} \cdot \vec{\mathbf{b}}, \qquad
# \langle \vec{\mathbf{a}} * \vec{\mathbf{b}} \rangle_1 = 0, \qquad
# \langle \vec{\mathbf{a}} * \vec{\mathbf{b}} \rangle_2
#   = \vec{\mathbf{a}} \wedge \vec{\mathbf{b}}
# $$
#
# The product of two vectors:

# %%
a: g2.Vector = g2.G.symbolic_vector(prefix="a")
b: g2.Vector = g2.G.symbolic_vector(prefix="b")
R: g2.Versor = a * b
R

# %% [markdown]
# Its grade-0 part, the dot product:

# %%
R.r_vector_part(0)

# %% [markdown]
# It has no grade-1 part:

# %%
R.r_vector_part(1)

# %% [markdown]
# Its grade-2 part, the wedge:

# %%
R.r_vector_part(2)

# %% [markdown]
# ## Space
#
# ### Any multivector
#
# A multivector of space has eight numbers: one of grade 0, three of grade 1, three of
# grade 2 and one of grade 3.

# %%
A_space: g3.G = g3.G.symbolic_multivector()
A_space

# %% [markdown]
# Its grade-2 part, a bivector with a part in each coordinate plane:

# %%
A_space.r_vector_part(2)

# %% [markdown]
# and its grade-3 part, a multiple of the unit of volume:

# %%
A_space.r_vector_part(3)

# %% [markdown]
# ### A product of two vectors
#
# As in the plane, the product of two vectors has a grade-0 part and a grade-2 part:

# %%
p: g3.Vector = g3.G.symbolic_vector(prefix="p")
q: g3.Vector = g3.G.symbolic_vector(prefix="q")
R_space: g3.Versor = p * q
R_space.r_vector_part(0)

# %% [markdown]
# and

# %%
R_space.r_vector_part(2)

# %% [markdown]
# ### A product of three vectors
#
# The product of three vectors has a grade-1 part and a grade-3 part. With a third
# vector $\vec{\mathbf{w}}$, the grade-3 part is the wedge of the three, the signed
# volume of the box they span:

# %%
w: g3.Vector = g3.G.symbolic_vector(prefix="w")
grade_3_part: MultiVectorBase = (p * q * w).r_vector_part(3)
grade_3_part.simplified()

# %% [markdown]
# ## Taught in
#
# {doc}`../defining-g2`, {doc}`../blade-square-sign` and
# {doc}`../levels-of-abstraction`.
