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
# # The angle between two vectors, in any number of dimensions — calculations
#
# Companion to *The Angle Between Two Vectors, in Any Number of Dimensions*. In the
# plane and in space we can draw two vectors and see the angle between them. With four
# coordinates there is no picture, but there is still a right triangle: drop the
# perpendicular from the tip of $\vec{\mathbf{b}}$ to the line of $\vec{\mathbf{a}}$.
# The page defines the angle $\theta$ by that triangle. The leg along
# $\vec{\mathbf{a}}$ has length $|\vec{\mathbf{b}}| * \cos(\theta)$, and the leg across
# has length $|\vec{\mathbf{b}}| * \sin(\theta)$. This notebook builds the triangle with
# four coordinates, every one a symbol, and checks the two formulas the page proves,
#
# $$\vec{\mathbf{a}} \cdot \vec{\mathbf{b}} = |\vec{\mathbf{a}}| * |\vec{\mathbf{b}}| * \cos(\theta), \qquad |\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}| = |\vec{\mathbf{a}}| * |\vec{\mathbf{b}}| * \sin(\theta),$$
#
# then checks them again with five. There is nothing to draw, so no numbers appear at
# all. Each check shows both sides, then their difference.

# %%
# twin: GacalcProofs.Gn.existsUnique_angle
# twin: GacalcProofs.Gn.dot_eq_magnitude_mul_cos
# twin: GacalcProofs.Gn.magnitude_wedge_eq_magnitude_mul_sin
import sympy

from gacalc.base import MultiVectorBase, Real
from gacalc.gn import Gn, e_1, e_2, e_3, e_4, e_5
from gacalc.nbdisplay import show_difference
from gacalc.transforms import coordinate_along

# %% [markdown]
# ## Two vectors with four coordinates each
#
# gacalc's `Gn` works with any number of basis vectors. $\vec{\mathbf{a}}$:

# %%
a_1: sympy.Symbol
a_2: sympy.Symbol
a_3: sympy.Symbol
a_4: sympy.Symbol
a_1, a_2, a_3, a_4 = sympy.symbols("a_1 a_2 a_3 a_4", real=True)
a: Gn = (
    Gn.from_real(a_1) * e_1
    + Gn.from_real(a_2) * e_2
    + Gn.from_real(a_3) * e_3
    + Gn.from_real(a_4) * e_4
)
a

# %% [markdown]
# and $\vec{\mathbf{b}}$:

# %%
b_1: sympy.Symbol
b_2: sympy.Symbol
b_3: sympy.Symbol
b_4: sympy.Symbol
b_1, b_2, b_3, b_4 = sympy.symbols("b_1 b_2 b_3 b_4", real=True)
b: Gn = (
    Gn.from_real(b_1) * e_1
    + Gn.from_real(b_2) * e_2
    + Gn.from_real(b_3) * e_3
    + Gn.from_real(b_4) * e_4
)
b

# %% [markdown]
# ## Is it a right triangle?
#
# The leg along $\vec{\mathbf{a}}$ is the projection
# $\operatorname{proj}_{\vec{\mathbf{a}}}(\vec{\mathbf{b}})$:

# %%
along: MultiVectorBase = b.projected_onto(a)
along

# %% [markdown]
# The leg across, $\vec{\mathbf{r}}$, is the rejection
# $\operatorname{rej}_{\vec{\mathbf{a}}}(\vec{\mathbf{b}})$, what the projection leaves
# of $\vec{\mathbf{b}}$:

# %%
r: MultiVectorBase = b.rejected_away_from(a)
r

# %% [markdown]
# The two legs add up to $\vec{\mathbf{b}}$, since the rejection is defined as the
# rest. What needs checking is the right angle. With no picture to look at, a right
# angle means Pythagoras holds for $\vec{\mathbf{a}}$ and $\vec{\mathbf{r}}$. A
# vector times itself is its squared length, so the squared length of their sum,
# $|\vec{\mathbf{a}} + \vec{\mathbf{r}}|^2$, is a product:

# %%
hypotenuse_squared: MultiVectorBase = (a + r) * (a + r)
hypotenuse_squared

# %% [markdown]
# and the sum of their squared lengths,
# $|\vec{\mathbf{a}}|^2 + |\vec{\mathbf{r}}|^2$:

# %%
legs_squared: MultiVectorBase = a * a + r * r
legs_squared

# %% [markdown]
# They are equal, for every value of the eight symbols:

# %%
show_difference(hypotenuse_squared, legs_squared)

# %% [markdown]
# ## The cosine: how far $\vec{\mathbf{b}}$ reaches along $\vec{\mathbf{a}}$
#
# The leg along is a number times $\vec{\mathbf{a}}$. Call the number $k$:

# %%
k: Real = coordinate_along(along, along=a)
k

# %% [markdown]
# The triangle writes that leg as
# $(|\vec{\mathbf{b}}| * \cos(\theta) / |\vec{\mathbf{a}}|) * \vec{\mathbf{a}}$, so
# $k = |\vec{\mathbf{b}}| * \cos(\theta) / |\vec{\mathbf{a}}|$, and
# $|\vec{\mathbf{a}}| * |\vec{\mathbf{b}}| * \cos(\theta) = k * |\vec{\mathbf{a}}|^2$.
# Writing it that way keeps square roots out. The dot product
# $\vec{\mathbf{a}} \cdot \vec{\mathbf{b}}$:

# %%
dot: Real = a.dot(b).scalar_part()
dot

# %% [markdown]
# and $k * |\vec{\mathbf{a}}|^2$:

# %%
length_times_reach: Real = sympy.simplify(sympy.sympify(k * a.magnitude_squared()))
length_times_reach

# %% [markdown]
# They are the same number, which is
# $\vec{\mathbf{a}} \cdot \vec{\mathbf{b}} = |\vec{\mathbf{a}}| * |\vec{\mathbf{b}}| * \cos(\theta)$:

# %%
show_difference(dot, length_times_reach)

# %% [markdown]
# ## The sine: how far $\vec{\mathbf{b}}$ reaches across $\vec{\mathbf{a}}$
#
# The triangle gives $|\vec{\mathbf{r}}| = |\vec{\mathbf{b}}| * \sin(\theta)$, so
# $|\vec{\mathbf{a}}| * |\vec{\mathbf{b}}| * \sin(\theta) = |\vec{\mathbf{a}}| * |\vec{\mathbf{r}}|$:
# base times height. Both sides are lengths, so compare their squares. The squared size
# of the wedge, $|\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}|^2$:

# %%
wedge_squared: Real = a.wedge(b).magnitude_squared()
wedge_squared

# %% [markdown]
# and $|\vec{\mathbf{a}}|^2 * |\vec{\mathbf{r}}|^2$, each squared length again a
# vector times itself:

# %%
base_times_height_squared: MultiVectorBase = (a * a) * (r * r)
base_times_height_squared

# %% [markdown]
# They are the same number, which is
# $|\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}| = |\vec{\mathbf{a}}| * |\vec{\mathbf{b}}| * \sin(\theta)$:

# %%
show_difference(Gn.from_real(wedge_squared), base_times_height_squared)

# %% [markdown]
# ## One more coordinate
#
# Nothing above used the number four. Give each vector a fifth coordinate:

# %%
a_5: sympy.Symbol
b_5: sympy.Symbol
a_5, b_5 = sympy.symbols("a_5 b_5", real=True)
a_in_5: Gn = a + Gn.from_real(a_5) * e_5
a_in_5

# %% [markdown]
# and $\vec{\mathbf{b}}$:

# %%
b_in_5: Gn = b + Gn.from_real(b_5) * e_5
b_in_5

# %% [markdown]
# The dot product is again $k * |\vec{\mathbf{a}}|^2$, for the new leg along:

# %%
k_in_5: Real = coordinate_along(b_in_5.projected_onto(a_in_5), along=a_in_5)
show_difference(
    a_in_5.dot(b_in_5).scalar_part(),
    sympy.simplify(sympy.sympify(k_in_5 * a_in_5.magnitude_squared())),
)

# %% [markdown]
# and the squared size of the wedge is again
# $|\vec{\mathbf{a}}|^2 * |\vec{\mathbf{r}}|^2$, for the new leg across:

# %%
r_in_5: MultiVectorBase = b_in_5.rejected_away_from(a_in_5)
show_difference(
    a_in_5.wedge(b_in_5).magnitude_squared(),
    sympy.simplify(
        sympy.sympify(a_in_5.magnitude_squared() * r_in_5.magnitude_squared())
    ),
)

# %% [markdown]
# Four and five are two cases. The Lean theorems `dot_eq_magnitude_mul_cos` and
# `magnitude_wedge_eq_magnitude_mul_sin`, in `proofs/GacalcProofs/GnAngle.lean`, prove
# both formulas for every number of coordinates at once, and `existsUnique_angle`
# proves that two nonzero vectors always have exactly one such angle.
