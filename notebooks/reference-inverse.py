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
# # Reference: The Inverse
#
# The inverse of $A$ is what $A$ must be multiplied by to give $1$. A vector, a blade
# and a versor each have one, in every dimension:
#
# $$
# A^{-1} = \frac{\tilde{A}}{|A|^2}
# $$
#
# There is no formula here for every multivector: a sum of parts of different grades
# that is not a versor is not covered, and gacalc raises an error for one. In gacalc the
# inverse is `A.inverse()`, and `A / B` is `A * B.inverse()`.
#
# This page is for looking things up. For each kind of value in the plane and in space
# it gives the formula, the gacalc call and the coordinates that call computes, with a
# figure for the plane. The pages that teach the inverse are listed at the end.

# %%
import sympy

from gacalc import g2, g3
from gacalc.base import Real
from gacalc.epixscene.bootstrap_live import BLACK, scene_around
from gacalc.epixscene.frame_scene import (
    BLUE,
    LabelPos,
    PendingFigure,
    Point,
    arrow,
    point,
)
from gacalc.nbdisplay import at_values

# %% [markdown]
# ## The plane
#
# $$
# \vec{\mathbf{a}}^{-1} = \frac{\vec{\mathbf{a}}}{|\vec{\mathbf{a}}|^2}, \qquad
# B^{-1} = -\frac{B}{|B|^2}, \qquad
# R^{-1} = \frac{\langle R \rangle_0 - \langle R \rangle_2}
#               {\langle R \rangle_0^2 + |\langle R \rangle_2|^2}
# $$
#
# ### A vector
#
# The vector $\vec{\mathbf{a}}$:

# %%
a_1: sympy.Symbol
a_2: sympy.Symbol
b_1: sympy.Symbol
b_2: sympy.Symbol
a_1, a_2, b_1, b_2 = sympy.symbols("a_1 a_2 b_1 b_2", real=True)
a: g2.Vector = g2.Scalar(a_1) * g2.e_1 + g2.Scalar(a_2) * g2.e_2
b: g2.Vector = g2.Scalar(b_1) * g2.e_1 + g2.Scalar(b_2) * g2.e_2
a

# %% [markdown]
# Its inverse, in coordinates: the same direction, with the length turned upside down.

# %%
a.inverse()

# %% [markdown]
# The two multiply to $1$:

# %%
(a * a.inverse()).simplified()

# %% [markdown]
# ### A bivector
#
# The bivector $B = \vec{\mathbf{a}} \wedge \vec{\mathbf{b}}$:

# %%
B: g2.Bivector = a ^ b
B

# %% [markdown]
# Its inverse. The minus sign is there because the unit of area squares to $-1$:

# %%
B.inverse()

# %% [markdown]
# ### A versor
#
# The versor $R = \vec{\mathbf{a}} * \vec{\mathbf{b}}$:

# %%
R: g2.Versor = a * b
R

# %% [markdown]
# Its inverse, in coordinates:

# %%
R.inverse().simplified()

# %% [markdown]
# The two multiply to $1$:

# %%
(R * R.inverse()).simplified()

# %% [markdown]
# The values used to draw the figure. Change them and rerun.

# %%
values_plane: list[tuple[sympy.Symbol, Real]] = [(a_1, 1.5), (a_2, 0.75)]

# %% [markdown]
# Drawn at those values: $\vec{\mathbf{a}}$ and its inverse, in blue, along the same
# line. A vector longer than $1$ has an inverse shorter than $1$.

# %% tags=["remove-input"]
P_A: Point = point(coordinates=list(at_values(a, values_plane)))
P_INVERSE: Point = point(coordinates=list(at_values(a.inverse(), values_plane)))
fig_plane: PendingFigure
with scene_around(points=[P_A, P_INVERSE]) as fig_plane:
    arrow(head=P_A, color=BLACK, text=r"$\vec{\mathbf{a}}$")
    arrow(
        head=P_INVERSE,
        color=BLUE,
        width=2.4,
        text=r"$\vec{\mathbf{a}}^{-1}$",
        offset=Point(x=-4, y=8),
        align=LabelPos.tl,
    )
fig_plane

# %% [markdown]
# ## Space
#
# $$
# \vec{\mathbf{p}}^{-1} = \frac{\vec{\mathbf{p}}}{|\vec{\mathbf{p}}|^2}, \qquad
# B^{-1} = -\frac{B}{|B|^2}, \qquad V^{-1} = -\frac{V}{|V|^2}, \qquad
# R^{-1} = \frac{\tilde{R}}{|R|^2}
# $$
#
# ### A vector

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
p.inverse()

# %% [markdown]
# ### A bivector
#
# The inverse of $B = \vec{\mathbf{p}} \wedge \vec{\mathbf{q}}$, in coordinates. Each
# number of $B$ changes sign and is divided by $|B|^2$:

# %%
B_space: g3.Bivector = p ^ q
B_space.inverse()

# %% [markdown]
# The two multiply to $1$:

# %%
(B_space.inverse() * B_space).simplified()

# %% [markdown]
# ### A trivector
#
# The unit of volume squares to $-1$, so its inverse is its negative:

# %%
g3.e_123.inverse()

# %% [markdown]
# ### A versor
#
# The versor $R = \vec{\mathbf{p}} * \vec{\mathbf{q}}$ and its inverse multiply to $1$:

# %%
R_space: g3.Versor = p * q
(R_space * R_space.inverse()).simplified()

# %% [markdown]
# ## Taught in
#
# - The plane: {doc}`../bootstrap-projection-from-product` and {doc}`../dual`.
# - Space: {doc}`../dual-3d` and {doc}`../frames-qr`.
