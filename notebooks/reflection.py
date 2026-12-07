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
# # Reflection across a vector — calculations
#
# Companion to *Reflection*. Reflecting across the $\vec{\mathbf{e}}_1$ axis is easy:
# keep the first coordinate and flip the sign of the second coordinate. To reflect
# across the line through any nonzero $\vec{\mathbf{a}}$, do what *Proof: Projection by
# Rotating to Standard Position* did: rotate so that $\vec{\mathbf{a}}$ lies on the
# $\vec{\mathbf{e}}_1$ axis, do the easy reflection there, and rotate back.
#
# Then the same reflection two more ways: as the projection minus the rejection, and
# as one product, $\vec{\mathbf{a}} * \vec{\mathbf{x}} * \vec{\mathbf{a}}^{-1}$. All
# three agree for every $\vec{\mathbf{x}}$ and $\vec{\mathbf{a}}$.
#
# Every step is computed with symbolic coordinates; numbers appear only to draw the
# figures.

# %%
import sympy

from gacalc.base import Real
from gacalc.epixscene.bootstrap_live import (
    BLACK,
    BLUE,
    GREEN,
    PURPLE,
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
from gacalc.functions import InvertibleFunction, inverse
from gacalc.g2 import G, Vector, e_1, e_2
from gacalc.nbdisplay import at_values, show_difference, show_mult, values_for
from gacalc.standardposition import rotation_from_to

# %% [markdown]
# ## The vectors
#
# $\vec{\mathbf{x}}$ is the vector to reflect, and the mirror is the line through
# $\vec{\mathbf{a}}$. Both have symbolic coordinates:

# %%
x: Vector = G.symbolic_vector(prefix="x")
a: Vector = G.symbolic_vector(prefix="a")
x

# %% [markdown]
# and $\vec{\mathbf{a}}$:

# %%
a

# %% [markdown]
# The values used to draw the figures. Change them and rerun.

# %%
values: list[tuple[sympy.Symbol, Real]] = [
    *values_for(x, [1, 3]),
    *values_for(a, [3, 1]),
]

# %% [markdown]
# Drawn at the plot values:

# %%
P_X: Point = point(coordinates=list(at_values(x, values)))
P_A: Point = point(coordinates=list(at_values(a, values)))
fig_given: PendingFigure
with scene_around(points=[P_X, P_A, -1 * P_A]) as fig_given:
    dashed_arrow(tail=-1 * P_A, head=P_A, color=BLACK)
    arrow(head=P_X, color=BLACK, text=r"$\vec{\mathbf{x}}$")
    arrow(head=P_A, color=BLACK, text=r"$\vec{\mathbf{a}}$", align=LabelPos.b)
fig_given

# %% [markdown]
# ## The easy case: reflecting across the $\vec{\mathbf{e}}_1$ axis
#
# Across the $\vec{\mathbf{e}}_1$ axis, a vector keeps its first coordinate and its
# second coordinate changes sign. For
# $\vec{\mathbf{x}} = x_1 * \vec{\mathbf{e}}_1 + x_2 * \vec{\mathbf{e}}_2$ the
# reflection is
# $\operatorname{ref}(\vec{\mathbf{x}}; \vec{\mathbf{e}}_1) = x_1 * \vec{\mathbf{e}}_1 - x_2 * \vec{\mathbf{e}}_2$.
# Before reading on, predict: what is the reflection of $\vec{\mathbf{e}}_2$? Of
# $\vec{\mathbf{e}}_1$?

# %% [markdown]
# ## Step 1: rotate $\vec{\mathbf{a}}$ onto the $\vec{\mathbf{e}}_1$ axis, carrying $\vec{\mathbf{x}}$ along
#
# The rotation from $\vec{\mathbf{a}}$'s direction to $\vec{\mathbf{e}}_1$'s,
# $\vec{\mathbf{r}}(\Box; \vec{\mathbf{a}}, \vec{\mathbf{e}}_1)$, from *Proof: Rotate
# from the Direction of a to the Direction of b*:

# %%
R: InvertibleFunction[Vector] = rotation_from_to(a, e_1)
x_aligned: Vector = R(x).simplified()
x_aligned

# %% [markdown]
# $\vec{\mathbf{a}}$ itself lands on the $\vec{\mathbf{e}}_1$ axis:

# %%
R(a).simplified()

# %% [markdown]
# ## Step 2: on the $\vec{\mathbf{e}}_1$ axis, keep $x'_1$ and flip $x'_2$
#
# $\vec{\mathbf{x}}'$'s coordinates there:

# %%
x_prime_1: Real = x_aligned.coefficient(e_1)
x_prime_2: Real = x_aligned.coefficient(e_2)
x_prime_1

# %% [markdown]
# and

# %%
x_prime_2

# %% [markdown]
# The reflection across the $\vec{\mathbf{e}}_1$ axis,
# $x'_1 * \vec{\mathbf{e}}_1 - x'_2 * \vec{\mathbf{e}}_2$:

# %%
flipped: Vector = G.from_real(x_prime_1) * e_1 - G.from_real(x_prime_2) * e_2
flipped

# %% [markdown]
# Drawn at the plot values, with the reflected vector in purple:

# %%
P_X_ALIGNED: Point = point(coordinates=list(at_values(x_aligned, values)))
P_A_ALIGNED: Point = point(coordinates=list(at_values(R(a), values)))
P_FLIPPED: Point = point(coordinates=list(at_values(flipped, values)))
fig_flip: PendingFigure
with scene_around(
    points=[P_X_ALIGNED, P_A_ALIGNED, P_FLIPPED],
    unit_circle=True,
) as fig_flip:
    arrow(head=P_X_ALIGNED, color=BLACK, text=r"$\vec{\mathbf{x}}'$")
    arrow(head=P_A_ALIGNED, color=BLACK, text=r"$\vec{\mathbf{a}}'$", align=LabelPos.b)
    arrow(
        head=P_FLIPPED,
        color=PURPLE,
        text=r"$x'_1 * \vec{\mathbf{e}}_1 - x'_2 * \vec{\mathbf{e}}_2$",
    )
fig_flip

# %% [markdown]
# ## Step 3: rotate back
#
# The inverse rotation carries the flipped vector back, giving the reflection of
# $\vec{\mathbf{x}}$ across the line through $\vec{\mathbf{a}}$:

# %%
reflection: Vector = inverse(R)(flipped).simplified()
reflection

# %% [markdown]
# At the plot values:

# %%
at_values(reflection, values)

# %% [markdown]
# Drawn at the plot values:

# %%
P_REFLECTION: Point = point(coordinates=list(at_values(reflection, values)))
fig_back: PendingFigure
with scene_around(
    points=[P_X, P_A, -1 * P_A, P_REFLECTION],
    unit_circle=True,
) as fig_back:
    dashed_arrow(tail=-1 * P_A, head=P_A, color=BLACK)
    arrow(head=P_X, color=BLACK, text=r"$\vec{\mathbf{x}}$")
    arrow(head=P_A, color=BLACK, text=r"$\vec{\mathbf{a}}$", align=LabelPos.b)
    arrow(head=P_REFLECTION, color=PURPLE, text=r"reflection")
fig_back

# %% [markdown]
# ## The same reflection: projection minus rejection
#
# On the $\vec{\mathbf{e}}_1$ axis, $x'_1 * \vec{\mathbf{e}}_1$ was the projection and
# $x'_2 * \vec{\mathbf{e}}_2$ the rejection, so "keep $x'_1$, flip $x'_2$" is the
# projection minus the rejection. Rotating back keeps that true, so the reflection
# across $\vec{\mathbf{a}}$ should be
#
# $$
# \operatorname{proj}(\vec{\mathbf{x}}; \vec{\mathbf{a}})
#   - \operatorname{rej}(\vec{\mathbf{x}}; \vec{\mathbf{a}}).
# $$
#
# The projection:

# %%
projection: Vector = x.projected_onto(a).simplified()
projection

# %% [markdown]
# the rejection:

# %%
rejection: Vector = x.rejected_away_from(a).simplified()
rejection

# %% [markdown]
# Drawn at the plot values: the projection in green, the rejection in blue, and the
# reflection is the projection plus the rejection turned around.

# %%
P_PROJECTION: Point = point(coordinates=list(at_values(projection, values)))
fig_parts: PendingFigure
with scene_around(
    points=[P_X, P_A, -1 * P_A, P_REFLECTION],
    unit_circle=True,
) as fig_parts:
    dashed_arrow(tail=-1 * P_A, head=P_A, color=BLACK)
    arrow(head=P_PROJECTION, color=GREEN, width=2.4)
    # right of the projection's tip and under the mirror line, clear of the e_2 label
    note(
        at=P_PROJECTION,
        text=r"$\operatorname{proj}(\vec{\mathbf{x}}; \vec{\mathbf{a}})$",
        color=GREEN,
        offset=Point(x=16, y=-4),
        align=LabelPos.br,
    )
    arrow(head=P_X, tail=P_PROJECTION, color=BLUE)
    arrow(head=P_REFLECTION, tail=P_PROJECTION, color=BLUE)
    right_angle(corner=P_PROJECTION, toward_a=P_PROJECTION, toward_b=P_X - P_PROJECTION)
    note(
        at=0.5 * (P_PROJECTION + P_X),
        text=r"$\operatorname{rej}(\vec{\mathbf{x}}; \vec{\mathbf{a}})$",
        color=BLUE,
        offset=Point(x=6, y=0),
        align=LabelPos.r,
    )
    arrow(head=P_X, color=BLACK, text=r"$\vec{\mathbf{x}}$")
    arrow(head=P_REFLECTION, color=PURPLE, text=r"reflection")
fig_parts

# %% [markdown]
# The projection minus the rejection:

# %%
(projection - rejection).simplified()

# %% [markdown]
# Its difference from the reflection built by rotating:

# %%
show_difference(projection - rejection, reflection)

# %% [markdown]
# gacalc's `reflected_across` is defined as the projection minus the rejection, which
# the cell above showed equal to the reflection built by rotating.

# %% [markdown]
# ## The same reflection: one product
#
# The geometric product gives a third way, with no rotation and no projection:
#
# $$
# \vec{\mathbf{a}} * \vec{\mathbf{x}} * \vec{\mathbf{a}}^{-1}.
# $$
#
# Why it works: write $\vec{\mathbf{x}}$ as its part along $\vec{\mathbf{a}}$ plus its
# part across. The part along commutes with $\vec{\mathbf{a}}$, so the outer factors
# cancel and it stays. The part across anticommutes with $\vec{\mathbf{a}}$ (swapping
# perpendicular vectors flips the sign), so it comes out negated. Along kept, across
# flipped: a reflection.
#
# The base case first: across $\vec{\mathbf{e}}_1$, whose inverse is itself, the
# product is $\vec{\mathbf{e}}_1 * \vec{\mathbf{x}} * \vec{\mathbf{e}}_1$. First
# $\vec{\mathbf{e}}_1 * \vec{\mathbf{x}}$, term by term, at the plot values:

# %%
show_mult(1 * e_1, at_values(x, values))

# %% [markdown]
# Then with every coordinate a symbol:

# %%
show_mult(1 * e_1, x)

# %% [markdown]
# and that times $\vec{\mathbf{e}}_1$: keep $x'_1$, flip $x'_2$.

# %%
show_mult(e_1 * x, 1 * e_1)

# %% [markdown]
# For the general $\vec{\mathbf{a}}$:

# %%
sandwich: Vector = (a * x * a.inverse()).simplified()
sandwich

# %% [markdown]
# Its difference from the reflection built by rotating:

# %%
show_difference(sandwich, reflection)

# %% [markdown]
# ## Checks, for every $\vec{\mathbf{x}}$ and $\vec{\mathbf{a}}$
#
# ### A reflection keeps the length
#
# The squared length of the reflection:

# %%
sympy.simplify(sympy.sympify(reflection.magnitude_squared()))

# %% [markdown]
# and of $\vec{\mathbf{x}}$:

# %%
x.magnitude_squared()

# %% [markdown]
# The two squared lengths are equal, so the reflection keeps the length.

# %% [markdown]
# ### Reflecting twice gives back $\vec{\mathbf{x}}$
#
# Reflect the reflection across the same line:

# %%
twice: Vector = reflection.reflected_across(a).simplified()
twice

# %% [markdown]
# Its difference from $\vec{\mathbf{x}}$:

# %%
show_difference(twice, x)

# %% [markdown]
# Reflection in space, across a vector and across a plane, is *Reflection in Space*.
