# ---
# jupyter:
#   jupytext:
#     text_representation:
#       extension: .py
#       format_name: percent
#       format_version: '1.3'
#       jupytext_version: 1.19.6
#   kernelspec:
#     display_name: Python 3 (ipykernel)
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
# # Rotate from a to b — calculations
#
# Companion to the *Proof: Rotate from the Direction of a to the Direction of b*
# chapter. In precalculus, rotating by $\theta_1$ and then by $\theta_2$ is rotating by
# $\theta_1 + \theta_2$: the angles add. The chapter builds a rotation from
# $\vec{\mathbf{a}}$'s direction to $\vec{\mathbf{b}}$'s in three turns and uses that
# fact to collapse them into one. This notebook works each step with the coordinates
# left as symbols, so every result is a formula that holds for every vector and every
# angle:
#
# 1. **2D rotations commute**, which lets the three turns collapse to the middle one;
# 2. **the three turns are one rotation**, whose cosine and sine are read off the
#    coordinates of $\vec{\mathbf{a}}$ and $\vec{\mathbf{b}}$; and
# 3. **that rotation carries $\vec{\mathbf{a}}$ to $\vec{\mathbf{b}}$'s direction**.
#
# Only the rotation of *Proof: Rotate* is used, no dot product and no geometric product.
# Numbers appear only to draw the figures. Each check is a chain of equalities from one
# side to the other.

# %%
import sympy

from gacalc.base import Real
from gacalc.epixscene.figures import proof_rotate_from_a_to_b as figures
from gacalc.g2 import G, Vector, e_1, e_2
from gacalc.nbdisplay import (
    at_values,
    show_equal,
)

# %% [markdown]
# ## 1. Rotations commute (in 2D)
#
# A general vector $\vec{\mathbf{x}}$, every coordinate a symbol, and two angles:

# %%
x_1: sympy.Symbol
x_2: sympy.Symbol
theta_1: sympy.Symbol
theta_2: sympy.Symbol
x_1, x_2, theta_1, theta_2 = sympy.symbols("x_1 x_2 theta_1 theta_2", real=True)
x: Vector = G.from_real(x_1) * e_1 + G.from_real(x_2) * e_2
x

# %% [markdown]
# The values used to draw the figures in this section. Change them and rerun.

# %%
values_v: list[tuple[sympy.Symbol, Real]] = [
    (x_1, 2),
    (x_2, 1),
    (theta_1, sympy.pi / 6),
    (theta_2, sympy.pi / 3),
]

# %% [markdown]
# The rotation of *Proof: Rotate* is `Vector.rotate`,
# $R_{\theta}(\vec{\mathbf{x}}) = \cos(\theta) * \vec{\mathbf{x}} + \sin(\theta) * R_{\pi/2}(\vec{\mathbf{x}})$.
# Rotate by $\theta_1$, then by $\theta_2$:

# %%
first_then_second: Vector = x.rotate(theta_1).rotate(theta_2).simplified()
first_then_second

# %% [markdown]
# and in the other order:

# %%
second_then_first: Vector = x.rotate(theta_2).rotate(theta_1).simplified()
second_then_first

# %% [markdown]
# They are equal:

# %%
show_equal(
    r"R_{\theta_2}(R_{\theta_1}(\vec{\mathbf{x}}))",
    first_then_second,
    second_then_first,
    r"R_{\theta_1}(R_{\theta_2}(\vec{\mathbf{x}}))",
)

# %% [markdown]
# Rotations add their angles: each order is the single rotation by
# $\theta_1 + \theta_2$:

# %%
x.rotate(theta_1 + theta_2).simplified()

# %% [markdown]
# It equals the first order's:

# %%
# twin: GacalcProofs.rot_add
show_equal(
    r"R_{\theta_2}(R_{\theta_1}(\vec{\mathbf{x}}))",
    first_then_second,
    x.rotate(theta_1 + theta_2),
    r"R_{\theta_1 + \theta_2}(\vec{\mathbf{x}})",
)

# %% [markdown]
# Drawn at the plot values: $\vec{\mathbf{x}}$ turned by $\theta_1$ first (green) or by
# $\theta_2$ first (blue), and both orders landing on the same vector (purple).

# %%
figures.commute(
    x=x,
    first_only=x.rotate(theta_1),
    second_only=x.rotate(theta_2),
    first_then_second=first_then_second,
    values=values_v,
)

# %% [markdown]
# The chapter's three turns are given not by angles but by a cosine $c$ and a sine $s$
# read off a vector's coordinates, because the point is never to compute an angle. So
# this notebook needs the rotation written with its cosine and sine, the one place it
# defines a rotation of its own; the chapter's result, `rotation_from_to`, is what is
# being built here, so it cannot be used yet.


# %%
def rotate_cs(x: Vector, cos: Real, sin: Real) -> Vector:
    """*Proof: Rotate*'s rotation, given its cosine and sine, not its angle."""
    return G.from_real(cos) * x + G.from_real(sin) * x.rotate_90_degrees()


# %% [markdown]
# Two turns given that way commute too, as polynomials in $c_1, s_1, c_2, s_2$, with no
# need for $c^2 + s^2 = 1$. One order:

# %%
c_1: sympy.Symbol
s_1: sympy.Symbol
c_2: sympy.Symbol
s_2: sympy.Symbol
c_1, s_1, c_2, s_2 = sympy.symbols("c_1 s_1 c_2 s_2", real=True)
turns_1_then_2: Vector = rotate_cs(rotate_cs(x, c_1, s_1), c_2, s_2).simplified()
turns_1_then_2

# %% [markdown]
# the other order:

# %%
turns_2_then_1: Vector = rotate_cs(rotate_cs(x, c_2, s_2), c_1, s_1).simplified()
turns_2_then_1

# %% [markdown]
# They are equal:

# %%
show_equal(turns_1_then_2, turns_2_then_1)

# %% [markdown]
# ## 2. The three turns are one rotation
#
# Now $\vec{\mathbf{a}}$ and $\vec{\mathbf{b}}$, every coordinate a symbol:

# %%
a_1: sympy.Symbol
a_2: sympy.Symbol
b_1: sympy.Symbol
b_2: sympy.Symbol
a_1, a_2, b_1, b_2 = sympy.symbols("a_1 a_2 b_1 b_2", real=True)
a: Vector = G.from_real(a_1) * e_1 + G.from_real(a_2) * e_2
a

# %% [markdown]
# and $\vec{\mathbf{b}}$:

# %%
b: Vector = G.from_real(b_1) * e_1 + G.from_real(b_2) * e_2
b

# %% [markdown]
# The values used to draw the figures from here on. Change them and rerun.

# %%
values: list[tuple[sympy.Symbol, Real]] = [(a_1, 3), (a_2, 1), (b_1, 1), (b_2, 2)]

# %% [markdown]
# Drawn at the plot values:

# %%
figures.given(a=a, b=b, values=values)

# %% [markdown]
# ### Turn 1: swing $\vec{\mathbf{a}}$ onto the $\vec{\mathbf{e}}_1$ axis
#
# The cosine and sine of $R_{\vec{\mathbf{a}}}^{\vec{\mathbf{e}}_1}$
# are read off $\vec{\mathbf{a}}$, with $\beta$ the angle of $\vec{\mathbf{a}}$. The
# cosine, $\cos(-\beta) = a_1 / |\vec{\mathbf{a}}|$:

# %%
cos_1: Real = a_1 / a.magnitude()
cos_1

# %% [markdown]
# and the sine, $\sin(-\beta) = -a_2 / |\vec{\mathbf{a}}|$:

# %%
sin_1: Real = -a_2 / a.magnitude()
sin_1

# %% [markdown]
# $R_{\vec{\mathbf{a}}}^{\vec{\mathbf{e}}_1}(\vec{\mathbf{a}})$:

# %%
a_on_axis: Vector = rotate_cs(a, cos_1, sin_1).simplified()
a_on_axis

# %% [markdown]
# is $|\vec{\mathbf{a}}| * \vec{\mathbf{e}}_1$:

# %%
G.from_real(a.magnitude()) * e_1

# %% [markdown]
# They are equal:

# %%
show_equal(
    r"\vec{\mathbf{a}} \text{ on the axis}",
    a_on_axis,
    G.from_real(a.magnitude()) * e_1,
    r"|\vec{\mathbf{a}}| * \vec{\mathbf{e}}_1",
)

# %% [markdown]
# $\vec{\mathbf{b}}$ rides along to
# $\vec{\mathbf{b}}' = R_{\vec{\mathbf{a}}}^{\vec{\mathbf{e}}_1}(\vec{\mathbf{b}})$:

# %%
b_prime: Vector = rotate_cs(b, cos_1, sin_1).simplified()
b_prime

# %% [markdown]
# At the plot values, $|\vec{\mathbf{a}}| * \vec{\mathbf{e}}_1$:

# %%
at_values(a_on_axis, values)

# %% [markdown]
# and $\vec{\mathbf{b}}'$:

# %%
at_values(b_prime, values)

# %% [markdown]
# Drawn at the plot values:

# %%
figures.turn_1(a=a, b=b, a_on_axis=a_on_axis, b_prime=b_prime, values=values)

# %% [markdown]
# ### Turn 2: with $\vec{\mathbf{a}}$ on the axis, turn $\vec{\mathbf{e}}_1$ onto $\vec{\mathbf{b}}'$
#
# The cosine and sine of $R_{\vec{\mathbf{e}}_1}^{\vec{\mathbf{b}}'}$
# are read off $\vec{\mathbf{b}}'$. Rotations keep lengths, so
# $|\vec{\mathbf{b}}'| = |\vec{\mathbf{b}}|$. The cosine:

# %%
cos_2: Real = b_prime.coefficient(e_1) / b.magnitude()
cos_2

# %% [markdown]
# and the sine:

# %%
sin_2: Real = b_prime.coefficient(e_2) / b.magnitude()
sin_2

# %% [markdown]
# Turn 2 carries $|\vec{\mathbf{a}}| * \vec{\mathbf{e}}_1$ onto $\vec{\mathbf{b}}'$'s
# direction:

# %%
a_turned: Vector = rotate_cs(a_on_axis, cos_2, sin_2).simplified()
a_turned

# %% [markdown]
# At the plot values:

# %%
at_values(a_turned, values)

# %% [markdown]
# Drawn at the plot values:

# %%
figures.turn_2(a_on_axis=a_on_axis, b_prime=b_prime, a_turned=a_turned, values=values)

# %% [markdown]
# ### Turn 3: undo turn 1
#
# $(R_{\vec{\mathbf{a}}}^{\vec{\mathbf{e}}_1})^{-1}$ has the same
# cosine and the sine negated. The three turns, applied to the general
# $\vec{\mathbf{x}}$:

# %%
three_turns: Vector = rotate_cs(
    rotate_cs(rotate_cs(x, cos_1, sin_1), cos_2, sin_2),
    cos_1,
    -sin_1,
).simplified()
three_turns

# %% [markdown]
# Applied to $\vec{\mathbf{a}}$, they land on $\vec{\mathbf{b}}$'s direction (purple):

# %%
a_image: Vector = rotate_cs(a_turned, cos_1, -sin_1).simplified()
a_image

# %% [markdown]
# At the plot values:

# %%
at_values(a_image, values)

# %% [markdown]
# Drawn at the plot values:

# %%
figures.turn_3(a=a, b=b, a_image=a_image, values=values)

# %% [markdown]
# ### The collapse
#
# The chapter's single rotation has its cosine and sine written in the coordinates of
# $\vec{\mathbf{a}}$ and $\vec{\mathbf{b}}$. The cosine,
# $(a_1 * b_1 + a_2 * b_2) / (|\vec{\mathbf{a}}| * |\vec{\mathbf{b}}|)$:

# %%
cos_ab: Real = (a_1 * b_1 + a_2 * b_2) / (a.magnitude() * b.magnitude())
cos_ab

# %% [markdown]
# and the sine, $(a_1 * b_2 - a_2 * b_1) / (|\vec{\mathbf{a}}| * |\vec{\mathbf{b}}|)$:

# %%
sin_ab: Real = (a_1 * b_2 - a_2 * b_1) / (a.magnitude() * b.magnitude())
sin_ab

# %% [markdown]
# That one rotation, applied to $\vec{\mathbf{x}}$:

# %%
one_turn: Vector = rotate_cs(x, cos_ab, sin_ab).simplified()
one_turn

# %% [markdown]
# The three turns were:

# %%
three_turns

# %% [markdown]
# They are equal:

# %%
show_equal(three_turns, one_turn)

# %% [markdown]
# ## 3. The rotation carries $\vec{\mathbf{a}}$ to $\vec{\mathbf{b}}$'s direction
#
# Applied to $\vec{\mathbf{a}}$ itself, the single rotation gives:

# %%
a_rotated: Vector = rotate_cs(a, cos_ab, sin_ab).simplified()
a_rotated

# %% [markdown]
# $\vec{\mathbf{b}}$'s direction with $\vec{\mathbf{a}}$'s own length is
# $(|\vec{\mathbf{a}}| / |\vec{\mathbf{b}}|) * \vec{\mathbf{b}}$:

# %%
a_length_along_b: Vector = (G.from_real(a.magnitude() / b.magnitude()) * b).simplified()
a_length_along_b

# %% [markdown]
# They are equal:

# %%
show_equal(
    r"R_{\vec{\mathbf{a}}}^{\vec{\mathbf{b}}}(\vec{\mathbf{a}})",
    a_rotated,
    a_length_along_b,
    r"|\vec{\mathbf{a}}| * \hat{\mathbf{b}}",
)
