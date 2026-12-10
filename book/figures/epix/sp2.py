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
# # sp2 — the angle that carries $\vec{\mathbf{a}}$ to the e_1 axis
#
# The rotation we are about to apply: $\vec{\mathbf{a}}$ makes an angle $\theta$ with
# the e_1 axis, so rotating the whole picture by $-\theta$ lays $\vec{\mathbf{a}}$ flat
# along it. Built with the `epix` package; `tools/render_epix_figures.py` writes
# `_static/epix/sp2.{pdf,png}`. CC0.

# %%
from __future__ import annotations

from _projection_scene import B_ANGLE, B_LENGTH, SP_LOWER_LEFT, SP_UPPER_RIGHT, A, B

from gacalc.epixscene.scene2d import (
    PendingFigure,
    Point,
    epix,
    unit_circle_scene,
    vector,
    wedge,
)

# %%
fig: PendingFigure
with unit_circle_scene(
    lower_left=SP_LOWER_LEFT, upper_right=SP_UPPER_RIGHT, relative_along=B
) as fig:
    wedge(start=0.0, finish=B_ANGLE, text=r"$\theta$", turn=True, shorter_side=B_LENGTH)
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

# %%
fig
