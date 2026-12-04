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
# # Reflection in space: across a vector, and in a plane — calculations
#
# Companion to *Reflection in Space*. In the plane, the reflection of
# $\vec{\mathbf{x}}$ across the line through $\vec{\mathbf{a}}$ kept the part of
# $\vec{\mathbf{x}}$ along $\vec{\mathbf{a}}$ and flipped the part across:
# the projection minus the rejection. The same definition works in space, and it works
# for a plane as well as a line. This notebook reflects
#
# 1. across the line through a vector $\vec{\mathbf{a}}$;
# 2. in the plane $B = \vec{\mathbf{p}} \wedge \vec{\mathbf{q}}$, like a mirror;
# 3. in the same plane again, but working from the plane's normal, its dual
#    $\vec{\mathbf{n}} = B * I^{-1}$ (chapter *The Dual in Space*).
#
# The last two are computed differently and come out equal, once one sign is
# accounted for. Every coordinate is a symbol; numbers appear only to draw the figures.
# The Lean theorems are `reflectVec_eq` and `reflectPlane_eq_neg_reflectVec_dual`
# (`proofs/GacalcProofs/Reflect.lean`).

# %%
# twin: GacalcProofs.G3.reflectVec_eq
# twin: GacalcProofs.G3.reflectPlane_eq_neg_reflectVec_dual
import sympy

from gacalc.base import Real
from gacalc.epixscene.frame_scene import (
    BLUE,
    GREEN,
    ORIGIN3,
    PURPLE,
    LabelPos,
    PendingFigure,
    Point,
    arrow,
    dashed_arrow,
    patch,
    point,
    right_angle,
    scene_3d,
)
from gacalc.g3 import Bivector, G, Vector
from gacalc.nbdisplay import at_values, show_difference, values_for

# %% [markdown]
# ## The vector to reflect
#
# $\vec{\mathbf{x}}$, every coordinate a symbol:

# %%
x: Vector = G.symbolic_vector(prefix="x")
x

# %% [markdown]
# ## 1. Across the line through a vector
#
# The mirror line runs through $\vec{\mathbf{a}}$:

# %%
a: Vector = G.symbolic_vector(prefix="a")
a

# %% [markdown]
# Keep the part along $\vec{\mathbf{a}}$, flip the part across:
# $\operatorname{proj}(\vec{\mathbf{x}}; \vec{\mathbf{a}}) -
# \operatorname{rej}(\vec{\mathbf{x}}; \vec{\mathbf{a}})$. The projection:

# %%
projection_a: Vector = x.projected_onto(a).simplified()
projection_a

# %% [markdown]
# the rejection:

# %%
rejection_a: Vector = x.rejected_away_from(a).simplified()
rejection_a

# %% [markdown]
# and their difference, the reflection:

# %%
across_a: Vector = (projection_a - rejection_a).simplified()
across_a

# %% [markdown]
# gacalc's `reflected_across(a)` is defined as this projection minus this rejection.

# %% [markdown]
# As in the plane, it is also one product,
# $\vec{\mathbf{a}} * \vec{\mathbf{x}} * \vec{\mathbf{a}}^{-1}$. Its difference from the
# reflection:

# %%
show_difference(a * x * a.inverse(), across_a)

# %% [markdown]
# The values used to draw the figures. Change them and rerun.

# %%
values: list[tuple[sympy.Symbol, Real]] = [
    *values_for(x, [1, 0, 2]),
    *values_for(a, [2, 2, 0]),
]
LOWER_LEFT: Point = Point(x=-3.0, y=-2.4)
UPPER_RIGHT: Point = Point(x=4.0, y=3.0)

# %% [markdown]
# Drawn at the plot values: the projection in green, the rejection in blue, and the
# reflection in purple, on the far side of the line.

# %%
P_X: Point = point(coordinates=list(at_values(x, values)))
P_A: Point = point(coordinates=list(at_values(a, values)))
P_PROJECTION_A: Point = point(coordinates=list(at_values(projection_a, values)))
P_ACROSS_A: Point = point(coordinates=list(at_values(across_a, values)))
fig_line: PendingFigure
with scene_3d(lower_left=LOWER_LEFT, upper_right=UPPER_RIGHT) as fig_line:
    dashed_arrow(tail=-1 * P_A, head=P_A)
    arrow(head=P_PROJECTION_A, color=GREEN, width=2.4)
    arrow(head=P_X, tail=P_PROJECTION_A, color=BLUE)
    arrow(head=P_ACROSS_A, tail=P_PROJECTION_A, color=BLUE)
    right_angle(
        corner=P_PROJECTION_A,
        toward_a=P_PROJECTION_A,
        toward_b=P_X - P_PROJECTION_A,
    )
    arrow(head=P_X, text=r"$\vec{\mathbf{x}}$")
    arrow(head=P_A, text=r"$\vec{\mathbf{a}}$", align=LabelPos.b)
    arrow(head=P_ACROSS_A, color=PURPLE, text=r"reflection")
fig_line

# %% [markdown]
# ## 2. In a plane, like a mirror
#
# The plane is $B = \vec{\mathbf{p}} \wedge \vec{\mathbf{q}}$:

# %%
p: Vector = G.symbolic_vector(prefix="p")
q: Vector = G.symbolic_vector(prefix="q")
B: Bivector = (p ^ q).simplified()
B

# %% [markdown]
# A mirror keeps the part of $\vec{\mathbf{x}}$ in the plane and flips the part
# sticking out of it. That is the same recipe as before, projection minus rejection,
# with the plane in place of the line. The projection onto the plane:

# %%
projection_plane: Vector = x.projected_onto(B).simplified()
projection_plane

# %% [markdown]
# the rejection from the plane:

# %%
rejection_plane: Vector = x.rejected_away_from(B).simplified()
rejection_plane

# %% [markdown]
# and the mirror image:

# %%
mirror: Vector = (projection_plane - rejection_plane).simplified()
mirror

# %% [markdown]
# gacalc's `reflected_across(B)` is defined as this projection minus this rejection.

# %% [markdown]
# Values for $\vec{\mathbf{p}}$ and $\vec{\mathbf{q}}$, so the plane can be drawn: here
# the floor, the $\mathbf{e}_{12}$ plane, so the mirror image of $\vec{\mathbf{x}}$
# points down.

# %%
plane_values: list[tuple[sympy.Symbol, Real]] = [
    *values,
    *values_for(p, [2, 0, 0]),
    *values_for(q, [0, 2, 0]),
]

# %% [markdown]
# Drawn at the plot values:

# %%
P_P: Point = point(coordinates=list(at_values(p, plane_values)))
P_Q: Point = point(coordinates=list(at_values(q, plane_values)))
P_PROJECTION_B: Point = point(
    coordinates=list(at_values(projection_plane, plane_values))
)
P_IN_B: Point = point(coordinates=list(at_values(mirror, plane_values)))
fig_plane: PendingFigure
with scene_3d(
    lower_left=Point(x=-3.0, y=-3.0),
    upper_right=Point(x=4.0, y=3.0),
) as fig_plane:
    patch(corners=[-1 * P_P - P_Q, P_P - P_Q, P_P + P_Q, P_Q - P_P])
    arrow(head=P_PROJECTION_B, color=GREEN, width=2.4)
    arrow(head=P_X, tail=P_PROJECTION_B, color=BLUE)
    arrow(head=P_IN_B, tail=P_PROJECTION_B, color=BLUE)
    right_angle(
        corner=P_PROJECTION_B,
        toward_a=-1 * P_PROJECTION_B,
        toward_b=P_X - P_PROJECTION_B,
    )
    arrow(head=P_X, text=r"$\vec{\mathbf{x}}$")
    arrow(head=P_IN_B, color=PURPLE, text=r"mirror image")
fig_plane

# %% [markdown]
# ## 3. The same mirror, worked from the normal
#
# The plane's dual is its normal, the vector standing straight out of it:

# %%
n: Vector = B.dual(3).simplified()
n

# %% [markdown]
# Here is the observation that connects the two. The part of $\vec{\mathbf{x}}$
# *sticking out of the plane* is the part *along the normal*, and the part *in the
# plane* is the part *across the normal*:
#
# $$
# \operatorname{rej}(\vec{\mathbf{x}}; B) =
# \operatorname{proj}(\vec{\mathbf{x}}; \vec{\mathbf{n}}), \qquad
# \operatorname{proj}(\vec{\mathbf{x}}; B) =
# \operatorname{rej}(\vec{\mathbf{x}}; \vec{\mathbf{n}}).
# $$
#
# The first: the rejection from the plane minus the projection onto the normal is

# %%
(rejection_plane - x.projected_onto(n)).simplified()

# %% [markdown]
# The second: the projection onto the plane minus the rejection from the normal is

# %%
(projection_plane - x.rejected_away_from(n)).simplified()

# %% [markdown]
# So the two roles swap. Reflecting across the normal keeps the part along
# $\vec{\mathbf{n}}$ and flips the part across, which is exactly backwards from the
# mirror. Before reading on, predict: how are the two reflections related?
#
# $$
# \begin{aligned} \text{mirror in } B &= \operatorname{proj}(\vec{\mathbf{x}}; B) -
# \operatorname{rej}(\vec{\mathbf{x}}; B) && \text{— keep in-plane, flip out-of-plane}
# \\ &= \operatorname{rej}(\vec{\mathbf{x}}; \vec{\mathbf{n}})
#      - \operatorname{proj}(\vec{\mathbf{x}}; \vec{\mathbf{n}})
#     && \text{— the roles swap} \\
#   &= -\left(\operatorname{proj}(\vec{\mathbf{x}}; \vec{\mathbf{n}})
#      - \operatorname{rej}(\vec{\mathbf{x}}; \vec{\mathbf{n}})\right)
#     && \text{— factor out } -1 \\
#   &= -(\text{reflection across } \vec{\mathbf{n}})
# \end{aligned}
# $$
#
# The reflection across the normal, computed directly:

# %%
across_n: Vector = x.reflected_across(n).simplified()
across_n

# %% [markdown]
# The mirror image plus the reflection across the normal:

# %%
(mirror + across_n).simplified()

# %% [markdown]
# They differ only in sign: the two routes give the same mirror, once the $-1$ is put
# in. Reflecting across a line in space is a half turn about that line, not a mirror,
# and a half turn about the normal followed by turning every vector around (the $-1$)
# is the mirror in the plane.
#
# Drawn at the plot values: the mirror image in purple and the reflection across the
# normal in green, pointing opposite ways.

# %%
P_N: Point = point(coordinates=list(at_values(n, plane_values)))
P_ACROSS_N: Point = point(coordinates=list(at_values(across_n, plane_values)))
fig_normal: PendingFigure
with scene_3d(
    lower_left=Point(x=-3.0, y=-3.0),
    upper_right=Point(x=4.0, y=4.6),
) as fig_normal:
    patch(corners=[-1 * P_P - P_Q, P_P - P_Q, P_P + P_Q, P_Q - P_P])
    arrow(head=P_N, color=BLUE, text=r"$\vec{\mathbf{n}}$", align=LabelPos.l)
    right_angle(corner=ORIGIN3, toward_a=P_P, toward_b=P_N)
    right_angle(corner=ORIGIN3, toward_a=P_Q, toward_b=P_N)
    arrow(head=P_X, text=r"$\vec{\mathbf{x}}$")
    arrow(head=P_IN_B, color=PURPLE, text=r"mirror in $B$")
    arrow(head=P_ACROSS_N, color=GREEN, text=r"across $\vec{\mathbf{n}}$")
fig_normal

# %% [markdown]
# ### With the product
#
# The product form says the same thing. The sandwich by the plane,
# $B * \vec{\mathbf{x}} * B^{-1}$, equals the sandwich by its normal,
# $\vec{\mathbf{n}} * \vec{\mathbf{x}} * \vec{\mathbf{n}}^{-1}$, because
# $B = \vec{\mathbf{n}} * I$ and $I$ commutes with every vector, so the two $I$s
# cancel. Their difference:

# %%
show_difference(B * x * B.inverse(), n * x * n.inverse())

# %% [markdown]
# Both are the reflection across the normal, and the mirror in the plane is minus
# either one. The mirror image plus $B * \vec{\mathbf{x}} * B^{-1}$:

# %%
(mirror + B * x * B.inverse()).simplified()

# %% [markdown]
# ## Checks, for every $\vec{\mathbf{x}}$ and every plane
#
# ### The mirror keeps the length
#
# The squared length of the mirror image minus that of $\vec{\mathbf{x}}$:

# %%
sympy.simplify(sympy.sympify(mirror.magnitude_squared() - x.magnitude_squared()))

# %% [markdown]
# ### Mirroring twice gives back $\vec{\mathbf{x}}$
#
# The mirror image of the mirror image, minus $\vec{\mathbf{x}}$:

# %%
(mirror.reflected_across(B) - x).simplified()
