"""Drawing shared by the figure modules of the rotation notebooks: the right triangle
of ``b`` measured against ``a``, its legs labelled ``b'_1`` and ``b'_2``.

CC0, like the other figure helpers.
"""

from __future__ import annotations

__all__: list[str] = ["measured_legs"]

from gacalc.epixscene.bootstrap_live import (
    BLUE,
    GREEN,
    LabelPos,
    Point,
    arrow,
    note,
    right_angle,
)


def measured_legs(p_a: Point, p_b: Point, p_foot: Point) -> None:
    """``b``'s projection onto ``a`` (green, ``b'_1``) and its rejection (blue,
    ``b'_2``), at a right angle."""
    arrow(head=p_foot, color=GREEN, width=2.4)
    note(
        at=0.5 * p_foot,
        text=r"$b'_1$",
        color=GREEN,
        offset=Point(x=4, y=-6),
        align=LabelPos.br,
    )
    arrow(head=p_b, tail=p_foot, color=BLUE)
    note(
        at=0.5 * (p_foot + p_b),
        text=r"$b'_2$",
        color=BLUE,
        offset=Point(x=6, y=0),
        align=LabelPos.r,
    )
    right_angle(corner=p_foot, toward_a=p_a, toward_b=p_b - p_foot)
