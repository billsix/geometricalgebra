"""The live figures of ``notebooks/reference-angle-area-volume.py``: the angle and the
parallelogram of two vectors in the plane, and the box of three vectors in space.

CC0, like the other figure helpers.
"""

from __future__ import annotations

__all__: list[str] = ["plane", "space"]

from gacalc import g2, g3
from gacalc.epixscene.figures import PlotValues, _frames
from gacalc.epixscene.frame_scene import PendingFigure, Point


def plane(a: g2.Vector, b: g2.Vector, values: PlotValues) -> PendingFigure:
    """The angle from ``a`` to ``b``, and the area of their parallelogram."""
    return _frames.parallelogram(a=a, b=b, values=values, label="area", label_at=0.6)


def space(
    p: g3.Vector,
    q: g3.Vector,
    w: g3.Vector,
    values: PlotValues,
    lower_left: Point,
    upper_right: Point,
) -> PendingFigure:
    """The area of the parallelogram of ``p`` and ``q``, and the box of the three."""
    return _frames.box(
        p=p,
        q=q,
        w=w,
        values=values,
        lower_left=lower_left,
        upper_right=upper_right,
        label="area",
    )
