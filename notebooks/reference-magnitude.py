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
# # Reference: Magnitude
#
# The magnitude of a multivector is its size: the length of a vector, the area of a
# bivector, the volume of a trivector. In every dimension:
#
# $$
# |A| = \sqrt{\langle \tilde{A} * A \rangle_0}
# $$
#
# In gacalc it is `A.magnitude()`, or `abs(A)`.
#
# This page is for looking things up. For each kind of value in the plane and in space
# it gives the gacalc call and the coordinates that call computes, with a figure for the
# plane. The pages that teach magnitude are listed at the end.

# %%
import sympy

from gacalc import g2, g3
from gacalc.base import Real
from gacalc.epixscene.bootstrap_live import BLACK, scene_around
from gacalc.epixscene.frame_scene import (
    LabelPos,
    PendingFigure,
    Point,
    angle_mark,
    arrow,
    note,
    patch,
    point,
)
from gacalc.nbdisplay import at_values, show_difference

# %% [markdown]
# ## The plane
#
# ### A vector
#
# $$
# |\vec{\mathbf{a}}| = \sqrt{a_1^2 + a_2^2}
# $$

# %%
a_1: sympy.Symbol
a_2: sympy.Symbol
b_1: sympy.Symbol
b_2: sympy.Symbol
a_1, a_2, b_1, b_2 = sympy.symbols("a_1 a_2 b_1 b_2", real=True)
a: g2.Vector = g2.Scalar(a_1) * g2.e_1 + g2.Scalar(a_2) * g2.e_2
b: g2.Vector = g2.Scalar(b_1) * g2.e_1 + g2.Scalar(b_2) * g2.e_2
a.magnitude()

# %% [markdown]
# Its square is the vector times itself, $\vec{\mathbf{a}} * \vec{\mathbf{a}}$, a plain
# number:

# %%
a * a

# %% [markdown]
# ### A bivector
#
# The magnitude of $B = \vec{\mathbf{a}} \wedge \vec{\mathbf{b}}$ is the area of the
# parallelogram:

# %%
B: g2.Bivector = a ^ b
B.magnitude()

# %% [markdown]
# ### A versor
#
# $$
# |R| = \sqrt{\langle R \rangle_0^2 + |\langle R \rangle_2|^2}
# $$
#
# For $R = \vec{\mathbf{a}} * \vec{\mathbf{b}}$:

# %%
R: g2.Versor = a * b
R.magnitude()

# %% [markdown]
# That is the product of the two lengths, $|\vec{\mathbf{a}}| * |\vec{\mathbf{b}}|$. The
# difference between the squares of the two:

# %%
show_difference(R.magnitude() ** 2, a.magnitude() ** 2 * b.magnitude() ** 2)

# %% [markdown]
# The values used to draw the figure. Change them and rerun.

# %%
values_plane: list[tuple[sympy.Symbol, Real]] = [
    (a_1, 2),
    (a_2, 0.5),
    (b_1, 0.5),
    (b_2, 1.5),
]

# %% [markdown]
# Drawn at those values: the length of each vector, and the area of the parallelogram,
# the magnitude of $\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}$. The numbers in the figure
# are computed from the values above.

# %% tags=["remove-input"]
P_A: Point = point(coordinates=list(at_values(a, values_plane)))
P_B: Point = point(coordinates=list(at_values(b, values_plane)))
length_a: str = sympy.latex(sympy.nsimplify(at_values(a.magnitude(), values_plane)))
length_b: str = sympy.latex(sympy.nsimplify(at_values(b.magnitude(), values_plane)))
area: str = sympy.latex(sympy.nsimplify(at_values(B.magnitude(), values_plane)))
fig_plane: PendingFigure
with scene_around(
    points=[P_A, P_B, P_A + P_B, Point(x=-1.2, y=0)], basis=False
) as fig_plane:
    patch(corners=[Point(x=0, y=0), P_A, P_A + P_B, P_B])
    angle_mark(first=P_A, second=P_B, turn=True)
    arrow(head=P_A, color=BLACK)
    arrow(head=P_B, color=BLACK)
    note(
        at=0.5 * P_A,
        text=rf"$|\vec{{\mathbf{{a}}}}| = {length_a}$",
        offset=Point(x=10, y=-10),
        align=LabelPos.br,
    )
    note(
        at=0.5 * P_B,
        text=rf"$|\vec{{\mathbf{{b}}}}| = {length_b}$",
        offset=Point(x=-8, y=0),
        align=LabelPos.l,
    )
    note(
        at=0.5 * (P_A + P_B),
        text=rf"$|\vec{{\mathbf{{a}}}} \wedge \vec{{\mathbf{{b}}}}| = {area}$",
    )
fig_plane

# %% [markdown]
# ## Space
#
# ### A vector
#
# $$
# |\vec{\mathbf{p}}| = \sqrt{p_1^2 + p_2^2 + p_3^2}
# $$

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
p.magnitude()

# %% [markdown]
# ### A bivector
#
# The magnitude of $B = \vec{\mathbf{p}} \wedge \vec{\mathbf{q}}$ is the area of the
# parallelogram. Each squared number is the area of its shadow on a coordinate plane:

# %%
B_space: g3.Bivector = p ^ q
B_space.magnitude()

# %% [markdown]
# ### A trivector
#
# The magnitude of $V = \vec{\mathbf{p}} \wedge \vec{\mathbf{q}} \wedge
# \vec{\mathbf{w}}$ is the volume of the box,
# $|\det(\vec{\mathbf{p}}, \vec{\mathbf{q}}, \vec{\mathbf{w}})|$:

# %%
V: g3.Trivector = (p ^ q ^ w).simplified()
V.magnitude()

# %% [markdown]
# ### A versor
#
# As in the plane, the magnitude of $R = \vec{\mathbf{p}} * \vec{\mathbf{q}}$ is
# $|\vec{\mathbf{p}}| * |\vec{\mathbf{q}}|$. The difference between the squares of the
# two:

# %%
R_space: g3.Versor = p * q
show_difference(R_space.magnitude() ** 2, p.magnitude() ** 2 * q.magnitude() ** 2)

# %% [markdown]
# The figures for area and volume in space are on {doc}`reference-angle-area-volume`.
#
# ## Taught in
#
# - The plane: {doc}`../vectors-as-number-lines` and {doc}`../bootstrap-product`.
# - Space: {doc}`../three-dimensions` and {doc}`../dual-3d`.
