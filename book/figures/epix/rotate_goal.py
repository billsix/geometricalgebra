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
# # rotate-goal — "rotate any point $\vec{\mathbf{x}}$ about the origin by $\theta$"
#
# The goal picture of `rotate.rst` / `proof-rotate.rst`: a point $\vec{\mathbf{x}}$ in
# the plane (drawn as a vector from the origin), its rotation
# $R_{\theta}(\vec{\mathbf{x}})$ by the angle $\theta$, the angle marked
# as a wedge, and the unit circle for scale. Drawn with the scene helpers the other
# rotate figures use (`_rotation_scene`, `gacalc.epixscene.scene2d`);
# `tools/render_epix_figures.py` runs this file and writes
# `_static/epix/rotate-goal.{pdf,png}` for the book. CC0.

# %%
from __future__ import annotations

from _rotation_scene import (
    BACKGROUND,  # noqa: F401  (read by tools/render_epix_figures.py from the module globals)
    BETA,
    THETA,
    PendingFigure,
    Point,
    R,
    epix,
    polar,
    unit_circle_scene,
    vector,
    wedge,
)

x: Point = polar(radius=R, angle=BETA)
rotated_x: Point = polar(radius=R, angle=BETA + THETA)

# %%
fig: PendingFigure
with unit_circle_scene() as fig:
    # the angle theta, from the direction of x to the direction it is rotated to
    wedge(
        start=BETA,
        finish=BETA + THETA,
        text=r"$\theta$",
        turn=True,
        shorter_side=R,
    )
    vector(head=x, text=r"$\vec{\mathbf{x}}$")
    vector(
        head=rotated_x,
        text=r"$R_{\theta}(\vec{\mathbf{x}})$",
        offset=Point(x=-7, y=2),
        align=epix.LabelPos.l,
    )

# %%
fig
