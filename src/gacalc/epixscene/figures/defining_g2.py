"""The live figures of ``notebooks/defining-g2.py``: the kinds of element of 𝒢₂ as
subsets, and a vector resolved into its steps along ``e_1`` and ``e_2``.

CC0, like the other figure helpers.
"""

from __future__ import annotations

from gacalc.epixscene.figures import point_of

__all__: list[str] = ["resolve", "subsets"]

from gacalc.base import with_basis_names
from gacalc.epixscene.bootstrap_live import (
    BLACK,
    BLUE,
    GREEN,
    PendingFigure,
    Point,
    arrow,
    dashed_arrow,
    note,
    right_angle,
    scene_around,
)
from gacalc.epixscene.figures import PlotValues, point_at
from gacalc.epixscene.frame_scene import patch
from gacalc.epixscene.venn_scene import g2_subsets_scene
from gacalc.g2 import Vector, e_1, e_2
from gacalc.nbdisplay import at_values


def subsets() -> PendingFigure:
    """The scalars, vectors, bivectors and versors as subsets of 𝒢₂."""
    fig_subsets: PendingFigure
    with g2_subsets_scene() as fig_subsets:
        pass
    return fig_subsets


def resolve(a: Vector, step: Vector, values: PlotValues) -> PendingFigure:
    """``a`` reached by its two steps (dashed), beside the unit square ``e_12``."""
    P_A: Point = point_at(value=a, values=values)
    P_STEP: Point = point_at(value=step, values=values)
    P_E1: Point = point_of(value=e_1)
    P_E2: Point = point_of(value=e_2)
    fig: PendingFigure
    with scene_around(points=[P_A, P_E2], basis=False) as fig:
        patch(corners=[Point(x=0, y=0), P_E1, P_E1 + P_E2, P_E2])
        note(
            at=0.5 * (P_E1 + P_E2),
            text=with_basis_names(latex=r"$\mathbf{e}_{12}$"),
            color=BLUE,
        )
        dashed_arrow(tail=Point(x=0, y=0), head=P_STEP, color=GREEN)
        dashed_arrow(tail=P_STEP, head=P_A, color=GREEN)
        right_angle(corner=P_STEP, toward_a=-1 * P_STEP, toward_b=P_A - P_STEP)
        right_angle(corner=Point(x=0, y=0), toward_a=P_E1, toward_b=P_E2)
        arrow(
            head=P_E1,
            color=BLACK,
            text=with_basis_names(latex=r"$\vec{\mathbf{e}}_1$"),
            offset=Point(x=0, y=-8),
        )
        arrow(
            head=P_E2, color=BLACK, text=with_basis_names(latex=r"$\vec{\mathbf{e}}_2$")
        )
        arrow(head=P_A, color=BLACK, text=at_values(a, values)._repr_latex_())
    return fig
