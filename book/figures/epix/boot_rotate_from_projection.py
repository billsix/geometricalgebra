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
# # boot_rotate_from_projection — one triangle, on $\vec{\mathbf{a}}$ and on $\vec{\mathbf{x}}$
#
# The first triangle measures $\vec{\mathbf{b}}$ against $\vec{\mathbf{a}}$: $x$ along
# $\vec{\mathbf{a}}$ (green), $y$ across (blue), the angle $\theta$ between them. The
# second is the same triangle on $\vec{\mathbf{x}}$: $\cos(\theta) * \vec{\mathbf{x}}$
# along $\vec{\mathbf{x}}$ (green), $\sin(\theta)$ times the quarter turn of
# $\vec{\mathbf{x}}$ across (blue), and the rotated $\vec{\mathbf{y}}$ (purple), at the
# same $\theta$ from $\vec{\mathbf{x}}$. Built with `epix`; written to
# `_static/epix/boot-rotate-from-projection.{pdf,png}`. CC0.

# %%
from __future__ import annotations

import math

from _bootstrap_scene import (
    BLUE,
    FROM_PROJ_A,
    FROM_PROJ_A_ANGLE,
    FROM_PROJ_B,
    FROM_PROJ_B_ANGLE,
    FROM_PROJ_B_FOOT,
    FROM_PROJ_THETA,
    FROM_PROJ_V,
    FROM_PROJ_V_ANGLE,
    FROM_PROJ_V_COS_PART,
    FROM_PROJ_V_ROTATED,
    GREEN,
    PURPLE,
    colored_segment,
    colored_vector,
)

from gacalc.epixscene.scene2d import (
    ORIGIN,
    PendingFigure,
    Point,
    epix,
    right_angle_at,
    unit_circle_scene,
    vector,
    wedge,
)

# %%
fig: PendingFigure
with unit_circle_scene(
    lower_left=Point(x=-1.45, y=-0.45),
    upper_right=Point(x=1.7, y=1.4),
    relative_along=FROM_PROJ_A,
) as fig:
    wedge(
        start=FROM_PROJ_A_ANGLE,
        finish=FROM_PROJ_B_ANGLE,
        text=r"$\theta$",
        turn=True,
        shorter_side=min(FROM_PROJ_A.norm(), FROM_PROJ_B.norm()),
    )
    wedge(
        start=FROM_PROJ_V_ANGLE,
        finish=FROM_PROJ_V_ANGLE + FROM_PROJ_THETA,
        text=r"$\theta$",
        turn=True,
        shorter_side=FROM_PROJ_V.norm(),
    )
    vector(
        head=FROM_PROJ_A,
        text=r"$\vec{\mathbf{a}}$",
        offset=Point(x=7, y=0),
        align=epix.LabelPos.r,
    )
    vector(
        head=FROM_PROJ_B,
        text=r"$\vec{\mathbf{b}}$",
        offset=Point(x=4, y=5),
        align=epix.LabelPos.tr,
    )
    vector(
        head=FROM_PROJ_V,
        text=r"$\vec{\mathbf{x}}$",
        offset=Point(x=4, y=5),
        align=epix.LabelPos.tr,
    )
    # the first triangle: b measured against a
    colored_segment(
        tail=ORIGIN,
        head=FROM_PROJ_B_FOOT,
        color=GREEN,
        text=r"$b'_1$",
        offset=Point(x=0, y=-8),
        align=epix.LabelPos.b,
    )
    colored_segment(
        tail=FROM_PROJ_B_FOOT,
        head=FROM_PROJ_B,
        color=BLUE,
        text=r"$b'_2$",
        offset=Point(x=7, y=0),
        align=epix.LabelPos.r,
    )
    right_angle_at(corner=FROM_PROJ_B_FOOT, angle=FROM_PROJ_A_ANGLE + math.pi / 2)
    # the same triangle on x
    colored_segment(
        tail=ORIGIN,
        head=FROM_PROJ_V_COS_PART,
        color=GREEN,
        text=r"$\cos(\theta) * \vec{\mathbf{x}}$",
        offset=Point(x=-6, y=8),
        align=epix.LabelPos.l,
    )
    colored_segment(
        tail=FROM_PROJ_V_COS_PART,
        head=FROM_PROJ_V_ROTATED,
        color=BLUE,
        text=r"$\sin(\theta) * R_{\pi/2}(\vec{\mathbf{x}})$",
        offset=Point(x=-4, y=12),
        align=epix.LabelPos.tl,
    )
    right_angle_at(corner=FROM_PROJ_V_COS_PART, angle=FROM_PROJ_V_ANGLE + math.pi / 2)
    colored_vector(
        head=FROM_PROJ_V_ROTATED,
        color=PURPLE,
        text=r"$\vec{\mathbf{y}}$",
        offset=Point(x=-6, y=0),
        align=epix.LabelPos.l,
    )

# %%
fig
