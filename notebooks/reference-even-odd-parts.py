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
import sympy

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
a_1: sympy.Symbol
a_2: sympy.Symbol
b_1: sympy.Symbol
b_2: sympy.Symbol
a_1, a_2, b_1, b_2 = sympy.symbols("a_1 a_2 b_1 b_2", real=True)
a: g2.Vector = g2.Scalar(a_1) * g2.e_1 + g2.Scalar(a_2) * g2.e_2
b: g2.Vector = g2.Scalar(b_1) * g2.e_1 + g2.Scalar(b_2) * g2.e_2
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
(p * q * w).even_part()
