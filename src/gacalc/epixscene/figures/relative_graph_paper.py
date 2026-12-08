"""The live figures of ``notebooks/relative-graph-paper.py``: the sheet of graph paper
a function of the plane carries, drawn at the plot values over the standard sheet.

CC0, like the other figure helpers.
"""

from __future__ import annotations

__all__: list[str] = ["sheet"]

from gacalc.epixscene.figures import PlotValues, point_at
from gacalc.epixscene.paper_scene import (
    Mapping,
    PendingFigure,
    Point,
    carried_paper,
    paper_scene,
)
from gacalc.functions import InvertibleFunction
from gacalc.g2 import Vector, e_1, e_2


def sheet(function: InvertibleFunction[Vector], values: PlotValues) -> PendingFigure:
    """The standard sheet faintly, and the sheet ``function`` carries, captioned with
    the function."""

    def mapping(function: InvertibleFunction[Vector]) -> Mapping:
        """Where ``function`` carries the spot ``(x, y)`` of the standard sheet."""

        def carried(x_coordinate: float, y_coordinate: float) -> Point:
            """The carried spot, as an ePiX point."""
            spot: Vector = function(x_coordinate * e_1 + y_coordinate * e_2)
            return point_at(value=spot, values=values)

        return carried

    fig: PendingFigure
    with paper_scene(
        lower_left=Point(x=-4, y=-4),
        upper_right=Point(x=9, y=7),
        caption=function._repr_latex_(),
    ) as fig:
        carried_paper(mapped=mapping(function))
    return fig
