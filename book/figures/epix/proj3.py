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
# # proj3 — $\vec{\mathbf{x}}=\mathrm{proj}+\mathrm{rej}$
#
# Projection and rejection add up tip-to-tail to $\vec{\mathbf{x}}$: go along
# $\vec{\mathbf{a}}$ to the foot (blue), then perpendicular up to $\vec{\mathbf{x}}$
# (green), and you have arrived at $\vec{\mathbf{x}}$. Built with the `epix` package;
# `tools/render_epix_figures.py` writes `_static/epix/proj3.{pdf,png}`. CC0.

# %%
from __future__ import annotations

from _projection_scene import PROJ, PROJ_LOWER_LEFT, PROJ_UPPER_RIGHT, A

from gacalc.epixscene.frame_scene import right_angle
from gacalc.epixscene.scene2d import (
    BLUE,
    GREEN,
    ORIGIN,
    PendingFigure,
    Point,
    epix,
    unit_circle_scene,
    vector,
)

# %%
fig: PendingFigure
with unit_circle_scene(
    lower_left=PROJ_LOWER_LEFT, upper_right=PROJ_UPPER_RIGHT, disc=False
) as fig:
    # Label the a vector itself with the identity it satisfies (NOT down on the
    # projection segment, where it reads as the projection's label).
    vector(
        head=A,
        text=(
            r"$\vec{\mathbf{x}}=\mathrm{proj}_{\vec{\mathbf{a}}}(\vec{\mathbf{x}})"
            r"+\mathrm{rej}_{\vec{\mathbf{a}}}(\vec{\mathbf{x}})$"
        ),
        offset=Point(x=-4, y=12),
        align=epix.LabelPos.r,
    )
    # projection (blue) then rejection (green), tip-to-tail
    epix.pen(color=BLUE, width=2.0)
    epix.arrow(tail=ORIGIN, head=PROJ, scale=0.7)
    epix.dot(at=PROJ)
    epix.pen(color=GREEN, width=2.0)
    epix.arrow(tail=PROJ, head=A, scale=0.7)
    epix.label_color(color=epix.black())
    right_angle(corner=PROJ, toward_a=-1 * PROJ, toward_b=A - PROJ, size=0.1)

# %%
fig
