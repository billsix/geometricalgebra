"""The live figures of ``notebooks/displaygraded.py``: the graded subtypes drawn as
arrows (vectors), filled parallelograms (bivectors) and angle sectors (rotations).

CC0, like the other figure helpers.
"""

from __future__ import annotations

from collections.abc import Sequence

from gacalc.epixscene.figures import point_of

__all__: list[str] = [
    "normal",
    "plane",
    "quarter_turn",
    "sandwich",
    "scaled",
    "vector",
    "wedge",
]

import gacalc.g2 as g2
import gacalc.g3 as g3
from gacalc.base import MultiVectorBase, with_basis_names
from gacalc.epixscene.bootstrap_live import scene_around
from gacalc.epixscene.frame_scene import (
    RED,
    PendingFigure,
    Point,
    angle_mark,
    arrow,
    note,
    patch,
    point,
    scene_3d,
)
from gacalc.epixscene.scene2d import BLUE, GREEN, PURPLE, PURPLE_FILL, epix
from gacalc.g2 import e_1, e_2

BLACK: epix.Color = epix.black()


def vectors(drawn: Sequence[tuple[MultiVectorBase, str, epix.Color]]) -> None:
    """Each vector as an arrow from the origin, labelled (LaTeX) in its own colour."""
    value: MultiVectorBase
    text: str
    color: epix.Color
    for value, text, color in drawn:
        arrow(head=point_of(value=value), color=color, text=f"${text}$")


def bivector(first: MultiVectorBase, second: MultiVectorBase, label: str) -> None:
    """The parallelogram of ``first`` and ``second``, filled and labelled at its
    centre: the picture of their wedge."""
    origin: Point = point(coordinates=[0] * len(list(first)))
    far: MultiVectorBase = first + second
    patch(
        corners=[
            origin,
            point_of(value=first),
            point_of(value=far),
            point_of(value=second),
        ],
        color=PURPLE_FILL,
    )
    note(at=point_of(value=0.5 * far), text=f"${label}$", color=PURPLE)


def angle(from_vector: MultiVectorBase, to_vector: MultiVectorBase) -> None:
    """The turn from one vector to the other, as a filled sector at the origin whose
    arc ends in an arrowhead at ``to_vector``."""
    angle_mark(
        first=point_of(value=from_vector),
        second=point_of(value=to_vector),
        turn=True,
    )


def vector(a: g2.Vector) -> PendingFigure:
    """``a`` as an arrow from the origin."""
    fig_1: PendingFigure
    with scene_around(points=[Point(x=-5, y=-5), Point(x=5, y=5)]) as fig_1:
        vectors(drawn=[(a, r"\vec{\mathbf{a}}", BLUE)])
    return fig_1


def scaled(b: g2.Vector) -> PendingFigure:
    """``b`` beside ``2 * b`` and ``-1 * b``."""
    fig_2: PendingFigure
    with scene_around(points=[Point(x=-5, y=-5), Point(x=5, y=5)]) as fig_2:
        vectors(
            drawn=[
                (2 * b, r"2 * \vec{\mathbf{b}}", GREEN),
                (b, r"\vec{\mathbf{b}}", BLUE),
                (-1 * b, r"-1 * \vec{\mathbf{b}}", RED),
            ]
        )
    return fig_2


def wedge(a: g2.Vector, b: g2.Vector) -> PendingFigure:
    """``a`` and ``b`` with their wedge, the parallelogram they span."""
    fig_3: PendingFigure
    with scene_around(points=[Point(x=-5, y=-5), Point(x=5, y=5)]) as fig_3:
        bivector(first=a, second=b, label=r"\vec{\mathbf{a}} \wedge \vec{\mathbf{b}}")
        vectors(drawn=[(a, r"\vec{\mathbf{a}}", BLUE), (b, r"\vec{\mathbf{b}}", GREEN)])
    return fig_3


def quarter_turn(rotated: g2.Vector) -> PendingFigure:
    """``e_1`` and ``rotated``, with the angle between them."""
    fig_4: PendingFigure
    with scene_around(points=[Point(x=-3, y=-3), Point(x=3, y=3)]) as fig_4:
        angle(from_vector=e_1, to_vector=rotated)
        vectors(
            drawn=[
                (e_1, with_basis_names(latex=r"\vec{\mathbf{e}}_1"), BLUE),
                (rotated, r"\mathrm{rotated}", GREEN),
            ]
        )
    return fig_4


def plane() -> PendingFigure:
    """The unit plane ``e_12`` as the square that ``e_1`` and ``e_2`` span."""
    fig_5: PendingFigure
    with scene_around(points=[Point(x=-3, y=-3), Point(x=3, y=3)]) as fig_5:
        bivector(
            first=e_1, second=e_2, label=with_basis_names(latex=r"\mathbf{e}_{12}")
        )
        vectors(
            drawn=[
                (e_1, with_basis_names(latex=r"\vec{\mathbf{e}}_1"), BLACK),
                (e_2, with_basis_names(latex=r"\vec{\mathbf{e}}_2"), BLACK),
            ]
        )
    return fig_5


def sandwich(
    w: g2.Vector, reverse_sandwich: g2.Vector, inverse_sandwich: g2.Vector
) -> PendingFigure:
    """``w``, its reverse sandwich ``R * w * reverse(R)`` and its inverse sandwich
    ``R * w * R^{-1}``, with the angle of the rotation."""
    fig_6: PendingFigure
    with scene_around(points=[Point(x=-3, y=-3), Point(x=3, y=3)]) as fig_6:
        angle(from_vector=w, to_vector=inverse_sandwich)
        vectors(
            drawn=[
                (w, r"\vec{\mathbf{w}}", BLUE),
                (reverse_sandwich, r"R * \vec{\mathbf{w}} * \tilde{R}", RED),
                (
                    inverse_sandwich,
                    r"R * \vec{\mathbf{w}} * R^{-1}",
                    GREEN,
                ),
            ]
        )
    return fig_6


def normal(u: g3.Vector, v: g3.Vector, dual: g3.Vector) -> PendingFigure:
    """The plane of ``u`` and ``v`` at a slant, and its dual, the normal arrow."""
    # a camera that sees the plane at a slant and its normal side-on
    fig_7: PendingFigure
    with scene_3d(
        lower_left=Point(x=-4, y=-5),
        upper_right=Point(x=13, y=14),
        scale_in=0.22,
        camera=Point(x=14, y=0, z=5),
    ) as fig_7:
        bivector(first=u, second=v, label=r"\vec{\mathbf{u}} \wedge \vec{\mathbf{v}}")
        vectors(
            drawn=[
                (u, r"\vec{\mathbf{u}}", BLUE),
                (v, r"\vec{\mathbf{v}}", GREEN),
                (dual, r"(\vec{\mathbf{u}} \wedge \vec{\mathbf{v}})^*", RED),
            ]
        )
    return fig_7
