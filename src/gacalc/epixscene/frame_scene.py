"""Shared ePiX helpers for the frame / QR notebooks (``frame-qr-2d`` / ``frame-qr-3d``).

The notebooks compute a ``gacalc.frame.Frame`` and draw it **live**: each figure cell
builds its scene inside ``epix.figure()`` and displays inline, with no prebuilt image.
That works because ``epix.figure()`` resets ePiX's global drawing state per figure
(github.com/billsix/epix-mirror,
``tasks/archive/2026/11/04/reset-global-state-between-figures.md``).

This module only draws: it takes plain coordinates (``list(v)`` of a gacalc vector is
its coefficient tuple), never gacalc objects, so the arithmetic stays visible in the
notebook. One colour per role, the same in every figure, and every label in its
vector's colour:

- the frame ``v_i``: blue; the orthogonal ``w_i``: green; the unit ``u_i``: purple;
- the target ``y`` and its remainders: red; the recovered coordinates ``x``: black.

CC0, like the other figure helpers.
"""

from __future__ import annotations

__all__ = [
    "BLUE",
    "CAMERA",
    "GRAY_FILL",
    "GRAY_EDGE",
    "GREEN",
    "LabelPos",
    "ORIGIN2",
    "ORIGIN3",
    "PLANE_FILL",
    "PLANE_GRID",
    "PURPLE",
    "PURPLE_FILL",
    "RED",
    "PendingFigure",
    "Point",
    "angle_mark",
    "equal_turns",
    "turn_mark",
    "arrow",
    "box_edges",
    "coordinate_grid",
    "dashed_arrow",
    "hidden_axes",
    "line",
    "note",
    "patch",
    "plane_grid",
    "point",
    "product_triangle",
    "product_triangle_corners",
    "right_angle",
    "scene_2d",
    "scene_3d",
]


import math
from collections.abc import Generator, Sequence
from contextlib import contextmanager

import epix
from epix import LabelPos, Point

from gacalc.base import Real
from gacalc.epixscene.scene2d import (
    BACKGROUND,
    BLUE,
    COORDINATE_GRID,
    GREEN,
    NO_LENGTH,
    PURPLE,
    PURPLE_FILL,
    UNIT_SCALE_IN,
    arc_radius,
    basis_vectors,
    grid,
    relative_grid,
)
from gacalc.epixscene.scene2d import unit_circle as draw_unit_circle
from gacalc.epixscene.scene3d import PendingFigure, basis_vectors3

RED: epix.Color = epix.rgb(r=0.75, g=0.0, b=0.0)
PLANE_FILL: epix.Color = epix.rgb(r=0.80, g=0.86, b=0.95)
# the grid lines drawn on a plane patch: the patch's blue, darker
PLANE_GRID: epix.Color = epix.rgb(r=0.55, g=0.64, b=0.80)
# the unit square/cube a map starts from; an explicit RGB, because a tint of black
# fills dark in the eepic output
GRAY_FILL: epix.Color = epix.rgb(r=0.88, g=0.88, b=0.88)
# the edges of the unit cube a 3D map starts from
GRAY_EDGE: epix.Color = epix.black(intensity=0.55)
_BLACK: epix.Color = epix.black()  # hoisted out of a default arg (ruff B008)
_LABEL_OFFSET: Point = Point(x=6, y=4)
_NO_OFFSET: Point = Point(x=0, y=0)
ORIGIN2: Point = Point(x=0, y=0)
ORIGIN3: Point = Point(x=0, y=0, z=0)
_E1: Point = Point(x=1, y=0, z=0)
_E2: Point = Point(x=0, y=1, z=0)
# One camera for every 3D figure in the notebook, so a reader can follow the remainder
# from step to step. From here the x and y axes project well apart (about 60 degrees),
# so the plane of v_1, v_2 reads as a plane rather than a sliver.
CAMERA: Point = Point(x=5.0, y=-10.0, z=7.0)
SCALE_3D_IN: float = 0.75  # inches per projected unit in a 3D figure
# the heads of the three light axis arrows of a 3D figure
_AXIS_HEADS_3D: tuple[Point, Point, Point] = (
    Point(x=4.8, y=0, z=0),
    Point(x=0, y=3.8, z=0),
    Point(x=0, y=0, z=3.0),
)


def point(coordinates: Sequence[Real]) -> Point:
    """An ePiX point from a gacalc vector's coefficients (2 or 3 of them)."""
    floats: list[float] = [float(c) for c in coordinates]
    match floats:
        case [x, y]:
            return Point(x=x, y=y)
        case [x, y, z]:
            return Point(x=x, y=y, z=z)
        case _:
            raise ValueError(f"expected 2 or 3 coordinates, got {len(floats)}")


@contextmanager
def scene_2d(
    lower_left: Point,
    upper_right: Point,
    basis: bool = True,
    ruled: bool = True,
    unit_circle: bool = False,
    relative_along: Point | None = None,
    relative_across: Point | None = None,
) -> Generator[PendingFigure]:
    """A 2D figure with light, unlabelled axes and the labelled basis vectors, at the
    book's 2D scale.

    The axes carry no ``x``/``y`` labels: the basis vectors name the directions (and
    in these notebooks ``x`` and ``y`` name vectors). Pass ``basis=False`` for a
    figure that draws the basis vectors itself.

    The box is ruled with the whole-step coordinate grid; pass ``ruled=False`` for a
    figure whose subject is a grid or number line of its own. ``unit_circle=True``
    draws the unit circle, for a figure that compares a length with 1 or turns a
    vector. Pass ``relative_along`` (and ``relative_across``, for a frame) to rule the
    relative graph paper that vector implies over the standard one
    (``scene2d.relative_grid``)."""
    if unit_circle:
        # widen the box to hold the whole circle
        lower_left = Point(x=min(lower_left.x1(), -1.15), y=min(lower_left.x2(), -1.15))
        upper_right = Point(
            x=max(upper_right.x1(), 1.15),
            y=max(upper_right.x2(), 1.15),
        )
    width: float = upper_right.x1() - lower_left.x1()
    height: float = upper_right.x2() - lower_left.x2()
    size: str = f"{width * UNIT_SCALE_IN:.2f}x{height * UNIT_SCALE_IN:.2f}in"
    fig: PendingFigure
    with epix.figure(
        lower_left=lower_left,
        upper_right=upper_right,
        size=size,
        background=BACKGROUND,
    ) as fig:
        epix.font_size(size="large")
        if ruled:
            grid(lower_left=lower_left, upper_right=upper_right, color=COORDINATE_GRID)
        if relative_along is not None:
            relative_grid(
                lower_left=lower_left,
                upper_right=upper_right,
                along=relative_along,
                across=relative_across,
            )
        if unit_circle:
            draw_unit_circle()
        epix.pen(color=epix.black(intensity=0.5), width=0.8)
        epix.arrow(
            tail=Point(x=lower_left.x1() + 0.2, y=0),
            head=Point(x=upper_right.x1() - 0.15, y=0),
            scale=0.6,
        )
        epix.arrow(
            tail=Point(x=0, y=lower_left.x2() + 0.15),
            head=Point(x=0, y=upper_right.x2() - 0.1),
            scale=0.6,
        )
        yield fig
        # after the figure's own drawing, so a filled patch cannot hide them
        if basis:
            basis_vectors()


@contextmanager
def scene_3d(
    lower_left: Point,
    upper_right: Point,
    scale_in: float = SCALE_3D_IN,
    basis: bool = True,
    camera: Point = CAMERA,
) -> Generator[PendingFigure]:
    """A 3D figure seen from ``camera`` (by default :data:`CAMERA`), with light,
    unlabelled axes and the labelled basis vectors (as in :func:`scene_2d`, ``x`` and
    ``y`` name vectors here). Pass ``basis=False`` for a figure that draws the basis
    vectors itself.

    ``scale_in`` is inches per projected unit; the 3D frames are larger than the
    book's other 3D figures, so the default is smaller than
    ``gacalc.epixscene.scene3d``'s."""
    width: float = upper_right.x1() - lower_left.x1()
    height: float = upper_right.x2() - lower_left.x2()
    size: str = f"{width * scale_in:.2f}x{height * scale_in:.2f}in"
    fig: PendingFigure
    with epix.figure(
        lower_left=lower_left,
        upper_right=upper_right,
        size=size,
        background=BACKGROUND,
    ) as fig:
        epix.font_size(size="large")
        epix.camera.at(at=camera)
        epix.pen(color=epix.black(intensity=0.5), width=0.8)
        axis: Point
        for axis in _AXIS_HEADS_3D:
            epix.arrow(tail=ORIGIN3, head=axis, scale=0.6)
        yield fig
        # after the figure's own drawing, so a filled patch cannot hide them
        if basis:
            basis_vectors3()


def arrow(
    head: Point,
    tail: Point = ORIGIN2,
    color: epix.Color = _BLACK,
    text: str = "",
    offset: Point = _LABEL_OFFSET,
    align: epix.LabelPos = epix.LabelPos.r,
    width: float = 1.6,
) -> None:
    """A solid arrow ``tail`` -> ``head`` (from the origin by default), labelled in its
    own colour. Works in 2D and 3D: an ePiX point always has a third coordinate, so
    the 2D origin is the 3D one."""
    epix.pen(color=color, width=width)
    epix.arrow(tail=tail, head=head, scale=0.7)
    if text:
        epix.label_color(color=color)
        epix.label(at=head, offset=offset, text=text, align=align)
        epix.label_color(color=epix.black())


def dashed_arrow(
    tail: Point,
    head: Point,
    color: epix.Color = _BLACK,
    text: str = "",
    offset: Point = _LABEL_OFFSET,
    align: epix.LabelPos = epix.LabelPos.r,
) -> None:
    """A dashed arrow ``tail`` -> ``head``: a translated copy, or a drop to a line."""
    epix.dashed()
    arrow(
        head=head,
        tail=tail,
        color=color,
        text=text,
        offset=offset,
        align=align,
        width=1.1,
    )
    epix.line_style(style="-")  # back to solid for whatever draws next


def line(
    tail: Point,
    head: Point,
    color: epix.Color = _BLACK,
    width: float = 0.8,
) -> None:
    """A plain line ``tail`` -> ``head``, no arrowhead: graph-paper lines, edges."""
    epix.pen(color=color, width=width)
    epix.line(tail=tail, head=head)


def note(
    at: Point,
    text: str,
    color: epix.Color = _BLACK,
    offset: Point = _NO_OFFSET,
    align: epix.LabelPos = epix.LabelPos.c,
) -> None:
    """A label at any point (a length beside a dashed line, an equation over the
    scene), in the colour of what it describes."""
    epix.label_color(color=color)
    epix.label(at=at, offset=offset, text=text, align=align)
    epix.label_color(color=epix.black())


def patch(corners: Sequence[Point], color: epix.Color = PLANE_FILL) -> None:
    """A light-filled polygon (a parallelogram, a box face, a plane patch)."""
    epix.pen(color=epix.black(intensity=0.6), width=0.5)
    epix.fill(color=color)
    epix.Path(data=list(corners), closed=True, filled=True).draw()
    epix.nofill()


def plane_grid(a: Point, b: Point, extent: int = 2) -> None:
    """The plane of ``a`` and ``b`` as a filled parallelogram reaching ``extent`` steps
    of each vector either side of the origin, ruled with the plane's own graph paper:
    a line at every whole step of ``a`` and of ``b``, the two through the origin
    heavier. A point of the plane is then read off as so many ``a`` plus so many
    ``b``."""
    patch(
        corners=[
            -extent * a - extent * b,
            extent * a - extent * b,
            extent * a + extent * b,
            extent * b - extent * a,
        ]
    )
    step: int
    for step in range(-extent, extent + 1):
        epix.pen(color=PLANE_GRID, width=1.0 if step == 0 else 0.5)
        epix.line(tail=step * a - extent * b, head=step * a + extent * b)
        epix.line(tail=step * b - extent * a, head=step * b + extent * a)


def coordinate_grid(
    a: Point = _E1,
    b: Point = _E2,
    low: int = -1,
    high: int = 3,
) -> None:
    """The graph paper of a coordinate plane, lines only: the plane of the basis vectors
    ``a`` and ``b`` (the floor, ``e_1`` and ``e_2``, by default), a line at every whole
    step from ``low`` to ``high`` along each. Drawn first, under the figure's own
    vectors, it shows where the floor is and lets a coordinate be counted off; it has
    no fill, so it hides nothing and does not compete with a shaded plane."""
    epix.line_style(style="-")
    step: int
    for step in range(low, high + 1):
        epix.pen(color=PLANE_GRID, width=0.9 if step == 0 else 0.4)
        epix.line(tail=step * a + low * b, head=step * a + high * b)
        epix.line(tail=step * b + low * a, head=step * b + high * a)


def hidden_axes() -> None:
    """The three axes of :func:`scene_3d` again, dashed. Drawn after a filled patch, it
    shows the stretch of each axis the patch covers, as if seen through it; over the
    stretch that was never covered, the dashes fall on the solid line and change
    nothing."""
    epix.dashed()
    epix.pen(color=epix.black(intensity=0.5), width=0.6)
    axis: Point
    for axis in _AXIS_HEADS_3D:
        epix.line(tail=ORIGIN3, head=axis)
    epix.line_style(style="-")  # back to solid for whatever draws next


def angle_mark(
    first: Point,
    second: Point,
    text: str = "",
    radius: float | None = None,
    turn: bool = False,
    corner: Point = ORIGIN3,
    label_at: float = 0.6,
) -> None:
    """The angle from the direction ``first`` to the direction ``second``, as a purple
    filled sector at ``corner`` in the plane of the two, labelled ``text`` in purple.
    2D or 3D.

    With ``turn=True`` the arc ends in an arrowhead at ``second``: the sense of the
    turn from the first vector to the second, which is the orientation of their wedge.
    ``radius`` defaults to :func:`~gacalc.epixscene.scene2d.arc_radius` of the shorter
    of the two vectors: 1, or ``0.8 *`` the shorter one when that is less;
    ``label_at`` places the label along the bisector, as a fraction of the radius
    (more than 1 puts it outside a narrow sector). Nothing is drawn when a direction
    has no length, or when the two lie along one line (no angle, or a half turn,
    whose side cannot be told)."""
    if first.norm() < NO_LENGTH or second.norm() < NO_LENGTH:
        return
    if radius is None:
        radius = arc_radius(shorter_side=min(first.norm(), second.norm()))
    along: Point = (1 / first.norm()) * first
    # how far ``second`` reaches along ``first``, and what is left of it across
    reach: float = (
        second.x1() * along.x1() + second.x2() * along.x2() + second.x3() * along.x3()
    )
    across_raw: Point = second - reach * along
    if across_raw.norm() < NO_LENGTH:
        return
    across: Point = (1 / across_raw.norm()) * across_raw
    angle: float = math.atan2(across_raw.norm(), reach)
    steps: int = 24
    arc: list[Point] = [
        corner
        + (radius * math.cos(angle * i / steps)) * along
        + (radius * math.sin(angle * i / steps)) * across
        for i in range(steps + 1)
    ]
    epix.fill(color=PURPLE_FILL)
    epix.pen(color=PURPLE_FILL, width=0.3)
    epix.Path(data=[corner, *arc], closed=True, filled=True).draw()
    epix.nofill()
    epix.pen(color=PURPLE, width=1.1 if turn else 0.8)
    epix.Path(data=arc, closed=False, filled=False).draw()
    if turn:
        epix.arrow(tail=arc[-4], head=arc[-1], scale=0.6)
    if text:
        note(
            at=corner
            + (label_at * radius * math.cos(angle / 2)) * along
            + (label_at * radius * math.sin(angle / 2)) * across,
            text=text,
            color=PURPLE,
        )


def turn_mark(
    start: Point,
    angle: float,
    text: str = "",
    radius: float = 0.7,
    label_at: float = 0.6,
) -> None:
    """The turn by ``angle`` radians (counterclockwise when positive) that starts at
    the direction ``start``, as a purple filled sector at the origin whose arc ends in
    an arrowhead, labelled ``text``. 2D. Unlike :func:`angle_mark` it follows the
    sense of the turn and can pass a half turn. A turn by no angle draws nothing."""
    if abs(angle) < 1e-9:
        return
    start_angle: float = math.atan2(start.x2(), start.x1())
    steps: int = 24
    arc: list[Point] = [
        Point(
            x=radius * math.cos(start_angle + angle * i / steps),
            y=radius * math.sin(start_angle + angle * i / steps),
        )
        for i in range(steps + 1)
    ]
    epix.fill(color=PURPLE_FILL)
    epix.pen(color=PURPLE_FILL, width=0.3)
    epix.Path(data=[ORIGIN2, *arc], closed=True, filled=True).draw()
    epix.nofill()
    epix.pen(color=PURPLE, width=1.1)
    epix.Path(data=arc, closed=False, filled=False).draw()
    epix.arrow(tail=arc[-4], head=arc[-1], scale=0.6)
    if text:
        note(
            at=Point(
                x=label_at * radius * math.cos(start_angle + angle / 2),
                y=label_at * radius * math.sin(start_angle + angle / 2),
            ),
            text=text,
            color=PURPLE,
        )


def equal_turns(
    pairs: Sequence[tuple[Point, Point]],
    text: str = "",
    radius: float = 0.7,
    step: float = 0.35,
) -> None:
    """One :func:`turn_mark` per pair, from the pair's first direction to its second,
    all labelled ``text``: the figure's way of saying that the turns are by the same
    angle. Each mark is ``step`` larger than the one before, so that two that overlap
    are both seen; pass ``step=0`` for marks that sit side by side. 2D."""
    index: int
    for index in range(len(pairs) - 1, -1, -1):
        first: Point = pairs[index][0]
        second: Point = pairs[index][1]
        turn_mark(
            start=first,
            angle=math.atan2(
                first.x1() * second.x2() - first.x2() * second.x1(),
                first.x1() * second.x1() + first.x2() * second.x2(),
            ),
            text=text,
            radius=radius + step * index,
            # a larger mark's label goes in the ring outside the mark before it
            label_at=(
                1 - step / (2 * (radius + step * index))
                if index > 0 and step > 0
                else 0.6
            ),
        )


def product_triangle_corners(first: Point, second: Point) -> tuple[Point, Point]:
    """The two far corners of :func:`product_triangle`, for sizing a scene: the foot
    of the right angle and the tip of the hypotenuse.

    Raises ``ValueError`` when the triangle has a side of no length: a vector is
    zero, or the two are parallel or perpendicular."""
    if first.norm() < NO_LENGTH or second.norm() < NO_LENGTH:
        raise ValueError(
            "the product triangle needs two vectors that are not zero; change the "
            "plot values"
        )
    along: Point = (1 / first.norm()) * first
    reach: float = (
        second.x1() * along.x1() + second.x2() * along.x2() + second.x3() * along.x3()
    )
    foot: Point = (first.norm() * reach) * along
    tip: Point = first.norm() * second
    if foot.norm() < NO_LENGTH or (tip - foot).norm() < NO_LENGTH:
        raise ValueError(
            "the product triangle has a leg of no length when the two vectors are "
            "parallel or perpendicular; change the plot values"
        )
    return foot, tip


def _label_side(direction: Point) -> epix.LabelPos:
    """The label alignment that puts a label on the side ``direction`` points to."""
    vertical: str = "t" if direction.x2() >= 0 else "b"
    horizontal: str = "r" if direction.x1() >= 0 else "l"
    return epix.LabelPos[vertical + horizontal]


def product_triangle(
    first: Point,
    second: Point,
    dot_leg: bool = True,
    wedge_leg: bool = True,
) -> None:
    """The right triangle of the geometric product of two plane vectors, the triangle
    of ``second`` over ``first`` scaled by the length of ``first``.

    Its leg along ``first`` has length :math:`|a| |b| \\cos\\theta`, the dot product
    (green); its other leg has length :math:`|a| |b| \\sin\\theta`, the magnitude of
    the wedge (blue); its hypotenuse has length :math:`|a| |b|`, the magnitude of the
    product (purple). So the Pythagorean theorem on it reads
    :math:`(a \\cdot b)^2 + |a \\wedge b|^2 = |a|^2 |b|^2`.

    ``dot_leg=False`` or ``wedge_leg=False`` draws that leg thin and gray, for a page
    about the other one. Both vectors, the angle and the right angle are drawn too."""
    foot: Point
    tip: Point
    foot, tip = product_triangle_corners(first=first, second=second)
    along: Point = (1 / first.norm()) * first
    across: Point = (1 / (tip - foot).norm()) * (tip - foot)
    hypotenuse: Point = (1 / tip.norm()) * tip
    # the side of the hypotenuse away from the triangle
    lean: float = across.x1() * hypotenuse.x1() + across.x2() * hypotenuse.x2()
    outward_raw: Point = across - lean * hypotenuse
    outward: Point = (1 / outward_raw.norm()) * outward_raw
    dot_color: epix.Color = GREEN if dot_leg else GRAY_EDGE
    wedge_color: epix.Color = BLUE if wedge_leg else GRAY_EDGE
    angle_mark(first=first, second=second, text=r"$\theta$", turn=wedge_leg)
    epix.pen(color=PURPLE, width=1.6)
    epix.line(tail=ORIGIN2, head=tip)
    epix.pen(color=dot_color, width=3.2 if dot_leg else 1.0)
    epix.line(tail=ORIGIN2, head=foot)
    epix.pen(color=wedge_color, width=3.2 if wedge_leg else 1.0)
    epix.line(tail=foot, head=tip)
    right_angle(corner=foot, toward_a=-1 * along, toward_b=across)
    # the label of ``first`` sits back from its tip, clear of the right-angle square
    arrow(
        head=first,
        text=r"$\vec{\mathbf{a}}$",
        offset=8 * across - 18 * along,
        align=_label_side(direction=across - along),
    )
    arrow(
        head=second,
        text=r"$\vec{\mathbf{b}}$",
        offset=-8 * outward,
        align=_label_side(direction=-1 * outward),
    )
    note(
        at=0.5 * foot,
        text=r"$|\vec{\mathbf{a}}| * |\vec{\mathbf{b}}| * \cos(\theta)$",
        color=dot_color,
        offset=-10 * across,
        align=_label_side(direction=-1 * across),
    )
    note(
        at=0.5 * (foot + tip),
        text=r"$|\vec{\mathbf{a}}| * |\vec{\mathbf{b}}| * \sin(\theta)$",
        color=wedge_color,
        offset=10 * along,
        align=_label_side(direction=along),
    )
    note(
        at=0.6 * tip,
        text=r"$|\vec{\mathbf{a}}| * |\vec{\mathbf{b}}|$",
        color=PURPLE,
        offset=10 * outward,
        align=_label_side(direction=outward),
    )


def right_angle(
    corner: Point,
    toward_a: Point,
    toward_b: Point,
    size: float = 0.18,
) -> None:
    """A right-angle square at ``corner`` with legs along the directions ``toward_a``
    and ``toward_b`` (which must be perpendicular). 2D or 3D. A direction of no
    length has no right angle to mark, so nothing is drawn."""
    if toward_a.norm() < NO_LENGTH or toward_b.norm() < NO_LENGTH:
        return
    unit_a: Point = (size / toward_a.norm()) * toward_a
    unit_b: Point = (size / toward_b.norm()) * toward_b
    epix.pen(color=epix.black(), width=0.8)
    epix.line(tail=corner + unit_a, head=corner + unit_a + unit_b)
    epix.line(tail=corner + unit_a + unit_b, head=corner + unit_b)


def box_edges(
    a: Point,
    b: Point,
    c: Point,
    color: epix.Color = _BLACK,
    width: float = 0.9,
) -> None:
    """The 12 edges of the parallelepiped spanned by ``a``, ``b`` and ``c`` (a unit
    cube when they are the basis vectors)."""
    epix.pen(color=color, width=width)
    edge: Point
    first: Point
    second: Point
    corner: Point
    # each edge direction starts from the four corners the other two directions span
    for edge, first, second in ((a, b, c), (b, a, c), (c, a, b)):
        for corner in (ORIGIN3, first, second, first + second):
            epix.line(tail=corner, head=corner + edge)
