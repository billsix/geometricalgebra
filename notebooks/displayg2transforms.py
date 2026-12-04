# ---
# jupyter:
#   jupytext:
#     text_representation:
#       extension: .py
#       format_name: percent
#       format_version: '1.3'
#       jupytext_version: 1.19.4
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
# $\mathcal{G}_2$: moving the plane
# =================================
#
# `displaytransforms.py` introduced transforms with the general class `Gn`: translate,
# scale, rotate, and compositions of them. This notebook applies the same transforms
# to the plane's own class, `g2.G`, and draws what they do to graph paper. The point to
# watch: a transform fed a `g2.G` hands back a `g2.G`. The transform takes its basis
# vectors from whatever value it is given, so nothing gets converted to the slower
# general class along the way.

# %%
import math
import warnings
from collections.abc import Callable

import sympy
from IPython.display import display

from gacalc.base import Real
from gacalc.epixscene.line_scene import multivector_lines
from gacalc.epixscene.paper_scene import (
    ISOSCELES,
    PendingFigure,
    Point,
    carried_circle,
    carried_paper,
    labelled_triangle,
    mapping_of,
    paper_scene,
)
from gacalc.epixscene.scene2d import epix
from gacalc.g2 import G
from gacalc.transforms import (
    InvertibleFunction,
    compose,
    compose_intermediate_fns,
    identity,
    inverse,
    plane_rotation,
    scale_non_uniform,
    translate,
)

# turn warnings into exceptions
warnings.filterwarnings("error", category=RuntimeWarning)

# Bare names for the full-G basis constants, so the code reads like the math.
e_1: G = G.e_1
e_2: G = G.e_2

# %% [markdown]
# The transforms, written as math
# -------------------------------
#
# Each transform shows itself as a formula. A translation by
# $5 * \vec{\mathbf{e}}_1$:

# %%
translate(b=5 * e_1)

# %% [markdown]
# A scale by $5$ along $\vec{\mathbf{e}}_1$ and $6$ along $\vec{\mathbf{e}}_2$:

# %%
scale_non_uniform(5, 6)

# %% [markdown]
# The inverse of a translation is the translation back:

# %%
inverse(translate(b=5 * e_1))

# %% [markdown]
# A rotation needs a plane and an angle. `plane_rotation(e_1, e_2)` fixes the plane of
# $\vec{\mathbf{e}}_1$ and $\vec{\mathbf{e}}_2$ once and hands back a function of the
# angle; a positive angle turns $\vec{\mathbf{e}}_1$ toward $\vec{\mathbf{e}}_2$.
# Inside, it is the versor sandwich from `displayg2.py`, built from the two vectors,
# with no cosines or sines written by hand.

# %%
rotate: Callable[[Real], InvertibleFunction[G]] = plane_rotation(e_1, e_2)
rotate(sympy.pi / 2)

# %% [markdown]
# Composing two transforms: translate by $5 * \vec{\mathbf{e}}_1 + 6 *
# \vec{\mathbf{e}}_2$, then turn a quarter turn. The formula reads right to left,
# like $f(g(x))$:

# %%
compose([rotate(sympy.pi / 2), translate(b=5 * e_1 + 6 * e_2)])

# %% [markdown]
# Undoing a composition undoes the steps in the reverse order:

# %%
inverse(compose([rotate(sympy.pi / 2), translate(b=5 * e_1 + 6 * e_2)]))

# %% [markdown]
# Does a transform keep the plane's class?
# ----------------------------------------
#
# Take $\vec{\mathbf{w}} = 3 * \vec{\mathbf{e}}_1 + 4 * \vec{\mathbf{e}}_2$:

# %%
w: G = 3 * e_1 + 4 * e_2
w

# %% [markdown]
# A quarter turn sends $(3, 4)$ to $(-4, 3)$. Predict it, then run:

# %%
rotate(sympy.pi / 2)(w)

# %% [markdown]
# The answer is still a `g2.G`, not the general `Gn`:

# %%
type(rotate(sympy.pi / 2)(w)).__name__

# %% [markdown]
# A scale by $2$ along $\vec{\mathbf{e}}_1$ and $3$ along $\vec{\mathbf{e}}_2$:

# %%
scale_non_uniform(2, 3)(w)

# %% [markdown]
# Translate first, then turn:

# %%
compose([rotate(sympy.pi / 2), translate(b=5 * e_1)])(w)

# %% [markdown]
# A transform followed by its inverse is back where it started, so the round trip
# minus $\vec{\mathbf{w}}$ is $0$:

# %%
inverse(rotate(sympy.pi / 2))(rotate(sympy.pi / 2)(w)) - w

# %% [markdown]
# Each part on its own number line
# --------------------------------
#
# `multivector_lines` draws each building block's coefficient on its own number line: a
# plain number, two arrows and a piece of plane, all at once.

# %%
multivector_lines(value=2 * G.from_real(1) + 3 * e_1 - 1.5 * e_2 + 0.7 * (e_1 * e_2))

# %% [markdown]
# A vector has only its two arrow parts,

# %%
u: G = 3 * e_1 - 1.5 * e_2
multivector_lines(value=u)

# %% [markdown]
# and so does a second one,

# %%
v: G = 1.5 * e_1 + 5 * e_2
multivector_lines(value=v)

# %% [markdown]
# but their product has a plain-number part and a piece-of-plane part instead:

# %%
multivector_lines(value=u * v)

# %% [markdown]
# What does a rotation do to graph paper?
# ---------------------------------------
#
# The graph-paper helpers (`gacalc.epixscene.paper_scene`) draw a whole sheet carried
# by a transform, computed with `g2.G` values: the carried grid is brown, its unit along
# $\vec{\mathbf{e}}_1$ green and its unit along $\vec{\mathbf{e}}_2$ blue, with the
# carried unit circle in purple; the standard paper stays underneath in light gray.
# Turned by the angle whose cosine is $3/5$:

# %%
fn: InvertibleFunction[G] = rotate(math.radians(53.130102))
fig: PendingFigure
with paper_scene(
    lower_left=Point(x=-5, y=-5),
    upper_right=Point(x=5, y=5),
    caption=fn._repr_latex_(),
) as fig:
    carried_paper(mapped=mapping_of(function=fn, first=e_1, second=e_2))
    carried_circle(mapped=mapping_of(function=fn, first=e_1, second=e_2))
fig

# %% [markdown]
# Two graph papers at once
# ------------------------
#
# The turned paper (brown) on top of the original (light gray). Any point
# can be named in either one; the two right triangles show how the coordinates in one
# paper are made from the other's.

# %%
fn = rotate(math.radians(53.130102))
fig: PendingFigure
with paper_scene(
    lower_left=Point(x=-5, y=-5),
    upper_right=Point(x=5, y=5),
    caption=fn._repr_latex_(),
) as fig:
    carried_paper(mapped=mapping_of(function=fn, first=e_1, second=e_2))
    carried_circle(mapped=mapping_of(function=fn, first=e_1, second=e_2))
    labelled_triangle(
        mapped=mapping_of(function=identity(), first=e_1, second=e_2),
        corners=[(0.0, 0.0), (3.0, 0.0), (3.0, 4.0)],
        labels=["$(0, 0)$", "$(3, 0)$", "$(3, 4)$"],
    )
    labelled_triangle(
        mapped=mapping_of(function=identity(), first=e_1, second=e_2),
        corners=[(0.0, 0.0), (0.0, 3.0), (-4.0, 3.0)],
        labels=["", "$(0, 3)$", "$(-4, 3)$"],
    )
fig

# %% [markdown]
# Graph paper from a composition
# ------------------------------
#
# Translate by $2 * \vec{\mathbf{e}}_1$, then turn an eighth of a turn:

# %%
fn = compose([rotate(sympy.pi / 4), translate(b=2 * e_1)])
fig: PendingFigure
with paper_scene(
    lower_left=Point(x=-4, y=-3),
    upper_right=Point(x=6, y=6),
    caption=fn._repr_latex_(),
) as fig:
    carried_paper(mapped=mapping_of(function=fn, first=e_1, second=e_2))
    carried_circle(mapped=mapping_of(function=fn, first=e_1, second=e_2))
fig

# %% [markdown]
# Two ways to read a composition
# ------------------------------
#
# **Bottom up**, in the order the steps are applied, each measured against the
# original axes: first the translation, then the turn.

# %%
f: InvertibleFunction[G]
for f in compose_intermediate_fns([rotate(sympy.pi / 4), translate(b=2 * e_1)]):
    fig_step: PendingFigure
    with paper_scene(
        lower_left=Point(x=-4, y=-3),
        upper_right=Point(x=6, y=6),
        caption=f._repr_latex_(),
    ) as fig_step:
        carried_paper(
            mapped=mapping_of(function=f, first=e_1, second=e_2),
            shape=ISOSCELES,
        )
        carried_circle(mapped=mapping_of(function=f, first=e_1, second=e_2))
        carried_circle(
            mapped=mapping_of(function=identity(), first=e_1, second=e_2),
            color=epix.black(intensity=0.5),
        )
    display(fig_step)

# %% [markdown]
# **Top down**, each step measured against the paper the step before it made: first
# the turn, then the translation along the turned paper. Both readings end at the same
# picture.

# %%
for f in compose_intermediate_fns(
    [rotate(sympy.pi / 4), translate(b=2 * e_1)],
    relative_basis=True,
):
    fig_step: PendingFigure
    with paper_scene(
        lower_left=Point(x=-4, y=-3),
        upper_right=Point(x=6, y=6),
        caption=f._repr_latex_(),
    ) as fig_step:
        carried_paper(
            mapped=mapping_of(function=f, first=e_1, second=e_2),
            shape=ISOSCELES,
        )
        carried_circle(mapped=mapping_of(function=f, first=e_1, second=e_2))
    display(fig_step)
