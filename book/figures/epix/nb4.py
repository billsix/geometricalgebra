# ---
# jupyter:
#   jupytext:
#     text_representation:
#       extension: .py
#       format_name: percent
#       format_version: '1.3'
#   kernelspec:
#     display_name: Python 3
#     language: python
#     name: python3
# ---

# %% [markdown]
# # nb4 — with $\vec{\mathbf{a}}$ on $\vec{\mathbf{e}}_1$ the projection is just a coordinate
#
# With $\vec{\mathbf{a}}'$ on the e_1 axis, projecting onto it is trivial: the
# projection of $\vec{\mathbf{x}}'$ is its first coordinate (blue), and the rejection is
# its second coordinate (green). Built with the `epix` package;
# `tools/render_epix_figures.py` writes `_static/epix/nb4.{pdf,png}`. CC0.

# %%
from __future__ import annotations

import math

from _projection_scene import A_ROT, B_ROT, NB_LOWER_LEFT, NB_UPPER_RIGHT, PROJ_ROT

from gacalc.epixscene.scene2d import (
    BLUE,
    GREEN,
    ORIGIN,
    PendingFigure,
    Point,
    epix,
    right_angle_at,
    unit_circle_scene,
    vector,
)

# %%
fig: PendingFigure
# basis=False: the figure's own vector lies along e_1 at about unit length, so a basis
# arrow and label would sit under it and collide with its label
with unit_circle_scene(
    lower_left=NB_LOWER_LEFT, upper_right=NB_UPPER_RIGHT, basis=False
) as fig:
    vector(
        head=A_ROT,
        text=r"$\vec{\mathbf{x}}'$",
        offset=Point(x=7, y=4),
        align=epix.LabelPos.r,
    )
    vector(
        head=B_ROT,
        text=r"$\vec{\mathbf{a}}'$",
        offset=Point(x=7, y=-10),
        align=epix.LabelPos.l,
    )
    # projection = first coordinate of a', blue along the e_1 axis
    epix.pen(color=BLUE, width=2.0)
    epix.arrow(tail=ORIGIN, head=PROJ_ROT, scale=0.7)
    epix.dot(at=PROJ_ROT)
    epix.label_color(color=BLUE)
    # under the middle of the arrow, clear of the labels at its tip
    epix.label(
        at=0.5 * PROJ_ROT,
        offset=Point(x=0, y=-6),
        text=r"$x'_1$",
        align=epix.LabelPos.b,
    )
    # rejection = second coordinate of a', green and vertical
    epix.pen(color=GREEN, width=2.0)
    epix.arrow(tail=PROJ_ROT, head=A_ROT, scale=0.7)
    epix.label_color(color=GREEN)
    mid: Point = Point(
        x=(PROJ_ROT.x1() + A_ROT.x1()) / 2, y=(PROJ_ROT.x2() + A_ROT.x2()) / 2
    )
    epix.label(at=mid, offset=Point(x=6, y=0), text=r"$x'_2$", align=epix.LabelPos.r)
    epix.label_color(color=epix.black())
    right_angle_at(corner=PROJ_ROT, angle=math.pi / 2)

# %%
fig
