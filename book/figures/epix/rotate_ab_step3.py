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
# # rotate_ab_step3 — undo step 1, landing on $\vec{\mathbf{b}}$'s direction
#
# Step 3: rotate back (the inverse of step 1). The image of $\vec{\mathbf{a}}$ lands on
# $\vec{\mathbf{b}}$'s direction, with $\vec{\mathbf{a}}$'s own length:
# $(|\vec{\mathbf{a}}|/|\vec{\mathbf{b}}|) * \vec{\mathbf{b}}$. The faint dashed arrow
# is $\vec{\mathbf{b}}'$ (before undoing). Built with `epix`; `render_epix_figures.py`.
# CC0.

# %%
from __future__ import annotations

from _rotate_ab_scene import B_PRIME, LOWER_LEFT, RESULT, UPPER_RIGHT, B

from gacalc.epixscene.scene2d import (
    ORIGIN,
    PendingFigure,
    Point,
    dashed_vector,
    epix,
    unit_circle_scene,
    vector,
)

# %%
fig: PendingFigure
with unit_circle_scene(lower_left=LOWER_LEFT, upper_right=UPPER_RIGHT) as fig:
    dashed_vector(tail=ORIGIN, head=B_PRIME)  # b', before undoing
    vector(
        head=B,
        text=r"$\vec{\mathbf{b}}$",
        offset=Point(x=-11, y=2),
        align=epix.LabelPos.r,
    )
    vector(
        head=RESULT,
        text=r"$\tfrac{|\vec{\mathbf{a}}|}{|\vec{\mathbf{b}}|} * \vec{\mathbf{b}}$",
        offset=Point(x=6, y=2),
        align=epix.LabelPos.r,
    )

# %%
fig
