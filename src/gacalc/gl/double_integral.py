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

"""Double-integral grapher: discrete prisms beside a reduced 1D integral.

The window is always split.  The right pane plots an authored ``f(x, y)``
over a rectangle ``[a, b] x [c, d]`` in the ``e_1, e_2`` plane (domain
``x`` to world ``x``, domain ``y`` to world ``z``, height ``f`` to world
``y``) as a surface and as a grid of constant-height prisms, one per
cell, whose volumes sum to the rectangle approximation.  The left pane
shows the reduced one-dimensional integral: ``g(x) = integral of f(x, y)
dy`` when the inner pass is in ``y``, or ``g(y)`` when it is in ``x``,
with its own rectangles.  The Controls menu sets the partition, the
limits, the inner variable and where in each cell ``f`` is sampled (a
fraction along the cell; the default is the beginning, the calc 1 left
Riemann sum analogue).  SymPy integrates in one direction then the
other; the rectangle sum and the exact value are shown as TeX billboards
via :mod:`gacalc.gl.labels`.  Negative ``f`` draws prisms downward from
the ground.

The pure core (partition, rectangle sum, the discrete reduced values
and the SymPy inner-then-outer integration) and the numpy geometry
builders need no GL context and are doctest-tested; only :func:`run`
opens a window.
"""

import dataclasses
import enum
import math
import types
import typing

import glfw
import numpy as np
import OpenGL.GL as GL
import sympy

import gacalc.gl.matrix_stack as ms
from gacalc.base import Real
from gacalc.gl import SHADER_DIR, cayley_gl, grapher3d
from gacalc.gl import _pipeline as _p
from gacalc.gl import labels as _labels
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


@dataclasses.dataclass(frozen=True)
class Integrand:
    """One graphed integrand: f(x, y), a label, a colour, and the LaTeX
    (authored in source) that the billboard renderer typesets.

    ``fn`` takes plain numbers, and no ``float`` casts, so SymPy can
    integrate it on symbols."""

    fn: typing.Callable[[Real, Real], Real]
    label: str
    color: Color
    latex: str


class InnerVariable(enum.Enum):
    """Which variable the inner (first) integral is over.

    ``Y`` integrates ``dy`` first, then ``dx``; ``X`` integrates ``dx``
    first, then ``dy``."""

    X = "x"
    Y = "y"


@dataclasses.dataclass
class View:
    """Which integrand is shown, the rectangle and partition, the sampling
    fractions, and the draw modes."""

    current: int = 0
    a: float = 0.0
    b: float = 2.0
    c: float = 0.0
    d: float = 2.0
    nx: int = 4
    ny: int = 4
    inner: InnerVariable = InnerVariable.Y
    fraction_x: float = 0.0
    fraction_y: float = 0.0
    show_prisms: bool = True
    show_surface: bool = False
    show_ground: bool = True
    show_labels: bool = True
    show_reduced_rectangles: bool = True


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


def build_reduced_curve(
    fn: typing.Callable[[Real, Real], Real],
    a: float,
    b: float,
    c: float,
    d: float,
    inner: InnerVariable,
    *,
    samples: int = 65,
    n_inner: int = 16,
    fraction: float = 0.0,
) -> tuple[np.ndarray, np.ndarray]:
    """``(outer values, reduced values)`` sampled over the outer range.
    The analytic SymPy reduced expression when it evaluates, otherwise
    the numeric inner sum :func:`reduced_at` at each sample.

    For ``f = x * y`` on ``[0, 1] x [0, 1]`` with the inner pass in
    ``y`` the reduced function is ``x / 2``:

    >>> f: typing.Callable[[Real, Real], Real] = lambda x, y: x * y
    >>> xs: np.ndarray
    >>> ys: np.ndarray
    >>> xs, ys = build_reduced_curve(f, 0.0, 1.0, 0.0, 1.0, InnerVariable.Y)
    >>> xs.shape, ys.shape, float(xs[-1]), float(ys[-1])
    ((65,), (65,), 1.0, 0.5)
    """
    reduced: sympy.Expr | None
    _total: sympy.Expr | None
    outer_sym: sympy.Symbol
    _inner_sym: sympy.Symbol
    _evaluated: bool
    reduced, _total, outer_sym, _inner_sym, _evaluated = _reduced_expression(
        fn, a, b, c, d, inner
    )
    lo: float
    hi: float
    if inner is InnerVariable.Y:
        lo, hi = a, b
    else:
        lo, hi = c, d
    xs: np.ndarray = np.linspace(lo, hi, samples, dtype=np.float64)
    if reduced is not None and not isinstance(reduced, sympy.Integral):
        try:
            evaluator: typing.Callable[[float], float] = sympy.lambdify(
                outer_sym, reduced, "math"
            )
            ys: np.ndarray = np.array(
                [float(evaluator(float(x))) for x in xs], dtype=np.float64
            )
            return xs, ys
        except Exception:
            pass
    ys = np.array(
        [
            reduced_at(fn, a, b, c, d, inner, float(x), n_inner, fraction=fraction)
            for x in xs
        ],
        dtype=np.float64,
    )
    return xs, ys


# ---------------------------------------------------------------------------
# Geometry.  Domain x -> world x, domain y -> world z, height -> world y.
# ---------------------------------------------------------------------------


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


def build_ground_rect(
    a: float, b: float, c: float, d: float, nx: int, ny: int
) -> np.ndarray:
    """The ground grid lines over ``[a, b] x [c, d]`` (GL_LINES), one
    line per cell edge.  A 2 by 2 partition has 12 segments:

    >>> build_ground_rect(0.0, 1.0, 0.0, 1.0, 2, 2).reshape(-1, 3).shape
    (24, 3)
    """
    xs: tuple[float, ...] = partition(a, b, nx)
    ys: tuple[float, ...] = partition(c, d, ny)
    verts: list[float] = []
    for j in range(ny + 1):
        for i in range(nx):
            verts.extend([xs[i], 0.0, ys[j], xs[i + 1], 0.0, ys[j]])
    for i in range(nx + 1):
        for j in range(ny):
            verts.extend([xs[i], 0.0, ys[j], xs[i], 0.0, ys[j + 1]])
    return np.array(verts, dtype=np.float32)


def build_surface_rect(
    fn: typing.Callable[[Real, Real], Real],
    a: float,
    b: float,
    c: float,
    d: float,
    nx: int,
    ny: int,
    color: Color,
) -> tuple[np.ndarray, np.ndarray]:
    """Two triangles per cell over ``[a, b] x [c, d]`` (GL_TRIANGLES),
    sampled at the grid nodes and shaded by height.  Returns
    ``(positions, colors)``.  A 1 by 1 partition is 6 vertices:

    >>> tilt: typing.Callable[[Real, Real], Real] = lambda x, y: x
    >>> positions: np.ndarray
    >>> colors: np.ndarray
    >>> positions, colors = build_surface_rect(
    ...     tilt, 0.0, 1.0, 0.0, 1.0, 1, 1, (1.0, 1.0, 1.0)
    ... )
    >>> positions.reshape(-1, 3).shape, colors.reshape(-1, 3).shape
    ((6, 3), (6, 3))
    """
    xs: tuple[float, ...] = partition(a, b, nx)
    ys: tuple[float, ...] = partition(c, d, ny)
    grid: list[list[tuple[float, float, float]]] = []
    lo: float = float("inf")
    hi: float = float("-inf")
    for x in xs:
        row: list[tuple[float, float, float]] = []
        for z in ys:
            y: float = _value_at(fn, x, z)
            lo = min(lo, y)
            hi = max(hi, y)
            row.append((x, y, z))
        grid.append(row)
    span: float = hi - lo if hi > lo else 1.0
    positions: list[float] = []
    colors: list[float] = []

    def emit(p: tuple[float, float, float]) -> None:
        scale: float = 0.3 + 0.7 * (p[1] - lo) / span
        positions.extend([p[0], p[1], p[2]])
        colors.extend([color[0] * scale, color[1] * scale, color[2] * scale])

    for i in range(nx):
        for j in range(ny):
            for corner_i, corner_j in (
                (i, j),
                (i + 1, j),
                (i + 1, j + 1),
                (i, j),
                (i + 1, j + 1),
                (i, j + 1),
            ):
                emit(grid[corner_i][corner_j])
    return (
        np.array(positions, dtype=np.float32),
        np.array(colors, dtype=np.float32),
    )


def build_reduced_rectangles(
    fn: typing.Callable[[Real, Real], Real],
    a: float,
    b: float,
    c: float,
    d: float,
    nx: int,
    ny: int,
    inner: InnerVariable,
    fx: float,
    fy: float,
    color: Color,
) -> tuple[np.ndarray, np.ndarray]:
    """One rectangle per outer cell, in the left pane's 2D plane (outer
    coordinate, height, ``z = 0``), with height the discrete reduced
    value at the outer sample point.  Returns ``(positions, colors)``.

    For ``f = x * y`` on ``[0, 1] x [0, 1]`` with a 2 by 2 partition and
    the inner pass in ``y`` the heights are ``0`` and ``0.125``:

    >>> f: typing.Callable[[Real, Real], Real] = lambda x, y: x * y
    >>> positions: np.ndarray
    >>> colors: np.ndarray
    >>> positions, colors = build_reduced_rectangles(
    ...     f, 0.0, 1.0, 0.0, 1.0, 2, 2, InnerVariable.Y, 0.0, 0.0, (1.0, 1.0, 1.0)
    ... )
    >>> positions.reshape(-1, 3).shape, colors.reshape(-1, 3).shape
    ((12, 3), (12, 3))
    >>> float(positions.reshape(-1, 3)[:, 1].max())
    0.125
    """
    heights: tuple[float, ...] = discrete_reduced_values(
        fn, a, b, c, d, nx, ny, inner, fx=fx, fy=fy
    )
    if inner is InnerVariable.Y:
        edges: tuple[float, ...] = partition(a, b, nx)
    else:
        edges = partition(c, d, ny)
    positions: list[float] = []
    colors: list[float] = []

    def emit(x: float, y: float, shade: float) -> None:
        positions.extend([x, y, 0.0])
        colors.extend([color[0] * shade, color[1] * shade, color[2] * shade])

    for k, h in enumerate(heights):
        x0: float
        x1: float
        x0, x1 = edges[k], edges[k + 1]
        emit(x0, 0.0, SIDE_SHADE)
        emit(x1, 0.0, SIDE_SHADE)
        emit(x1, h, 1.0)
        emit(x0, 0.0, SIDE_SHADE)
        emit(x1, h, 1.0)
        emit(x0, h, 1.0)
    return (
        np.array(positions, dtype=np.float32),
        np.array(colors, dtype=np.float32),
    )


def build_left_axes(lo: float, hi: float, lo_y: float, hi_y: float) -> np.ndarray:
    """The two axes of the left pane: the horizontal axis just above
    ``lo_y`` and the vertical axis just right of ``lo`` (GL_LINES), 4
    vertices.  Each is inset 2% of its span so the line falls inside the
    ortho bounds instead of on the window edge, where rasterization
    clips it entirely:

    >>> build_left_axes(0.0, 1.0, -0.1, 0.6).reshape(-1, 3).shape
    (4, 3)
    """
    inset_x: float = 0.02 * (hi - lo)
    inset_y: float = 0.02 * (hi_y - lo_y)
    return np.array(
        [
            lo,
            lo_y + inset_y,
            0.0,
            hi,
            lo_y + inset_y,
            0.0,
            lo + inset_x,
            lo_y,
            0.0,
            lo + inset_x,
            hi_y,
            0.0,
        ],
        dtype=np.float32,
    )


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
    uploaded_key: PrismKey | None = None


def prism_layer(
    state: DoubleIntegralState | None = None,
    window_title: str = "Prisms",
) -> grapher3d.Layer:
    """The layer that draws the prism approximation of the 3D grapher's current
    surface over ``[a, b] x [c, d]``, and lists the prisms and their sum in an
    ImGui window.

    Args:
        state: what to show; a fresh :class:`DoubleIntegralState` when omitted.
        window_title: the ImGui window's title (and its identity).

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
        key: PrismKey = current_key(drawn.tools)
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
        first_use: int = imgui.Cond_.first_use_ever.value
        imgui.set_next_window_pos(imgui.ImVec2(20.0, 40.0), first_use)
        imgui.set_next_window_size(imgui.ImVec2(720.0, 0.0), first_use)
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
# The program: a window, its GL objects, the input handlers and the loop.
# ---------------------------------------------------------------------------


@dataclasses.dataclass
class _Meshes:
    """The rebuildable VAOs and their vertex counts."""

    prism_vao: int
    prism_pos_vbo: int
    prism_color_vbo: int
    prism_count: int
    surface_vao: int
    surface_pos_vbo: int
    surface_color_vbo: int
    surface_count: int
    wire_vao: int
    wire_vbo: int
    wire_count: int
    ground_vao: int
    ground_vbo: int
    ground_count: int
    curve_vao: int
    curve_vbo: int
    curve_count: int
    rect_vao: int
    rect_pos_vbo: int
    rect_color_vbo: int
    rect_count: int
    axes_vao: int
    axes_vbo: int
    axes_count: int


def run(
    integrands: typing.Sequence[Integrand],
    title: str = "Double Integral Grapher",
) -> None:
    """Open the split window plotting ``integrands``, one at a time.

    The right pane orbits (left-drag / arrows / scroll); the left pane
    is the reduced integral.  The Function menu picks the integrand, the
    Controls menu sets the limits, the partition, the inner variable
    and the sampling fractions, and the View menu toggles the prisms
    (``P``), the surface (``S``), the ground, the reduced rectangles
    and the TeX labels (``L``).  F11 toggles fullscreen and Esc quits.
    """
    view: View = View()
    win_state: cayley_gl.WindowState = cayley_gl.WindowState()
    mouse_prev: tuple[float, float] | None = None

    window: "GLFWWindow"
    impl: "cayley_gl.GlfwRenderer"
    imguiio: "cayley_gl.imgui.IO"
    window, impl, imguiio = cayley_gl.setup(title)
    GL.glClearColor(0.07, 0.07, 0.09, 1.0)
    GL.glEnable(GL.GL_DEPTH_TEST)
    camera: _p.Camera = cayley_gl.make_camera(r=CAMERA_DISTANCE)
    cayley_gl.install_scroll(window, imguiio, camera)

    line_pipeline: _p.Pipeline = _p.build_pipeline(
        "uniform_color.vert",
        "passthrough.frag",
        shader_dir=SHADER_DIR,
        color=True,
    )
    tri_pipeline: _p.Pipeline = _p.build_pipeline(
        "per_vertex_color.vert",
        "passthrough.frag",
        shader_dir=SHADER_DIR,
        per_vertex_color=True,
    )
    label_renderer: _labels.LabelRenderer = _labels.LabelRenderer(SHADER_DIR)

    def dynamic_lines(verts: np.ndarray) -> tuple[int, int, int]:
        data: np.ndarray = np.ascontiguousarray(verts, dtype=np.float32)
        vbo: int = _p.make_vbo(data, usage=GL.GL_DYNAMIC_DRAW)
        vao: int = _p.make_vao(
            [
                _p.AttribSpec(
                    vbo=vbo,
                    location=line_pipeline.attr_position,
                    size=_p.floats_per_vertex,
                    layout=(0, 0),
                )
            ]
        )
        return vao, vbo, data.size // _p.floats_per_vertex

    def dynamic_triangles(
        positions: np.ndarray, colors: np.ndarray
    ) -> tuple[int, int, int, int]:
        pos: np.ndarray = np.ascontiguousarray(positions, dtype=np.float32)
        col: np.ndarray = np.ascontiguousarray(colors, dtype=np.float32)
        pos_vbo: int = _p.make_vbo(pos, usage=GL.GL_DYNAMIC_DRAW)
        color_vbo: int = _p.make_vbo(col, usage=GL.GL_DYNAMIC_DRAW)
        vao: int = _p.make_vao(
            [
                _p.AttribSpec(
                    vbo=pos_vbo,
                    location=tri_pipeline.attr_position,
                    size=_p.floats_per_vertex,
                    layout=(0, 0),
                ),
                _p.AttribSpec(
                    vbo=color_vbo,
                    location=tri_pipeline.attr_color,
                    size=_p.floats_per_color,
                    layout=(0, 0),
                ),
            ]
        )
        return vao, pos_vbo, color_vbo, pos.size // _p.floats_per_vertex

    def reupload(vbo: int, verts: np.ndarray) -> int:
        data: np.ndarray = np.ascontiguousarray(verts, dtype=np.float32)
        GL.glBindBuffer(GL.GL_ARRAY_BUFFER, vbo)
        GL.glBufferData(GL.GL_ARRAY_BUFFER, data.nbytes, data, GL.GL_DYNAMIC_DRAW)
        GL.glBindBuffer(GL.GL_ARRAY_BUFFER, 0)
        return data.size

    # The left pane's ortho bounds and the right pane's top height, from
    # the last rebuild; the label text for the current integrand.
    left_bounds: tuple[float, float, float, float] = (0.0, 2.0, 0.0, 2.0)
    right_top: float = 2.0
    approx_latex: str = ""
    exact_latex: str = ""
    reduced_latex: str = ""

    def build_all() -> _Meshes:
        nonlocal left_bounds, right_top, approx_latex, exact_latex, reduced_latex
        integrand: Integrand = integrands[view.current]
        fn: typing.Callable[[Real, Real], Real] = integrand.fn
        prism_pos: np.ndarray
        prism_col: np.ndarray
        prism_pos, prism_col = build_prisms(
            fn,
            view.a,
            view.b,
            view.c,
            view.d,
            view.nx,
            view.ny,
            view.fraction_x,
            view.fraction_y,
            integrand.color,
        )
        surf_pos: np.ndarray
        surf_col: np.ndarray
        surf_pos, surf_col = build_surface_rect(
            fn,
            view.a,
            view.b,
            view.c,
            view.d,
            view.nx,
            view.ny,
            integrand.color,
        )
        wire: np.ndarray = build_prism_wireframe(
            fn,
            view.a,
            view.b,
            view.c,
            view.d,
            view.nx,
            view.ny,
            view.fraction_x,
            view.fraction_y,
        )
        ground: np.ndarray = build_ground_rect(
            view.a, view.b, view.c, view.d, view.nx, view.ny
        )
        curve_xs: np.ndarray
        curve_ys: np.ndarray
        curve_xs, curve_ys = build_reduced_curve(
            fn,
            view.a,
            view.b,
            view.c,
            view.d,
            view.inner,
            n_inner=max(view.nx, view.ny),
            fraction=view.fraction_y
            if view.inner is InnerVariable.Y
            else view.fraction_x,
        )
        curve: np.ndarray = np.stack(
            [curve_xs, curve_ys, np.zeros_like(curve_xs)], axis=1
        )
        rect_pos: np.ndarray
        rect_col: np.ndarray
        rect_pos, rect_col = build_reduced_rectangles(
            fn,
            view.a,
            view.b,
            view.c,
            view.d,
            view.nx,
            view.ny,
            view.inner,
            view.fraction_x,
            view.fraction_y,
            integrand.color,
        )
        lo: float
        hi: float
        if view.inner is InnerVariable.Y:
            lo, hi = view.a, view.b
        else:
            lo, hi = view.c, view.d
        y_lo: float = float(curve_ys.min())
        y_hi: float = float(curve_ys.max())
        pad_x: float = 0.1 * (hi - lo)
        pad_y: float = 0.1 * (y_hi - y_lo) if y_hi > y_lo else 1.0
        left_bounds = (lo - pad_x, hi + pad_x, y_lo - pad_y, y_hi + pad_y)
        axes: np.ndarray = build_left_axes(*left_bounds)
        prism_vao: int
        prism_pos_vbo: int
        prism_color_vbo: int
        prism_count: int
        prism_vao, prism_pos_vbo, prism_color_vbo, prism_count = dynamic_triangles(
            prism_pos, prism_col
        )
        surf_vao: int
        surf_pos_vbo: int
        surf_color_vbo: int
        surf_count: int
        surf_vao, surf_pos_vbo, surf_color_vbo, surf_count = dynamic_triangles(
            surf_pos, surf_col
        )
        wire_vao: int
        wire_vbo: int
        wire_count: int
        wire_vao, wire_vbo, wire_count = dynamic_lines(wire)
        ground_vao: int
        ground_vbo: int
        ground_count: int
        ground_vao, ground_vbo, ground_count = dynamic_lines(ground)
        curve_vao: int
        curve_vbo: int
        curve_count: int
        curve_vao, curve_vbo, curve_count = dynamic_lines(curve)
        rect_vao: int
        rect_pos_vbo: int
        rect_color_vbo: int
        rect_count: int
        rect_vao, rect_pos_vbo, rect_color_vbo, rect_count = dynamic_triangles(
            rect_pos, rect_col
        )
        axes_vao: int
        axes_vbo: int
        axes_count: int
        axes_vao, axes_vbo, axes_count = dynamic_lines(axes)
        heights: np.ndarray = np.array(
            [
                _value_at(fn, x, z)
                for x in np.linspace(view.a, view.b, view.nx + 1)
                for z in np.linspace(view.c, view.d, view.ny + 1)
            ]
        )
        right_top = float(max(1.0, heights.max() if heights.size else 1.0))
        approx: float = rectangle_sum(
            fn,
            view.a,
            view.b,
            view.c,
            view.d,
            view.nx,
            view.ny,
            fx=view.fraction_x,
            fy=view.fraction_y,
        )
        approx_latex = rf"\mathrm{{rectangle\ sum}} = {approx:.6g}"
        exact_num: float | None
        exact_expr: sympy.Expr | None
        exact_num, exact_expr = exact_value(
            fn, view.a, view.b, view.c, view.d, view.inner
        )
        if exact_expr is not None:
            exact_latex = rf"\mathrm{{exact}} = {sympy.latex(exact_expr)}"
            if exact_num is not None:
                exact_latex += rf" = {exact_num:.6g}"
        else:
            exact_latex = r"\mathrm{exact} = ?"
        reduced: sympy.Expr | None
        _total: sympy.Expr | None
        _outer_sym: sympy.Symbol
        _inner_sym: sympy.Symbol
        _evaluated: bool
        reduced, _total, _outer_sym, _inner_sym, _evaluated = _reduced_expression(
            fn, view.a, view.b, view.c, view.d, view.inner
        )
        var_name: str = "x" if view.inner is InnerVariable.Y else "y"
        inner_name: str = "y" if view.inner is InnerVariable.Y else "x"
        if reduced is not None:
            reduced_latex = rf"g({var_name}) = {sympy.latex(reduced)}"
        else:
            reduced_latex = (
                rf"g({var_name}) = \int_{{{inner_name}}} f({var_name}, {inner_name})"
                rf"\, d{inner_name}"
            )
        return _Meshes(
            prism_vao=prism_vao,
            prism_pos_vbo=prism_pos_vbo,
            prism_color_vbo=prism_color_vbo,
            prism_count=prism_count,
            surface_vao=surf_vao,
            surface_pos_vbo=surf_pos_vbo,
            surface_color_vbo=surf_color_vbo,
            surface_count=surf_count,
            wire_vao=wire_vao,
            wire_vbo=wire_vbo,
            wire_count=wire_count,
            ground_vao=ground_vao,
            ground_vbo=ground_vbo,
            ground_count=ground_count,
            curve_vao=curve_vao,
            curve_vbo=curve_vbo,
            curve_count=curve_count,
            rect_vao=rect_vao,
            rect_pos_vbo=rect_pos_vbo,
            rect_color_vbo=rect_color_vbo,
            rect_count=rect_count,
            axes_vao=axes_vao,
            axes_vbo=axes_vbo,
            axes_count=axes_count,
        )

    meshes: _Meshes = build_all()
    built_key: tuple[
        int, float, float, float, float, int, int, InnerVariable, float, float
    ] = (
        view.current,
        view.a,
        view.b,
        view.c,
        view.d,
        view.nx,
        view.ny,
        view.inner,
        view.fraction_x,
        view.fraction_y,
    )

    def rebuild_if_needed() -> None:
        nonlocal meshes, built_key, left_bounds, right_top
        nonlocal approx_latex, exact_latex, reduced_latex
        key: tuple[
            int, float, float, float, float, int, int, InnerVariable, float, float
        ] = (
            view.current,
            view.a,
            view.b,
            view.c,
            view.d,
            view.nx,
            view.ny,
            view.inner,
            view.fraction_x,
            view.fraction_y,
        )
        if key == built_key:
            return
        integrand: Integrand = integrands[view.current]
        fn: typing.Callable[[Real, Real], Real] = integrand.fn
        prism_pos: np.ndarray
        prism_col: np.ndarray
        prism_pos, prism_col = build_prisms(
            fn,
            view.a,
            view.b,
            view.c,
            view.d,
            view.nx,
            view.ny,
            view.fraction_x,
            view.fraction_y,
            integrand.color,
        )
        surf_pos: np.ndarray
        surf_col: np.ndarray
        surf_pos, surf_col = build_surface_rect(
            fn,
            view.a,
            view.b,
            view.c,
            view.d,
            view.nx,
            view.ny,
            integrand.color,
        )
        wire: np.ndarray = build_prism_wireframe(
            fn,
            view.a,
            view.b,
            view.c,
            view.d,
            view.nx,
            view.ny,
            view.fraction_x,
            view.fraction_y,
        )
        ground: np.ndarray = build_ground_rect(
            view.a, view.b, view.c, view.d, view.nx, view.ny
        )
        curve_xs: np.ndarray
        curve_ys: np.ndarray
        curve_xs, curve_ys = build_reduced_curve(
            fn,
            view.a,
            view.b,
            view.c,
            view.d,
            view.inner,
            n_inner=max(view.nx, view.ny),
            fraction=view.fraction_y
            if view.inner is InnerVariable.Y
            else view.fraction_x,
        )
        curve: np.ndarray = np.stack(
            [curve_xs, curve_ys, np.zeros_like(curve_xs)], axis=1
        )
        rect_pos: np.ndarray
        rect_col: np.ndarray
        rect_pos, rect_col = build_reduced_rectangles(
            fn,
            view.a,
            view.b,
            view.c,
            view.d,
            view.nx,
            view.ny,
            view.inner,
            view.fraction_x,
            view.fraction_y,
            integrand.color,
        )
        lo: float
        hi: float
        if view.inner is InnerVariable.Y:
            lo, hi = view.a, view.b
        else:
            lo, hi = view.c, view.d
        y_lo: float = float(curve_ys.min())
        y_hi: float = float(curve_ys.max())
        pad_x: float = 0.1 * (hi - lo)
        pad_y: float = 0.1 * (y_hi - y_lo) if y_hi > y_lo else 1.0
        left_bounds = (
            lo - pad_x,
            hi + pad_x,
            y_lo - pad_y,
            y_hi + pad_y,
        )
        meshes.prism_count = (
            reupload(meshes.prism_pos_vbo, prism_pos) // _p.floats_per_vertex
        )
        reupload(meshes.prism_color_vbo, prism_col)
        meshes.surface_count = (
            reupload(meshes.surface_pos_vbo, surf_pos) // _p.floats_per_vertex
        )
        reupload(meshes.surface_color_vbo, surf_col)
        meshes.wire_count = reupload(meshes.wire_vbo, wire) // _p.floats_per_vertex
        meshes.ground_count = (
            reupload(meshes.ground_vbo, ground) // _p.floats_per_vertex
        )
        meshes.curve_count = reupload(meshes.curve_vbo, curve) // _p.floats_per_vertex
        meshes.rect_count = (
            reupload(meshes.rect_pos_vbo, rect_pos) // _p.floats_per_vertex
        )
        reupload(meshes.rect_color_vbo, rect_col)
        reupload(meshes.axes_vbo, build_left_axes(*left_bounds))
        meshes.axes_count = 4
        built_key = key
        heights: np.ndarray = np.array(
            [
                _value_at(fn, x, z)
                for x in np.linspace(view.a, view.b, view.nx + 1)
                for z in np.linspace(view.c, view.d, view.ny + 1)
            ]
        )
        right_top = float(max(1.0, heights.max() if heights.size else 1.0))
        approx: float = rectangle_sum(
            fn,
            view.a,
            view.b,
            view.c,
            view.d,
            view.nx,
            view.ny,
            fx=view.fraction_x,
            fy=view.fraction_y,
        )
        approx_latex = rf"\mathrm{{rectangle\ sum}} = {approx:.6g}"
        exact_num: float | None
        exact_expr: sympy.Expr | None
        exact_num, exact_expr = exact_value(
            fn, view.a, view.b, view.c, view.d, view.inner
        )
        if exact_expr is not None:
            exact_latex = rf"\mathrm{{exact}} = {sympy.latex(exact_expr)}"
            if exact_num is not None:
                exact_latex += rf" = {exact_num:.6g}"
        else:
            exact_latex = r"\mathrm{exact} = ?"
        reduced: sympy.Expr | None
        _total: sympy.Expr | None
        _outer_sym: sympy.Symbol
        _inner_sym: sympy.Symbol
        _evaluated: bool
        reduced, _total, _outer_sym, _inner_sym, _evaluated = _reduced_expression(
            fn, view.a, view.b, view.c, view.d, view.inner
        )
        var_name: str = "x" if view.inner is InnerVariable.Y else "y"
        inner_name: str = "y" if view.inner is InnerVariable.Y else "x"
        if reduced is not None:
            reduced_latex = rf"g({var_name}) = {sympy.latex(reduced)}"
        else:
            reduced_latex = (
                rf"g({var_name}) = \int_{{{inner_name}}} f({var_name}, {inner_name})"
                rf"\, d{inner_name}"
            )

    def draw_lines(vao: int, count: int, color: Color, mode: int) -> None:
        GL.glUseProgram(line_pipeline.program)
        GL.glBindVertexArray(vao)
        GL.glUniform3f(line_pipeline.u_color, *color)
        _p.set_uniforms(line_pipeline.u_m, line_pipeline.u_v, line_pipeline.u_p)
        GL.glDrawArrays(mode, 0, count)

    def draw_triangles(vao: int, count: int) -> None:
        GL.glUseProgram(tri_pipeline.program)
        GL.glBindVertexArray(vao)
        _p.set_uniforms(tri_pipeline.u_m, tri_pipeline.u_v, tri_pipeline.u_p)
        GL.glDrawArrays(GL.GL_TRIANGLES, 0, count)

    def select(index: int) -> None:
        view.current = index

    def toggle_prisms() -> None:
        view.show_prisms = not view.show_prisms

    def toggle_surface() -> None:
        view.show_surface = not view.show_surface

    def toggle_ground() -> None:
        view.show_ground = not view.show_ground

    def toggle_rectangles() -> None:
        view.show_reduced_rectangles = not view.show_reduced_rectangles

    def toggle_labels() -> None:
        view.show_labels = not view.show_labels

    def set_inner(inner: InnerVariable) -> None:
        view.inner = inner

    def imgui_menubar() -> None:
        if not imgui.begin_main_menu_bar():
            return
        if imgui.begin_menu("File", True):
            cayley_gl.menu_action(
                "Quit",
                "Esc",
                lambda: glfw.set_window_should_close(window, True),
            )
            imgui.end_menu()
        if imgui.begin_menu("Function", True):
            idx: int
            integrand: Integrand
            for idx, integrand in enumerate(integrands):
                imgui.push_id(idx)
                cayley_gl.menu_action(
                    integrand.label,
                    "",
                    lambda i=idx: select(i),
                    selected=(idx == view.current),
                )
                imgui.pop_id()
            imgui.end_menu()
        if imgui.begin_menu("Controls", True):
            _, view.a = imgui.slider_float("a (x min)", view.a, -5.0, 5.0)
            _, view.b = imgui.slider_float("b (x max)", view.b, -5.0, 5.0)
            _, view.c = imgui.slider_float("c (y min)", view.c, -5.0, 5.0)
            _, view.d = imgui.slider_float("d (y max)", view.d, -5.0, 5.0)
            _, view.nx = imgui.slider_int("nx", view.nx, 1, 16)
            _, view.ny = imgui.slider_int("ny", view.ny, 1, 16)
            _, view.fraction_x = imgui.slider_float(
                "Sample fraction along x", view.fraction_x, 0.0, 1.0
            )
            _, view.fraction_y = imgui.slider_float(
                "Sample fraction along y", view.fraction_y, 0.0, 1.0
            )
            cayley_gl.menu_action(
                "Inner dy, then dx",
                "",
                lambda: set_inner(InnerVariable.Y),
                selected=(view.inner is InnerVariable.Y),
            )
            cayley_gl.menu_action(
                "Inner dx, then dy",
                "",
                lambda: set_inner(InnerVariable.X),
                selected=(view.inner is InnerVariable.X),
            )
            imgui.end_menu()
        if imgui.begin_menu("View", True):
            cayley_gl.menu_action(
                "Prisms",
                "P",
                toggle_prisms,
                selected=view.show_prisms,
            )
            cayley_gl.menu_action(
                "Surface",
                "S",
                toggle_surface,
                selected=view.show_surface,
            )
            cayley_gl.menu_action(
                "Ground",
                "",
                toggle_ground,
                selected=view.show_ground,
            )
            cayley_gl.menu_action(
                "Reduced rectangles",
                "R",
                toggle_rectangles,
                selected=view.show_reduced_rectangles,
            )
            cayley_gl.menu_action(
                "Labels",
                "L",
                toggle_labels,
                selected=view.show_labels,
            )
            cayley_gl.menu_action(
                "Fullscreen",
                "F11",
                lambda: cayley_gl.toggle_fullscreen(window, win_state),
                selected=win_state.fullscreen,
            )
            imgui.end_menu()
        imgui.end_main_menu_bar()

    def on_key(
        window: "GLFWWindow",
        key: int,
        scancode: int,
        action: int,
        mods: int,
    ) -> None:
        cayley_gl.common_key(window, win_state, key, action)
        if action != glfw.PRESS:
            return
        match key:
            case glfw.KEY_P:
                toggle_prisms()
            case glfw.KEY_S:
                toggle_surface()
            case glfw.KEY_R:
                toggle_rectangles()
            case glfw.KEY_L:
                toggle_labels()
            case _:
                pass  # every other key is handled by common_key or ignored

    def orbit_input_right(
        left_w: int,
    ) -> tuple[float, float] | None:
        """Arrow keys orbit from anywhere; left-drag orbits only when the
        cursor is over the right pane.  Returns the new mouse pos, or None
        when the button is up."""
        if glfw.get_key(window, glfw.KEY_RIGHT) == glfw.PRESS:
            camera.rot_y -= math.radians(1.0)
        if glfw.get_key(window, glfw.KEY_LEFT) == glfw.PRESS:
            camera.rot_y += math.radians(1.0)
        if glfw.get_key(window, glfw.KEY_UP) == glfw.PRESS:
            camera.rot_x -= math.radians(1.0)
        if glfw.get_key(window, glfw.KEY_DOWN) == glfw.PRESS:
            camera.rot_x += math.radians(1.0)
        new_pos: tuple[float, float] | None = glfw.get_cursor_pos(window)
        if (
            glfw.PRESS == glfw.get_mouse_button(window, glfw.MOUSE_BUTTON_LEFT)
            and new_pos is not None
            and mouse_prev is not None
            and not imguiio.want_capture_mouse
            and new_pos[0] >= float(left_w)
        ):
            camera.rot_y -= 0.2 * math.radians(1.0) * (new_pos[0] - mouse_prev[0])
            camera.rot_x += 0.2 * math.radians(1.0) * (new_pos[1] - mouse_prev[1])
        else:
            new_pos = None
        camera.rot_x = max(-math.pi / 2.0, min(math.pi / 2.0, camera.rot_x))
        return new_pos

    def draw_left_labels() -> None:
        v_m: np.ndarray = ms.get_current_matrix(ms.MatrixStack.view)
        p_m: np.ndarray = ms.get_current_matrix(ms.MatrixStack.projection)
        label_renderer.begin(v_m, p_m, (current_left_w, current_h))
        var_name: str = "x" if view.inner is InnerVariable.Y else "y"
        label_renderer.draw(
            reduced_latex,
            (current_left_bounds[0], current_left_bounds[3], 0.0),
        )
        label_renderer.draw(
            var_name,
            (current_left_bounds[1], current_left_bounds[2], 0.0),
        )
        label_renderer.draw(
            "g",
            (
                current_left_bounds[0]
                - 0.05 * (current_left_bounds[1] - current_left_bounds[0]),
                current_left_bounds[3],
                0.0,
            ),
            height_px=32.0,
        )
        label_renderer.end()

    def draw_right_labels() -> None:
        v_m: np.ndarray = ms.get_current_matrix(ms.MatrixStack.view)
        p_m: np.ndarray = ms.get_current_matrix(ms.MatrixStack.projection)
        label_renderer.begin(v_m, p_m, (current_right_w, current_h))
        label_renderer.draw("x", (view.b + 0.4, 0.0, view.c))
        label_renderer.draw("y", (view.a, 0.0, view.d + 0.4))
        label_renderer.draw("z", (view.a, right_top + 0.4, view.c))
        label_renderer.draw(
            integrands[view.current].latex, (view.a, right_top + 1.2, view.c)
        )
        label_renderer.draw(
            approx_latex, ((view.a + view.b) / 2.0, -1.2, (view.c + view.d) / 2.0)
        )
        label_renderer.draw(
            exact_latex,
            ((view.a + view.b) / 2.0, -2.2, (view.c + view.d) / 2.0),
        )
        label_renderer.end()

    current_left_w: int = 0
    current_right_w: int = 0
    current_h: int = 0
    current_left_bounds: tuple[float, float, float, float] = (0.0, 2.0, 0.0, 2.0)

    def frame(w: int, h: int) -> None:
        nonlocal mouse_prev, current_left_w, current_right_w, current_h
        nonlocal current_left_bounds

        def clear_pane(x: int, pane_w: int) -> None:
            # glClear ignores the viewport and clears the whole
            # framebuffer, so a per-pane clear needs the scissor test
            # or it wipes the other pane's just-drawn pixels.
            GL.glEnable(GL.GL_SCISSOR_TEST)
            GL.glScissor(x, 0, pane_w, h)
            GL.glClear(int(GL.GL_COLOR_BUFFER_BIT | GL.GL_DEPTH_BUFFER_BIT))
            GL.glDisable(GL.GL_SCISSOR_TEST)

        view.b = max(view.b, view.a + 0.1)
        view.d = max(view.d, view.c + 0.1)
        view.nx = max(1, view.nx)
        view.ny = max(1, view.ny)
        rebuild_if_needed()
        current_left_bounds = left_bounds
        current_left_w = int(w * LEFT_FRACTION)
        current_right_w = w - current_left_w
        current_h = h
        mouse_prev = orbit_input_right(current_left_w)
        # Left pane: the reduced integral, ortho, auto-fit.
        GL.glViewport(0, 0, current_left_w, h)
        clear_pane(0, current_left_w)
        ms.set_to_identity_matrix(ms.MatrixStack.model)
        ms.set_to_identity_matrix(ms.MatrixStack.view)
        ms.set_to_identity_matrix(ms.MatrixStack.projection)
        ms.ortho(
            left=current_left_bounds[0],
            right=current_left_bounds[1],
            bottom=current_left_bounds[2],
            top=current_left_bounds[3],
            near=0.0,
            far=550.0,
        )
        ms.translate(ms.MatrixStack.view, 0.0, 0.0, -100.0)
        draw_lines(meshes.axes_vao, meshes.axes_count, (0.6, 0.6, 0.72), GL.GL_LINES)
        if view.show_reduced_rectangles:
            draw_triangles(meshes.rect_vao, meshes.rect_count)
        draw_lines(
            meshes.curve_vao,
            meshes.curve_count,
            integrands[view.current].color,
            GL.GL_LINE_STRIP,
        )
        if view.show_labels and label_renderer.available:
            draw_left_labels()
        # Right pane: the prisms and surface, orbit perspective.
        GL.glViewport(current_left_w, 0, current_right_w, h)
        clear_pane(current_left_w, current_right_w)
        cayley_gl.setup_orbit_view(camera, current_right_w, h)
        if view.show_ground:
            draw_lines(
                meshes.ground_vao, meshes.ground_count, (0.6, 0.6, 0.72), GL.GL_LINES
            )
        if view.show_surface:
            draw_triangles(meshes.surface_vao, meshes.surface_count)
        if view.show_prisms:
            draw_triangles(meshes.prism_vao, meshes.prism_count)
            draw_lines(
                meshes.wire_vao,
                meshes.wire_count,
                integrands[view.current].color,
                GL.GL_LINES,
            )
        if view.show_labels and label_renderer.available:
            draw_right_labels()

    glfw.set_key_callback(window, on_key)
    t_prev: float = glfw.get_time()
    while not glfw.window_should_close(window):
        t_prev = cayley_gl.begin_frame(impl, t_prev)
        imgui_menubar()
        w: int
        h: int
        w, h = cayley_gl.clear_viewport(window)
        frame(w, h)
        cayley_gl.end_frame(window, impl)
    label_renderer.cleanup()
    cayley_gl.shutdown()
