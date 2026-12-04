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
# # Projection and rejection in space — calculations
#
# Companion to *Projection and Rejection in 3D*. In space a vector can be projected onto
# a plane as well as onto a line. Onto a plane, the projection is the part of
# $\vec{\mathbf{x}}$ lying in the plane and the rejection is the part sticking straight
# out of it. This notebook starts with the three coordinate planes, where the answer can
# be read off the coordinates, goes on to any plane, and ends with the 3D version of the
# product split from *Projection*:
# $\vec{\mathbf{x}} * \operatorname{proj}(\Box; \vec{\mathbf{x}}) (\vec{\mathbf{b}})$ is
# the dot product and
# $\vec{\mathbf{x}} * \operatorname{rej}(\vec{\mathbf{b}}; \vec{\mathbf{x}})$ is the
# wedge.
#
# Every coordinate is a symbol; numbers appear only to draw the figures. The Lean
# theorems are `project_add_reject` and `reject_eq_proj_normal`
# (`proofs/GacalcProofs/Projection3D.lean`), and `mul_proj_eq_dot` and
# `mul_eq_proj_dot_add_reject_wedge` (`proofs/GacalcProofs/StandardPosition.lean`).

# %%
# twin: GacalcProofs.G3.project_add_reject
# twin: GacalcProofs.G3.mul_proj_eq_dot
# twin: GacalcProofs.G3.mul_eq_proj_dot_add_reject_wedge
import sympy

from gacalc.base import Real
from gacalc.epixscene.frame_scene import (
    BLUE,
    GREEN,
    LabelPos,
    PendingFigure,
    Point,
    arrow,
    hidden_axes,
    note,
    plane_grid,
    point,
    right_angle,
    scene_3d,
)
from gacalc.g3 import (
    Bivector,
    G,
    Vector,
    Versor,
    e_12,
    e_13,
    e_23,
)
from gacalc.nbdisplay import at_values, show_difference, values_for

# %% [markdown]
# ## Onto a coordinate plane: keep two coordinates
#
# $\vec{\mathbf{x}}$, every coordinate a symbol:

# %%
x: Vector = G.symbolic_vector(prefix="x")
x

# %% [markdown]
# Projecting onto the floor, the $\mathbf{e}_{12}$ plane, keeps the $\vec{\mathbf{e}}_1$
# and $\vec{\mathbf{e}}_2$ coordinates. Predict the result, then run:

# %%
x.projected_onto(e_12)

# %% [markdown]
# The rejection is the rest, straight up out of the floor:

# %%
x.rejected_away_from(e_12)

# %% [markdown]
# Onto the $\mathbf{e}_{23}$ plane, the projection keeps $x_2$ and $x_3$:

# %%
x.projected_onto(e_23)

# %% [markdown]
# and the rejection is the $\vec{\mathbf{e}}_1$ part:

# %%
x.rejected_away_from(e_23)

# %% [markdown]
# Onto the $\mathbf{e}_{31}$ plane (gacalc writes its product the other way round,
# $\vec{\mathbf{e}}_3 * \vec{\mathbf{e}}_1 = -\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_3$;
# the sign does not change which plane it is), the
# projection keeps $x_1$ and $x_3$:

# %%
x.projected_onto(e_13)

# %% [markdown]
# and the rejection is the $\vec{\mathbf{e}}_2$ part:

# %%
x.rejected_away_from(e_13)

# %% [markdown]
# ## Onto any plane
#
# A plane through the origin is the wedge of two vectors in it,
# $B = \vec{\mathbf{p}} \wedge \vec{\mathbf{q}}$:

# %%
p: Vector = G.symbolic_vector(prefix="p")
q: Vector = G.symbolic_vector(prefix="q")
B: Bivector = (p ^ q).simplified()
B

# %% [markdown]
# The projection of $\vec{\mathbf{x}}$ onto the plane:

# %%
projection_plane: Vector = x.projected_onto(B).simplified()
projection_plane

# %% [markdown]
# and the rejection from it:

# %%
rejection_plane: Vector = x.rejected_away_from(B).simplified()
rejection_plane

# %% [markdown]
# They add back to $\vec{\mathbf{x}}$; the difference:

# %%
show_difference(projection_plane + rejection_plane, x)

# %% [markdown]
# The rejection sticks straight out of the plane: it is perpendicular to both
# $\vec{\mathbf{p}}$ and $\vec{\mathbf{q}}$. Its dot product with $\vec{\mathbf{p}}$:

# %%
sympy.simplify(sympy.sympify(rejection_plane.dot(p).scalar_part()))

# %% [markdown]
# and with $\vec{\mathbf{q}}$:

# %%
sympy.simplify(sympy.sympify(rejection_plane.dot(q).scalar_part()))

# %% [markdown]
# The values used to draw the figure. Change them and rerun.

# %%
values: list[tuple[sympy.Symbol, Real]] = [
    *values_for(x, [1.25, 1, 1.5]),
    *values_for(p, [1, 0.5, 0]),
    *values_for(q, [0, 1, 0.5]),
]
LOWER_LEFT: Point = Point(x=-3.2, y=-2.2)
UPPER_RIGHT: Point = Point(x=4.6, y=3.4)


# %% [markdown]
# Drawn at the plot values. The plane is ruled with its own graph paper, a line at every
# whole step of $\vec{\mathbf{p}}$ and of $\vec{\mathbf{q}}$; the projection, in green,
# lies in it, and the rejection, in blue, stands straight out of it. The dashed lines
# are the axes seen through the plane.

# %%
P_X: Point = point(coordinates=list(at_values(x, values)))
P_P: Point = point(coordinates=list(at_values(p, values)))
P_Q: Point = point(coordinates=list(at_values(q, values)))
P_PROJECTION: Point = point(coordinates=list(at_values(projection_plane, values)))
fig_plane: PendingFigure
with scene_3d(lower_left=LOWER_LEFT, upper_right=UPPER_RIGHT) as fig_plane:
    plane_grid(a=P_P, b=P_Q)
    hidden_axes()
    arrow(
        head=P_P,
        text=r"$\vec{\mathbf{p}}$",
        offset=Point(x=4, y=-6),
        align=LabelPos.b,
    )
    arrow(
        head=P_Q,
        text=r"$\vec{\mathbf{q}}$",
        offset=Point(x=-6, y=4),
        align=LabelPos.l,
    )
    arrow(
        head=P_PROJECTION,
        color=GREEN,
        text=r"$\operatorname{proj}(\vec{\mathbf{x}}; B)$",
        offset=Point(x=6, y=-6),
        align=LabelPos.br,
    )
    arrow(head=P_X, tail=P_PROJECTION, color=BLUE)
    note(
        at=0.5 * (P_X + P_PROJECTION),
        text=r"$\operatorname{rej}(\vec{\mathbf{x}}; B)$",
        color=BLUE,
        offset=Point(x=8, y=0),
        align=LabelPos.r,
    )
    right_angle(
        corner=P_PROJECTION,
        toward_a=-1 * P_PROJECTION,
        toward_b=P_X - P_PROJECTION,
    )
    arrow(head=P_X, text=r"$\vec{\mathbf{x}}$")
fig_plane

# %% [markdown]
# ## The product split, in space
#
# *Projection* split the product of two vectors in the plane: the part of
# $\vec{\mathbf{b}}$ along $\vec{\mathbf{a}}$ gave a plain number, the dot product, and
# the part across gave the wedge. The same split works in space. Two vectors, with
# the input $\vec{\mathbf{x}} = \vec{\mathbf{b}}$:

# %%
a: Vector = G.symbolic_vector(prefix="a")
a

# %% [markdown]
# and

# %%
b: Vector = G.symbolic_vector(prefix="b")
b

# %% [markdown]
# $\vec{\mathbf{a}}$ times the projection of $\vec{\mathbf{b}}$ onto $\vec{\mathbf{a}}$
# is a plain number:

# %%
along: Versor = (a * b.projected_onto(a)).simplified()
along

# %% [markdown]
# and it is the dot product; the difference:

# %%
show_difference(along.scalar_part(), a.dot(b).scalar_part())

# %% [markdown]
# $\vec{\mathbf{a}}$ times the rejection is a piece of plane, with a part in each of the
# three coordinate planes:

# %%
across: Versor = (a * b.rejected_away_from(a)).simplified()
across

# %% [markdown]
# and it is the wedge; the difference:

# %%
show_difference(across, a ^ b)

# %% [markdown]
# Together they are the whole product $\vec{\mathbf{a}} * \vec{\mathbf{b}}$; the
# difference:

# %%
show_difference(a * b - along, across)
