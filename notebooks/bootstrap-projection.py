# ---
# jupyter:
#   jupytext:
#     text_representation:
#       extension: .py
#       format_name: percent
#       format_version: '1.3'
#       jupytext_version: 1.19.6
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
# # Step 2, projection from rotation — worked example
#
# Companion to *Step 2: Projection, from Rotation*. Every step is computed with symbolic
# coordinates, so each result is a formula for every $\vec{\mathbf{a}}$ and
# $\vec{\mathbf{x}}$: rotate $\vec{\mathbf{a}}$ onto the $\vec{\mathbf{e}}_1$ axis,
# carrying $\vec{\mathbf{x}}$ along; apply the base cases there (keep the first
# coordinate for the projection, the second coordinate for the rejection); rotate back.
# The only rotation used is Step 1's rotation by an angle, `Vector.rotate`. Numbers
# appear only to draw the figures; change them and rerun. Each check shows both sides,
# then their difference.

# %%
import sympy

from gacalc.base import Real
from gacalc.epixscene.bootstrap_live import (
    BLACK,
    BLUE,
    GREEN,
    LabelPos,
    PendingFigure,
    Point,
    arrow,
    dashed_arrow,
    note,
    point,
    right_angle,
    scene_around,
)
from gacalc.g2 import G, Vector, e_1, e_2
from gacalc.nbdisplay import at_values, show_difference

# %% [markdown]
# ## The vectors
#
# $\vec{\mathbf{a}}$ and $\vec{\mathbf{x}}$, every coordinate a symbol:

# %%
a_1: sympy.Symbol
a_2: sympy.Symbol
x_1: sympy.Symbol
x_2: sympy.Symbol
a_1, a_2, x_1, x_2 = sympy.symbols("a_1 a_2 x_1 x_2", real=True)
a: Vector = G.from_real(a_1) * e_1 + G.from_real(a_2) * e_2
a

# %% [markdown]
# and $\vec{\mathbf{x}}$:

# %%
x: Vector = G.from_real(x_1) * e_1 + G.from_real(x_2) * e_2
x

# %% [markdown]
# The values used to draw the figures. Change them and rerun.

# %%
values: list[tuple[sympy.Symbol, Real]] = [(a_1, 2), (a_2, 1), (x_1, 1), (x_2, 2)]

# %% [markdown]
# Drawn at the plot values:

# %%
P_A: Point = point(coordinates=list(at_values(a, values)))
P_X: Point = point(coordinates=list(at_values(x, values)))
fig_given: PendingFigure
with scene_around(points=[P_A, P_X]) as fig_given:
    arrow(head=P_A, color=BLACK, text=r"$\vec{\mathbf{a}}$")
    arrow(head=P_X, color=BLACK, text=r"$\vec{\mathbf{x}}$")
fig_given

# %% [markdown]
# ## Rotate $\vec{\mathbf{a}}$ onto the $\vec{\mathbf{e}}_1$ axis, carrying $\vec{\mathbf{x}}$ along
#
# Let $\theta$ be the angle of $\vec{\mathbf{a}}$ from the $\vec{\mathbf{e}}_1$ axis,
# $\operatorname{atan2}(a_2, a_1)$. Rotating by $-\theta$ lays $\vec{\mathbf{a}}$ on the
# $\vec{\mathbf{e}}_1$ axis, and the rotation's cosine and sine come straight from
# $\vec{\mathbf{a}}$'s coordinates. The cosine,
# $\cos(-\theta) = a_1 / |\vec{\mathbf{a}}|$:

# %%
theta: sympy.Expr = sympy.atan2(a_2, a_1)
sympy.cos(-theta)

# %% [markdown]
# the sine, $\sin(-\theta) = -a_2 / |\vec{\mathbf{a}}|$:

# %%
sympy.sin(-theta)

# %% [markdown]
# $\vec{\mathbf{a}}$ lands on the $\vec{\mathbf{e}}_1$ axis at its length:

# %%
a_rotated: Vector = a.rotate(-theta).simplified()
a_rotated

# %% [markdown]
# and $\vec{\mathbf{x}}$ rides along to $\vec{\mathbf{x}}'$:

# %%
x_rotated: Vector = x.rotate(-theta).simplified()
x_rotated

# %% [markdown]
# At the plot values, $\vec{\mathbf{a}}$ on the $\vec{\mathbf{e}}_1$ axis:

# %%
at_values(a_rotated, values)

# %% [markdown]
# and $\vec{\mathbf{x}}'$:

# %%
at_values(x_rotated, values)

# %% [markdown]
# Drawn at the plot values:

# %%
P_A_ROTATED: Point = point(coordinates=list(at_values(a_rotated, values)))
P_X_ROTATED: Point = point(coordinates=list(at_values(x_rotated, values)))
fig_rotated: PendingFigure
with scene_around(points=[P_A, P_X, P_A_ROTATED, P_X_ROTATED]) as fig_rotated:
    dashed_arrow(
        tail=Point(x=0, y=0),
        head=P_A,
        color=BLACK,
        text=r"$\vec{\mathbf{a}}$",
    )
    dashed_arrow(
        tail=Point(x=0, y=0),
        head=P_X,
        color=BLACK,
        text=r"$\vec{\mathbf{x}}$",
    )
    arrow(head=P_A_ROTATED, color=BLACK, text=r"$\vec{\mathbf{a}}'$", align=LabelPos.b)
    arrow(head=P_X_ROTATED, color=BLACK, text=r"$\vec{\mathbf{x}}'$")
fig_rotated

# %% [markdown]
# ## The base cases, on the $\vec{\mathbf{e}}_1$ axis
#
# $\operatorname{proj}(\vec{\mathbf{x}}'; \vec{\mathbf{e}}_1) = x'_1 * \vec{\mathbf{e}}_1$
# keeps $\vec{\mathbf{x}}'$'s first coordinate and
# $\operatorname{rej}(\vec{\mathbf{x}}'; \vec{\mathbf{e}}_1) = x'_2 * \vec{\mathbf{e}}_2$
# keeps its second coordinate. $x'_1$ and $x'_2$ are the signed lengths of
# $\vec{\mathbf{x}}$'s projection onto $\vec{\mathbf{a}}$ and of its rejection. $x'_1$:

# %%
x_prime_1: Real = x_rotated.coefficient(e_1)
x_prime_1

# %% [markdown]
# $x'_2$:

# %%
x_prime_2: Real = x_rotated.coefficient(e_2)
x_prime_2

# %% [markdown]
# At the plot values, $x'_1$:

# %%
at_values(x_prime_1, values)

# %% [markdown]
# and $x'_2$:

# %%
at_values(x_prime_2, values)

# %% [markdown]
# Drawn at the plot values:

# %%
P_ALONG: Point = point(
    coordinates=list(at_values(G.from_real(x_prime_1) * e_1, values))
)
fig_base: PendingFigure
with scene_around(points=[P_A_ROTATED, P_X_ROTATED]) as fig_base:
    arrow(head=P_X_ROTATED, color=BLACK, text=r"$\vec{\mathbf{x}}'$")
    arrow(head=P_ALONG, color=GREEN, width=2.4)
    arrow(head=P_A_ROTATED, color=BLACK, text=r"$\vec{\mathbf{a}}'$", align=LabelPos.b)
    note(
        at=0.5 * P_ALONG,
        text=r"$x'_1 * \vec{\mathbf{e}}_1$",
        color=GREEN,
        # above the leg, inside the triangle: the e_1 label is below it
        offset=Point(x=0, y=8),
        align=LabelPos.t,
    )
    arrow(head=P_X_ROTATED, tail=P_ALONG, color=BLUE)
    note(
        at=0.5 * (P_ALONG + P_X_ROTATED),
        text=r"$x'_2 * \vec{\mathbf{e}}_2$",
        color=BLUE,
        offset=Point(x=6, y=0),
        align=LabelPos.r,
    )
    right_angle(corner=P_ALONG, toward_a=P_A_ROTATED, toward_b=P_X_ROTATED - P_ALONG)
fig_base

# %% [markdown]
# ## Rotate back
#
# The rotation back is by $+\theta$. It carries $x'_1 * \vec{\mathbf{e}}_1$ to the
# projection of $\vec{\mathbf{x}}$ onto $\vec{\mathbf{a}}$:

# %%
projection: Vector = (G.from_real(x_prime_1) * e_1).rotate(theta).simplified()
projection

# %% [markdown]
# and $x'_2 * \vec{\mathbf{e}}_2$ to the rejection:

# %%
rejection: Vector = (G.from_real(x_prime_2) * e_2).rotate(theta).simplified()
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
with scene_around(points=[P_A, P_X]) as fig_back:
    arrow(head=P_X, color=BLACK, text=r"$\vec{\mathbf{x}}$")
    arrow(head=P_PROJECTION, color=GREEN, width=2.4)
    arrow(head=P_A, color=BLACK, text=r"$\vec{\mathbf{a}}$")
    note(
        at=0.5 * P_PROJECTION,
        text=r"$\operatorname{proj}(\vec{\mathbf{x}}; \vec{\mathbf{a}})$",
        color=GREEN,
        offset=Point(x=4, y=-6),
        align=LabelPos.br,
    )
    arrow(head=P_X, tail=P_PROJECTION, color=BLUE)
    note(
        at=0.5 * (P_PROJECTION + P_X),
        text=r"$\operatorname{rej}(\vec{\mathbf{x}}; \vec{\mathbf{a}})$",
        color=BLUE,
        offset=Point(x=6, y=0),
        align=LabelPos.r,
    )
    right_angle(corner=P_PROJECTION, toward_a=P_A, toward_b=P_X - P_PROJECTION)
fig_back

# %% [markdown]
# ## Checks, for all vectors
#
# Some checks run the construction again on other vectors, so here it is as one
# function, the steps above in order.


# %%
def project_and_reject(onto: Vector, v: Vector) -> tuple[Vector, Vector]:
    """Step 2's construction: rotate ``onto`` to the e_1 axis, apply the base cases,
    rotate back."""
    angle: sympy.Expr = sympy.atan2(onto.coefficient(e_2), onto.coefficient(e_1))
    v_rotated: Vector = v.rotate(-angle)
    return (
        (G.from_real(v_rotated.coefficient(e_1)) * e_1).rotate(angle).simplified(),
        (G.from_real(v_rotated.coefficient(e_2)) * e_2).rotate(angle).simplified(),
    )


# %% [markdown]
# ### On the $\vec{\mathbf{e}}_1$ axis the construction gives back the base cases
#
# Projecting $\vec{\mathbf{x}}$ onto $\vec{\mathbf{e}}_1$ by the construction:

# %%
onto_e_1: tuple[Vector, Vector] = project_and_reject(1 * e_1, x)
onto_e_1[0]

# %% [markdown]
# The base case
# $\operatorname{proj}(\vec{\mathbf{x}}; \vec{\mathbf{e}}_1) = x_1 * \vec{\mathbf{e}}_1$:

# %%
G.from_real(x_1) * e_1

# %% [markdown]
# Their difference:

# %%
show_difference(onto_e_1[0], G.from_real(x_1) * e_1)

# %% [markdown]
# Rejecting $\vec{\mathbf{x}}$ from $\vec{\mathbf{e}}_1$ by the construction:

# %%
onto_e_1[1]

# %% [markdown]
# The base case
# $\operatorname{rej}(\vec{\mathbf{x}}; \vec{\mathbf{e}}_1) = x_2 * \vec{\mathbf{e}}_2$:

# %%
G.from_real(x_2) * e_2

# %% [markdown]
# Their difference:

# %%
show_difference(onto_e_1[1], G.from_real(x_2) * e_2)

# %% [markdown]
# ### The projection formula
#
# The construction gave:

# %%
projection

# %% [markdown]
# The formula $(a_1 * x_1 + a_2 * x_2) / (a_1^2 + a_2^2) * \vec{\mathbf{a}}$:

# %%
projection_formula: Vector = (
    G.from_real((a_1 * x_1 + a_2 * x_2) / (a_1**2 + a_2**2)) * a
).simplified()
projection_formula

# %% [markdown]
# Their difference:

# %%
show_difference(projection, projection_formula)

# %% [markdown]
# ### The rejection formula
#
# The construction gave:

# %%
rejection

# %% [markdown]
# The formula
# $(a_1 * x_2 - a_2 * x_1) / (a_1^2 + a_2^2) * \vec{\mathbf{r}}(\vec{\mathbf{a}}; \pi/2)$:

# %%
rejection_formula: Vector = (
    G.from_real((a_1 * x_2 - a_2 * x_1) / (a_1**2 + a_2**2)) * a.rotate_90_degrees()
).simplified()
rejection_formula

# %% [markdown]
# Their difference:

# %%
show_difference(rejection, rejection_formula)

# %% [markdown]
# ### The two parts add back to $\vec{\mathbf{x}}$
#
# Their sum:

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

# %% [markdown]
# ### Projecting twice changes nothing
#
# The projection, projected onto $\vec{\mathbf{a}}$ again:

# %%
projected_twice: Vector = project_and_reject(a, projection)[0]
projected_twice

# %% [markdown]
# Its difference from the projection:

# %%
show_difference(projected_twice, projection)

# %% [markdown]
# ### The rejection has no part along $\vec{\mathbf{a}}$
#
# The rejection, projected onto $\vec{\mathbf{a}}$, is $0$:

# %%
project_and_reject(a, rejection)[0]

# %% [markdown]
# ### gacalc agrees
#
# gacalc's projection,
# $(\vec{\mathbf{x}} \cdot \vec{\mathbf{a}}) * \vec{\mathbf{a}}^{-1}$:

# %%
x.projected_onto(a).simplified()

# %% [markdown]
# Its difference from the construction's:

# %%
show_difference(projection, x.projected_onto(a))

# %% [markdown]
# gacalc's rejection:

# %%
x.rejected_away_from(a).simplified()

# %% [markdown]
# Its difference from the construction's:

# %%
show_difference(rejection, x.rejected_away_from(a))
