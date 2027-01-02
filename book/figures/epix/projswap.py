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
# # projswap — the worked example of "Why Projection and Rejection Work"
#
# $\vec{\mathbf{a}} = (2, 1)$ and $\vec{\mathbf{x}} = (3, 4)$, with the projection
# $(4, 2)$ in blue and the rejection $(-1, 2)$ in green.
# `tools/render_epix_figures.py` writes `_static/epix/projswap.{pdf,png}`. CC0.

# %%
from __future__ import annotations

import math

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

A: Point = Point(x=2, y=1)
X: Point = Point(x=3, y=4)
PROJ: Point = Point(x=4, y=2)

# %%
fig: PendingFigure
with unit_circle_scene(
    lower_left=Point(x=-1, y=-1),
    upper_right=Point(x=6, y=5),
    disc=False,
    relative_along=A,
) as fig:
    vector(
        head=X,
        text=r"$\vec{\mathbf{x}}$",
        offset=Point(x=-6, y=7),
        align=epix.LabelPos.l,
    )
    epix.pen(color=BLUE, width=2.0)
    epix.arrow(tail=ORIGIN, head=PROJ, scale=0.7)
    epix.dot(at=PROJ)
    epix.label_color(color=BLUE)
    epix.label(
        at=PROJ,
        offset=Point(x=8, y=-9),
        text=r"$\mathrm{proj}_{\vec{\mathbf{a}}}(\vec{\mathbf{x}})$",
        align=epix.LabelPos.br,
    )
    epix.pen(color=GREEN, width=2.0)
    epix.arrow(tail=PROJ, head=X, scale=0.7)
    epix.label_color(color=GREEN)
    epix.label(
        at=Point(x=3.5, y=3),
        offset=Point(x=8, y=0),
        text=r"$\mathrm{rej}_{\vec{\mathbf{a}}}(\vec{\mathbf{x}})$",
        align=epix.LabelPos.r,
    )
    epix.label_color(color=epix.black())
    # drawn last, so that it shows on top of the projection along the same line
    vector(
        head=A,
        text=r"$\vec{\mathbf{a}}$",
        offset=Point(x=4, y=-8),
        align=epix.LabelPos.br,
    )
    right_angle_at(corner=PROJ, angle=math.atan2(A.x2(), A.x1()) + math.pi / 2)

# %%
fig
