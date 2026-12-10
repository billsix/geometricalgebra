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
# # sp5 — rotate back: the projection and rejection of the original $\vec{\mathbf{x}}$
#
# Undo the rotation by $+\theta$ and the coordinate split from `sp4` lands exactly on
# the projection (blue) and rejection (green) of the original $\vec{\mathbf{x}}$ onto
# $\vec{\mathbf{a}}$ — the same answer the geometric-algebra formula gives. Built with
# the `epix` package; `tools/render_epix_figures.py` writes
# `_static/epix/sp5.{pdf,png}`. CC0.

# %%
from __future__ import annotations

import math

from _projection_scene import B_ANGLE, PROJ, SP_LOWER_LEFT, SP_UPPER_RIGHT, A, B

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
with unit_circle_scene(
    lower_left=SP_LOWER_LEFT, upper_right=SP_UPPER_RIGHT, relative_along=B
) as fig:
    vector(
        head=A,
        text=r"$\vec{\mathbf{x}}$",
        offset=Point(x=-6, y=7),
        align=epix.LabelPos.l,
    )
    vector(
        head=B,
        text=r"$\vec{\mathbf{a}}$",
        offset=Point(x=9, y=2),
        align=epix.LabelPos.l,
    )
    # projection along b (blue)
    epix.pen(color=BLUE, width=2.0)
    epix.arrow(tail=ORIGIN, head=PROJ, scale=0.7)
    epix.dot(at=PROJ)
    epix.label_color(color=BLUE)
    # below and right of the foot, past b's head and above the e_1 axis
    epix.label(
        at=PROJ,
        offset=Point(x=8, y=-9),
        text=r"$\mathrm{proj}_{\vec{\mathbf{a}}}(\vec{\mathbf{x}})$",
        align=epix.LabelPos.br,
    )
    # rejection perpendicular (green)
    epix.pen(color=GREEN, width=2.0)
    epix.arrow(tail=PROJ, head=A, scale=0.7)
    epix.label_color(color=epix.black())
    right_angle_at(corner=PROJ, angle=B_ANGLE + math.pi / 2)

# %%
fig
