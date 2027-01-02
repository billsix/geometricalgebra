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
# # The Geometric Product — rotation is a multiplication
#
# In the complex numbers, multiplying by $i$ turns a point a quarter turn, and
# multiplying by $\cos(\theta) + \sin(\theta) * i$ turns it by $\theta$. The chapter
# claims the same for vectors in the plane: rotating $\vec{\mathbf{x}}$ by $\theta$ is
# multiplying it, on the right, by the full-angle rotor $R = \cos(\theta) + \sin(\theta)
# * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2$. (This is 2D only: nothing lies outside the
# plane.) This notebook checks that claim, with the coordinates left as symbols, against
# the coordinate formula and the rotation of *Proof: Rotate*. Numbers appear only to
# draw the figure. Each check is a chain of equalities from one side to the other.

# %%
import sympy

from gacalc.base import Real
from gacalc.epixscene.figures import geometric_product as figures
from gacalc.g2 import G, Vector, Versor
from gacalc.nbdisplay import (
    at_values,
    show_equal,
    show_mult,
)

# %% [markdown]
# A general vector $\vec{\mathbf{x}}$ and an angle $\theta$:

# %%
theta: sympy.Symbol = sympy.Symbol("theta", real=True)
x_1: sympy.Symbol
x_2: sympy.Symbol
x_1, x_2 = sympy.symbols("x_1 x_2", real=True)
x: Vector = G.from_real(x_1) * Vector.e_1 + G.from_real(x_2) * Vector.e_2
x

# %% [markdown]
# The values used to draw the figure. Change them and rerun.

# %%
values: list[tuple[sympy.Symbol, Real]] = [(x_1, 2), (x_2, 1), (theta, sympy.pi / 3)]

# %% [markdown]
# ## The quarter turn
#
# Multiplying by the unit bivector $\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2$, the role
# $i$ plays for complex numbers, turns $\vec{\mathbf{x}}$ a quarter turn. Before running
# the cell, predict its coordinates.

# %%
quarter_turn: Vector = x * (Vector.e_1 * Vector.e_2)
quarter_turn

# %% [markdown]
# ## The rotation by $\theta$
#
# The full-angle rotor:

# %%
R: Versor = G.from_real(sympy.cos(theta)) + G.from_real(sympy.sin(theta)) * (
    Vector.e_1 * Vector.e_2
)
R

# %% [markdown]
# It is also the exponential of the angle times the unit of area,
# $e^{\theta * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2}$, as
# $\cos(\theta) + \sin(\theta) * i$ is $e^{\theta * i}$ in precalculus. gacalc's `exp`
# computes it. For a positive angle $\phi$, so that the area's size is $\phi$ itself:

# %%
# twin: GacalcProofs.G2.expBivector_eq_fullAngleRotor
phi: sympy.Symbol = sympy.Symbol("phi", positive=True)
show_equal(
    r"e^{\phi * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2}",
    (G.from_real(phi) * (Vector.e_1 * Vector.e_2)).exp(),
    G.from_real(sympy.cos(phi))
    + G.from_real(sympy.sin(phi)) * (Vector.e_1 * Vector.e_2),
    r"\cos(\phi) + \sin(\phi) * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2",
)

# %% [markdown]
# The product term by term: each coordinate of $\vec{\mathbf{x}}$ times $\cos(\theta)$
# stays put, and times $\sin(\theta) * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2$ turns a
# quarter turn. First at the plot values:

# %%
show_mult(at_values(x, values), at_values(R, values))

# %% [markdown]
# Then with every coordinate a symbol:

# %%
show_mult(x, R)

# %% [markdown]
# The sum, $\vec{\mathbf{x}} * R$:

# %%
full_angle_result: Vector = (x * R).simplified()
full_angle_result

# %% [markdown]
# At the plot values, the quarter turn:

# %%
at_values(quarter_turn, values)

# %% [markdown]
# and $\vec{\mathbf{x}} * R$:

# %%
at_values(full_angle_result, values)

# %% [markdown]
# Drawn at the plot values:

# %%
figures.rotor(
    x=x,
    quarter_turn=quarter_turn,
    full_angle_result=full_angle_result,
    values=values,
)

# %% [markdown]
# ## Checks
#
# ### The coordinate formula
#
# The coordinate formula from *Proof: Rotate*,
# $(x_1 * \cos(\theta) - x_2 * \sin(\theta), x_1 * \sin(\theta) + x_2 * \cos(\theta))$:

# %%
coordinate_formula: Vector = (
    G.from_real(x_1 * sympy.cos(theta) - x_2 * sympy.sin(theta))
) * Vector.e_1 + (
    G.from_real(x_1 * sympy.sin(theta) + x_2 * sympy.cos(theta))
) * Vector.e_2
coordinate_formula

# %% [markdown]
# The multiplication gave:

# %%
full_angle_result

# %% [markdown]
# They are equal:

# %%
show_equal(
    r"\vec{\mathbf{x}} * R",
    full_angle_result,
    coordinate_formula,
    r"\text{the coordinate formula}",
)

# %% [markdown]
# ### The rotation of *Proof: Rotate*
#
# `Vector.rotate(θ)`, the blend
# $\cos(\theta) * \vec{\mathbf{x}} + \sin(\theta) * R_{\pi/2}(\vec{\mathbf{x}})$:

# %%
x.rotate(theta).simplified()

# %% [markdown]
# It equals $\vec{\mathbf{x}} * R$:

# %%
show_equal(
    r"\vec{\mathbf{x}} * R",
    full_angle_result,
    x.rotate(theta),
    r"R_\theta(\vec{\mathbf{x}})",
)

# %% [markdown]
# ### Rotation is distributive
#
# To rotate is to multiply by $R$, and the geometric product distributes over $+$, so
# rotating a sum is rotating each piece and adding:
# $(\vec{\mathbf{x}} + \vec{\mathbf{b}}) * R = \vec{\mathbf{x}} * R + \vec{\mathbf{b}} * R$.
# A second vector $\vec{\mathbf{b}}$:

# %%
b: Vector = G.symbolic_vector(prefix="b")
b

# %% [markdown]
# $(\vec{\mathbf{x}} + \vec{\mathbf{b}}) * R$:

# %%
((x + b) * R).simplified()

# %% [markdown]
# $\vec{\mathbf{x}} * R + \vec{\mathbf{b}} * R$:

# %%
(x * R + b * R).simplified()

# %% [markdown]
# Multiplying a sum by $R$ is the same as multiplying each part by it.

# %% [markdown]
# So a rotation is fixed by what it does to the two basis vectors:
# $\vec{\mathbf{x}} * R$ is
# $x_1 * (\vec{\mathbf{e}}_1 * R) + x_2 * (\vec{\mathbf{e}}_2 * R)$:

# %%
basis_decomposition: Vector = (
    G.from_real(x_1) * (Vector.e_1 * R) + G.from_real(x_2) * (Vector.e_2 * R)
).simplified()
basis_decomposition

# %% [markdown]
# It equals $\vec{\mathbf{x}} * R$:

# %%
show_equal(
    r"\vec{\mathbf{x}} * R",
    x * R,
    basis_decomposition,
    r"x_1 * (\vec{\mathbf{e}}_1 * R) + x_2 * (\vec{\mathbf{e}}_2 * R)",
)
