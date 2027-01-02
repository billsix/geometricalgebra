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
# # Everything in 3D
#
# The companion of *Everything in 2D*, one dimension up. There, pictures came first
# and the product was built from them. Here the product comes first: its rules are the
# ones the plane gave, with one more basis vector. Everything else is then proved from
# the rules, and each picture shows what was proved.
#
# A claim is in bold. Under it are its picture, **Why** it holds or a proof with a
# reason on every line, and a **Check** where the computation says more than the
# proof. Symbols stand for the coordinates throughout. To see other pictures, change
# the plot values and rerun.
#
# 1. Vectors, length, and a test for perpendicular
# 2. The rules for $\vec{\mathbf{e}}_1$, $\vec{\mathbf{e}}_2$ and $\vec{\mathbf{e}}_3$
# 3. The product of two vectors, its dot and its wedge; the angle
# 4. More than two factors: the unit volume $I$, and any element
# 5. From Hestenes' definitions to coordinates
# 6. Project onto a line, and reject from it
# 7. Project onto a plane, and reject from it
# 8. Reflect across a line, and in a plane
# 9. The dual, and the cross product
# 10. Volume
# 11. Rotate
# 12. Three vectors as a frame
# 13. The algebra, in one place
#
# **A proof or a check is one line of code here,** such as
# `proofs.dot_keeps_the_part_along(x=x, a=a)`. It works out every line for the vectors
# it is given, stops with an error if two sides differ, and shows them. To read its
# code, put `??` after the name, without the parentheses. To try other vectors, pass
# them.
#
# **Taken as known:** the plane, from *Everything in 2D*; arithmetic; Pythagoras and
# its converse; and the sine and cosine.

# %% jupyter={"source_hidden": true}
import sympy

from gacalc.base import MultiVectorBase, Real
from gacalc.epixscene.figures import everything_in_3d as figures
from gacalc.epixscene.figures import frame_qr_3d as frame_figures
from gacalc.epixscene.figures import projection_rejection_3d as plane_figures
from gacalc.epixscene.figures import proof_projection_3d as line_figures
from gacalc.epixscene.figures import reference_angle_area_volume as volume_figures
from gacalc.epixscene.figures import reference_cross_product as cross_figures
from gacalc.epixscene.figures import reference_reciprocal_frame as reciprocal_figures
from gacalc.epixscene.figures import reflection_3d as mirror_figures
from gacalc.epixscene.figures import three_dimensions as pair_figures
from gacalc.epixscene.frame_scene import Point
from gacalc.everything import checks_3d as checks
from gacalc.everything import proofs_3d as proofs
from gacalc.frame import Frame
from gacalc.functions import InvertibleFunction
from gacalc.g3 import (
    Bivector,
    G,
    Trivector,
    Vector,
    Versor,
    e_1,
    e_2,
    e_3,
    e_12,
    e_13,
    e_23,
    e_123,
)
from gacalc.nbdisplay import (
    show,
    show_mult,
    values_for,
)
from gacalc.transforms import bivector_rotation, plane_rotation

# %% [markdown]
# ## Vectors
#
# So many steps along $\vec{\mathbf{e}}_1$, then so many along $\vec{\mathbf{e}}_2$,
# then so many up along $\vec{\mathbf{e}}_3$.
#
# **The plot values.** The pictures are drawn from these. Keep $\vec{\mathbf{a}}$ and
# $\vec{\mathbf{b}}$ off one line. A picture that needs its own values lists them
# beside it.

# %%
a: Vector = G.symbolic_vector(prefix="a")
b: Vector = G.symbolic_vector(prefix="b")
x: Vector = G.symbolic_vector(prefix="x")
k: sympy.Symbol = sympy.Symbol("k", real=True)
theta: sympy.Symbol = sympy.Symbol("theta", positive=True)
values: list[tuple[sympy.Symbol, Real]] = [
    *values_for(a, [2, 1, 0.5]),
    *values_for(b, [0.5, 1, 1.5]),
    *values_for(x, [1, 2, 2]),
    (theta, sympy.pi / 2),
]

# %%
a

# %%
figures.one_vector(a=a, values=values)

# %% [markdown]
# **Add and scale coordinate by coordinate,** as in the plane:

# %%
a + b

# %%
G.from_real(k) * a

# %%
figures.tip_to_tail(a=a, b=b, values=values)

# %% [markdown]
# **Length is Pythagoras, twice.** The shadow on the floor is the hypotenuse of one
# right triangle, and a leg of the next, whose other leg is the height $a_3$.

# %%
proofs.length_by_pythagoras_twice(a=a)

# %% [markdown]
# **A test for perpendicular: $\vec{\mathbf{a}}$ and $\vec{\mathbf{b}}$ are
# perpendicular exactly when $a_1 * b_1 + a_2 * b_2 + a_3 * b_3 = 0$.**
#
# **Why:** by Pythagoras and its converse, they are perpendicular exactly when
# $|\vec{\mathbf{a}} + \vec{\mathbf{b}}|^2 = |\vec{\mathbf{a}}|^2 +
# |\vec{\mathbf{b}}|^2$. Square each coordinate of the sum,
# $(a_1 + b_1)^2 = a_1^2 + 2 * a_1 * b_1 + b_1^2$, and the two sides differ by twice
# that number.
#
# **Check:**

# %%
checks.length_of_a_sum(a=a, b=b)

# %% [markdown]
# ## The rules for the basis vectors
#
# **A basis vector times itself is $1$, and two different ones change sign when
# swapped.**
#
# **Why** these rules: any two of the three basis vectors lie in a plane of their own,
# and there *Everything in 2D* found them.

# %%
show(e_1 * e_1, e_2 * e_2, e_3 * e_3)

# %%
show(e_2 * e_1, e_3 * e_1, e_3 * e_2)

# %% [markdown]
# **The plane had one unit of area. Space has three,** one for each pair of basis
# vectors:

# %%
show(e_1 * e_2, e_1 * e_3, e_2 * e_3)

# %%
figures.unit_areas()

# %% [markdown]
# Together with two laws, those rules are the whole product: **it distributes over a
# sum**, and **grouping does not matter**. A number moves past anything.
#
# ## The product of two vectors
#
# **Multiply every term by every term:** three times three is nine.

# %%
show_mult(a, b)

# %% [markdown]
# **As a proof, one step at a time:**

# %%
proofs.product_in_coordinates(a=a, b=b)

# %% [markdown]
# **The number is the dot, $\vec{\mathbf{a}} \cdot \vec{\mathbf{b}}$, and it is the
# test for perpendicular found above.**

# %%
a.dot(b)

# %% [markdown]
# **The rest is the wedge, $\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}$: the
# parallelogram of the two, as an area in space.** Each of its three numbers is the
# signed area of the parallelogram's shadow on one coordinate plane. Drop the third
# coordinate of both vectors and the plane's formula $a_1 * b_2 - a_2 * b_1$ is what
# is left.

# %%
a ^ b

# %%
p: Vector = G.symbolic_vector(prefix="p")
q: Vector = G.symbolic_vector(prefix="q")
pair_values: list[tuple[sympy.Symbol, Real]] = [
    *values_for(p, [2, 0.5, 0]),
    *values_for(q, [0.5, 1.5, 1]),
]
pair_figures.pair(p=p, q=q, values=pair_values)

# %% [markdown]
# **Swapping the two vectors keeps the dot and flips the wedge.**
#
# **Why:** swapping $a$ with $b$ in $a_1 * b_1$ changes nothing, and in
# $a_1 * b_2 - a_2 * b_1$ it changes the sign. So for two vectors:
#
# - **perpendicular** means the dot is $0$, the product is all wedge, and
#   $\vec{\mathbf{a}} * \vec{\mathbf{b}} = -\vec{\mathbf{b}} * \vec{\mathbf{a}}$;
# - **parallel** means the wedge is $0$, the product is all dot, and
#   $\vec{\mathbf{a}} * \vec{\mathbf{b}} = \vec{\mathbf{b}} * \vec{\mathbf{a}}$.

# %%
b * a

# %% [markdown]
# **Check** of the second: with $\vec{\mathbf{b}} = k * \vec{\mathbf{a}}$ every number
# of the wedge is $a_1 * k * a_2 - a_2 * k * a_1 = 0$.

# %%
checks.wedge_of_parallel_vectors(a=a, k=k)

# %% [markdown]
# **A vector times itself is its length squared.** It is parallel to itself, so only
# the dot is left:

# %%
proofs.vector_times_itself(a=a)

# %% [markdown]
# **Lagrange's identity: the dot squared plus the size of the wedge squared is
# $|\vec{\mathbf{a}}|^2 * |\vec{\mathbf{b}}|^2$.** The size of the wedge squared is
# the sum of the squares of its three numbers.
#
# **Check:**

# %%
checks.dot_and_wedge_make_the_lengths(a=a, b=b)

# %% [markdown]
# **With $\theta$ the angle between them, the dot is
# $|\vec{\mathbf{a}}| * |\vec{\mathbf{b}}| * \cos(\theta)$.**
#
# **Why:** drop the perpendicular from the tip of $\vec{\mathbf{b}}$ to the line of
# $\vec{\mathbf{a}}$. It lands at $c * \vec{\mathbf{a}}$ for some number $c$, and
# $\vec{\mathbf{b}} = c * \vec{\mathbf{a}} + \vec{\mathbf{r}}$ with $\vec{\mathbf{r}}$
# perpendicular to $\vec{\mathbf{a}}$. That is a right triangle, whose leg along
# $\vec{\mathbf{a}}$ is $|\vec{\mathbf{b}}| * \cos(\theta) = c * |\vec{\mathbf{a}}|$.
# Then $\vec{\mathbf{a}} \cdot \vec{\mathbf{b}} = c * (\vec{\mathbf{a}} \cdot
# \vec{\mathbf{a}}) + \vec{\mathbf{a}} \cdot \vec{\mathbf{r}} = c *
# |\vec{\mathbf{a}}|^2$, which is
# $|\vec{\mathbf{a}}| * |\vec{\mathbf{b}}| * \cos(\theta)$.
#
# **And the size of the wedge is
# $|\vec{\mathbf{a}}| * |\vec{\mathbf{b}}| * \sin(\theta)$, the area of the
# parallelogram:** base $|\vec{\mathbf{a}}|$ times height
# $|\vec{\mathbf{b}}| * \sin(\theta)$.
#
# **Why:** by Lagrange's identity its square is
# $|\vec{\mathbf{a}}|^2 * |\vec{\mathbf{b}}|^2 * (1 - \cos(\theta)^2)$.
#
# **The angle has no sign in space.** It is between $0$ and $\pi$, because a plane in
# space can be looked at from either side. Which way round is kept by the wedge
# itself: $\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}$ turns from $\vec{\mathbf{a}}$ to
# $\vec{\mathbf{b}}$, and $\vec{\mathbf{b}} \wedge \vec{\mathbf{a}}$ turns back.

# %%
a.cosine(b)

# %% [markdown]
# ## More than two factors
#
# **Three different basis vectors make the unit of volume,
# $I = \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2 * \vec{\mathbf{e}}_3$.**

# %%
e_1 * e_2 * e_3

# %% [markdown]
# **Any string of basis vectors reduces to one of eight pieces, with a sign:** the
# number $1$, three vectors, three areas and $I$. Swap neighbors, changing the sign
# each time, until equal ones stand side by side, and replace each equal pair by $1$.

# %%
proofs.moving_a_basis_vector()

# %% [markdown]
# **$I * I = -1$.**

# %%
proofs.unit_volume_squared()

# %% [markdown]
# **$I$ passes every vector with no change of sign, so it commutes with everything.**
# In the plane, $I$ changed sign passing a vector; here it does not.
#
# **Why:** $\vec{\mathbf{e}}_1 * I$ and $I * \vec{\mathbf{e}}_1$ differ by moving
# $\vec{\mathbf{e}}_1$ past the three factors of $I$. One of the three is
# $\vec{\mathbf{e}}_1$ itself, which costs nothing, and the other two cost a sign
# each: two changes, so none. The same holds for $\vec{\mathbf{e}}_2$ and
# $\vec{\mathbf{e}}_3$, so for every vector, and then for every product of vectors.
#
# **Check:**

# %%
checks.unit_volume_commutes(x=x)

# %% [markdown]
# **A general element** has all eight pieces. Three of them, every coefficient a
# symbol:

# %%
C: G = G.symbolic_multivector(prefix="c")
D: G = G.symbolic_multivector(prefix="d")
L: G = G.symbolic_multivector(prefix="l")
C

# %% [markdown]
# **The product distributes, and grouping does not matter, for general elements.**
#
# **Why** the grouping: a product of pieces is a string of basis vectors, and the
# string is the same however it is grouped.
#
# **Check:** these two run the whole of the product, all sixty-four pairs of pieces.

# %%
checks.product_distributes(C=C, D=D, L=L)

# %%
checks.grouping_does_not_matter(C=C, D=D, L=L)

# %% [markdown]
# **The grade $r$ part, $\langle C \rangle_r$,** keeps the pieces made of $r$ basis
# vectors. There are four: a number, a vector, an area and a volume.

# %%
show(C.r_vector_part(0), C.r_vector_part(1), C.r_vector_part(2), C.r_vector_part(3))

# %% [markdown]
# ## From Hestenes' definitions to coordinates
#
# *Clifford Algebra to Geometric Calculus* defines the dot, the wedge and the rest
# from the product, by grade. The formulas are the same in every dimension. Here they
# are filled in for space. What is new against the plane is a third grade, so a vector
# and an area now have a wedge, a volume.
#
# ### The wedge and the dot of two vectors
#
# **The wedge keeps the sum of the grades, and the dot their difference** (page 6,
# equations 1.21 and 1.22):
#
# $$A \wedge B = \sum_r \sum_s \langle \langle A \rangle_r * \langle B \rangle_s \rangle_{r + s} \qquad A \cdot B = \sum_{r \ge 1} \sum_{s \ge 1} \langle \langle A \rangle_r * \langle B \rangle_s \rangle_{|r - s|}$$


# %% [markdown]
# **For two vectors, fifteen of the wedge's sixteen terms are $0$,** since a vector
# has only a grade $1$ part:

# %%
proofs.wedge_in_coordinates(a=a, b=b)

# %%
proofs.dot_in_coordinates(a=a, b=b)

# %% [markdown]
# **Check,** for any two elements: the sums are gacalc's wedge and gacalc's dot.

# %%
checks.wedge_by_its_definition(C=C, D=D)

# %%
checks.dot_by_its_definition(C=C, D=D)

# %% [markdown]
# ### A vector and an area
#
# **A vector times an area is a vector plus a volume,**
# $\vec{\mathbf{x}} * B = \vec{\mathbf{x}} \cdot B + \vec{\mathbf{x}} \wedge B$: the
# grade comes down to $2 - 1$, or goes up to $2 + 1$. In the plane there was no grade
# $3$, and only the dot was left.

# %%
B: Bivector = p ^ q
show(x.dot(B), x ^ B)

# %% [markdown]
# **The dot with an area lies in the plane of the area:** $\vec{\mathbf{x}} \cdot
# (\vec{\mathbf{p}} \wedge \vec{\mathbf{q}}) = (\vec{\mathbf{x}} \cdot
# \vec{\mathbf{p}}) * \vec{\mathbf{q}} - (\vec{\mathbf{x}} \cdot \vec{\mathbf{q}}) *
# \vec{\mathbf{p}}$.
#
# To prove it, carry $\vec{\mathbf{x}}$ through $\vec{\mathbf{p}} * \vec{\mathbf{q}}$
# from the left to the right. Passing a vector costs a dot: $\vec{\mathbf{x}} *
# \vec{\mathbf{p}} + \vec{\mathbf{p}} * \vec{\mathbf{x}} = 2 * (\vec{\mathbf{x}} \cdot
# \vec{\mathbf{p}})$, since adding the two orders cancels the wedges. So
# $\vec{\mathbf{x}} * \vec{\mathbf{p}} = 2 * (\vec{\mathbf{x}} \cdot \vec{\mathbf{p}})
# - \vec{\mathbf{p}} * \vec{\mathbf{x}}$.

# %%
proofs.carrying_a_vector_past_two(x=x, p=p, q=q)

# %% [markdown]
# So $\vec{\mathbf{x}} * (\vec{\mathbf{p}} * \vec{\mathbf{q}}) - (\vec{\mathbf{p}} *
# \vec{\mathbf{q}}) * \vec{\mathbf{x}}$ is twice the claimed vector. The number in
# $\vec{\mathbf{p}} * \vec{\mathbf{q}}$ is the same on both sides and cancels, which
# leaves the area: $\vec{\mathbf{x}} * B - B * \vec{\mathbf{x}}$. And that is twice
# the dot, because **the dot is the part that changes sign when the order changes, and
# the wedge the part that does not.** (Reversing $\vec{\mathbf{x}} * B$ gives
# $-B * \vec{\mathbf{x}}$, and the reverse keeps a vector and changes the sign of a
# volume.)
#
# **Check:**

# %%
checks.dot_with_an_area(x=x, B=B, p=p, q=q)

# %% [markdown]
# **The wedge of three vectors is a volume,** with the determinant of the three as its
# number. Grouping does not matter for the wedge either.

# %%
checks.wedge_groups_either_way(a=a, b=b, x=x)

# %% [markdown]
# ### The reverse, the size and the inverse
#
# **The reverse of a grade $r$ part is itself times $1$ or $-1$:** writing $r$
# perpendicular factors in the other order takes $r * (r - 1) / 2$ swaps. For grades
# $0$, $1$, $2$ and $3$ that is $0$, $0$, $1$ and $3$ swaps.
#
# $$\tilde{C} = \langle C \rangle_0 + \langle C \rangle_1 - \langle C \rangle_2 - \langle C \rangle_3$$
#
# **Check:**

# %%
checks.reverse_flips_two_grades(C=C)

# %% [markdown]
# **The size squared, $|C|^2 = \langle \tilde{C} * C \rangle_0$, is the sum of the
# squares of the eight coefficients.**
#
# **Why:** only a piece times itself is a number. The pieces of grade $0$ and $1$ have
# the square $1$, and those of grade $2$ and $3$ the square $-1$, which the reverse's
# sign turns into $1$.

# %%
# twin: GacalcProofs.Gn.Dim3.magnitudeSquared_coords
C.magnitude_squared()

# %% [markdown]
# **The inverse is the reverse over the size squared.** For a vector:

# %%
proofs.vector_times_its_inverse(a=a)

# %% [markdown]
# **For an area, $B^{-1} = -B / |B|^2$, because $B * B = -|B|^2$.** That is true of
# $I$ in the plane. It is true of every area in space because every area here is some
# $\vec{\mathbf{u}} * \vec{\mathbf{v}}$ with $\vec{\mathbf{u}}$ and $\vec{\mathbf{v}}$
# perpendicular, and $\vec{\mathbf{u}} * \vec{\mathbf{v}} * \vec{\mathbf{u}} *
# \vec{\mathbf{v}} = -(\vec{\mathbf{u}} * \vec{\mathbf{u}}) * (\vec{\mathbf{v}} *
# \vec{\mathbf{v}})$.
#
# **Check:**

# %%
checks.area_squared(B=B)

# %% [markdown]
# ## Project onto a line, and reject from it
#
# **Nothing in the plane's proof used the plane.** It used the three laws, parallel
# and perpendicular. So it is the same proof, word for word, for vectors in space.
#
# Let $\vec{\mathbf{p}}$ be the part of $\vec{\mathbf{x}}$ along $\vec{\mathbf{a}}$
# and $\vec{\mathbf{r}}$ the part across, so that
# $\vec{\mathbf{x}} = \vec{\mathbf{p}} + \vec{\mathbf{r}}$. The dot keeps the first:

# %%
x_along: Vector = x.project(onto=a)(x)
x_across: Vector = x.reject(away_from=a)(x)
proofs.dot_keeps_the_part_along(x=x, a=a)

# %% [markdown]
# and the wedge keeps the second:

# %%
proofs.wedge_keeps_the_part_across(x=x, a=a)

# %%
line_figures.back(x=x, a=a, projection=x_along, values=values)

# %% [markdown]
# **In coordinates:**

# %%
proofs.projection_in_coordinates(x=x, a=a)

# %% [markdown]
# ## Project onto a plane, and reject from it
#
# **Onto a coordinate plane, the projection keeps two coordinates.** Onto the floor,
# the plane of $\vec{\mathbf{e}}_1$ and $\vec{\mathbf{e}}_2$:

# %%
show(x.project(onto=e_12)(x), x.reject(away_from=e_12)(x))

# %% [markdown]
# **Onto any plane, Hestenes' formulas are the same two, with an area $B$ where the
# vector was:** the projection is $(\vec{\mathbf{x}} \cdot B) * B^{-1}$ and the
# rejection is $(\vec{\mathbf{x}} \wedge B) * B^{-1}$.
#
# **First, write $B$ as a product of two perpendicular vectors.** The plane is given
# by $\vec{\mathbf{p}}$ and $\vec{\mathbf{q}}$, with
# $B = \vec{\mathbf{p}} \wedge \vec{\mathbf{q}}$. Keep
# $\vec{\mathbf{u}} = \vec{\mathbf{p}}$, and take for $\vec{\mathbf{v}}$ the rejection
# of $\vec{\mathbf{q}}$ from $\vec{\mathbf{p}}$. The part taken away is parallel to
# $\vec{\mathbf{p}}$, so the wedge does not notice, and for perpendicular vectors the
# wedge is the product:

# %%
u: Vector = p
v: Vector = q.reject(away_from=p)(q)
proofs.plane_from_perpendicular_vectors(p=p, q=q, u=u, v=v)

# %% [markdown]
# **Two perpendicular factors side by side can be swapped for a minus sign,** as in
# the plane:
# $\vec{\mathbf{u}} * \vec{\mathbf{v}} = -\vec{\mathbf{v}} * \vec{\mathbf{u}}$,
# because the dot is $0$ and the wedge flips.
#
# **Now split $\vec{\mathbf{x}}$ into three perpendicular parts:** one along
# $\vec{\mathbf{u}}$, one along $\vec{\mathbf{v}}$, and the height $\vec{\mathbf{h}}$,
# perpendicular to both. Multiply each by $B = \vec{\mathbf{u}} * \vec{\mathbf{v}}$.
#
# The part along $\vec{\mathbf{u}}$ meets its partner at once, and the grade comes
# **down**:

# %%
proofs.first_factor_times_the_plane(u=u, v=v)

# %% [markdown]
# The part along $\vec{\mathbf{v}}$ does the same after one swap:

# %%
proofs.second_factor_times_the_plane(v=v, u=u)

# %% [markdown]
# The height has no partner. Three perpendicular vectors stay three, and the grade
# goes **up**, to a volume. In the formula for the dot of a vector with an area, both
# dots are $0$:

# %%
in_plane: Vector = x.project(onto=B)(x)
height: Vector = x.reject(away_from=B)(x)
proofs.height_dotted_with_the_plane(h=height, u=u, v=v)

# %% [markdown]
# **So the grade sorts the parts.** Write $\vec{\mathbf{f}}$ for the part of
# $\vec{\mathbf{x}}$ in the plane, the first two together. $\vec{\mathbf{f}} * B$ is
# all dot, and $\vec{\mathbf{h}} * B$ is all wedge:
#
# | | times $B$ | grade | then times $B^{-1}$ |
# | -- | -- | -- | -- |
# | $\vec{\mathbf{f}}$, in the plane | two equal factors meet and cancel | $2 - 1 = 1$ | $\vec{\mathbf{f}}$ again |
# | $\vec{\mathbf{h}}$, the height | nothing to cancel | $2 + 1 = 3$ | $\vec{\mathbf{h}}$ again |
#
# **The dot keeps the part in the plane:**

# %%
proofs.dot_keeps_the_part_in_the_plane(x=x, B=B, f=in_plane, h=height)

# %% [markdown]
# **The wedge keeps the height:**

# %%
proofs.wedge_keeps_the_height(x=x, B=B, f=in_plane, h=height)

# %%
plane_values: list[tuple[sympy.Symbol, Real]] = [
    *values_for(x, [1.25, 1, 1.5]),
    *values_for(p, [1, 0.5, 0]),
    *values_for(q, [0, 1, 0.5]),
]
plane_figures.onto_plane(x=x, p=p, q=q, projection_plane=in_plane, values=plane_values)

# %% [markdown]
# **Check:** the formula's height is perpendicular to $\vec{\mathbf{p}}$ and to
# $\vec{\mathbf{q}}$, the two vectors the plane was given by. Times $|B|^2$, to have
# no fractions:

# %%
height_scaled: Vector = (G.from_real(B.magnitude_squared()) * height).simplified()
checks.height_is_perpendicular_to_p(height_scaled=height_scaled, p=p)

# %%
checks.height_is_perpendicular_to_q(height_scaled=height_scaled, q=q)

# %% [markdown]
# ## Reflect across a line, and in a plane
#
# **Across the line of $\vec{\mathbf{a}}$:
# $\vec{\mathbf{a}} * \vec{\mathbf{x}} * \vec{\mathbf{a}}^{-1}$,** by the plane's
# proof again. $\vec{\mathbf{p}}$ passes $\vec{\mathbf{a}}$ unchanged, and
# $\vec{\mathbf{r}}$ passes it with a minus sign:

# %%
proofs.reflection_across_a_line(a=a, x=x)

# %% [markdown]
# In space there are two directions across $\vec{\mathbf{a}}$, and both are flipped.
# That is a half turn about the line.

# %%
line_values: list[tuple[sympy.Symbol, Real]] = [
    *values_for(x, [1, 0, 2]),
    *values_for(a, [2, 2, 0]),
]
mirror_figures.across_line(
    x=x,
    a=a,
    projection_a=x_along,
    across_a=x_along - x_across,
    values=line_values,
)

# %% [markdown]
# **In a plane, as in a mirror, keep $\vec{\mathbf{f}}$ and flip $\vec{\mathbf{h}}$:
# the mirror image is $-B * \vec{\mathbf{x}} * B^{-1}$.** Count the swaps with
# $B = \vec{\mathbf{u}} * \vec{\mathbf{v}}$. The part along $\vec{\mathbf{u}}$ passes
# $\vec{\mathbf{u}}$ freely and $\vec{\mathbf{v}}$ with a sign: one sign. The part
# along $\vec{\mathbf{v}}$ is the same. The height is perpendicular to both: two
# signs, so none.

# %%
proofs.reflection_in_a_plane(B=B, x=x, f=in_plane, h=height)

# %%
floor_values: list[tuple[sympy.Symbol, Real]] = [
    *values_for(x, [1, 0, 2]),
    *values_for(p, [2, 0, 0]),
    *values_for(q, [0, 2, 0]),
]
mirror_figures.in_plane(
    x=x,
    p=p,
    q=q,
    projection_plane=in_plane,
    mirror=in_plane - height,
    values=floor_values,
)

# %% [markdown]
# **Check:** it is gacalc's reflection in the plane.

# %%
checks.gacalc_reflection_in_a_plane(f=in_plane, h=height, x=x, B=B)

# %% [markdown]
# ## The dual, and the cross product
#
# **The dual of an element is the element times $I^{-1}$,** as in the plane, with the
# unit volume for $I$. Since $I * I = -1$, $I^{-1} = -I$.
#
# **The dual of a plane is a vector, and the dual of a vector is a plane:** the grades
# $2$ and $1$ trade places, $3 - 2 = 1$.

# %%
I_inverse: Trivector = e_123.inverse()
show(e_12 * I_inverse, e_13 * I_inverse, e_23 * I_inverse)

# %% [markdown]
# **The dual of a plane is perpendicular to the plane.** Write the plane as
# $B = \vec{\mathbf{u}} * \vec{\mathbf{v}}$ with $\vec{\mathbf{u}}$ and
# $\vec{\mathbf{v}}$ perpendicular. Then $\vec{\mathbf{u}}$ meets itself:

# %%
normal: Vector = B * I_inverse
proofs.dual_is_perpendicular_to_u(u=u, B=B, v=v)

# %% [markdown]
# and $\vec{\mathbf{v}}$ meets itself after one swap:

# %%
proofs.dual_is_perpendicular_to_v(v=v, B=B, u=u)

# %% [markdown]
# Every vector in the plane is so many $\vec{\mathbf{u}}$ plus so many
# $\vec{\mathbf{v}}$, so the dual is perpendicular to all of them, $\vec{\mathbf{p}}$
# and $\vec{\mathbf{q}}$ included. **So the cosine of the angle between the dual and
# any vector of the plane is $0$.**
#
# **The cross product is the dual of the wedge, $\vec{\mathbf{a}} \times
# \vec{\mathbf{b}} = (\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}) * I^{-1}$.** In
# coordinates:

# %%
proofs.cross_product_in_coordinates(a=a, b=b)

# %% [markdown]
# **What is known of it, without another computation:**
#
# - it is **perpendicular to $\vec{\mathbf{a}}$ and to $\vec{\mathbf{b}}$**, being the
#   dual of their plane;
# - **swapping the two flips it**, as it flips the wedge;
# - **its length is the area**
#   $|\vec{\mathbf{a}}| * |\vec{\mathbf{b}}| * \sin(\theta)$: multiplying by $I^{-1}$
#   only renames the three areas as vectors, up to sign, so the sum of the squares of
#   the coefficients is the same;
# - **it is right-handed**:
#   $\vec{\mathbf{e}}_1 \times \vec{\mathbf{e}}_2 = \vec{\mathbf{e}}_3$.

# %%
cross_values: list[tuple[sympy.Symbol, Real]] = [
    *values_for(p, [1.5, 0, 0]),
    *values_for(q, [0.5, 1.5, 0]),
]
cross_figures.space(p=p, q=q, cross=p.cross(q), values=cross_values)

# %% [markdown]
# **Check:** the length.

# %%
checks.length_of_the_cross_product(a=a, b=b)

# %% [markdown]
# **The dual of a vector is the plane perpendicular to it,**
# $\vec{\mathbf{a}} * I^{-1}$:

# %%
# twin: GacalcProofs.Gn.Dim3.dual_coords
a * I_inverse

# %% [markdown]
# **Why** perpendicular: take the dual once more.
# $(\vec{\mathbf{a}} * I^{-1}) * I^{-1} = -\vec{\mathbf{a}}$, since
# $I^{-1} * I^{-1} = -1$. So the plane's own dual is $-\vec{\mathbf{a}}$, and the dual
# of a plane is perpendicular to it.
#
# **Rejecting from a plane is projecting onto its normal.** With
# $\vec{\mathbf{n}} = B * I^{-1}$, $B = \vec{\mathbf{n}} * I$:

# %%
proofs.height_from_the_normal(x=x, B=B, normal=normal)

# %% [markdown]
# **Why** the first step:
# $\vec{\mathbf{x}} * B = (\vec{\mathbf{x}} * \vec{\mathbf{n}}) * I$. Times $I$, the
# number in $\vec{\mathbf{x}} * \vec{\mathbf{n}}$ becomes the volume, grade $3$, and
# the area becomes the vector, grade $1$. So the wedge with the plane is the dot with
# the normal, times $I$. It is why the two notations, normals and planes, say the same
# things in space.
#
# **The mirror, from the normal:
# $-\vec{\mathbf{n}} * \vec{\mathbf{x}} * \vec{\mathbf{n}}^{-1}$.**
#
# **Why:** $B * \vec{\mathbf{x}} * B^{-1} = \vec{\mathbf{n}} * I * \vec{\mathbf{x}} *
# I^{-1} * \vec{\mathbf{n}}^{-1}$, and $I$ passes $\vec{\mathbf{x}}$ freely and
# cancels.
#
# **Check:**

# %%
checks.reflection_by_the_normal(B=B, x=x, normal=normal)

# %% [markdown]
# ## Volume
#
# **The wedge of three vectors is the box they span: a number, the signed volume,
# times $I$.**

# %%
a ^ b ^ x

# %%
w: Vector = G.symbolic_vector(prefix="w")
box_values: list[tuple[sympy.Symbol, Real]] = [
    *values_for(p, [1.5, 0, 0]),
    *values_for(q, [0.5, 1.5, 0]),
    *values_for(w, [0.5, 0.5, 1.5]),
]
volume_figures.space(
    p=p,
    q=q,
    w=w,
    values=box_values,
    lower_left=Point(x=-2, y=-1.8),
    upper_right=Point(x=3.6, y=2.8),
)

# %% [markdown]
# **Its size is the area of the base times the height.**
#
# **Why:** split $\vec{\mathbf{x}} = \vec{\mathbf{f}} + \vec{\mathbf{h}}$ over the
# plane $B$ of the other two. $B \wedge \vec{\mathbf{f}} = 0$, so
# $B \wedge \vec{\mathbf{x}} = B \wedge \vec{\mathbf{h}}$, which is
# $B * \vec{\mathbf{h}}$: three perpendicular vectors multiplied, and the size of that
# is the product of the sizes.
#
# **Check,** squared:

# %%
checks.volume_is_base_times_height(B=B, x=x, h=height)

# %% [markdown]
# **The signed volume is also
# $(\vec{\mathbf{a}} \times \vec{\mathbf{b}}) \cdot \vec{\mathbf{x}}$, the triple
# product.**

# %%
proofs.volume_from_the_cross_product(a=a, b=b, x=x)

# %% [markdown]
# **Three vectors lie in one plane exactly when their volume is $0$.**
#
# **Why:** the volume is base times height. It is $0$ when the third has no height
# over the plane of the first two, or when the first two have no area between them,
# and then the three share a plane anyway.

# %%
checks.volume_of_vectors_in_one_plane(a=a, b=b, k=k)

# %% [markdown]
# ## Rotate
#
# ### Two half turns make a rotation
#
# **Reflect across the line of $\vec{\mathbf{a}}$, then across the line of a second
# vector $\vec{\mathbf{m}}$. The result is a rotation, in the plane of the two, by
# twice the angle from $\vec{\mathbf{a}}$ to $\vec{\mathbf{m}}$.**
#
# **Why:** the height over their plane is perpendicular to both, so each half turn
# flips it, and two flips put it back. In the plane itself, this is two reflections
# across lines, and *Everything in 2D* found those to be the rotation by twice the
# angle.
#
# **As a product it is $R * \vec{\mathbf{x}} * R^{-1}$, with
# $R = \vec{\mathbf{m}} * \vec{\mathbf{a}}$:** the two sandwiches nest,
# $\vec{\mathbf{m}} * (\vec{\mathbf{a}} * \vec{\mathbf{x}} * \vec{\mathbf{a}}^{-1}) *
# \vec{\mathbf{m}}^{-1}$, and grouping does not matter.
#
# **To rotate $\vec{\mathbf{a}}$ to the direction of $\vec{\mathbf{b}}$, take
# $\vec{\mathbf{m}}$ halfway between them.** $\vec{\mathbf{m}} = |\vec{\mathbf{b}}| *
# \vec{\mathbf{a}} + |\vec{\mathbf{a}}| * \vec{\mathbf{b}}$ makes equal angles with
# the two, and twice the angle to it is the whole angle:

# %%
length_a: Real = a.magnitude()
length_b: Real = b.magnitude()
R: Versor = b * a + G.from_real(length_a * length_b)
proofs.two_half_turns_as_one_product(a=a, b=b, R=R)

# %% [markdown]
# A number in $R$ cancels against $R^{-1}$, so **$R = \vec{\mathbf{b}} *
# \vec{\mathbf{a}} + |\vec{\mathbf{a}}| * |\vec{\mathbf{b}}|$ does the same
# rotation.** It is the formula of the plane, letter for letter. It needs
# $\vec{\mathbf{a}}$ and $\vec{\mathbf{b}}$ not to point opposite ways: then $R = 0$,
# and no one plane is picked out to turn in.
#
# **Check:** $\vec{\mathbf{a}}$ lands on $\vec{\mathbf{b}}$'s direction, with its own
# length.

# %%
checks.rotation_carries_a_to_b(R=R, a=a, b=b)

# %% [markdown]
# ### What any rotation does
#
# **Every such $R$ is a number plus an area.** Take any one, every coefficient a
# symbol, and split $\vec{\mathbf{x}}$ over the plane of its area into
# $\vec{\mathbf{f}}$ and $\vec{\mathbf{h}}$, the height:

# %%
turn: Versor = G.symbolic_multivector(prefix="r").even_part()
turn_plane: Bivector = turn.r_vector_part(2)
flat: Vector = x.project(onto=turn_plane)(x)
upright: Vector = x.reject(away_from=turn_plane)(x)
turn

# %% [markdown]
# **The height stays where it is.** It passes the number freely, and the area with two
# changes of sign:

# %%
proofs.rotation_keeps_the_height(R=turn, h=upright)

# %% [markdown]
# **The part in the plane turns, inside the plane.** It passes the area with one
# change of sign, and that turns $R$ into its reverse:

# %%
proofs.rotation_moves_the_part_in_the_plane(R=turn, f=flat)

# %% [markdown]
# **So by an angle $\theta$, in the plane of a unit area $i$,
# $R = \cos(\theta / 2) - \sin(\theta / 2) * i$, and**
#
# $$R * \vec{\mathbf{x}} * \tilde{R} = \vec{\mathbf{h}} + \cos(\theta) * \vec{\mathbf{f}} + \sin(\theta) * \vec{\mathbf{f}} * i.$$
#
# The height is kept, and the part in the plane is blended with its own quarter turn,
# $\vec{\mathbf{f}} * i$, exactly as in the plane. Here $R$ has length $1$, so its
# inverse is its reverse.
#
# **Why:** the last line above is $\vec{\mathbf{f}}$ times $\tilde{R} * \tilde{R}$.
# With $i * i = -1$,

# %%
proofs.half_angle_squared()

# %% [markdown]
# The computation takes the floor for the plane and $\phi = \theta / 2$. Nothing in it
# used more than $i * i = -1$, which holds for every unit area.
#
# **Which way it turns is the direction of $i$:** with
# $i = \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2$, $\vec{\mathbf{e}}_1$ turns toward
# $\vec{\mathbf{e}}_1 * i = \vec{\mathbf{e}}_2$.
#
# **In gacalc** it is `bivector_rotation(i)(theta)`, or `plane_rotation(e_1,
# e_2)(theta)` with the plane given by two vectors. Here are $\vec{\mathbf{x}}$ and
# its parts, turned a quarter over the floor:

# %%
floor_turn: InvertibleFunction[MultiVectorBase] = bivector_rotation(e_12)(theta)
floor_part: Vector = x.project(onto=e_12)(x)
figures.turned_about_normal(
    x=x,
    in_plane=floor_part,
    turned_in_plane=floor_turn(floor_part),
    turned=floor_turn(x),
    values=values,
)

# %% [markdown]
# **An axis is the dual of a plane.** Turning *about* a vector $\vec{\mathbf{n}}$ of
# length $1$ is turning *in* the plane $i = \vec{\mathbf{n}} * I$. The plane is the
# idea that works in every dimension: in the plane there is no axis to turn about,
# only the plane to turn in.
#
# ### What a rotation keeps
#
# **It distributes over a product:** turn two vectors and multiply, or multiply and
# turn.


# %%
proofs.rotation_keeps_the_product(R=turn, a=a, b=b)

# %% [markdown]
# **So it keeps every dot, and turns every wedge.** Split the product into its number
# and its area. The number passes $R$ and is unchanged: $\vec{\mathbf{a}}$ and
# $\vec{\mathbf{b}}$ have the same dot after the turn as before. The area is carried
# to the area of the turned vectors.
#
# From the dot alone:
#
# - **it keeps lengths**, since
#   $|\vec{\mathbf{a}}|^2 = \vec{\mathbf{a}} \cdot \vec{\mathbf{a}}$;
# - **it keeps angles**, since the cosine is the dot over the two lengths;
# - **it keeps areas**, since $|\vec{\mathbf{a}}| * |\vec{\mathbf{b}}| * \sin(\theta)$
#   is made of those.
#
# In the plane the area did not change at all. In space it keeps its size and turns to
# face another way, unless it lies in the plane of the rotation.
#
# **Check:** the dot.

# %%
checks.rotation_keeps_the_dot(R=turn, a=a, b=b)

# %% [markdown]
# ### One rotation after another
#
# **Rotate by $R$, then by $S$: it is one rotation, by $S * R$.**

# %%
after: Versor = G.symbolic_multivector(prefix="s").even_part()
proofs.one_rotation_after_another(S=after, R=turn, x=x)

# %% [markdown]
# **And $S * R$ is again a number plus an area,** so two turns in different planes are
# one turn in a single plane, which can be read off the area. That is hard to see in a
# picture. In the product it is the observation that an even number of vectors times
# an even number of vectors is an even number of vectors.

# %%
type(after * turn).__name__

# %% [markdown]
# **In space the order matters.** In the plane any two rotations could be swapped.
# Here are two quarter turns, the floor and then the wall of $\vec{\mathbf{e}}_2$ and
# $\vec{\mathbf{e}}_3$, in the two orders:

# %%
on_floor: InvertibleFunction[Vector] = plane_rotation(e_1, e_2)(sympy.pi / 2)
on_wall: InvertibleFunction[Vector] = plane_rotation(e_2, e_3)(sympy.pi / 2)
show(
    (on_wall @ on_floor)(1 * e_1).simplified(),
    (on_floor @ on_wall)(1 * e_1).simplified(),
)

# %% [markdown]
# **Why:** the floor turn sends $\vec{\mathbf{e}}_1$ to $\vec{\mathbf{e}}_2$, and the
# wall turn sends that on to $\vec{\mathbf{e}}_3$. The other way round, the wall turn
# leaves $\vec{\mathbf{e}}_1$ alone, since it is perpendicular to the wall, and the
# floor turn sends it to $\vec{\mathbf{e}}_2$.
#
# ## Three vectors as a frame
#
# **Three vectors make a frame when their volume is not $0$.** Then every vector is so
# many of each, in one way only.

# %%
volume: Trivector = p ^ q ^ w
volume

# %% [markdown]
# **Perpendicular vectors from a frame $\vec{\mathbf{v}}_1$, $\vec{\mathbf{v}}_2$,
# $\vec{\mathbf{v}}_3$, one rejection at a time:** keep the first, reject the second
# from the first, and reject the third from the plane of the first two.
#
# $$\vec{\mathbf{w}}_1 = \vec{\mathbf{v}}_1 \qquad \vec{\mathbf{w}}_2 = \operatorname{rej}_{\vec{\mathbf{v}}_1}(\vec{\mathbf{v}}_2) \qquad \vec{\mathbf{w}}_3 = \operatorname{rej}_{\vec{\mathbf{v}}_1 \wedge \vec{\mathbf{v}}_2}(\vec{\mathbf{v}}_3)$$
#
# **Why** perpendicular: a rejection is perpendicular to what it was rejected from,
# and $\vec{\mathbf{w}}_1$ and $\vec{\mathbf{w}}_2$ both lie in the plane of the last
# rejection.
#
# This example has whole numbers, because its symbols fill a page:

# %%
v_1: Vector = 2 * e_1 + 0 * e_2 + 0 * e_3
v_2: Vector = 1 * e_1 + 2 * e_2 + 0 * e_3
v_3: Vector = 1 * e_1 + 1 * e_2 + 2 * e_3
w_2: Vector = v_2.reject(away_from=v_1)(v_2)
w_3: Vector = v_3.reject(away_from=v_1 ^ v_2)(v_3)
show(v_1, w_2, w_3)

# %%
frame_figures.orthogonal(v_1=v_1, v_2=v_2, v_3=v_3, w_2=w_2, w_3=w_3)

# %% [markdown]
# **The volume is the product of the three perpendicular lengths:** base, times height
# in the base plane, times height over it. Each was shown above for any vectors: the
# first for a parallelogram, the second for a box.
#
# **Going back,** each frame vector is its perpendicular one plus multiples of the
# earlier ones, so the table of multiples is triangular, with ones on the diagonal.
# Dividing each row by its length is what linear algebra calls $QR$.

# %%
sympy.Matrix(Frame((v_1, v_2, v_3)).coefficients())

# %% [markdown]
# **To read off how many of each, use the reciprocal vectors.** For the first, take
# the plane of the *other two*, and divide by the volume:
#
# $$\vec{\mathbf{p}}^1 = (\vec{\mathbf{q}} \wedge \vec{\mathbf{w}}) * (\vec{\mathbf{p}} \wedge \vec{\mathbf{q}} \wedge \vec{\mathbf{w}})^{-1}$$

# %%
reciprocal_p: Vector = (q ^ w) * volume.inverse()

# %% [markdown]
# **It is perpendicular to the other two, and its dot with $\vec{\mathbf{p}}$ is
# $1$.**
#
# **Why:** write the volume as a number $V$ times $I$. Then $\vec{\mathbf{p}}^1$ is
# $\frac{1}{V}$ times $(\vec{\mathbf{q}} \wedge \vec{\mathbf{w}}) * I^{-1}$, the dual
# of the plane of $\vec{\mathbf{q}}$ and $\vec{\mathbf{w}}$, so it is perpendicular to
# both. And the dot of $\vec{\mathbf{p}}$ with the dual of a plane is the wedge of
# $\vec{\mathbf{p}}$ with the plane, times $I^{-1}$. Here that is $V$, and
# $\frac{1}{V} * V = 1$.
#
# **Check,** with the dual of the plane, before dividing by $V$:

# %%
checks.reciprocal_reads_its_own_vector(p=p, q=q, w=w, volume=volume)

# %%
checks.reciprocal_ignores_the_others(q=q, w=w)

# %%
reciprocal_figures.space(
    p=p,
    q=q,
    w=w,
    p_reciprocal=reciprocal_p,
    values=box_values,
    lower_left=Point(x=-2, y=-1.8),
    upper_right=Point(x=3.6, y=2.8),
)

# %% [markdown]
# **So each coordinate is one dot:** if $\vec{\mathbf{x}} = c_1 * \vec{\mathbf{p}} +
# c_2 * \vec{\mathbf{q}} + c_3 * \vec{\mathbf{w}}$, dot both sides with
# $\vec{\mathbf{p}}^1$. The last two terms are $0$ and the first is $c_1$.
#
# **Check:** put the three coordinates back together.

# %%
checks.coordinates_from_the_reciprocal_frame(x=x, q=q, w=w, p=p)

# %% [markdown]
# **In gacalc** it is a `Frame`, and the map from coordinates to the vector is a
# function with an inverse:

# %%
frame_map: InvertibleFunction[MultiVectorBase] = Frame(
    (v_1, v_2, v_3)
).to_invertible_function()
show(frame_map(x), frame_map.inverse(x))

# %% [markdown]
# ## The algebra, in one place
#
# **The rules.** $\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_1 = \vec{\mathbf{e}}_2 *
# \vec{\mathbf{e}}_2 = \vec{\mathbf{e}}_3 * \vec{\mathbf{e}}_3 = 1$. Two different
# basis vectors change sign when swapped. The product distributes, grouping does not
# matter, and a number moves past anything.
#
# **The eight pieces:**
#
# | Kind | Grades | Pieces | What it is |
# | -- | -- | -- | -- |
# | `Scalar` | $0$ | $1$ | a number |
# | `Vector` | $1$ | $\vec{\mathbf{e}}_1$, $\vec{\mathbf{e}}_2$, $\vec{\mathbf{e}}_3$ | an arrow |
# | `Bivector` | $2$ | $\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2$, $\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_3$, $\vec{\mathbf{e}}_2 * \vec{\mathbf{e}}_3$ | an area, facing some way |
# | `Trivector` | $3$ | $I$ | a signed volume |
# | `Versor` | $0$ and $2$ | four of them | a product of two vectors, which scales and turns |
# | `Odd` | $1$ and $3$ | the other four | a product of three vectors |
# | `G` | all | all eight | any element |
#
# **The operations.** $B$ is a plane, $\vec{\mathbf{a}}$ a vector, and every formula
# was proved above:
#
# | | formula |
# | -- | -- |
# | dot | $\vec{\mathbf{a}} \cdot \vec{\mathbf{b}} = \langle \vec{\mathbf{a}} * \vec{\mathbf{b}} \rangle_0 = \lvert \vec{\mathbf{a}} \rvert * \lvert \vec{\mathbf{b}} \rvert * \cos(\theta)$ |
# | wedge | $\vec{\mathbf{a}} \wedge \vec{\mathbf{b}} = \langle \vec{\mathbf{a}} * \vec{\mathbf{b}} \rangle_2$, of size $\lvert \vec{\mathbf{a}} \rvert * \lvert \vec{\mathbf{b}} \rvert * \sin(\theta)$ |
# | project onto a line, a plane | $(\vec{\mathbf{x}} \cdot \vec{\mathbf{a}}) * \vec{\mathbf{a}}^{-1}$, $(\vec{\mathbf{x}} \cdot B) * B^{-1}$ |
# | reject from a line, a plane | $(\vec{\mathbf{x}} \wedge \vec{\mathbf{a}}) * \vec{\mathbf{a}}^{-1}$, $(\vec{\mathbf{x}} \wedge B) * B^{-1}$ |
# | reflect across a line, in a plane | $\vec{\mathbf{a}} * \vec{\mathbf{x}} * \vec{\mathbf{a}}^{-1}$, $-B * \vec{\mathbf{x}} * B^{-1}$ |
# | dual | $C * I^{-1}$ |
# | cross product | $\vec{\mathbf{a}} \times \vec{\mathbf{b}} = (\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}) * I^{-1}$ |
# | rotate $\vec{\mathbf{a}}$ to $\vec{\mathbf{b}}$ | $R * \vec{\mathbf{x}} * R^{-1}$, $R = \vec{\mathbf{b}} * \vec{\mathbf{a}} + \lvert \vec{\mathbf{a}} \rvert * \lvert \vec{\mathbf{b}} \rvert$ |
#
# **What changed from the plane:**
#
# | | in the plane | in space |
# | -- | -- | -- |
# | units of area | one, $I$ | three |
# | $I$ and a vector | change sign when swapped | swap freely |
# | the dual of a vector | a vector | a plane |
# | a vector wedge an area | $0$ | a volume |
# | two rotations | swap freely | the order matters |
# | a rotation and an area | the area is unchanged | the area turns |
#
# **What did not change is every proof about a line.** Projecting, rejecting and
# reflecting across $\vec{\mathbf{a}}$ used only *parallel* and *perpendicular*, so
# they hold in any number of dimensions.
