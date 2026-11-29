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
# # Reference: The Reverse
#
# The reverse of a product of vectors is the same vectors multiplied in the opposite
# order. On a part of grade $r$ that is only a sign. In every dimension:
#
# $$
# (\vec{\mathbf{a}}_1 * \cdots * \vec{\mathbf{a}}_r)^{\sim}
#   = \vec{\mathbf{a}}_r * \cdots * \vec{\mathbf{a}}_1, \qquad
# \langle \tilde{A} \rangle_r = (-1)^{r * (r - 1) / 2} * \langle A \rangle_r
# $$
#
# So grades 0 and 1 keep their sign and grades 2 and 3 change it. In gacalc it is
# `A.reverse()`.
#
# This page is for looking things up. For the plane and for space it gives the reverse
# of each kind of value. The reverse changes signs and draws nothing, so this page has
# no figure. The pages that teach it are listed at the end.

# %%
import sympy

from gacalc import g2, g3
from gacalc.nbdisplay import show_difference

# %% [markdown]
# ## The plane
#
# $$
# \tilde{\vec{\mathbf{a}}} = \vec{\mathbf{a}}, \qquad \tilde{B} = -B, \qquad
# \tilde{R} = \langle R \rangle_0 - \langle R \rangle_2
# $$
#
# ### A vector
#
# A vector is its own reverse:

# %%
a_1: sympy.Symbol
a_2: sympy.Symbol
b_1: sympy.Symbol
b_2: sympy.Symbol
a_1, a_2, b_1, b_2 = sympy.symbols("a_1 a_2 b_1 b_2", real=True)
a: g2.Vector = g2.Scalar(a_1) * g2.e_1 + g2.Scalar(a_2) * g2.e_2
b: g2.Vector = g2.Scalar(b_1) * g2.e_1 + g2.Scalar(b_2) * g2.e_2
a.reverse()

# %% [markdown]
# ### A bivector
#
# The bivector $B = \vec{\mathbf{a}} \wedge \vec{\mathbf{b}}$:

# %%
B: g2.Bivector = a ^ b
B

# %% [markdown]
# Its reverse is its negative:

# %%
B.reverse()

# %% [markdown]
# ### A versor
#
# The versor $R = \vec{\mathbf{a}} * \vec{\mathbf{b}}$:

# %%
R: g2.Versor = a * b
R

# %% [markdown]
# Its reverse keeps the plain number and changes the sign of the bivector part:

# %%
R.reverse()

# %% [markdown]
# That is the product in the other order, $\vec{\mathbf{b}} * \vec{\mathbf{a}}$. The
# difference between the two:

# %%
show_difference(R.reverse(), b * a)

# %% [markdown]
# ### Any multivector
#
# $$
# \tilde{A} = \langle A \rangle_0 + \langle A \rangle_1 - \langle A \rangle_2
# $$

# %%
A: g2.G = g2.G.symbolic_multivector()
A.reverse()

# %% [markdown]
# ## Space
#
# $$
# \tilde{\vec{\mathbf{p}}} = \vec{\mathbf{p}}, \qquad \tilde{B} = -B, \qquad
# \tilde{V} = -V, \qquad \tilde{R} = \langle R \rangle_0 - \langle R \rangle_2
# $$
#
# ### A bivector
#
# The bivector $B = \vec{\mathbf{p}} \wedge \vec{\mathbf{q}}$:

# %%
p_1: sympy.Symbol
p_2: sympy.Symbol
p_3: sympy.Symbol
q_1: sympy.Symbol
q_2: sympy.Symbol
q_3: sympy.Symbol
p_1, p_2, p_3, q_1, q_2, q_3 = sympy.symbols("p_1 p_2 p_3 q_1 q_2 q_3", real=True)
p: g3.Vector = (
    g3.Scalar(p_1) * g3.e_1 + g3.Scalar(p_2) * g3.e_2 + g3.Scalar(p_3) * g3.e_3
)
q: g3.Vector = (
    g3.Scalar(q_1) * g3.e_1 + g3.Scalar(q_2) * g3.e_2 + g3.Scalar(q_3) * g3.e_3
)
B_space: g3.Bivector = p ^ q
B_space

# %% [markdown]
# Its reverse is its negative:

# %%
B_space.reverse()

# %% [markdown]
# ### A trivector
#
# The unit of volume, $\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2 * \vec{\mathbf{e}}_3$,
# reversed is $\vec{\mathbf{e}}_3 * \vec{\mathbf{e}}_2 * \vec{\mathbf{e}}_1$, its
# negative:

# %%
g3.e_123.reverse()

# %% [markdown]
# ### A versor
#
# The reverse of $R = \vec{\mathbf{p}} * \vec{\mathbf{q}}$ is
# $\vec{\mathbf{q}} * \vec{\mathbf{p}}$. The difference between the two:

# %%
R_space: g3.Versor = p * q
show_difference(R_space.reverse(), q * p)

# %% [markdown]
# ### Any multivector
#
# $$
# \tilde{A} = \langle A \rangle_0 + \langle A \rangle_1 - \langle A \rangle_2
#   - \langle A \rangle_3
# $$

# %%
A_space: g3.G = g3.G.symbolic_multivector()
A_space.reverse()

# %% [markdown]
# ## Taught in
#
# {doc}`../bootstrap-rotation-from-product` and {doc}`../blade-square-sign`.
