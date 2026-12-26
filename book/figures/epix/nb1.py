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
# # nb1 — the goal: project $\vec{\mathbf{x}}$ onto the line through $\vec{\mathbf{a}}$
#
# The starting picture of the natural-basis derivation: $\vec{\mathbf{x}}$ and
# $\vec{\mathbf{a}}$, the line through $\vec{\mathbf{a}}$ (dashed), and the shadow of
# $\vec{\mathbf{x}}$ on it. Built with the `epix` package;
# `tools/render_epix_figures.py` writes `_static/epix/nb1.{pdf,png}`. CC0.

# %%
from __future__ import annotations

from _projection_scene import (
    LINE_HIGH,
    LINE_LOW,
    NB_LOWER_LEFT,
    NB_UPPER_RIGHT,
    PROJ,
    A,
    B,
)

from gacalc.epixscene.frame_scene import right_angle
from gacalc.epixscene.scene2d import (
    PendingFigure,
    Point,
    dashed_vector,
    epix,
    unit_circle_scene,
    vector,
)

# %%
fig: PendingFigure
with unit_circle_scene(
    lower_left=NB_LOWER_LEFT, upper_right=NB_UPPER_RIGHT, relative_along=B
) as fig:
    epix.pen(color=epix.black(intensity=0.5), width=0.8)
    epix.dashed()
    epix.line(tail=LINE_LOW, head=LINE_HIGH)
    epix.line_style(style="-")
    vector(
        head=A,
        text=r"$\vec{\mathbf{x}}$",
        offset=Point(x=-6, y=7),
        align=epix.LabelPos.l,
    )
    vector(
        head=B,
        text=r"$\vec{\mathbf{a}}$",
        offset=Point(x=6, y=-6),
        align=epix.LabelPos.r,
    )
    dashed_vector(tail=A, head=PROJ)
    right_angle(corner=PROJ, toward_a=-1 * PROJ, toward_b=A - PROJ, size=0.1)

# %%
fig
