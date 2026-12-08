"""Each notebook's live figures, one module per notebook, so a figure cell is one call.

A notebook under ``notebooks/`` computes every step with gacalc and shows it; the
module named after it here (``reflection-3d.py`` → ``figures.reflection_3d``) draws
those steps. A figure function takes the notebook's gacalc values and its plot
``values`` (the ``(symbol, number)`` pairs), all by keyword, and returns the
``PendingFigure``, which displays itself as a cell's last expression. The math stays
in the notebook; only the drawing lives here. Drawing that repeats across notebooks
belongs in the ``epixscene`` module it fits; the steps many figures share are here:
:func:`point_at`, :func:`point_of`, :func:`tex` and the frame of the reference
notebooks' 3D figures.

CC0, like the other figure helpers.
"""

from __future__ import annotations

__all__: list[str] = [
    "SPACE_LOWER_LEFT",
    "SPACE_UPPER_RIGHT",
    "PlotValues",
    "point_at",
    "point_of",
    "tex",
]

from collections.abc import Sequence

import sympy
from epix import Point

from gacalc.base import MultiVectorBase, Real
from gacalc.epixscene.frame_scene import point
from gacalc.nbdisplay import at_values

# a notebook's plot values: the number each symbol takes in its figures
type PlotValues = Sequence[tuple[sympy.Symbol, Real]]


def point_at(value: MultiVectorBase, values: PlotValues) -> Point:
    """The ePiX point of a symbolic vector with the plot ``values`` put in."""
    return point(coordinates=list(at_values(value, values)))


def point_of(value: MultiVectorBase) -> Point:
    """The ePiX point of a numeric vector."""
    return point(coordinates=list(value))


def tex(value: Real, values: PlotValues) -> str:
    """``value`` at the plot ``values``, as LaTeX for a figure label."""
    return sympy.latex(at_values(value, values))


# the frame of a 3D figure in the reference notebooks, around the plane of two vectors
SPACE_LOWER_LEFT: Point = Point(x=-3.2, y=-2.2)
SPACE_UPPER_RIGHT: Point = Point(x=4.6, y=3.4)
