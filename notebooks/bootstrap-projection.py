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
# # Step 2, projection from rotation — worked example
#
# Companion to *Step 2: Projection, from Rotation*. Every step is computed with symbolic
# coordinates, so each result is a formula for every $\vec{\mathbf{a}}$ and
# $\vec{\mathbf{x}}$: rotate $\vec{\mathbf{a}}$ onto the $\vec{\mathbf{e}}_1$ axis,
# carrying $\vec{\mathbf{x}}$ along; apply the base cases there (keep the first
# coordinate for the projection, the second coordinate for the rejection); rotate back.
# The only rotation used is Step 1's rotation by an angle, `Vector.rotate`. Numbers
# appear only to draw the figures; change them and rerun. Each check is a chain of
# equalities from one side to the other.

# %%
import sympy

from gacalc.base import Real
from gacalc.epixscene.figures import bootstrap_projection as figures
from gacalc.g2 import G, Vector, e_1, e_2
from gacalc.nbdisplay import (
    at_values,
    show_equal,
)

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
figures.given(a=a, x=x, values=values)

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
figures.rotated(a=a, x=x, a_rotated=a_rotated, x_rotated=x_rotated, values=values)

# %% [markdown]
# ## The base cases, on the $\vec{\mathbf{e}}_1$ axis
#
# $\operatorname{proj}_{\vec{\mathbf{e}}_1}(\vec{\mathbf{x}}') = x'_1 * \vec{\mathbf{e}}_1$
# keeps $\vec{\mathbf{x}}'$'s first coordinate and
# $\operatorname{rej}_{\vec{\mathbf{e}}_1}(\vec{\mathbf{x}}') = x'_2 * \vec{\mathbf{e}}_2$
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
figures.base(
    a_rotated=a_rotated,
    x_rotated=x_rotated,
    along=G.from_real(x_prime_1) * e_1,
    values=values,
)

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
figures.back(a=a, x=x, projection=projection, values=values)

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
# $\operatorname{proj}_{\vec{\mathbf{e}}_1}(\vec{\mathbf{x}}) = x_1 * \vec{\mathbf{e}}_1$:

# %%
G.from_real(x_1) * e_1

# %% [markdown]
# They are equal:

# %%
show_equal(
    r"\text{first part}",
    onto_e_1[0],
    G.from_real(x_1) * e_1,
    r"x_1 * \vec{\mathbf{e}}_1",
)

# %% [markdown]
# Rejecting $\vec{\mathbf{x}}$ from $\vec{\mathbf{e}}_1$ by the construction:

# %%
onto_e_1[1]

# %% [markdown]
# The base case
# $\operatorname{rej}_{\vec{\mathbf{e}}_1}(\vec{\mathbf{x}}) = x_2 * \vec{\mathbf{e}}_2$:

# %%
G.from_real(x_2) * e_2

# %% [markdown]
# They are equal:

# %%
show_equal(
    r"\text{second part}",
    onto_e_1[1],
    G.from_real(x_2) * e_2,
    r"x_2 * \vec{\mathbf{e}}_2",
)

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
# They are equal:

# %%
show_equal(
    r"\text{the projection built here}",
    projection,
    projection_formula,
    r"\text{the formula}",
)

# %% [markdown]
# ### The rejection formula
#
# The construction gave:

# %%
rejection

# %% [markdown]
# The formula
# $(a_1 * x_2 - a_2 * x_1) / (a_1^2 + a_2^2) * R_{\pi/2}(\vec{\mathbf{a}})$:

# %%
rejection_formula: Vector = (
    G.from_real((a_1 * x_2 - a_2 * x_1) / (a_1**2 + a_2**2)) * a.rotate_90_degrees()
).simplified()
rejection_formula

# %% [markdown]
# They are equal:

# %%
show_equal(
    r"\text{the rejection built here}",
    rejection,
    rejection_formula,
    r"\text{the formula}",
)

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
# They are equal:

# %%
show_equal(projection + rejection, x)

# %% [markdown]
# ### Projecting twice changes nothing
#
# The projection, projected onto $\vec{\mathbf{a}}$ again:

# %%
projected_twice: Vector = project_and_reject(a, projection)[0]
projected_twice

# %% [markdown]
# It equals the projection:

# %%
show_equal(
    r"\text{the projection, projected again}",
    projected_twice,
    projection,
    r"\text{the projection}",
)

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
# It equals the construction's:

# %%
show_equal(
    r"\text{the projection built here}",
    projection,
    x.projected_onto(a),
    r"\text{gacalc's projection}",
)

# %% [markdown]
# gacalc's rejection:

# %%
x.rejected_away_from(a).simplified()

# %% [markdown]
# It equals the construction's:

# %%
show_equal(
    r"\text{the rejection built here}",
    rejection,
    x.rejected_away_from(a),
    r"\text{gacalc's rejection}",
)
