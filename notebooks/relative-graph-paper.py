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
# # Relative graph paper — calculations
#
# Companion to *Relative Graph Paper*. Two arrows, $\vec{\mathbf{e}}_1$ and
# $\vec{\mathbf{e}}_2$, make a sheet of graph paper: a point's coordinates say how many
# steps of each arrow to take from the origin. A function of the plane carries the whole
# sheet somewhere else, and the carried sheet is graph paper too, with its own origin
# and its own arrows. Coordinates only mean something relative to a sheet.
#
# When two functions are composed, there are two ways to watch them act, and they
# describe the same result:
#
# - read **right to left** (the inner function first), every step is measured on the
#   **standard** graph paper;
# - read **left to right** (the outer function first), every step is measured on the
#   **relative** graph paper the earlier steps left behind.
#
# This is the way the book *Model View Projection*
# (github.com/billsix/modelviewprojection) reads its sequences of transformations, and
# the composition here is the one it uses to place a paddle: turn it about its own
# center, then move it into place. The translate is symbolic; numbers appear only to
# draw the figures.

# %%
import sympy
from IPython.display import display

from gacalc.base import Real
from gacalc.epixscene.figures import relative_graph_paper as figures
from gacalc.functions import InvertibleFunction, identity
from gacalc.g2 import G, Vector, e_1, e_2
from gacalc.naturalbasis import rotation_from_to
from gacalc.nbdisplay import (
    show_equal,
    values_for,
)
from gacalc.transforms import compose_intermediate_fns, translate

# %% [markdown]
# ## Coordinates are relative to a sheet
#
# A point with coordinates $x_1$ and $x_2$ on the standard sheet is
# $\vec{\mathbf{x}} = x_1 * \vec{\mathbf{e}}_1 + x_2 * \vec{\mathbf{e}}_2$:

# %%
x: Vector = G.symbolic_vector(prefix="x")
x

# %% [markdown]
# Now slide the whole sheet by a vector $\vec{\mathbf{b}}$, with the translate
# $T_{\vec{\mathbf{b}}}$:

# %%
b: Vector = G.symbolic_vector(prefix="b")
T: InvertibleFunction[Vector] = translate(b=b)
T(x)

# %% [markdown]
# The spot that had coordinates $(x_1, x_2)$ is carried to
# $(x_1 + b_1) * \vec{\mathbf{e}}_1 + (x_2 + b_2) * \vec{\mathbf{e}}_2$. Measured on the
# standard sheet its coordinates changed; measured on the slid sheet they are still
# $(x_1, x_2)$: still $x_1$ steps of the sheet's first arrow and $x_2$ of its second,
# from the sheet's own origin, which is now at $\vec{\mathbf{b}}$:

# %%
T(0 * e_1)

# %% [markdown]
# A ruler works the same way: a length of "3" means nothing until you say what the
# ruler is laid against.

# %% [markdown]
# ## The composition
#
# The rotation is the one from $\vec{\mathbf{e}}_1$'s direction to the direction of
# $\vec{\mathbf{e}}_1 + \vec{\mathbf{e}}_2$, a turn of $45°$, built in *Proof: Rotate
# from the Direction of a to the Direction of b*:

# %%
R: InvertibleFunction[Vector] = rotation_from_to(1 * e_1, 1 * e_1 + 1 * e_2)
R

# %% [markdown]
# It turns $\vec{\mathbf{e}}_1$ onto that diagonal:

# %%
R(1 * e_1)

# %% [markdown]
# Turn, then slide:
# $f = T_{\vec{\mathbf{b}}} \circ R_{45°}$.
# It carries the spot $(x_1, x_2)$ of the standard sheet to

# %%
f: InvertibleFunction[Vector] = T @ R
f(x).simplified()

# %% [markdown]
# The values used to draw the figures. Change them and rerun.

# %%
values: list[tuple[sympy.Symbol, Real]] = [
    *values_for(b, [4, 1]),
]


# %% [markdown]
# Before anything happens, the sheet is the standard one, with a purple triangle drawn
# on it so its motion is easy to follow:

# %%
figures.sheet(function=identity(), values=values)

# %% [markdown]
# ## Reading right to left: every step on the standard sheet
#
# Read $T_{\vec{\mathbf{b}}} \circ R_{45°}$ with the inner
# function first. The sheet turns $45°$ about the standard origin; then the turned sheet
# slides by $\vec{\mathbf{b}}$, measured with the standard arrows. After each step, the
# next one is measured against the standard sheet, as if nothing had moved.

# %%
standard_steps: list[InvertibleFunction[Vector]] = list(
    compose_intermediate_fns([T, R])
)
step: InvertibleFunction[Vector]
for step in standard_steps:
    display(figures.sheet(function=step, values=values))

# %% [markdown]
# ## Reading left to right: every step on the relative sheet
#
# Now read the same composition from the left. The sheet slides by
# $\vec{\mathbf{b}}$; then it turns $45°$, but about its **own** origin, now at
# $\vec{\mathbf{b}}$. Read this way, the triangle turns in place, about the corner of
# its own sheet. That is the reading that makes "turn the paddle about its center, then
# move it" easy to see.

# %%
relative_steps: list[InvertibleFunction[Vector]] = list(
    compose_intermediate_fns([T, R], relative_basis=True)
)
for step in relative_steps:
    display(figures.sheet(function=step, values=values))

# %% [markdown]
# Same last picture. Before reading on, ask yourself why: the middle pictures disagree,
# so why do the ends agree?
#
# They agree because both sequences end with the same function, $f$; only
# the stories in between differ. Measured on the standard sheet, the turn happened
# first. Measured on the slid sheet, the slide happened first and the turn was about
# the slid origin, which is the same thing said from a different sheet.
#
# The check, at every spot: the last function of each sequence, applied to
# $\vec{\mathbf{x}}$, against $f(\vec{\mathbf{x}})$. Reading right to left:

# %%
show_equal(
    r"\text{the standard steps at } \vec{\mathbf{x}}",
    standard_steps[-1](x),
    f(x),
    r"f(\vec{\mathbf{x}})",
)

# %% [markdown]
# reading left to right:

# %%
show_equal(
    r"\text{the relative steps at } \vec{\mathbf{x}}",
    relative_steps[-1](x),
    f(x),
    r"f(\vec{\mathbf{x}})",
)

# %% [markdown]
# The middle steps differ. Right to left, the middle picture is the turn alone, which
# carries the origin nowhere:

# %%
standard_steps[1](0 * e_1)

# %% [markdown]
# Left to right, the middle picture is the slide alone, which carries the origin to
# $\vec{\mathbf{b}}$:

# %%
relative_steps[1](0 * e_1)

# %% [markdown]
# ## The order of the functions does matter
#
# Reading direction is a choice of story; the order of the functions is not. Slide first
# and turn after, $R_{45°} \circ T_{\vec{\mathbf{b}}}$, and the
# slide itself gets turned: the sheet's origin lands at
# $R_{45°}(\vec{\mathbf{b}})$ instead of $\vec{\mathbf{b}}$. Where each
# composition carries the origin, first turn then slide:

# %%
f(0 * e_1).simplified()

# %% [markdown]
# then slide then turn:

# %%
f_swapped: InvertibleFunction[Vector] = R @ T
f_swapped(0 * e_1).simplified()

# %% [markdown]
# Drawn at the plot values: the sheet lands somewhere else.

# %%
figures.sheet(function=f_swapped, values=values)

# %% [markdown]
# Read left to right, slide-then-turn says: turn the sheet about the standard origin
# first, then slide along the *turned* sheet's arrows. Read right to left it says: slide
# along the standard arrows, then turn everything, slide included, about the standard
# origin. Same picture either way, and a different picture from turn-then-slide.

# %% [markdown]
# ## The coordinates, relative to each sheet
#
# Finally, the coordinates. The spot of the carried sheet with coordinates $(x_1, x_2)$
# on that sheet has standard coordinates

# %%
(f(x).simplified().coefficient(e_1), f(x).simplified().coefficient(e_2))

# %% [markdown]
# and the inverse function reads them back: given a spot in standard coordinates, it
# says where that spot is on the carried sheet. Applied to the carried spot, it returns
# $(x_1, x_2)$.
