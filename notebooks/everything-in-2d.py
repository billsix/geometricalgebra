# ---
# jupyter:
#   jupytext:
#     text_representation:
#       extension: .py
#       format_name: percent
#       format_version: '1.3'
#       jupytext_version: 1.19.8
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
# # Everything in 2D
#
# Every step of 2D, each built from the ones before it. A claim is in bold. Under it are
# its picture, **Why** it holds, and a **Check**: a chain of equalities from one side to
# the other, with symbols for the coordinates. To see other pictures, change the plot
# values and rerun.
#
# 1. Vectors: add, subtract, scale, length; points, segments, midpoints, triangles;
#    translating the plane
# 2. Functions along $\vec{\mathbf{e}}_1$: m * x + b, temperatures, time and
#    distance
# 3. Project onto $\vec{\mathbf{e}}_1$ and $\vec{\mathbf{e}}_2$, and reject from them
# 4. The quarter turn; plotting a table; the perpendicular bisector
# 5. Rotate from $\vec{\mathbf{e}}_1$ to $\vec{\mathbf{a}}$
# 6. Rotate by an angle; turn and slide, read two ways
# 7. Rotate from $\vec{\mathbf{a}}$ to $\vec{\mathbf{b}}$
# 8. Project onto $\vec{\mathbf{a}}$, reject from $\vec{\mathbf{a}}$
# 9. Reflect across $\vec{\mathbf{a}}$
# 10. The geometric product, its dot and its wedge; the angle; a triangle's area
# 11. The rules for $\vec{\mathbf{e}}_1$ and $\vec{\mathbf{e}}_2$, and more than two
#     factors; general elements, grades, the reverse, the size, the inverse
# 12. From Hestenes' definitions to coordinates
# 13. The same operations, as products; the exponential and rotors
# 14. A frame, and making it perpendicular
# 15. QR, matrices, and what a linear map does to areas
# 16. The dual
# 17. The reciprocal frame
# 18. The frame's inverse, four ways
# 19. The algebra, in one place: its rules, its laws, and its kinds of element
#
# The code names the kind of each value it binds: `Vector`, `Bivector`, `Versor`. The
# last section says what each kind is.
#
# **Taken as known:** arithmetic; Pythagoras and its converse; the sine and cosine of
# any angle, read from a circle; and that two triangles with the same three side lengths
# have the same angles, and so do two with the same two sides and the same angle
# between them.

# %%
# twin: GacalcProofs.rot_eq_blend
# twin: GacalcProofs.G2.coord1_of_perp
# twin: GacalcProofs.G2.coord2_of_perp
# twin: GacalcProofs.G2.recip1_eq_normal_div
# twin: GacalcProofs.G2.recip2_eq_normal_div
# twin: GacalcProofs.G2.peelLast_eq_coordinate
# twin: GacalcProofs.G2.peelFirst_eq_coordinate
# twin: GacalcProofs.G2.invReciprocal_frameMap
# twin: GacalcProofs.G2.frameMap_invReciprocal
# twin: GacalcProofs.G2.invPeel_frameMap
# twin: GacalcProofs.G2.frameMap_invPeel
# twin: GacalcProofs.G2.invReciprocal_eq_invPeel
# twin: GacalcProofs.G2.projectNB_eq_project
# twin: GacalcProofs.G2.magnitudeSquared_eq_project_add_reject
# twin: GacalcProofs.G2.reflect_twice
# twin: GacalcProofs.G2.reflect_eq
# twin: GacalcProofs.G2.mul_add
# twin: GacalcProofs.G2.mul_assoc
# twin: GacalcProofs.G2.reflect_eq_sandwich
# twin: GacalcProofs.G2.hestenes_inverse_second
# twin: GacalcProofs.G2.hestenes_second
# twin: GacalcProofs.G2.magnitudeSquared_dual_of_isVector
# twin: GacalcProofs.G2.dual_perp_dot
from collections.abc import Callable

import sympy

from gacalc import naturalbasis
from gacalc.base import Real, set_basis_names
from gacalc.epixscene.figures import bootstrap_product as product_figures
from gacalc.epixscene.figures import bootstrap_projection as projection_figures
from gacalc.epixscene.figures import (
    bootstrap_projection_from_product as projection_product_figures,
)
from gacalc.epixscene.figures import bootstrap_rotation as blend_figures
from gacalc.epixscene.figures import bootstrap_rotation_from_product as rotor_figures
from gacalc.epixscene.figures import (
    bootstrap_rotation_from_projection as triangle_figures,
)
from gacalc.epixscene.figures import dual as dual_figures
from gacalc.epixscene.figures import everything_in_2d as figures
from gacalc.epixscene.figures import geometric_product as rotor_product_figures
from gacalc.epixscene.figures import geometry_from_vectors as geometry_figures
from gacalc.epixscene.figures import one_dimension as line_figures
from gacalc.epixscene.figures import orthogonal as perpendicular_figures
from gacalc.epixscene.figures import plotting_a_table as table_figures
from gacalc.epixscene.figures import product_from_projection as landed_figures
from gacalc.epixscene.figures import proof_rotate as direction_figures
from gacalc.epixscene.figures import proof_rotate_from_a_to_b as from_to_figures
from gacalc.epixscene.figures import reference_dot_product as dot_figures
from gacalc.epixscene.figures import reference_inverse as inverse_figures
from gacalc.epixscene.figures import reference_magnitude as length_figures
from gacalc.epixscene.figures import reference_reciprocal_frame as reciprocal_figures
from gacalc.epixscene.figures import reference_rotation as angle_figures
from gacalc.epixscene.figures import reflection as reflection_figures
from gacalc.epixscene.figures import relative_graph_paper as sheet_figures
from gacalc.epixscene.figures import vector_addition as addition_figures
from gacalc.epixscene.figures import vectors_as_number_lines as number_line_figures
from gacalc.frame import Frame, InverseMethod
from gacalc.functions import (
    ROTATION_NAME,
    ComposableFunction,
    InvertibleFunction,
    Linearity,
    compose,
    function_label,
    inverse,
)
from gacalc.g2 import Bivector, G, Vector, Versor, e_1, e_2, e_12
from gacalc.nbdisplay import (
    at_values,
    show,
    show_equal,
    show_mult,
    show_proof,
    values_for,
)
from gacalc.transforms import (
    compose_intermediate_fns,
    coordinate_along,
    plane_rotation,
    projection_rotation,
    scale_non_uniform,
    translate,
    uniform_scale,
    versor_rotation,
)

# %% [markdown]
# ## Vectors
#
# So many steps along $\vec{\mathbf{e}}_1$, then so many along $\vec{\mathbf{e}}_2$:

# %% [markdown]
# **The plot values.** Every picture is drawn from these. Change them and rerun; keep
# any two of $\vec{\mathbf{a}}$, $\vec{\mathbf{b}}$ and $\vec{\mathbf{x}}$ off one line.
# Wherever a step divides by a length or names a direction, $\vec{\mathbf{a}}$ and
# $\vec{\mathbf{b}}$ are not zero. A number $k$ and an angle $\theta$ are for the steps
# that need one.

# %%
a: Vector = G.symbolic_vector(prefix="a")
b: Vector = G.symbolic_vector(prefix="b")
x: Vector = G.symbolic_vector(prefix="x")
k: sympy.Symbol = sympy.Symbol("k", real=True)
theta: sympy.Symbol = sympy.Symbol("theta", real=True)
values: list[tuple[sympy.Symbol, Real]] = [
    *values_for(a, [2, 1]),
    *values_for(b, [1, 2]),
    *values_for(x, [2, 3]),
    (theta, sympy.pi / 3),
]

# %%
a

# %%
figures.one_vector(vector=a, name=r"$\vec{\mathbf{a}}$", values=values)

# %%
b

# %%
figures.one_vector(vector=b, name=r"$\vec{\mathbf{b}}$", values=values)

# %%
x

# %% [markdown]
# **Add coordinate by coordinate, tip to tail.**
#
# **Why** the order and the grouping do not matter: they do not for each coordinate.

# %%
a + b

# %%
figures.tip_to_tail(a=a, b=b, values=values)

# %% [markdown]
# **Subtract coordinate by coordinate.** $\vec{\mathbf{a}} - \vec{\mathbf{b}}$ is what
# added to $\vec{\mathbf{b}}$ gives $\vec{\mathbf{a}}$: the arrow from
# $\vec{\mathbf{b}}$'s tip to $\vec{\mathbf{a}}$'s tip. Its length is the distance
# between the two tips.

# %%
a - b

# %%
figures.difference(a=a, b=b, values=values)

# %% [markdown]
# **Check:** added back to $\vec{\mathbf{b}}$.

# %%
(a - b) + b

# %% [markdown]
# **Scale every coordinate.** $\vec{\mathbf{b}}$ is **parallel** to $\vec{\mathbf{a}}$
# when $\vec{\mathbf{b}} = k * \vec{\mathbf{a}}$ for some number $k$.

# %%
G.from_real(k) * a

# %%
figures.scaled(
    a=a,
    doubled=2 * a,
    halved=G.from_real(sympy.Rational(1, 2)) * a,
    negated=-1 * a,
    values=values,
)

# %% [markdown]
# **The multiples of $\vec{\mathbf{a}}$ are a number line of its own,** one step of it
# being $\vec{\mathbf{a}}$.

# %%
figures.multiples_line(a=a, values=values)

# %% [markdown]
# **Two vectors off one line rule a whole sheet of graph paper.** A point of it is so
# many steps of $\vec{\mathbf{a}}$ and then so many of $\vec{\mathbf{b}}$:
# $\vec{\mathbf{p}} = 2 * \vec{\mathbf{a}} + 1 * \vec{\mathbf{b}}$. The function
# $f(\vec{\mathbf{x}}) = 2 * \vec{\mathbf{x}}$ doubles both counts.
#
# **Why:** scaling a sum scales each of its parts.

# %%
double: InvertibleFunction[Vector] = uniform_scale(m=2)
p: Vector = 2 * a + 1 * b
double(p)

# %%
figures.stretched(a=a, b=b, point=p, image=double(p), values=values)

# %% [markdown]
# **Check:** twice $2$ steps and twice $1$ step.

# %%
show_equal(
    r"f(\vec{\mathbf{p}})",
    double(p),
    4 * a + 2 * b,
    r"4 * \vec{\mathbf{a}} + 2 * \vec{\mathbf{b}}",
)

# %% [markdown]
# **Scaling by $k$ multiplies the length by $|k|$, and
# $k * (\vec{\mathbf{a}} + \vec{\mathbf{b}}) = k * \vec{\mathbf{a}} + k * \vec{\mathbf{b}}$.**
#
# **Why:** $k^2$ factors out under the square root; the second is true of each
# coordinate.
#
# **Check:** the two lengths, squared.

# %%
show_equal((G.from_real(k) * a).magnitude_squared(), k**2 * a.magnitude_squared())

# %% [markdown]
# **Length, by Pythagoras** on the two steps. So $\vec{\mathbf{a}} / |\vec{\mathbf{a}}|$
# has length $1$.

# %%
a.magnitude()

# %%
length_figures.pythagoras(a=a, length_a=a.magnitude(), values=values)

# %% [markdown]
# **Perpendicular.** $\vec{\mathbf{u}}$ and $\vec{\mathbf{v}}$ are perpendicular when
# the triangle of $\vec{\mathbf{u}}$, then $\vec{\mathbf{v}}$, has a right angle, which
# by Pythagoras and its converse is
#
# $$|\vec{\mathbf{u}} + \vec{\mathbf{v}}|^2 = |\vec{\mathbf{u}}|^2 + |\vec{\mathbf{v}}|^2$$
#
# The check used from here on shows that the two sides are equal:


# %%
def show_perpendicular(u: Vector, v: Vector) -> None:
    show_equal(
        r"|\vec{\mathbf{u}} + \vec{\mathbf{v}}|^2",
        (u + v).magnitude_squared(),
        u.magnitude_squared() + v.magnitude_squared(),
        r"|\vec{\mathbf{u}}|^2 + |\vec{\mathbf{v}}|^2",
    )


# %% [markdown]
# **A test for each comes three times.** A test is a computation that is zero exactly
# when the two vectors are parallel, or exactly when they are perpendicular. The first
# is on the $\vec{\mathbf{e}}_1$ axis, in the next section; the second uses the
# projection and the rejection, in "Project onto $\vec{\mathbf{a}}$, reject from
# $\vec{\mathbf{a}}$"; the third is one number, in "The geometric product". The zero
# vector passes both tests against every vector.

# %% [markdown]
# **Subtracting is adding the negative,**
# $\vec{\mathbf{a}} - \vec{\mathbf{b}} = \vec{\mathbf{a}} + (-1 * \vec{\mathbf{b}})$.
#
# **Check:**

# %%
show_equal(
    r"\vec{\mathbf{a}} - \vec{\mathbf{b}}",
    a - b,
    a + (-1 * b),
    r"\vec{\mathbf{a}} + (-1 * \vec{\mathbf{b}})",
)

# %% [markdown]
# **A point is the tip of a vector from the origin. The points on the way from
# $\vec{\mathbf{a}}$ to $\vec{\mathbf{b}}$ are
# $\vec{\mathbf{a}} + \lambda * (\vec{\mathbf{b}} - \vec{\mathbf{a}})$:** start at
# $\vec{\mathbf{a}}$ and go the fraction $\lambda$ of the trip
# $\vec{\mathbf{b}} - \vec{\mathbf{a}}$.

# %%
fraction: sympy.Symbol = sympy.Symbol("lambda", real=True)
on_the_way: Vector = a + G.from_real(fraction) * (b - a)
on_the_way

# %% [markdown]
# At $\lambda = 0$ it is $\vec{\mathbf{a}}$, and at $\lambda = 1$ it is
# $\vec{\mathbf{b}}$. Every $\lambda$ from $0$ to $1$ gives a point between them: the
# **segment**.

# %%
show(at_values(on_the_way, [(fraction, 0)]), at_values(on_the_way, [(fraction, 1)]))

# %% [markdown]
# **The midpoint is half the sum, $\frac{1}{2} * (\vec{\mathbf{a}} + \vec{\mathbf{b}})$,
# and it cuts the segment into two equal trips.**
#
# **Why:** it is the point at $\lambda = \frac{1}{2}$, and
# $\vec{\mathbf{a}} + \frac{1}{2} * (\vec{\mathbf{b}} - \vec{\mathbf{a}})$ is half of
# each.

# %%
midpoint: Vector = (a + b) / 2
midpoint

# %%
geometry_figures.segment(a=a, b=b, m=midpoint, values=values)

# %% [markdown]
# **Check:** the point at $\lambda = \frac{1}{2}$ is the midpoint.

# %%
show_equal(
    r"\text{halfway}",
    at_values(on_the_way, [(fraction, sympy.Rational(1, 2))]),
    midpoint,
    r"\frac{1}{2} * (\vec{\mathbf{a}} + \vec{\mathbf{b}})",
)

# %% [markdown]
# **Check:** the trip to the midpoint is the trip on from it.

# %%
show_equal(
    r"\vec{\mathbf{m}} - \vec{\mathbf{a}}",
    midpoint - a,
    b - midpoint,
    r"\vec{\mathbf{b}} - \vec{\mathbf{m}}",
)

# %% [markdown]
# **Let $\lambda$ run further.** With $\lambda \ge 0$ the same formula is the **ray**
# from $\vec{\mathbf{a}}$ through $\vec{\mathbf{b}}$ (green), with $\lambda \le 0$ the
# opposite ray (blue), and with every $\lambda$ the whole **line**. The points at
# $\lambda = 2$ and $\lambda = -1$:

# %%
show(at_values(on_the_way, [(fraction, 2)]), at_values(on_the_way, [(fraction, -1)]))

# %%
geometry_figures.whole_line(
    a=a, b=b, segment_point=on_the_way, t=fraction, values=values
)

# %% [markdown]
# **A triangle is a closed trip: its three sides, walked in order, add to zero.** Take
# the corners $\vec{\mathbf{a}}$, $\vec{\mathbf{b}}$ and $\vec{\mathbf{x}}$.
#
# **Why:** the first two sides together are the direct trip from $\vec{\mathbf{a}}$ to
# $\vec{\mathbf{x}}$, and the third side is that trip backwards.

# %%
(b - a) + (x - b) + (a - x)

# %% [markdown]
# **The midsegment is parallel to the third side and half as long.** It joins the
# midpoints of the two sides that leave $\vec{\mathbf{a}}$.
#
# **Why:** the two midpoints are $\frac{1}{2} * (\vec{\mathbf{a}} + \vec{\mathbf{b}})$
# and $\frac{1}{2} * (\vec{\mathbf{a}} + \vec{\mathbf{x}})$. Subtract, and
# $\vec{\mathbf{a}}$ cancels.

# %%
midpoint_to_x: Vector = (a + x) / 2
midpoint_to_x - midpoint

# %%
geometry_figures.triangle(
    a=a, b=b, c=x, m_ab=midpoint, m_ac=midpoint_to_x, values=values
)

# %% [markdown]
# **Check:** the midsegment is half the third side.

# %%
show_equal(
    r"\vec{\mathbf{m}}_{ax} - \vec{\mathbf{m}}_{ab}",
    midpoint_to_x - midpoint,
    (x - b) / 2,
    r"\frac{1}{2} * (\vec{\mathbf{x}} - \vec{\mathbf{b}})",
)

# %% [markdown]
# **The diagonals of a parallelogram cut each other in half.** Four corners in order,
# $\vec{\mathbf{a}}$, $\vec{\mathbf{b}}$, $\vec{\mathbf{x}}$, $\vec{\mathbf{d}}$, are a
# parallelogram when the side from $\vec{\mathbf{a}}$ to $\vec{\mathbf{b}}$ and the
# side from $\vec{\mathbf{d}}$ to $\vec{\mathbf{x}}$ are the same trip, which makes
# $\vec{\mathbf{d}} = \vec{\mathbf{a}} + \vec{\mathbf{x}} - \vec{\mathbf{b}}$.
#
# **Why:** then
# $\vec{\mathbf{a}} + \vec{\mathbf{x}} = \vec{\mathbf{b}} + \vec{\mathbf{d}}$, and half
# of each side of that is the midpoint of a diagonal.
#
# **Check:** the two diagonals have the same midpoint.

# %%
fourth_corner: Vector = a + x - b
show_equal(
    r"\frac{1}{2} * (\vec{\mathbf{a}} + \vec{\mathbf{x}})",
    (a + x) / 2,
    (b + fourth_corner) / 2,
    r"\frac{1}{2} * (\vec{\mathbf{b}} + \vec{\mathbf{d}})",
)

# %% [markdown]
# **A point has no number of its own: it has a number on a number line.** The point
# $\lambda * \vec{\mathbf{a}}$ reads $\lambda$ on $\vec{\mathbf{a}}$'s line. On the line
# of $s * \vec{\mathbf{a}}$, whose steps are $s$ times as long, the same point reads
# $\lambda / s$.
#
# **Why:** $\lambda * \vec{\mathbf{a}} = (\lambda / s) * (s * \vec{\mathbf{a}})$.

# %%
step: sympy.Symbol = sympy.Symbol("s", real=True, nonzero=True)
sympy.simplify(
    sympy.sympify(
        coordinate_along(G.from_real(fraction) * a, along=G.from_real(step) * a)
    )
)

# %% [markdown]
# The point $3 * \vec{\mathbf{a}}$, read on $\vec{\mathbf{a}}$'s line (green) and on the
# line of $2 * \vec{\mathbf{a}}$ (blue): $3$ on one, $1.5$ on the other.

# %%
number_line_figures.two_lines(v=a, p=3 * a, values=values)

# %% [markdown]
# **Translate: add the same vector to every point.** $T_{\vec{\mathbf{b}}}$ slides the
# whole sheet of graph paper by $\vec{\mathbf{b}}$.

# %%
slide: InvertibleFunction[Vector] = translate(b=b)
slide(x)

# %%
addition_figures.lattice(b=b, values=values)

# %% [markdown]
# **The slid sheet's origin is at $\vec{\mathbf{b}}$.** A point that is carried along
# keeps its coordinates on the slid sheet: still $x_1$ and $x_2$ steps, counted from the
# sheet's own origin.

# %%
slide(0 * e_1)

# %% [markdown]
# **Sliding back by $-\vec{\mathbf{b}}$ undoes it,** and `slide.at(0.5)` is the sheet
# slid half way.
#
# **Check:** there and back.

# %%
inverse(slide)(slide(x))

# %%
slide.at(0.5)(x)

# %% [markdown]
# ## Functions along $\vec{\mathbf{e}}_1$: m * x + b, temperatures, time and distance
#
# Here the input points along $\vec{\mathbf{e}}_1$ only:
# $\vec{\mathbf{x}} = x_1 * \vec{\mathbf{e}}_1$, one number line. The function is
# $\vec{\mathbf{y}} = m * \vec{\mathbf{x}} + b_1 * \vec{\mathbf{e}}_1$, built from a
# **uniform scale** $S_{m}$ and then a **translate** $T_{b}$, composed right to left.

# %%
m: sympy.Symbol = sympy.Symbol("m", real=True)
b_1: sympy.Symbol = sympy.Symbol("b_1", real=True)
x_1: sympy.Symbol = sympy.Symbol("x_1", real=True)
x_on_line: Vector = G.from_real(x_1) * e_1
shift: Vector = G.from_real(b_1) * e_1
f: InvertibleFunction[Vector] = translate(b=shift) @ uniform_scale(m=m)
f

# %%
f(x_on_line)

# %% [markdown]
# **The inverse undoes the two steps in the other order:** slide back, then shrink.
#
# **Why:** the last step done is the first one to undo.
#
# **Check:** there and back.

# %%
inverse(f)

# %%
inverse(f)(f(x_on_line))

# %% [markdown]
# **A table**, with $m = 2$ and $b_1 = 1$:

# %%
line_values: list[tuple[sympy.Symbol, Real]] = [(m, 2), (b_1, 1)]
inputs: list[int] = list(range(-3, 4))


def output_at(x_value: Real) -> float:
    """The output's coordinate at the input ``x_value``, at ``line_values``."""
    output: Vector = at_values(f(x_on_line), [*line_values, (x_1, x_value)])
    return float(output.coefficient(e_1))


outputs: list[float] = [output_at(x_value) for x_value in inputs]
list(zip(inputs, outputs, strict=True))

# %% [markdown]
# **Every row of the table, on two number lines**, one row under the other: the input on
# the left, its output on the right.

# %%
line_figures.stack(inputs=inputs, output_at=output_at, outputs=outputs)

# %% [markdown]
# **The same function as relative number lines, stacked.** Black is the input's line.
# $S_{m}$ leaves a line with its marks $m$ apart (green), and $T_{b}$ slides that line
# by $b_1$ (blue). Count $2$ on the blue line and look straight down: the output.
#
# **Why:** the mark $x_1$ on the blue line sits at $b_1 + x_1 * m$ on the black one.
#
# **Check:** that position is $f$'s output.

# %%
line_figures.relative(output_at=output_at, values=line_values)

# %%
show_equal(
    r"f(\vec{\mathbf{x}}) \text{ along } \vec{\mathbf{e}}_1",
    f(x_on_line).coefficient(e_1),
    b_1 + x_1 * m,
    r"b_1 + x_1 * m",
)

# %% [markdown]
# **Temperatures.** A temperature is a number on a line, and each unit is another line
# laid over it. From Celsius to Kelvin is a translate. From Fahrenheit to Celsius is a
# translate by $-32$ and then a scale by $5/9$.
#
# These conversions follow the temperature example of *Programming 3D Computer
# Graphics*.

# %%
t: sympy.Symbol = sympy.Symbol("t", real=True)
temperature: Vector = G.from_real(t) * e_1
celsius_to_kelvin: InvertibleFunction[Vector] = translate(
    b=G.from_real(sympy.Rational(27315, 100)) * e_1
)
fahrenheit_to_celsius: InvertibleFunction[Vector] = uniform_scale(
    m=sympy.Rational(5, 9)
) @ translate(b=-32 * e_1)
fahrenheit_to_celsius(temperature)

# %% [markdown]
# **Every other conversion is an inverse or a composition of those two.**

# %%
kelvin_to_celsius: InvertibleFunction[Vector] = inverse(celsius_to_kelvin)
celsius_to_fahrenheit: InvertibleFunction[Vector] = inverse(fahrenheit_to_celsius)
fahrenheit_to_kelvin: InvertibleFunction[Vector] = (
    celsius_to_kelvin @ fahrenheit_to_celsius
)
kelvin_to_fahrenheit: InvertibleFunction[Vector] = inverse(fahrenheit_to_kelvin)
show(
    kelvin_to_celsius(temperature),
    celsius_to_fahrenheit(temperature),
    fahrenheit_to_kelvin(temperature),
    kelvin_to_fahrenheit(temperature),
)

# %% [markdown]
# **One temperature, counted straight across three relative number lines:** Celsius
# (black), Fahrenheit (green), Kelvin (blue). Change the reading and rerun.

# %%
reading: Vector = 40 * e_1
figures.temperatures(
    celsius=float(reading.coefficient(e_1)),
    fahrenheit=float(celsius_to_fahrenheit(reading).coefficient(e_1)),
    kelvin=float(celsius_to_kelvin(reading).coefficient(e_1)),
)

# %% [markdown]
# **Check:** boiling water, in all three.

# %%
boiling: Vector = 100 * e_1
show(celsius_to_fahrenheit(boiling), celsius_to_kelvin(boiling))

# %% [markdown]
# **Time and distance.** Name $\vec{\mathbf{e}}_1$ time and $\vec{\mathbf{e}}_2$
# distance. The names change only what is printed and drawn.

# %%
set_basis_names("time", "distance")
time: Vector = e_1
distance: Vector = e_2

# %% [markdown]
# A distance is $v * t + d_0$: a speed times a time, plus where you started. In
# $m * \vec{\mathbf{x}} + \vec{\mathbf{b}}$ the slope now has to turn a time into a
# distance, so it is not a number: it is $v * \mathrm{time}^{-1} * \mathrm{distance}$,
# and it multiplies **on the right** of the time.
#
# **Why:** $\mathrm{time} * \mathrm{time}^{-1} = 1$, which leaves
# $\mathrm{distance}$.

# %%
v: sympy.Symbol = sympy.Symbol("v", real=True)
d_0: sympy.Symbol = sympy.Symbol("d_0", real=True)
slope: Versor = G.from_real(v) * time.inverse() * distance
start_distance: Vector = G.from_real(d_0) * distance
elapsed: Vector = G.from_real(t) * time
show(elapsed, slope, elapsed * slope + start_distance)

# %% [markdown]
# With a speed of $2$, a start of $1$ and a time of $3$. The distance line is laid over
# the time line, and then the two are drawn at right angles.

# %%
figures.time_distance_lines(speed=2, start=1, time=3)

# %%
figures.time_and_distance(speed=2, start=1, time=3)

# %% [markdown]
# The rest of the notebook is about the plane, so the names go back:

# %%
set_basis_names()

# %% [markdown]
# **The order of two functions matters.** $T_{b} \circ S_{m}$ scales and then slides;
# $S_{m} \circ T_{b}$ slides and then scales, and the slide is scaled with it.
#
# **Why:** $m * (x + b) = m * x + m * b$, and that is not $m * x + b$ unless $m$ is
# $1$ or $b$ is $0$.

# %%
slide_then_scale: InvertibleFunction[Vector] = uniform_scale(m=m) @ translate(b=shift)
show(f(x_on_line), slide_then_scale(x_on_line))

# %% [markdown]
# **A translate is undone by the translate the other way,**
# $T_{b}^{-1} = T_{-b}$.
#
# **Check:**

# %%
show_equal(
    r"T_{b}^{-1}(\vec{\mathbf{x}})",
    inverse(translate(b=shift))(x_on_line),
    translate(b=-1 * shift)(x_on_line),
    r"T_{-b}(\vec{\mathbf{x}})",
)

# %% [markdown]
# ## Project onto $\vec{\mathbf{e}}_1$ and $\vec{\mathbf{e}}_2$, reject from them
#
# **The projection of $\vec{\mathbf{x}}$ onto $\vec{\mathbf{e}}_1$ is its shadow on the
# $\vec{\mathbf{e}}_1$ axis:** the point of the axis straight under $\vec{\mathbf{x}}$'s
# tip, where a line from the tip meets the axis at a right angle.
#
# **It keeps the first coordinate, $x_1 * \vec{\mathbf{e}}_1$.**
#
# **Why:** $\vec{\mathbf{x}}$ is $x_1$ steps along $\vec{\mathbf{e}}_1$ and then $x_2$
# steps along $\vec{\mathbf{e}}_2$. The second leg is perpendicular to the axis, so the
# first leg ends straight under the tip.


# %%
project_onto_e_1: ComposableFunction[Vector] = ComposableFunction(
    lambda x: G.from_real(x.coefficient(e_1)) * e_1,
    latex_repr=function_label(r"\operatorname{proj}", [r"\vec{\mathbf{e}}_1"]),
    linearity=Linearity.LINEAR,
)
project_onto_e_1(x)

# %% [markdown]
# **The rejection is the rest.** The two add back to $\vec{\mathbf{x}}$ by this
# definition.


# %%
reject_from_e_1: ComposableFunction[Vector] = ComposableFunction(
    lambda x: x - project_onto_e_1(x),
    latex_repr=function_label(r"\operatorname{rej}", [r"\vec{\mathbf{e}}_1"]),
    linearity=Linearity.LINEAR,
)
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
# **The two parts are cosine and sine.** In precalculus, with $\theta$ the angle from
# $\vec{\mathbf{e}}_1$ to $\vec{\mathbf{x}}$, the projection is
# $|\vec{\mathbf{x}}| * \cos(\theta) * \vec{\mathbf{e}}_1$ and the rejection is
# $|\vec{\mathbf{x}}| * \sin(\theta) * \vec{\mathbf{e}}_2$. So their signs change with
# the quadrant as cosine's and sine's do. The picture above is quadrant I, both
# positive. Here are the other three.

# %% [markdown]
# **Quadrant II:** cosine negative, sine positive.

# %%
figures.split(
    x=x,
    onto=1 * e_1,
    projection=project_onto_e_1(x),
    name=r"\vec{\mathbf{e}}_1",
    values=values_for(x, [-2, 3]),
)

# %% [markdown]
# **Quadrant III:** cosine negative, sine negative.

# %%
figures.split(
    x=x,
    onto=1 * e_1,
    projection=project_onto_e_1(x),
    name=r"\vec{\mathbf{e}}_1",
    values=values_for(x, [-2, -3]),
)

# %% [markdown]
# **Quadrant IV:** cosine positive, sine negative.

# %%
figures.split(
    x=x,
    onto=1 * e_1,
    projection=project_onto_e_1(x),
    name=r"\vec{\mathbf{e}}_1",
    values=values_for(x, [2, -3]),
)

# %% [markdown]
# **For $\vec{\mathbf{e}}_2$ the same two parts exchange names.** The projection:


# %%
project_onto_e_2: ComposableFunction[Vector] = ComposableFunction(
    lambda x: reject_from_e_1(x),
    latex_repr=function_label(r"\operatorname{proj}", [r"\vec{\mathbf{e}}_2"]),
    linearity=Linearity.LINEAR,
)
project_onto_e_2(x)

# %% [markdown]
# and the rejection:


# %%
reject_from_e_2: ComposableFunction[Vector] = ComposableFunction(
    lambda x: project_onto_e_1(x),
    latex_repr=function_label(r"\operatorname{rej}", [r"\vec{\mathbf{e}}_2"]),
    linearity=Linearity.LINEAR,
)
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
# **The two parts are perpendicular, and projecting twice changes nothing.**
#
# **Why:** the axes of the graph paper are perpendicular, and the projection's first
# coordinate is already all of it.
#
# **Check:** perpendicular.

# %%
show_perpendicular(project_onto_e_1(x), reject_from_e_1(x))

# %% [markdown]
# **Check:** twice.

# %%
project_onto_e_1(project_onto_e_1(x))

# %% [markdown]
# **Each is linear:** the part of a sum is the sum of the parts, and the part of
# $k * \vec{\mathbf{x}}$ is $k$ times the part.
#
# **Why:** vectors add and scale one coordinate at a time, so the first coordinate of
# $k * \vec{\mathbf{a}} + \vec{\mathbf{b}}$ is $k * a_1 + b_1$, and the projection keeps
# exactly that coordinate. The rejection is $\vec{\mathbf{x}}$ minus its projection, and
# a difference of two things that pass through sums and numbers does too.
#
# **Check:** the projection.

# %%
show_equal(
    r"\operatorname{proj}_{\vec{\mathbf{e}}_1}(k * \vec{\mathbf{a}} + \vec{\mathbf{b}})",
    project_onto_e_1(G.from_real(k) * a + b),
    G.from_real(k) * project_onto_e_1(a) + project_onto_e_1(b),
    r"k * \operatorname{proj}_{\vec{\mathbf{e}}_1}(\vec{\mathbf{a}}) + \operatorname{proj}_{\vec{\mathbf{e}}_1}(\vec{\mathbf{b}})",
)

# %% [markdown]
# **Check:** the rejection.

# %%
show_equal(
    r"\operatorname{rej}_{\vec{\mathbf{e}}_1}(k * \vec{\mathbf{a}} + \vec{\mathbf{b}})",
    reject_from_e_1(G.from_real(k) * a + b),
    G.from_real(k) * reject_from_e_1(a) + reject_from_e_1(b),
    r"k * \operatorname{rej}_{\vec{\mathbf{e}}_1}(\vec{\mathbf{a}}) + \operatorname{rej}_{\vec{\mathbf{e}}_1}(\vec{\mathbf{b}})",
)

# %% [markdown]
# **The two tests, on the $\vec{\mathbf{e}}_1$ axis. $\vec{\mathbf{b}}$ is parallel to
# $\vec{\mathbf{e}}_1$ exactly when its rejection from $\vec{\mathbf{e}}_1$ is zero, and
# perpendicular to $\vec{\mathbf{e}}_1$ exactly when its projection onto
# $\vec{\mathbf{e}}_1$ is zero.**
#
# **Why:** $\vec{\mathbf{b}} = b_1 * \vec{\mathbf{e}}_1 + b_2 * \vec{\mathbf{e}}_2$ is
# $k * \vec{\mathbf{e}}_1$ only with $b_2 = 0$, and the rejection is
# $b_2 * \vec{\mathbf{e}}_2$. For perpendicular, expand the squares of the coordinates:
# $|\vec{\mathbf{b}} + \vec{\mathbf{e}}_1|^2 = |\vec{\mathbf{b}}|^2 + 1 + 2 * b_1$, so
# Pythagoras holds only with $b_1 = 0$, and the projection is
# $b_1 * \vec{\mathbf{e}}_1$.
#
# **Check:** the rejection of a multiple of $\vec{\mathbf{e}}_1$.

# %%
reject_from_e_1(G.from_real(k) * e_1)

# %% [markdown]
# **Check:** the projection of a multiple of $\vec{\mathbf{e}}_2$.

# %%
project_onto_e_1(G.from_real(k) * e_2)

# %% [markdown]
# **Check:** what $|\vec{\mathbf{b}} + \vec{\mathbf{e}}_1|^2$ has beyond
# $|\vec{\mathbf{b}}|^2 + 1$.

# %%
sympy.expand((b + 1 * e_1).magnitude_squared() - b.magnitude_squared() - 1)

# %% [markdown]
# **In gacalc** the projection is `Vector.project(onto=e_1)(x)`, or as a method
# `x.projected_onto(e_1)`, and the rejection is `Vector.reject(away_from=e_1)(x)`,
# `x.rejected_away_from(e_1)`.
#
# **Check:** gacalc's projection is the one above.

# %%
show_equal(
    r"\text{gacalc's projection}",
    Vector.project(onto=e_1)(x),
    project_onto_e_1(x),
    r"\operatorname{proj}_{\vec{\mathbf{e}}_1}(\vec{\mathbf{x}})",
)

# %% [markdown]
# **Check:** gacalc's rejection is the one above.

# %%
show_equal(
    r"\text{gacalc's rejection}",
    Vector.reject(away_from=e_1)(x),
    reject_from_e_1(x),
    r"\operatorname{rej}_{\vec{\mathbf{e}}_1}(\vec{\mathbf{x}})",
)

# %% [markdown]
# **A stretch with its own factor for each axis** multiplies the projection onto
# $\vec{\mathbf{e}}_1$ by $m_1$ and the projection onto $\vec{\mathbf{e}}_2$ by $m_2$.
# With $m_1 = m_2$ it is the uniform scale. It has an inverse when neither factor is
# zero: divide each part by its factor.

# %%
m_1: sympy.Symbol = sympy.Symbol("m_1", real=True, nonzero=True)
m_2: sympy.Symbol = sympy.Symbol("m_2", real=True, nonzero=True)
stretch: InvertibleFunction[Vector] = scale_non_uniform(m_1, m_2)
stretch(x)

# %% [markdown]
# **Check:** it is $m_1$ of one part plus $m_2$ of the other.

# %%
show_equal(
    r"\text{the stretch}",
    stretch(x),
    G.from_real(m_1) * project_onto_e_1(x) + G.from_real(m_2) * project_onto_e_2(x),
    r"m_1 * \operatorname{proj}_{\vec{\mathbf{e}}_1}(\vec{\mathbf{x}}) + m_2 * \operatorname{proj}_{\vec{\mathbf{e}}_2}(\vec{\mathbf{x}})",
)

# %% [markdown]
# **Check:** there and back.

# %%
inverse(stretch)(stretch(x))

# %% [markdown]
# ## The quarter turn
#
# **A projection is a number times the vector it lies along. That number is the
# coordinate,** so
# $\vec{\mathbf{x}} = x_1 * \vec{\mathbf{e}}_1 + x_2 * \vec{\mathbf{e}}_2$.


# %%
def coordinate_1(x: Vector) -> Real:
    return coordinate_along(project_onto_e_1(x), along=e_1)


coordinate_1(x)


# %%
def coordinate_2(x: Vector) -> Real:
    return coordinate_along(project_onto_e_2(x), along=e_2)


coordinate_2(x)

# %% [markdown]
# **A rotation adds to a vector's angle and keeps its length.** So write
# $\vec{\mathbf{x}}$ by its length $|\vec{\mathbf{x}}|$ and its angle $\beta$ from the
# $\vec{\mathbf{e}}_1$ axis. Its direction $\hat{\mathbf{u}}$ is the point of the unit
# circle at that angle:

# %%
u_hat: Vector = G.from_real(1 / x.magnitude()) * x
u_hat

# %%
figures.length_and_angle(x=x, u_hat=u_hat, values=values)

# %% [markdown]
# **The cosine and the sine of $\beta$ are the two coordinates of that point,** the legs
# of its triangle. So $x_1 = |\vec{\mathbf{x}}| * \cos(\beta)$ and
# $x_2 = |\vec{\mathbf{x}}| * \sin(\beta)$:

# %%
figures.angle_triangle(u_hat=u_hat, values=values)

# %%
r: sympy.Symbol = sympy.Symbol("r", positive=True)
beta: sympy.Symbol = sympy.Symbol("beta", real=True)
at_angle: Vector = (
    G.from_real(r * sympy.cos(beta)) * e_1 + G.from_real(r * sympy.sin(beta)) * e_2
)
at_angle

# %% [markdown]
# **The quarter turn, $R_{\pi/2}$, adds $\pi/2$ to the angle.** The point of the unit
# circle at $\beta + \pi/2$ has the same triangle, turned with it: it stands on the
# $\vec{\mathbf{e}}_2$ axis. Its cosine leg now runs along $\vec{\mathbf{e}}_2$, and its
# sine leg runs back along $\vec{\mathbf{e}}_1$:
#
# $$\cos(\beta + \pi/2) = -\sin(\beta), \quad \sin(\beta + \pi/2) = \cos(\beta)$$
#
# **Why** it is the same triangle: the two long sides are radii, at a right angle to
# each other, and each short angle at the center is $\beta$, one measured from
# $\vec{\mathbf{e}}_1$ and one from $\vec{\mathbf{e}}_2$.

# %%
figures.angle_triangles(u_hat=u_hat, values=values)

# %% [markdown]
# The vector of length $r$ at the angle $\beta + \pi/2$:

# %%
at_quarter_further: Vector = (
    G.from_real(r * sympy.cos(beta + sympy.pi / 2)) * e_1
    + G.from_real(r * sympy.sin(beta + sympy.pi / 2)) * e_2
)
at_quarter_further

# %% [markdown]
# **So the quarter turn swaps the two coordinates and changes the sign of the new first
# one:** $r * \sin(\beta)$ is $x_2$ and $r * \cos(\beta)$ is $x_1$, which makes it
#
# $$R_{\pi/2}(\vec{\mathbf{x}}) = -x_2 * \vec{\mathbf{e}}_1 + x_1 * \vec{\mathbf{e}}_2$$
#
# with no angle, no length and no square root left in it.


# %%
def rotate_90_degrees() -> InvertibleFunction[Vector]:
    return InvertibleFunction(
        func=lambda x: (
            G.from_real(coordinate_1(x)) * e_2 - G.from_real(coordinate_2(x)) * e_1
        ),
        latex_repr=function_label(ROTATION_NAME, [r"\pi/2"]),
        inverse=lambda x: (
            G.from_real(coordinate_2(x)) * e_1 - G.from_real(coordinate_1(x)) * e_2
        ),
        latex_repr_inv=function_label(ROTATION_NAME, [r"\pi/2"], inverse=True),
        linearity=Linearity.LINEAR,
    )


rotate_90_degrees()(x)

# %% [markdown]
# The two triangles at $\vec{\mathbf{x}}$'s own length, with legs $x_1$ and $x_2$:

# %%
figures.quarter_turn_legs(x=x, quarter_turn=rotate_90_degrees()(x), values=values)

# %% [markdown]
# **Check:** the formula applied to the vector at the angle $\beta$ gives the vector at
# $\beta + \pi/2$.

# %%
show_equal(
    r"R_{\pi/2}(\text{at } \beta)",
    rotate_90_degrees()(at_angle),
    at_quarter_further,
    r"\text{at } \beta + \pi/2",
)

# %% [markdown]
# Everything else about the quarter turn is read off that formula.
#
# **It takes $\vec{\mathbf{e}}_1$ to $\vec{\mathbf{e}}_2$, and $\vec{\mathbf{e}}_2$ to
# $-\vec{\mathbf{e}}_1$:**

# %%
rotate_90_degrees()(1 * e_1)

# %%
rotate_90_degrees()(1 * e_2)

# %% [markdown]
# **It is linear:** the turn of a sum is the sum of the turns, and a number passes
# through,
# $R_{\pi/2}(k * \vec{\mathbf{a}} + \vec{\mathbf{b}}) = k * R_{\pi/2}(\vec{\mathbf{a}}) + R_{\pi/2}(\vec{\mathbf{b}})$.
#
# **Why:** each coordinate of the result is one coordinate of the input, with a sign.
# Adding and scaling work one coordinate at a time, so they pass through.
#
# **Check:**

# %%
show_equal(
    r"R_{\pi/2}(k * \vec{\mathbf{a}} + \vec{\mathbf{b}})",
    rotate_90_degrees()(G.from_real(k) * a + b),
    G.from_real(k) * rotate_90_degrees()(a) + rotate_90_degrees()(b),
    r"k * R_{\pi/2}(\vec{\mathbf{a}}) + R_{\pi/2}(\vec{\mathbf{b}})",
)

# %% [markdown]
# So each part of $\vec{\mathbf{x}}$ turns onto the other axis, and the turned parts add
# up to the turned vector. Twice is a half turn:
#
# The first turn gives $-x_2$ and $x_1$. The second trades those and changes the sign
# of the new first one: $-x_1$ and $-x_2$.

# %%
figures.turns(
    x=x,
    quarter_turn=rotate_90_degrees()(x),
    half_turn=rotate_90_degrees()(rotate_90_degrees()(x)),
    values=values,
)

# %% [markdown]
# **It keeps the length, and $R_{\pi/2}(\vec{\mathbf{x}})$ is perpendicular to
# $\vec{\mathbf{x}}$.**
#
# **Why:** the two coordinates trade places and one changes sign, so the sum of their
# squares is the same. And $|\vec{\mathbf{x}} + R_{\pi/2}(\vec{\mathbf{x}})|^2 = (x_1 -
# x_2)^2 + (x_2 + x_1)^2 = 2 *
# |\vec{\mathbf{x}}|^2$.
#
# **Check:** the length, squared.

# %%
show_equal(
    r"|R_{\pi/2}(\vec{\mathbf{x}})|^2",
    rotate_90_degrees()(x).magnitude_squared(),
    x.magnitude_squared(),
    r"|\vec{\mathbf{x}}|^2",
)

# %% [markdown]
# **Check:** perpendicular.

# %%
show_perpendicular(x, rotate_90_degrees()(x))

# %% [markdown]
# **Twice is a half turn, $-\vec{\mathbf{x}}$.** So three more quarter turns undo one.

# %%
rotate_90_degrees()(rotate_90_degrees()(x))

# %% [markdown]
# **In gacalc** the quarter turn is the method `x.rotate_90_degrees()`, and as a
# function `gacalc.g2.rotate_90_degrees()`, the name used here.
#
# **Check:** gacalc's quarter turn is the one above.

# %%
show_equal(
    r"\text{gacalc's quarter turn}",
    x.rotate_90_degrees(),
    rotate_90_degrees()(x),
    r"R_{\pi/2}(\vec{\mathbf{x}})",
)

# %% [markdown]
# **Plotting a table is a quarter turn.** A function along $\vec{\mathbf{e}}_1$ takes an
# input on the line to an output on the same line. To plot a row, turn the output a
# quarter and put it at the tip of its input:
#
# $$\vec{\mathbf{p}}(\vec{\mathbf{x}}) = \vec{\mathbf{x}} + R_{\pi/2}(f(\vec{\mathbf{x}}))$$
#
# For $f(\vec{\mathbf{x}}) = m * \vec{\mathbf{x}} + b_1 * \vec{\mathbf{e}}_1$ from
# "Functions along $\vec{\mathbf{e}}_1$":

# %%
plotted: Vector = x_on_line + rotate_90_degrees()(f(x_on_line))
plotted

# %% [markdown]
# **Check:** it is the point $(x_1, m * x_1 + b_1)$ of the graph paper.

# %%
show_equal(
    r"\text{the plotted point}",
    plotted,
    x_on_line + G.from_real(m * x_1 + b_1) * e_2,
    r"x_1 * \vec{\mathbf{e}}_1 + (m * x_1 + b_1) * \vec{\mathbf{e}}_2",
)

# %% [markdown]
# One row, at $x_1 = 2$ with $m = 2$ and $b_1 = 1$: the input in black, the turned
# output in purple from its tip.


# %%
def output_number(input_number: int) -> sympy.Expr:
    """The output's coordinate at ``input_number``, at ``line_values``."""
    return sympy.sympify(output_at(input_number))


table_figures.point(output_number=output_number)

# %% [markdown]
# Every row of the table. The dots are the graph of $y = m * x + b$:

# %%
table_figures.graph(
    inputs=inputs, outputs=[output_number(input_number) for input_number in inputs]
)

# %% [markdown]
# **Nothing in that used a straight line.** The same steps for the function that squares
# its input's coordinate give a parabola:


# %%
def square(vector: Vector) -> Vector:
    """The vector whose coordinate along ``e_1`` is the square of ``vector``'s."""
    number: Real = coordinate_1(vector)
    return G.from_real(number * number) * e_1


x_on_line + rotate_90_degrees()(square(x_on_line))

# %%
table_figures.parabola()

# %% [markdown]
# **Every point of a segment's perpendicular bisector is as far from one end as from the
# other.** The bisector passes through the midpoint and runs along the quarter turn of
# $\vec{\mathbf{b}} - \vec{\mathbf{a}}$; a point of it is $\lambda$ steps of that
# quarter turn from the midpoint.
#
# **Why:** the trips from that point to the two ends are the hypotenuses of two right
# triangles with the same legs, half the segment and $\lambda$ steps across.

# %%
on_bisector: Vector = midpoint + G.from_real(fraction) * rotate_90_degrees()(b - a)
on_bisector

# %% [markdown]
# **Check:** the two distances, squared.

# %%
show_equal(
    r"|\vec{\mathbf{p}} - \vec{\mathbf{a}}|^2",
    (on_bisector - a).magnitude_squared(),
    (on_bisector - b).magnitude_squared(),
    r"|\vec{\mathbf{p}} - \vec{\mathbf{b}}|^2",
)

# %% [markdown]
# ## Rotate from $\vec{\mathbf{e}}_1$ to $\vec{\mathbf{a}}$
#
# **The rotation from $\vec{\mathbf{e}}_1$ to $\vec{\mathbf{a}}$ adds
# $\vec{\mathbf{a}}$'s angle $\alpha$ to every vector's angle and keeps its length.**
# So:
#
# - $\vec{\mathbf{e}}_1$, at the angle $0$, goes to the unit vector at $\alpha$, which
#   is $\vec{\mathbf{a}} / |\vec{\mathbf{a}}|$;
# - $\vec{\mathbf{e}}_2$, at the angle $\pi/2$, goes to the unit vector at
#   $\alpha + \pi/2$, which is the quarter turn of
#   $\vec{\mathbf{a}} / |\vec{\mathbf{a}}|$;
# - $x_1 * \vec{\mathbf{e}}_1$ and $x_2 * \vec{\mathbf{e}}_2$ go to the same multiples
#   of those two, because each lies along its axis and keeps its length.
#
# **$\vec{\mathbf{x}}$ keeps its coordinates on the turned axes:**
#
# $$R_{\vec{\mathbf{e}}_1}^{\vec{\mathbf{a}}}(\vec{\mathbf{x}}) = x_1 * \frac{\vec{\mathbf{a}}}{|\vec{\mathbf{a}}|} + x_2 * R_{\pi/2}\left(\frac{\vec{\mathbf{a}}}{|\vec{\mathbf{a}}|}\right)$$
#
# **Why:** look at the triangle with corners $0$, $x_1 * \vec{\mathbf{e}}_1$ and
# $\vec{\mathbf{x}}$. Each corner keeps its distance from the origin, and the angle
# between the two that are not the origin is kept too, since both angles grew by the
# same $\alpha$. Two sides and the angle between them fix a triangle, so the turned
# triangle is the same one: its right angle is still at the end of the first leg, and
# its second leg still has length $x_2$, now along the turned $\vec{\mathbf{e}}_2$.
#
# To turn back, subtract $\alpha$: use $\vec{\mathbf{a}}$'s mirror image in the
# $\vec{\mathbf{e}}_1$ axis, which is $\vec{\mathbf{a}}$ with its second coordinate
# negated.


# %%
def rotation_from_e_1(a: Vector) -> InvertibleFunction[Vector]:
    def turn(to: Vector, x: Vector) -> Vector:
        # factored under the root, so that a turned vector shows the length it had
        length: Real = sympy.sqrt(
            sympy.factor(sympy.simplify(sympy.sympify(to.magnitude_squared())))
        )
        return (
            G.from_real(coordinate_1(x) / length) * to
            + G.from_real(coordinate_2(x) / length) * rotate_90_degrees()(to)
        ).simplified()

    a_negated: Vector = project_onto_e_1(a) - reject_from_e_1(a)
    constants: list[str] = [r"\vec{\mathbf{e}}_1"]
    superscript: str = a._repr_latex_().strip("$")
    return InvertibleFunction(
        func=lambda x: turn(to=a, x=x),
        latex_repr=function_label(ROTATION_NAME, constants, superscript=superscript),
        inverse=lambda x: turn(to=a_negated, x=x),
        latex_repr_inv=function_label(
            ROTATION_NAME, constants, superscript=superscript, inverse=True
        ),
        linearity=Linearity.LINEAR,
    )


rotation_from_e_1(a)(x)

# %%
figures.rotation_from_e_1(a=a, x=x, y=rotation_from_e_1(a)(x), values=values)

# %% [markdown]
# **Check:** the formula applied to the vector of length $r$ at the angle $\beta$, with
# $\vec{\mathbf{a}}$ of length $\rho$ at the angle $\alpha$, gives the vector of length
# $r$ at $\beta + \alpha$. sympy expands the cosine and sine of the sum.

# %%
rho: sympy.Symbol = sympy.Symbol("rho", positive=True)
alpha: sympy.Symbol = sympy.Symbol("alpha", real=True)
at_alpha: Vector = (
    G.from_real(rho * sympy.cos(alpha)) * e_1
    + G.from_real(rho * sympy.sin(alpha)) * e_2
)
show_equal(
    rotation_from_e_1(at_alpha)(at_angle),
    G.from_real(sympy.expand_trig(r * sympy.cos(beta + alpha))) * e_1
    + G.from_real(sympy.expand_trig(r * sympy.sin(beta + alpha))) * e_2,
)

# %% [markdown]
# **It is linear.**
#
# **Why:** read it off the formula. $\vec{\mathbf{x}}$ enters only through its two
# coordinates, each multiplying a vector that does not depend on $\vec{\mathbf{x}}$, and
# coordinates add and scale one at a time.
#
# **Check:**

# %%
show_equal(
    rotation_from_e_1(a)(G.from_real(k) * x + b),
    G.from_real(k) * rotation_from_e_1(a)(x) + rotation_from_e_1(a)(b),
)

# %% [markdown]
# **The whole sheet turns, and every point rides with it.** Sixteen grid points (rings),
# and where the turn sends each (dots), with three of the moves drawn:


# %%
figures.points_turned(turn=rotation_from_e_1(a), values=values)

# %% [markdown]
# All sixteen, with the lines of the graph paper turned too. No point moved by itself:
# each kept its two coordinates, read on the turned sheet.

# %%
figures.sheet_turned(turn=rotation_from_e_1(a), values=values)

# %% [markdown]
# **It keeps lengths.**
#
# **Why:** the turned axes are perpendicular and of length $1$, so by Pythagoras the
# length squared of $x_1$ of one plus $x_2$ of the other is $x_1^2 + x_2^2$.
#
# **Check:**

# %%
show_equal(rotation_from_e_1(a)(x).magnitude_squared(), x.magnitude_squared())

# %% [markdown]
# **So it keeps distances, every angle, and every right angle.**
#
# **Why:** it is linear, so the distance between two turned tips is the length of the
# turned difference,
# $|R(\vec{\mathbf{x}}) - R(\vec{\mathbf{y}})| = |R(\vec{\mathbf{x}} - \vec{\mathbf{y}})| = |\vec{\mathbf{x}} - \vec{\mathbf{y}}|$.
# A triangle and its turned copy then have the same three sides, so the same angles.
#
# **The turn back undoes it.**
#
# **Why:** with $\vec{\mathbf{a}}$'s second coordinate negated, the turn sends
# $\vec{\mathbf{a}} / |\vec{\mathbf{a}}|$ to
# $(a_1 * a_1 + a_2 * a_2) / |\vec{\mathbf{a}}|^2 * \vec{\mathbf{e}}_1 = \vec{\mathbf{e}}_1$,
# and its quarter turn to $\vec{\mathbf{e}}_2$. Both maps are linear, so undoing the two
# axes undoes every $\vec{\mathbf{x}}$.
#
# **Check:** there and back.

# %%
show_equal(
    r"(R_{\vec{\mathbf{e}}_1}^{\vec{\mathbf{a}}})^{-1}(R_{\vec{\mathbf{e}}_1}^{\vec{\mathbf{a}}}(\vec{\mathbf{x}}))",
    inverse(rotation_from_e_1(a))(rotation_from_e_1(a)(x)),
    x,
    r"\vec{\mathbf{x}}",
)

# %% [markdown]
# **Check:** back and there.

# %%
show_equal(
    r"R_{\vec{\mathbf{e}}_1}^{\vec{\mathbf{a}}}((R_{\vec{\mathbf{e}}_1}^{\vec{\mathbf{a}}})^{-1}(\vec{\mathbf{x}}))",
    rotation_from_e_1(a)(inverse(rotation_from_e_1(a))(x)),
    x,
    r"\vec{\mathbf{x}}",
)

# %% [markdown]
# **Turning back lays $\vec{\mathbf{a}}$ on the $\vec{\mathbf{e}}_1$ axis, at its own
# length.** Call the turned vectors $\vec{\mathbf{a}}'$ and $\vec{\mathbf{x}}'$:

# %%
a_turned: Vector = inverse(rotation_from_e_1(a))(a)
a_turned

# %%
x_turned: Vector = inverse(rotation_from_e_1(a))(x)
x_turned

# %% [markdown]
# ## Rotate by an angle
#
# **$R_\theta$ is the rotation from $\vec{\mathbf{e}}_1$ to
# $\cos(\theta) * \vec{\mathbf{e}}_1 + \sin(\theta) * \vec{\mathbf{e}}_2$,** the point
# of the unit circle at the angle $\theta$.


# %%
def rotation_by(theta: Real) -> InvertibleFunction[Vector]:
    R: InvertibleFunction[Vector] = rotation_from_e_1(
        G.from_real(sympy.cos(theta)) * e_1 + G.from_real(sympy.sin(theta)) * e_2
    )
    return InvertibleFunction(
        func=lambda x: R(x),
        latex_repr=function_label(ROTATION_NAME, [sympy.latex(theta)]),
        inverse=lambda x: inverse(R)(x),
        latex_repr_inv=function_label(
            ROTATION_NAME, [sympy.latex(theta)], inverse=True
        ),
        linearity=Linearity.LINEAR,
    )


rotation_by(theta)(x)

# %%
angle_figures.plane(x=x, rotated=rotation_by(theta)(x), values=values)

# %% [markdown]
# **It blends $\vec{\mathbf{x}}$ with its quarter turn:**
#
# $$R_\theta(\vec{\mathbf{x}}) = \cos(\theta) * \vec{\mathbf{x}} + \sin(\theta) * R_{\pi/2}(\vec{\mathbf{x}})$$
#
# **Why,** in five pictures. **1.** $\vec{\mathbf{x}}$ is its length times its direction
# $\hat{\mathbf{u}}$, the point of the unit circle at $\vec{\mathbf{x}}$'s own angle
# $\beta$:

# %%
figures.length_and_angle(x=x, u_hat=u_hat, values=values)

# %% [markdown]
# **2.** Turn that direction a quarter, and call the result $\hat{\mathbf{w}}$:

# %%
w_hat: Vector = rotate_90_degrees()(u_hat)
w_hat

# %%
direction_figures.frame(x=x, u_hat=u_hat, w_hat=w_hat, values=values)

# %% [markdown]
# **3.** $\hat{\mathbf{u}}$ and $\hat{\mathbf{w}}$ are $\vec{\mathbf{e}}_1$ and
# $\vec{\mathbf{e}}_2$ turned by the rotation from $\vec{\mathbf{e}}_1$ to
# $\vec{\mathbf{x}}$, which keeps lengths and angles. So they are axes of a turned sheet
# of graph paper, and the unit circle reads on them as it does on $\vec{\mathbf{e}}_1$
# and $\vec{\mathbf{e}}_2$. Turn $\hat{\mathbf{u}}$ by $\theta$ on that sheet:

# %%
turned_direction: Vector = (
    G.from_real(sympy.cos(theta)) * u_hat + G.from_real(sympy.sin(theta)) * w_hat
)
turned_direction

# %%
figures.turn_in_frame(u_hat=u_hat, w_hat=w_hat, turned=turned_direction, values=values)

# %% [markdown]
# **4.** Its legs are $\cos(\theta)$ along $\hat{\mathbf{u}}$ and $\sin(\theta)$ along
# $\hat{\mathbf{w}}$:

# %%
figures.unit_triangle(
    u_hat=u_hat,
    w_hat=w_hat,
    cos_part=G.from_real(sympy.cos(theta)) * u_hat,
    turned=turned_direction,
    values=values,
)

# %% [markdown]
# **5.** Scale back by $|\vec{\mathbf{x}}|$. The triangle keeps its angles and every
# side grows by $|\vec{\mathbf{x}}|$, and
# $|\vec{\mathbf{x}}| * \hat{\mathbf{u}} = \vec{\mathbf{x}}$,
# $|\vec{\mathbf{x}}| * \hat{\mathbf{w}} = R_{\pi/2}(\vec{\mathbf{x}})$:

# %%
blend: Vector = G.from_real(sympy.cos(theta)) * x + G.from_real(
    sympy.sin(theta)
) * rotate_90_degrees()(x)
blend

# %%
blend_figures.blend(
    x=x,
    quarter_turn=rotate_90_degrees()(x),
    cos_part=G.from_real(sympy.cos(theta)) * x,
    rotated=blend,
    values=values,
)

# %% [markdown]
# Every rotation from $\vec{\mathbf{e}}_1$ to $\vec{\mathbf{a}}$ is this one, for the
# angle with $\cos(\theta) = a_1 / |\vec{\mathbf{a}}|$ and
# $\sin(\theta) = a_2 / |\vec{\mathbf{a}}|$.
#
# **Check:** the rotation built from the definition is the blend.

# %%
show_equal(
    r"\text{the rotation from the definition}",
    rotation_by(theta)(x),
    blend,
    r"\text{the blend}",
)

# %% [markdown]
# **A rotation commutes with the quarter turn. So it is fixed by where it sends one
# vector.**
#
# **Why:** the quarter turn is linear and passes through both terms of the blend. Then
# if two rotations agree on $\vec{\mathbf{v}}$ they agree on
# $R_{\pi/2}(\vec{\mathbf{v}})$, and those two are axes, so they agree everywhere.
#
# **Check:**

# %%
show_equal(
    rotate_90_degrees()(rotation_from_e_1(a)(x)),
    rotation_from_e_1(a)(rotate_90_degrees()(x)),
)

# %% [markdown]
# **In gacalc** the rotation by an angle is `x.rotate(theta)`, and the blend is how
# gacalc defines it: `cos(theta) * x + sin(theta) * x.rotate_90_degrees()`.
#
# **Check:** gacalc's rotation is $R_\theta(\vec{\mathbf{x}})$.

# %%
show_equal(
    r"\text{gacalc's rotation}",
    x.rotate(theta),
    rotation_by(theta)(x),
    r"R_\theta(\vec{\mathbf{x}})",
)

# %% [markdown]
# **Two rotations add their angles,
# $R_\phi \circ R_\theta = R_{\theta + \phi}$, and $R_{-\theta}$ undoes $R_\theta$.**
#
# **Why:** a rotation adds its angle to every vector's angle and keeps its length, so
# two of them add both angles. In the blend, that is the formulas for the cosine and the
# sine of a sum.
#
# **Check:** two turns against one.

# %%
phi: sympy.Symbol = sympy.Symbol("phi", real=True)
show_equal(
    r"R_\phi(R_\theta(\vec{\mathbf{x}}))",
    rotation_by(phi)(rotation_by(theta)(x)),
    rotation_by(theta + phi)(x),
    r"R_{\theta + \phi}(\vec{\mathbf{x}})",
)

# %% [markdown]
# **Check:** there and back.

# %%
show_equal(
    r"R_{-\theta}(R_\theta(\vec{\mathbf{x}}))",
    rotation_by(-theta)(rotation_by(theta)(x)),
    x,
    r"\vec{\mathbf{x}}",
)

# %% [markdown]
# **Turn, then slide: $T_{\vec{\mathbf{b}}} \circ R_\theta$.** A rotation keeps the
# origin where it is, and a translate moves it, so this composition carries the sheet's
# origin to $\vec{\mathbf{b}}$:

# %%
turn_then_slide: InvertibleFunction[Vector] = slide @ rotation_by(theta)
turn_then_slide(0 * e_1)

# %%
sheet_figures.sheet(function=turn_then_slide, values=values)

# %% [markdown]
# **The order matters.** Slide first and turn after, and the slide is turned too: the
# origin lands at $R_\theta(\vec{\mathbf{b}})$.
#
# **Why:** the turn is linear, so $R_\theta(\vec{\mathbf{x}} + \vec{\mathbf{b}}) =
# R_\theta(\vec{\mathbf{x}}) + R_\theta(\vec{\mathbf{b}})$. The turn first and the
# slide after would add $\vec{\mathbf{b}}$ itself.

# %%
slide_then_turn: InvertibleFunction[Vector] = rotation_by(theta) @ slide
slide_then_turn(0 * e_1)

# %%
sheet_figures.sheet(function=slide_then_turn, values=values)

# %% [markdown]
# **One composition reads two ways.** Read $T_{\vec{\mathbf{b}}} \circ R_\theta$ from
# the right, and every step is measured on the standard sheet: turn about the standard
# origin, then slide by $\vec{\mathbf{b}}$. Read it from the left, and every step is
# measured on the sheet as the steps before have left it: slide the sheet by
# $\vec{\mathbf{b}}$, then turn it about its own origin, which is now at
# $\vec{\mathbf{b}}$. The steps in between differ and the end is the same.
#
# **Why:** both readings end with the same function.
#
# **Check:** the last step of the reading from the left is the composition.

# %%
relative_steps: list[InvertibleFunction[Vector]] = list(
    compose_intermediate_fns([slide, rotation_by(theta)], relative_basis=True)
)
show_equal(
    r"\text{read from the left}",
    relative_steps[-1](x),
    turn_then_slide(x),
    r"T_{\vec{\mathbf{b}}}(R_\theta(\vec{\mathbf{x}}))",
)

# %% [markdown]
# ## Rotate from $\vec{\mathbf{a}}$ to $\vec{\mathbf{b}}$
#
# The pictures in this section and the next use a steeper $\vec{\mathbf{x}}$, so its
# turned copies stay clear of $\vec{\mathbf{a}}$ and $\vec{\mathbf{b}}$.


# %%
values = [
    *values_for(a, [2, 1]),
    *values_for(b, [1, 2]),
    *values_for(x, [1, 4]),
    (theta, sympy.pi / 3),
]

# %% [markdown]
#
# **The rotation to $\vec{\mathbf{e}}_1$** is the turn back from the section above,
# given its own name:
# $R_{\vec{\mathbf{a}}}^{\vec{\mathbf{e}}_1} = (R_{\vec{\mathbf{e}}_1}^{\vec{\mathbf{a}}})^{-1}$.


# %%
def rotation_to_e_1(a: Vector) -> InvertibleFunction[Vector]:
    R: InvertibleFunction[Vector] = rotation_from_e_1(a)
    constants: list[str] = [a._repr_latex_().strip("$")]
    superscript: str = r"\vec{\mathbf{e}}_1"
    return InvertibleFunction(
        func=inverse(R),
        latex_repr=function_label(ROTATION_NAME, constants, superscript=superscript),
        inverse=R,
        latex_repr_inv=function_label(
            ROTATION_NAME, constants, superscript=superscript, inverse=True
        ),
        linearity=Linearity.LINEAR,
    )


rotation_to_e_1(a)

# %% [markdown]
# **The rotation from $\vec{\mathbf{a}}$ to $\vec{\mathbf{b}}$ is three turns:**
#
# 1. turn $\vec{\mathbf{a}}$ onto the $\vec{\mathbf{e}}_1$ axis, everything riding
#    along, so that $\vec{\mathbf{a}}$, $\vec{\mathbf{b}}$ and $\vec{\mathbf{x}}$ become
#    $\vec{\mathbf{a}}'$, $\vec{\mathbf{b}}'$ and $\vec{\mathbf{x}}'$;
# 2. turn $\vec{\mathbf{e}}_1$ onto $\vec{\mathbf{b}}'$;
# 3. undo the first turn.
#
# $$R_{\vec{\mathbf{a}}}^{\vec{\mathbf{b}}} = (R_{\vec{\mathbf{a}}}^{\vec{\mathbf{e}}_1})^{-1} \circ R_{\vec{\mathbf{e}}_1}^{\vec{\mathbf{b}}'} \circ R_{\vec{\mathbf{a}}}^{\vec{\mathbf{e}}_1}$$

# %% [markdown]
# The two given directions:

# %%
from_to_figures.given(a=a, b=b, values=values)

# %% [markdown]
# **Turn 1** swings $\vec{\mathbf{a}}$ onto the axis. $\vec{\mathbf{b}}$ and
# $\vec{\mathbf{x}}$ turn by the same angle:

# %%
b_turned: Vector = rotation_to_e_1(a)(b)
b_turned

# %%
figures.turn_to_axis(
    a=a,
    b=b,
    x=x,
    a_turned=a_turned,
    b_turned=b_turned,
    x_turned=x_turned,
    values=values,
)

# %% [markdown]
# **Turn 2** is the rotation from $\vec{\mathbf{e}}_1$ to $\vec{\mathbf{b}}'$:


# %%
def rotation_to_b_turned(a: Vector, b: Vector) -> InvertibleFunction[Vector]:
    R: InvertibleFunction[Vector] = rotation_from_e_1(rotation_to_e_1(a)(b))
    constants: list[str] = [r"\vec{\mathbf{e}}_1"]
    superscript: str = r"\vec{\mathbf{b}}'"
    return InvertibleFunction(
        func=R,
        latex_repr=function_label(ROTATION_NAME, constants, superscript=superscript),
        inverse=inverse(R),
        latex_repr_inv=function_label(
            ROTATION_NAME, constants, superscript=superscript, inverse=True
        ),
        linearity=Linearity.LINEAR,
    )


a_second: Vector = rotation_to_b_turned(a, b)(a_turned).simplified()
x_second: Vector = rotation_to_b_turned(a, b)(x_turned).simplified()
x_second

# %%
figures.turn_to_b(
    a_turned=a_turned,
    b_turned=b_turned,
    x_turned=x_turned,
    a_second=a_second,
    x_second=x_second,
    values=values,
)


# %% [markdown]
# **Turn 3** undoes turn 1, and the three together are the rotation:


# %%
def rotation_from_to(
    from_vector: Vector, to_vector: Vector
) -> InvertibleFunction[Vector]:
    return compose(
        [
            inverse(rotation_to_e_1(from_vector)),
            rotation_to_b_turned(from_vector, to_vector),
            rotation_to_e_1(from_vector),
        ]
    )


rotation_from_to(from_vector=a, to_vector=b)

# %%
rotated: Vector = rotation_from_to(from_vector=a, to_vector=b)(x).simplified()
rotated

# %%
figures.turn_back(
    a_second=a_second,
    b_turned=b_turned,
    x_second=x_second,
    a_end=rotation_from_to(from_vector=a, to_vector=b)(a).simplified(),
    b=b,
    x_end=rotated,
    values=values,
)

# %% [markdown]
# The whole of it, from start to end:

# %%
figures.rotation_from_a_to_b(a=a, b=b, x=x, y=rotated, values=values)

# %% [markdown]
# **Two rotations give the same result in either order,** because each is a blend of a
# vector and its quarter turn, and the quarter turn passes through a blend. So turns 1
# and 3 cancel around turn 2: the result is $R_\theta(\vec{\mathbf{x}})$, for the angle
# $\theta$ from $\vec{\mathbf{a}}$ to $\vec{\mathbf{b}}$.
#
# **Check:** two rotations, in the two orders.

# %%
show_equal(
    rotation_from_e_1(a)(rotation_by(theta)(x)),
    rotation_by(theta)(rotation_from_e_1(a)(x)),
)

# %% [markdown]
# **$\vec{\mathbf{a}}$ lands on $\vec{\mathbf{b}}$'s direction and keeps its own
# length:**
#
# **Why:** turn 1 puts $\vec{\mathbf{a}}$ on the $\vec{\mathbf{e}}_1$ axis. Turn 2
# takes that axis to the direction of $\vec{\mathbf{b}}'$. Turn 3 takes
# $\vec{\mathbf{b}}'$ back to $\vec{\mathbf{b}}$, and the vector on its line goes with
# it. No turn changes a length.

# %%
rotation_from_to(from_vector=a, to_vector=b)(a).simplified()

# %% [markdown]
# **It keeps lengths and angles, and the rotation from $\vec{\mathbf{b}}$ to
# $\vec{\mathbf{a}}$ undoes it.**
#
# **Why:** it is three turns, and each keeps lengths and angles. The other way round is
# the angle $-\theta$.
#
# **Check:** the length, squared.

# %%
show_equal(rotated.magnitude_squared(), x.magnitude_squared())

# %% [markdown]
# **Check:** there and back.

# %%
show_equal(
    r"R_{\vec{\mathbf{b}}}^{\vec{\mathbf{a}}}(R_{\vec{\mathbf{a}}}^{\vec{\mathbf{b}}}(\vec{\mathbf{x}}))",
    rotation_from_to(from_vector=b, to_vector=a)(rotated),
    x,
    r"\vec{\mathbf{x}}",
)

# %% [markdown]
# **In gacalc** this rotation is
# `naturalbasis.rotation_from_to(from_vector=a, to_vector=b)`, with the same two
# keywords as the function above. gacalc writes it as a blend, with the cosine and the
# sine read from the coordinates of $\vec{\mathbf{a}}$ and $\vec{\mathbf{b}}$.
#
# **Check:** gacalc's rotation is the one above.

# %%
show_equal(naturalbasis.rotation_from_to(from_vector=a, to_vector=b)(x), rotated)

# %% [markdown]
# **Only the two directions matter.** Rescale $\vec{\mathbf{a}}$ and $\vec{\mathbf{b}}$
# by positive numbers $\mu$ and $\nu$ and the rotation is the same one.
#
# **Why:** a positive multiple of a vector has the same angle from the
# $\vec{\mathbf{e}}_1$ axis.
#
# **Check:**

# %%
mu: sympy.Symbol = sympy.Symbol("mu", positive=True)
nu: sympy.Symbol = sympy.Symbol("nu", positive=True)
show_equal(
    r"R_{\mu * \vec{\mathbf{a}}}^{\nu * \vec{\mathbf{b}}}(\vec{\mathbf{x}})",
    rotation_from_to(from_vector=G.from_real(mu) * a, to_vector=G.from_real(nu) * b)(x),
    rotated,
    r"R_{\vec{\mathbf{a}}}^{\vec{\mathbf{b}}}(\vec{\mathbf{x}})",
)

# %% [markdown]
# **Two turns are enough: $\vec{\mathbf{a}}$ to $\vec{\mathbf{e}}_1$, then
# $\vec{\mathbf{e}}_1$ to $\vec{\mathbf{b}}$.**
#
# **Why:** the first subtracts $\vec{\mathbf{a}}$'s angle and the second adds
# $\vec{\mathbf{b}}$'s, which together add the angle from $\vec{\mathbf{a}}$ to
# $\vec{\mathbf{b}}$.
#
# **Check:**

# %%
show_equal(
    r"R_{\vec{\mathbf{e}}_1}^{\vec{\mathbf{b}}}(R_{\vec{\mathbf{a}}}^{\vec{\mathbf{e}}_1}(\vec{\mathbf{x}}))",
    rotation_from_e_1(b)(rotation_to_e_1(a)(x)),
    rotated,
    r"R_{\vec{\mathbf{a}}}^{\vec{\mathbf{b}}}(\vec{\mathbf{x}})",
)

# %% [markdown]
# ## Project onto $\vec{\mathbf{a}}$, reject from $\vec{\mathbf{a}}$
#
# **Turn $\vec{\mathbf{a}}$ to $\vec{\mathbf{e}}_1$, project there, turn back.** Given:

# %%
projection_figures.given(a=a, x=x, values=values)

# %% [markdown]
# Turned, so that $\vec{\mathbf{a}}$ lies on the $\vec{\mathbf{e}}_1$ axis:

# %%
projection_figures.rotated(
    a=a,
    x=x,
    a_rotated=a_turned,
    x_rotated=x_turned,
    values=values,
)

# %% [markdown]
# Split there, where it is reading two coordinates:

# %%
projection_figures.base(
    a_rotated=a_turned,
    x_rotated=x_turned,
    along=project_onto_e_1(x_turned),
    values=values,
)

# %% [markdown]
# Turn back. The projection:


# %%
def project(onto: Vector) -> ComposableFunction[Vector]:
    R: InvertibleFunction[Vector] = rotation_from_e_1(onto)
    return ComposableFunction(
        lambda x: R(project_onto_e_1(inverse(R)(x))),
        latex_repr=function_label(
            r"\operatorname{proj}", [onto._repr_latex_().strip("$")]
        ),
        linearity=Linearity.LINEAR,
    )


project(onto=a)(x)

# %% [markdown]
# and the rejection:


# %%
def reject(away_from: Vector) -> ComposableFunction[Vector]:
    R: InvertibleFunction[Vector] = rotation_from_e_1(away_from)
    return ComposableFunction(
        lambda x: R(reject_from_e_1(inverse(R)(x))),
        latex_repr=function_label(
            r"\operatorname{rej}", [away_from._repr_latex_().strip("$")]
        ),
        linearity=Linearity.LINEAR,
    )


reject(away_from=a)(x)

# %%
figures.split(
    x=x,
    onto=a,
    projection=project(onto=a)(x),
    name=r"\vec{\mathbf{a}}",
    values=values,
)

# %% [markdown]
# **They add back to $\vec{\mathbf{x}}$. The projection is along $\vec{\mathbf{a}}$, and
# the rejection is perpendicular to it. Projecting twice changes nothing.**
#
# **Why:** the two parts of $\vec{\mathbf{x}}'$ add to $\vec{\mathbf{x}}'$, and the turn
# back is linear. It carries the $\vec{\mathbf{e}}_1$ axis to $\vec{\mathbf{a}}$'s line
# and keeps the right angle. A projection, turned to $\vec{\mathbf{e}}_1$, is already on
# the axis.
#
# **Check:** the sum.

# %%
(project(onto=a)(x) + reject(away_from=a)(x)).simplified()

# %% [markdown]
# **Check:** perpendicular.

# %%
show_perpendicular(project(onto=a)(x), reject(away_from=a)(x))

# %% [markdown]
# **Check:** twice.

# %%
show_equal(
    r"\operatorname{proj}_{\vec{\mathbf{a}}}(\operatorname{proj}_{\vec{\mathbf{a}}}(\vec{\mathbf{x}}))",
    project(onto=a)(project(onto=a)(x)),
    project(onto=a)(x),
    r"\operatorname{proj}_{\vec{\mathbf{a}}}(\vec{\mathbf{x}})",
)

# %% [markdown]
# **The two tests, for any $\vec{\mathbf{a}}$. $\vec{\mathbf{b}}$ is parallel to
# $\vec{\mathbf{a}}$ exactly when
# $\operatorname{rej}_{\vec{\mathbf{a}}}(\vec{\mathbf{b}}) = 0$, and perpendicular to
# $\vec{\mathbf{a}}$ exactly when
# $\operatorname{proj}_{\vec{\mathbf{a}}}(\vec{\mathbf{b}}) = 0$.**
#
# **Why:** turn $\vec{\mathbf{a}}$ to $\vec{\mathbf{e}}_1$. The turn is linear, so
# $k * \vec{\mathbf{a}}$ goes to a multiple of $\vec{\mathbf{e}}_1$ and back, and it
# keeps right angles. So $\vec{\mathbf{b}}$ is parallel or perpendicular to
# $\vec{\mathbf{a}}$ exactly when the turned $\vec{\mathbf{b}}'$ is to
# $\vec{\mathbf{e}}_1$, which the tests on the $\vec{\mathbf{e}}_1$ axis decide: the
# rejection of $\vec{\mathbf{b}}'$ is zero, or its projection is. Turned back, those two
# parts are $\operatorname{rej}_{\vec{\mathbf{a}}}(\vec{\mathbf{b}})$ and
# $\operatorname{proj}_{\vec{\mathbf{a}}}(\vec{\mathbf{b}})$, and a turn takes only the
# zero vector to zero.

# %%
figures.parallel_and_perpendicular(
    a=a,
    along=G.from_real(sympy.Rational(3, 2)) * a,
    across=rotate_90_degrees()(a),
    b=b,
    projection=project(onto=a)(b),
    values=values,
)

# %% [markdown]
# **Check:** the rejection of a multiple of $\vec{\mathbf{a}}$.

# %%
reject(away_from=a)(G.from_real(k) * a).simplified()

# %% [markdown]
# **Check:** the projection of a multiple of $\vec{\mathbf{a}}$'s quarter turn.

# %%
project(onto=a)(G.from_real(k) * rotate_90_degrees()(a)).simplified()

# %% [markdown]
# **Each test comes down to one number.** The rejection lies on the line of
# $R_{\pi/2}(\vec{\mathbf{a}})$; this is how many of $R_{\pi/2}(\vec{\mathbf{a}})$ it
# is:

# %%
sympy.factor(coordinate_along(reject(away_from=a)(b), along=rotate_90_degrees()(a)))

# %% [markdown]
# and the projection lies on $\vec{\mathbf{a}}$'s line; this is how many of
# $\vec{\mathbf{a}}$ it is:

# %%
sympy.factor(coordinate_along(project(onto=a)(b), along=a))

# %% [markdown]
# With $\vec{\mathbf{a}}$ not zero, **$\vec{\mathbf{b}}$ is parallel to
# $\vec{\mathbf{a}}$ exactly when $a_1 * b_2 - a_2 * b_1 = 0$, and perpendicular exactly
# when $a_1 * b_1 + a_2 * b_2 = 0$.** The two numbers come back in "The geometric
# product", with names.
#
# **As functions that answer yes or no:**


# %%
def is_parallel(a: Vector, b: Vector) -> bool:
    return reject(away_from=a)(b).simplified() == Vector.zero()


def is_perpendicular(a: Vector, b: Vector) -> bool:
    return project(onto=a)(b).simplified() == Vector.zero()


is_parallel(a, G.from_real(k) * a)

# %%
is_perpendicular(a, G.from_real(k) * rotate_90_degrees()(a))

# %% [markdown]
# For $\vec{\mathbf{a}}$ and $\vec{\mathbf{b}}$ with symbols for coordinates the answer
# depends on the coordinates, so a yes or no cannot give it: the two numbers above do.
# With the plot values:

# %%
is_parallel(at_values(a, values), at_values(b, values))

# %%
is_perpendicular(at_values(a, values), at_values(b, values))

# %% [markdown]
# **So everything perpendicular to $\vec{\mathbf{a}}$ is a multiple of
# $R_{\pi/2}(\vec{\mathbf{a}})$, and $\vec{\mathbf{x}}$ splits into a part along
# $\vec{\mathbf{a}}$ and a part across in only one way.**
#
# **Why:** a vector perpendicular to $\vec{\mathbf{a}}$ has no projection, so it is all
# rejection, and the rejection lies on the line of $R_{\pi/2}(\vec{\mathbf{a}})$. Then
# the difference of two splits of $\vec{\mathbf{x}}$ is parallel to $\vec{\mathbf{a}}$
# and perpendicular to it at once: its rejection and its projection are both zero, and
# it is their sum.

# %% [markdown]
# **In gacalc** the projection is `Vector.project(onto=a)(x)`, or as a method
# `x.projected_onto(a)`, and the rejection is `Vector.reject(away_from=a)(x)`,
# `x.rejected_away_from(a)`. gacalc does not turn anything: it computes both with the
# geometric product, by the formulas in "The same operations, as products" below.
#
# **Check:** gacalc's projection is the one above.

# %%
show_equal(
    r"\text{gacalc's projection}",
    Vector.project(onto=a)(x),
    project(onto=a)(x),
    r"\operatorname{proj}_{\vec{\mathbf{a}}}(\vec{\mathbf{x}})",
)

# %% [markdown]
# **Check:** gacalc's rejection is the one above.

# %%
show_equal(
    r"\text{gacalc's rejection}",
    Vector.reject(away_from=a)(x),
    reject(away_from=a)(x),
    r"\operatorname{rej}_{\vec{\mathbf{a}}}(\vec{\mathbf{x}})",
)

# %% [markdown]
# **Onto $\vec{\mathbf{e}}_1$, this projection is the one the section on
# $\vec{\mathbf{e}}_1$ started from.**
#
# **Why:** the rotation from $\vec{\mathbf{e}}_1$ to $\vec{\mathbf{e}}_1$ moves nothing.
#
# **Check:**

# %%
show_equal(
    r"\text{by turning}",
    project(onto=1 * e_1)(x),
    project_onto_e_1(x),
    r"\text{by keeping the first coordinate}",
)

# %% [markdown]
# **A projection has no inverse.** Add any multiple of $R_{\pi/2}(\vec{\mathbf{a}})$ to
# $\vec{\mathbf{x}}$ and the projection onto $\vec{\mathbf{a}}$ is the same: two inputs
# share one output, so nothing can say which one it came from. That is why `project` is
# a `ComposableFunction` and not an `InvertibleFunction`.
#
# **Check:**

# %%
show_equal(
    r"\operatorname{proj}_{\vec{\mathbf{a}}}(\vec{\mathbf{x}} + k * R_{\pi/2}(\vec{\mathbf{a}}))",
    project(onto=a)(x + G.from_real(k) * rotate_90_degrees()(a)),
    project(onto=a)(x),
    r"\operatorname{proj}_{\vec{\mathbf{a}}}(\vec{\mathbf{x}})",
)

# %% [markdown]
# ## Reflect across $\vec{\mathbf{a}}$
#
# The pictures from here on use an $\vec{\mathbf{x}}$ in quadrant II, which keeps the
# vectors apart.


# %%
values = [
    *values_for(a, [2, 1]),
    *values_for(b, [1, 2]),
    *values_for(x, [-3, 2]),
    (theta, sympy.pi / 3),
]

# %% [markdown]
#
# **Keep the projection, flip the rejection:**


# %%
def reflect(across: Vector) -> InvertibleFunction[Vector]:
    label: str = function_label(
        r"\operatorname{ref}", [across._repr_latex_().strip("$")]
    )
    return InvertibleFunction(
        func=lambda x: (
            project(onto=across)(x) - reject(away_from=across)(x)
        ).simplified(),
        latex_repr=label,
        inverse=lambda x: (
            project(onto=across)(x) - reject(away_from=across)(x)
        ).simplified(),
        latex_repr_inv=label,
        linearity=Linearity.LINEAR,
    )


reflect(across=a)(x)

# %% [markdown]
# The same three steps as the projection. Given $\vec{\mathbf{x}}$ and the mirror line
# through $\vec{\mathbf{a}}$:

# %%
reflection_figures.given(x=x, a=a, values=values)

# %% [markdown]
# Turned so that $\vec{\mathbf{a}}$ lies on the $\vec{\mathbf{e}}_1$ axis, the flip
# negates the second coordinate:

# %%
x_flipped: Vector = project_onto_e_1(x_turned) - reject_from_e_1(x_turned)
x_flipped

# %%
reflection_figures.flip(
    x_aligned=x_turned, a_aligned=a_turned, flipped=x_flipped, values=values
)

# %% [markdown]
# Turned back:

# %%
reflection_figures.back(x=x, a=a, reflection=reflect(across=a)(x), values=values)

# %% [markdown]
# As the projection plus the rejection turned around:

# %%
reflection_figures.parts(
    x=x,
    a=a,
    projection=project(onto=a)(x),
    reflection=reflect(across=a)(x),
    values=values,
)

# %% [markdown]
# **It is twice the projection, less $\vec{\mathbf{x}}$:**
# $2 * \operatorname{proj}_{\vec{\mathbf{a}}}(\vec{\mathbf{x}}) - \vec{\mathbf{x}}$.
#
# **Why:** the rejection is $\vec{\mathbf{x}}$ minus the projection, and the reflection
# is the projection minus the rejection.

# %%
reflection_by_doubling: Vector = (2 * project(onto=a)(x) - x).simplified()
reflection_by_doubling

# %%
figures.twice_projection(
    x=x,
    a=a,
    projection=project(onto=a)(x),
    reflection=reflection_by_doubling,
    values=values,
)

# %% [markdown]
# **Check:**

# %%
show_equal(reflection_by_doubling, reflect(across=a)(x))

# %% [markdown]
# **It keeps lengths, and twice changes nothing.**
#
# **Why:** $\vec{\mathbf{x}}$ and its reflection are the hypotenuses of two right
# triangles with the same legs. The reflection's part along $\vec{\mathbf{a}}$ is the
# same projection and its part across is the flipped rejection, so flipping again gives
# $\vec{\mathbf{x}}$.
#
# **Check:** the length, squared.

# %%
show_equal(reflect(across=a)(x).magnitude_squared(), x.magnitude_squared())

# %% [markdown]
# **Check:** twice.

# %%
show_equal(
    r"\operatorname{ref}_{\vec{\mathbf{a}}}(\operatorname{ref}_{\vec{\mathbf{a}}}(\vec{\mathbf{x}}))",
    reflect(across=a)(reflect(across=a)(x)),
    x,
    r"\vec{\mathbf{x}}",
)

# %% [markdown]
# **In gacalc** the reflection is `Vector.reflect(across=a)(x)`, or as a method
# `x.reflected_across(a)`, and gacalc defines it as it is defined here: the projection
# minus the rejection.
#
# **Check:** gacalc's reflection is the one above.

# %%
show_equal(Vector.reflect(across=a)(x), reflect(across=a)(x))

# %% [markdown]
# **The mirror, described by the line across it.** Reflecting across
# $R_{\pi/2}(\vec{\mathbf{a}})$ is the negative of reflecting across
# $\vec{\mathbf{a}}$.
#
# **Why:** the two lines are perpendicular, so the part of $\vec{\mathbf{x}}$ along one
# is its part across the other. The projection and the rejection exchange roles, and
# the reflection, one minus the other, changes sign.

# %%
across_quarter_turn: Vector = reflect(across=rotate_90_degrees()(a))(x)
across_quarter_turn

# %%
reflection_figures.back(
    x=x, a=rotate_90_degrees()(a), reflection=across_quarter_turn, values=values
)

# %% [markdown]
# **Check:**

# %%
show_equal(
    r"\operatorname{ref}_{R_{\pi/2}(\vec{\mathbf{a}})}(\vec{\mathbf{x}})",
    across_quarter_turn,
    -1 * reflect(across=a)(x),
    r"-1 * \operatorname{ref}_{\vec{\mathbf{a}}}(\vec{\mathbf{x}})",
)

# %% [markdown]
# ## The geometric product
#
# **Measure $\vec{\mathbf{b}}$ against $\vec{\mathbf{a}}$:** turned with
# $\vec{\mathbf{a}}$ to $\vec{\mathbf{e}}_1$, it reaches $b'_1$ along $\vec{\mathbf{a}}$
# and $b'_2$ across.

# %%
b_turned: Vector = inverse(rotation_from_e_1(a))(b)
b_turned

# %%
landed_figures.landed(
    b=b,
    a=a,
    b_landed=b_turned,
    a_landed=a_turned,
    along=project_onto_e_1(b_turned),
    values=values,
)

# %% [markdown]
# The same two numbers, read where $\vec{\mathbf{a}}$ and $\vec{\mathbf{b}}$ are:

# %%
product_figures.product(a=a, b=b, foot=project(onto=a)(b), values=values)

# %% [markdown]
# **Keep both numbers, times $|\vec{\mathbf{a}}|$, and mark the one across with
# $\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2$:**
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
# **Read with coordinates,** the turn back gives $b'_1 = (a_1 * b_1 + a_2 * b_2) /
# |\vec{\mathbf{a}}|$ and $b'_2 = (a_1 * b_2 - a_2 * b_1) / |\vec{\mathbf{a}}|$, so
#
# $$\vec{\mathbf{a}} * \vec{\mathbf{b}} = (a_1 * b_1 + a_2 * b_2) + (a_1 * b_2 - a_2 * b_1) * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2$$
#
# which also says what the product is when $\vec{\mathbf{a}}$ is zero.
#
# **Read with the angle $\theta$ from $\vec{\mathbf{a}}$ to $\vec{\mathbf{b}}$,** the
# turn keeps $\vec{\mathbf{b}}$'s length and that angle, so
# $\vec{\mathbf{b}}' = |\vec{\mathbf{b}}| * (\cos(\theta) * \vec{\mathbf{e}}_1 + \sin(\theta) * \vec{\mathbf{e}}_2)$
# and
#
# $$\vec{\mathbf{a}} * \vec{\mathbf{b}} = |\vec{\mathbf{a}}| * |\vec{\mathbf{b}}| * (\cos(\theta) + \sin(\theta) * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2)$$
#
# **Check** of the second reading, with $R_\theta(\vec{\mathbf{a}})$ as the vector at
# the angle $\theta$ from $\vec{\mathbf{a}}$:

# %%
show_equal(
    a * rotation_by(theta)(a),
    G.from_real(a.magnitude_squared())
    * (G.from_real(sympy.cos(theta)) + G.from_real(sympy.sin(theta)) * (e_1 * e_2)),
)

# %% [markdown]
# **The plain number is the dot,
# $\vec{\mathbf{a}} \cdot \vec{\mathbf{b}} = |\vec{\mathbf{a}}| * |\vec{\mathbf{b}}| * \cos(\theta)$:**
# $|\vec{\mathbf{a}}|$ times the signed length of $\vec{\mathbf{b}}$'s projection onto
# $\vec{\mathbf{a}}$. It is the same in either order.
#
# **Why** the same: the order of the two vectors changes the sign of $\theta$ only,
# and $\cos(-\theta) = \cos(\theta)$.

# %%
a.dot(b)

# %%
dot_figures.vectors(a=a, b=b, along=project(onto=a)(b), values=values)

# %% [markdown]
# **It is $0$ exactly when the two are perpendicular.**
#
# **Why:** it is $|\vec{\mathbf{a}}|$ times the signed length of the projection, and
# $\vec{\mathbf{b}}$ is perpendicular to $\vec{\mathbf{a}}$ exactly when that projection
# is zero. Pythagoras says the same:
# $|\vec{\mathbf{a}} + \vec{\mathbf{b}}|^2 = |\vec{\mathbf{a}}|^2 + |\vec{\mathbf{b}}|^2 + 2 * (\vec{\mathbf{a}} \cdot \vec{\mathbf{b}})$,
# by expanding the squares of the coordinates.
#
# **Check:**

# %%
show_equal(
    (a + b).magnitude_squared(),
    a.magnitude_squared() + b.magnitude_squared() + 2 * a.dot(b).scalar_part(),
)

# %% [markdown]
# **Lagrange's identity:** the dot squared, plus the square of the number across, is the
# product of the squared lengths:
#
# $$(\vec{\mathbf{a}} \cdot \vec{\mathbf{b}})^2 + (a_1 * b_2 - a_2 * b_1)^2 = |\vec{\mathbf{a}}|^2 * |\vec{\mathbf{b}}|^2$$
#
# **Why:** the two numbers are $|\vec{\mathbf{a}}| * |\vec{\mathbf{b}}| * \cos(\theta)$
# and $|\vec{\mathbf{a}}| * |\vec{\mathbf{b}}| * \sin(\theta)$, and
# $\cos(\theta)^2 + \sin(\theta)^2 = 1$.
#
# **Check** with coordinates, for any two vectors, zero ones included:

# %%
# twin: GacalcProofs.lagrange_2d
show_equal(
    r"(\vec{\mathbf{a}} \cdot \vec{\mathbf{b}})^2 + (a_1 * b_2 - a_2 * b_1)^2",
    a.dot(b).scalar_part() ** 2
    + (coordinate_1(a) * coordinate_2(b) - coordinate_2(a) * coordinate_1(b)) ** 2,
    a.magnitude_squared() * b.magnitude_squared(),
    r"|\vec{\mathbf{a}}|^2 * |\vec{\mathbf{b}}|^2",
)

# %% [markdown]
# **The rest is the wedge,
# $\vec{\mathbf{a}} \wedge \vec{\mathbf{b}} = |\vec{\mathbf{a}}| * |\vec{\mathbf{b}}| * \sin(\theta) * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2$:**
# base $|\vec{\mathbf{a}}|$ times height $|\vec{\mathbf{b}}| * \sin(\theta)$, the area
# of the parallelogram, with a sign for which way round $\vec{\mathbf{a}}$ turns to
# $\vec{\mathbf{b}}$.

# %%
a ^ b

# %%
figures.area(
    first=a,
    second=b,
    first_name=r"\vec{\mathbf{a}}",
    second_name=r"\vec{\mathbf{b}}",
    values=values,
)

# %% [markdown]
# **The triangle of the two vectors is half of it.**
#
# **Why:** the diagonal cuts the parallelogram into two triangles with the same three
# sides.

# %%
figures.half_area(a=a, b=b, values=values)

# %% [markdown]
# **Swapping the two flips its sign.**
#
# **Why:** the angle from $\vec{\mathbf{b}}$ to $\vec{\mathbf{a}}$ is $-\theta$.

# %%
b ^ a

# %%
figures.area(
    first=b,
    second=a,
    first_name=r"\vec{\mathbf{b}}",
    second_name=r"\vec{\mathbf{a}}",
    values=values,
)

# %% [markdown]
# **Check:** the two orders, added.

# %%
(a ^ b) + (b ^ a)

# %% [markdown]
# **It is $0$ exactly when the two are parallel.** So
# $\vec{\mathbf{a}} \wedge \vec{\mathbf{a}} = 0$.
#
# **Why:** its number is $|\vec{\mathbf{a}}|$ times $b'_2$, the signed length of the
# rejection, and $\vec{\mathbf{b}}$ is parallel to $\vec{\mathbf{a}}$ exactly when that
# rejection is zero.

# %%
a ^ a

# %% [markdown]
# **In the other order the product is
# $\vec{\mathbf{b}} * \vec{\mathbf{a}} = \vec{\mathbf{a}} \cdot \vec{\mathbf{b}} - \vec{\mathbf{a}} \wedge \vec{\mathbf{b}}$.**
# So the dot is half the sum of the two orders, and the wedge half the difference.
#
# **Why:** swapping the two keeps the dot and flips the wedge, as shown above. Add the
# two orders and the wedges cancel; subtract them and the dots do.

# %%
b * a

# %% [markdown]
# **Check:** half the sum is the dot.

# %%
show_equal(
    r"\frac{1}{2} * (\vec{\mathbf{a}} * \vec{\mathbf{b}} + \vec{\mathbf{b}} * \vec{\mathbf{a}})",
    G.from_real(sympy.Rational(1, 2)) * (a * b + b * a),
    a.dot(b),
    r"\vec{\mathbf{a}} \cdot \vec{\mathbf{b}}",
)

# %% [markdown]
# **Check:** half the difference is the wedge.

# %%
show_equal(
    r"\frac{1}{2} * (\vec{\mathbf{a}} * \vec{\mathbf{b}} - \vec{\mathbf{b}} * \vec{\mathbf{a}})",
    G.from_real(sympy.Rational(1, 2)) * (a * b - b * a),
    a ^ b,
    r"\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}",
)

# %% [markdown]
# **The two tests, as products.** The dot and the wedge are the two numbers of the
# second test, each times $|\vec{\mathbf{a}}|^2$:
#
# - **parallel** exactly when $\vec{\mathbf{a}} \wedge \vec{\mathbf{b}} = 0$, which is
#   $\sin(\theta) = 0$;
# - **perpendicular** exactly when $\vec{\mathbf{a}} \cdot \vec{\mathbf{b}} = 0$, which
#   is $\cos(\theta) = 0$.
#
# **Check:** the dot is $|\vec{\mathbf{a}}|^2$ times how many of $\vec{\mathbf{a}}$ the
# projection is.

# %%
show_equal(
    a.dot(b).scalar_part(),
    a.magnitude_squared() * coordinate_along(project(onto=a)(b), along=a),
)

# %% [markdown]
# **Check:** the wedge's number is $|\vec{\mathbf{a}}|^2$ times how many of
# $R_{\pi/2}(\vec{\mathbf{a}})$ the rejection is.

# %%
show_equal(
    (a ^ b).coefficient(e_12),
    a.magnitude_squared()
    * coordinate_along(reject(away_from=a)(b), along=rotate_90_degrees()(a)),
)

# %% [markdown]
# **Read on the product itself: parallel vectors commute, and perpendicular vectors
# change sign when swapped.**
#
# **Why:** for parallel vectors the wedge is $0$, so
# $\vec{\mathbf{a}} * \vec{\mathbf{b}}$ is the dot alone, the same in either order. For
# perpendicular vectors the dot is $0$, so $\vec{\mathbf{a}} * \vec{\mathbf{b}}$ is the
# wedge alone, which flips. And each is a test, by the half sum and half difference
# above:
# $\vec{\mathbf{a}} * \vec{\mathbf{b}} - \vec{\mathbf{b}} * \vec{\mathbf{a}} = 2 * (\vec{\mathbf{a}} \wedge \vec{\mathbf{b}})$
# and
# $\vec{\mathbf{a}} * \vec{\mathbf{b}} + \vec{\mathbf{b}} * \vec{\mathbf{a}} = 2 * (\vec{\mathbf{a}} \cdot \vec{\mathbf{b}})$.
#
# **Check:** $\vec{\mathbf{a}}$ commutes with a multiple of itself.

# %%
show_equal(
    r"\vec{\mathbf{a}} * (k * \vec{\mathbf{a}})",
    a * (G.from_real(k) * a),
    (G.from_real(k) * a) * a,
    r"(k * \vec{\mathbf{a}}) * \vec{\mathbf{a}}",
)

# %% [markdown]
# **Check:** $\vec{\mathbf{a}}$ times a multiple of its quarter turn is the negative of
# the two swapped.

# %%
show_equal(
    r"\vec{\mathbf{a}} * (k * R_{\pi/2}(\vec{\mathbf{a}}))",
    a * (G.from_real(k) * rotate_90_degrees()(a)),
    -1 * ((G.from_real(k) * rotate_90_degrees()(a)) * a),
    r"-1 * ((k * R_{\pi/2}(\vec{\mathbf{a}})) * \vec{\mathbf{a}})",
)

# %% [markdown]
# **In gacalc** the two tests are `a.is_parallel_to(b)`, which asks whether the wedge
# is zero, and `a.is_orthogonal_to(b)`, which asks whether the dot is. They answer as
# `is_parallel` and `is_perpendicular` above do.

# %%
a.is_parallel_to(G.from_real(k) * a)

# %%
a.is_orthogonal_to(G.from_real(k) * rotate_90_degrees()(a))

# %%
at_values(a, values).is_parallel_to(at_values(b, values))

# %%
at_values(a, values).is_orthogonal_to(at_values(b, values))

# %% [markdown]
# **Lagrange's identity again, with the wedge:** the number across is the wedge's
# number, so the dot squared plus the area squared is
# $|\vec{\mathbf{a}}|^2 * |\vec{\mathbf{b}}|^2$.

# %% [markdown]
# **In gacalc** the product is `a * b`, the dot is `a.dot(b)` and the wedge is `a ^ b`,
# as written above. The signed area, the number in the wedge, is `a.signed_area(b)`.
#
# **Check:** gacalc's signed area is the wedge's coefficient.

# %%
show_equal(
    r"\text{gacalc's signed area}",
    a.signed_area(b),
    (a ^ b).coefficient(e_12),
    r"\text{the wedge's coefficient}",
)

# %% [markdown]
# **$\vec{\mathbf{a}}$ times $\vec{\mathbf{b}}$'s projection is the dot, and
# $\vec{\mathbf{a}}$ times $\vec{\mathbf{b}}$'s rejection is the wedge:**
#
# $$\vec{\mathbf{a}} * \operatorname{proj}_{\vec{\mathbf{a}}}(\vec{\mathbf{b}}) = \vec{\mathbf{a}} \cdot \vec{\mathbf{b}}, \quad \vec{\mathbf{a}} * \operatorname{rej}_{\vec{\mathbf{a}}}(\vec{\mathbf{b}}) = \vec{\mathbf{a}} \wedge \vec{\mathbf{b}}$$
#
# **Why:** measured against $\vec{\mathbf{a}}$, the projection reaches $b'_1$ along and
# $0$ across, and the rejection reaches $0$ along and $b'_2$ across. The product keeps
# both numbers, so each of the two keeps one.
#
# **Check:** the part along.

# %%
show_equal(
    r"\vec{\mathbf{a}} * \operatorname{proj}_{\vec{\mathbf{a}}}(\vec{\mathbf{b}})",
    a * project(onto=a)(b),
    a.dot(b),
    r"\vec{\mathbf{a}} \cdot \vec{\mathbf{b}}",
)

# %% [markdown]
# **Check:** the part across.

# %%
show_equal(
    r"\vec{\mathbf{a}} * \operatorname{rej}_{\vec{\mathbf{a}}}(\vec{\mathbf{b}})",
    a * reject(away_from=a)(b),
    a ^ b,
    r"\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}",
)

# %% [markdown]
# **Measured the other way, $\vec{\mathbf{a}}$ against $\vec{\mathbf{b}}$, the dot is
# the same and the area has the other sign.**
#
# **Check:** the part across, the other way.

# %%
show_equal(
    r"\vec{\mathbf{b}} * \operatorname{rej}_{\vec{\mathbf{b}}}(\vec{\mathbf{a}})",
    b * reject(away_from=b)(a),
    -1 * (a ^ b),
    r"-1 * (\vec{\mathbf{a}} \wedge \vec{\mathbf{b}})",
)

# %% [markdown]
# **The formulas for the cosine and the sine of a difference are the product of two unit
# vectors.** Take the unit vectors at the angles $\alpha$ and $\beta$. The angle from
# the first to the second is $\beta - \alpha$, so by the reading with the angle their
# product is $\cos(\beta - \alpha) + \sin(\beta - \alpha) * I$. By the reading with
# coordinates it is

# %%
unit_at_alpha: Vector = (
    G.from_real(sympy.cos(alpha)) * e_1 + G.from_real(sympy.sin(alpha)) * e_2
)
unit_at_beta: Vector = (
    G.from_real(sympy.cos(beta)) * e_1 + G.from_real(sympy.sin(beta)) * e_2
)
unit_at_alpha * unit_at_beta

# %% [markdown]
# The two readings are one product, so
# $\cos(\beta - \alpha) = \cos(\alpha) * \cos(\beta) + \sin(\alpha) * \sin(\beta)$ and
# $\sin(\beta - \alpha) = \cos(\alpha) * \sin(\beta) - \sin(\alpha) * \cos(\beta)$.
#
# **Check:**

# %%
show_equal(
    r"\hat{\mathbf{u}}_\alpha * \hat{\mathbf{u}}_\beta",
    unit_at_alpha * unit_at_beta,
    G.from_real(sympy.cos(beta - alpha))
    + G.from_real(sympy.sin(beta - alpha)) * (e_1 * e_2),
    r"\cos(\beta - \alpha) + \sin(\beta - \alpha) * I",
)

# %% [markdown]
# **The angle from $\vec{\mathbf{a}}$ to $\vec{\mathbf{b}}$ is read from the two
# numbers, and there is exactly one.** Divide the product by
# $|\vec{\mathbf{a}}| * |\vec{\mathbf{b}}|$ and the dot and the wedge's number become
# $\cos(\theta)$ and $\sin(\theta)$. By Lagrange's identity their squares add to $1$:
# they are a point of the unit circle, and a point of the unit circle is at one angle
# between $-\pi$ and $\pi$. `atan2` reads that angle from the two numbers.

# %%
angle_a_to_b: sympy.Expr = sympy.atan2(
    (a ^ b).coefficient(e_12), a.dot(b).scalar_part()
)
angle_a_to_b

# %% [markdown]
# At the plot values:

# %%
at_values(angle_a_to_b, values)

# %% [markdown]
# **Check,** at the plot values: turned by that angle, $\vec{\mathbf{a}}$ points along
# $\vec{\mathbf{b}}$. Each side is scaled by the other's length, so the two are the
# same vector.

# %%
show_equal(
    r"|\vec{\mathbf{b}}| * R_\theta(\vec{\mathbf{a}})",
    at_values(G.from_real(b.magnitude()) * rotation_by(angle_a_to_b)(a), values),
    at_values(G.from_real(a.magnitude()) * b, values),
    r"|\vec{\mathbf{a}}| * \vec{\mathbf{b}}",
)

# %% [markdown]
# **A triangle's area from its three corners.** With corners $\vec{\mathbf{a}}$,
# $\vec{\mathbf{b}}$ and $\vec{\mathbf{x}}$, wedge the two sides that leave
# $\vec{\mathbf{a}}$ and halve. **The surveyor's formula** gets the same area from the
# corners themselves, each wedged with the next:
#
# $$(\vec{\mathbf{b}} - \vec{\mathbf{a}}) \wedge (\vec{\mathbf{x}} - \vec{\mathbf{a}}) = \vec{\mathbf{a}} \wedge \vec{\mathbf{b}} + \vec{\mathbf{b}} \wedge \vec{\mathbf{x}} + \vec{\mathbf{x}} \wedge \vec{\mathbf{a}}$$
#
# **Why:** the wedge distributes, $\vec{\mathbf{a}} \wedge \vec{\mathbf{a}} = 0$, and
# swapping flips the sign.

# %%
sides_wedge: Bivector = (b - a) ^ (x - a)
sides_wedge

# %%
landed_figures.triangle(a=a, b=b, c=x, area=sides_wedge.magnitude() / 2, values=values)

# %% [markdown]
# **Check:**

# %%
show_equal(
    r"(\vec{\mathbf{b}} - \vec{\mathbf{a}}) \wedge (\vec{\mathbf{x}} - \vec{\mathbf{a}})",
    sides_wedge,
    (a ^ b) + (b ^ x) + (x ^ a),
    r"\vec{\mathbf{a}} \wedge \vec{\mathbf{b}} + \vec{\mathbf{b}} \wedge \vec{\mathbf{x}} + \vec{\mathbf{x}} \wedge \vec{\mathbf{a}}",
)

# %% [markdown]
# **In gacalc** the cosine and the sine of the angle from $\vec{\mathbf{a}}$ to
# $\vec{\mathbf{b}}$ are `a.cosine(b)` and `a.sine(b)`: the dot and the signed area,
# each over $|\vec{\mathbf{a}}| * |\vec{\mathbf{b}}|$.

# %%
a.cosine(b)

# %%
a.sine(b)

# %% [markdown]
# **Check:** their squares add to $1$.

# %%
show_equal(
    r"\cos(\theta)^2 + \sin(\theta)^2",
    sympy.sympify(a.cosine(b)) ** 2 + sympy.sympify(a.sine(b)) ** 2,
    1,
    r"1",
)

# %% [markdown]
# **The area without its sign** is `a.area(b)`, the same in either order, and
# `a.abs_sin(b)` is the sine without its sign.

# %%
a.area(b)

# %% [markdown]
# **Check:** the two orders.

# %%
show_equal(
    r"\text{the area of } \vec{\mathbf{a}}, \vec{\mathbf{b}}",
    a.area(b),
    b.area(a),
    r"\text{the area of } \vec{\mathbf{b}}, \vec{\mathbf{a}}",
)

# %% [markdown]
# ## The rules for $\vec{\mathbf{e}}_1$ and $\vec{\mathbf{e}}_2$
#
# Put $\vec{\mathbf{e}}_1$ and $\vec{\mathbf{e}}_2$ into that definition. **A unit
# vector times itself is $1$:**

# %%
e_1 * e_1

# %%
e_2 * e_2

# %% [markdown]
# **Swapping the two flips the sign.** Along $\vec{\mathbf{e}}_2$, $\vec{\mathbf{e}}_1$
# reaches $0$; across, measured along $\vec{\mathbf{e}}_2$'s quarter turn
# $-\vec{\mathbf{e}}_1$, it reaches $-1$:

# %%
e_2 * e_1

# %%
figures.area(
    first=1 * e_1,
    second=1 * e_2,
    first_name=r"\vec{\mathbf{e}}_1",
    second_name=r"\vec{\mathbf{e}}_2",
    values=values,
)

# %%
figures.area(
    first=1 * e_2,
    second=1 * e_1,
    first_name=r"\vec{\mathbf{e}}_2",
    second_name=r"\vec{\mathbf{e}}_1",
    values=values,
)

# %% [markdown]
# **The product distributes over a sum,**
# $\vec{\mathbf{a}} * (\vec{\mathbf{b}} + \vec{\mathbf{x}}) = \vec{\mathbf{a}} * \vec{\mathbf{b}} + \vec{\mathbf{a}} * \vec{\mathbf{x}}$,
# and the same on the other side.
#
# **Why:** in the coordinate reading, every term has one coordinate of each vector. In
# the picture, projections add.

# %%
# a longer pair than the shared one, so the two shadows are apart
spread_values: list[tuple[sympy.Symbol, Real]] = [
    *values_for(a, [3, 1]),
    *values_for(b, [1, 3]),
    *values_for(x, [3, 0]),
]
figures.shadows(
    a=a,
    b=b,
    x=x,
    b_projection=project(onto=a)(b),
    sum_projection=project(onto=a)(b + x),
    values=spread_values,
)

# %% [markdown]
# **Check:**

# %%
show_equal(a * (b + x), a * b + a * x)

# %% [markdown]
# **So multiplying every term by every term, with those rules, gives the same product.**
# At the plot values:

# %%
show_mult(at_values(a, values), at_values(b, values))

# %% [markdown]
# With symbols:

# %%
show_mult(a, b)

# %% [markdown]
# **The same thing as a proof, one step at a time.** Each line says why it equals the
# line above it.

# %%
a_1: Real = coordinate_1(a)
a_2: Real = coordinate_2(a)
b_1: Real = coordinate_1(b)
b_2: Real = coordinate_2(b)
# twin: GacalcProofs.Gn.Dim2.mul_coords
show_proof(
    r"\vec{\mathbf{a}} * \vec{\mathbf{b}}",
    a * b,
    (
        r"(a_1 * \vec{\mathbf{e}}_1 + a_2 * \vec{\mathbf{e}}_2) * (b_1 * \vec{\mathbf{e}}_1 + b_2 * \vec{\mathbf{e}}_2)",
        (G.from_real(a_1) * e_1 + G.from_real(a_2) * e_2)
        * (G.from_real(b_1) * e_1 + G.from_real(b_2) * e_2),
        r"each vector in coordinates",
    ),
    (
        r"(a_1 * \vec{\mathbf{e}}_1) * (b_1 * \vec{\mathbf{e}}_1) + (a_1 * \vec{\mathbf{e}}_1) * (b_2 * \vec{\mathbf{e}}_2)"
        r" + (a_2 * \vec{\mathbf{e}}_2) * (b_1 * \vec{\mathbf{e}}_1) + (a_2 * \vec{\mathbf{e}}_2) * (b_2 * \vec{\mathbf{e}}_2)",
        (G.from_real(a_1) * e_1) * (G.from_real(b_1) * e_1)
        + (G.from_real(a_1) * e_1) * (G.from_real(b_2) * e_2)
        + (G.from_real(a_2) * e_2) * (G.from_real(b_1) * e_1)
        + (G.from_real(a_2) * e_2) * (G.from_real(b_2) * e_2),
        r"the product distributes over a sum",
    ),
    (
        r"a_1 * b_1 * (\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_1) + a_1 * b_2 * (\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2)"
        r" + a_2 * b_1 * (\vec{\mathbf{e}}_2 * \vec{\mathbf{e}}_1) + a_2 * b_2 * (\vec{\mathbf{e}}_2 * \vec{\mathbf{e}}_2)",
        G.from_real(a_1 * b_1) * (e_1 * e_1)
        + G.from_real(a_1 * b_2) * (e_1 * e_2)
        + G.from_real(a_2 * b_1) * (e_2 * e_1)
        + G.from_real(a_2 * b_2) * (e_2 * e_2),
        r"numbers move to the front",
    ),
    (
        r"a_1 * b_1 * 1 + a_1 * b_2 * (\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2)"
        r" - a_2 * b_1 * (\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2) + a_2 * b_2 * 1",
        G.from_real(a_1 * b_1)
        + G.from_real(a_1 * b_2) * (e_1 * e_2)
        - G.from_real(a_2 * b_1) * (e_1 * e_2)
        + G.from_real(a_2 * b_2),
        r"the rules for $\vec{\mathbf{e}}_1$ and $\vec{\mathbf{e}}_2$",
    ),
    (
        r"(a_1 * b_1 + a_2 * b_2) + (a_1 * b_2 - a_2 * b_1) * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2",
        G.from_real(a_1 * b_1 + a_2 * b_2)
        + G.from_real(a_1 * b_2 - a_2 * b_1) * (e_1 * e_2),
        r"collect the numbers, and collect the areas",
    ),
)

# %% [markdown]
# **Check:** it is the product built above.

# %%
show_equal(
    r"\text{the product built above}",
    product,
    a * b,
    r"\vec{\mathbf{a}} * \vec{\mathbf{b}}",
)

# %% [markdown]
# ## More than two factors
#
# **This is a definition.** A product of two vectors is a number plus an area, so a
# third factor needs products of those. Call $\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2$
# by the name $I$. The four pieces $1$, $\vec{\mathbf{e}}_1$, $\vec{\mathbf{e}}_2$ and
# $I$ multiply by the three rules above, a row times a column:
#
# | | $1$ | $\vec{\mathbf{e}}_1$ | $\vec{\mathbf{e}}_2$ | $I$ |
# | -- | -- | -- | -- | -- |
# | $1$ | $1$ | $\vec{\mathbf{e}}_1$ | $\vec{\mathbf{e}}_2$ | $I$ |
# | $\vec{\mathbf{e}}_1$ | $\vec{\mathbf{e}}_1$ | $1$ | $I$ | $\vec{\mathbf{e}}_2$ |
# | $\vec{\mathbf{e}}_2$ | $\vec{\mathbf{e}}_2$ | $-I$ | $1$ | $-\vec{\mathbf{e}}_1$ |
# | $I$ | $I$ | $-\vec{\mathbf{e}}_2$ | $\vec{\mathbf{e}}_1$ | $-1$ |
#
# and sums multiply by distributing.
#
# **Grouping does not matter.**
#
# **Why:** the product is linear in each factor, so it is enough that grouping does not
# matter for the four pieces, and that is a finite list read off the table. The check
# runs all of it at once.
#
# **Check:**

# %%
show_equal((x * a) * b, x * (a * b))

# %% [markdown]
# **$I$ on the right is the quarter turn,** by distributing and the table:

# %%
x * (e_1 * e_2)

# %% [markdown]
# This is how gacalc defines its quarter turn, `x.rotate_90_degrees()`.
#
# **Check:** $\vec{\mathbf{x}} * I$ is the quarter turn built from coordinates.

# %%
show_equal(
    r"\vec{\mathbf{x}} * (\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2)",
    x * (e_1 * e_2),
    rotate_90_degrees()(x),
    r"R_{\pi/2}(\vec{\mathbf{x}})",
)

# %% [markdown]
# **On the left it is the quarter turn the other way,**
# $I * \vec{\mathbf{x}} = -(\vec{\mathbf{x}} * I)$:

# %%
(e_1 * e_2) * x + x * (e_1 * e_2)

# %% [markdown]
# **What $I$ is.** $I = \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2$ is the unit of area:
# the square on the two basis vectors, turning from $\vec{\mathbf{e}}_1$ to
# $\vec{\mathbf{e}}_2$.

# %%
show(e_1 * e_2)

# %% [markdown]
# **$I * I = -1$.** Each step is one of the rules: grouping does not matter, two
# perpendicular basis vectors change sign when swapped, and a basis vector times itself
# is $1$.

# %%
show_equal(
    r"I * I",
    r"\vec{\mathbf{e}}_1 * (\vec{\mathbf{e}}_2 * \vec{\mathbf{e}}_1)"
    r" * \vec{\mathbf{e}}_2",
    r"-1 * (\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_1)"
    r" * (\vec{\mathbf{e}}_2 * \vec{\mathbf{e}}_2)",
    r"-1 * 1 * 1",
    (e_1 * e_2) * (e_1 * e_2),
)

# %% [markdown]
# Two quarter turns are a half turn, and a half turn multiplies a vector by $-1$: that
# is the same fact, read on the plane.
#
# **So $I$ is the $i$ of the complex numbers.** A number plus a multiple of $I$
# multiplies as a complex number does:

# %%
p_1: sympy.Symbol
p_2: sympy.Symbol
q_1: sympy.Symbol
q_2: sympy.Symbol
p_1, p_2, q_1, q_2 = sympy.symbols("p_1 p_2 q_1 q_2", real=True)
z: Versor = G.from_real(p_1) + G.from_real(p_2) * (e_1 * e_2)
w: Versor = G.from_real(q_1) + G.from_real(q_2) * (e_1 * e_2)
show(z, w)

# %%
show_equal(
    r"(p_1 + p_2 * I) * (q_1 + q_2 * I)",
    z * w,
    G.from_real(p_1 * q_1 - p_2 * q_2)
    + G.from_real(p_1 * q_2 + p_2 * q_1) * (e_1 * e_2),
    r"(p_1 * q_1 - p_2 * q_2) + (p_1 * q_2 + p_2 * q_1) * I",
)

# %% [markdown]
# **A vector times itself is its length squared.**
#
# **Why:** straight from the definition. $\vec{\mathbf{a}}$ measured against itself
# reaches $|\vec{\mathbf{a}}|$ along and $0$ across.

# %%
a * a

# %% [markdown]
# **So a vector has an inverse, $\vec{\mathbf{a}} / |\vec{\mathbf{a}}|^2$:**

# %%
a.inverse()

# %%
inverse_figures.plane(a=a, inverse=a.inverse(), values=values)

# %% [markdown]
# **Check:**

# %%
(a * a.inverse()).simplified()

# %% [markdown]
# **An area has one too:** $I * I = -1$, so $I^{-1} = -I$.

# %%
e_12.inverse()

# %% [markdown]
# **The inverse of a product is the inverses in the other order,** since
# $\vec{\mathbf{a}} * \vec{\mathbf{b}} * \vec{\mathbf{b}}^{-1} * \vec{\mathbf{a}}^{-1} = 1$.
#
# **Check:**

# %%
show_equal((a * b).inverse(), b.inverse() * a.inverse())

# %% [markdown]
# **Plotting a table, as a product.** The plotted point of "The quarter turn" was the
# input plus the quarter-turned output. With $I$ on the right doing the turn it is
# $\vec{\mathbf{x}} + f(\vec{\mathbf{x}}) * I$.
#
# **Check:**

# %%
show_equal(
    r"\vec{\mathbf{x}} + f(\vec{\mathbf{x}}) * I",
    x_on_line + f(x_on_line) * (e_1 * e_2),
    plotted,
    r"\text{the plotted point}",
)

# %% [markdown]
# **A string of basis vectors reduces to one of the four pieces, with a sign.** Swap
# neighbors until equal ones stand side by side, changing the sign at each swap, then
# replace each equal pair by $1$.

# %%
show_equal(
    r"\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2 * \vec{\mathbf{e}}_1",
    r"-1 * (\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_1) * \vec{\mathbf{e}}_2",
    e_1 * e_2 * e_1,
)

# %%
show_equal(
    r"\vec{\mathbf{e}}_2 * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2",
    r"\vec{\mathbf{e}}_2 * 1 * \vec{\mathbf{e}}_2",
    e_2 * e_1 * e_1 * e_2,
)

# %% [markdown]
# Numbers move to the front, since a number commutes with everything:

# %%
(2 * e_2) * (3 * e_1)

# %% [markdown]
# **A general element** has all four pieces. Three of them, every coefficient a symbol:

# %%
C: G = G.symbolic_multivector(prefix="c")
D: G = G.symbolic_multivector(prefix="d")
L: G = G.symbolic_multivector(prefix="l")
show(C, D, L)

# %% [markdown]
# **The product of two is sixteen terms,** every piece of one times every piece of the
# other, each reduced by the table:

# %%
show_mult(C, D)

# %% [markdown]
# **Grouping does not matter, and the product distributes, for general elements.** This
# is the check that runs all of the table at once.
#
# **Check:** grouping.

# %%
# twin: GacalcProofs.G2.mul_assoc
show_equal("(C * D) * L", (C * D) * L, C * (D * L), "C * (D * L)")

# %% [markdown]
# **Check:** distributing.

# %%
# twin: GacalcProofs.G2.mul_add
show_equal("C * (D + L)", C * (D + L), C * D + C * L, "C * D + C * L")

# %% [markdown]
# **The grade $r$ part.** The **grade** of a piece is how many basis vectors it
# multiplies together: $0$ for a number, $1$ for $\vec{\mathbf{e}}_1$ and
# $\vec{\mathbf{e}}_2$, $2$ for $I$. $\langle C \rangle_r$ keeps the pieces of grade
# $r$ and drops the rest; gacalc writes it `C.r_vector_part(r)`.

# %%
show(C.r_vector_part(0), C.r_vector_part(1), C.r_vector_part(2))

# %% [markdown]
# **The parts add back to the element.** For a product of two vectors, the grade $0$
# part is the dot and the grade $2$ part is the wedge.
#
# **Check:** the three parts, added.

# %%
show_equal(
    r"\langle C \rangle_0 + \langle C \rangle_1 + \langle C \rangle_2",
    C.r_vector_part(0) + C.r_vector_part(1) + C.r_vector_part(2),
    C,
    "C",
)

# %% [markdown]
# **Check:** the grade $2$ part of $\vec{\mathbf{a}} * \vec{\mathbf{b}}$ is the wedge.

# %%
show_equal(
    r"\langle \vec{\mathbf{a}} * \vec{\mathbf{b}} \rangle_2",
    (a * b).r_vector_part(2),
    a ^ b,
    r"\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}",
)

# %% [markdown]
# **The reverse writes every product in the other order.** A number and a vector are
# their own reverse. An area changes sign, because
# $\vec{\mathbf{e}}_2 * \vec{\mathbf{e}}_1 = -(\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2)$.
# The reverse of $C$ is written $\tilde{C}$, and in gacalc `C.reverse()`.

# %%
show(a.reverse(), (a ^ b).reverse(), C.reverse())

# %% [markdown]
# **Check:** the reverse of a product is the factors in the other order.

# %%
show_equal(
    r"\widetilde{\vec{\mathbf{a}} * \vec{\mathbf{b}}}",
    (a * b).reverse(),
    b * a,
    r"\vec{\mathbf{b}} * \vec{\mathbf{a}}",
)

# %% [markdown]
# **The size of an element, $|C|$, is the square root of the grade $0$ part of
# $\tilde{C} * C$:** the sum of the squares of its four coefficients. For a vector it
# is the length, and for an area it is the area without its sign.

# %%
C.magnitude_squared()

# %%
(a ^ b).magnitude()

# %% [markdown]
# **A product of two vectors is as big as its factors,
# $|\vec{\mathbf{a}} * \vec{\mathbf{b}}| = |\vec{\mathbf{a}}| * |\vec{\mathbf{b}}|$.**
#
# **Why:** its two coefficients are the dot and the signed area, and the sum of their
# squares is Lagrange's identity.
#
# **Check:** the two sizes, squared.

# %%
show_equal(
    r"|\vec{\mathbf{a}} * \vec{\mathbf{b}}|^2",
    (a * b).magnitude_squared(),
    a.magnitude_squared() * b.magnitude_squared(),
    r"|\vec{\mathbf{a}}|^2 * |\vec{\mathbf{b}}|^2",
)

# %% [markdown]
# **The inverse is the reverse over the size squared,** for a vector, for an area and
# for a product of vectors.
#
# **Why:** for each of those, $\tilde{C} * C$ is a number and nothing else, the size
# squared. Divide by it and $C$ times the result is $1$. For a vector this is
# $\vec{\mathbf{a}} / |\vec{\mathbf{a}}|^2$ again.
#
# **Check,** for the product of two vectors:

# %%
show_equal(
    r"(\vec{\mathbf{a}} * \vec{\mathbf{b}})^{-1}",
    (a * b).inverse(),
    G.from_real(1 / (a * b).magnitude_squared()) * (a * b).reverse(),
    r"\widetilde{\vec{\mathbf{a}} * \vec{\mathbf{b}}} / |\vec{\mathbf{a}} * \vec{\mathbf{b}}|^2",
)

# %% [markdown]
# **A vector plus an area has no inverse of this form.** $\tilde{C} * C$ is then more
# than a number, so there is nothing to divide by, and gacalc's `inverse` raises an
# error for such an element.
#
# **Why:** for the vector $\vec{\mathbf{x}}$ plus the area $I$, the two mixed products,
# $\vec{\mathbf{x}} * I$ and $\tilde{I} * \vec{\mathbf{x}}$, are equal and do not
# cancel:

# %%
show((x + e_12).reverse() * (x + e_12))

# %% [markdown]
# ## From Hestenes' definitions to coordinates
#
# The sections above started from pictures and arrived at the product. The book gacalc
# follows, *Clifford Algebra to Geometric Calculus* by Hestenes and Sobczyk, goes the
# other way. It starts from the product and defines everything else with one tool,
# **keeping a grade**. Its formulas are short because one formula serves every number
# of dimensions.
#
# Short is not the same as easy to read. Here each formula is filled in for the plane,
# one step at a time, until only coordinates are left. They are the same coordinates
# the pictures gave.
#
# **What the grade parts of a vector are.** $\vec{\mathbf{a}}$ is all grade $1$. So
# its grade $1$ part is itself, and its other two parts are $0$:

# %%
show(a.r_vector_part(0), a.r_vector_part(1), a.r_vector_part(2))

# %% [markdown]
# ### The wedge
#
# **Hestenes' definition** (page 6, equation 1.22): take every grade part of the first
# and every grade part of the second, multiply the two, and keep only the grade that
# is the **sum** of their grades.
#
# $$A \wedge B = \sum_r \sum_s \langle \langle A \rangle_r * \langle B \rangle_s \rangle_{r + s}$$
#
# In the plane $r$ and $s$ each run over $0$, $1$ and $2$, so this is nine terms. As a
# program:


# %%
def wedge_by_grades(first: G, second: G) -> G:
    """Hestenes' definition of the wedge, equation 1.22, in the plane."""
    return sum(
        (
            G.from_blade_dict(
                (first.r_vector_part(r) * second.r_vector_part(s))
                .r_vector_part(r + s)
                .to_blade_dict()
            )
            for r in range(3)
            for s in range(3)
        ),
        start=G.zero(),
    )


# %% [markdown]
# **For two vectors, eight of the nine terms are $0$,** since a vector has only a
# grade $1$ part. The one left is $r = 1$, $s = 1$, which keeps grade $2$.

# %%
a_general: G = G.from_blade_dict(a.to_blade_dict())
b_general: G = G.from_blade_dict(b.to_blade_dict())
# twin: GacalcProofs.Gn.Dim2.outer_vec_coords
show_proof(
    r"\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}",
    a ^ b,
    (
        r"\sum_r \sum_s \langle \langle \vec{\mathbf{a}} \rangle_r"
        r" * \langle \vec{\mathbf{b}} \rangle_s \rangle_{r + s}",
        wedge_by_grades(a_general, b_general),
        r"the definition",
    ),
    (
        r"\langle \langle \vec{\mathbf{a}} \rangle_1 * \langle \vec{\mathbf{b}} \rangle_1 \rangle_{1 + 1}",
        (a.r_vector_part(1) * b.r_vector_part(1)).r_vector_part(2),
        r"a vector's other grade parts are $0$",
    ),
    (
        r"\langle \vec{\mathbf{a}} * \vec{\mathbf{b}} \rangle_2",
        (a * b).r_vector_part(2),
        r"a vector is its own grade $1$ part",
    ),
    (
        r"\langle (a_1 * b_1 + a_2 * b_2)"
        r" + (a_1 * b_2 - a_2 * b_1) * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2 \rangle_2",
        (
            G.from_real(a_1 * b_1 + a_2 * b_2)
            + G.from_real(a_1 * b_2 - a_2 * b_1) * (e_1 * e_2)
        ).r_vector_part(2),
        r"the product in coordinates",
    ),
    (
        r"(a_1 * b_2 - a_2 * b_1) * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2",
        G.from_real(a_1 * b_2 - a_2 * b_1) * (e_1 * e_2),
        r"keep grade $2$, drop the number",
    ),
)

# %% [markdown]
# **For any two elements,** the nine terms are these. A dash is a term that is always
# $0$: its grade would be above $2$, and the plane has no such grade.
#
# | | $\langle B \rangle_0$ | $\langle B \rangle_1$ | $\langle B \rangle_2$ |
# | -- | -- | -- | -- |
# | $\langle A \rangle_0$ | grade $0$ | grade $1$ | grade $2$ |
# | $\langle A \rangle_1$ | grade $1$ | grade $2$ | - |
# | $\langle A \rangle_2$ | grade $2$ | - | - |
#
# **Check:** the nine terms, added, are gacalc's wedge.

# %%
# twin: GacalcProofs.G2.wedge_table
show_equal(r"\text{nine terms}", wedge_by_grades(C, D), C ^ D, r"C \wedge D")

# %% [markdown]
# ### The dot
#
# **Hestenes' definition** (page 6, equation 1.21): the same, but keep the grade that
# is the **difference** of the two, without its sign. A number has no dot with
# anything, so $r$ and $s$ start at $1$.
#
# $$A \cdot B = \sum_{r \ge 1} \sum_{s \ge 1} \langle \langle A \rangle_r * \langle B \rangle_s \rangle_{|r - s|}$$


# %%
def dot_by_grades(first: G, second: G) -> G:
    """Hestenes' definition of the dot, equation 1.21, in the plane."""
    return sum(
        (
            G.from_blade_dict(
                (first.r_vector_part(r) * second.r_vector_part(s))
                .r_vector_part(abs(r - s))
                .to_blade_dict()
            )
            for r in range(1, 3)
            for s in range(1, 3)
        ),
        start=G.zero(),
    )


# %%
# twin: GacalcProofs.Gn.Dim2.inner_vec_coords
# twin: GacalcProofs.Gn.Dim2.scalarProduct_coords
show_proof(
    r"\vec{\mathbf{a}} \cdot \vec{\mathbf{b}}",
    a.dot(b),
    (
        r"\sum_{r \ge 1} \sum_{s \ge 1} \langle \langle \vec{\mathbf{a}} \rangle_r"
        r" * \langle \vec{\mathbf{b}} \rangle_s \rangle_{|r - s|}",
        dot_by_grades(a_general, b_general),
        r"the definition",
    ),
    (
        r"\langle \langle \vec{\mathbf{a}} \rangle_1 * \langle \vec{\mathbf{b}} \rangle_1 \rangle_{|1 - 1|}",
        (a.r_vector_part(1) * b.r_vector_part(1)).r_vector_part(0),
        r"a vector's other grade parts are $0$",
    ),
    (
        r"\langle \vec{\mathbf{a}} * \vec{\mathbf{b}} \rangle_0",
        (a * b).r_vector_part(0),
        r"a vector is its own grade $1$ part",
    ),
    (
        r"\langle (a_1 * b_1 + a_2 * b_2)"
        r" + (a_1 * b_2 - a_2 * b_1) * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2 \rangle_0",
        (
            G.from_real(a_1 * b_1 + a_2 * b_2)
            + G.from_real(a_1 * b_2 - a_2 * b_1) * (e_1 * e_2)
        ).r_vector_part(0),
        r"the product in coordinates",
    ),
    (
        r"a_1 * b_1 + a_2 * b_2",
        a_1 * b_1 + a_2 * b_2,
        r"keep the number, drop the area",
    ),
)

# %% [markdown]
# **So for two vectors the dot is the grade $0$ part of the product and the wedge is
# the grade $2$ part,** and the two together are the whole product.
#
# **Check:** the four terms of the definition, for any two elements, are gacalc's dot.

# %%
# twin: GacalcProofs.G2.inner_table
show_equal(r"\text{four terms}", dot_by_grades(C, D), C.dot(D), r"C \cdot D")

# %% [markdown]
# **A vector times anything is its dot plus its wedge,**
# $\vec{\mathbf{a}} * C = \vec{\mathbf{a}} \cdot C + \vec{\mathbf{a}} \wedge C$.
#
# **Why:** multiply $\vec{\mathbf{a}}$ by each grade part of $C$. Times a number,
# nothing changes grade, and the wedge keeps it. Times a vector, the result has grades
# $0$ and $2$: one for the dot and one for the wedge. Times an area, the result is a
# vector, grade $2 - 1$, and the dot keeps it. Nothing is dropped and nothing is kept
# twice.
#
# **Check:**

# %%
show_equal(
    r"\vec{\mathbf{a}} * C",
    a * C,
    a.dot(C) + (a ^ C),
    r"\vec{\mathbf{a}} \cdot C + \vec{\mathbf{a}} \wedge C",
)

# %% [markdown]
# ### The reverse and the size
#
# **The reverse of a grade $r$ part is itself times $1$ or $-1$.** Writing $r$
# perpendicular factors in the other order moves the last one past $r - 1$ others, the
# next past $r - 2$, and so on: $r * (r - 1) / 2$ swaps, each a change of sign. That
# is $0$ swaps for a number, $0$ for a vector and $1$ for an area.
#
# $$\tilde{C} = \langle C \rangle_0 + \langle C \rangle_1 - \langle C \rangle_2$$
#
# **Check:**

# %%
# twin: GacalcProofs.G2.reverse_table
show_equal(
    r"\tilde{C}",
    C.reverse(),
    C.r_vector_part(0) + C.r_vector_part(1) - C.r_vector_part(2),
    r"\langle C \rangle_0 + \langle C \rangle_1 - \langle C \rangle_2",
)

# %% [markdown]
# **The size is made so that it is never negative.** $\langle C * C \rangle_0$ would
# not do: $I * I = -1$. The reverse puts the second sign in, and $\tilde{I} * I = 1$.

# %%
c_0: Real = C.r_vector_part(0).scalar_part()
c_1: Real = C.coefficient(G.e_1)
c_2: Real = C.coefficient(G.e_2)
c_12: Real = C.coefficient(G.e_12)
# twin: GacalcProofs.Gn.Dim2.magnitudeSquared_coords
show_proof(
    r"|C|^2",
    C.magnitude_squared(),
    (
        r"\langle \tilde{C} * C \rangle_0",
        (C.reverse() * C).r_vector_part(0),
        r"the definition",
    ),
    (
        r"c_0 * c_0 + (c_1 * \vec{\mathbf{e}}_1) * (c_1 * \vec{\mathbf{e}}_1) + (c_2 * \vec{\mathbf{e}}_2) * (c_2 * \vec{\mathbf{e}}_2)"
        r" + (-c_{12} * I) * (c_{12} * I)",
        G.from_real(c_0 * c_0)
        + (G.from_real(c_1) * e_1) * (G.from_real(c_1) * e_1)
        + (G.from_real(c_2) * e_2) * (G.from_real(c_2) * e_2)
        + (G.from_real(-c_12) * (e_1 * e_2)) * (G.from_real(c_12) * (e_1 * e_2)),
        r"only a piece times itself is a number",
    ),
    (
        r"c_0^2 + c_1^2 + c_2^2 + c_{12}^2",
        c_0**2 + c_1**2 + c_2**2 + c_12**2,
        r"$\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_1 = \vec{\mathbf{e}}_2 * \vec{\mathbf{e}}_2 = 1$ and $I * I = -1$",
    ),
)

# %% [markdown]
# **For a vector that is Pythagoras,** $|\vec{\mathbf{a}}|^2 = a_1^2 + a_2^2$, and
# since a vector is its own reverse, it is also $\vec{\mathbf{a}} * \vec{\mathbf{a}}$:

# %%
# twin: GacalcProofs.G2.mul_vec_self
show_proof(
    r"\vec{\mathbf{a}} * \vec{\mathbf{a}}",
    a * a,
    (
        r"(a_1 * a_1 + a_2 * a_2) + (a_1 * a_2 - a_2 * a_1) * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2",
        G.from_real(a_1 * a_1 + a_2 * a_2)
        + G.from_real(a_1 * a_2 - a_2 * a_1) * (e_1 * e_2),
        r"the product in coordinates, with $\vec{\mathbf{b}} = \vec{\mathbf{a}}$",
    ),
    (r"a_1^2 + a_2^2", a_1**2 + a_2**2, r"$a_1 * a_2 = a_2 * a_1$, so the area is $0$"),
    (r"|\vec{\mathbf{a}}|^2", a.magnitude_squared(), r"Pythagoras"),
)

# %% [markdown]
# ### The inverse
#
# **Hestenes' formula is the reverse over the size squared,**
# $C^{-1} = \tilde{C} / |C|^2$. For a vector it is the vector over its length squared.
# Here is the whole reason it deserves the name:

# %%
# twin: GacalcProofs.Gn.mul_inverse_vec
# twin: GacalcProofs.Gn.inverse_vec
show_proof(
    r"\vec{\mathbf{a}} * \vec{\mathbf{a}}^{-1}",
    a * a.inverse(),
    (
        r"\vec{\mathbf{a}} * \left(\frac{1}{|\vec{\mathbf{a}}|^2} * \tilde{\vec{\mathbf{a}}}\right)",
        a * (G.from_real(1 / a.magnitude_squared()) * a.reverse()),
        r"the definition of the inverse",
    ),
    (
        r"\vec{\mathbf{a}} * \left(\frac{1}{|\vec{\mathbf{a}}|^2} * \vec{\mathbf{a}}\right)",
        a * (G.from_real(1 / a.magnitude_squared()) * a),
        r"a vector is its own reverse",
    ),
    (
        r"\frac{1}{|\vec{\mathbf{a}}|^2} * (\vec{\mathbf{a}} * \vec{\mathbf{a}})",
        G.from_real(1 / a.magnitude_squared()) * (a * a),
        r"numbers move to the front",
    ),
    (
        r"\frac{1}{|\vec{\mathbf{a}}|^2} * |\vec{\mathbf{a}}|^2",
        (1 / a.magnitude_squared()) * a.magnitude_squared(),
        r"$\vec{\mathbf{a}} * \vec{\mathbf{a}} = |\vec{\mathbf{a}}|^2$, above",
    ),
    (r"1", 1, r"a number over itself, and $\vec{\mathbf{a}}$ is not zero"),
)

# %% [markdown]
# **In coordinates:**

# %%
show_equal(
    r"\vec{\mathbf{a}}^{-1}",
    a.inverse(),
    G.from_real(a_1 / (a_1**2 + a_2**2)) * e_1
    + G.from_real(a_2 / (a_1**2 + a_2**2)) * e_2,
)

# %% [markdown]
# ## The same operations, as products
#
# Each is the operation already drawn, so there is no new picture, and each check
# compares it with the one built by rotating.
#
# ### Projection and rejection
#
# **Projection is $(\vec{\mathbf{x}} \cdot \vec{\mathbf{a}}) * \vec{\mathbf{a}}^{-1}$,
# and rejection is
# $(\vec{\mathbf{x}} \wedge \vec{\mathbf{a}}) * \vec{\mathbf{a}}^{-1}$.** These are
# Hestenes' formulas (page 18). Each says: multiply by $\vec{\mathbf{a}}$, keep one
# grade, and multiply by $\vec{\mathbf{a}}^{-1}$ to come back.

# %%
projection: Vector = (x.dot(a) * a.inverse()).simplified()
projection

# %%
projection_product_figures.product(
    a=a, x=x, a_inverse=a.inverse(), projection=projection, values=values
)

# %%
rejection: Vector = ((x ^ a) * a.inverse()).simplified()
rejection

# %% [markdown]
# **The two add back to $\vec{\mathbf{x}}$.** Multiplying by $\vec{\mathbf{a}}$ and
# then by $\vec{\mathbf{a}}^{-1}$ changes nothing, and the dot and the wedge are the
# two parts of the product in between:

# %%
# twin: GacalcProofs.Gn.project_add_reject
show_proof(
    r"(\vec{\mathbf{x}} \cdot \vec{\mathbf{a}}) * \vec{\mathbf{a}}^{-1} + (\vec{\mathbf{x}} \wedge \vec{\mathbf{a}}) * \vec{\mathbf{a}}^{-1}",
    x.dot(a) * a.inverse() + (x ^ a) * a.inverse(),
    (
        r"(\vec{\mathbf{x}} \cdot \vec{\mathbf{a}} + \vec{\mathbf{x}} \wedge \vec{\mathbf{a}}) * \vec{\mathbf{a}}^{-1}",
        (x.dot(a) + (x ^ a)) * a.inverse(),
        r"the product distributes over a sum",
    ),
    (
        r"(\vec{\mathbf{x}} * \vec{\mathbf{a}}) * \vec{\mathbf{a}}^{-1}",
        (x * a) * a.inverse(),
        r"the dot plus the wedge is the product",
    ),
    (
        r"\vec{\mathbf{x}} * (\vec{\mathbf{a}} * \vec{\mathbf{a}}^{-1})",
        x * (a * a.inverse()),
        r"grouping does not matter",
    ),
    (r"\vec{\mathbf{x}}", x, r"$\vec{\mathbf{a}} * \vec{\mathbf{a}}^{-1} = 1$"),
)

# %% [markdown]
# **But why is the first one the part along $\vec{\mathbf{a}}$, and the second the
# part across?** Split $\vec{\mathbf{x}}$ into the two parts already built by
# rotating: $\vec{\mathbf{p}}$ along $\vec{\mathbf{a}}$, and $\vec{\mathbf{r}}$
# perpendicular to it. Then follow each part through the formula. Two facts from "The
# geometric product" do the work:
#
# - $\vec{\mathbf{p}}$ is parallel to $\vec{\mathbf{a}}$, so
#   $\vec{\mathbf{p}} \wedge \vec{\mathbf{a}} = 0$ and
#   $\vec{\mathbf{p}} * \vec{\mathbf{a}}$ is all dot, a number;
# - $\vec{\mathbf{r}}$ is perpendicular to $\vec{\mathbf{a}}$, so
#   $\vec{\mathbf{r}} \cdot \vec{\mathbf{a}} = 0$ and
#   $\vec{\mathbf{r}} * \vec{\mathbf{a}}$ is all wedge, an area.

# %%
x_along: Vector = project(onto=a)(x)
x_across: Vector = reject(away_from=a)(x)
show(x_along * a, x_across * a)

# %% [markdown]
# **The dot keeps $\vec{\mathbf{p}}$ and loses $\vec{\mathbf{r}}$:**

# %%
# twin: GacalcProofs.G2.project_line_add
show_proof(
    r"(\vec{\mathbf{x}} \cdot \vec{\mathbf{a}}) * \vec{\mathbf{a}}^{-1}",
    x.dot(a) * a.inverse(),
    (
        r"((\vec{\mathbf{p}} + \vec{\mathbf{r}}) \cdot \vec{\mathbf{a}}) * \vec{\mathbf{a}}^{-1}",
        (x_along + x_across).dot(a) * a.inverse(),
        r"$\vec{\mathbf{x}}$ is the sum of its two parts",
    ),
    (
        r"(\vec{\mathbf{p}} \cdot \vec{\mathbf{a}} + \vec{\mathbf{r}} \cdot \vec{\mathbf{a}}) * \vec{\mathbf{a}}^{-1}",
        (x_along.dot(a) + x_across.dot(a)) * a.inverse(),
        r"the dot distributes over a sum",
    ),
    (
        r"(\vec{\mathbf{p}} \cdot \vec{\mathbf{a}}) * \vec{\mathbf{a}}^{-1}",
        x_along.dot(a) * a.inverse(),
        r"$\vec{\mathbf{r}}$ is perpendicular to $\vec{\mathbf{a}}$",
    ),
    (
        r"(\vec{\mathbf{p}} * \vec{\mathbf{a}}) * \vec{\mathbf{a}}^{-1}",
        (x_along * a) * a.inverse(),
        r"$\vec{\mathbf{p}}$ is parallel to $\vec{\mathbf{a}}$, so the product is all dot",
    ),
    (
        r"\vec{\mathbf{p}} * (\vec{\mathbf{a}} * \vec{\mathbf{a}}^{-1})",
        x_along * (a * a.inverse()),
        r"grouping does not matter",
    ),
    (r"\vec{\mathbf{p}}", x_along, r"$\vec{\mathbf{a}} * \vec{\mathbf{a}}^{-1} = 1$"),
)

# %% [markdown]
# **The wedge keeps $\vec{\mathbf{r}}$ and loses $\vec{\mathbf{p}}$:**

# %%
# twin: GacalcProofs.G2.reject_line_add
show_proof(
    r"(\vec{\mathbf{x}} \wedge \vec{\mathbf{a}}) * \vec{\mathbf{a}}^{-1}",
    (x ^ a) * a.inverse(),
    (
        r"((\vec{\mathbf{p}} + \vec{\mathbf{r}}) \wedge \vec{\mathbf{a}}) * \vec{\mathbf{a}}^{-1}",
        ((x_along + x_across) ^ a) * a.inverse(),
        r"$\vec{\mathbf{x}}$ is the sum of its two parts",
    ),
    (
        r"(\vec{\mathbf{p}} \wedge \vec{\mathbf{a}} + \vec{\mathbf{r}} \wedge \vec{\mathbf{a}}) * \vec{\mathbf{a}}^{-1}",
        ((x_along ^ a) + (x_across ^ a)) * a.inverse(),
        r"the wedge distributes over a sum",
    ),
    (
        r"(\vec{\mathbf{r}} \wedge \vec{\mathbf{a}}) * \vec{\mathbf{a}}^{-1}",
        (x_across ^ a) * a.inverse(),
        r"$\vec{\mathbf{p}}$ is parallel to $\vec{\mathbf{a}}$",
    ),
    (
        r"(\vec{\mathbf{r}} * \vec{\mathbf{a}}) * \vec{\mathbf{a}}^{-1}",
        (x_across * a) * a.inverse(),
        r"$\vec{\mathbf{r}}$ is perpendicular to $\vec{\mathbf{a}}$, so the product is all wedge",
    ),
    (
        r"\vec{\mathbf{r}} * (\vec{\mathbf{a}} * \vec{\mathbf{a}}^{-1})",
        x_across * (a * a.inverse()),
        r"grouping does not matter",
    ),
    (r"\vec{\mathbf{r}}", x_across, r"$\vec{\mathbf{a}} * \vec{\mathbf{a}}^{-1} = 1$"),
)

# %% [markdown]
# **Read by grades,** each part leaves grade $1$ and comes back to it, by a different
# road:
#
# | | times $\vec{\mathbf{a}}$ | grade | then times $\vec{\mathbf{a}}^{-1}$ | grade |
# | -- | -- | -- | -- | -- |
# | $\vec{\mathbf{p}}$, along | the grades meet and cancel | $0$ | a number times a vector | $1$ |
# | $\vec{\mathbf{r}}$, across | the grades add | $2$ | an area times a vector in its plane | $1$ |
#
# So the grade after the first step is a label saying which part is which. Keeping
# grade $0$ picks out $\vec{\mathbf{p}}$, and keeping grade $2$ picks out
# $\vec{\mathbf{r}}$.
#
# **Down to coordinates,** from the formula alone:

# %%
x_coordinate_1: Real = coordinate_1(x)
x_coordinate_2: Real = coordinate_2(x)
# twin: GacalcProofs.Gn.project_vec
# twin: GacalcProofs.Gn.Dim2.project_coords
show_proof(
    r"(\vec{\mathbf{x}} \cdot \vec{\mathbf{a}}) * \vec{\mathbf{a}}^{-1}",
    x.dot(a) * a.inverse(),
    (
        r"(\vec{\mathbf{x}} \cdot \vec{\mathbf{a}}) * \left(\frac{1}{|\vec{\mathbf{a}}|^2} * \vec{\mathbf{a}}\right)",
        x.dot(a) * (G.from_real(1 / a.magnitude_squared()) * a),
        r"the inverse of a vector",
    ),
    (
        r"\frac{\vec{\mathbf{x}} \cdot \vec{\mathbf{a}}}{|\vec{\mathbf{a}}|^2} * \vec{\mathbf{a}}",
        G.from_real(x.dot(a).scalar_part() / a.magnitude_squared()) * a,
        r"two numbers in front make one",
    ),
    (
        r"\frac{x_1 * a_1 + x_2 * a_2}{a_1^2 + a_2^2} * (a_1 * \vec{\mathbf{e}}_1 + a_2 * \vec{\mathbf{e}}_2)",
        G.from_real((x_coordinate_1 * a_1 + x_coordinate_2 * a_2) / (a_1**2 + a_2**2))
        * (G.from_real(a_1) * e_1 + G.from_real(a_2) * e_2),
        r"everything in coordinates",
    ),
)

# %%
# twin: GacalcProofs.Gn.Dim2.reject_coords
show_proof(
    r"(\vec{\mathbf{x}} \wedge \vec{\mathbf{a}}) * \vec{\mathbf{a}}^{-1}",
    (x ^ a) * a.inverse(),
    (
        r"((x_1 * a_2 - x_2 * a_1) * I) * \left(\frac{1}{|\vec{\mathbf{a}}|^2} * \vec{\mathbf{a}}\right)",
        (G.from_real(x_coordinate_1 * a_2 - x_coordinate_2 * a_1) * e_12)
        * (G.from_real(1 / a.magnitude_squared()) * a),
        r"the wedge in coordinates, and the inverse",
    ),
    (
        r"\frac{x_1 * a_2 - x_2 * a_1}{|\vec{\mathbf{a}}|^2} * (I * \vec{\mathbf{a}})",
        G.from_real(
            (x_coordinate_1 * a_2 - x_coordinate_2 * a_1) / a.magnitude_squared()
        )
        * (e_12 * a),
        r"numbers move to the front",
    ),
    (
        r"\frac{x_1 * a_2 - x_2 * a_1}{a_1^2 + a_2^2} * (a_2 * \vec{\mathbf{e}}_1 - a_1 * \vec{\mathbf{e}}_2)",
        G.from_real((x_coordinate_1 * a_2 - x_coordinate_2 * a_1) / (a_1**2 + a_2**2))
        * (G.from_real(a_2) * e_1 - G.from_real(a_1) * e_2),
        r"$I * \vec{\mathbf{e}}_1 = -\vec{\mathbf{e}}_2$ and $I * \vec{\mathbf{e}}_2 = \vec{\mathbf{e}}_1$",
    ),
)

# %% [markdown]
# The last vector is $\vec{\mathbf{a}}$ turned a quarter, so the whole is
# perpendicular to $\vec{\mathbf{a}}$, as it has to be.
#
# **Check.** The first formula is gacalc's definition of `project`, and the second its
# definition of `reject`:

# %%
show_equal(
    r"(\vec{\mathbf{x}} \cdot \vec{\mathbf{a}}) * \vec{\mathbf{a}}^{-1}",
    projection,
    a.project(onto=a)(x),
    r"\text{gacalc's projection}",
)

# %%
show_equal(
    r"(\vec{\mathbf{x}} \wedge \vec{\mathbf{a}}) * \vec{\mathbf{a}}^{-1}",
    rejection,
    a.reject(away_from=a)(x),
    r"\text{gacalc's rejection}",
)

# %% [markdown]
# ### Swapping two perpendicular factors
#
# **Two perpendicular vectors that stand side by side in a product can be swapped, at
# the price of a minus sign.** Take $\vec{\mathbf{u}}$ and $\vec{\mathbf{v}}$
# perpendicular:

# %%
first_factor: Vector = a
second_factor: Vector = G.from_real(k) * rotate_90_degrees()(a)
# twin: GacalcProofs.G2.swap_adjacent
show_proof(
    r"\vec{\mathbf{x}} * (\vec{\mathbf{u}} * \vec{\mathbf{v}}) * \vec{\mathbf{b}}",
    x * (first_factor * second_factor) * b,
    (
        r"\vec{\mathbf{x}} * (\vec{\mathbf{u}} \cdot \vec{\mathbf{v}} + \vec{\mathbf{u}} \wedge \vec{\mathbf{v}}) * \vec{\mathbf{b}}",
        x * (first_factor.dot(second_factor) + (first_factor ^ second_factor)) * b,
        r"the product is the dot plus the wedge",
    ),
    (
        r"\vec{\mathbf{x}} * (\vec{\mathbf{u}} \wedge \vec{\mathbf{v}}) * \vec{\mathbf{b}}",
        x * (first_factor ^ second_factor) * b,
        r"perpendicular, so the dot is $0$",
    ),
    (
        r"-1 * (\vec{\mathbf{x}} * (\vec{\mathbf{v}} \wedge \vec{\mathbf{u}}) * \vec{\mathbf{b}})",
        -1 * (x * (second_factor ^ first_factor) * b),
        r"swapping flips the sign of the wedge",
    ),
    (
        r"-1 * (\vec{\mathbf{x}} * (\vec{\mathbf{v}} * \vec{\mathbf{u}}) * \vec{\mathbf{b}})",
        -1 * (x * (second_factor * first_factor) * b),
        r"the dot is $0$, so the wedge is the product",
    ),
)

# %% [markdown]
# **This is the one move behind longer products:** swap neighbors until two equal
# vectors stand side by side, and then they are a number.
#
# **The projection onto the whole plane is everything.** Let
# $B = \vec{\mathbf{u}} * \vec{\mathbf{v}}$, an area in the plane. Hestenes' formula
# is the same one, $(\vec{\mathbf{x}} \cdot B) * B^{-1}$. Write
# $\vec{\mathbf{x}} = s * \vec{\mathbf{u}} + t * \vec{\mathbf{v}}$ and multiply each
# part by $B$. The part along $\vec{\mathbf{u}}$ meets its partner at once:

# %%
# twin: GacalcProofs.G2.left_mul_mul
show_proof(
    r"\vec{\mathbf{u}} * (\vec{\mathbf{u}} * \vec{\mathbf{v}})",
    first_factor * (first_factor * second_factor),
    (
        r"(\vec{\mathbf{u}} * \vec{\mathbf{u}}) * \vec{\mathbf{v}}",
        (first_factor * first_factor) * second_factor,
        r"grouping does not matter",
    ),
    (
        r"|\vec{\mathbf{u}}|^2 * \vec{\mathbf{v}}",
        G.from_real(first_factor.magnitude_squared()) * second_factor,
        r"a vector times itself is its length squared",
    ),
)

# %% [markdown]
# and the part along $\vec{\mathbf{v}}$ needs one swap first:

# %%
# twin: GacalcProofs.G2.right_mul_mul
show_proof(
    r"\vec{\mathbf{v}} * (\vec{\mathbf{u}} * \vec{\mathbf{v}})",
    second_factor * (first_factor * second_factor),
    (
        r"-1 * \vec{\mathbf{v}} * (\vec{\mathbf{v}} * \vec{\mathbf{u}})",
        -1 * (second_factor * (second_factor * first_factor)),
        r"swap $\vec{\mathbf{u}}$ and $\vec{\mathbf{v}}$",
    ),
    (
        r"-1 * (\vec{\mathbf{v}} * \vec{\mathbf{v}}) * \vec{\mathbf{u}}",
        -1 * ((second_factor * second_factor) * first_factor),
        r"grouping does not matter",
    ),
    (
        r"-|\vec{\mathbf{v}}|^2 * \vec{\mathbf{u}}",
        G.from_real(-second_factor.magnitude_squared()) * first_factor,
        r"a vector times itself is its length squared",
    ),
)

# %% [markdown]
# Both results are vectors. So $\vec{\mathbf{x}} * B$ is a vector, the grade went down
# and never up, and all of the product is the dot:

# %%
B: Bivector = first_factor ^ second_factor
# twin: GacalcProofs.G2.project_bivector_eq_self
show_proof(
    r"(\vec{\mathbf{x}} \cdot B) * B^{-1}",
    x.dot(B) * B.inverse(),
    (
        r"(\vec{\mathbf{x}} * B) * B^{-1}",
        (x * B) * B.inverse(),
        r"the product is all dot",
    ),
    (
        r"\vec{\mathbf{x}} * (B * B^{-1})",
        x * (B * B.inverse()),
        r"grouping does not matter",
    ),
    (r"\vec{\mathbf{x}}", x, r"$B * B^{-1} = 1$"),
)

# %% [markdown]
# **And the rejection from the plane is $0$,** because $\vec{\mathbf{x}} \wedge B$
# would be grade $3$, and the plane has no third direction for it. In space it does,
# and then the rejection from a plane is the height above it.

# %%
# twin: GacalcProofs.G2.reject_bivector_eq_zero
show_equal(r"(\vec{\mathbf{x}} \wedge B) * B^{-1}", (x ^ B) * B.inverse(), 0)

# %% [markdown]
# **Projecting any element onto $\vec{\mathbf{a}}$** goes grade by grade (Hestenes,
# page 18, equations 2.9a to 2.9c). A number has no direction to lose, so it stays.
# The vector part is projected as above. An area does not fit on a line, so its
# projection is $0$.
#
# **Check:**

# %%
# twin: GacalcProofs.G2.project
show_equal(
    r"\text{gacalc's projection of } C",
    C.project(onto=a)(C),
    C.r_vector_part(0) + project(onto=a)(C.r_vector_part(1)),
    r"\langle C \rangle_0 + \operatorname{proj}_{\vec{\mathbf{a}}}(\langle C \rangle_1)",
)

# %% [markdown]
# ### Reflection
#
# **Reflection is $\vec{\mathbf{a}} * \vec{\mathbf{x}} * \vec{\mathbf{a}}^{-1}$.**
# Follow the same two parts. $\vec{\mathbf{p}}$ is parallel to $\vec{\mathbf{a}}$ and
# passes it unchanged; $\vec{\mathbf{r}}$ is perpendicular to $\vec{\mathbf{a}}$ and
# passes it with a minus sign:

# %%
# twin: GacalcProofs.Gn.sandwich_vec
show_proof(
    r"\vec{\mathbf{a}} * \vec{\mathbf{x}} * \vec{\mathbf{a}}^{-1}",
    a * x * a.inverse(),
    (
        r"\vec{\mathbf{a}} * (\vec{\mathbf{p}} + \vec{\mathbf{r}}) * \vec{\mathbf{a}}^{-1}",
        a * (x_along + x_across) * a.inverse(),
        r"$\vec{\mathbf{x}}$ is the sum of its two parts",
    ),
    (
        r"(\vec{\mathbf{a}} * \vec{\mathbf{p}} + \vec{\mathbf{a}} * \vec{\mathbf{r}}) * \vec{\mathbf{a}}^{-1}",
        (a * x_along + a * x_across) * a.inverse(),
        r"the product distributes over a sum",
    ),
    (
        r"(\vec{\mathbf{p}} * \vec{\mathbf{a}} - \vec{\mathbf{r}} * \vec{\mathbf{a}}) * \vec{\mathbf{a}}^{-1}",
        (x_along * a - x_across * a) * a.inverse(),
        r"$\vec{\mathbf{p}}$ passes $\vec{\mathbf{a}}$; $\vec{\mathbf{r}}$ swaps with a minus",
    ),
    (
        r"(\vec{\mathbf{p}} - \vec{\mathbf{r}}) * (\vec{\mathbf{a}} * \vec{\mathbf{a}}^{-1})",
        (x_along - x_across) * (a * a.inverse()),
        r"take $\vec{\mathbf{a}}$ out on the right, and regroup",
    ),
    (
        r"\vec{\mathbf{p}} - \vec{\mathbf{r}}",
        x_along - x_across,
        r"$\vec{\mathbf{a}} * \vec{\mathbf{a}}^{-1} = 1$",
    ),
)

# %% [markdown]
# The part along is kept and the part across is flipped, which is what reflecting
# across $\vec{\mathbf{a}}$ means.

# %%
reflection: Vector = (a * x * a.inverse()).simplified()
reflection

# %% [markdown]
# **With the projection alone,** and then in coordinates:

# %%
# twin: GacalcProofs.Gn.reflect_vec
# twin: GacalcProofs.Gn.Dim2.reflect_coords
show_proof(
    r"\vec{\mathbf{p}} - \vec{\mathbf{r}}",
    x_along - x_across,
    (
        r"\vec{\mathbf{p}} - (\vec{\mathbf{x}} - \vec{\mathbf{p}})",
        x_along - (x - x_along),
        r"the rejection is the rest of $\vec{\mathbf{x}}$",
    ),
    (r"2 * \vec{\mathbf{p}} - \vec{\mathbf{x}}", 2 * x_along - x, r"collect"),
    (
        r"2 * \frac{x_1 * a_1 + x_2 * a_2}{a_1^2 + a_2^2}"
        r" * (a_1 * \vec{\mathbf{e}}_1 + a_2 * \vec{\mathbf{e}}_2) - (x_1 * \vec{\mathbf{e}}_1 + x_2 * \vec{\mathbf{e}}_2)",
        G.from_real(
            2 * (x_coordinate_1 * a_1 + x_coordinate_2 * a_2) / (a_1**2 + a_2**2)
        )
        * (G.from_real(a_1) * e_1 + G.from_real(a_2) * e_2)
        - (G.from_real(x_coordinate_1) * e_1 + G.from_real(x_coordinate_2) * e_2),
        r"the projection in coordinates",
    ),
)

# %% [markdown]
# **Check:**

# %%
show_equal(
    r"\vec{\mathbf{a}} * \vec{\mathbf{x}} * \vec{\mathbf{a}}^{-1}",
    reflection,
    reflect(across=a)(x),
    r"\operatorname{ref}_{\vec{\mathbf{a}}}(\vec{\mathbf{x}})",
)

# %% [markdown]
# ### Rotation
#
# **Rotation from $\vec{\mathbf{a}}$ to $\vec{\mathbf{b}}$,
# $\vec{\mathbf{x}} * \vec{\mathbf{a}} * \vec{\mathbf{b}} / (|\vec{\mathbf{a}}| * |\vec{\mathbf{b}}|)$.**
#
# **Why,** in pictures. $\vec{\mathbf{b}}$ measured against $\vec{\mathbf{a}}$ is a
# right triangle with the angle $\theta$, and
# $\vec{\mathbf{a}} * \vec{\mathbf{b}} / (|\vec{\mathbf{a}}| * |\vec{\mathbf{b}}|) = \cos(\theta) + \sin(\theta) * I$
# holds its two legs at length $1$:

# %%
triangle_figures.first(a=a, b=b, foot=project(onto=a)(b), values=values)

# %%
rotation: Vector = (
    G.from_real(1 / (a.magnitude() * b.magnitude())) * (x * (a * b))
).simplified()
rotation

# %% [markdown]
# $\vec{\mathbf{x}}$ times that lays the same triangle on $\vec{\mathbf{x}}$:
# $\cos(\theta)$ of $\vec{\mathbf{x}}$, plus $\sin(\theta)$ of $\vec{\mathbf{x}} * I$,
# its quarter turn. That is the blend $R_\theta(\vec{\mathbf{x}})$:

# %%
rotor_product_figures.rotor(
    x=x,
    quarter_turn=x * (e_1 * e_2),
    full_angle_result=rotation,
    values=values,
)

# %%
rotor_figures.one_sided(a=a, b=b, x=x, one_sided=rotation, values=values)

# %% [markdown]
# **Check:**

# %%
show_equal(rotation, rotated)

# %% [markdown]
# **Two reflections, across $\vec{\mathbf{a}}$ and then across $\vec{\mathbf{b}}$, turn
# by twice the angle from $\vec{\mathbf{a}}$ to $\vec{\mathbf{b}}$:**
#
# $$\vec{\mathbf{b}} * (\vec{\mathbf{a}} * \vec{\mathbf{x}} * \vec{\mathbf{a}}^{-1}) * \vec{\mathbf{b}}^{-1} = \vec{\mathbf{x}} * (\vec{\mathbf{a}} * \vec{\mathbf{b}}) * (\vec{\mathbf{a}} * \vec{\mathbf{b}}) / (|\vec{\mathbf{a}}|^2 * |\vec{\mathbf{b}}|^2)$$
#
# **Why:** a number plus an area passes a vector with the area's sign flipped, because
# $I * \vec{\mathbf{x}} = -(\vec{\mathbf{x}} * I)$. So
# $(\vec{\mathbf{b}} * \vec{\mathbf{a}}) * \vec{\mathbf{x}} = \vec{\mathbf{x}} * (\vec{\mathbf{a}} * \vec{\mathbf{b}})$.
# And
# $\vec{\mathbf{a}}^{-1} * \vec{\mathbf{b}}^{-1} = \vec{\mathbf{a}} * \vec{\mathbf{b}} / (|\vec{\mathbf{a}}|^2 * |\vec{\mathbf{b}}|^2)$.
# The right side is the rotation above, applied twice.

# %%
reflected_twice: Vector = (b * reflection * b.inverse()).simplified()
reflected_twice

# %%
figures.two_mirrors(
    a=a,
    b=b,
    x=x,
    once=reflection,
    twice=reflected_twice,
    values=values,
)

# %% [markdown]
# **Check:** passing the vector.

# %%
show_equal((b * a) * x, x * (a * b))

# %% [markdown]
# **Check:** the two reflections give the right side.

# %%
show_equal(
    r"\text{the two reflections}",
    reflected_twice,
    G.from_real(1 / (a.magnitude_squared() * b.magnitude_squared()))
    * (x * (a * b) * (a * b)),
    r"\text{the right side}",
)

# %% [markdown]
# **The half vector.** Scale each of $\vec{\mathbf{a}}$ and $\vec{\mathbf{b}}$ by the
# other's length and add:
#
# $$\vec{\mathbf{h}} = |\vec{\mathbf{b}}| * \vec{\mathbf{a}} + |\vec{\mathbf{a}}| * \vec{\mathbf{b}}$$
#
# **It bisects the angle from $\vec{\mathbf{a}}$ to $\vec{\mathbf{b}}$.**
#
# **Why:** $|\vec{\mathbf{b}}| * \vec{\mathbf{a}}$ and
# $|\vec{\mathbf{a}}| * \vec{\mathbf{b}}$ both have the length
# $|\vec{\mathbf{a}}| * |\vec{\mathbf{b}}|$, so with their sum they make a rhombus, and
# $\vec{\mathbf{h}}$ is its diagonal. The two triangles on either side of the diagonal
# have the same three sides, so they have the same angles: the angle from
# $\vec{\mathbf{a}}$ to $\vec{\mathbf{h}}$ is the angle from $\vec{\mathbf{h}}$ to
# $\vec{\mathbf{b}}$, half of $\theta$. Nothing here measures an angle. (If
# $\vec{\mathbf{b}}$ points opposite to $\vec{\mathbf{a}}$, then $\vec{\mathbf{h}}$ is
# zero and a half turn has no bisector; that case is left out.)

# %%
h: Vector = a.halfway_to(b)
h

# %%
figures.half_vector(
    a=a,
    b=b,
    a_scaled=G.from_real(b.magnitude()) * a,
    b_scaled=G.from_real(a.magnitude()) * b,
    h=h,
    values=values,
)

# %% [markdown]
# **Check:** $\vec{\mathbf{h}}$'s shadow on the unit vector along $\vec{\mathbf{a}}$
# equals its shadow on the unit vector along $\vec{\mathbf{b}}$. Equal shadows of one
# vector mean equal cosines.

# %%
show_equal(
    h.dot(a).scalar_part() / a.magnitude(),
    h.dot(b).scalar_part() / b.magnitude(),
)

# %% [markdown]
# **The half turn.** The rotation from $\vec{\mathbf{a}}$ to $\vec{\mathbf{h}}$ is the
# rotation above with $\vec{\mathbf{h}}$ in place of $\vec{\mathbf{b}}$:
#
# $$\vec{\mathbf{x}} * \vec{\mathbf{a}} * \vec{\mathbf{h}} / (|\vec{\mathbf{a}}| * |\vec{\mathbf{h}}|)$$
#
# **Applied twice, it is the rotation from $\vec{\mathbf{a}}$ to $\vec{\mathbf{b}}$.**
#
# **Why:** it turns by the angle from $\vec{\mathbf{a}}$ to $\vec{\mathbf{h}}$, which is
# also the angle from $\vec{\mathbf{h}}$ to $\vec{\mathbf{b}}$, and two turns add their
# angles.

# %%
half_turned: Vector = (
    G.from_real(1 / (a.magnitude() * h.magnitude())) * (x * (a * h))
).simplified()
half_turned

# %%
# a wider pair than the shared one, so the turns are apart
wide_values: list[tuple[sympy.Symbol, Real]] = [
    *values_for(a, [2, 1]),
    *values_for(b, [-3, 2]),
    *values_for(x, [-2, -1]),
]
figures.half_turns(
    a=a,
    b=b,
    h=h,
    x=x,
    half=half_turned,
    whole=rotation,
    values=wide_values,
)

# %% [markdown]
# **Check:** the half turn applied twice is the rotation.

# %%
show_equal(
    G.from_real(1 / (a.magnitude_squared() * h.magnitude_squared()))
    * (x * (a * h) * (a * h)),
    rotation,
)

# %% [markdown]
# **The half-angle versor.** Multiply $\vec{\mathbf{h}} * \vec{\mathbf{a}}$ out, using
# $\vec{\mathbf{a}} * \vec{\mathbf{a}} = |\vec{\mathbf{a}}|^2$:
#
# $$\vec{\mathbf{h}} * \vec{\mathbf{a}} = |\vec{\mathbf{b}}| * |\vec{\mathbf{a}}|^2 + |\vec{\mathbf{a}}| * (\vec{\mathbf{b}} * \vec{\mathbf{a}}) = |\vec{\mathbf{a}}| * (\vec{\mathbf{b}} * \vec{\mathbf{a}} + |\vec{\mathbf{a}}| * |\vec{\mathbf{b}}|)$$
#
# **So $\vec{\mathbf{h}} * \vec{\mathbf{a}} = |\vec{\mathbf{a}}| * R$, with**
#
# $$R = \vec{\mathbf{b}} * \vec{\mathbf{a}} + |\vec{\mathbf{a}}| * |\vec{\mathbf{b}}|$$
#
# a number plus an area. In the other order,
# $\vec{\mathbf{a}} * \vec{\mathbf{h}} = |\vec{\mathbf{a}}| * (\vec{\mathbf{a}} * \vec{\mathbf{b}} + |\vec{\mathbf{a}}| * |\vec{\mathbf{b}}|)$:
# the same number, and the area with its sign flipped, since
# $\vec{\mathbf{a}} * \vec{\mathbf{b}}$ and $\vec{\mathbf{b}} * \vec{\mathbf{a}}$ differ
# only in the sign of the wedge. That is $R$'s **reverse**, written $\tilde{R}$. The
# half turn above is $\vec{\mathbf{x}} * \tilde{R} / |\vec{\mathbf{h}}|$.

# %%
R: Versor = b * a + G.from_real(a.magnitude() * b.magnitude())
R

# %% [markdown]
# **Check:** $R * \vec{\mathbf{a}} = |\vec{\mathbf{a}}| * \vec{\mathbf{h}}$.

# %%
show_equal(R * a, G.from_real(a.magnitude()) * h)

# %% [markdown]
# **Check:** $\vec{\mathbf{b}} * R = |\vec{\mathbf{b}}| * \vec{\mathbf{h}}$. So $R$
# takes $\vec{\mathbf{a}}$ to the bisector, and the bisector on to $\vec{\mathbf{b}}$:
# half the turn each time.

# %%
show_equal(b * R, G.from_real(b.magnitude()) * h)

# %% [markdown]
# **Check:** $\vec{\mathbf{a}} * \vec{\mathbf{h}} = |\vec{\mathbf{a}}| * \tilde{R}$.

# %%
show_equal(a * h, G.from_real(a.magnitude()) * R.reverse())

# %% [markdown]
# **$R * \tilde{R} = |\vec{\mathbf{h}}|^2$, a number, so
# $R^{-1} = \tilde{R} / |\vec{\mathbf{h}}|^2$.**
#
# **Why:**
# $(\vec{\mathbf{b}} * \vec{\mathbf{a}}) * (\vec{\mathbf{a}} * \vec{\mathbf{b}}) = |\vec{\mathbf{a}}|^2 * |\vec{\mathbf{b}}|^2$,
# and the two areas cancel in the cross terms. Divide by the number and $R$ times the
# result is $1$.

# %%
show_equal(R * R.reverse(), h.magnitude_squared())

# %% [markdown]
# **The sandwich.** The two half turns are
# $\vec{\mathbf{x}} * \tilde{R} * \tilde{R} / |\vec{\mathbf{h}}|^2$. Move one
# $\tilde{R}$ to the left of $\vec{\mathbf{x}}$: a number plus an area passes a vector
# with the area's sign flipped, so
# $\vec{\mathbf{x}} * \tilde{R} = R * \vec{\mathbf{x}}$. What is left on the right is
# $\tilde{R} / |\vec{\mathbf{h}}|^2$, which is $R^{-1}$:
#
# $$R_{\vec{\mathbf{a}}}^{\vec{\mathbf{b}}}(\vec{\mathbf{x}}) = R * \vec{\mathbf{x}} * R^{-1}$$
#
# **One half of the turn is on each side of $\vec{\mathbf{x}}$, and the half on the
# right is inverted** because passing $\vec{\mathbf{x}}$ flipped its area.
#
# **Check:** passing the vector.

# %%
show_equal(x * R.reverse(), R * x)

# %%
sandwich: Vector = (R * x * R.inverse()).simplified()
sandwich

# %%
rotor_figures.sandwich(
    a=a,
    b=b,
    x=x,
    h=G.from_real(1 / h.magnitude()) * h,
    sandwich=sandwich,
    values=values,
)

# %% [markdown]
# **Check:** the sandwich is the rotation from $\vec{\mathbf{a}}$ to $\vec{\mathbf{b}}$.

# %%
show_equal(sandwich, rotation)

# %% [markdown]
# **The inverse, and not the reverse, goes on the right.** $R$ does not have length $1$,
# so with the reverse the result is also $|\vec{\mathbf{h}}|^2$ times longer. The
# inverse divides that out.
#
# **Check:** $R * \vec{\mathbf{x}} * \tilde{R}$ is $|\vec{\mathbf{h}}|^2$ times the
# rotation.

# %%
show_equal(
    r"R * \vec{\mathbf{x}} * \tilde{R}",
    R * x * R.reverse(),
    G.from_real(h.magnitude_squared()) * rotation,
    r"|\vec{\mathbf{h}}|^2 * R_{\theta}(\vec{\mathbf{x}})",
)

# %% [markdown]
# **No angle was computed to build $R$:** two lengths, a sum and a product of the two
# given vectors.
#
# **Two mirrors again.** Reflect across $\vec{\mathbf{a}}$ and then across
# $\vec{\mathbf{h}}$, the mirrors half of $\theta$ apart:
# $\vec{\mathbf{h}} * (\vec{\mathbf{a}} * \vec{\mathbf{x}} * \vec{\mathbf{a}}^{-1}) * \vec{\mathbf{h}}^{-1} = (\vec{\mathbf{h}} * \vec{\mathbf{a}}) * \vec{\mathbf{x}} * (\vec{\mathbf{h}} * \vec{\mathbf{a}})^{-1}$,
# and $\vec{\mathbf{h}} * \vec{\mathbf{a}}$ is $|\vec{\mathbf{a}}| * R$, whose length
# cancels against its inverse. So the two reflections are this sandwich.
#
# **Check:** the two reflections are the sandwich.

# %%
show_equal(
    r"\vec{\mathbf{h}} * (\vec{\mathbf{a}} * \vec{\mathbf{x}} * \vec{\mathbf{a}}^{-1}) * \vec{\mathbf{h}}^{-1}",
    (h * reflection * h.inverse()).simplified(),
    sandwich,
    r"R * \vec{\mathbf{x}} * R^{-1}",
)

# %% [markdown]
# **In gacalc** $R$ is `G.versor_from_vectors(from_vector=a, to_vector=b)`. The
# docstring of `versor_from_vectors` in `gacalc/base.py` has this derivation.
#
# **Check:** gacalc's versor is $R$.

# %%
show_equal(
    r"\text{gacalc's versor}",
    G.versor_from_vectors(from_vector=a, to_vector=b),
    R,
    r"R",
)

# %% [markdown]
# **In gacalc** the rotation from $\vec{\mathbf{a}}$ to $\vec{\mathbf{b}}$ as a
# sandwich is `versor_rotation(from_vector=a, to_vector=b)`, and the one built from
# projections is `projection_rotation(from_vector=a, to_vector=b)`.
#
# **Check:** gacalc's sandwich is the rotation above.

# %%
show_equal(versor_rotation(from_vector=a, to_vector=b)(x), rotation)

# %% [markdown]
# **Check:** gacalc's rotation from projections is the rotation above.

# %%
show_equal(projection_rotation(from_vector=a, to_vector=b)(x), rotation)

# %% [markdown]
# **In the other order, the product turns the other way:**
# $\vec{\mathbf{a}} * \vec{\mathbf{b}} * \vec{\mathbf{x}} / (|\vec{\mathbf{a}}| * |\vec{\mathbf{b}}|)$
# is the rotation from $\vec{\mathbf{b}}$ to $\vec{\mathbf{a}}$.
#
# **Why:** a number plus an area passes a vector with the area's sign flipped, and the
# area's sign is the sign of the angle.
#
# **Check:**

# %%
show_equal(
    r"\vec{\mathbf{a}} * \vec{\mathbf{b}} * \vec{\mathbf{x}} / (|\vec{\mathbf{a}}| * |\vec{\mathbf{b}}|)",
    G.from_real(1 / (a.magnitude() * b.magnitude())) * ((a * b) * x),
    rotation_from_to(from_vector=b, to_vector=a)(x).simplified(),
    r"R_{\vec{\mathbf{b}}}^{\vec{\mathbf{a}}}(\vec{\mathbf{x}})",
)

# %% [markdown]
# **The rotation by an angle, as a product.** The exponential of an area $\theta * I$
# is defined as
#
# $$e^{\theta * I} = \cos(\theta) + \sin(\theta) * I$$
#
# the versor whose two numbers are the cosine and the sine. In gacalc it is
# `(theta * I).exp()`. Here $\theta$ is a positive angle; a negative one turns the
# other way.

# %%
turn_angle: sympy.Symbol = sympy.Symbol("theta", positive=True)
turn_versor: Versor = (G.from_real(turn_angle) * e_12).exp()
turn_versor

# %% [markdown]
# **$\vec{\mathbf{x}}$ times it is the blend, $R_\theta(\vec{\mathbf{x}})$.**
#
# **Why:** $\vec{\mathbf{x}} * I$ is the quarter turn, so
# $\vec{\mathbf{x}} * (\cos(\theta) + \sin(\theta) * I)$ is
# $\cos(\theta) * \vec{\mathbf{x}} + \sin(\theta) * R_{\pi/2}(\vec{\mathbf{x}})$.
#
# **Check:**

# %%
show_equal(
    r"\vec{\mathbf{x}} * e^{\theta * I}",
    x * turn_versor,
    rotation_by(turn_angle)(x),
    r"R_\theta(\vec{\mathbf{x}})",
)

# %% [markdown]
# **A rotor is a versor of size $1$.** $e^{\theta * I}$ is one, since
# $\cos(\theta)^2 + \sin(\theta)^2 = 1$; the $R$ built from $\vec{\mathbf{a}}$ and
# $\vec{\mathbf{b}}$ above is not, which is why its sandwich needed the inverse. For a
# rotor the inverse is the reverse.

# %%
sympy.simplify(sympy.sympify(turn_versor.magnitude()))

# %% [markdown]
# **The sandwich by half the angle:** with the rotor $e^{-(\theta/2) * I}$ on the left
# and its reverse on the right, each side turns $\vec{\mathbf{x}}$ by $\theta/2$.
#
# **Why:** move the left one past $\vec{\mathbf{x}}$. Its area changes sign on the way,
# so it arrives as $e^{(\theta/2) * I}$, next to another of the same: two turns by
# $\theta/2$.

# %%
half_rotor: Versor = (G.from_real(-turn_angle / 2) * e_12).exp()
half_rotor

# %% [markdown]
# **Check:**

# %%
show_equal(
    r"e^{-(\theta/2) * I} * \vec{\mathbf{x}} * e^{(\theta/2) * I}",
    half_rotor * x * half_rotor.reverse(),
    rotation_by(turn_angle)(x),
    r"R_\theta(\vec{\mathbf{x}})",
)

# %% [markdown]
# **In gacalc** `plane_rotation(e_1, e_2)(turn_angle)` is the rotation by an angle in
# the plane of two vectors, turning from the first toward the second. It is built as
# this sandwich.
#
# **Check:** gacalc's rotation in the plane is $R_\theta(\vec{\mathbf{x}})$.

# %%
show_equal(
    r"\text{gacalc's rotation in the plane}",
    plane_rotation(e_1, e_2)(turn_angle)(x),
    rotation_by(turn_angle)(x),
    r"R_\theta(\vec{\mathbf{x}})",
)

# %% [markdown]
# **The sandwich by $I$ itself is a half turn,
# $I * \vec{\mathbf{x}} * I^{-1} = -\vec{\mathbf{x}}$.**
#
# **Why:** $I$ is $e^{(\pi/2) * I}$, a quarter turn, and a sandwich turns by twice its
# versor's angle.
#
# **Check:**

# %%
show_equal(
    r"I * \vec{\mathbf{x}} * I^{-1}",
    (e_1 * e_2) * x * e_12.inverse(),
    -1 * x,
    r"-1 * \vec{\mathbf{x}}",
)

# %% [markdown]
# **A sandwich keeps the dot and the wedge of any two vectors,** so it keeps every
# length, every angle and every signed area. Let $W$ be any number plus area that is
# not zero, and sandwich two vectors:

# %%
# twin: GacalcProofs.G2.sandwich_preserves_scalarProduct
# twin: GacalcProofs.G2.sandwich_preserves_wedge
W: Versor = z
show_proof(
    r"(W * \vec{\mathbf{x}} * W^{-1}) * (W * \vec{\mathbf{b}} * W^{-1})",
    (W * x * W.inverse()) * (W * b * W.inverse()),
    (
        r"W * \vec{\mathbf{x}} * (W^{-1} * W) * \vec{\mathbf{b}} * W^{-1}",
        W * x * (W.inverse() * W) * b * W.inverse(),
        r"grouping does not matter",
    ),
    (
        r"W * (\vec{\mathbf{x}} * \vec{\mathbf{b}}) * W^{-1}",
        W * (x * b) * W.inverse(),
        r"$W^{-1} * W = 1$",
    ),
    (
        r"(\vec{\mathbf{x}} * \vec{\mathbf{b}}) * (W * W^{-1})",
        (x * b) * (W * W.inverse()),
        r"two numbers plus areas commute, as complex numbers do",
    ),
    (r"\vec{\mathbf{x}} * \vec{\mathbf{b}}", x * b, r"$W * W^{-1} = 1$"),
)

# %% [markdown]
# The product did not change, so neither did its number, the dot, nor its area, the
# wedge.

# %% [markdown]
# ## A frame
#
# **Two vectors that are not parallel, $\vec{\mathbf{a}} \wedge \vec{\mathbf{b}} \neq 0$
# by the test for parallel, rule their own graph paper:**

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
by_subtracting: Vector = (b - project(onto=a)(b)).simplified()
by_subtracting

# %% [markdown]
# **Rotate to $\vec{\mathbf{e}}_1$, drop the first coordinate, rotate back:**

# %%
by_rotating: Vector = reject(away_from=a)(b)
by_rotating

# %% [markdown]
# **Why** they are the same: both are the rejection, whose sum with the projection is
# $\vec{\mathbf{b}}$.
#
# **Check:**

# %%
show_equal(r"\text{by subtracting}", by_subtracting, by_rotating, r"\text{by rotating}")

# %% [markdown]
# **Divide the area by $\vec{\mathbf{a}}$**,
# $\vec{\mathbf{a}}^{-1} * (\vec{\mathbf{a}} \wedge \vec{\mathbf{b}})$:

# %%
by_dividing: Vector = (a.inverse() * (a ^ b)).simplified()
by_dividing

# %% [markdown]
# **Why** it is the same:
# $\vec{\mathbf{a}} * \vec{\mathbf{b}} = \vec{\mathbf{a}} \cdot \vec{\mathbf{b}} + \vec{\mathbf{a}} \wedge \vec{\mathbf{b}}$,
# so
# $\vec{\mathbf{b}} = \vec{\mathbf{a}}^{-1} * (\vec{\mathbf{a}} \cdot \vec{\mathbf{b}}) + \vec{\mathbf{a}}^{-1} * (\vec{\mathbf{a}} \wedge \vec{\mathbf{b}})$.
# The first part is the projection, so the second is the rejection.
#
# **Check:**

# %%
show_equal(r"\text{by subtracting}", by_subtracting, by_dividing, r"\text{by dividing}")

# %% [markdown]
# **Multiply the area by $\vec{\mathbf{a}}$** (Hestenes),
# $\vec{\mathbf{a}} * (\vec{\mathbf{a}} \wedge \vec{\mathbf{b}})$: no division, and
# $|\vec{\mathbf{a}}|^2$ times longer.
#
# **Why:** $\vec{\mathbf{a}} = |\vec{\mathbf{a}}|^2 * \vec{\mathbf{a}}^{-1}$.

# %%
by_multiplying: Vector = (a * (a ^ b)).simplified()
by_multiplying

# %% [markdown]
# **Check:**

# %%
show_equal(
    r"\text{by multiplying}",
    by_multiplying,
    G.from_real(a.magnitude_squared()) * by_subtracting,
    r"|\vec{\mathbf{a}}|^2 * (\text{by subtracting})",
)

# %% [markdown]
# **Quarter turn $\vec{\mathbf{a}}$:** the same line, since everything perpendicular to
# $\vec{\mathbf{a}}$ is on it, but $\vec{\mathbf{b}}$'s side and length are lost:

# %%
rotate_90_degrees()(a)

# %% [markdown]
# All of them on one line:

# %%
figures.orthogonal_to_a(
    a=a,
    b=b,
    rejection=by_subtracting,
    scaled=by_multiplying,
    quarter_turn=rotate_90_degrees()(a),
    values=values,
)

# %% [markdown]
# **Keep $\vec{\mathbf{b}}$ instead**, and the pair is a different one:

# %%
figures.keep_either(
    a=a,
    b=b,
    b_rejection=by_subtracting,
    a_rejection=reject(away_from=b)(a),
    values=values,
)

# %% [markdown]
# **Either way the area is unchanged, now base times height.**
#
# **Why:** the rejection is $\vec{\mathbf{b}} - k * \vec{\mathbf{a}}$, and
# $\vec{\mathbf{a}} \wedge (\vec{\mathbf{b}} - k * \vec{\mathbf{a}}) = \vec{\mathbf{a}} \wedge \vec{\mathbf{b}}$
# because $\vec{\mathbf{a}} \wedge \vec{\mathbf{a}} = 0$: the cell slides along its
# base.

# %%
figures.sheared(a=a, b=b, rejection=by_subtracting, values=values)

# %% [markdown]
# **Check:**

# %%
show_equal(a ^ by_subtracting, a ^ b)

# %% [markdown]
# **In gacalc** a frame is `Frame((a, b))`, and `orthogonal_vectors()` gives
# $\vec{\mathbf{a}}$ and $\vec{\mathbf{b}}$'s rejection from it (the function underneath
# is `frame.make_orthogonal_frame`).

# %%
frame: Frame = Frame((a, b))
frame.orthogonal_vectors()[1].simplified()

# %% [markdown]
# **Check:** gacalc's second perpendicular vector is the rejection.

# %%
show_equal(
    r"\text{gacalc's second perpendicular vector}",
    frame.orthogonal_vectors()[1],
    by_subtracting,
    r"\text{the rejection}",
)

# %% [markdown]
# **The size of the area is $|\vec{\mathbf{a}}|$ times the length of the rejection:**
# base times height, with no angle in it.
#
# **Check:** both sides, squared.

# %%
show_equal(
    r"|\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}|^2",
    (a ^ b).magnitude_squared(),
    a.magnitude_squared() * by_subtracting.magnitude_squared(),
    r"|\vec{\mathbf{a}}|^2 * |\operatorname{rej}_{\vec{\mathbf{a}}}(\vec{\mathbf{b}})|^2",
)

# %% [markdown]
# **In a perpendicular pair, a vector is the sum of its two projections.** Call the pair
# $\vec{\mathbf{w}}_1 = \vec{\mathbf{a}}$ and $\vec{\mathbf{w}}_2$, the rejection.
#
# **Why:** the rejection of $\vec{\mathbf{x}}$ from $\vec{\mathbf{w}}_1$ is
# perpendicular to $\vec{\mathbf{w}}_1$, so it lies on $\vec{\mathbf{w}}_2$'s line, and
# it is its own projection onto that line. This is not so for $\vec{\mathbf{a}}$ and
# $\vec{\mathbf{b}}$ themselves, whose two projections overlap.

# %%
perpendicular_figures.frame(w_1=a, w_2=by_subtracting, values=values)

# %% [markdown]
# **Check:**

# %%
show_equal(
    r"\operatorname{proj}_{\vec{\mathbf{w}}_1}(\vec{\mathbf{x}}) + \operatorname{proj}_{\vec{\mathbf{w}}_2}(\vec{\mathbf{x}})",
    Vector.project(onto=a)(x) + Vector.project(onto=by_subtracting)(x),
    x,
    r"\vec{\mathbf{x}}",
)

# %% [markdown]
# ## QR
#
# **The frame's map sends $\vec{\mathbf{e}}_1$ to $\vec{\mathbf{a}}$ and
# $\vec{\mathbf{e}}_2$ to $\vec{\mathbf{b}}$:**
# $f(\vec{\mathbf{x}}) = x_1 * \vec{\mathbf{a}} + x_2 * \vec{\mathbf{b}}$.


# %%
def frame_map(a: Vector, b: Vector) -> ComposableFunction[Vector]:
    return ComposableFunction(
        lambda x: G.from_real(coordinate_1(x)) * a + G.from_real(coordinate_2(x)) * b,
        latex_repr="f",
        linearity=Linearity.LINEAR,
    )


frame_map(a, b)(x)

# %%
figures.unit_square_to(
    first=a,
    second=b,
    first_name=r"\vec{\mathbf{a}}",
    second_name=r"\vec{\mathbf{b}}",
    values=values,
)

# %% [markdown]
# **It is a triangle and then a rotation, $f = Q \circ R$.** $Q$ is the rotation from
# $\vec{\mathbf{e}}_1$ to $\vec{\mathbf{a}}$. $R$ is the frame's map of the turned
# frame, $\vec{\mathbf{a}}'$ and $\vec{\mathbf{b}}'$, both already computed:

# %%
u_1: Vector = rotation_from_e_1(a)(1 * e_1)
u_1

# %%
u_2: Vector = rotation_from_e_1(a)(1 * e_2)
u_2

# %% [markdown]
# Those are $Q$'s two columns,
# $\hat{\mathbf{u}}_1 = \vec{\mathbf{a}} / |\vec{\mathbf{a}}|$ and $\hat{\mathbf{u}}_2$
# its quarter turn: the perpendicular pair of the last section, at length $1$.
# ($\hat{\mathbf{u}}_2$ points the other way from the rejection when the frame is
# clockwise.)

# %%
figures.orthogonal_sets(
    a=a, b=b, rejection=by_subtracting, u_1=u_1, u_2=u_2, values=values
)

# %% [markdown]
# $R$'s two columns:

# %%
R_matrix: sympy.Matrix = sympy.Matrix(
    [
        [coordinate_1(a_turned), coordinate_1(b_turned)],
        [coordinate_2(a_turned), coordinate_2(b_turned)],
    ]
)
R_matrix

# %%
figures.turned_frame(a=a, b=b, a_turned=a_turned, b_turned=b_turned, values=values)

# %% [markdown]
# $R$ carries the unit square to the turned frame's cell:

# %%
figures.unit_square_to(
    first=a_turned,
    second=b_turned,
    first_name=r"\vec{\mathbf{a}}'",
    second_name=r"\vec{\mathbf{b}}'",
    values=values,
)

# %% [markdown]
# and $Q$ turns that cell onto the frame's:

# %%
figures.cell_turned(a=a, b=b, a_turned=a_turned, b_turned=b_turned, values=values)

# %% [markdown]
# **Why:** $Q^{-1}$ is linear, so
# $Q^{-1}(f(\vec{\mathbf{x}})) = x_1 * \vec{\mathbf{a}}' + x_2 * \vec{\mathbf{b}}'$.
# $\vec{\mathbf{a}}'$ lies on the $\vec{\mathbf{e}}_1$ axis, which is the $0$ in the
# corner. The entries are $|\vec{\mathbf{a}}|$, the dot over $|\vec{\mathbf{a}}|$, and
# the signed area over $|\vec{\mathbf{a}}|$, which is the cell's signed height.
#
# **Check:** $Q(R(\vec{\mathbf{x}})) = f(\vec{\mathbf{x}})$.

# %%
show_equal(
    r"Q(R(\vec{\mathbf{x}}))",
    rotation_from_e_1(a)(frame_map(a_turned, b_turned)(x)),
    frame_map(a, b)(x),
    r"f(\vec{\mathbf{x}})",
)

# %% [markdown]
# **The diagonal multiplies to the signed area,** base times height.
#
# **Why:** $a'_1$ is $|\vec{\mathbf{a}}|$, the base, and $b'_2$ is how far
# $\vec{\mathbf{b}}$ reaches across it, the signed height.
#
# **Check:**

# %%
show_equal(
    r"a'_1 * b'_2",
    coordinate_1(a_turned) * coordinate_2(b_turned),
    (a ^ b).coefficient(e_12),
    r"\text{the coefficient of } \vec{\mathbf{a}} \wedge \vec{\mathbf{b}}",
)

# %% [markdown]
# **In gacalc** `frame.orthonormal_vectors()` gives $Q$'s columns as the perpendicular
# pair at length $1$, so its second one follows the rejection and is
# $-\hat{\mathbf{u}}_2$ for a clockwise frame. `frame.coefficients()` is $R$ with the
# lengths divided out: row $i$ holds how many of each perpendicular vector make up the
# frame's vector $i$.

# %%
sympy.Matrix(frame.coefficients())

# %% [markdown]
# **Check:** gacalc's first unit vector is $\hat{\mathbf{u}}_1$.

# %%
show_equal(
    r"\text{gacalc's first unit vector}",
    frame.orthonormal_vectors()[0],
    u_1,
    r"\hat{\mathbf{u}}_1",
)

# %% [markdown]
# **Check:** the entry below the diagonal is $R$'s corner entry over
# $|\vec{\mathbf{a}}|$.

# %%
show_equal(frame.coefficients()[1][0], coordinate_1(b_turned) / coordinate_1(a_turned))

# %% [markdown]
# **As matrices.** A linear map is known by where it sends $\vec{\mathbf{e}}_1$ and
# $\vec{\mathbf{e}}_2$; write those two vectors as the columns of a matrix. The frame's
# map $f$ has the columns $\vec{\mathbf{a}}$ and $\vec{\mathbf{b}}$:
#
#
# **Why** two vectors are enough: every $\vec{\mathbf{x}}$ is
# $x_1 * \vec{\mathbf{e}}_1 + x_2 * \vec{\mathbf{e}}_2$, and a linear map sends that
# to $x_1$ of the first column plus $x_2$ of the second.


# %%
def matrix_of_columns(first: Vector, second: Vector) -> sympy.Matrix:
    return sympy.Matrix(
        [
            [coordinate_1(first), coordinate_1(second)],
            [coordinate_2(first), coordinate_2(second)],
        ]
    )


F_matrix: sympy.Matrix = matrix_of_columns(a, b)
F_matrix

# %% [markdown]
# $Q$ has the columns $\hat{\mathbf{u}}_1$ and $\hat{\mathbf{u}}_2$:

# %%
Q_matrix: sympy.Matrix = matrix_of_columns(u_1, u_2)
Q_matrix

# %% [markdown]
# **Composing two linear maps multiplies their matrices, so $Q * R = F$.** The product
# of the two matrices, simplified, is $f$'s matrix:
#
# **Why:** the first column of $F$ is
# $f(\vec{\mathbf{e}}_1) = Q(R(\vec{\mathbf{e}}_1))$. $R(\vec{\mathbf{e}}_1)$ is the
# first column of $R$, two numbers, and $Q$ sends them to that many of each of its own
# columns. That is the rule for multiplying the matrix $Q$ by a column. The second
# column is the same.

# %%
(Q_matrix * R_matrix).applyfunc(sympy.simplify)

# %% [markdown]
# **gacalc's table is triangular with ones on its diagonal.**
#
# **Why:** $\vec{\mathbf{a}}$ is the first perpendicular vector itself, one of it and
# none of the second. $\vec{\mathbf{b}}$ is its projection, so many of
# $\vec{\mathbf{a}}$, plus its rejection, one of the second.
#
# **What a linear map does to areas.** It multiplies every area by one number, its
# **volume change**: the signed area of the cell it makes of the unit square. For the
# frame's map that number is the one in $\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}$.
#
# **Why:** the wedge distributes, so the wedge of two images is the wedge of the inputs
# times the wedge of the images of $\vec{\mathbf{e}}_1$ and $\vec{\mathbf{e}}_2$.
#
# **Check,** with the two inputs $\vec{\mathbf{x}}$ and $\vec{\mathbf{p}}$:

# %%
show_equal(
    r"f(\vec{\mathbf{x}}) \wedge f(\vec{\mathbf{p}})",
    frame_map(a, b)(x) ^ frame_map(a, b)(p),
    G.from_real((a ^ b).coefficient(e_12)) * (x ^ p),
    r"(a_1 * b_2 - a_2 * b_1) * (\vec{\mathbf{x}} \wedge \vec{\mathbf{p}})",
)

# %% [markdown]
# **An even stretch by $k$ multiplies areas by $k^2$:**
#
# **Why:** one $k$ comes out of each of the two vectors.

# %%
show_equal(
    r"(k * \vec{\mathbf{a}}) \wedge (k * \vec{\mathbf{b}})",
    (G.from_real(k) * a) ^ (G.from_real(k) * b),
    G.from_real(k**2) * (a ^ b),
    r"k^2 * (\vec{\mathbf{a}} \wedge \vec{\mathbf{b}})",
)

# %% [markdown]
# **A stretch with its own factor for each axis multiplies them by $m_1 * m_2$:**
#
# **Why:** the unit square becomes a rectangle with sides $m_1$ and $m_2$, and a
# linear map multiplies every area by the same number.

# %%
show_equal(
    r"S(\vec{\mathbf{a}}) \wedge S(\vec{\mathbf{b}})",
    stretch(a) ^ stretch(b),
    G.from_real(m_1 * m_2) * (a ^ b),
    r"m_1 * m_2 * (\vec{\mathbf{a}} \wedge \vec{\mathbf{b}})",
)

# %% [markdown]
# **A shear leaves them alone.** A shear moves each point sideways by $k$ times its
# height. It is the slide of a cell along its base, from "Making the frame
# perpendicular", done to the whole sheet.
#
#
# **Why:** the unit square keeps its base $\vec{\mathbf{e}}_1$, and its other side
# becomes $\vec{\mathbf{e}}_2 + k * \vec{\mathbf{e}}_1$. Then $\vec{\mathbf{e}}_1
# \wedge (\vec{\mathbf{e}}_2 + k * \vec{\mathbf{e}}_1) = \vec{\mathbf{e}}_1 \wedge
# \vec{\mathbf{e}}_2$, since $\vec{\mathbf{e}}_1 \wedge \vec{\mathbf{e}}_1 = 0$.


# %%
def shear(k: Real) -> InvertibleFunction[Vector]:
    return InvertibleFunction(
        func=lambda x: x + G.from_real(k * coordinate_2(x)) * e_1,
        latex_repr=function_label("H", [sympy.latex(k)]),
        inverse=lambda x: x - G.from_real(k * coordinate_2(x)) * e_1,
        latex_repr_inv=function_label("H", [sympy.latex(k)], inverse=True),
        linearity=Linearity.LINEAR,
    )


shear(k)(x)

# %%
show_equal(
    r"H_k(\vec{\mathbf{a}}) \wedge H_k(\vec{\mathbf{b}})",
    shear(k)(a) ^ shear(k)(b),
    a ^ b,
    r"\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}",
)

# %% [markdown]
# **So does a rotation,** which keeps every length and every angle:
#
# **Why:** the area is $|\vec{\mathbf{a}}| * |\vec{\mathbf{b}}| * \sin(\theta)$, the
# two lengths and the angle from the first to the second.

# %%
show_equal(
    r"R_\theta(\vec{\mathbf{a}}) \wedge R_\theta(\vec{\mathbf{b}})",
    rotation_by(theta)(a) ^ rotation_by(theta)(b),
    a ^ b,
    r"\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}",
)

# %% [markdown]
# **Congruent and similar.** Two figures are **congruent** when one is carried onto the
# other by maps that keep every length: translates, rotations and reflections. They are
# **similar** when an even stretch is allowed too: every length is multiplied by the
# same $|k|$, every angle is kept, and every area is multiplied by $k^2$. A stretch with
# two factors and a shear keep neither lengths nor angles.
#
# **Why** the last: the shear sends $\vec{\mathbf{e}}_2$ to
# $\vec{\mathbf{e}}_2 + k * \vec{\mathbf{e}}_1$, which is longer than $1$ and no
# longer perpendicular to $\vec{\mathbf{e}}_1$. A stretch by $2$ and $1$ sends
# $\vec{\mathbf{e}}_1 + \vec{\mathbf{e}}_2$ to
# $2 * \vec{\mathbf{e}}_1 + \vec{\mathbf{e}}_2$, and its angle from the
# $\vec{\mathbf{e}}_1$ axis is no longer half of a right angle.

# %% [markdown]
# ## The dual
#
# $I = \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2$ is the unit of area, and **the dual of
# $\vec{\mathbf{a}}$ is $\vec{\mathbf{a}} * I^{-1}$:**

# %%
I_inverse: Bivector = e_12.inverse()
a_dual: Vector = a * I_inverse
a_dual

# %% [markdown]
# **In coordinates:**

# %%
# twin: GacalcProofs.Gn.Dim2.dual_coords
show_proof(
    r"\vec{\mathbf{a}} * I^{-1}",
    a * I_inverse,
    (
        r"-1 * (\vec{\mathbf{a}} * I)",
        -1 * (a * e_12),
        r"$I * I = -1$, so $I^{-1} = -I$",
    ),
    (
        r"-1 * (a_1 * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2 + a_2 * \vec{\mathbf{e}}_2 * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2)",
        -1
        * (G.from_real(a_1) * (e_1 * e_1 * e_2) + G.from_real(a_2) * (e_2 * e_1 * e_2)),
        r"$\vec{\mathbf{a}}$ in coordinates, and distribute",
    ),
    (
        r"-1 * (a_1 * \vec{\mathbf{e}}_2 - a_2 * \vec{\mathbf{e}}_1)",
        -1 * (G.from_real(a_1) * e_2 - G.from_real(a_2) * e_1),
        r"$\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_1 = 1$; swap once, then $\vec{\mathbf{e}}_2 * \vec{\mathbf{e}}_2 = 1$",
    ),
    (
        r"a_2 * \vec{\mathbf{e}}_1 - a_1 * \vec{\mathbf{e}}_2",
        G.from_real(a_2) * e_1 - G.from_real(a_1) * e_2,
        r"multiply by $-1$",
    ),
)

# %% [markdown]
# **It is $\vec{\mathbf{a}}$'s quarter turn the other way, so it has
# $\vec{\mathbf{a}}$'s length.**
#
# **Why:** $I^{-1} = -I$, and $I$ on the right is the quarter turn.
#
# **Check:**

# %%
show_equal(
    r"\vec{\mathbf{a}} * I^{-1}",
    a_dual,
    -1 * rotate_90_degrees()(a),
    r"-1 * R_{\pi/2}(\vec{\mathbf{a}})",
)

# %% [markdown]
# **It is perpendicular to $\vec{\mathbf{a}}$.** Nothing in the proof needs a
# coordinate. The dot of two vectors is the number in their product, and that product
# has no number in it:

# %%
show_proof(
    r"\vec{\mathbf{a}} \cdot (\vec{\mathbf{a}} * I^{-1})",
    a.dot(a_dual),
    (
        r"\langle \vec{\mathbf{a}} * (\vec{\mathbf{a}} * I^{-1}) \rangle_0",
        (a * (a * I_inverse)).r_vector_part(0),
        r"the dot of two vectors is the grade $0$ part of their product",
    ),
    (
        r"\langle (\vec{\mathbf{a}} * \vec{\mathbf{a}}) * I^{-1} \rangle_0",
        ((a * a) * I_inverse).r_vector_part(0),
        r"grouping does not matter",
    ),
    (
        r"\langle |\vec{\mathbf{a}}|^2 * I^{-1} \rangle_0",
        (G.from_real(a.magnitude_squared()) * I_inverse).r_vector_part(0),
        r"a vector times itself is its length squared",
    ),
    (r"0", 0, r"a number times an area is all area: it has no grade $0$ part"),
)

# %% [markdown]
# **So the cosine of the angle between them is $0$,** a right angle: the cosine is
# that dot over $|\vec{\mathbf{a}}| * |\vec{\mathbf{a}} * I^{-1}|$, which is
# $|\vec{\mathbf{a}}|^2$ and not zero.

# %%
dual_figures.dual(a=a, a_dual=a_dual, values=values)

# %% [markdown]
# **In gacalc** the dual is `a.dual()`, defined by the same product,
# $\vec{\mathbf{a}} * I^{-1}$.
#
# **Check:** gacalc's dual is the one above.

# %%
show_equal(r"\text{gacalc's dual}", a.dual(), a_dual, r"\vec{\mathbf{a}} * I^{-1}")

# %% [markdown]
# **The dual of an area is a number, its signed area, and the dual of a number is an
# area.**
#
# **Why:** an area is a number times $I$, and $I * I^{-1} = 1$. A number times
# $I^{-1}$ is all area.

# %%
(a ^ b).dual()

# %%
G.from_real(k).dual()

# %% [markdown]
# **Check:** the dual of the wedge is gacalc's signed area.

# %%
show_equal(
    r"(\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}) * I^{-1}",
    (a ^ b).dual(),
    a.signed_area(b),
    r"\text{the signed area}",
)

# %% [markdown]
# ## The reciprocal frame
#
# **Wanted: a vector $\vec{\mathbf{a}}^1$ that reads $s$ with one dot product,**
# $\vec{\mathbf{a}}^1 \cdot \vec{\mathbf{x}} = s$ for
# $\vec{\mathbf{x}} = s * \vec{\mathbf{a}} + t * \vec{\mathbf{b}}$, and
# $\vec{\mathbf{b}}^1$ that reads $t$. Dotting is linear, so that asks for
#
# $$\vec{\mathbf{a}}^1 \cdot \vec{\mathbf{a}} = 1, \quad \vec{\mathbf{a}}^1 \cdot \vec{\mathbf{b}} = 0, \quad \vec{\mathbf{b}}^1 \cdot \vec{\mathbf{a}} = 0, \quad \vec{\mathbf{b}}^1 \cdot \vec{\mathbf{b}} = 1$$
#
# **They are
# $\vec{\mathbf{a}}^1 = \vec{\mathbf{b}} * (\vec{\mathbf{a}} \wedge \vec{\mathbf{b}})^{-1}$
# and
# $\vec{\mathbf{b}}^1 = -\vec{\mathbf{a}} * (\vec{\mathbf{a}} \wedge \vec{\mathbf{b}})^{-1}$.**
#
# **Why:** $\vec{\mathbf{a}}^1$ is perpendicular to $\vec{\mathbf{b}}$, so it is a
# multiple of $\vec{\mathbf{b}}$'s dual. That dual's dot with $\vec{\mathbf{a}}$ is the
# grade 0 part of
# $\vec{\mathbf{a}} * \vec{\mathbf{b}} * I^{-1} = (\vec{\mathbf{a}} \cdot \vec{\mathbf{b}} + \vec{\mathbf{a}} \wedge \vec{\mathbf{b}}) * I^{-1}$,
# which is the signed area, the number in $\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}$.
# Divide the dual by it. For $\vec{\mathbf{b}}^1$ exchange the two, and the area changes
# sign.

# %%
area_inverse: Bivector = (a ^ b).inverse()
a_reciprocal: Vector = (b * area_inverse).simplified()
a_reciprocal

# %%
b_reciprocal: Vector = (-1 * (a * area_inverse)).simplified()
b_reciprocal

# %%
reciprocal_figures.plane(
    a=a,
    b=b,
    a_reciprocal=a_reciprocal,
    b_reciprocal=b_reciprocal,
    values=values,
)

# %% [markdown]
# **Check:** the four dot products, $\vec{\mathbf{a}}^1$ in the first row and
# $\vec{\mathbf{b}}^1$ in the second.

# %%
sympy.Matrix(
    [
        [
            sympy.simplify(sympy.sympify(reciprocal.dot(vector).scalar_part()))
            for vector in (a, b)
        ]
        for reciprocal in (a_reciprocal, b_reciprocal)
    ]
)

# %% [markdown]
# **$\vec{\mathbf{b}}^1$ is $\vec{\mathbf{b}}$'s rejection from $\vec{\mathbf{a}}$, over
# its length squared.**
#
# **Why:** the rejection is perpendicular to $\vec{\mathbf{a}}$, and its dot with
# $\vec{\mathbf{b}}$ is its own length squared, because $\vec{\mathbf{b}}$ is the
# rejection plus a part along $\vec{\mathbf{a}}$.
#
# **Check:**

# %%
show_equal(
    b_reciprocal,
    G.from_real(1 / by_subtracting.magnitude_squared()) * by_subtracting,
)

# %% [markdown]
# **In gacalc** the reciprocal vectors are `frame.reciprocal_vectors()` (the function
# underneath is `frame.reciprocal_frame`).
#
# **Check:** gacalc's $\vec{\mathbf{a}}^1$ is the one above.

# %%
show_equal(frame.reciprocal_vectors()[0], a_reciprocal)

# %% [markdown]
# **Check:** gacalc's $\vec{\mathbf{b}}^1$ is the one above.

# %%
show_equal(frame.reciprocal_vectors()[1], b_reciprocal)

# %% [markdown]
# **Any vector perpendicular to $\vec{\mathbf{b}}$ gives $\vec{\mathbf{a}}^1$: divide it
# by its dot with $\vec{\mathbf{a}}$,**
# $\vec{\mathbf{a}}^1 = \vec{\mathbf{n}} / (\vec{\mathbf{n}} \cdot \vec{\mathbf{a}})$.
#
# **Why:** everything perpendicular to $\vec{\mathbf{b}}$ is on one line, so
# $\vec{\mathbf{n}}$ is a multiple of $\vec{\mathbf{a}}^1$, and dividing by
# $\vec{\mathbf{n}} \cdot \vec{\mathbf{a}}$ makes the dot with $\vec{\mathbf{a}}$ equal
# to $1$.
#
# **Check,** with $\vec{\mathbf{n}}$ a number $k$ times $\vec{\mathbf{b}}$'s dual:

# %%
normal_to_b: Vector = G.from_real(k) * (b * I_inverse)
show_equal(
    r"\vec{\mathbf{n}} / (\vec{\mathbf{n}} \cdot \vec{\mathbf{a}})",
    G.from_real(1 / normal_to_b.dot(a).scalar_part()) * normal_to_b,
    a_reciprocal,
    r"\vec{\mathbf{a}}^1",
)

# %% [markdown]
# ## The frame's inverse
#
# The frame's map $f$ sends $s * \vec{\mathbf{e}}_1 + t * \vec{\mathbf{e}}_2$ to
# $s * \vec{\mathbf{a}} + t * \vec{\mathbf{b}}$. **Every $\vec{\mathbf{x}}$ is
# $s * \vec{\mathbf{a}} + t * \vec{\mathbf{b}}$ for exactly one $s$ and one $t$,** so
# $f$ has an inverse: the function that finds them. Here it is found four ways.
#
# ### The rule for reading one coordinate
#
# **If $\vec{\mathbf{n}}$ is perpendicular to $\vec{\mathbf{b}}$ and not to
# $\vec{\mathbf{a}}$, then
# $s = (\vec{\mathbf{n}} \cdot \vec{\mathbf{x}}) / (\vec{\mathbf{n}} \cdot \vec{\mathbf{a}})$.**
# The same with $\vec{\mathbf{a}}$ and $\vec{\mathbf{b}}$ exchanged reads $t$.
#
# **Why:** dot both sides of
# $\vec{\mathbf{x}} = s * \vec{\mathbf{a}} + t * \vec{\mathbf{b}}$ with
# $\vec{\mathbf{n}}$. The dot is linear, and
# $\vec{\mathbf{n}} \cdot \vec{\mathbf{b}} = 0$, so
# $\vec{\mathbf{n}} \cdot \vec{\mathbf{x}} = s * (\vec{\mathbf{n}} \cdot \vec{\mathbf{a}})$.
# In a picture: project $\vec{\mathbf{x}}$ and $\vec{\mathbf{a}}$ onto
# $\vec{\mathbf{n}}$, and $s$ is one shadow over the other. Three of the four ways below
# are this rule with a different $\vec{\mathbf{n}}$.


# %%
def read_coordinate(x: Vector, along: Vector, normal: Vector) -> Real:
    return sympy.simplify(
        sympy.sympify(normal.dot(x).scalar_part() / normal.dot(along).scalar_part())
    )


# %% [markdown]
# **Check:** build a point from two numbers $\sigma$ and $\tau$, take any vector
# perpendicular to $\vec{\mathbf{b}}$ (a number $k$ times $\vec{\mathbf{b}}$'s dual),
# and read $\sigma$ back.

# %%
sigma: sympy.Symbol = sympy.Symbol("sigma", real=True)
tau: sympy.Symbol = sympy.Symbol("tau", real=True)
built: Vector = G.from_real(sigma) * a + G.from_real(tau) * b
show_equal(
    r"\text{the coordinate read}",
    read_coordinate(built, along=a, normal=G.from_real(k) * (b * I_inverse)),
    sigma,
    r"\sigma",
)

# %% [markdown]
# **Check:** the same for $\tau$, with a vector perpendicular to $\vec{\mathbf{a}}$.

# %%
show_equal(
    r"\text{the coordinate read}",
    read_coordinate(built, along=b, normal=G.from_real(k) * a_dual),
    tau,
    r"\tau",
)

# %% [markdown]
# ### By peeling, from the last vector
#
# **$t$ is read first, with $\vec{\mathbf{n}}$ the rejection of $\vec{\mathbf{b}}$ from
# $\vec{\mathbf{a}}$,** which "Making the frame perpendicular" built perpendicular to
# $\vec{\mathbf{a}}$:

# %%
figures.peel_setup(a=a, b=b, x=x, rejection=by_subtracting, values=values)

# %%
t: Real = read_coordinate(x, along=b, normal=by_subtracting)
t

# %% [markdown]
# $\vec{\mathbf{x}}$ and $\vec{\mathbf{b}}$ both stand on $\vec{\mathbf{a}}$'s line, and
# the rejection measures height above it, so $t$ is one height over the other:

# %%
figures.peel_heights(
    a=a,
    b=b,
    x=x,
    b_foot=project(onto=a)(b),
    x_foot=project(onto=a)(x),
    values=values,
)

# %% [markdown]
# **Take $t * \vec{\mathbf{b}}$ away.** What is left is $s * \vec{\mathbf{a}}$, a
# one-vector frame:

# %%
along_a: Vector = (x - G.from_real(t) * b).simplified()
along_a

# %%
figures.peel_slide(a=a, b=b, x=x, along_a=along_a, values=values)

# %% [markdown]
# **Then $s$ is read with $\vec{\mathbf{n}} = \vec{\mathbf{a}}$,** since no other frame
# vector is left to be perpendicular to:

# %%
s: Real = read_coordinate(along_a, along=a, normal=a)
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
# **The order is forced.** Of the perpendicular pair, only the rejection is
# perpendicular to a frame vector; $\vec{\mathbf{a}}$ is not perpendicular to
# $\vec{\mathbf{b}}$, so $s$ cannot be read from $\vec{\mathbf{x}}$ first.
#
# **Check:** rebuilt from them, it is $\vec{\mathbf{x}}$.

# %%
show_equal(G.from_real(s) * a + G.from_real(t) * b, x)

# %% [markdown]
# ### By the reciprocal frame
#
# **$\vec{\mathbf{n}} = \vec{\mathbf{a}}^1$ reads $s$ and
# $\vec{\mathbf{n}} = \vec{\mathbf{b}}^1$ reads $t$, each with one dot product.**
#
# **Why:** $\vec{\mathbf{a}}^1$ is perpendicular to $\vec{\mathbf{b}}$, so the rule
# applies, and $\vec{\mathbf{a}}^1 \cdot \vec{\mathbf{a}} = 1$, so there is nothing to
# divide by. Neither reading needs the other, so there is no order.
#
# **Check:** $\vec{\mathbf{a}}^1 \cdot \vec{\mathbf{x}} = s$.

# %%
show_equal(a_reciprocal.dot(x).scalar_part(), s)

# %% [markdown]
# **Check:** $\vec{\mathbf{b}}^1 \cdot \vec{\mathbf{x}} = t$.

# %%
show_equal(b_reciprocal.dot(x).scalar_part(), t)

# %% [markdown]
# ### By ratios of areas
#
# **$s = (\vec{\mathbf{x}} \wedge \vec{\mathbf{b}}) / (\vec{\mathbf{a}} \wedge \vec{\mathbf{b}})$
# and
# $t = (\vec{\mathbf{a}} \wedge \vec{\mathbf{x}}) / (\vec{\mathbf{a}} \wedge \vec{\mathbf{b}})$.**
#
# **Why:** wedge both sides of
# $\vec{\mathbf{x}} = s * \vec{\mathbf{a}} + t * \vec{\mathbf{b}}$ with
# $\vec{\mathbf{a}}$ on the left. $\vec{\mathbf{a}} \wedge \vec{\mathbf{a}} = 0$ leaves
# $\vec{\mathbf{a}} \wedge \vec{\mathbf{x}} = t * (\vec{\mathbf{a}} \wedge \vec{\mathbf{b}})$.
# Wedge with $\vec{\mathbf{b}}$ on the right for $s$. Both areas in a ratio stand on the
# same base, so each ratio is again one height over another.


# %%
def ratio(numerator: Bivector, denominator: Bivector) -> Real:
    return sympy.simplify(
        sympy.sympify((numerator * denominator.inverse()).scalar_part())
    )


# %% [markdown]
# **Check:** the ratio for $s$ is $s$.

# %%
show_equal(
    r"\frac{\vec{\mathbf{x}} \wedge \vec{\mathbf{b}}}{\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}}",
    ratio(x ^ b, a ^ b),
    s,
    r"s",
)

# %% [markdown]
# **Check:** the ratio for $t$ is $t$.

# %%
show_equal(
    r"\frac{\vec{\mathbf{a}} \wedge \vec{\mathbf{x}}}{\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}}",
    ratio(a ^ x, a ^ b),
    t,
    r"t",
)

# %% [markdown]
# ### By $Q$ and $R$
#
# **Turn $\vec{\mathbf{x}}$ back by $Q$, then solve the triangle $R$ from its last
# row.** The frame's map is $Q \circ R$, so its inverse is $R^{-1} \circ Q^{-1}$. Turned
# back, $\vec{\mathbf{a}}'$ lies along $\vec{\mathbf{e}}_1$, so only $\vec{\mathbf{b}}'$
# has a height: $t = x'_2 / b'_2$, and then $s = (x'_1 - t * b'_1) / a'_1$.

# %%
figures.turned_frame(a=a, b=b, a_turned=a_turned, b_turned=b_turned, values=values)

# %% [markdown]
# **Check:** the last row's $t$ is $t$.

# %%
t_from_triangle: Real = coordinate_2(x_turned) / coordinate_2(b_turned)
show_equal(r"t \text{ from the triangle}", t_from_triangle, t, r"t")

# %% [markdown]
# **Check:** the first row's $s$ is $s$.

# %%
show_equal(
    (coordinate_1(x_turned) - t_from_triangle * coordinate_1(b_turned))
    / coordinate_1(a_turned),
    s,
)

# %% [markdown]
# This is the peel in $Q$'s coordinates: $\vec{\mathbf{e}}_2$ is where $Q^{-1}$ puts the
# rejection's direction.
#
# ### The inverse, as a function
#
# Each way gives a function from $\vec{\mathbf{x}}$ to
# $s * \vec{\mathbf{e}}_1 + t * \vec{\mathbf{e}}_2$:


# %%
def by_peeling(a: Vector, b: Vector) -> Callable[[Vector], Vector]:
    w: Vector = (b - project(onto=a)(b)).simplified()

    def coordinates(x: Vector) -> Vector:
        t: Real = read_coordinate(x, along=b, normal=w)
        s: Real = read_coordinate(x - G.from_real(t) * b, along=a, normal=a)
        return G.from_real(s) * e_1 + G.from_real(t) * e_2

    return coordinates


def by_reciprocal_frame(a: Vector, b: Vector) -> Callable[[Vector], Vector]:
    A_inverse: Bivector = (a ^ b).inverse()
    a_1: Vector = b * A_inverse
    b_1: Vector = -1 * (a * A_inverse)
    return lambda x: (
        G.from_real(a_1.dot(x).scalar_part()) * e_1
        + G.from_real(b_1.dot(x).scalar_part()) * e_2
    )


def by_areas(a: Vector, b: Vector) -> Callable[[Vector], Vector]:
    return lambda x: (
        G.from_real(ratio(x ^ b, a ^ b)) * e_1 + G.from_real(ratio(a ^ x, a ^ b)) * e_2
    )


def by_triangle(a: Vector, b: Vector) -> Callable[[Vector], Vector]:
    Q_inverse: InvertibleFunction[Vector] = inverse(rotation_from_e_1(a))
    a_turned: Vector = Q_inverse(a)
    b_turned: Vector = Q_inverse(b)

    def coordinates(x: Vector) -> Vector:
        x_turned: Vector = Q_inverse(x)
        t: Real = coordinate_2(x_turned) / coordinate_2(b_turned)
        s: Real = (coordinate_1(x_turned) - t * coordinate_1(b_turned)) / coordinate_1(
            a_turned
        )
        return G.from_real(s) * e_1 + G.from_real(t) * e_2

    return coordinates


def invertible_frame_map(
    a: Vector,
    b: Vector,
    method: Callable[[Vector, Vector], Callable[[Vector], Vector]],
) -> InvertibleFunction[Vector]:
    return InvertibleFunction(
        func=frame_map(a, b),
        latex_repr="f",
        inverse=method(a, b),
        latex_repr_inv="f^{-1}",
        linearity=Linearity.LINEAR,
    )


# %%
f_peel: InvertibleFunction[Vector] = invertible_frame_map(a, b, method=by_peeling)
inverse(f_peel)(x).simplified()

# %% [markdown]
# **Each one undoes $f$, on both sides.**
#
# **Why:** $f^{-1}(f(\vec{\mathbf{x}})) = \vec{\mathbf{x}}$ because the coordinates are
# unique: $f(\vec{\mathbf{x}})$ is built from $\vec{\mathbf{x}}$'s two numbers, and each
# way reads those two numbers back. $f(f^{-1}(\vec{\mathbf{x}})) = \vec{\mathbf{x}}$ is
# the rebuilding checked above.
#
# **Check,** by peeling: $f^{-1}(f(\vec{\mathbf{x}})) = \vec{\mathbf{x}}$, then
# $f(f^{-1}(\vec{\mathbf{x}})) = \vec{\mathbf{x}}$.

# %%
show_equal(
    r"f^{-1}(f(\vec{\mathbf{x}}))", inverse(f_peel)(f_peel(x)), x, r"\vec{\mathbf{x}}"
)

# %%
show_equal(f_peel(inverse(f_peel)(x)), x)

# %% [markdown]
# **Check,** by the reciprocal frame:

# %%
f_reciprocal: InvertibleFunction[Vector] = invertible_frame_map(
    a, b, method=by_reciprocal_frame
)
show_equal(inverse(f_reciprocal)(f_reciprocal(x)), x)

# %%
show_equal(f_reciprocal(inverse(f_reciprocal)(x)), x)

# %% [markdown]
# **Check,** by ratios of areas:

# %%
f_areas: InvertibleFunction[Vector] = invertible_frame_map(a, b, method=by_areas)
show_equal(
    r"f^{-1}(f(\vec{\mathbf{x}}))", inverse(f_areas)(f_areas(x)), x, r"\vec{\mathbf{x}}"
)

# %%
show_equal(f_areas(inverse(f_areas)(x)), x)

# %% [markdown]
# **Check,** by $Q$ and $R$:

# %%
f_triangle: InvertibleFunction[Vector] = invertible_frame_map(a, b, method=by_triangle)
show_equal(inverse(f_triangle)(f_triangle(x)), x)

# %%
show_equal(f_triangle(inverse(f_triangle)(x)), x)

# %% [markdown]
# **The four are the same function.**
#
# **Why:** each undoes $f$, and a function has at most one inverse:
# $g(\vec{\mathbf{x}}) = g(f(h(\vec{\mathbf{x}}))) = h(\vec{\mathbf{x}})$ for any two of
# them, $g$ and $h$.
#
# **Check:** each of the other three is the peel.

# %%
show_equal(inverse(f_reciprocal)(x), inverse(f_peel)(x))

# %%
show_equal(
    r"f^{-1}(\vec{\mathbf{x}}) \text{ by areas}",
    inverse(f_areas)(x),
    inverse(f_peel)(x),
    r"f^{-1}(\vec{\mathbf{x}}) \text{ by peeling}",
)

# %%
show_equal(inverse(f_triangle)(x), inverse(f_peel)(x))

# %% [markdown]
# **In gacalc** `frame.to_invertible_function()` is the frame's map with its inverse.
# gacalc has the first two ways: the reciprocal frame (the default) and the peel
# (`InverseMethod.PEEL`). Both use the reading rule, written as one shadow over the
# other: `coordinate_along(P_n(x), along=P_n(a))`.
#
# **Check:** gacalc's map is the frame's map above.

# %%
show_equal(
    r"\text{gacalc's map}",
    frame.to_invertible_function()(x),
    frame_map(a, b)(x),
    r"f(\vec{\mathbf{x}})",
)

# %% [markdown]
# **Check:** gacalc's inverse by peeling is the peel above.

# %%
show_equal(
    r"\text{gacalc's inverse by peeling}",
    inverse(frame.to_invertible_function(inverse_method=InverseMethod.PEEL))(x),
    inverse(f_peel)(x),
    r"\text{the peel above}",
)

# %% [markdown]
# **Check:** gacalc's inverse by the reciprocal frame is the one above.

# %%
show_equal(inverse(frame.to_invertible_function())(x), inverse(f_reciprocal)(x))

# %% [markdown]
# ## The algebra, in one place
#
# Nothing here is new. It gathers what the sections above built: the rules, the laws,
# and the kinds of element. This is $\mathcal{G}_2$, the geometric algebra of the plane.
#
# **Every element is a sum of four pieces:** a number, a multiple of
# $\vec{\mathbf{e}}_1$, a multiple of $\vec{\mathbf{e}}_2$, and a multiple of
# $I = \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2$.
#
# **Two rules say how $\vec{\mathbf{e}}_1$ and $\vec{\mathbf{e}}_2$ multiply** (from
# "The rules for $\vec{\mathbf{e}}_1$ and $\vec{\mathbf{e}}_2$"). Each times itself is
# $1$:

# %%
show(e_1 * e_1, e_2 * e_2)

# %% [markdown]
# and swapping the two flips the sign:

# %%
show(e_1 * e_2, e_2 * e_1)

# %% [markdown]
# **The table follows from the two rules,** a row times a column (from "More than two
# factors"):
#
# | | $1$ | $\vec{\mathbf{e}}_1$ | $\vec{\mathbf{e}}_2$ | $I$ |
# | -- | -- | -- | -- | -- |
# | $1$ | $1$ | $\vec{\mathbf{e}}_1$ | $\vec{\mathbf{e}}_2$ | $I$ |
# | $\vec{\mathbf{e}}_1$ | $\vec{\mathbf{e}}_1$ | $1$ | $I$ | $\vec{\mathbf{e}}_2$ |
# | $\vec{\mathbf{e}}_2$ | $\vec{\mathbf{e}}_2$ | $-I$ | $1$ | $-\vec{\mathbf{e}}_1$ |
# | $I$ | $I$ | $-\vec{\mathbf{e}}_2$ | $\vec{\mathbf{e}}_1$ | $-1$ |
#
# ### The kinds of element
#
# The **grade** of a piece is how many of $\vec{\mathbf{e}}_1$, $\vec{\mathbf{e}}_2$ it
# multiplies together: $0$ for a number, $1$ for $\vec{\mathbf{e}}_1$ and
# $\vec{\mathbf{e}}_2$, $2$ for $I$. gacalc has a type for each kind of element, named
# by the grades it holds:
#
# | Kind | Grades | Pieces | What it is |
# | -- | -- | -- | -- |
# | `Scalar` | $0$ | $1$ | a number |
# | `Vector` | $1$ | $\vec{\mathbf{e}}_1$, $\vec{\mathbf{e}}_2$ | an arrow |
# | `Bivector` | $2$ | $I$ | a signed area |
# | `Versor` | $0$ and $2$ | $1$, $I$ | a number plus an area: a product of two vectors, which scales and turns |
# | `G` | all | $1$, $\vec{\mathbf{e}}_1$, $\vec{\mathbf{e}}_2$, $I$ | any element |
#
# One of each, built from $\vec{\mathbf{a}}$ and $\vec{\mathbf{b}}$. The kind is printed
# before the value, as it was for the four products above: a product of two vectors is a
# `Versor` even when one of its two parts is $0$.

# %%
A: Bivector = a ^ b
R: Versor = a * b
show(G.from_real(k), a, A, R, a + R)

# %% [markdown]
# ### Grades grow and shrink
#
# **A vector times a vector is a number plus an area.** The dot part lowers the grade,
# $1 + 1$ down to $0$; the wedge part raises it, up to $2$:

# %%
show(a * b)

# %% [markdown]
# **A vector times an area is a vector again,** in either order. The grade can only
# come down, $2 - 1 = 1$, because the plane has no grade $3$:

# %%
show(a * A, A * a)

# %% [markdown]
# **An area times an area is a number,** because $I * I = -1$:

# %%
show(A * A)

# %% [markdown]
# **A versor times a vector is a vector,** and **a versor times a versor is a versor.**
# That is why rotations, which are versors, send vectors to vectors and compose into
# rotations:

# %%
show(R * a, R * R)

# %% [markdown]
# **Adding keeps a kind only when both are that kind.** A vector plus a vector is a
# vector, and a vector plus a versor is a general element:

# %%
show(a + b, a + R)

# %% [markdown]
# ### The three laws
#
# **The product distributes over a sum** (from "The rules for $\vec{\mathbf{e}}_1$ and
# $\vec{\mathbf{e}}_2$", where projections add). It holds for every kind of element.
#
# **Check,** with a versor times a sum of vectors:

# %%
show_equal(R * (a + b), R * a + R * b)

# %% [markdown]
# **Grouping does not matter** (from "More than two factors": a finite list read off
# the table).
#
# **Check,** with a vector, a versor and an area:

# %%
show_equal((a * R) * A, a * (R * A))

# %% [markdown]
# **Two perpendicular vectors change sign when swapped,** which is the test for
# perpendicular read on the product (in "The geometric product").
#
# **Check:** call such a vector $\vec{\mathbf{p}}$. Then $\vec{\mathbf{a}} *
# \vec{\mathbf{p}} = -1 * (\vec{\mathbf{p}} * \vec{\mathbf{a}})$.

# %%
a_perpendicular: Vector = G.from_real(k) * rotate_90_degrees()(a)
show_equal(
    r"\vec{\mathbf{a}} * \vec{\mathbf{p}}",
    a * a_perpendicular,
    -1 * (a_perpendicular * a),
    r"-1 * (\vec{\mathbf{p}} * \vec{\mathbf{a}})",
)

# %% [markdown]
# **Two parallel vectors do not: they commute,** which is the test for parallel read
# on the product.
#
# **Check:**

# %%
show_equal(
    r"\vec{\mathbf{a}} * (k * \vec{\mathbf{a}})",
    a * (G.from_real(k) * a),
    (G.from_real(k) * a) * a,
    r"(k * \vec{\mathbf{a}}) * \vec{\mathbf{a}}",
)

# %% [markdown]
# **Any two vectors are in between:** swapping keeps the dot and flips the wedge,
# $\vec{\mathbf{b}} * \vec{\mathbf{a}} = \vec{\mathbf{a}} \cdot \vec{\mathbf{b}} - \vec{\mathbf{a}} \wedge \vec{\mathbf{b}}$.
#
# **Check:**

# %%
show_equal(
    r"\vec{\mathbf{b}} * \vec{\mathbf{a}}",
    b * a,
    a.dot(b) - (a ^ b),
    r"\vec{\mathbf{a}} \cdot \vec{\mathbf{b}} - \vec{\mathbf{a}} \wedge \vec{\mathbf{b}}",
)

# %% [markdown]
# ### Even and odd
#
# **The even part of an element is its number and its area; the odd part is its
# vector.** In gacalc they are `C.even_part()`, a `Versor`, and `C.odd_part()`, a
# `Vector`.

# %%
show(C.even_part(), C.odd_part())

# %% [markdown]
# **Even times even is even, odd times odd is even, and one of each is odd:**
#
# | | even | odd |
# | -- | -- | -- |
# | **even** | even | odd |
# | **odd** | odd | even |
#
# **Why:** the table of the four pieces. $1$ and $I$ are the even ones, and a product of
# two pieces has an even number of basis vectors exactly when both have, or neither has.
# So the versors multiply among themselves, and a versor carries a vector to a vector.

# %%
show(
    C.even_part() * D.even_part(),
    C.odd_part() * D.odd_part(),
    C.even_part() * D.odd_part(),
)

# %% [markdown]
# ### A vector dotted with an area
#
# **The dot of a vector with an area is a vector: the quarter turn of the vector, times
# the area's number.** The dot is the part of the product whose grade came down, here
# from $2$ to $1$, and in the plane that is all of the product.
#
# **Check:**

# %%
show_equal(
    r"\vec{\mathbf{x}} \cdot A",
    x.dot(A),
    G.from_real(A.coefficient(e_12)) * rotate_90_degrees()(x),
    r"(a_1 * b_2 - a_2 * b_1) * R_{\pi/2}(\vec{\mathbf{x}})",
)

# %% [markdown]
# **In the other order it changes sign,** as $I * \vec{\mathbf{x}}$ does.
#
# **Check:**

# %%
show_equal(
    r"A \cdot \vec{\mathbf{x}}",
    A.dot(x),
    -1 * x.dot(A),
    r"-1 * (\vec{\mathbf{x}} \cdot A)",
)
