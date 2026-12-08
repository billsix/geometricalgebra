"""Each notebook's live figures, one module per notebook, so a figure cell is one call.

A notebook under ``notebooks/`` computes every step with gacalc and shows it; the
module named after it here (``reflection-3d.py`` → ``figures.reflection_3d``) draws
those steps. A figure function takes the notebook's gacalc values and its plot
``values`` (the ``(symbol, number)`` pairs), all by keyword, and returns the
``PendingFigure``, which displays itself as a cell's last expression. The math stays
in the notebook; only the drawing lives here. Drawing that repeats across notebooks
belongs in the ``epixscene`` module it fits; :func:`point_at` is the step every figure
shares.

CC0, like the other figure helpers.
"""

from __future__ import annotations

__all__: list[str] = ["PlotValues", "point_at"]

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
