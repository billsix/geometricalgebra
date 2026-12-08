"""The live figures of ``notebooks/displaytransforms.py``: a ``Gn`` function of the
plane carrying the sheet of graph paper and the unit circle, step by step.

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

from gacalc.epixscene.figures import _basics
from gacalc.epixscene.paper_scene import PendingFigure
from gacalc.gn import InvertibleFunction, MultiVector, e_1, e_2


def rotated(function: InvertibleFunction[MultiVector]) -> PendingFigure:
    """The sheet and the unit circle carried by ``function``."""
    return _basics.rotated(function=function, first=e_1, second=e_2)


def rotated_with_triangles(function: InvertibleFunction[MultiVector]) -> PendingFigure:
    """The carried sheet and circle, with the two 3-4-5 triangles on the standard
    sheet."""
    return _basics.rotated_with_triangles(function=function, first=e_1, second=e_2)


def composed(function: InvertibleFunction[MultiVector]) -> PendingFigure:
    """The sheet and the unit circle carried by a turn-then-slide ``function``."""
    return _basics.composed(function=function, first=e_1, second=e_2)


def standard_step(function: InvertibleFunction[MultiVector]) -> PendingFigure:
    """One step on the standard sheet, the standard unit circle in gray."""
    return _basics.standard_step(function=function, first=e_1, second=e_2)


def relative_step(function: InvertibleFunction[MultiVector]) -> PendingFigure:
    """One step on the relative sheet."""
    return _basics.relative_step(function=function, first=e_1, second=e_2)
