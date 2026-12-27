"""Shared 3D scene helpers for the book's projection-in-3D figures (``proj3d_*``).

ePiX projects 3D through a camera, so a figure sets the camera once and draws 3D points
(``Point(x=, y=, z=)``); these helpers give the whole section one camera, one vector
:math:`\\vec{a}`, a light-filled coordinate-plane patch per plane, 3D axes, a 3D vector,
and a right-angle marker in space. The coordinate planes are named the book's way ---
``e_12`` (the xy-plane), ``e_23`` (yz) and ``e_31`` (zx). CC0, like the hand-drawn SVGs
these replace.
"""

from __future__ import annotations

__all__: list[str] = [
    "CAMERA",
    "FRAME_LOWER_LEFT",
    "FRAME_UPPER_RIGHT",
    "AX",
    "AY",
    "AZ",
    "A",
    "ORIGIN3",
    "BLUE",
    "GREEN",
    "PendingFigure",
    "Point",
    "epix",
    "frame_scene",
    "axes3",
    "basis_vectors3",
    "plane3",
    "vector3",
    "project_onto",
    "right_angle_3d",
]


import math
from collections.abc import Generator
from contextlib import contextmanager

import epix
from epix import Point
from epix.figure import _Pending as PendingFigure

from gacalc.base import with_basis_names
from gacalc.epixscene.scene2d import AXIS_LINE, BASIS, BLUE, GREEN

CAMERA: Point = Point(x=9.0, y=-6.0, z=5.0)  # a +x, -y, +z view: x forward-right, z up
FRAME_LOWER_LEFT: Point = Point(x=-1.3, y=-1.1)
FRAME_UPPER_RIGHT: Point = Point(x=2.1, y=2.3)
UNIT_SCALE_IN: float = 1.25  # inches per projected unit, kept equal on both axes

AX: float = 1.0  # the one vector a the whole section uses
AY: float = 0.7
AZ: float = 0.9
A: Point = Point(x=AX, y=AY, z=AZ)

ORIGIN3: Point = Point(x=0.0, y=0.0, z=0.0)
_AXIS_X: Point = Point(x=1.8, y=0.0, z=0.0)
_AXIS_Y: Point = Point(x=0.0, y=1.8, z=0.0)
_AXIS_Z: Point = Point(x=0.0, y=0.0, z=1.5)
# the square patch each plane is drawn as, in its own two coordinates
_PATCH_LOW: float = -0.3
_PATCH_HIGH: float = 1.6
_PLANE_FILL: epix.Color = epix.rgb(r=0.80, g=0.86, b=0.95)
# the grid lines drawn on a plane patch: the patch's blue, darker
_PLANE_GRID: epix.Color = epix.rgb(r=0.55, g=0.64, b=0.80)
_BLACK: epix.Color = epix.black()  # hoisted out of a default arg (ruff B008)
_VEC3_LABEL_OFFSET: Point = Point(x=5, y=4)


@contextmanager
def frame_scene(
    camera: Point = CAMERA,
    lower_left: Point = FRAME_LOWER_LEFT,
    upper_right: Point = FRAME_UPPER_RIGHT,
) -> Generator[PendingFigure]:
    """``epix.figure`` with the 3D camera set. The body draws the plane patch first (so
    it sits behind), then calls ``axes3()``, then the vectors."""
    width: float = upper_right.x1() - lower_left.x1()
    height: float = upper_right.x2() - lower_left.x2()
    size: str = f"{width * UNIT_SCALE_IN:.2f}x{height * UNIT_SCALE_IN:.2f}in"
    fig: PendingFigure
    with epix.figure(lower_left=lower_left, upper_right=upper_right, size=size) as fig:
        epix.font_size(size="large")
        epix.camera.at(at=camera)
        yield fig


def basis_vectors3() -> None:
    r"""The unit basis vectors :math:`\vec{\mathbf{e}}_1`, :math:`\vec{\mathbf{e}}_2`,
    :math:`\vec{\mathbf{e}}_3` as arrows from the origin, labelled, with a small square
    marking the right angle between each pair (the 3D
    :func:`gacalc.epixscene.scene2d.basis_vectors`)."""
    epix.line_style(style="-")  # solid, whatever the figure left set
    epix.nofill()
    epix.pen(color=BASIS, width=1.4)
    head: Point
    for head in (
        Point(x=1, y=0, z=0),
        Point(x=0, y=1, z=0),
        Point(x=0, y=0, z=1),
    ):
        epix.arrow(tail=ORIGIN3, head=head, scale=0.6)
    # the right-angle square between each pair of them
    epix.pen(color=BASIS, width=0.8)
    side: float = 0.18
    first: Point
    second: Point
    for first, second in (
        (Point(x=side, y=0, z=0), Point(x=0, y=side, z=0)),
        (Point(x=0, y=side, z=0), Point(x=0, y=0, z=side)),
        (Point(x=side, y=0, z=0), Point(x=0, y=0, z=side)),
    ):
        epix.line(tail=first, head=first + second)
        epix.line(tail=first + second, head=second)
    epix.label_color(color=BASIS)
    epix.label(
        at=Point(x=1, y=0, z=0),
        offset=Point(x=-4, y=-6),
        text=with_basis_names(latex=r"$\vec{\mathbf{e}}_1$"),
        align=epix.LabelPos.bl,
    )
    epix.label(
        at=Point(x=0, y=1, z=0),
        offset=Point(x=4, y=-4),
        text=with_basis_names(latex=r"$\vec{\mathbf{e}}_2$"),
        align=epix.LabelPos.br,
    )
    epix.label(
        at=Point(x=0, y=0, z=1),
        offset=Point(x=-5, y=0),
        text=with_basis_names(latex=r"$\vec{\mathbf{e}}_3$"),
        align=epix.LabelPos.l,
    )
    epix.label_color(color=epix.black())


def axes3() -> None:
    """The three axes as light, unlabelled lines from the origin, and the labelled
    basis vectors (:func:`basis_vectors3`), which name the directions."""
    epix.pen(color=AXIS_LINE, width=0.8)
    epix.line(tail=ORIGIN3, head=_AXIS_X)
    epix.line(tail=ORIGIN3, head=_AXIS_Y)
    epix.line(tail=ORIGIN3, head=_AXIS_Z)
    basis_vectors3()


def plane3(plane: str, faint: bool = False) -> None:
    """A light-filled square patch of the named plane (``e_12``/``e_23``/``e_31``),
    ruled with a line at every whole step.

    ``faint=True`` draws it lighter and unruled, for the overview showing all three at
    once."""
    lo: float = _PATCH_LOW
    hi: float = _PATCH_HIGH
    if plane == "e_12":  # the xy-plane, z = 0
        corners: list[Point] = [
            Point(x=lo, y=lo, z=0.0),
            Point(x=hi, y=lo, z=0.0),
            Point(x=hi, y=hi, z=0.0),
            Point(x=lo, y=hi, z=0.0),
        ]
    elif plane == "e_23":  # the yz-plane, x = 0
        corners = [
            Point(x=0.0, y=lo, z=lo),
            Point(x=0.0, y=hi, z=lo),
            Point(x=0.0, y=hi, z=hi),
            Point(x=0.0, y=lo, z=hi),
        ]
    elif plane == "e_31":  # the zx-plane, y = 0
        corners = [
            Point(x=lo, y=0.0, z=lo),
            Point(x=hi, y=0.0, z=lo),
            Point(x=hi, y=0.0, z=hi),
            Point(x=lo, y=0.0, z=hi),
        ]
    else:
        raise ValueError(f"unknown plane {plane!r}: expected e_12, e_23 or e_31")
    intensity: float = 0.25 if faint else 0.5
    epix.pen(color=epix.black(intensity=intensity), width=0.5)
    fill: epix.Color = epix.rgb(r=0.90, g=0.93, b=0.97) if faint else _PLANE_FILL
    epix.fill(color=fill)
    epix.Path(data=corners, closed=True, filled=True).draw()
    epix.nofill()
    if not faint:
        # the plane's graph paper: a line at every whole step, heavier at the origin
        step: int
        for step in range(math.ceil(lo), math.floor(hi) + 1):
            part: float = (step - lo) / (hi - lo)
            epix.pen(color=_PLANE_GRID, width=0.9 if step == 0 else 0.4)
            epix.line(
                tail=corners[0] + part * (corners[1] - corners[0]),
                head=corners[3] + part * (corners[2] - corners[3]),
            )
            epix.line(
                tail=corners[0] + part * (corners[3] - corners[0]),
                head=corners[1] + part * (corners[2] - corners[1]),
            )


def project_onto(plane: str) -> Point:
    """The projection of :data:`A` onto the named plane (drop the third axis)."""
    if plane == "e_12":
        return Point(x=AX, y=AY, z=0.0)
    if plane == "e_23":
        return Point(x=0.0, y=AY, z=AZ)
    if plane == "e_31":
        return Point(x=AX, y=0.0, z=AZ)
    raise ValueError(f"unknown plane {plane!r}: expected e_12, e_23 or e_31")


def vector3(
    head: Point,
    color: epix.Color = _BLACK,
    width: float = 1.8,
    text: str = "",
    offset: Point = _VEC3_LABEL_OFFSET,
    align: epix.LabelPos = epix.LabelPos.l,
) -> None:
    """A 3D arrow from the origin to ``head``, with an optional label."""
    epix.pen(color=color, width=width)
    epix.arrow(tail=ORIGIN3, head=head, scale=0.7)
    if text:
        epix.label_color(color=color)
        epix.label(at=head, offset=offset, text=text, align=align)
        epix.label_color(color=epix.black())


def right_angle_3d(
    corner: Point,
    toward_a: Point,
    toward_b: Point,
    size: float = 0.14,
) -> None:
    """A right-angle square at ``corner``, its two (perpendicular) legs along the
    directions ``toward_a`` and ``toward_b``, scaled to ``size``."""
    unit_a: Point = (size / toward_a.norm()) * toward_a
    unit_b: Point = (size / toward_b.norm()) * toward_b
    corner_a: Point = corner + unit_a
    corner_b: Point = corner + unit_b
    corner_ab: Point = corner + unit_a + unit_b
    epix.pen(color=epix.black(), width=0.9)
    epix.line(tail=corner_a, head=corner_ab)
    epix.line(tail=corner_ab, head=corner_b)
