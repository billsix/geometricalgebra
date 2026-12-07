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
# # Projection in space, one plane at a time — calculations
#
# Companion to the *Proof: Projection in Space, One Plane at a Time* chapter. In the
# plane, projecting $\vec{\mathbf{x}}$ onto $\vec{\mathbf{a}}$ took one rotation: turn
# $\vec{\mathbf{a}}$ onto the $\vec{\mathbf{e}}_1$ axis, keep the first coordinate, turn
# back. In space one rotation is not enough, so the construction turns one plane at a
# time: first the $xy$-shadow of $\vec{\mathbf{a}}$ onto the $\vec{\mathbf{e}}_1$ axis,
# then the $z$-part down. This notebook works each step with symbolic coordinates, so
# every result is a formula for every $\vec{\mathbf{x}}$ and every nonzero
# $\vec{\mathbf{a}}$, and checks that the result is the projection and that projection
# and rejection add back to $\vec{\mathbf{x}}$. Numbers appear only to draw the figures.
# The Lean theorems are `projectSP_eq_proj` and `rejectSP_eq_reject` in
# `proofs/GacalcProofs/StandardPosition.lean`.

# %%
import sympy

from gacalc import g2
from gacalc.base import Real
from gacalc.epixscene.frame_scene import (
    BLUE,
    GREEN,
    ORIGIN3,
    LabelPos,
    PendingFigure,
    Point,
    arrow,
    coordinate_grid,
    dashed_arrow,
    note,
    point,
    right_angle,
    scene_3d,
)
from gacalc.functions import InvertibleFunction, inverse
from gacalc.g3 import G, Vector, e_1, e_2, e_3
from gacalc.nbdisplay import at_values, show_difference, values_for
from gacalc.standardposition import in_plane, rotation_from_to

# %% [markdown]
# ## The vectors
#
# $\vec{\mathbf{x}}$ and $\vec{\mathbf{a}}$, every coordinate a symbol:

# %%
a_1: sympy.Symbol
a_2: sympy.Symbol
a_3: sympy.Symbol
a_1, a_2, a_3 = sympy.symbols("a_1 a_2 a_3", real=True)
x: Vector = G.symbolic_vector(prefix="x")
x

# %% [markdown]
# and $\vec{\mathbf{a}}$:

# %%
a: Vector = G.from_real(a_1) * e_1 + G.from_real(a_2) * e_2 + G.from_real(a_3) * e_3
a

# %% [markdown]
# The values used to draw the figures. Change them and rerun.

# %%
values: list[tuple[sympy.Symbol, Real]] = [
    *values_for(x, [1, 3, 3]),
    (a_1, 2),
    (a_2, 1),
    (a_3, 2),
]
LOWER_LEFT: Point = Point(x=-2.6, y=-2.2)
UPPER_RIGHT: Point = Point(x=5.4, y=3.6)

# %% [markdown]
# Drawn at the plot values:

# %%
P_X: Point = point(coordinates=list(at_values(x, values)))
P_A: Point = point(coordinates=list(at_values(a, values)))
fig_given: PendingFigure
with scene_3d(lower_left=LOWER_LEFT, upper_right=UPPER_RIGHT) as fig_given:
    coordinate_grid()
    arrow(head=P_X, text=r"$\vec{\mathbf{x}}$")
    arrow(head=P_A, text=r"$\vec{\mathbf{a}}$")
fig_given

# %% [markdown]
# ## Step 1: swing $\vec{\mathbf{a}}$'s shadow in the $\mathbf{e}_{12}$ plane onto the $\vec{\mathbf{e}}_1$ axis
#
# Each turn is the rotation from one direction to another of *Proof: Rotate from the
# Direction of a to the Direction of b* (`rotation_from_to`), applied in one coordinate
# plane by `in_plane(rotation, first, second, v)`, which leaves the third coordinate
# alone. The first is the rotation from $\vec{\mathbf{a}}$'s shadow
# $a_1 * \vec{\mathbf{e}}_1 + a_2 * \vec{\mathbf{e}}_2$ to $\vec{\mathbf{e}}_1$:

# %%
R_xy: InvertibleFunction[g2.Vector] = rotation_from_to(
    g2.G.from_real(a_1) * g2.e_1 + g2.G.from_real(a_2) * g2.e_2,
    g2.e_1,
)
R_xy

# %% [markdown]
# It leaves $\vec{\mathbf{a}}$ in the $\mathbf{e}_{13}$ plane, at
# $k * \vec{\mathbf{e}}_1 + a_3 * \vec{\mathbf{e}}_3$ with $k$ the length of the shadow:

# %%
a_step_1: Vector = in_plane(R_xy, e_1, e_2, a).simplified()
a_step_1

# %% [markdown]
# ## Step 2: swing $\vec{\mathbf{a}}$ down onto $\vec{\mathbf{e}}_1$
#
# The rotation, in the $\mathbf{e}_{13}$ plane, from $\vec{\mathbf{a}}$'s new direction
# to $\vec{\mathbf{e}}_1$:

# %%
R_xz: InvertibleFunction[g2.Vector] = rotation_from_to(
    g2.G.from_real(a_step_1.coefficient(e_1)) * g2.e_1
    + g2.G.from_real(a_step_1.coefficient(e_3)) * g2.e_2,
    g2.e_1,
)
R_xz


# %% [markdown]
# The two turns together, applied to any vector:


# %%
def align(v: Vector) -> Vector:
    """Steps 1 and 2: the two turns that put ``b`` on ``e_1``."""
    return in_plane(R_xz, e_1, e_3, in_plane(R_xy, e_1, e_2, v))


# %% [markdown]
# $\vec{\mathbf{a}}$ lands on $\vec{\mathbf{e}}_1$ at its length $|\vec{\mathbf{a}}|$:

# %%
a_aligned: Vector = align(a).simplified()
a_aligned

# %% [markdown]
# and $\vec{\mathbf{x}}$ rides along to $\vec{\mathbf{x}}'$:

# %%
x_aligned: Vector = align(x).simplified()
x_aligned

# %% [markdown]
# At the plot values, $\vec{\mathbf{a}}$ on $\vec{\mathbf{e}}_1$:

# %%
at_values(a_aligned, values)

# %% [markdown]
# and $\vec{\mathbf{x}}'$:

# %%
at_values(x_aligned, values)

# %% [markdown]
# Drawn at the plot values:

# %%
P_X_ALIGNED: Point = point(coordinates=list(at_values(x_aligned, values)))
P_A_ALIGNED: Point = point(coordinates=list(at_values(a_aligned, values)))
fig_aligned: PendingFigure
with scene_3d(lower_left=LOWER_LEFT, upper_right=UPPER_RIGHT) as fig_aligned:
    coordinate_grid()
    dashed_arrow(tail=ORIGIN3, head=P_X, text=r"$\vec{\mathbf{x}}$")
    dashed_arrow(tail=ORIGIN3, head=P_A, text=r"$\vec{\mathbf{a}}$")
    arrow(head=P_X_ALIGNED, text=r"$\vec{\mathbf{x}}'$")
    arrow(
        head=P_A_ALIGNED,
        text=r"$|\vec{\mathbf{a}}| * \vec{\mathbf{e}}_1$",
        offset=Point(x=-4, y=-10),
        align=LabelPos.bl,
    )
fig_aligned

# %% [markdown]
# ## Step 3: on the $\vec{\mathbf{e}}_1$ axis, keep the first coordinate
#
# Projecting onto $\vec{\mathbf{e}}_1$ keeps $\vec{\mathbf{x}}'$'s first coordinate,
# $x * \vec{\mathbf{e}}_1$; the rest, the $\vec{\mathbf{e}}_2$ and $\vec{\mathbf{e}}_3$
# parts, is the rejection there:

# %%
x_part: Vector = (G.from_real(x_aligned.coefficient(e_1)) * e_1).simplified()
x_part

# %% [markdown]
# and the part across it:

# %%
across_part: Vector = (
    G.from_real(x_aligned.coefficient(e_2)) * e_2
    + G.from_real(x_aligned.coefficient(e_3)) * e_3
)
across_part

# %% [markdown]
# At the plot values, $x * \vec{\mathbf{e}}_1$:

# %%
at_values(x_part, values)

# %% [markdown]
# and the rest:

# %%
at_values(across_part, values)

# %% [markdown]
# Drawn at the plot values:

# %%
P_ALONG: Point = point(coordinates=list(at_values(x_part, values)))
fig_keep_x: PendingFigure
with scene_3d(lower_left=LOWER_LEFT, upper_right=UPPER_RIGHT) as fig_keep_x:
    coordinate_grid()
    arrow(head=P_X_ALIGNED, text=r"$\vec{\mathbf{x}}'$")
    arrow(
        head=P_ALONG,
        color=GREEN,
        width=2.4,
        text=r"$x * \vec{\mathbf{e}}_1$",
        offset=Point(x=-4, y=-10),
        align=LabelPos.bl,
    )
    arrow(head=P_X_ALIGNED, tail=P_ALONG, color=BLUE)
    right_angle(corner=P_ALONG, toward_a=-1 * P_ALONG, toward_b=P_X_ALIGNED - P_ALONG)
fig_keep_x

# %% [markdown]
# ## Step 4: rotate back
#
# Undo the two turns in reverse order, each by its inverse:


# %%
def rotate_back(v: Vector) -> Vector:
    """Undo steps 2 and 1, in that order."""
    return in_plane(inverse(R_xy), e_1, e_2, in_plane(inverse(R_xz), e_1, e_3, v))


# %% [markdown]
# The kept first coordinate goes back to the projection of $\vec{\mathbf{x}}$ onto
# $\vec{\mathbf{a}}$:

# %%
projection: Vector = rotate_back(x_part).simplified()
projection

# %% [markdown]
# and the rest to the rejection:

# %%
rejection: Vector = rotate_back(across_part).simplified()
rejection

# %% [markdown]
# At the plot values, the projection:

# %%
at_values(projection, values)

# %% [markdown]
# and the rejection:

# %%
at_values(rejection, values)

# %% [markdown]
# Drawn at the plot values:

# %%
P_PROJECTION: Point = point(coordinates=list(at_values(projection, values)))
fig_back: PendingFigure
with scene_3d(lower_left=LOWER_LEFT, upper_right=UPPER_RIGHT) as fig_back:
    coordinate_grid()
    arrow(head=P_X, text=r"$\vec{\mathbf{x}}$")
    arrow(
        head=P_PROJECTION,
        color=GREEN,
        width=2.4,
        text=r"$\operatorname{proj}(\vec{\mathbf{x}}; \vec{\mathbf{a}})$",
    )
    arrow(head=P_A, text=r"$\vec{\mathbf{a}}$", align=LabelPos.b)
    arrow(head=P_X, tail=P_PROJECTION, color=BLUE)
    right_angle(
        corner=P_PROJECTION,
        toward_a=-1 * P_PROJECTION,
        toward_b=P_X - P_PROJECTION,
    )
    note(
        at=0.5 * (P_PROJECTION + P_X),
        text=r"$\operatorname{rej}(\vec{\mathbf{x}}; \vec{\mathbf{a}})$",
        color=BLUE,
        offset=Point(x=6, y=0),
        align=LabelPos.r,
    )
fig_back

# %% [markdown]
# ## Checks, for every $\vec{\mathbf{x}}$ and every nonzero $\vec{\mathbf{a}}$
#
# ### The construction is the projection
#
# The construction gave:

# %%
projection

# %% [markdown]
# The projection
# $\operatorname{proj}(\vec{\mathbf{x}}; \vec{\mathbf{a}}) = (\vec{\mathbf{x}} \cdot \vec{\mathbf{a}}) * \vec{\mathbf{a}}^{-1}$
# is:

# %%
x.projected_onto(a).simplified()

# %% [markdown]
# Their difference:

# %%
show_difference(projection, x.projected_onto(a))

# %% [markdown]
# ### The projection plus the rejection is $\vec{\mathbf{x}}$
#
# The sum:

# %%
(projection + rejection).simplified()

# %% [markdown]
# and $\vec{\mathbf{x}}$:

# %%
x

# %% [markdown]
# Their difference:

# %%
show_difference(projection + rejection, x)
