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

"""The double integral of ``f(x, y)`` over a rectangle, as a sum of prisms: the
2D grapher and the 3D grapher side by side, each with a layer added.

The right pane is :mod:`gacalc.gl.grapher3d` plotting ``f`` (domain ``x`` to
world ``x``, domain ``y`` to world ``z``, height to world ``y``), with
:func:`prism_layer` drawing one constant-height prism per cell of the partition
of ``[a, b] x [c, d]``; a negative height goes down from the ground.

The left pane is :mod:`gacalc.gl.grapher2d` plotting the inner integral as a
function of the outer variable, twice: ``g``, exact, from SymPy
(:func:`exact_reduced_function`), and ``G``, the inner sum (:func:`reduced_at`).
The one-variable layer (:mod:`gacalc.gl.integral_approximation`) stands
rectangles under ``G``: their sum is the outer sum of inner sums, which is the
prisms' sum, and the gap between ``g`` and ``G`` is the inner sums' error.

The numbers (:func:`prism_terms`, :func:`rectangle_sum`, the reduced values, the
SymPy integration) and the geometry builders need no GL context and are
doctested; :func:`run` opens the window.
"""

import dataclasses
import enum
import math
import types
import typing

import numpy as np
import OpenGL.GL as GL
import sympy

from gacalc.base import Real
from gacalc.gl import cayley_gl, grapher2d, grapher3d, integral_approximation
from gacalc.gl.integral_approximation import format_number, partition

if typing.TYPE_CHECKING:
    from glfw import _GLFWwindowPointerT

    GLFWWindow: typing.TypeAlias = _GLFWwindowPointerT


imgui: types.ModuleType = cayley_gl.imgui

#: An RGB color in 0..1.
Color: typing.TypeAlias = tuple[float, float, float]

#: The fraction of the window width given to the left (reduced) pane.
LEFT_FRACTION: float = 0.4

#: The camera distance for the right (orbit) pane.
CAMERA_DISTANCE: float = 16.0

#: The side faces of a prism are shaded by this factor relative to its top.
SIDE_SHADE: float = 0.65


class InnerVariable(enum.Enum):
    """Which variable the inner (first) integral is over.

    ``Y`` integrates ``dy`` first, then ``dx``; ``X`` integrates ``dx``
    first, then ``dy``."""

    X = "x"
    Y = "y"


# ---------------------------------------------------------------------------
# Pure core: partition, rectangle sum, discrete reduced values, SymPy.
# ---------------------------------------------------------------------------


def _value_at(fn: typing.Callable[[Real, Real], Real], x: float, y: float) -> float:
    return float(fn(x, y))


def rectangle_sum(
    fn: typing.Callable[[Real, Real], Real],
    a: float,
    b: float,
    c: float,
    d: float,
    nx: int,
    ny: int,
    fx: float = 0.0,
    fy: float = 0.0,
) -> float:
    """The rectangle approximation of the integral of ``f`` over
    ``[a, b] x [c, d]``, sampled at ``x_i + fx * dx, y_j + fy * dy`` in
    each cell.  ``fx = fy = 0`` is the left/beginning endpoint;
    ``fx = fy = 1/2`` is the midpoint.

    For ``f = x * y`` on ``[0, 1] x [0, 1]`` with a 2 by 2 partition the
    left endpoint gives ``0.0625`` and the midpoint the exact ``0.25``:

    >>> f: typing.Callable[[Real, Real], Real] = lambda x, y: x * y
    >>> rectangle_sum(f, 0.0, 1.0, 0.0, 1.0, 2, 2)
    0.0625
    >>> rectangle_sum(f, 0.0, 1.0, 0.0, 1.0, 2, 2, fx=0.5, fy=0.5)
    0.25
    """
    xs: tuple[float, ...] = partition(a, b, nx)
    ys: tuple[float, ...] = partition(c, d, ny)
    dx: float = (b - a) / nx
    dy: float = (d - c) / ny
    total: float = 0.0
    i: int
    j: int
    for i in range(nx):
        for j in range(ny):
            total += _value_at(fn, xs[i] + fx * dx, ys[j] + fy * dy)
    return dx * dy * total


def discrete_reduced_values(
    fn: typing.Callable[[Real, Real], Real],
    a: float,
    b: float,
    c: float,
    d: float,
    nx: int,
    ny: int,
    inner: InnerVariable,
    fx: float = 0.0,
    fy: float = 0.0,
) -> tuple[float, ...]:
    """One discrete reduced value per outer cell: the inner rectangle sum
    over the inner cells at the outer sample point, times the inner cell
    width.  For ``inner = Y`` the values are ``g(x_i)`` approximations
    over the ``x`` cells, in ``x`` order.

    >>> f: typing.Callable[[Real, Real], Real] = lambda x, y: x * y
    >>> discrete_reduced_values(f, 0.0, 1.0, 0.0, 1.0, 2, 2, InnerVariable.Y)
    (0.0, 0.125)
    """
    if inner is InnerVariable.Y:
        xs: tuple[float, ...] = partition(a, b, nx)
        ys: tuple[float, ...] = partition(c, d, ny)
        dx: float = (b - a) / nx
        dy: float = (d - c) / ny
        return tuple(
            dy * sum(_value_at(fn, xs[i] + fx * dx, ys[j] + fy * dy) for j in range(ny))
            for i in range(nx)
        )
    xs = partition(a, b, nx)
    ys = partition(c, d, ny)
    dx = (b - a) / nx
    dy = (d - c) / ny
    return tuple(
        dx * sum(_value_at(fn, xs[i] + fx * dx, ys[j] + fy * dy) for i in range(nx))
        for j in range(ny)
    )


def discrete_reduced_sum(
    fn: typing.Callable[[Real, Real], Real],
    a: float,
    b: float,
    c: float,
    d: float,
    nx: int,
    ny: int,
    inner: InnerVariable,
    fx: float = 0.0,
    fy: float = 0.0,
) -> float:
    """The outer rectangle sum of the discrete reduced values; equal to
    :func:`rectangle_sum` for either inner variable.

    >>> f: typing.Callable[[Real, Real], Real] = lambda x, y: x * y
    >>> discrete_reduced_sum(f, 0.0, 1.0, 0.0, 1.0, 2, 2, InnerVariable.Y)
    0.0625
    >>> discrete_reduced_sum(f, 0.0, 1.0, 0.0, 1.0, 2, 2, InnerVariable.X)
    0.0625
    """
    values: tuple[float, ...] = discrete_reduced_values(
        fn, a, b, c, d, nx, ny, inner, fx=fx, fy=fy
    )
    outer_width: float = (b - a) / nx if inner is InnerVariable.Y else (d - c) / ny
    return outer_width * sum(values)


def reduced_at(
    fn: typing.Callable[[Real, Real], Real],
    a: float,
    b: float,
    c: float,
    d: float,
    inner: InnerVariable,
    outer_value: float,
    n_inner: int,
    fraction: float = 0.0,
) -> float:
    """The numeric inner sum at an arbitrary outer point: the inner
    integral approximated over ``n_inner`` inner cells, sampled a
    ``fraction`` along each.

    >>> f: typing.Callable[[Real, Real], Real] = lambda x, y: x * y
    >>> reduced_at(f, 0.0, 1.0, 0.0, 1.0, InnerVariable.Y, 0.5, 2)
    0.125
    """
    if inner is InnerVariable.Y:
        ys: tuple[float, ...] = partition(c, d, n_inner)
        dy: float = (d - c) / n_inner
        return dy * sum(
            _value_at(fn, outer_value, ys[j] + fraction * dy) for j in range(n_inner)
        )
    xs: tuple[float, ...] = partition(a, b, n_inner)
    dx: float = (b - a) / n_inner
    return dx * sum(
        _value_at(fn, xs[i] + fraction * dx, outer_value) for i in range(n_inner)
    )


#: Cache of SymPy results, keyed by ``(id(fn), a, b, c, d, inner)``.
_REDUCED_CACHE: dict[
    tuple[int, float, float, float, float, InnerVariable],
    tuple[sympy.Expr | None, sympy.Expr | None, sympy.Symbol, sympy.Symbol, bool],
] = {}


def _reduced_expression(
    fn: typing.Callable[[Real, Real], Real],
    a: float,
    b: float,
    c: float,
    d: float,
    inner: InnerVariable,
) -> tuple[sympy.Expr | None, sympy.Expr | None, sympy.Symbol, sympy.Symbol, bool]:
    """``(reduced, total, outer_symbol, inner_symbol, evaluated)``: the
    inner integral of ``fn`` on symbols, then the outer integral of the
    reduced expression.  Unevaluated ``Integral`` objects stand in where
    ``sympy.integrate`` cannot evaluate; ``(None, None, ...)`` where
    ``fn`` cannot be called on symbols at all.  Cached per function,
    region and inner variable."""
    key: tuple[int, float, float, float, float, InnerVariable] = (
        id(fn),
        a,
        b,
        c,
        d,
        inner,
    )
    cached: (
        tuple[sympy.Expr | None, sympy.Expr | None, sympy.Symbol, sympy.Symbol, bool]
        | None
    ) = _REDUCED_CACHE.get(key)
    if cached is not None:
        return cached
    x_sym: sympy.Symbol = sympy.Symbol("x", real=True)
    y_sym: sympy.Symbol = sympy.Symbol("y", real=True)

    def _bound(value: float) -> sympy.Expr:
        return sympy.Rational(str(value))

    if inner is InnerVariable.Y:
        inner_sym: sympy.Symbol = y_sym
        outer_sym: sympy.Symbol = x_sym
        inner_range: tuple[sympy.Symbol, sympy.Expr, sympy.Expr] = (
            y_sym,
            _bound(c),
            _bound(d),
        )
        outer_range: tuple[sympy.Symbol, sympy.Expr, sympy.Expr] = (
            x_sym,
            _bound(a),
            _bound(b),
        )
    else:
        inner_sym = x_sym
        outer_sym = y_sym
        inner_range = (x_sym, _bound(a), _bound(b))
        outer_range = (y_sym, _bound(c), _bound(d))
    result: tuple[
        sympy.Expr | None, sympy.Expr | None, sympy.Symbol, sympy.Symbol, bool
    ]
    try:
        expr: sympy.Expr = sympy.sympify(fn(x_sym, y_sym))
    except Exception:
        result = (None, None, outer_sym, inner_sym, False)
        _REDUCED_CACHE[key] = result
        return result
    try:
        reduced: sympy.Expr = sympy.integrate(expr, inner_range)
    except Exception:
        reduced = sympy.Integral(expr, inner_range)
    try:
        total: sympy.Expr = sympy.integrate(reduced, outer_range)
    except Exception:
        total = sympy.Integral(reduced, outer_range)
    evaluated: bool = not isinstance(reduced, sympy.Integral) and not isinstance(
        total, sympy.Integral
    )
    result = (reduced, total, outer_sym, inner_sym, evaluated)
    _REDUCED_CACHE[key] = result
    return result


def exact_value(
    fn: typing.Callable[[Real, Real], Real],
    a: float,
    b: float,
    c: float,
    d: float,
    inner: InnerVariable,
) -> tuple[float | None, sympy.Expr | None]:
    """``(numeric, symbolic)``: the SymPy inner-then-outer integral of
    ``fn`` over ``[a, b] x [c, d]`` as a float and as a sympy expression
    (unevaluated where integration fails).  The float is ``None`` when
    the expression cannot be evaluated to a number.

    >>> f: typing.Callable[[Real, Real], Real] = lambda x, y: x * y
    >>> exact_value(f, 0.0, 1.0, 0.0, 1.0, InnerVariable.Y)
    (0.25, 1/4)
    """
    _reduced: sympy.Expr | None
    total: sympy.Expr | None
    _outer: sympy.Symbol
    _inner: sympy.Symbol
    _evaluated: bool
    _reduced, total, _outer, _inner, _evaluated = _reduced_expression(
        fn, a, b, c, d, inner
    )
    if total is None:
        return (None, None)
    try:
        return (float(sympy.N(total)), total)
    except Exception:
        return (None, total)


def build_prisms(
    fn: typing.Callable[[Real, Real], Real],
    a: float,
    b: float,
    c: float,
    d: float,
    nx: int,
    ny: int,
    fx: float,
    fy: float,
    color: Color,
) -> tuple[np.ndarray, np.ndarray]:
    """One constant-height prism per cell (GL_TRIANGLES), sampled at
    ``x_i + fx * dx, y_j + fy * dy``: the top face plus the four side
    faces, the bottom omitted.  Negative heights extend downward from
    ``y = 0``.  Top faces are ``color`` at full brightness, sides at
    ``SIDE_SHADE``.  Returns ``(positions, colors)``.

    A 1 by 1 partition is one prism of 10 triangles, 30 vertices:

    >>> one: typing.Callable[[Real, Real], Real] = lambda x, y: 1.0
    >>> positions: np.ndarray
    >>> colors: np.ndarray
    >>> positions, colors = build_prisms(
    ...     one, 0.0, 1.0, 0.0, 1.0, 1, 1, 0.0, 0.0, (1.0, 1.0, 1.0)
    ... )
    >>> positions.reshape(-1, 3).shape, colors.reshape(-1, 3).shape
    ((30, 3), (30, 3))
    >>> float(positions.reshape(-1, 3)[:, 1].max())
    1.0
    >>> below: typing.Callable[[Real, Real], Real] = lambda x, y: -1.0
    >>> positions, colors = build_prisms(
    ...     below, 0.0, 1.0, 0.0, 1.0, 1, 1, 0.0, 0.0, (1.0, 1.0, 1.0)
    ... )
    >>> float(positions.reshape(-1, 3)[:, 1].min())
    -1.0
    """
    xs: tuple[float, ...] = partition(a, b, nx)
    ys: tuple[float, ...] = partition(c, d, ny)
    dx: float = (b - a) / nx
    dy: float = (d - c) / ny
    positions: list[float] = []
    colors: list[float] = []

    def emit(x: float, y: float, z: float, shade: float) -> None:
        positions.extend([x, y, z])
        colors.extend([color[0] * shade, color[1] * shade, color[2] * shade])

    i: int
    j: int
    corner_index: int
    k: int
    x: float
    z: float
    for i in range(nx):
        for j in range(ny):
            h: float = _value_at(fn, xs[i] + fx * dx, ys[j] + fy * dy)
            corners: list[tuple[float, float]] = [
                (xs[i], ys[j]),
                (xs[i + 1], ys[j]),
                (xs[i + 1], ys[j + 1]),
                (xs[i], ys[j + 1]),
            ]
            for corner_index in (0, 1, 2, 0, 2, 3):
                x, z = corners[corner_index]
                emit(x, h, z, 1.0)
            for k in range(4):
                k2: int = (k + 1) % 4
                x0: float
                z0: float
                x1: float
                z1: float
                x0, z0 = corners[k]
                x1, z1 = corners[k2]
                emit(x0, 0.0, z0, SIDE_SHADE)
                emit(x1, 0.0, z1, SIDE_SHADE)
                emit(x1, h, z1, SIDE_SHADE)
                emit(x0, 0.0, z0, SIDE_SHADE)
                emit(x1, h, z1, SIDE_SHADE)
                emit(x0, h, z0, SIDE_SHADE)
    return (
        np.array(positions, dtype=np.float32),
        np.array(colors, dtype=np.float32),
    )


def build_prism_wireframe(
    fn: typing.Callable[[Real, Real], Real],
    a: float,
    b: float,
    c: float,
    d: float,
    nx: int,
    ny: int,
    fx: float,
    fy: float,
) -> np.ndarray:
    """The ground grid, each cell's top outline and its four verticals
    (GL_LINES).  A 1 by 1 partition is 4 ground segments, 4 top
    segments and 4 verticals: 24 vertices:

    >>> one: typing.Callable[[Real, Real], Real] = lambda x, y: 1.0
    >>> verts: np.ndarray = build_prism_wireframe(
    ...     one, 0.0, 1.0, 0.0, 1.0, 1, 1, 0.0, 0.0
    ... )
    >>> verts.reshape(-1, 3).shape
    (24, 3)
    """
    xs: tuple[float, ...] = partition(a, b, nx)
    ys: tuple[float, ...] = partition(c, d, ny)
    dx: float = (b - a) / nx
    dy: float = (d - c) / ny
    verts: list[float] = []
    i: int
    j: int
    k: int
    x: float
    z: float
    for j in range(ny + 1):
        for i in range(nx):
            verts.extend([xs[i], 0.0, ys[j], xs[i + 1], 0.0, ys[j]])
    for i in range(nx + 1):
        for j in range(ny):
            verts.extend([xs[i], 0.0, ys[j], xs[i], 0.0, ys[j + 1]])
    for i in range(nx):
        for j in range(ny):
            h: float = _value_at(fn, xs[i] + fx * dx, ys[j] + fy * dy)
            corners: list[tuple[float, float]] = [
                (xs[i], ys[j]),
                (xs[i + 1], ys[j]),
                (xs[i + 1], ys[j + 1]),
                (xs[i], ys[j + 1]),
            ]
            for k in range(4):
                k2: int = (k + 1) % 4
                verts.extend(
                    [
                        corners[k][0],
                        h,
                        corners[k][1],
                        corners[k2][0],
                        h,
                        corners[k2][1],
                    ]
                )
            for x, z in corners:
                verts.extend([x, 0.0, z, x, h, z])
    return np.array(verts, dtype=np.float32)


# ---------------------------------------------------------------------------
# The prism layer: the prisms drawn in the 3D grapher, and their table.
# ---------------------------------------------------------------------------

#: The colour of the prisms' edges.
PRISM_EDGE_COLOR: Color = (0.93, 0.93, 0.96)

#: The most parts per direction the windows offer.
MAX_PARTS: int = 50

#: How many rows of a table show before it scrolls.
VISIBLE_ROWS: int = 12

#: The "Prisms" table's columns: the cell, where its height is read, its two
#: widths, its height, its volume.
PRISM_COLUMNS: tuple[str, ...] = (
    "i",
    "j",
    "x_i",
    "y_j",
    "dx",
    "dy",
    "f(x_i, y_j)",
    "f(x_i, y_j) * dx * dy",
)


@dataclasses.dataclass
class DoubleIntegralState:
    """The problem: the rectangle ``[a, b] x [c, d]``, the partition, where in
    each cell the height is read, and which variable is integrated first.  The
    integrand is the 3D grapher's current surface."""

    a: float = 0.0
    b: float = 2.0
    c: float = 0.0
    d: float = 2.0
    nx: int = 4
    ny: int = 4
    inner: InnerVariable = InnerVariable.Y
    fraction_x: float = 0.0  # 0 the edge nearer a, 1/2 the midpoint, 1 the far edge
    fraction_y: float = 0.0
    show_prisms: bool = True


@dataclasses.dataclass(frozen=True)
class PrismTerm:
    """One prism of the approximation: one term of the double sum."""

    i: int  # the cell's place along x
    j: int  # the cell's place along y
    sample_x: float  # where the height is read
    sample_y: float
    width_x: float  # dx
    width_y: float  # dy
    height: float  # f(sample_x, sample_y)
    volume: float  # height * width_x * width_y


def prism_terms(
    fn: typing.Callable[[Real, Real], Real],
    a: float,
    b: float,
    c: float,
    d: float,
    nx: int,
    ny: int,
    fx: float = 0.0,
    fy: float = 0.0,
) -> tuple[PrismTerm, ...]:
    """The ``nx * ny`` prisms approximating the integral of ``fn`` over
    ``[a, b] x [c, d]``, ``i`` outermost, in the order :func:`build_prisms` draws
    them.

    For ``f(x, y) = x * y`` on the unit square in 2 by 2 parts, read at the
    midpoints:

    >>> f: typing.Callable[[Real, Real], Real] = lambda x, y: x * y
    >>> terms: tuple[PrismTerm, ...]
    >>> terms = prism_terms(f, 0.0, 1.0, 0.0, 1.0, 2, 2, 0.5, 0.5)
    >>> [(term.i, term.j) for term in terms]
    [(0, 0), (0, 1), (1, 0), (1, 1)]
    >>> [term.height for term in terms]
    [0.0625, 0.1875, 0.1875, 0.5625]
    >>> [term.volume for term in terms]
    [0.015625, 0.046875, 0.046875, 0.140625]
    """
    xs: tuple[float, ...] = partition(a, b, nx)
    ys: tuple[float, ...] = partition(c, d, ny)
    width_x: float = (b - a) / nx
    width_y: float = (d - c) / ny
    terms: list[PrismTerm] = []
    i: int
    for i in range(nx):
        j: int
        for j in range(ny):
            sample_x: float = xs[i] + fx * width_x
            sample_y: float = ys[j] + fy * width_y
            height: float = _value_at(fn, sample_x, sample_y)
            terms.append(
                PrismTerm(
                    i=i,
                    j=j,
                    sample_x=sample_x,
                    sample_y=sample_y,
                    width_x=width_x,
                    width_y=width_y,
                    height=height,
                    volume=height * width_x * width_y,
                ),
            )
    return tuple(terms)


def prism_sum(terms: typing.Sequence[PrismTerm]) -> float:
    """The sum of the prisms' volumes: the approximation of the double integral.

    The integral of ``x * y`` over the unit square is ``1/4``, and the midpoints
    give exactly that; it is the same number :func:`rectangle_sum` computes:

    >>> f: typing.Callable[[Real, Real], Real] = lambda x, y: x * y
    >>> prism_sum(prism_terms(f, 0.0, 1.0, 0.0, 1.0, 2, 2, 0.5, 0.5))
    0.25
    >>> rectangle_sum(f, 0.0, 1.0, 0.0, 1.0, 2, 2, 0.5, 0.5)
    0.25
    """
    return math.fsum(term.volume for term in terms)


#: Everything the prisms depend on: the surface's index, then the state's fields.
PrismKey: typing.TypeAlias = tuple[
    int,
    float,
    float,
    float,
    float,
    int,
    int,
    float,
    float,
]


@dataclasses.dataclass
class _PrismsDrawn:
    """The 3D grapher's tools and the prism layer's meshes, from ``setup`` on."""

    tools: grapher3d.LayerTools
    solid: grapher3d.ColoredMesh
    edges: grapher3d.LineMesh
    #: The prisms and the selection the meshes were built from.
    uploaded_key: tuple[PrismKey, InnerVariable, int | None] | None = None


#: How far the selected outer part's prisms are lightened toward white.
SELECTED_LIGHTEN: float = 0.55


def lighten_outer_part(
    colors: np.ndarray,
    nx: int,
    ny: int,
    inner: InnerVariable,
    outer_index: int,
) -> np.ndarray:
    """A copy of :func:`build_prisms`'s colours with one outer part's prisms
    lightened: all the prisms with ``i == outer_index`` when the inner variable
    is ``y``, with ``j == outer_index`` when it is ``x``.

    >>> black: np.ndarray = np.zeros(2 * 3 * 30 * 3, dtype=np.float32)
    >>> lit: np.ndarray = lighten_outer_part(black, 2, 3, InnerVariable.Y, 1)
    >>> per_prism: np.ndarray = lit.reshape(2, 3, -1).max(axis=2)
    >>> (per_prism > 0).tolist()
    [[False, False, False], [True, True, True]]
    >>> lit = lighten_outer_part(black, 2, 3, InnerVariable.X, 0)
    >>> (lit.reshape(2, 3, -1).max(axis=2) > 0).tolist()
    [[True, False, False], [True, False, False]]
    """
    # build_prisms writes the prisms with i outermost, 30 vertices each
    by_cell: np.ndarray = colors.reshape(nx, ny, -1, 3).copy()
    part: np.ndarray = (
        by_cell[outer_index] if inner is InnerVariable.Y else by_cell[:, outer_index]
    )
    part *= 1.0 - SELECTED_LIGHTEN
    part += SELECTED_LIGHTEN
    return by_cell.reshape(-1)


def no_selection() -> int | None:
    """The outer part a prism layer picks out when no one says: none."""
    return None


def prism_layer(
    state: DoubleIntegralState | None = None,
    window_title: str = "Prisms",
    window_anchor: tuple[float, float] = (0.0, 0.0),
    selected_outer: typing.Callable[[], int | None] = no_selection,
) -> grapher3d.Layer:
    """The layer that draws the prism approximation of the 3D grapher's current
    surface over ``[a, b] x [c, d]``, and lists the prisms and their sum in an
    ImGui window.

    Args:
        state: what to show; a fresh :class:`DoubleIntegralState` when omitted.
        window_title: the ImGui window's title (and its identity).
        window_anchor: where the window first opens
            (``cayley_gl.place_next_window``).
        selected_outer: called each frame for the outer part whose prisms
            are drawn lighter (the row selected in the outer sum's table),
            or None.

    Returns:
        grapher3d.Layer: pass it in ``grapher3d.run``'s ``layers``.
    """
    shown: DoubleIntegralState = state if state is not None else DoubleIntegralState()
    drawn: _PrismsDrawn | None = None
    terms: tuple[PrismTerm, ...] = ()
    terms_key: PrismKey | None = None

    def current_key(tools: grapher3d.LayerTools) -> PrismKey:
        return (
            tools.view.current,
            shown.a,
            shown.b,
            shown.c,
            shown.d,
            shown.nx,
            shown.ny,
            shown.fraction_x,
            shown.fraction_y,
        )

    def current_terms() -> tuple[PrismTerm, ...]:
        """The terms for ``shown`` and the current surface, computed again only
        when one of them has changed.  Calls no GL."""
        nonlocal terms, terms_key
        if drawn is None:
            return ()
        key: PrismKey = current_key(drawn.tools)
        if key != terms_key:
            terms = prism_terms(
                drawn.tools.surfaces[drawn.tools.view.current].fn,
                shown.a,
                shown.b,
                shown.c,
                shown.d,
                shown.nx,
                shown.ny,
                shown.fraction_x,
                shown.fraction_y,
            )
            terms_key = key
        return terms

    def setup(tools: grapher3d.LayerTools) -> None:
        nonlocal drawn
        # placeholders (one degenerate triangle, one degenerate edge); the first
        # frame uploads the real prisms
        drawn = _PrismsDrawn(
            tools=tools,
            solid=tools.build_colored(
                np.zeros(9, dtype=np.float32),
                np.zeros(9, dtype=np.float32),
            ),
            edges=tools.build_lines(np.zeros(6, dtype=np.float32)),
        )

    def draw(w: int, h: int) -> None:
        if drawn is None or not shown.show_prisms:
            return
        n_outer: int = shown.nx if shown.inner is InnerVariable.Y else shown.ny
        selected: int | None = selected_outer()
        if selected is not None and not 0 <= selected < n_outer:
            selected = None
        key: tuple[PrismKey, InnerVariable, int | None] = (
            current_key(drawn.tools),
            shown.inner,
            selected,
        )
        if key != drawn.uploaded_key:
            surface: grapher3d.Surface = drawn.tools.surfaces[drawn.tools.view.current]
            positions: np.ndarray
            colors: np.ndarray
            positions, colors = build_prisms(
                surface.fn,
                shown.a,
                shown.b,
                shown.c,
                shown.d,
                shown.nx,
                shown.ny,
                shown.fraction_x,
                shown.fraction_y,
                surface.color,
            )
            if selected is not None:
                colors = lighten_outer_part(
                    colors,
                    shown.nx,
                    shown.ny,
                    shown.inner,
                    selected,
                )
            drawn.tools.update_colored(drawn.solid, positions, colors)
            drawn.tools.update_lines(
                drawn.edges,
                build_prism_wireframe(
                    surface.fn,
                    shown.a,
                    shown.b,
                    shown.c,
                    shown.d,
                    shown.nx,
                    shown.ny,
                    shown.fraction_x,
                    shown.fraction_y,
                ),
            )
            drawn.uploaded_key = key
        # the edges lie in the faces' planes: push the faces' depth back a
        # little, so that every edge in front wins its depth test whole
        GL.glEnable(GL.GL_POLYGON_OFFSET_FILL)
        GL.glPolygonOffset(1.0, 1.0)
        drawn.tools.draw_colored(drawn.solid)
        GL.glDisable(GL.GL_POLYGON_OFFSET_FILL)
        drawn.tools.draw_lines(drawn.edges, PRISM_EDGE_COLOR)

    def windows() -> None:
        if drawn is None:
            return
        cayley_gl.place_next_window(window_anchor, 720.0)
        expanded: bool
        expanded, _ = imgui.begin(window_title)
        if expanded:
            current: tuple[PrismTerm, ...] = current_terms()
            flags: int = (
                imgui.TableFlags_.borders.value
                | imgui.TableFlags_.row_bg.value
                | imgui.TableFlags_.scroll_y.value
            )
            table_height: float = (
                VISIBLE_ROWS + 1
            ) * imgui.get_text_line_height_with_spacing()
            if imgui.begin_table(
                "prisms",
                len(PRISM_COLUMNS),
                flags,
                imgui.ImVec2(0.0, table_height),
            ):
                imgui.table_setup_scroll_freeze(0, 1)  # the header row stays put
                title: str
                for title in PRISM_COLUMNS:
                    imgui.table_setup_column(title)
                imgui.table_headers_row()
                # only the rows in view are submitted
                clipper: typing.Any = imgui.ListClipper()
                clipper.begin(len(current))
                while clipper.step():
                    row: int
                    for row in range(clipper.display_start, clipper.display_end):
                        term: PrismTerm = current[row]
                        imgui.table_next_row()
                        cell: str
                        for cell in (
                            str(term.i),
                            str(term.j),
                            format_number(term.sample_x),
                            format_number(term.sample_y),
                            format_number(term.width_x),
                            format_number(term.width_y),
                            format_number(term.height),
                            format_number(term.volume),
                        ):
                            imgui.table_next_column()
                            imgui.text(cell)
                imgui.end_table()
            imgui.separator()
            imgui.text(
                f"sum of f(x_i, y_j) * dx * dy  =  {format_number(prism_sum(current))}",
            )
        # end() pairs with begin() whether or not the window is expanded
        imgui.end()

    return grapher3d.Layer(setup=setup, draw=draw, windows=windows)


# ---------------------------------------------------------------------------
# The program: the 2D grapher and the 3D grapher side by side in one window.
# ---------------------------------------------------------------------------

#: The colour of the exact reduced function's curve in the left pane.
EXACT_COLOR: Color = (0.95, 0.85, 0.35)

#: The colour of the discrete reduced function's curve and of its rectangles.
DISCRETE_COLOR: Color = (0.45, 0.8, 0.95)

#: Everything the left pane's curves depend on.
ProblemKey: typing.TypeAlias = tuple[
    int,
    float,
    float,
    float,
    float,
    int,
    int,
    InnerVariable,
    float,
    float,
]


def exact_reduced_function(
    fn: typing.Callable[[Real, Real], Real],
    a: float,
    b: float,
    c: float,
    d: float,
    inner: InnerVariable,
) -> typing.Callable[[float], float] | None:
    """The inner integral of ``fn`` as a plain numeric function of the outer
    variable, or None when SymPy has no closed form for it.

    SymPy integrates once, here; the function returned does arithmetic only, so
    a grapher may call it at every pixel column.

    The inner integral of ``x * y`` over ``y`` from 0 to 1 is ``x / 2``:

    >>> f: typing.Callable[[Real, Real], Real] = lambda x, y: x * y
    >>> g: typing.Callable[[float], float] | None
    >>> g = exact_reduced_function(f, 0.0, 1.0, 0.0, 1.0, InnerVariable.Y)
    >>> g is not None and g(0.5)
    0.25
    """
    reduced: sympy.Expr | None
    outer_symbol: sympy.Symbol
    reduced, _, outer_symbol, _, _ = _reduced_expression(fn, a, b, c, d, inner)
    if reduced is None or reduced.has(sympy.Integral):
        return None
    compiled: typing.Callable[[float], typing.Any] = sympy.lambdify(
        outer_symbol,
        reduced,
        "math",
    )

    def evaluate(outer: float) -> float:
        try:
            return float(compiled(outer))
        except TypeError:
            # a complex value: the integrand has no real value there
            return math.nan

    return evaluate


def clamp_to_domain(value: float) -> float:
    """``value`` kept inside the square the 3D grapher draws surfaces over.

    >>> clamp_to_domain(7.5), clamp_to_domain(-0.5)
    (6.0, -0.5)
    """
    return max(-grapher3d.DOMAIN_HALF, min(grapher3d.DOMAIN_HALF, value))


def draw_problem_window(
    shown: DoubleIntegralState,
    fn: typing.Callable[[Real, Real], Real],
    exact: float | None,
    window_anchor: tuple[float, float],
) -> None:
    """The "Double integral" ImGui window: the controls for ``shown``, then the
    parts (``dx``, ``dy``, ``dx * dy``), the sum of the prisms, the exact value
    and their difference.  Calls no GL.

    Args:
        shown: the problem; the controls change it.
        fn: the integrand.
        exact: the integral's exact value, or None when SymPy has none.
        window_anchor: where the window first opens.
    """

    def sample_point(name: str, fraction: float) -> float:
        """A sample-fraction slider and its three buttons."""
        # the same three button labels serve x and y: the name keeps them apart
        imgui.push_id(name)
        _, fraction = imgui.slider_float(f"sample point in {name}", fraction, 0.0, 1.0)
        if imgui.small_button("left"):
            fraction = 0.0
        imgui.same_line()
        if imgui.small_button("midpoint"):
            fraction = 0.5
        imgui.same_line()
        if imgui.small_button("right"):
            fraction = 1.0
        imgui.pop_id()
        return fraction

    cayley_gl.place_next_window(window_anchor, 430.0)
    expanded: bool
    expanded, _ = imgui.begin("Double integral")
    if expanded:
        if imgui.radio_button("dy, then dx", shown.inner is InnerVariable.Y):
            shown.inner = InnerVariable.Y
        imgui.same_line()
        if imgui.radio_button("dx, then dy", shown.inner is InnerVariable.X):
            shown.inner = InnerVariable.X
        # a typed number is taken when the field is left, not at each keystroke:
        # every change of a limit makes SymPy integrate again
        on_enter: int = imgui.InputTextFlags_.enter_returns_true.value
        name: str
        for name in ("a", "b", "c", "d"):
            changed: bool
            value: float
            changed, value = imgui.input_float(
                name,
                getattr(shown, name),
                0.1,
                1.0,
                "%.3f",
                on_enter,
            )
            if changed:
                setattr(shown, name, clamp_to_domain(value))
        parts: int
        _, parts = imgui.slider_int("nx", shown.nx, 1, MAX_PARTS)
        shown.nx = max(1, min(parts, MAX_PARTS))
        _, parts = imgui.slider_int("ny", shown.ny, 1, MAX_PARTS)
        shown.ny = max(1, min(parts, MAX_PARTS))
        shown.fraction_x = sample_point("x", shown.fraction_x)
        shown.fraction_y = sample_point("y", shown.fraction_y)
        imgui.separator()
        width_x: float = (shown.b - shown.a) / shown.nx
        width_y: float = (shown.d - shown.c) / shown.ny
        imgui.text(f"dx = (b - a) / nx = {format_number(width_x)}")
        imgui.text(f"dy = (d - c) / ny = {format_number(width_y)}")
        imgui.text(f"dx * dy = {format_number(width_x * width_y)}")
        imgui.separator()
        approximation: float = rectangle_sum(
            fn,
            shown.a,
            shown.b,
            shown.c,
            shown.d,
            shown.nx,
            shown.ny,
            shown.fraction_x,
            shown.fraction_y,
        )
        imgui.text(
            f"sum of f(x_i, y_j) * dx * dy  =  {format_number(approximation)}",
        )
        if exact is None:
            imgui.text("exact value: SymPy could not integrate this")
        else:
            imgui.text(f"exact value, from SymPy  =  {format_number(exact)}")
            imgui.text(f"sum - exact  =  {format_number(approximation - exact)}")
    # end() pairs with begin() whether or not the window is expanded
    imgui.end()


def inner_sum_terms(
    shown: DoubleIntegralState,
    fn: typing.Callable[[Real, Real], Real],
    outer_index: int,
) -> tuple[float, tuple[integral_approximation.RectangleTerm, ...]]:
    """``(outer sample point, terms)``: the inner sum at outer part
    ``outer_index``, as the one-variable rectangle approximation of the slice of
    ``fn`` there.

    For ``f(x, y) = x * y`` on ``[0, 2] x [0, 2]`` in 4 by 4 parts, read at the
    left endpoints, the inner sum over ``y`` at ``x_1 = 0.5``:

    >>> f: typing.Callable[[Real, Real], Real] = lambda x, y: x * y
    >>> at: float
    >>> terms: tuple[integral_approximation.RectangleTerm, ...]
    >>> at, terms = inner_sum_terms(DoubleIntegralState(), f, 1)
    >>> at, [term.area for term in terms]
    (0.5, [0.0, 0.125, 0.25, 0.375])

    Their sum is the discrete reduced function there:

    >>> integral_approximation.rectangle_sum(terms)
    0.75
    >>> reduced_at(f, 0.0, 2.0, 0.0, 2.0, InnerVariable.Y, 0.5, 4)
    0.75
    """
    if shown.inner is InnerVariable.Y:
        outer_value: float = shown.a + (outer_index + shown.fraction_x) * (
            (shown.b - shown.a) / shown.nx
        )
        return (
            outer_value,
            integral_approximation.rectangle_terms(
                lambda y: _value_at(fn, outer_value, y),
                shown.c,
                shown.d,
                shown.ny,
                shown.fraction_y,
            ),
        )
    outer_value = shown.c + (outer_index + shown.fraction_y) * (
        (shown.d - shown.c) / shown.ny
    )
    return (
        outer_value,
        integral_approximation.rectangle_terms(
            lambda x: _value_at(fn, x, outer_value),
            shown.a,
            shown.b,
            shown.nx,
            shown.fraction_x,
        ),
    )


def draw_inner_sum_window(
    shown: DoubleIntegralState,
    fn: typing.Callable[[Real, Real], Real],
    selected_outer: int | None,
    window_anchor: tuple[float, float],
) -> None:
    """The "Inner sum" ImGui window: the inner sum of one outer part, term by
    term, and its total, which is that part's height in the outer sum.  Shows
    the selected outer part, or the first when none is selected.  Calls no GL.
    """
    inner_is_y: bool = shown.inner is InnerVariable.Y
    n_outer: int = shown.nx if inner_is_y else shown.ny
    outer_index: int = (
        selected_outer
        if selected_outer is not None and 0 <= selected_outer < n_outer
        else 0
    )
    outer_value: float
    terms: tuple[integral_approximation.RectangleTerm, ...]
    outer_value, terms = inner_sum_terms(shown, fn, outer_index)
    # the names of the outer and the inner variable, and their indices
    outer_name: str
    inner_name: str
    outer_name, inner_name = ("x_i", "y_j") if inner_is_y else ("y_j", "x_i")
    width_name: str = "dy" if inner_is_y else "dx"
    columns: tuple[str, ...] = (
        "j" if inner_is_y else "i",
        inner_name,
        width_name,
        "f(x_i, y_j)",
        f"f(x_i, y_j) * {width_name}",
    )
    cayley_gl.place_next_window(window_anchor, 460.0)
    expanded: bool
    expanded, _ = imgui.begin("Inner sum")
    if expanded:
        imgui.text(
            f"outer part {outer_index}:  {outer_name} = {format_number(outer_value)}",
        )
        flags: int = (
            imgui.TableFlags_.borders.value
            | imgui.TableFlags_.row_bg.value
            | imgui.TableFlags_.scroll_y.value
        )
        table_height: float = (
            VISIBLE_ROWS + 1
        ) * imgui.get_text_line_height_with_spacing()
        if imgui.begin_table(
            "inner terms",
            len(columns),
            flags,
            imgui.ImVec2(0.0, table_height),
        ):
            imgui.table_setup_scroll_freeze(0, 1)  # the header row stays put
            title: str
            for title in columns:
                imgui.table_setup_column(title)
            imgui.table_headers_row()
            # only the rows in view are submitted
            clipper: typing.Any = imgui.ListClipper()
            clipper.begin(len(terms))
            while clipper.step():
                row: int
                for row in range(clipper.display_start, clipper.display_end):
                    term: integral_approximation.RectangleTerm = terms[row]
                    imgui.table_next_row()
                    cell: str
                    for cell in (
                        str(row),
                        format_number(term.sample_x),
                        format_number(term.width),
                        format_number(term.height),
                        format_number(term.area),
                    ):
                        imgui.table_next_column()
                        imgui.text(cell)
            imgui.end_table()
        imgui.separator()
        imgui.text(
            f"sum of f(x_i, y_j) * {width_name}  =  "
            f"{format_number(integral_approximation.rectangle_sum(terms))}",
        )
        imgui.text("(the height of this part's rectangle in the outer sum)")
    # end() pairs with begin() whether or not the window is expanded
    imgui.end()


def split_layout(w: int, h: int) -> typing.Sequence[cayley_gl.Rect]:
    """The two panes' rectangles: the left ``LEFT_FRACTION`` of the framebuffer
    and the rest.

    >>> split_layout(1000, 600)
    [(0, 0, 400, 600), (400, 0, 600, 600)]
    """
    split: int = int(w * LEFT_FRACTION)
    return [(0, 0, split, h), (split, 0, w - split, h)]


def run(
    surfaces: typing.Sequence[grapher3d.Surface],
    title: str = "Double integral",
    state: DoubleIntegralState | None = None,
    outer_state: integral_approximation.IntegralState | None = None,
) -> None:
    """Open a window on the double integral of each of ``surfaces`` over a
    rectangle, as a sum of prisms, and run until it is closed.

    The right pane is the 3D grapher (:mod:`gacalc.gl.grapher3d`) with the prisms
    added.  The left pane is the 2D grapher (:mod:`gacalc.gl.grapher2d`) plotting
    the inner integral as a function of the outer variable, twice: exactly (from
    SymPy), and as the inner sum; under the inner sum stand the rectangles of the
    outer sum, whose total is the prisms' total.  Each pane pans, orbits and zooms
    by itself, under the cursor.

    Args:
        surfaces: the integrands; the Surface menu picks one.
        title: the window's title.
        state: the rectangle, the partition and the sample points, to use and
            to change; a fresh :class:`DoubleIntegralState` when omitted.
        outer_state: the outer sum's state (which row is selected, whether its
            rectangles show); its limits and count are overwritten from ``state``.
    """
    shown: DoubleIntegralState = state if state is not None else DoubleIntegralState()
    # the discrete reduced function is the second of the left pane's two curves
    outer: integral_approximation.IntegralState = (
        outer_state
        if outer_state is not None
        else integral_approximation.IntegralState()
    )
    outer.function_index = 1
    surface_view: grapher3d.View3D = grapher3d.View3D()
    exact: typing.Callable[[float], float] | None = None
    exact_total: float | None = None
    synced_key: ProblemKey | None = None

    def exact_reduced(outer_value: float) -> float:
        return math.nan if exact is None else exact(outer_value)

    def discrete_reduced(outer_value: float) -> float:
        n_inner: int
        fraction: float
        n_inner, fraction = (
            (shown.ny, shown.fraction_y)
            if shown.inner is InnerVariable.Y
            else (shown.nx, shown.fraction_x)
        )
        return reduced_at(
            surfaces[surface_view.current].fn,
            shown.a,
            shown.b,
            shown.c,
            shown.d,
            shown.inner,
            outer_value,
            n_inner,
            fraction,
        )

    window: "GLFWWindow"
    impl: "cayley_gl.GlfwRenderer"
    imguiio: "cayley_gl.imgui.IO"
    window, impl, imguiio = cayley_gl.setup(title)
    left: cayley_gl.Pane = grapher2d.open_pane(
        window,
        imguiio,
        [
            grapher2d.PlottedFunction(
                fn=exact_reduced,
                label="the inner integral, exact",
                color=EXACT_COLOR,
                latex="g",
            ),
            grapher2d.PlottedFunction(
                fn=discrete_reduced,
                label="the inner sum",
                color=DISCRETE_COLOR,
                latex="G",
            ),
        ],
        layers=[
            integral_approximation.layer(
                outer,
                window_title="Outer sum",
                show_controls=False,
                window_anchor=(0.0, 1.0),
            ),
        ],
        controls_menu="Plot",
    )
    right: cayley_gl.Pane = grapher3d.open_pane(
        window,
        imguiio,
        surfaces,
        layers=[
            prism_layer(
                shown,
                window_anchor=(1.0, 1.0),
                selected_outer=lambda: outer.selected_term,
            ),
        ],
        view_state=surface_view,
        controls_menu="Surface view",
    )

    def sync() -> None:
        """Bring the left pane up to date with the problem, when it changed:
        the outer sum's limits, the exact reduced function, the curves."""
        nonlocal exact, exact_total, synced_key
        key: ProblemKey = (
            surface_view.current,
            shown.a,
            shown.b,
            shown.c,
            shown.d,
            shown.nx,
            shown.ny,
            shown.inner,
            shown.fraction_x,
            shown.fraction_y,
        )
        if key == synced_key:
            return
        if shown.inner is InnerVariable.Y:
            outer.a, outer.b, outer.n, outer.fraction = (
                shown.a,
                shown.b,
                shown.nx,
                shown.fraction_x,
            )
        else:
            outer.a, outer.b, outer.n, outer.fraction = (
                shown.c,
                shown.d,
                shown.ny,
                shown.fraction_y,
            )
        # the layer keys its terms on the limits, not on what the curve means
        outer.revision += 1
        exact = exact_reduced_function(
            surfaces[surface_view.current].fn,
            shown.a,
            shown.b,
            shown.c,
            shown.d,
            shown.inner,
        )
        exact_total, _ = exact_value(
            surfaces[surface_view.current].fn,
            shown.a,
            shown.b,
            shown.c,
            shown.d,
            shown.inner,
        )
        left.invalidate()
        synced_key = key

    def windows() -> None:
        fn: typing.Callable[[Real, Real], Real] = surfaces[surface_view.current].fn
        draw_problem_window(shown, fn, exact_total, window_anchor=(0.0, 0.0))
        # after the controls, so that this frame's panes draw this frame's problem
        sync()
        draw_inner_sum_window(
            shown,
            fn,
            outer.selected_term,
            window_anchor=(0.42, 1.0),
        )

    cayley_gl.run_panes(
        window,
        impl,
        imguiio,
        [left, right],
        split_layout,
        windows=windows,
    )


if typing.TYPE_CHECKING:
    # glfw's stubs type every window parameter as `_GLFWwindowPointerT`, which
    # does not exist at runtime: alias it for the annotations above.
    from glfw import _GLFWwindowPointerT

    GLFWWindow: typing.TypeAlias = _GLFWwindowPointerT
