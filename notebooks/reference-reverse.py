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
# of each kind of value. In the plane a pair of figures shows the reverse of a product
# of two vectors: the same picture, turned the other way. The pages that teach it are
# listed at the end.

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
from gacalc.nbdisplay import at_values, values_for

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
a: g2.Vector = g2.G.symbolic_vector(prefix="a")
b: g2.Vector = g2.G.symbolic_vector(prefix="b")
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
# That is the product in the other order, $\vec{\mathbf{b}} * \vec{\mathbf{a}}$. Proof:
# `reverse_mul_vec` in `proofs/GacalcProofs/G2.lean`.

# %%
b * a

# %% [markdown]
# The values used to draw the figures. Change them and rerun.

# %%
values_plane: list[tuple[sympy.Symbol, Real]] = [
    *values_for(a, [2, 1]),
    *values_for(b, [0.5, 1.5]),
]

# %% [markdown]
# Drawn at those values, $\vec{\mathbf{a}} * \vec{\mathbf{b}}$: the two vectors, the
# parallelogram they span, and the turn from the first factor, $\vec{\mathbf{a}}$, to
# the second, $\vec{\mathbf{b}}$.

# %% tags=["remove-input"]
P_A: Point = point(coordinates=list(at_values(a, values_plane)))
P_B: Point = point(coordinates=list(at_values(b, values_plane)))
fig_product: PendingFigure
with scene_around(points=[P_A, P_B, P_A + P_B]) as fig_product:
    patch(corners=[Point(x=0, y=0), P_A, P_A + P_B, P_B])
    angle_mark(first=P_A, second=P_B, text=r"$\theta$", turn=True)
    arrow(head=P_A, color=BLACK, text=r"$\vec{\mathbf{a}}$", align=LabelPos.b)
    arrow(
        head=P_B,
        color=BLACK,
        text=r"$\vec{\mathbf{b}}$",
        offset=Point(x=-6, y=4),
        align=LabelPos.l,
    )
    note(
        at=0.5 * (P_A + P_B),
        text=r"$\vec{\mathbf{a}} * \vec{\mathbf{b}}$",
    )
fig_product

# %% [markdown]
# Its reverse, $\vec{\mathbf{b}} * \vec{\mathbf{a}}$, is the same picture with the turn
# going the other way, from $\vec{\mathbf{b}}$ to $\vec{\mathbf{a}}$. The vectors, the
# angle and the area are unchanged, so the plain number is the same; only the sense of
# the turn changes, which is the sign of the bivector part.

# %% tags=["remove-input"]
fig_reverse: PendingFigure
with scene_around(points=[P_A, P_B, P_A + P_B]) as fig_reverse:
    patch(corners=[Point(x=0, y=0), P_A, P_A + P_B, P_B])
    angle_mark(first=P_B, second=P_A, text=r"$\theta$", turn=True)
    arrow(head=P_A, color=BLACK, text=r"$\vec{\mathbf{a}}$", align=LabelPos.b)
    arrow(
        head=P_B,
        color=BLACK,
        text=r"$\vec{\mathbf{b}}$",
        offset=Point(x=-6, y=4),
        align=LabelPos.l,
    )
    note(
        at=0.5 * (P_A + P_B),
        text=r"$\vec{\mathbf{b}} * \vec{\mathbf{a}}$",
    )
fig_reverse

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
p: g3.Vector = g3.G.symbolic_vector(prefix="p")
q: g3.Vector = g3.G.symbolic_vector(prefix="q")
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
# $\vec{\mathbf{q}} * \vec{\mathbf{p}}$. Proof: `reverse_mul` in
# `proofs/GacalcProofs/Sandwich.lean` with `reverse_vec` in
# `proofs/GacalcProofs/G3.lean`.

# %%
R_space: g3.Versor = p * q
R_space.reverse()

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
