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
# # Reflection in space: across a vector, and in a plane — calculations
#
# Companion to *Reflection in Space*. In the plane, the reflection of
# $\vec{\mathbf{x}}$ across the line through $\vec{\mathbf{a}}$ kept the part of
# $\vec{\mathbf{x}}$ along $\vec{\mathbf{a}}$ and flipped the part across:
# the projection minus the rejection. The same definition works in space, and it works
# for a plane as well as a line. This notebook reflects
#
# 1. across the line through a vector $\vec{\mathbf{a}}$;
# 2. in the plane $B = \vec{\mathbf{p}} \wedge \vec{\mathbf{q}}$, like a mirror;
# 3. in the same plane again, but working from the plane's normal, its dual
#    $\vec{\mathbf{n}} = B * I^{-1}$ (chapter *The Dual in Space*).
#
# The last two are computed differently and come out equal, once one sign is
# accounted for. Every coordinate is a symbol; numbers appear only to draw the figures.
# The Lean theorems are `reflect_eq` and `reflect_eq_neg_reflect_dual`
# (`proofs/GacalcProofs/Reflect.lean`).

# %%
# twin: GacalcProofs.G3.reflect_eq
# twin: GacalcProofs.G3.reflect_eq_neg_reflect_dual
import sympy

from gacalc.base import Real
from gacalc.epixscene.figures import reflection_3d as figures
from gacalc.g3 import Bivector, G, Vector
from gacalc.nbdisplay import (
    show_equal,
    values_for,
)

# %% [markdown]
# ## The vector to reflect
#
# $\vec{\mathbf{x}}$, every coordinate a symbol:

# %%
x: Vector = G.symbolic_vector(prefix="x")
x

# %% [markdown]
# ## 1. Across the line through a vector
#
# The mirror line runs through $\vec{\mathbf{a}}$:

# %%
a: Vector = G.symbolic_vector(prefix="a")
a

# %% [markdown]
# Keep the part along $\vec{\mathbf{a}}$, flip the part across:
# $\operatorname{proj}_{\vec{\mathbf{a}}}(\vec{\mathbf{x}}) -
# \operatorname{rej}_{\vec{\mathbf{a}}}(\vec{\mathbf{x}})$. The projection:

# %%
projection_a: Vector = x.projected_onto(a).simplified()
projection_a

# %% [markdown]
# the rejection:

# %%
rejection_a: Vector = x.rejected_away_from(a).simplified()
rejection_a

# %% [markdown]
# and their difference, the reflection:

# %%
across_a: Vector = (projection_a - rejection_a).simplified()
across_a

# %% [markdown]
# gacalc's `reflected_across(a)` is defined as this projection minus this rejection.

# %% [markdown]
# As in the plane, it is also one product,
# $\vec{\mathbf{a}} * \vec{\mathbf{x}} * \vec{\mathbf{a}}^{-1}$. It equals the
# reflection:

# %%
show_equal(a * x * a.inverse(), across_a)

# %% [markdown]
# The values used to draw the figures. Change them and rerun.

# %%
values: list[tuple[sympy.Symbol, Real]] = [
    *values_for(x, [1, 0, 2]),
    *values_for(a, [2, 2, 0]),
]

# %% [markdown]
# Drawn at the plot values: the projection in green, the rejection in blue, and the
# reflection in purple, on the far side of the line.

# %%
figures.across_line(
    x=x, a=a, projection_a=projection_a, across_a=across_a, values=values
)

# %% [markdown]
# ## 2. In a plane, like a mirror
#
# The plane is $B = \vec{\mathbf{p}} \wedge \vec{\mathbf{q}}$:

# %%
p: Vector = G.symbolic_vector(prefix="p")
q: Vector = G.symbolic_vector(prefix="q")
B: Bivector = (p ^ q).simplified()
B

# %% [markdown]
# A mirror keeps the part of $\vec{\mathbf{x}}$ in the plane and flips the part
# sticking out of it. That is the same recipe as before, projection minus rejection,
# with the plane in place of the line. The projection onto the plane:

# %%
projection_plane: Vector = x.projected_onto(B).simplified()
projection_plane

# %% [markdown]
# the rejection from the plane:

# %%
rejection_plane: Vector = x.rejected_away_from(B).simplified()
rejection_plane

# %% [markdown]
# and the mirror image:

# %%
mirror: Vector = (projection_plane - rejection_plane).simplified()
mirror

# %% [markdown]
# gacalc's `reflected_across(B)` is defined as this projection minus this rejection.

# %% [markdown]
# Values for $\vec{\mathbf{p}}$ and $\vec{\mathbf{q}}$, so the plane can be drawn: here
# the floor, the $\mathbf{e}_{12}$ plane, so the mirror image of $\vec{\mathbf{x}}$
# points down.

# %%
plane_values: list[tuple[sympy.Symbol, Real]] = [
    *values,
    *values_for(p, [2, 0, 0]),
    *values_for(q, [0, 2, 0]),
]

# %% [markdown]
# Drawn at the plot values:

# %%
figures.in_plane(
    x=x,
    p=p,
    q=q,
    projection_plane=projection_plane,
    mirror=mirror,
    values=plane_values,
)

# %% [markdown]
# ## 3. The same mirror, worked from the normal
#
# The plane's dual is its normal, the vector standing straight out of it:

# %%
n: Vector = B.dual(3).simplified()
n

# %% [markdown]
# Here is the observation that connects the two. The part of $\vec{\mathbf{x}}$
# *sticking out of the plane* is the part *along the normal*, and the part *in the
# plane* is the part *across the normal*:
#
# $$
# \operatorname{rej}_{B}(\vec{\mathbf{x}}) =
# \operatorname{proj}_{\vec{\mathbf{n}}}(\vec{\mathbf{x}}), \qquad
# \operatorname{proj}_{B}(\vec{\mathbf{x}}) =
# \operatorname{rej}_{\vec{\mathbf{n}}}(\vec{\mathbf{x}}).
# $$
#
# The first:

# %%
show_equal(
    r"\operatorname{rej}_{B}(\vec{\mathbf{x}})",
    rejection_plane,
    x.projected_onto(n),
    r"\operatorname{proj}_{\vec{\mathbf{n}}}(\vec{\mathbf{x}})",
)

# %% [markdown]
# The second:

# %%
show_equal(
    r"\operatorname{proj}_{B}(\vec{\mathbf{x}})",
    projection_plane,
    x.rejected_away_from(n),
    r"\operatorname{rej}_{\vec{\mathbf{n}}}(\vec{\mathbf{x}})",
)

# %% [markdown]
# So the two roles swap. Reflecting across the normal keeps the part along
# $\vec{\mathbf{n}}$ and flips the part across, which is exactly backwards from the
# mirror. Before reading on, predict: how are the two reflections related?
#
# $$
# \begin{aligned} \text{mirror in } B &= \operatorname{proj}_{B}(\vec{\mathbf{x}}) -
# \operatorname{rej}_{B}(\vec{\mathbf{x}}) && \text{— keep in-plane, flip out-of-plane}
# \\ &= \operatorname{rej}_{\vec{\mathbf{n}}}(\vec{\mathbf{x}})
#      - \operatorname{proj}_{\vec{\mathbf{n}}}(\vec{\mathbf{x}})
#     && \text{— the roles swap} \\
#   &= -\left(\operatorname{proj}_{\vec{\mathbf{n}}}(\vec{\mathbf{x}})
#      - \operatorname{rej}_{\vec{\mathbf{n}}}(\vec{\mathbf{x}})\right)
#     && \text{— factor out } -1 \\
#   &= -(\text{reflection across } \vec{\mathbf{n}})
# \end{aligned}
# $$
#
# The reflection across the normal, computed directly:

# %%
across_n: Vector = x.reflected_across(n).simplified()
across_n

# %% [markdown]
# The mirror image is minus the reflection across the normal:

# %%
show_equal(
    r"\text{mirror}",
    mirror,
    -across_n,
    r"-\operatorname{ref}_{\vec{\mathbf{n}}}(\vec{\mathbf{x}})",
)

# %% [markdown]
# They differ only in sign: the two routes give the same mirror, once the $-1$ is put
# in. Reflecting across a line in space is a half turn about that line, not a mirror,
# and a half turn about the normal followed by turning every vector around (the $-1$)
# is the mirror in the plane.
#
# Drawn at the plot values: the mirror image in purple and the reflection across the
# normal in green, pointing opposite ways.

# %%
figures.across_normal(
    x=x, p=p, q=q, n=n, mirror=mirror, across_n=across_n, values=plane_values
)

# %% [markdown]
# ### With the product
#
# The product form says the same thing. The sandwich by the plane,
# $B * \vec{\mathbf{x}} * B^{-1}$, equals the sandwich by its normal,
# $\vec{\mathbf{n}} * \vec{\mathbf{x}} * \vec{\mathbf{n}}^{-1}$, because
# $B = \vec{\mathbf{n}} * I$ and $I$ commutes with every vector, so the two $I$s
# cancel. So the two are equal:

# %%
show_equal(
    r"B * \vec{\mathbf{x}} * B^{-1}",
    B * x * B.inverse(),
    n * x * n.inverse(),
    r"\vec{\mathbf{n}} * \vec{\mathbf{x}} * \vec{\mathbf{n}}^{-1}",
)

# %% [markdown]
# Both are the reflection across the normal, and the mirror in the plane is minus
# either one:

# %%
show_equal(
    r"\text{mirror}",
    mirror,
    -(B * x * B.inverse()),
    r"-B * \vec{\mathbf{x}} * B^{-1}",
)

# %% [markdown]
# ## Checks, for every $\vec{\mathbf{x}}$ and every plane (a bivector that is not zero)
#
# ### The mirror keeps the length
#
# The squared length of the mirror image is that of $\vec{\mathbf{x}}$:

# %%
show_equal(
    r"|\text{mirror}|^2",
    mirror.magnitude_squared(),
    x.magnitude_squared(),
    r"|\vec{\mathbf{x}}|^2",
)

# %% [markdown]
# ### Mirroring twice gives back $\vec{\mathbf{x}}$
#
# The mirror image of the mirror image is $\vec{\mathbf{x}}$:

# %%
show_equal(
    r"\text{mirror of the mirror}",
    mirror.reflected_across(B),
    x,
    r"\vec{\mathbf{x}}",
)
