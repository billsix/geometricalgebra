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
# # Step 3, rotation from projection — worked example
#
# Companion to *Step 3: Rotation from One Vector to Another, from Projection*. There are
# three vectors: $\vec{\mathbf{a}}$, $\vec{\mathbf{b}}$, and a $\vec{\mathbf{x}}$ to
# rotate, every coordinate a symbol, so each result is a formula for all vectors. One
# right triangle is drawn twice. The first measures $\vec{\mathbf{b}}$ against
# $\vec{\mathbf{a}}$ (Step 2) and gives the cosine and sine of the angle from
# $\vec{\mathbf{a}}$ to $\vec{\mathbf{b}}$. The second is the same triangle on
# $\vec{\mathbf{x}}$, and its hypotenuse is the rotated $\vec{\mathbf{y}}$. Numbers
# appear only to draw the figures; change them and rerun. Each check is a chain of
# equalities from one side to the other.

# %%
import sympy

from gacalc.base import MultiVectorFn, Real
from gacalc.epixscene.figures import bootstrap_rotation_from_projection as figures
from gacalc.g2 import G, Vector, e_1, e_2
from gacalc.nbdisplay import (
    at_values,
    show_equal,
    values_for,
)
from gacalc.transforms import projection_rotation

# %% [markdown]
# ## The vectors
#
# $\vec{\mathbf{a}}$, $\vec{\mathbf{b}}$ and $\vec{\mathbf{x}}$, every coordinate a
# symbol:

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
# and $\vec{\mathbf{x}}$:

# %%
x: Vector = G.symbolic_vector(prefix="x")
x

# %% [markdown]
# The values used to draw the figures. Change them and rerun. $\vec{\mathbf{x}}$ is
# drawn outside the angle from $\vec{\mathbf{a}}$ to $\vec{\mathbf{b}}$, so the two
# triangles don't overlap.

# %%
values: list[tuple[sympy.Symbol, Real]] = [
    (a_1, 2),
    (a_2, 1),
    (b_1, 1),
    (b_2, 2),
    *values_for(x, [-1, 2]),
]


# %% [markdown]
# ## The first triangle: $\vec{\mathbf{b}}$ measured against $\vec{\mathbf{a}}$
#
# Step 2 puts $\vec{\mathbf{b}}$ where $\vec{\mathbf{a}}$ lies along
# $\vec{\mathbf{e}}_1$: Step 1's rotation by $-\theta_{\vec{\mathbf{a}}}$, with
# $\theta_{\vec{\mathbf{a}}} = \operatorname{atan2}(a_2, a_1)$ the angle of
# $\vec{\mathbf{a}}$, carries $\vec{\mathbf{b}}$ to $(b'_1, b'_2)$, the signed lengths
# of $\vec{\mathbf{b}}$'s projection onto $\vec{\mathbf{a}}$ and of its rejection.


# %%
def natural_basis(onto: Vector, x: Vector) -> Vector:
    """``v`` with ``onto`` rotated onto ``e_1`` (Step 2): rotated by minus the angle of
    ``onto``."""
    return x.rotate(-sympy.atan2(onto.coefficient(e_2), onto.coefficient(e_1)))


# %% [markdown]
# $\vec{\mathbf{b}}$ with $\vec{\mathbf{a}}$ rotated onto $\vec{\mathbf{e}}_1$:

# %%
measured: Vector = natural_basis(a, b).simplified()
measured

# %% [markdown]
# Divided by $|\vec{\mathbf{b}}|$, its coordinates are the cosine and sine of the angle
# $\theta$ from $\vec{\mathbf{a}}$ to $\vec{\mathbf{b}}$, and the angle itself is never
# computed. The cosine:

# %%
cos: Real = sympy.simplify(sympy.sympify(measured.coefficient(e_1) / b.magnitude()))
cos

# %% [markdown]
# the sine:

# %%
sin: Real = sympy.simplify(sympy.sympify(measured.coefficient(e_2) / b.magnitude()))
sin

# %% [markdown]
# At the plot values, the cosine:

# %%
at_values(cos, values)

# %% [markdown]
# and the sine:

# %%
at_values(sin, values)

# %% [markdown]
# Drawn at the plot values:

# %%
figures.first(
    a=a,
    b=b,
    foot=(G.from_real(measured.coefficient(e_1)) * e_1).rotate(
        sympy.atan2(a_2, a_1),
    ),
    values=values,
)

# %% [markdown]
# ## The second triangle: the same angle on $\vec{\mathbf{x}}$
#
# $\vec{\mathbf{y}} = \cos(\theta) * \vec{\mathbf{x}} + \sin(\theta) * R_{\pi/2}(\vec{\mathbf{x}})$:
# the cosine part along $\vec{\mathbf{x}}$, the sine part across it. This step builds
# the rotation out of the cosine and sine the first triangle measured, without computing
# $\theta$, so it writes the blend out rather than calling `Vector.rotate`, which takes
# an angle. $\vec{\mathbf{b}}$ has no part in this triangle; only the angle carries
# over. The cosine part:

# %%
cos_part: Vector = G.from_real(cos) * x
cos_part

# %% [markdown]
# the sine part:

# %%
sin_part: Vector = G.from_real(sin) * x.rotate_90_degrees()
sin_part

# %% [markdown]
# and $\vec{\mathbf{y}}$, their sum:

# %%
rotated: Vector = (cos_part + sin_part).simplified()
rotated

# %% [markdown]
# At the plot values:

# %%
at_values(rotated, values)

# %% [markdown]
# Drawn at the plot values:

# %%
figures.second(x=x, cos_part=cos_part, rotated=rotated, values=values)

# %% [markdown]
# ## Checks, for all vectors
#
# Some checks run the construction on other vectors, so here it is as one function,
# the two triangles above in order.


# %%
def rotation_by_projection(a: Vector, b: Vector, x: Vector) -> Vector:
    """The two triangles: ``b`` measured against ``a`` gives the cosine and sine, and
    the same angle is applied to ``v``."""
    measured: Vector = natural_basis(a, b)
    cos: Real = measured.coefficient(e_1) / b.magnitude()
    sin: Real = measured.coefficient(e_2) / b.magnitude()
    return (
        G.from_real(cos) * x + G.from_real(sin) * x.rotate_90_degrees()
    ).simplified()


# %% [markdown]
# ### The cosine and sine in coordinates
#
# The cosine was:

# %%
cos

# %% [markdown]
# The formula $(a_1 * b_1 + a_2 * b_2) / (|\vec{\mathbf{a}}| * |\vec{\mathbf{b}}|)$:

# %%
cos_formula: Real = (a_1 * b_1 + a_2 * b_2) / (a.magnitude() * b.magnitude())
cos_formula

# %% [markdown]
# They are equal:

# %%
show_equal(r"\cos(\theta)", cos, cos_formula, r"\text{the formula for it}")

# %% [markdown]
# The sine was:

# %%
sin

# %% [markdown]
# The formula $(a_1 * b_2 - a_2 * b_1) / (|\vec{\mathbf{a}}| * |\vec{\mathbf{b}}|)$:

# %%
sin_formula: Real = (a_1 * b_2 - a_2 * b_1) / (a.magnitude() * b.magnitude())
sin_formula

# %% [markdown]
# They are equal:

# %%
show_equal(r"\sin(\theta)", sin, sin_formula, r"\text{the formula for it}")

# %% [markdown]
# ### They are a unit pair
#
# $\cos(\theta)^2 + \sin(\theta)^2$:

# %%
sympy.simplify(sympy.sympify(cos**2 + sin**2))

# %% [markdown]
# It equals $1$:

# %%
show_equal(cos**2 + sin**2, 1)

# %% [markdown]
# ### The second triangle's legs are perpendicular
#
# The dot product of the cosine part and the sine part is $0$:

# %%
sympy.simplify(sympy.sympify(cos_part.dot(sin_part).scalar_part()))

# %% [markdown]
# ### It is the composition $(R_{\vec{\mathbf{b}}}^{\vec{\mathbf{e}}_1})^{-1} \circ R_{\vec{\mathbf{a}}}^{\vec{\mathbf{e}}_1}$
#
# Rotate $\vec{\mathbf{a}}$ onto $\vec{\mathbf{e}}_1$, then $\vec{\mathbf{e}}_1$ onto
# $\vec{\mathbf{b}}$: Step 1's rotation by $+\theta_{\vec{\mathbf{b}}}$, with
# $\theta_{\vec{\mathbf{b}}}$ the angle of $\vec{\mathbf{b}}$:

# %%
composed: Vector = natural_basis(a, x).rotate(sympy.atan2(b_2, b_1)).simplified()
composed

# %% [markdown]
# $\vec{\mathbf{y}}$ was:

# %%
rotated

# %% [markdown]
# They are equal:

# %%
show_equal(rotated, composed)

# %% [markdown]
# ### It keeps length
#
# $|\vec{\mathbf{y}}|^2$:

# %%
sympy.simplify(sympy.sympify(rotated.magnitude_squared()))

# %% [markdown]
# $|\vec{\mathbf{x}}|^2$:

# %%
x.magnitude_squared()

# %% [markdown]
# The two are equal: the rotation keeps the length.

# %% [markdown]
# ### It carries sums to sums
#
# A second vector $\vec{\mathbf{w}}$:

# %%
w: Vector = G.symbolic_vector(prefix="w")
w

# %% [markdown]
# The sum, rotated:

# %%
rotated_sum: Vector = rotation_by_projection(a, b, x + w)
rotated_sum

# %% [markdown]
# The sum of the rotated vectors:

# %%
sum_of_rotated: Vector = (rotated + rotation_by_projection(a, b, w)).simplified()
sum_of_rotated

# %% [markdown]
# The two are equal, so the rotation of a sum is the sum of the rotations.

# %% [markdown]
# ### and scalar multiples to scalar multiples
#
# $k * \vec{\mathbf{x}}$, rotated:

# %%
k: sympy.Symbol = sympy.Symbol("k", real=True)
rotated_multiple: Vector = rotation_by_projection(a, b, G.from_real(k) * x)
rotated_multiple

# %% [markdown]
# $k * \vec{\mathbf{y}}$:

# %%
(G.from_real(k) * rotated).simplified()

# %% [markdown]
# The two are equal, so the rotation of a multiple is the multiple of the rotation.

# %% [markdown]
# ### Only directions matter
#
# Rescaling $\vec{\mathbf{a}}$ and $\vec{\mathbf{b}}$ by positive numbers $p$ and $q$:

# %%
p: sympy.Symbol
q: sympy.Symbol
p, q = sympy.symbols("p q", positive=True)
rescaled: Vector = rotation_by_projection(G.from_real(p) * a, G.from_real(q) * b, x)
rescaled

# %% [markdown]
# It equals $\vec{\mathbf{y}}$:

# %%
show_equal(r"\text{from the rescaled vectors}", rescaled, rotated, r"\vec{\mathbf{y}}")

# %% [markdown]
# ### It carries $\vec{\mathbf{a}}$'s direction onto $\vec{\mathbf{b}}$'s
#
# $\vec{\mathbf{a}}$'s direction, rotated:

# %%
a_direction_rotated: Vector = rotation_by_projection(a, b, a.normalize())
a_direction_rotated

# %% [markdown]
# $\vec{\mathbf{b}}$'s direction:

# %%
b.normalize().simplified()

# %% [markdown]
# They are equal:

# %%
show_equal(
    r"R_{\vec{\mathbf{a}}}^{\vec{\mathbf{b}}}(\hat{\mathbf{a}})",
    a_direction_rotated,
    b.normalize(),
    r"\hat{\mathbf{b}}",
)

# %% [markdown]
# ### gacalc agrees
#
# gacalc's `projection_rotation`, applied to $\vec{\mathbf{x}}$:

# %%
turn: MultiVectorFn = projection_rotation(from_vector=a, to_vector=b)
turn(x).simplified()

# %% [markdown]
# It equals $\vec{\mathbf{y}}$:

# %%
show_equal(turn(x), rotated)
