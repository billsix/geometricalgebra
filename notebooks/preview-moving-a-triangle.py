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
# # Preview: Sliding, Turning and Stretching a Triangle
#
# This book is about **relative number lines** and **relative graph paper**.
#
# A number line is a ruler. A point on it has a number only because of the ruler you
# lay against it: lay down a ruler with longer steps, or start it somewhere else, and
# the same point gets a different number. An arrow in the plane is such a ruler, and two
# arrows are two rulers, which is to say a sheet of graph paper. The plane does not come
# with one sheet. Every pair of arrows rules its own, and a point can be read off on any
# of them.
#
# One cell of such a sheet is the box the two arrows make: a **parallelogram**, which is
# a rectangle when the arrows meet at a right angle. The parallelogram is the cell of
# relative graph paper, which is why it keeps coming back in this book.
#
# This page is a preview. It takes one right triangle, draws it on the graph paper its
# own two legs make, and then slides it, turns it, and stretches it. After each step it
# measures the triangle: the lengths of its sides, its angles, and its area. It shows
# what happens and does not explain how; the rest of the book does that, one page at a
# time. The calculations are in the notebook, hidden on this page, for anyone who wants
# to run them and change the numbers.

# %% tags=["remove-input"]
from collections.abc import Sequence

import sympy
from IPython.display import Markdown, display

from gacalc.base import Real
from gacalc.epixscene.figures import preview_moving_a_triangle as figures
from gacalc.functions import (
    InvertibleFunction,
    Linearity,
    identity,
    inverse,
)
from gacalc.g2 import G, Vector, e_1, e_2
from gacalc.naturalbasis import rotation_from_to
from gacalc.transforms import (
    compose_intermediate_fns,
    scale_non_uniform,
    translate,
    uniform_scale,
)

type Triangle = tuple[Vector, Vector, Vector]


def degrees(cosine: Real) -> str:
    """The angle whose cosine is ``cosine``, in degrees: exact when it is a whole
    number of degrees, otherwise to three figures."""
    angle: sympy.Expr = sympy.simplify(sympy.acos(cosine) * 180 / sympy.pi)
    if angle.is_Rational:
        return f"${sympy.latex(angle)}^\\circ$"
    return f"$\\approx {sympy.N(angle, 3)}^\\circ$"


def measures(name: str, triangle: Triangle, before: Triangle) -> str:
    """One row of a measures table: the side lengths, the angles, the triangle's area,
    the area of the parallelogram its legs make, and the volume change against
    ``before``."""
    a: Vector
    b: Vector
    c: Vector
    a, b, c = triangle
    parallelogram: Real = sympy.nsimplify((b - a).area(c - a))
    first: Vector
    second: Vector
    third: Vector
    first, second, third = before
    volume_change: Real = sympy.nsimplify(
        parallelogram / (second - first).area(third - first)
    )
    cells: list[str] = [
        name,
        *(
            f"${sympy.latex(sympy.nsimplify((tail - head).magnitude()))}$"
            for head, tail in ((a, b), (b, c), (c, a))
        ),
        degrees((b - a).cosine(c - a)),
        degrees((c - b).cosine(a - b)),
        degrees((a - c).cosine(b - c)),
        f"${sympy.latex(parallelogram / 2)}$",
        f"${sympy.latex(parallelogram)}$",
        f"${sympy.latex(volume_change)}$",
    ]
    return "| " + " | ".join(cells) + " |"


def table(rows: Sequence[tuple[str, Triangle]], before: Triangle) -> Markdown:
    """A table of measures, one row per named triangle."""
    header: str = (
        "| | $AB$ | $BC$ | $CA$ | angle at $A$ | angle at $B$ | angle at $C$ "
        "| area | parallelogram | volume change |\n"
        "| -- | -- | -- | -- | -- | -- | -- | -- | -- | -- |"
    )
    return Markdown(
        "\n".join(
            [header, *(measures(name, triangle, before) for name, triangle in rows)]
        )
    )


def moved(function: InvertibleFunction[Vector], triangle: Triangle) -> Triangle:
    """The triangle's three corners after ``function``."""
    a: Vector
    b: Vector
    c: Vector
    a, b, c = triangle
    return (function(a), function(b), function(c))


# %% [markdown]
# ## The triangle, on its own graph paper
#
# The triangle has its right angle at the origin, $A$, one leg $4$ long along the first
# axis to $B$, and one leg $3$ long along the second axis to $C$: the 3-4-5 right
# triangle, which *Programming 3D Computer Graphics*
# (github.com/billsix/Programming3DComputerGraphics) draws too.
#
# The gray squares are the standard graph paper. The brown lines are the triangle's own
# graph paper: its steps are the two legs, so one cell is $4$ wide and $3$ tall. The
# shaded cell is the parallelogram the legs make (here a rectangle), and the triangle is
# half of it.

# %% tags=["remove-input"]
triangle: Triangle = (0 * e_1, 4 * e_1, 3 * e_2)
figures.triangle_sheet(function=identity(), corners=triangle)

# %% [markdown]
# Its measures. The angle at $C$ and the angle at $B$ are not whole numbers of degrees;
# the right angle is. The parallelogram's area is twice the triangle's. The last column
# compares each row with the triangle as it starts, so here it is $1$.

# %% tags=["remove-input"]
table(rows=[("start", triangle)], before=triangle)

# %% [markdown]
# ## A slide changes where, and nothing else
#
# <!-- covers: pearson-geo/transformations/congruence -->
# <!-- covers: im-geo/constructions/rigid-transformations -->
#
# Slide the whole sheet $2$ to the right and $1$ up. Everything drawn on it comes along:
# the triangle, now $A'B'C'$, and its own graph paper.
#
# Before looking at the table: did any length, angle or area change?

# %% tags=["remove-input"]
slide: InvertibleFunction[Vector] = translate(b=2 * e_1 + 1 * e_2)
figures.triangle_sheet(function=slide, corners=triangle, prime="'")

# %% tags=["remove-input"]
table(
    rows=[("start", triangle), ("slid", moved(slide, triangle))],
    before=triangle,
)

# %% [markdown]
# ## A turn changes where it points, and nothing else
#
# Now turn the sheet first, so that the leg along the first axis points toward the
# corner of a 3-4-5 triangle, and then slide it as before.

# %% tags=["remove-input"]
turn: InvertibleFunction[Vector] = rotation_from_to(1 * e_1, 4 * e_1 + 3 * e_2)
turn_then_slide: InvertibleFunction[Vector] = slide @ turn
figures.triangle_sheet(function=turn_then_slide, corners=triangle, prime="'")

# %% tags=["remove-input"]
table(
    rows=[("start", triangle), ("turned, slid", moved(turn_then_slide, triangle))],
    before=triangle,
)

# %% [markdown]
# Every length, every angle and the area are the same. A slide and a turn move a figure
# without bending it; a high-school book calls the moved triangle **congruent** to the
# first.
#
# ### Two stories for the same two steps
#
# There are two ways to watch "turn, then slide". In the first, every step is measured
# against the standard graph paper, which never moves: the triangle turns about the
# standard origin, then slides.

# %% tags=["remove-input"]
step: InvertibleFunction[Vector]
for step in compose_intermediate_fns([slide, turn]):
    display(figures.triangle_sheet(function=step, corners=triangle, prime="'"))

# %% [markdown]
# In the second, the sheet itself moves, and each step is measured on the sheet the
# step before left behind: the sheet slides, and then the triangle turns about its own
# corner, on its own graph paper.

# %% tags=["remove-input"]
for step in compose_intermediate_fns([slide, turn], relative_basis=True):
    display(figures.triangle_sheet(function=step, corners=triangle, prime="'"))

# %% [markdown]
# The middle pictures disagree and the last ones agree. Which story you tell is a
# choice; the order of the steps is not. Slide first and turn after, and the triangle
# lands somewhere else, with the same measures:

# %% tags=["remove-input"]
figures.triangle_sheet(function=turn @ slide, corners=triangle, prime="'")

# %% [markdown]
# ## An even stretch keeps the shape, and the area grows by the square
#
# <!-- covers: pearson-geo/transformations/dilations -->
# <!-- covers: pearson-geo/transformations/similarity -->
# <!-- covers: pearson-geo/area/similar-figures -->
# <!-- covers: im-geo/similarity/measuring-dilations -->
# <!-- covers: im-geo/solids/scaling-area -->
#
# Stretch the sheet to twice its size in every direction before turning and sliding it.
# Predict first: every length doubles, so what happens to the area?

# %% tags=["remove-input"]
double: InvertibleFunction[Vector] = uniform_scale(m=2)
stretched_evenly: InvertibleFunction[Vector] = slide @ turn @ double
figures.triangle_sheet(function=stretched_evenly, corners=triangle, prime="'")

# %% tags=["remove-input"]
table(
    rows=[
        ("start", triangle),
        ("doubled, turned, slid", moved(stretched_evenly, triangle)),
    ],
    before=triangle,
)

# %% [markdown]
# The lengths doubled and the angles stayed. The area did not double: it went from $6$
# to $24$, four times as much, because the triangle is twice as wide **and** twice as
# tall. The last column, the **volume change**, is the number every area on the sheet is
# multiplied by. (In the plane, volume means area.) Same shape, different size: the
# stretched triangle is **similar** to the first.

# %% [markdown]
# ## A stretch along one axis changes the shape
#
# <!-- covers: im-geo/coordinate/types-transformations -->
#
# Now stretch the sheet to twice its width and leave its height alone. A circle drawn
# on the sheet shows what that does: it becomes an ellipse.

# %% tags=["remove-input"]
widen: InvertibleFunction[Vector] = scale_non_uniform(2, 1)
figures.triangle_sheet(function=widen, corners=triangle, prime="'", circle=True)

# %% tags=["remove-input"]
table(
    rows=[("start", triangle), ("twice as wide", moved(widen, triangle))],
    before=triangle,
)

# %% [markdown]
# The legs changed by different amounts, so the angles at $B$ and $C$ changed, and the
# area doubled: twice as wide, as tall as before. The triangle is neither congruent nor
# similar to the first.
#
# The right angle at $A$ survived, but only because the legs lie along the axes being
# stretched. Turn the triangle first, then stretch it the same way. Predict: is the
# angle at $A$ still a right angle?

# %% tags=["remove-input"]
turn_then_widen: InvertibleFunction[Vector] = widen @ turn
figures.triangle_sheet(
    function=turn_then_widen, corners=triangle, prime="'", circle=True
)

# %% tags=["remove-input"]
table(
    rows=[
        ("start", triangle),
        ("turned, then widened", moved(turn_then_widen, triangle)),
    ],
    before=triangle,
)

# %% [markdown]
# It is not: the corner at $A$ has no right-angle square any more. The shaded cell is
# still a parallelogram, though, and its area changed by the same volume change, $2$, as
# before the turn.

# %% [markdown]
# ## The right triangle becomes isosceles
#
# <!-- covers: pearson-geo/congruent-triangles/isosceles-equilateral -->
# <!-- covers: pearson-geo/right-triangles/special -->
#
# The legs are $4$ and $3$. Squeeze the sheet's width to three quarters and leave its
# height alone, and the long leg becomes $3$ too.

# %% tags=["remove-input"]
squeeze: InvertibleFunction[Vector] = scale_non_uniform(sympy.Rational(3, 4), 1)
figures.triangle_sheet(function=squeeze, corners=triangle, prime="'")

# %% tags=["remove-input"]
table(
    rows=[("start", triangle), ("three quarters as wide", moved(squeeze, triangle))],
    before=triangle,
)

# %% [markdown]
# Two sides of length $3$, two equal angles of $45^\circ$, and still a right angle at
# $A$: the isosceles right triangle, the 45-45-90 triangle. Its area is three quarters
# of what it was, the volume change.
#
# ### From any position: squeeze along the triangle's own graph paper
#
# A triangle that has been turned no longer has its legs along the axes, and squeezing
# the standard sheet's width would bend its right angle away, as the widening did above.
# Squeeze along the triangle's own sheet instead: turn the sheet so its legs lie along
# the axes, squeeze, and turn it back. Read on the triangle's own graph paper, that is
# just "make one leg three quarters as long".

# %% tags=["remove-input"]
squeeze_own_sheet: InvertibleFunction[Vector] = turn @ squeeze @ inverse(turn)
figures.triangle_sheet(function=squeeze_own_sheet @ turn, corners=triangle, prime="''")

# %% tags=["remove-input"]
table(
    rows=[
        ("turned", moved(turn, triangle)),
        ("then squeezed on its own sheet", moved(squeeze_own_sheet @ turn, triangle)),
    ],
    before=moved(turn, triangle),
)

# %% [markdown]
# ### A shear: isosceles, with the area kept
#
# A third way. Hold the bottom leg still and slide every point sideways by an amount
# that grows with its height, so the top corner $C$ moves until it sits right above the
# middle of $AB$. The sheet's cell leans over: still a parallelogram, with the same base
# and the same height, so the same area.


# %% tags=["remove-input"]
def shear(k: Real) -> InvertibleFunction[Vector]:
    """The shear that moves each point sideways by ``k`` times its height."""

    def forward(x: Vector) -> Vector:
        """``x`` moved sideways by ``k`` times its second coordinate."""
        return x + G.from_real(k * x.coefficient(e_2)) * e_1

    def backward(x: Vector) -> Vector:
        """``x`` moved back."""
        return x - G.from_real(k * x.coefficient(e_2)) * e_1

    return InvertibleFunction(
        func=forward,
        inverse=backward,
        latex_repr=f"H_{{{sympy.latex(k)}}}",
        latex_repr_inv=f"H_{{{sympy.latex(k)}}}^{{-1}}",
        linearity=Linearity.LINEAR,
    )


sheared: InvertibleFunction[Vector] = shear(k=sympy.Rational(2, 3))
figures.triangle_sheet(function=sheared, corners=triangle, prime="'")

# %% tags=["remove-input"]
table(
    rows=[("start", triangle), ("sheared", moved(sheared, triangle))],
    before=triangle,
)

# %% [markdown]
# $C'A'$ and $B'C'$ are both $\sqrt{13}$ long, so this triangle is isosceles too, and
# its area is still $6$: a volume change of $1$. It is no longer a right triangle; the
# right angle was traded for the equal sides.

# %% [markdown]
# ## What each step kept
#
# | Step | Lengths | Angles | Volume change |
# | -- | -- | -- | -- |
# | slide | kept | kept | $1$ |
# | turn | kept | kept | $1$ |
# | even stretch by $m$ | times $m$ | kept | $m * m$ |
# | stretch the axes by $m_1$ and $m_2$ | changed | changed | $m_1 * m_2$ |
# | shear | changed | changed | $1$ |
#
# In every row the triangle's graph paper stayed graph paper: straight lines, evenly
# spaced, each cell a parallelogram. That is what all five steps have in common, and it
# is why the parallelogram, the cell of relative graph paper, is the shape this book
# measures everything with. The area of any figure on the sheet changes by the same
# volume change as the cell.
#
# The rest of the book shows how. *Vectors as Relative Number Lines* makes an arrow a
# ruler; *Vector Addition* slides; *Rotate* turns; *Relative Graph Paper* tells the two
# stories; and the area of a parallelogram, and from it the volume change, is measured
# in *The Geometric Product from Projection and Rejection*.
