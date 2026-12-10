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
# # rotate5 — û and ŵ as a familiar frame, and the angle θ
#
# Forget $\beta$: tilt your head and $\hat{\mathbf{u}}$, $\hat{\mathbf{w}}$ are the
# ordinary Cartesian frame on the unit circle. The rotation by $\theta$ starts from
# $\hat{\mathbf{u}}$. One step of the `proof-rotate.rst` sequence; the geometry (β, θ,
# r) is shared with the other steps through `_rotation_scene.py`, so the last step lands
# exactly on the goal figure's $R_{\theta}(\vec{\mathbf{x}})$. Built with
# the `epix` Python package (github.com/billsix/epix-mirror) in the style of its
# `notebooks/`.

# %%
from __future__ import annotations

import math

from _rotation_scene import (
    BACKGROUND,  # noqa: F401  (read by tools/render_epix_figures.py from the module globals)
    BETA,
    THETA,
    PendingFigure,
    Point,
    epix,
    polar,
    right_angle_marker,
    unit_circle_scene,
    vector,
    wedge,
)

# %%
x_prime: Point = polar(radius=1, angle=BETA)
y_prime: Point = polar(radius=1, angle=BETA + math.pi / 2)
rotated: Point = polar(radius=1, angle=BETA + THETA)

fig: PendingFigure
with unit_circle_scene(relative_along=x_prime) as fig:
    wedge(
        start=BETA,
        finish=BETA + THETA,
        text=r"$\theta$",
        turn=True,
        shorter_side=1.0,
    )
    right_angle_marker(angle=BETA)
    vector(head=x_prime, text=r"$\hat{\mathbf{u}}$")
    vector(
        head=y_prime,
        text=r"$\hat{\mathbf{w}}$",
        offset=Point(x=-7, y=4),
        align=epix.LabelPos.l,
    )
    vector(head=rotated)

# %%
fig
