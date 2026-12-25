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
# # Everything in 2D
#
# Vectors, projection, rejection, rotation, reflection, the geometric product, frames,
# in that order, each built from the ones before it. Every coordinate is a symbol. To
# see other pictures, change the plot values and rerun.

# %%
import sympy

from gacalc.base import Real
from gacalc.epixscene.figures import bootstrap_product as product_figures
from gacalc.epixscene.figures import bootstrap_projection as projection_figures
from gacalc.epixscene.figures import bootstrap_rotation as rotation_figures
from gacalc.epixscene.figures import dual as dual_figures
from gacalc.epixscene.figures import everything_in_2d as figures
from gacalc.epixscene.figures import reflection as reflection_figures
from gacalc.functions import InvertibleFunction, inverse
from gacalc.g2 import Bivector, G, Vector, Versor, e_1, e_2, e_12
from gacalc.nbdisplay import at_values, show_difference, show_mult, values_for
from gacalc.transforms import coordinate_along

# %% [markdown]
# ## Vectors
#
# So many steps along $\vec{\mathbf{e}}_1$, then so many along $\vec{\mathbf{e}}_2$:

# %%
a: Vector = G.symbolic_vector(prefix="a")
a

# %%
b: Vector = G.symbolic_vector(prefix="b")
b

# %%
x: Vector = G.symbolic_vector(prefix="x")
x

# %% [markdown]
# **The plot values.** Change them and rerun; keep any two of
# $\vec{\mathbf{a}}$, $\vec{\mathbf{b}}$ and $\vec{\mathbf{x}}$ off one line.

# %%
values: list[tuple[sympy.Symbol, Real]] = [
    *values_for(a, [2, 1]),
    *values_for(b, [1, 2]),
    *values_for(x, [2, 3]),
]

# %% [markdown]
# Add coordinate by coordinate, tip to tail:

# %%
a + b

# %%
figures.tip_to_tail(a=a, b=b, values=values)

# %% [markdown]
# Scale every coordinate:

# %%
2 * a

# %% [markdown]
# Length, by Pythagoras:

# %%
a.magnitude()

# %% [markdown]
# ## Project onto $\vec{\mathbf{e}}_1$, reject from $\vec{\mathbf{e}}_1$
#
# Keep the first coordinate:


# %%
def project_onto_e_1(x: Vector) -> Vector:
    return G.from_real(x.coefficient(e_1)) * e_1


project_onto_e_1(x)

# %% [markdown]
# Take the projection away, and keep the rest:


# %%
def reject_from_e_1(x: Vector) -> Vector:
    return x - project_onto_e_1(x)


reject_from_e_1(x)

# %%
figures.split(
    x=x,
    onto=1 * e_1,
    projection=project_onto_e_1(x),
    name=r"\vec{\mathbf{e}}_1",
    values=values,
)

# %% [markdown]
# ## Project onto $\vec{\mathbf{e}}_2$, reject from $\vec{\mathbf{e}}_2$
#
# The same two parts, with the names exchanged. The projection:


# %%
def project_onto_e_2(x: Vector) -> Vector:
    return reject_from_e_1(x)


project_onto_e_2(x)

# %% [markdown]
# and the rejection:


# %%
def reject_from_e_2(x: Vector) -> Vector:
    return project_onto_e_1(x)


reject_from_e_2(x)

# %%
figures.split(
    x=x,
    onto=1 * e_2,
    projection=project_onto_e_2(x),
    name=r"\vec{\mathbf{e}}_2",
    values=values,
)

# %% [markdown]
# The two parts always add back to $\vec{\mathbf{x}}$:

# %%
project_onto_e_2(x) + reject_from_e_2(x)

# %% [markdown]
# ## The quarter turn
#
# A projection is a number times the vector it lies along. That number is the
# coordinate:


# %%
def coordinate_1(x: Vector) -> Real:
    return coordinate_along(project_onto_e_1(x), along=e_1)


coordinate_1(x)


# %%
def coordinate_2(x: Vector) -> Real:
    return coordinate_along(project_onto_e_2(x), along=e_2)


coordinate_2(x)

# %% [markdown]
# $R_{\pi/2}$ takes $\vec{\mathbf{e}}_1$ to
# $\vec{\mathbf{e}}_2$, and $\vec{\mathbf{e}}_2$ to $-\vec{\mathbf{e}}_1$, so each
# projection turns onto the other axis:


# %%
def quarter_turn(x: Vector) -> Vector:
    return G.from_real(coordinate_1(x)) * e_2 - G.from_real(coordinate_2(x)) * e_1


quarter_turn(x)

# %%
rotation_figures.quarter(x=x, quarter_turn=quarter_turn(x), values=values)

# %% [markdown]
# Twice is a half turn:

# %%
quarter_turn(quarter_turn(x))

# %% [markdown]
# ## Rotate from $\vec{\mathbf{e}}_1$ to $\vec{\mathbf{a}}$
#
# $\vec{\mathbf{e}}_1$ goes to $\vec{\mathbf{a}} /
# |\vec{\mathbf{a}}|$, $\vec{\mathbf{e}}_2$ goes to that vector's quarter turn, and
# $\vec{\mathbf{x}}$ keeps its coordinates on the turned axes. To turn back, use
# $\vec{\mathbf{a}}$ with its second coordinate negated.


# %%
def rotation_from_e_1(a: Vector) -> InvertibleFunction[Vector]:
    def turn(to: Vector, x: Vector) -> Vector:
        return (
            G.from_real(coordinate_1(x) / to.magnitude()) * to
            + G.from_real(coordinate_2(x) / to.magnitude()) * quarter_turn(to)
        ).simplified()

    a_negated: Vector = project_onto_e_1(a) - reject_from_e_1(a)
    return InvertibleFunction(
        func=lambda x: turn(to=a, x=x),
        latex_repr=r"R_{\vec{\mathbf{e}}_1}^{\vec{\mathbf{a}}}",
        inverse=lambda x: turn(to=a_negated, x=x),
        latex_repr_inv=r"(R_{\vec{\mathbf{e}}_1}^{\vec{\mathbf{a}}})^{-1}",
    )


rotation_from_e_1(a)(x)

# %%
figures.rotation_from_e_1(a=a, x=x, y=rotation_from_e_1(a)(x), values=values)

# %% [markdown]
# Turning back lays $\vec{\mathbf{a}}$ on the $\vec{\mathbf{e}}_1$ axis, at its own
# length:

# %%
inverse(rotation_from_e_1(a))(a)

# %% [markdown]
# ## Rotate from $\vec{\mathbf{a}}$ to $\vec{\mathbf{b}}$
#
# $\vec{\mathbf{a}}$ to $\vec{\mathbf{e}}_1$, then
# $\vec{\mathbf{e}}_1$ to $\vec{\mathbf{b}}$:
#
# $$R_{\vec{\mathbf{a}}}^{\vec{\mathbf{b}}} = R_{\vec{\mathbf{e}}_1}^{\vec{\mathbf{b}}} \circ (R_{\vec{\mathbf{e}}_1}^{\vec{\mathbf{a}}})^{-1}$$


# %%
def rotation_from_to(a: Vector, b: Vector) -> InvertibleFunction[Vector]:
    return rotation_from_e_1(b) @ inverse(rotation_from_e_1(a))


rotated: Vector = rotation_from_to(a, b)(x).simplified()
rotated

# %%
figures.rotation_from_a_to_b(a=a, b=b, x=x, y=rotated, values=values)

# %% [markdown]
# $\vec{\mathbf{a}}$ lands on $\vec{\mathbf{b}}$'s direction and keeps its own length:

# %%
rotation_from_to(a, b)(a).simplified()

# %% [markdown]
# ## Project onto $\vec{\mathbf{a}}$, reject from $\vec{\mathbf{a}}$
#
# Turn $\vec{\mathbf{a}}$ to $\vec{\mathbf{e}}_1$, project there, turn back.
# $\vec{\mathbf{x}}$ in the turned picture is $\vec{\mathbf{x}}'$:

# %%
x_turned: Vector = inverse(rotation_from_e_1(a))(x)
x_turned

# %%
projection_figures.rotated(
    a=a,
    x=x,
    a_rotated=inverse(rotation_from_e_1(a))(a),
    x_rotated=x_turned,
    values=values,
)

# %% [markdown]
# Project onto $\vec{\mathbf{e}}_1$ there:

# %%
projection_figures.base(
    a_rotated=inverse(rotation_from_e_1(a))(a),
    x_rotated=x_turned,
    along=project_onto_e_1(x_turned),
    values=values,
)

# %% [markdown]
# Turn back. The projection:


# %%
def project(onto: Vector, x: Vector) -> Vector:
    R: InvertibleFunction[Vector] = rotation_from_e_1(onto)
    return R(project_onto_e_1(inverse(R)(x)))


project(onto=a, x=x)

# %% [markdown]
# and the rejection:


# %%
def reject(away_from: Vector, x: Vector) -> Vector:
    R: InvertibleFunction[Vector] = rotation_from_e_1(away_from)
    return R(reject_from_e_1(inverse(R)(x)))


reject(away_from=a, x=x)

# %%
figures.split(
    x=x,
    onto=a,
    projection=project(onto=a, x=x),
    name=r"\vec{\mathbf{a}}",
    values=values,
)

# %% [markdown]
# They add back to $\vec{\mathbf{x}}$:

# %%
(project(onto=a, x=x) + reject(away_from=a, x=x)).simplified()

# %% [markdown]
# ## Reflect across $\vec{\mathbf{a}}$
#
# Keep the projection, flip the rejection:


# %%
def reflect(across: Vector, x: Vector) -> Vector:
    return (project(onto=across, x=x) - reject(away_from=across, x=x)).simplified()


reflect(across=a, x=x)

# %%
reflection_figures.parts(
    x=x,
    a=a,
    projection=project(onto=a, x=x),
    reflection=reflect(across=a, x=x),
    values=values,
)

# %% [markdown]
# ## The geometric product
#
# Measure $\vec{\mathbf{b}}$ against $\vec{\mathbf{a}}$: turned with
# $\vec{\mathbf{a}}$ to $\vec{\mathbf{e}}_1$, it reaches $b'_1$ along $\vec{\mathbf{a}}$
# and $b'_2$ across.

# %%
b_turned: Vector = inverse(rotation_from_e_1(a))(b)
b_turned

# %%
product_figures.product(a=a, b=b, foot=project(onto=a, x=b), values=values)

# %% [markdown]
# Keep both numbers, times
# $|\vec{\mathbf{a}}|$, and mark the one across with $\vec{\mathbf{e}}_1 *
# \vec{\mathbf{e}}_2$:
#
# $$\vec{\mathbf{a}} * \vec{\mathbf{b}} = |\vec{\mathbf{a}}| * (b'_1 + b'_2 * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2)$$

# %%
product: Versor = (
    G.from_real(a.magnitude())
    * (
        G.from_real(coordinate_1(b_turned))
        + G.from_real(coordinate_2(b_turned)) * (e_1 * e_2)
    )
).simplified()
product

# %% [markdown]
# The plain number is the **dot**, $\vec{\mathbf{a}} \cdot \vec{\mathbf{b}}$. It is $0$
# when the two are perpendicular:

# %%
a.dot(b)

# %% [markdown]
# The rest is the **wedge**, $\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}$, the signed
# area. It is $0$ when the two are parallel:

# %%
a ^ b

# %% [markdown]
# ## The rules for $\vec{\mathbf{e}}_1$ and $\vec{\mathbf{e}}_2$
#
# Put $\vec{\mathbf{e}}_1$ and $\vec{\mathbf{e}}_2$ into that definition. A unit vector
# times itself is $1$:

# %%
e_1 * e_1

# %%
e_2 * e_2

# %% [markdown]
# Along $\vec{\mathbf{e}}_2$, $\vec{\mathbf{e}}_1$ reaches
# $0$; across, measured along $\vec{\mathbf{e}}_2$'s quarter turn
# $-\vec{\mathbf{e}}_1$, it reaches $-1$. So swapping flips the sign:

# %%
e_2 * e_1

# %% [markdown]
# Multiply every term by every term, and those rules give the same product. At the plot
# values:

# %%
show_mult(at_values(a, values), at_values(b, values))

# %% [markdown]
# With symbols:

# %%
show_mult(a, b)

# %% [markdown]
# Its difference from the product built above:

# %%
show_difference(product, a * b)

# %% [markdown]
# Distributing also says how to multiply more than two vectors, and grouping does not
# matter:

# %%
show_difference((x * a) * b, x * (a * b))

# %% [markdown]
# $\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2$ on the right is the quarter turn:

# %%
x * (e_1 * e_2)

# %% [markdown]
# so it squares to $-1$:

# %%
(e_1 * e_2) * (e_1 * e_2)

# %% [markdown]
# A vector times itself is its length squared:

# %%
a * a

# %% [markdown]
# so a vector has an inverse, $\vec{\mathbf{a}} / |\vec{\mathbf{a}}|^2$:

# %%
a.inverse()

# %% [markdown]
# ## The same operations, as products
#
# Projection, $(\vec{\mathbf{x}} \cdot \vec{\mathbf{a}}) * \vec{\mathbf{a}}^{-1}$:

# %%
projection: Vector = (x.dot(a) * a.inverse()).simplified()
projection

# %% [markdown]
# minus the one from rotating:

# %%
show_difference(projection, project(onto=a, x=x))

# %% [markdown]
# Rejection, $(\vec{\mathbf{x}} \wedge \vec{\mathbf{a}}) * \vec{\mathbf{a}}^{-1}$:

# %%
rejection: Vector = ((x ^ a) * a.inverse()).simplified()
rejection

# %% [markdown]
# minus the one from rotating:

# %%
show_difference(rejection, reject(away_from=a, x=x))

# %% [markdown]
# Reflection, $\vec{\mathbf{a}} * \vec{\mathbf{x}} * \vec{\mathbf{a}}^{-1}$:

# %%
reflection: Vector = (a * x * a.inverse()).simplified()
reflection

# %% [markdown]
# minus the one from rotating:

# %%
show_difference(reflection, reflect(across=a, x=x))

# %% [markdown]
# Rotation from $\vec{\mathbf{a}}$ to $\vec{\mathbf{b}}$,
# $\vec{\mathbf{x}} * \vec{\mathbf{a}} * \vec{\mathbf{b}} / (|\vec{\mathbf{a}}| * |\vec{\mathbf{b}}|)$:

# %%
rotation: Vector = (
    G.from_real(1 / (a.magnitude() * b.magnitude())) * (x * (a * b))
).simplified()
rotation

# %% [markdown]
# minus the one through $\vec{\mathbf{e}}_1$:

# %%
show_difference(rotation, rotated)

# %% [markdown]
# ## A frame
#
# Two vectors that are not parallel, $\vec{\mathbf{a}} \wedge \vec{\mathbf{b}} \neq 0$,
# rule their own graph paper:

# %%
figures.frame(a=a, b=b, values=values)

# %% [markdown]
# One cell's signed area:

# %%
at_values(a ^ b, values)

# %% [markdown]
# ## Making the frame perpendicular
#
# Keep $\vec{\mathbf{a}}$ and replace $\vec{\mathbf{b}}$. **Subtract the projection:**

# %%
by_subtracting: Vector = (b - project(onto=a, x=b)).simplified()
by_subtracting

# %% [markdown]
# **Rotate to $\vec{\mathbf{e}}_1$, drop the first coordinate, rotate back:**

# %%
by_rotating: Vector = reject(away_from=a, x=b)
by_rotating

# %% [markdown]
# The same vector:

# %%
show_difference(by_subtracting, by_rotating)

# %% [markdown]
# **Divide the area by $\vec{\mathbf{a}}$**, $\vec{\mathbf{a}}^{-1} * (\vec{\mathbf{a}}
# \wedge \vec{\mathbf{b}})$:

# %%
by_dividing: Vector = (a.inverse() * (a ^ b)).simplified()
by_dividing

# %% [markdown]
# The same vector:

# %%
show_difference(by_subtracting, by_dividing)

# %% [markdown]
# **Multiply the area by $\vec{\mathbf{a}}$** (Hestenes), $\vec{\mathbf{a}} *
# (\vec{\mathbf{a}} \wedge \vec{\mathbf{b}})$: no division, and $|\vec{\mathbf{a}}|^2$
# times longer:

# %%
by_multiplying: Vector = (a * (a ^ b)).simplified()
by_multiplying

# %% [markdown]
# **Quarter turn $\vec{\mathbf{a}}$:** the same line, but $\vec{\mathbf{b}}$'s side and
# length are lost:

# %%
quarter_turn(a)

# %% [markdown]
# All of them on one line:

# %%
figures.orthogonal_to_a(
    a=a,
    b=b,
    rejection=by_subtracting,
    scaled=by_multiplying,
    quarter_turn=quarter_turn(a),
    values=values,
)

# %% [markdown]
# **Keep $\vec{\mathbf{b}}$ instead**, and the pair is a different one:

# %%
figures.keep_either(
    a=a,
    b=b,
    b_rejection=by_subtracting,
    a_rejection=reject(away_from=b, x=a),
    values=values,
)

# %% [markdown]
# Either way the area is unchanged, now base times height:

# %%
show_difference(a ^ by_subtracting, a ^ b)

# %% [markdown]
# ## Coordinates in a frame
#
# Find $s$ and $t$ in $\vec{\mathbf{x}} = s * \vec{\mathbf{a}} + t * \vec{\mathbf{b}}$.
# Wedge both sides with $\vec{\mathbf{a}}$, and $\vec{\mathbf{a}} \wedge
# \vec{\mathbf{a}} = 0$ leaves only $t$, one area divided by another:


# %%
def ratio(numerator: Bivector, denominator: Bivector) -> Real:
    return sympy.simplify(
        sympy.sympify((numerator * denominator.inverse()).scalar_part())
    )


t: Real = ratio(a ^ x, a ^ b)
t

# %% [markdown]
# Take $t * \vec{\mathbf{b}}$ away, and what is left lies along $\vec{\mathbf{a}}$:

# %%
along_a: Vector = (x - G.from_real(t) * b).simplified()
along_a

# %% [markdown]
# so $s$ is that divided by $\vec{\mathbf{a}}$:

# %%
s: Real = sympy.simplify(sympy.sympify(coordinate_along(along_a, along=a)))
s

# %%
figures.coordinates(a=a, b=b, x=x, along_a=along_a, values=values)

# %% [markdown]
# At the plot values, $s$ and $t$:

# %%
at_values(s, values)

# %%
at_values(t, values)

# %% [markdown]
# Rebuilt from them, minus $\vec{\mathbf{x}}$:

# %%
show_difference(G.from_real(s) * a + G.from_real(t) * b, x)

# %% [markdown]
# ## The dual
#
# $I = \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2$ is the unit of area, and the dual of
# $\vec{\mathbf{a}}$ is $\vec{\mathbf{a}} * I^{-1}$:

# %%
I_inverse: Bivector = e_12.inverse()
a_dual: Vector = a * I_inverse
a_dual

# %% [markdown]
# **It is perpendicular to $\vec{\mathbf{a}}$.** The cosine of the angle between them is
#
# $$\cos(\theta) = \frac{\vec{\mathbf{a}} \cdot (\vec{\mathbf{a}} * I^{-1})}{|\vec{\mathbf{a}}| * |\vec{\mathbf{a}} * I^{-1}|}$$
#
# and the dot product is the grade 0 part of the geometric product,
# $\langle \vec{\mathbf{a}} * (\vec{\mathbf{a}} * I^{-1}) \rangle_0$. Regroup, by
# associativity:
#
# $$\vec{\mathbf{a}} * (\vec{\mathbf{a}} * I^{-1}) = (\vec{\mathbf{a}} * \vec{\mathbf{a}}) * I^{-1} = |\vec{\mathbf{a}}|^2 * I^{-1}$$
#
# The left side:

# %%
(a * a_dual).simplified()

# %% [markdown]
# The right side:

# %%
(G.from_real(a.magnitude_squared()) * I_inverse).simplified()

# %% [markdown]
# Their difference:

# %%
show_difference(a * a_dual, G.from_real(a.magnitude_squared()) * I_inverse)

# %% [markdown]
# A number times $I^{-1}$ is all area, so its grade 0 part is $0$:

# %%
(a * a_dual).r_vector_part(0)

# %% [markdown]
# The top of the fraction is $0$ and the bottom, $|\vec{\mathbf{a}}| *
# |\vec{\mathbf{a}}|$, is not:

# %%
cos_theta: Real = a.dot(a_dual).scalar_part() / (a.magnitude() * a_dual.magnitude())
cos_theta

# %% [markdown]
# so $\cos(\theta) = 0$: a right angle.

# %%
dual_figures.dual(a=a, a_dual=a_dual, values=values)
