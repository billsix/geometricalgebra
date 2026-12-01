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
# # sp3 — the whole picture rotated so $\vec{\mathbf{a}}$ lies on the e_1 axis
#
# After rotating by $-\theta$: the originals $\vec{\mathbf{x}}$, $\vec{\mathbf{a}}$
# (faint, dashed) ride along to $\vec{\mathbf{x}}'$, $\vec{\mathbf{a}}'$ (solid), and
# $\vec{\mathbf{a}}'$ now points straight along the e_1 axis. Built with the `epix`
# package; `tools/render_epix_figures.py` writes `_static/epix/sp3.{pdf,png}`. CC0.

# %%
from __future__ import annotations

from _projection_scene import A_ROT, B_ROT, SP_LOWER_LEFT, SP_UPPER_RIGHT, A, B

from gacalc.epixscene.scene2d import (
    ORIGIN,
    PendingFigure,
    Point,
    epix,
    unit_circle_scene,
    vector,
)

# %%
fig: PendingFigure
# basis=False: the figure's own vector lies along e_1 at about unit length, so a basis
# arrow and label would sit under it and collide with its label
with unit_circle_scene(
    lower_left=SP_LOWER_LEFT, upper_right=SP_UPPER_RIGHT, basis=False
) as fig:
    # the originals, faint and dashed
    epix.pen(color=epix.black(intensity=0.55), width=1.0)
    epix.dashed()
    epix.arrow(tail=ORIGIN, head=A, scale=0.7)
    epix.arrow(tail=ORIGIN, head=B, scale=0.7)
    epix.line_style(style="-")
    epix.label_color(color=epix.black(intensity=0.55))
    epix.label(
        at=A, offset=Point(x=-6, y=7), text=r"$\vec{\mathbf{x}}$", align=epix.LabelPos.l
    )
    epix.label(
        at=B, offset=Point(x=4, y=8), text=r"$\vec{\mathbf{a}}$", align=epix.LabelPos.l
    )
    epix.label_color(color=epix.black())
    # the rotated vectors, solid
    vector(
        head=A_ROT,
        text=r"$\vec{\mathbf{x}}'$",
        offset=Point(x=7, y=4),
        align=epix.LabelPos.r,
    )
    vector(
        head=B_ROT,
        text=r"$\vec{\mathbf{a}}'$",
        offset=Point(x=2, y=-11),
        align=epix.LabelPos.c,
    )

# %%
fig
