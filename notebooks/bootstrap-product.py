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
# # Step 4, the geometric product — worked example
#
# Companion to *Step 4: The Geometric Product, from Projection*. Every step is computed
# with symbolic coordinates, so each result is a formula for every $\vec{\mathbf{a}}$
# and $\vec{\mathbf{b}}$: $\vec{\mathbf{b}}$ measured against $\vec{\mathbf{a}}$ (Step
# 2) gives $b'_1$ and $b'_2$, and the product is $|\vec{\mathbf{a}}| * (b'_1 + b'_2 *
# \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2)$. Then the quarter turn as a product, and the
# dot and wedge as $\vec{\mathbf{a}}$ times the projection and the rejection. Numbers
# appear only to draw the figures; change them and rerun. Each check is a chain of
# equalities from one side to the other.

# %%
import sympy

from gacalc.base import MultiVectorBase, Real
from gacalc.epixscene.figures import bootstrap_product as figures
from gacalc.g2 import G, Vector, Versor, e_1, e_2
from gacalc.nbdisplay import (
    at_values,
    show_equal,
    show_mult,
    values_for,
)

# %% [markdown]
# ## The vectors
#
# $\vec{\mathbf{a}}$ and $\vec{\mathbf{b}}$, every coordinate a symbol:

# %%
a_1: sympy.Symbol
a_2: sympy.Symbol
a_1, a_2 = sympy.symbols("a_1 a_2", real=True)
a: Vector = G.from_real(a_1) * e_1 + G.from_real(a_2) * e_2
a

# %% [markdown]
# and $\vec{\mathbf{b}}$:

# %%
b: Vector = G.symbolic_vector(prefix="b")
b

# %% [markdown]
# The values used to draw the figures. Change them and rerun.

# %%
values: list[tuple[sympy.Symbol, Real]] = [
    (a_1, 2),
    (a_2, 1),
    *values_for(b, [1, 2]),
]

# %% [markdown]
# ## The product from projection
#
# Let Step 2's input be $\vec{\mathbf{b}}$. It puts $\vec{\mathbf{b}}$ where
# $\vec{\mathbf{a}}$ lies along $\vec{\mathbf{e}}_1$: Step 1's rotation by minus the
# angle of $\vec{\mathbf{a}}$ carries $\vec{\mathbf{b}}$ to $(b'_1, b'_2)$. $b'_1$ is
# the signed length of $\vec{\mathbf{b}}$'s shadow on $\vec{\mathbf{a}}$ and $b'_2$ its
# height above $\vec{\mathbf{a}}$.

# %%
measured: Vector = b.rotate(-sympy.atan2(a_2, a_1)).simplified()
measured

# %% [markdown]
# Step 2 turns each part back by the angle of $\vec{\mathbf{a}}$. The shadow,
# $b'_1 * \vec{\mathbf{e}}_1$, turned back is the projection of $\vec{\mathbf{b}}$ onto
# $\vec{\mathbf{a}}$:

# %%
projection: Vector = (
    (G.from_real(measured.coefficient(e_1)) * e_1)
    .rotate(sympy.atan2(a_2, a_1))
    .simplified()
)
projection

# %% [markdown]
# and the height, $b'_2 * \vec{\mathbf{e}}_2$, turned back is the rejection:

# %%
rejection: Vector = (
    (G.from_real(measured.coefficient(e_2)) * e_2)
    .rotate(sympy.atan2(a_2, a_1))
    .simplified()
)
rejection

# %% [markdown]
# The product keeps both, times $|\vec{\mathbf{a}}|$:
# $|\vec{\mathbf{a}}| * (b'_1 + b'_2 * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2)$. The
# plain-number part is the dot product and the $\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2$
# part, the signed area of the parallelogram, is the wedge.

# %%
product: Versor = (
    G.from_real(a.magnitude())
    * (
        G.from_real(measured.coefficient(e_1))
        + G.from_real(measured.coefficient(e_2)) * (e_1 * e_2)
    )
).simplified()
product

# %% [markdown]
# At the plot values:

# %%
at_values(product, values)

# %% [markdown]
# Drawn at the plot values:

# %%
figures.product(a=a, b=b, foot=projection, values=values)

# %% [markdown]
# ## The same product, term by term
#
# The multiplication rules give $\vec{\mathbf{a}} * \vec{\mathbf{b}}$ the way you
# multiply $(x + 2) * (x + 3)$: every term of $\vec{\mathbf{a}}$ times every term of
# $\vec{\mathbf{b}}$, then add. Each row of the table is one pair of terms.
# $\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_1$ and
# $\vec{\mathbf{e}}_2 * \vec{\mathbf{e}}_2$ are $1$, and
# $\vec{\mathbf{e}}_2 * \vec{\mathbf{e}}_1 = -\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2$.
# First at the plot values:

# %%
show_mult(at_values(a, values), at_values(b, values))

# %% [markdown]
# Then with every coordinate a symbol:

# %%
show_mult(a, b)

# %% [markdown]
# ## The quarter turn is a product
#
# Multiplying by $\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2$ on the right turns a vector a
# quarter turn: $\vec{\mathbf{b}} * (\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2)$ is Step
# 1's $R_{\pi/2}(\vec{\mathbf{b}})$.

# %%
quarter_turn: MultiVectorBase = b * (e_1 * e_2)
quarter_turn

# %% [markdown]
# At the plot values:

# %%
at_values(quarter_turn, values)

# %% [markdown]
# Drawn at the plot values:

# %%
figures.quarter(b=b, quarter_turn=b.rotate_90_degrees(), values=values)

# %% [markdown]
# ## Dot and wedge through projection and rejection
#
# $\vec{\mathbf{a}}$ times the projection of $\vec{\mathbf{b}}$ onto $\vec{\mathbf{a}}$
# is a plain number, the dot product:

# %%
along: MultiVectorBase = (a * projection).simplified()
along

# %% [markdown]
# $\vec{\mathbf{a}}$ times the rejection is pure area, the wedge:

# %%
across: MultiVectorBase = (a * rejection).simplified()
across

# %% [markdown]
# ## Checks, for all vectors
#
# ### The product from projection is the product of the multiplication rules
#
# The product from projection was:

# %%
product

# %% [markdown]
# The rules give:

# %%
(a * b).simplified()

# %% [markdown]
# They are equal:

# %%
show_equal(
    r"\text{the product built here}",
    product,
    a * b,
    r"\vec{\mathbf{a}} * \vec{\mathbf{b}}",
)

# %% [markdown]
# ### Its parts are the dot product and the wedge
#
# $\vec{\mathbf{a}} \cdot \vec{\mathbf{b}} + \vec{\mathbf{a}} \wedge \vec{\mathbf{b}}$:

# %%
(a.dot(b) + a.wedge(b)).simplified()

# %% [markdown]
# It equals $\vec{\mathbf{a}} * \vec{\mathbf{b}}$:

# %%
show_equal(
    r"\vec{\mathbf{a}} * \vec{\mathbf{b}}",
    a * b,
    a.dot(b) + a.wedge(b),
    r"\vec{\mathbf{a}} \cdot \vec{\mathbf{b}} + \vec{\mathbf{a}} \wedge \vec{\mathbf{b}}",
)

# %% [markdown]
# ### A vector times itself is its length squared
#
# $\vec{\mathbf{b}} * \vec{\mathbf{b}}$:

# %%
(b * b).simplified()

# %% [markdown]
# $|\vec{\mathbf{b}}|^2$:

# %%
b.magnitude_squared()

# %% [markdown]
# They are equal:

# %%
show_equal(
    r"\vec{\mathbf{b}} * \vec{\mathbf{b}}",
    b * b,
    G.from_real(b.magnitude_squared()),
    r"|\vec{\mathbf{b}}|^2",
)

# %% [markdown]
# ### The quarter turn as a product matches Step 1's
#
# $\vec{\mathbf{b}} * (\vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2)$ was:

# %%
quarter_turn

# %% [markdown]
# Step 1's $R_{\pi/2}(\vec{\mathbf{b}})$:

# %%
b.rotate_90_degrees()

# %% [markdown]
# They are equal:

# %%
show_equal(
    r"\text{the quarter turn built here}",
    quarter_turn,
    b.rotate_90_degrees(),
    r"R_{\pi/2}(\vec{\mathbf{b}})",
)

# %% [markdown]
# ### $\vec{\mathbf{a}} * \operatorname{proj}_{\vec{\mathbf{a}}}(\vec{\mathbf{b}})$ is the dot product
#
# $\vec{\mathbf{a}} * \operatorname{proj}_{\vec{\mathbf{a}}}(\vec{\mathbf{b}})$ was:

# %%
along

# %% [markdown]
# $\vec{\mathbf{a}} \cdot \vec{\mathbf{b}}$:

# %%
a.dot(b).simplified()

# %% [markdown]
# They are equal:

# %%
show_equal(
    r"\text{the part along}",
    along,
    a.dot(b),
    r"\vec{\mathbf{a}} \cdot \vec{\mathbf{b}}",
)

# %% [markdown]
# ### $\vec{\mathbf{a}} * \operatorname{rej}_{\vec{\mathbf{a}}}(\vec{\mathbf{b}})$ is the wedge
#
# $\vec{\mathbf{a}} * \operatorname{rej}_{\vec{\mathbf{a}}}(\vec{\mathbf{b}})$ was:

# %%
across

# %% [markdown]
# $\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}$:

# %%
a.wedge(b).simplified()

# %% [markdown]
# They are equal:

# %%
show_equal(
    r"\text{the part across}",
    across,
    a.wedge(b),
    r"\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}",
)

# %% [markdown]
# ### Measured the other way, the dot keeps its value and the wedge changes sign
#
# $\vec{\mathbf{b}} * \operatorname{proj}_{\vec{\mathbf{b}}}(\vec{\mathbf{a}})$:

# %%
(b * a.projected_onto(b)).simplified()

# %% [markdown]
# It equals $\vec{\mathbf{a}} \cdot \vec{\mathbf{b}}$:

# %%
show_equal(b * a.projected_onto(b), a.dot(b))

# %% [markdown]
# $\vec{\mathbf{b}} * \operatorname{rej}_{\vec{\mathbf{b}}}(\vec{\mathbf{a}})$:

# %%
(b * a.rejected_away_from(b)).simplified()

# %% [markdown]
# It is minus $\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}$:

# %%
show_equal(
    r"\vec{\mathbf{b}} * \operatorname{rej}_{\vec{\mathbf{b}}}(\vec{\mathbf{a}})",
    b * a.rejected_away_from(b),
    -a.wedge(b),
    r"-\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}",
)

# %% [markdown]
# ### Two unit vectors multiply to the cosine and sine of the angle between them
#
# Two unit vectors at angles $\alpha$ and $\beta$:

# %%
alpha: sympy.Symbol
beta: sympy.Symbol
alpha, beta = sympy.symbols("alpha beta", real=True)
a_hat: Vector = (
    G.from_real(sympy.cos(alpha)) * e_1 + G.from_real(sympy.sin(alpha)) * e_2
)
b_hat: Vector = G.from_real(sympy.cos(beta)) * e_1 + G.from_real(sympy.sin(beta)) * e_2
(a_hat * b_hat).simplified()

# %% [markdown]
# The cosine and sine of the angle $\theta = \beta - \alpha$ from the first to the
# second, $\cos(\theta) + \sin(\theta) * \vec{\mathbf{e}}_1 * \vec{\mathbf{e}}_2$:

# %%
angle_form: Versor = G.from_real(sympy.cos(beta - alpha)) + G.from_real(
    sympy.sin(beta - alpha)
) * (e_1 * e_2)
angle_form

# %% [markdown]
# They are equal:

# %%
show_equal(a_hat * b_hat, angle_form)
