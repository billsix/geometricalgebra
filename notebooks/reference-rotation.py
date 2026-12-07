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
# # Reference: Rotation
#
# A rotation turns every vector through the same angle in the same plane. There are two
# ways to say which rotation: by its plane and angle, or by one vector and where it
# should end up. In every dimension, for a unit bivector $i$ of the plane and an angle
# $\theta$:
#
# $$
# \vec{\mathbf{r}}(\vec{\mathbf{x}}; \theta) = R * \vec{\mathbf{x}} * \tilde{R}, \qquad
# R = \cos(\theta / 2) - \sin(\theta / 2) * i
# $$
#
# and from the direction of $\vec{\mathbf{a}}$ to the direction of $\vec{\mathbf{b}}$:
#
# $$
# \vec{\mathbf{r}}(\vec{\mathbf{x}}; \vec{\mathbf{a}}, \vec{\mathbf{b}}) = R *
# \vec{\mathbf{x}} * R^{-1}, \qquad R = \vec{\mathbf{b}} * \vec{\mathbf{a}} +
# |\vec{\mathbf{a}}| * |\vec{\mathbf{b}}|
# $$
#
# In gacalc these are `plane_rotation(a, b)(θ)` and
# `versor_rotation(from_vector=a, to_vector=b)`, both in `gacalc.transforms`. In the
# plane there are also `v.rotate(θ)` and `v.rotate_90_degrees()`.
#
# This page is for looking things up. For the plane and for space it gives each way of
# rotating, the gacalc call, the coordinates that call computes, and a figure. The pages
# that teach rotation are listed at the end.

# %%

import sympy

from gacalc import g2, g3
from gacalc.base import MultiVectorBase, Real
from gacalc.epixscene.bootstrap_live import BLACK, scene_around
from gacalc.epixscene.frame_scene import (
    BLUE,
    LabelPos,
    PendingFigure,
    Point,
    angle_mark,
    arrow,
    dashed_arrow,
    hidden_axes,
    plane_grid,
    point,
    right_angle,
    scene_3d,
)
from gacalc.nbdisplay import at_values, values_for
from gacalc.standardposition import in_plane, rotation_from_to
from gacalc.transforms import plane_rotation, versor_rotation

# %% [markdown]
# ## The plane
#
# ### The quarter turn
#
# $$
# \vec{\mathbf{r}}(\vec{\mathbf{x}}; \pi/2)
#   = \vec{\mathbf{x}} * (\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2)
# $$
#
# The vector to turn, $\vec{\mathbf{x}}$:

# %%
x: g2.Vector = g2.G.symbolic_vector(prefix="x")
x

# %% [markdown]
# Turned a quarter turn counterclockwise, in coordinates:

# %%
x.rotate_90_degrees()

# %% [markdown]
# That is $\vec{\mathbf{x}}$ times the unit of area, which gacalc names `e_12`. (proof:
# to be written)

# %%
x * g2.e_12

# %% [markdown]
# ### By an angle
#
# $$
# \vec{\mathbf{r}}(\vec{\mathbf{x}}; \theta)
#   = \cos(\theta) * \vec{\mathbf{x}}
#   + \sin(\theta) * \vec{\mathbf{r}}(\vec{\mathbf{x}}; \pi/2)
#   = \vec{\mathbf{x}} * (\cos(\theta)
#   + \sin(\theta) * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2)
# $$
#
# In coordinates:

# %%
theta: sympy.Symbol = sympy.Symbol("theta", real=True)
rotated: g2.Vector = x.rotate(theta)
rotated

# %% [markdown]
# That is
# $\vec{\mathbf{x}} * (\cos(\theta) + \sin(\theta) * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2)$.
# Proof: `vec_mul_fullAngleRotor` in `proofs/GacalcProofs/Rotation2D.lean`.

# %%
turn: g2.Versor = (
    g2.G.from_real(sympy.cos(theta)) + g2.G.from_real(sympy.sin(theta)) * g2.e_12
)
(x * turn).simplified()

# %% [markdown]
# ### From the direction of one vector to the direction of another
#
# The rotation that carries the direction of $\vec{\mathbf{a}}$ to the direction of
# $\vec{\mathbf{b}}$ needs no angle: the cosine and the sine of its angle are in
# $\vec{\mathbf{a}} \cdot \vec{\mathbf{b}}$ and $\vec{\mathbf{a}} \wedge
# \vec{\mathbf{b}}$.
#
# $$
# \vec{\mathbf{r}}(\vec{\mathbf{x}}; \vec{\mathbf{a}}, \vec{\mathbf{b}})
#   = \frac{(a_1 * b_1 + a_2 * b_2) * \vec{\mathbf{x}}
#   + (a_1 * b_2 - a_2 * b_1) * \vec{\mathbf{r}}(\vec{\mathbf{x}}; \pi/2)}
#   {|\vec{\mathbf{a}}| * |\vec{\mathbf{b}}|}
# $$
#
# In coordinates:

# %%
a: g2.Vector = g2.G.symbolic_vector(prefix="a")
b: g2.Vector = g2.G.symbolic_vector(prefix="b")
carried: g2.Vector = rotation_from_to(from_vector=a, to_vector=b)(x).simplified()
carried

# %% [markdown]
# The same rotation as a versor, $R = \vec{\mathbf{b}} * \vec{\mathbf{a}} +
# |\vec{\mathbf{a}}| * |\vec{\mathbf{b}}|$:

# %%
R: MultiVectorBase = g2.Vector.versor_from_vectors(from_vector=a, to_vector=b)
R

# %% [markdown]
# The difference between $R * \vec{\mathbf{x}} * R^{-1}$ and the coordinates above:

# %%
(R * x * R.inverse() - carried).simplified()

# %% [markdown]
# The values used to draw the figure. Change them and rerun.

# %%
values_plane: list[tuple[sympy.Symbol, Real]] = [
    *values_for(x, [2, 0.5]),
    (theta, sympy.pi / 3),
]

# %% [markdown]
# Drawn at those values: $\vec{\mathbf{x}}$ and, in blue, $\vec{\mathbf{x}}$ turned by
# $\theta$. The two have the same length.

# %% tags=["remove-input"]
P_X: Point = point(coordinates=list(at_values(x, values_plane)))
P_ROTATED: Point = point(coordinates=list(at_values(rotated, values_plane)))
fig_plane: PendingFigure
with scene_around(points=[P_X, P_ROTATED], unit_circle=True) as fig_plane:
    angle_mark(first=P_X, second=P_ROTATED, text=r"$\theta$", turn=True)
    arrow(head=P_X, color=BLACK, text=r"$\vec{\mathbf{x}}$")
    arrow(
        head=P_ROTATED,
        color=BLUE,
        text=r"$\vec{\mathbf{r}}(\vec{\mathbf{x}}; \theta)$",
    )
fig_plane

# %% [markdown]
# ## Space
#
# ### In a coordinate plane, by an angle
#
# A rotation in the plane of $\vec{\mathbf{e}}_1$ and $\vec{\mathbf{e}}_2$ turns the
# first two coordinates as the plane's rotation does and leaves the third alone. The
# vector to turn, $\vec{\mathbf{x}}$:

# %%
x_space: g3.Vector = g3.G.symbolic_vector(prefix="x")
x_space


# %% [markdown]
# Turned by $\theta$ in that plane, in coordinates:


# %%
def turn_by_theta(u: g2.Vector) -> g2.Vector:
    """``u`` turned by ``theta`` in the plane."""
    return u.rotate(theta)


turned: MultiVectorBase = in_plane(turn_by_theta, g3.e_1, g3.e_2, x_space)
turned

# %% [markdown]
# The same rotation with a rotor, $R = \cos(\theta / 2) - \sin(\theta / 2) *
# \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2$:

# %%
rotor: g3.Versor = (
    g3.G.from_real(sympy.cos(theta / 2))
    - g3.G.from_real(sympy.sin(theta / 2)) * g3.e_12
)
rotor

# %% [markdown]
# The difference between $R * \vec{\mathbf{x}} * \tilde{R}$ and the coordinates above:

# %%
(rotor * x_space * rotor.reverse() - turned).simplified()

# %% [markdown]
# `plane_rotation(g3.e_1, g3.e_2)(theta)` is that rotation as a function, for any two
# vectors that span the plane. The difference between what it gives and the coordinates
# above:

# %%
(plane_rotation(g3.e_1, g3.e_2)(theta)(x_space) - turned).simplified()

# %% [markdown]
# ### From the direction of one vector to the direction of another
#
# In space the rotation from $\vec{\mathbf{p}}$ to $\vec{\mathbf{q}}$ turns in their
# plane. Its versor, $R = \vec{\mathbf{q}} * \vec{\mathbf{p}} + |\vec{\mathbf{p}}| *
# |\vec{\mathbf{q}}|$:

# %%
p: g3.Vector = g3.G.symbolic_vector(prefix="p")
q: g3.Vector = g3.G.symbolic_vector(prefix="q")
g3.Vector.versor_from_vectors(from_vector=p, to_vector=q)

# %% [markdown]
# `versor_rotation(from_vector=p, to_vector=q)` is the rotation as a function. With
# every coordinate a symbol, what it does to a vector fills many lines, so that is not
# printed here. It carries $\vec{\mathbf{p}}$ to the direction of $\vec{\mathbf{q}}$:
# the wedge of the result with $\vec{\mathbf{q}}$ is zero.

# %%
(versor_rotation(from_vector=p, to_vector=q)(p) ^ q).simplified()

# %% [markdown]
# The values used to draw the figure. Change them and rerun.

# %%
values_space: list[tuple[sympy.Symbol, Real]] = [
    *values_for(x_space, [1.5, 0, 1.5]),
    (theta, sympy.pi / 2),
]
LOWER_LEFT: Point = Point(x=-3.2, y=-2.2)
UPPER_RIGHT: Point = Point(x=4.6, y=3.4)

# %% [markdown]
# Drawn at those values: the plane of $\vec{\mathbf{e}}_1$ and $\vec{\mathbf{e}}_2$,
# $\vec{\mathbf{x}}$, and in blue $\vec{\mathbf{x}}$ turned by $\theta$ in that plane.
# The dashed lines drop each one to the plane: the foot turns, the height stays.

# %% tags=["remove-input"]
P_X_SPACE: Point = point(coordinates=list(at_values(x_space, values_space)))
P_TURNED: Point = point(coordinates=list(at_values(turned, values_space)))
P_X_SPACE_FOOT: Point = Point(x=P_X_SPACE.x1(), y=P_X_SPACE.x2(), z=0)
P_TURNED_FOOT: Point = Point(x=P_TURNED.x1(), y=P_TURNED.x2(), z=0)
fig_space: PendingFigure
with scene_3d(lower_left=LOWER_LEFT, upper_right=UPPER_RIGHT) as fig_space:
    plane_grid(a=Point(x=1, y=0, z=0), b=Point(x=0, y=1, z=0))
    hidden_axes()
    dashed_arrow(tail=P_X_SPACE, head=P_X_SPACE_FOOT)
    dashed_arrow(tail=P_TURNED, head=P_TURNED_FOOT, color=BLUE)
    right_angle(
        corner=P_X_SPACE_FOOT,
        toward_a=-1 * P_X_SPACE_FOOT,
        toward_b=P_X_SPACE - P_X_SPACE_FOOT,
    )
    right_angle(
        corner=P_TURNED_FOOT,
        toward_a=-1 * P_TURNED_FOOT,
        toward_b=P_TURNED - P_TURNED_FOOT,
    )
    arrow(head=P_X_SPACE, text=r"$\vec{\mathbf{x}}$")
    arrow(
        head=P_TURNED,
        color=BLUE,
        text=r"$\vec{\mathbf{x}}$ turned",
        offset=Point(x=-6, y=4),
        align=LabelPos.l,
    )
fig_space

# %% [markdown]
# ## Taught in
#
# - The plane: {doc}`../rotate`, equation {eq}`eq-rotate-formula`;
#   {doc}`../bootstrap-rotation`, equation {eq}`eq-bootstrap-rotation`;
#   {doc}`../bootstrap-rotation-from-projection`, equation
#   {eq}`eq-bootstrap-rotation-from-to`; {doc}`../bootstrap-rotation-from-product`,
#   equation {eq}`eq-bootstrap-rotation-sandwich`; and
#   {doc}`../rotation-from-vectors`.
# - Space: {doc}`../rotation-from-vectors` and {doc}`../blade-square-sign`.
