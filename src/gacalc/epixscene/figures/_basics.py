"""The graph-paper pictures that ``notebooks/displaytransforms.py`` (``Gn``) and
``notebooks/displayg2transforms.py`` (𝒢₂'s ``G``) both draw: a function carrying the
sheet of graph paper and the unit circle, with the plane's two basis vectors passed in.

CC0, like the other figure helpers.
"""

from __future__ import annotations

__all__: list[str] = [
    "composed",
    "relative_step",
    "rotated",
    "rotated_with_triangles",
    "standard_step",
]

from gacalc.base import MultiVectorBase
from gacalc.epixscene.paper_scene import (
    ISOSCELES,
    PendingFigure,
    Point,
    carried_circle,
    carried_paper,
    labelled_triangle,
    mapping_of,
    paper_scene,
)
from gacalc.epixscene.scene2d import epix
from gacalc.functions import InvertibleFunction, identity


def rotated[V: MultiVectorBase](
    function: InvertibleFunction[V], first: V, second: V
) -> PendingFigure:
    """The sheet and the unit circle carried by ``function``, on a square sheet."""
    fig: PendingFigure
    with paper_scene(
        lower_left=Point(x=-5, y=-5),
        upper_right=Point(x=5, y=5),
        caption=function._repr_latex_(),
    ) as fig:
        carried_paper(mapped=mapping_of(function=function, first=first, second=second))
        carried_circle(mapped=mapping_of(function=function, first=first, second=second))
    return fig


def rotated_with_triangles[V: MultiVectorBase](
    function: InvertibleFunction[V], first: V, second: V
) -> PendingFigure:
    """The carried sheet and circle, with the two 3-4-5 triangles on the standard
    sheet."""
    fig: PendingFigure
    with paper_scene(
        lower_left=Point(x=-5, y=-5),
        upper_right=Point(x=5, y=5),
        caption=function._repr_latex_(),
    ) as fig:
        carried_paper(mapped=mapping_of(function=function, first=first, second=second))
        carried_circle(mapped=mapping_of(function=function, first=first, second=second))
        labelled_triangle(
            mapped=mapping_of(function=identity(), first=first, second=second),
            corners=[(0.0, 0.0), (3.0, 0.0), (3.0, 4.0)],
            labels=["$(0, 0)$", "$(3, 0)$", "$(3, 4)$"],
        )
        labelled_triangle(
            mapped=mapping_of(function=identity(), first=first, second=second),
            corners=[(0.0, 0.0), (0.0, 3.0), (-4.0, 3.0)],
            labels=["", "$(0, 3)$", "$(-4, 3)$"],
        )
    return fig


def composed[V: MultiVectorBase](
    function: InvertibleFunction[V], first: V, second: V
) -> PendingFigure:
    """The sheet and the unit circle carried by a turn-then-slide ``function``."""
    fig: PendingFigure
    with paper_scene(
        lower_left=Point(x=-4, y=-3),
        upper_right=Point(x=6, y=6),
        caption=function._repr_latex_(),
    ) as fig:
        carried_paper(mapped=mapping_of(function=function, first=first, second=second))
        carried_circle(mapped=mapping_of(function=function, first=first, second=second))
    return fig


def standard_step[V: MultiVectorBase](
    function: InvertibleFunction[V], first: V, second: V
) -> PendingFigure:
    """One step on the standard sheet: the carried sheet with its triangle, the
    carried circle, and the standard unit circle in gray."""
    fig_step: PendingFigure
    with paper_scene(
        lower_left=Point(x=-4, y=-3),
        upper_right=Point(x=6, y=6),
        caption=function._repr_latex_(),
    ) as fig_step:
        carried_paper(
            mapped=mapping_of(function=function, first=first, second=second),
            shape=ISOSCELES,
        )
        carried_circle(mapped=mapping_of(function=function, first=first, second=second))
        carried_circle(
            mapped=mapping_of(function=identity(), first=first, second=second),
            color=epix.black(intensity=0.5),
        )
    return fig_step


def relative_step[V: MultiVectorBase](
    function: InvertibleFunction[V], first: V, second: V
) -> PendingFigure:
    """One step on the relative sheet: the carried sheet with its triangle and the
    carried circle."""
    fig_step: PendingFigure
    with paper_scene(
        lower_left=Point(x=-4, y=-3),
        upper_right=Point(x=6, y=6),
        caption=function._repr_latex_(),
    ) as fig_step:
        carried_paper(
            mapped=mapping_of(function=function, first=first, second=second),
            shape=ISOSCELES,
        )
        carried_circle(mapped=mapping_of(function=function, first=first, second=second))
    return fig_step
