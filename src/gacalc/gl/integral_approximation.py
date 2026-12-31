# Copyright (c) 2025-2026 William Emerison Six
# SPDX-License-Identifier: LGPL-2.1-only
#
# This library is free software; you can redistribute it and/or modify
# it under the terms of the GNU Lesser General Public License, version
# 2.1, as published by the Free Software Foundation.
#
# This library is distributed in the hope that it will be useful, but
# WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the GNU
# Lesser General Public License (the LICENSE file in this repository)
# for more details.

"""Rectangle approximation of an integral, as a layer on the 2D grapher.

The numbers are plain functions that need no window: :func:`rectangle_terms`
cuts ``[a, b]`` into ``n`` equal parts and gives one :class:`RectangleTerm` per
part (where the height is read, the width, the height, the area), and
:func:`rectangle_sum` adds the areas.  The two builders turn the same terms into
vertex arrays, so what a table lists is what a plot draws.

:func:`layer` makes the :class:`gacalc.gl.grapher2d.Layer` that draws them under
a plotted function.  A runner adds it to the grapher::

    grapher2d.run(FUNCTIONS, layers=[integral_approximation.layer()])

The window, the view, panning and zooming are the grapher's own.
"""

import dataclasses
import math
import typing

import numpy as np
import OpenGL.GL as GL

from gacalc.gl import grapher2d


def partition(lo: float, hi: float, n: int) -> tuple[float, ...]:
    """The ``n + 1`` equally spaced edges from ``lo`` to ``hi``.

    >>> partition(0.0, 1.0, 4)
    (0.0, 0.25, 0.5, 0.75, 1.0)
    """
    step: float = (hi - lo) / n
    return tuple(lo + i * step for i in range(n + 1))


@dataclasses.dataclass(frozen=True)
class RectangleTerm:
    """One rectangle of the approximation: one term of the sum."""

    start: float  # the edge of the part nearer a
    sample_x: float  # start + fraction * width: where the height is read
    width: float  # dx, the same for every term; negative when b < a
    height: float  # f(sample_x); NaN where f has no value
    area: float  # height * width


def rectangle_terms(
    fn: typing.Callable[[float], float],
    a: float,
    b: float,
    n: int,
    fraction: float,
) -> tuple[RectangleTerm, ...]:
    """The ``n`` rectangles approximating the integral of ``fn`` from ``a`` to ``b``.

    ``fraction`` says where in each part the height is read: ``0`` at the edge
    nearer ``a`` (the left endpoint when ``a < b``), ``1/2`` at the midpoint, ``1``
    at the far edge.

    For ``f(x) = x`` on ``[0, 1]`` in 4 parts, read at the left endpoints:

    >>> f: typing.Callable[[float], float] = lambda x: x
    >>> terms: tuple[RectangleTerm, ...] = rectangle_terms(f, 0.0, 1.0, 4, 0.0)
    >>> [term.sample_x for term in terms]
    [0.0, 0.25, 0.5, 0.75]
    >>> [term.width for term in terms]
    [0.25, 0.25, 0.25, 0.25]
    >>> [term.area for term in terms]
    [0.0, 0.0625, 0.125, 0.1875]

    Where the function has no value the height and the area are NaN:

    >>> rectangle_terms(lambda x: 1.0 / x, 0.0, 1.0, 2, 0.0)[0].height
    nan

    Raises:
        ValueError: if ``n`` is less than 1.
    """
    if n < 1:
        raise ValueError(f"rectangle_terms needs at least one part, got n = {n}")
    edges: tuple[float, ...] = partition(a, b, n)
    width: float = (b - a) / n
    terms: list[RectangleTerm] = []
    start: float
    for start in edges[:-1]:
        sample_x: float = start + fraction * width
        height: float = grapher2d.value_or_nan(fn, sample_x)
        terms.append(
            RectangleTerm(
                start=start,
                sample_x=sample_x,
                width=width,
                height=height,
                area=height * width,
            ),
        )
    return tuple(terms)


def rectangle_sum(terms: typing.Sequence[RectangleTerm]) -> float:
    """The sum of the rectangles' areas: the approximation of the integral.

    For ``f(x) = x`` on ``[0, 1]`` in 4 parts the integral is ``1/2``; the left
    endpoints give less, the right endpoints more, and the midpoints exactly it:

    >>> f: typing.Callable[[float], float] = lambda x: x
    >>> rectangle_sum(rectangle_terms(f, 0.0, 1.0, 4, 0.0))
    0.375
    >>> rectangle_sum(rectangle_terms(f, 0.0, 1.0, 4, 0.5))
    0.5
    >>> rectangle_sum(rectangle_terms(f, 0.0, 1.0, 4, 1.0))
    0.625

    From ``b`` back to ``a`` every width is negative, and so is the sum:

    >>> rectangle_sum(rectangle_terms(f, 1.0, 0.0, 4, 1.0))
    -0.375

    One term without a value leaves the sum without one:

    >>> rectangle_sum(rectangle_terms(lambda x: 1.0 / x, 0.0, 1.0, 2, 0.0))
    nan
    """
    return math.fsum(term.area for term in terms)


def _corners(term: RectangleTerm) -> tuple[float, float, float, float]:
    """``(x_lo, x_hi, y_lo, y_hi)`` of a term's rectangle, whichever way it runs."""
    end: float = term.start + term.width
    return (
        min(term.start, end),
        max(term.start, end),
        min(0.0, term.height),
        max(0.0, term.height),
    )


def build_rectangle_fill(terms: typing.Sequence[RectangleTerm]) -> np.ndarray:
    """The rectangles as filled triangles (GL_TRIANGLES, counter-clockwise), in
    plot coordinates at ``z = 0``: two triangles, 6 vertices, per rectangle.  A
    term whose height is NaN has no rectangle.

    >>> f: typing.Callable[[float], float] = lambda x: x
    >>> four: tuple[RectangleTerm, ...] = rectangle_terms(f, 0.0, 1.0, 4, 0.5)
    >>> build_rectangle_fill(four).reshape(-1, 3).shape
    (24, 3)
    >>> one: np.ndarray = build_rectangle_fill(rectangle_terms(f, 0.0, 2.0, 1, 0.5))
    >>> one.reshape(-1, 3).tolist()[:3]
    [[0.0, 0.0, 0.0], [2.0, 0.0, 0.0], [2.0, 1.0, 0.0]]
    >>> g: typing.Callable[[float], float] = lambda x: 1.0 / x
    >>> build_rectangle_fill(rectangle_terms(g, 0.0, 1.0, 2, 0.0)).reshape(-1, 3).shape
    (6, 3)
    """
    verts: list[float] = []
    term: RectangleTerm
    for term in terms:
        if math.isnan(term.height):
            continue
        x_lo: float
        x_hi: float
        y_lo: float
        y_hi: float
        x_lo, x_hi, y_lo, y_hi = _corners(term)
        verts.extend([x_lo, y_lo, 0.0, x_hi, y_lo, 0.0, x_hi, y_hi, 0.0])
        verts.extend([x_lo, y_lo, 0.0, x_hi, y_hi, 0.0, x_lo, y_hi, 0.0])
    return np.array(verts, dtype=np.float32)


def build_rectangle_outline(terms: typing.Sequence[RectangleTerm]) -> np.ndarray:
    """The rectangles' edges (GL_LINES), in plot coordinates at ``z = 0``: 4
    edges, 8 vertices, per rectangle.  A term whose height is NaN has none.

    >>> f: typing.Callable[[float], float] = lambda x: x
    >>> four: tuple[RectangleTerm, ...] = rectangle_terms(f, 0.0, 1.0, 4, 0.5)
    >>> build_rectangle_outline(four).reshape(-1, 3).shape
    (32, 3)
    """
    verts: list[float] = []
    term: RectangleTerm
    for term in terms:
        if math.isnan(term.height):
            continue
        x_lo: float
        x_hi: float
        y_lo: float
        y_hi: float
        x_lo, x_hi, y_lo, y_hi = _corners(term)
        verts.extend([x_lo, y_lo, 0.0, x_hi, y_lo, 0.0])
        verts.extend([x_hi, y_lo, 0.0, x_hi, y_hi, 0.0])
        verts.extend([x_hi, y_hi, 0.0, x_lo, y_hi, 0.0])
        verts.extend([x_lo, y_hi, 0.0, x_lo, y_lo, 0.0])
    return np.array(verts, dtype=np.float32)


# ---------------------------------------------------------------------------
# The layer: the rectangles drawn on the 2D grapher.
# ---------------------------------------------------------------------------

#: How opaque the rectangles' fill is: the grid and the axes show through it.
FILL_ALPHA: float = 0.35

#: Everything the terms depend on: ``(a, b, n, fraction, function_index, revision)``.
TermsKey: typing.TypeAlias = tuple[float, float, int, float, int, int]


@dataclasses.dataclass
class IntegralState:
    """What the layer shows.  A caller that passes its own to :func:`layer` may
    change it between frames."""

    a: float = 0.0
    b: float = 2.0
    n: int = 4
    fraction: float = 0.0  # 0 the edge nearer a, 1/2 the midpoint, 1 the far edge
    function_index: int = 0  # which of the grapher's functions is approximated
    #: A caller adds 1 when a plotted function's meaning changes (its ``fn`` reads
    #: state that changed), so that the terms are computed again.
    revision: int = 0


@dataclasses.dataclass
class _Drawn:
    """The grapher's tools and this layer's meshes, from ``setup`` on."""

    tools: grapher2d.LayerTools
    fill: grapher2d.DynamicLines
    outline: grapher2d.DynamicLines
    uploaded_key: TermsKey | None = None


def layer(state: IntegralState | None = None) -> grapher2d.Layer:
    """The layer that draws the rectangle approximation of one of the grapher's
    functions: filled rectangles the grid shows through, and their edges, in the
    function's colour.

    Args:
        state: what to show; a fresh :class:`IntegralState` when omitted.

    Returns:
        grapher2d.Layer: pass it in ``grapher2d.run``'s ``layers``.
    """
    shown: IntegralState = state if state is not None else IntegralState()
    drawn: _Drawn | None = None
    terms: tuple[RectangleTerm, ...] = ()
    terms_key: TermsKey | None = None

    def current_terms() -> tuple[RectangleTerm, ...]:
        """The terms for ``shown``, computed again only when it has changed.
        Calls no GL."""
        nonlocal terms, terms_key
        if drawn is None:
            return ()
        functions: typing.Sequence[grapher2d.PlottedFunction] = drawn.tools.functions
        shown.function_index = max(0, min(shown.function_index, len(functions) - 1))
        key: TermsKey = (
            shown.a,
            shown.b,
            shown.n,
            shown.fraction,
            shown.function_index,
            shown.revision,
        )
        if key != terms_key:
            terms = rectangle_terms(
                functions[shown.function_index].fn,
                shown.a,
                shown.b,
                shown.n,
                shown.fraction,
            )
            terms_key = key
        return terms

    def setup(tools: grapher2d.LayerTools) -> None:
        nonlocal drawn
        # placeholders (one degenerate triangle, one degenerate edge); the first
        # frame uploads the real rectangles
        drawn = _Drawn(
            tools=tools,
            fill=tools.build_mesh(np.zeros(9, dtype=np.float32)),
            outline=tools.build_mesh(np.zeros(6, dtype=np.float32)),
        )

    def upload(mesh: grapher2d.DynamicLines, verts: np.ndarray) -> None:
        """Replace ``mesh``'s vertices; with none to draw, only its count changes."""
        if drawn is None:
            return
        if verts.size == 0:
            mesh.count = 0
        else:
            drawn.tools.update_mesh(mesh, verts)

    def draw(w: int, h: int) -> None:
        if drawn is None:
            return
        current: tuple[RectangleTerm, ...] = current_terms()
        if terms_key != drawn.uploaded_key:
            upload(drawn.fill, build_rectangle_fill(current))
            upload(drawn.outline, build_rectangle_outline(current))
            drawn.uploaded_key = terms_key
        color: grapher2d.Color = drawn.tools.functions[shown.function_index].color
        if drawn.fill.count:
            drawn.tools.draw_mesh_translucent(drawn.fill, color, FILL_ALPHA)
        if drawn.outline.count:
            drawn.tools.draw_mesh(drawn.outline, color, GL.GL_LINES)

    def windows() -> None:
        pass  # this layer has no ImGui window

    return grapher2d.Layer(setup=setup, draw=draw, windows=windows)
