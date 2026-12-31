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

The right pane is :mod:`gacalc.gl.grapher3d` plotting ``f`` in its right-handed
plot (domain ``x`` to world ``x``, domain ``y`` to world minus ``z``, height to
world ``y``: :func:`in_world`), with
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
import functools
import math
import types
import typing

import numpy as np
import OpenGL.GL as GL
import sympy

from gacalc.base import Real
from gacalc.gl import (
    cayley_gl,
    gl_state,
    grapher2d,
    grapher3d,
    integral_approximation,
    labels,
)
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


#: One limit of integration: a number, or a function of the other variable
#: (an inner limit that follows a curve).  A function is ordinary Python with
#: no ``float`` casts, so that SymPy can read it too.
Bound: typing.TypeAlias = float | typing.Callable[[Real], Real]


@dataclasses.dataclass(frozen=True)
class Region:
    """A region of the plane bounded by two curves, as an iterated integral
    describes it: the outer variable runs over ``[outer_low, outer_high]``, and
    at each of its values the inner variable runs from ``lower`` to ``upper``
    there.

    The triangle under the line ``y = x``, for ``x`` from 0 to 2:

    >>> under_line: Region = Region(
    ...     label="under y = x",
    ...     lower=lambda x: 0 * x,
    ...     upper=lambda x: x,
    ...     outer_low=0.0,
    ...     outer_high=2.0,
    ... )
    >>> under_line.inner
    <InnerVariable.Y: 'y'>
    """

    label: str
    lower: typing.Callable[[Real], Real]
    upper: typing.Callable[[Real], Real]
    outer_low: float
    outer_high: float
    #: The variable the two curves bound: ``Y`` for ``y`` between functions of
    #: ``x``.
    inner: InnerVariable = InnerVariable.Y
    #: The same region described for the other order of integration, where the
    #: author wrote one.
    other_order: "Region | None" = None


def _is_number(bound: Bound) -> typing.TypeIs[float]:
    return isinstance(bound, (int, float))


def bound_at(bound: Bound, other: float) -> float:
    """The limit's value where the other variable is ``other``.

    >>> bound_at(2.0, 5.0)
    2.0
    >>> bound_at(lambda x: x * x, 3.0)
    9.0
    """
    return bound if _is_number(bound) else float(bound(other))


def bound_expression(bound: Bound, other: sympy.Symbol) -> sympy.Expr:
    """The limit as a SymPy expression in the other variable; a number that is
    not whole becomes a fraction.

    >>> x: sympy.Symbol = sympy.Symbol("x", real=True)
    >>> bound_expression(0.5, x)
    1/2
    >>> bound_expression(lambda x: 2 * x, x)
    2*x
    """
    return (
        sympy.Rational(str(bound)) if _is_number(bound) else sympy.sympify(bound(other))
    )


def _fixed(bound: Bound) -> float:
    """An outer limit, which must be a number."""
    if not _is_number(bound):
        raise ValueError("only the inner pair of limits may be functions")
    return bound


# ---------------------------------------------------------------------------
# Pure core: partition, rectangle sum, discrete reduced values, SymPy.
# ---------------------------------------------------------------------------


def _value_at(fn: typing.Callable[[Real, Real], Real], x: float, y: float) -> float:
    return float(fn(x, y))


def rectangle_sum(
    fn: typing.Callable[[Real, Real], Real],
    a: Bound,
    b: Bound,
    c: Bound,
    d: Bound,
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
    return prism_sum(prism_terms(fn, a, b, c, d, nx, ny, fx, fy))


def discrete_reduced_values(
    fn: typing.Callable[[Real, Real], Real],
    a: Bound,
    b: Bound,
    c: Bound,
    d: Bound,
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
    terms: tuple[PrismTerm, ...] = prism_terms(fn, a, b, c, d, nx, ny, fx, fy)
    if inner is InnerVariable.Y:
        return tuple(
            math.fsum(term.height * term.width_y for term in terms if term.i == i)
            for i in range(nx)
        )
    return tuple(
        math.fsum(term.height * term.width_x for term in terms if term.j == j)
        for j in range(ny)
    )


def discrete_reduced_sum(
    fn: typing.Callable[[Real, Real], Real],
    a: Bound,
    b: Bound,
    c: Bound,
    d: Bound,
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
    outer_width: float = (
        (_fixed(b) - _fixed(a)) / nx
        if inner is InnerVariable.Y
        else (_fixed(d) - _fixed(c)) / ny
    )
    return outer_width * sum(values)


def reduced_at(
    fn: typing.Callable[[Real, Real], Real],
    a: Bound,
    b: Bound,
    c: Bound,
    d: Bound,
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
    low: float
    high: float
    low, high = (
        (bound_at(c, outer_value), bound_at(d, outer_value))
        if inner is InnerVariable.Y
        else (bound_at(a, outer_value), bound_at(b, outer_value))
    )
    edges: tuple[float, ...] = partition(low, high, n_inner)
    width: float = (high - low) / n_inner

    def value(inner_value: float) -> float:
        return (
            _value_at(fn, outer_value, inner_value)
            if inner is InnerVariable.Y
            else _value_at(fn, inner_value, outer_value)
        )

    return width * sum(value(edges[k] + fraction * width) for k in range(n_inner))


#: Cache of SymPy results, keyed by ``(id(fn), a, b, c, d, inner)``; a limit that
#: is a function is its own key.
_REDUCED_CACHE: dict[
    tuple[int, Bound, Bound, Bound, Bound, InnerVariable],
    tuple[sympy.Expr | None, sympy.Expr | None, sympy.Symbol, sympy.Symbol, bool],
] = {}


def _reduced_expression(
    fn: typing.Callable[[Real, Real], Real],
    a: Bound,
    b: Bound,
    c: Bound,
    d: Bound,
    inner: InnerVariable,
) -> tuple[sympy.Expr | None, sympy.Expr | None, sympy.Symbol, sympy.Symbol, bool]:
    """``(reduced, total, outer_symbol, inner_symbol, evaluated)``: the
    inner integral of ``fn`` on symbols, then the outer integral of the
    reduced expression.  Unevaluated ``Integral`` objects stand in where
    ``sympy.integrate`` cannot evaluate; ``(None, None, ...)`` where
    ``fn`` cannot be called on symbols at all.  Cached per function,
    region and inner variable."""
    key: tuple[int, Bound, Bound, Bound, Bound, InnerVariable] = (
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

    if inner is InnerVariable.Y:
        inner_sym: sympy.Symbol = y_sym
        outer_sym: sympy.Symbol = x_sym
        inner_range: tuple[sympy.Symbol, sympy.Expr, sympy.Expr] = (
            y_sym,
            bound_expression(c, x_sym),
            bound_expression(d, x_sym),
        )
        outer_range: tuple[sympy.Symbol, sympy.Expr, sympy.Expr] = (
            x_sym,
            bound_expression(a, y_sym),
            bound_expression(b, y_sym),
        )
    else:
        inner_sym = x_sym
        outer_sym = y_sym
        inner_range = (x_sym, bound_expression(a, y_sym), bound_expression(b, y_sym))
        outer_range = (y_sym, bound_expression(c, x_sym), bound_expression(d, x_sym))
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


def _tex(expr: sympy.Basic) -> str:
    """SymPy's LaTeX for ``expr`` with every multiplication a literal ``*``."""
    return sympy.latex(expr, mul_symbol=" * ")


def _plain(expr: sympy.Basic) -> str:
    """``expr`` as plain text, with ``^`` for a power and a spaced ``*``."""
    return sympy.sstr(expr).replace("**", "^").replace("*", " * ")


#: One variable of an iterated integral with its limits: ``(symbol, low, high)``.
#: The limits are expressions, so that an inner limit may depend on the outer
#: variable.
Limits: typing.TypeAlias = tuple[sympy.Symbol, sympy.Expr, sympy.Expr]


def iterated_integral_latex(
    integrand: sympy.Expr,
    outer: Limits,
    inner: Limits,
) -> str:
    """The iterated integral of ``integrand``, inner integral first, as LaTeX.

    >>> x: sympy.Symbol
    >>> y: sympy.Symbol
    >>> x, y = sympy.symbols("x y", real=True)
    >>> zero: sympy.Expr = sympy.Integer(0)
    >>> two: sympy.Expr = sympy.Integer(2)
    >>> print(iterated_integral_latex(x * y, (x, zero, two), (y, zero, two)))
    \\int_{0}^{2} \\int_{0}^{2} x * y \\, dy \\, dx

    An inner limit may be a formula in the outer variable:

    >>> print(iterated_integral_latex(x * y, (x, zero, two), (y, x**2, 2 * x)))
    \\int_{0}^{2} \\int_{x^{2}}^{2 * x} x * y \\, dy \\, dx
    """
    return (
        f"\\int_{{{_tex(outer[1])}}}^{{{_tex(outer[2])}}} "
        f"{single_integral_latex(_tex(integrand), inner)} \\, d{_tex(outer[0])}"
    )


def single_integral_latex(integrand_latex: str, limits: Limits) -> str:
    """The integral of an integrand already in LaTeX over one variable.

    >>> y: sympy.Symbol = sympy.Symbol("y", real=True)
    >>> half: sympy.Expr = sympy.Rational(1, 2)
    >>> print(single_integral_latex("g(y)", (y, sympy.Integer(0), half)))
    \\int_{0}^{\\frac{1}{2}} g(y) \\, dy
    """
    return (
        f"\\int_{{{_tex(limits[1])}}}^{{{_tex(limits[2])}}} "
        f"{integrand_latex} \\, d{_tex(limits[0])}"
    )


#: What stands in for a closed form SymPy could not find.
NO_CLOSED_FORM_LATEX: str = "\\text{(no closed form)}"
NO_CLOSED_FORM_TEXT: str = "(no closed form)"


@dataclasses.dataclass(frozen=True)
class ContinuousFormulas:
    """The continuous problem the prisms approximate, written out: as LaTeX for
    the left pane, and as plain text for an image that cannot typeset it."""

    #: The iterated integral with its limits and integrand, and its value.
    iterated: str
    #: The reduced function the left pane plots: its name, the inner integral
    #: that defines it, and its closed form.
    reduced: str
    #: The outer integral of the reduced function, and its value.
    outer: str
    #: The inner sum the discrete curve plots.
    inner_sum: str
    #: The two curves' names, for their captions: ``g(x)`` and ``G(x)``.
    reduced_name: str
    inner_sum_name: str
    #: The first three, as plain text.
    text: tuple[str, str, str]


def continuous_formulas(
    fn: typing.Callable[[Real, Real], Real],
    a: Bound,
    b: Bound,
    c: Bound,
    d: Bound,
    inner: InnerVariable,
) -> ContinuousFormulas | None:
    """The formulas of the double integral of ``fn`` over ``[a, b] x [c, d]``,
    integrating over ``inner`` first; None where ``fn`` cannot be called on
    symbols.

    >>> f: typing.Callable[[Real, Real], Real] = lambda x, y: x * y
    >>> shown: ContinuousFormulas | None = continuous_formulas(
    ...     f, 0.0, 2.0, 0.0, 2.0, InnerVariable.Y
    ... )
    >>> assert shown is not None
    >>> print(shown.iterated)
    \\int_{0}^{2} \\int_{0}^{2} x * y \\, dy \\, dx = 4
    >>> print(shown.reduced)
    g(x) = \\int_{0}^{2} x * y \\, dy = 2 * x
    >>> print(shown.outer)
    \\int_{0}^{2} g(x) \\, dx = 4
    >>> print(shown.inner_sum)
    G(x) = \\sum_{j} f(x, y_j) * dy
    >>> shown.text[1]
    'g(x) = integral from y = 0 to 2 of x * y dy = 2 * x'

    In the other order the roles swap, and a limit that is not a whole number
    is written as a fraction:

    >>> bowl: typing.Callable[[Real, Real], Real] = lambda x, y: x**2 + y**2
    >>> shown = continuous_formulas(bowl, 0.0, 0.5, 0.0, 2.0, InnerVariable.X)
    >>> assert shown is not None
    >>> print(shown.iterated)
    \\int_{0}^{2} \\int_{0}^{\\frac{1}{2}} x^{2} + y^{2} \\, dx \\, dy = \\frac{17}{12}
    >>> print(shown.inner_sum)
    G(y) = \\sum_{i} f(x_i, y) * dx

    An inner limit may be a function of the outer variable, for a region
    bounded by curves; here ``y`` runs from ``x^2`` to ``2 * x``:

    >>> shown = continuous_formulas(
    ...     f, 0.0, 2.0, lambda x: x * x, lambda x: 2 * x, InnerVariable.Y
    ... )
    >>> assert shown is not None
    >>> print(shown.iterated)
    \\int_{0}^{2} \\int_{x^{2}}^{2 * x} x * y \\, dy \\, dx = \\frac{8}{3}
    >>> shown.text[1]
    'g(x) = integral from y = x^2 to 2 * x of x * y dy = -x^5/2 + 2 * x^3'
    """
    reduced: sympy.Expr | None
    total: sympy.Expr | None
    outer_symbol: sympy.Symbol
    inner_symbol: sympy.Symbol
    reduced, total, outer_symbol, inner_symbol, _ = _reduced_expression(
        fn, a, b, c, d, inner
    )
    if reduced is None or total is None:
        return None

    x_limits: Limits
    y_limits: Limits
    if inner is InnerVariable.Y:
        x_limits = (
            outer_symbol,
            bound_expression(a, inner_symbol),
            bound_expression(b, inner_symbol),
        )
        y_limits = (
            inner_symbol,
            bound_expression(c, outer_symbol),
            bound_expression(d, outer_symbol),
        )
    else:
        x_limits = (
            inner_symbol,
            bound_expression(a, outer_symbol),
            bound_expression(b, outer_symbol),
        )
        y_limits = (
            outer_symbol,
            bound_expression(c, inner_symbol),
            bound_expression(d, inner_symbol),
        )
    outer_limits: Limits = x_limits if inner is InnerVariable.Y else y_limits
    inner_limits: Limits = y_limits if inner is InnerVariable.Y else x_limits
    integrand: sympy.Expr = sympy.sympify(fn(x_limits[0], y_limits[0]))
    reduced_found: bool = not reduced.has(sympy.Integral)
    total_found: bool = not total.has(sympy.Integral)
    name: str = f"g({outer_symbol})"

    def plain_integral(integrand_text: str, limits: Limits) -> str:
        return (
            f"integral from {limits[0]} = {_plain(limits[1])} to "
            f"{_plain(limits[2])} of {integrand_text} d{limits[0]}"
        )

    index: str = "j" if inner is InnerVariable.Y else "i"
    sample: str = (
        f"f({outer_symbol}, {inner_symbol}_{index})"
        if inner is InnerVariable.Y
        else f"f({inner_symbol}_{index}, {outer_symbol})"
    )
    inner_text: str = plain_integral(_plain(integrand), inner_limits)
    total_latex: str = _tex(total) if total_found else NO_CLOSED_FORM_LATEX
    total_text: str = _plain(total) if total_found else NO_CLOSED_FORM_TEXT
    return ContinuousFormulas(
        iterated=(
            f"{iterated_integral_latex(integrand, outer_limits, inner_limits)}"
            f" = {total_latex}"
        ),
        reduced=(
            f"{name} = {single_integral_latex(_tex(integrand), inner_limits)} = "
            f"{_tex(reduced) if reduced_found else NO_CLOSED_FORM_LATEX}"
        ),
        outer=f"{single_integral_latex(name, outer_limits)} = {total_latex}",
        inner_sum=(f"G({outer_symbol}) = \\sum_{{{index}}} {sample} * d{inner_symbol}"),
        reduced_name=name,
        inner_sum_name=f"G({outer_symbol})",
        text=(
            f"{plain_integral(inner_text, outer_limits)} = {total_text}",
            f"{name} = {inner_text} = "
            f"{_plain(reduced) if reduced_found else NO_CLOSED_FORM_TEXT}",
            f"{plain_integral(name, outer_limits)} = {total_text}",
        ),
    )


def formula_layer(
    formulas: typing.Callable[[], ContinuousFormulas | None],
) -> grapher2d.Layer:
    """A 2D grapher layer that writes the continuous problem at the pane's top
    left corner, pinned to the screen: the iterated integral with its value, the
    reduced function ``g`` and the outer integral of it, and the inner sum ``G``.
    (The two curves carry the names ``g(x)`` and ``G(x)`` as their captions.)

    Args:
        formulas: what to write now, or None for nothing.
    """
    lent: grapher2d.LayerTools | None = None

    def setup(tools: grapher2d.LayerTools) -> None:
        nonlocal lent
        lent = tools

    def draw(w: int, h: int) -> None:
        shown: ContinuousFormulas | None = formulas()
        if lent is None or shown is None:
            return
        lent.draw_pinned_labels(
            [shown.iterated, shown.reduced, shown.outer, shown.inner_sum],
            w,
            h,
        )

    def windows() -> None:
        # explicit no-op: this layer has no window
        return

    return grapher2d.Layer(setup=setup, draw=draw, windows=windows)


def exact_value(
    fn: typing.Callable[[Real, Real], Real],
    a: Bound,
    b: Bound,
    c: Bound,
    d: Bound,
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


def in_world(points: np.ndarray) -> np.ndarray:
    """Flat ``(x, height, y)`` triples of the plot, as OpenGL world vertices.

    The builders below write a point as the plot's ``x``, its height and its
    ``y``; the 3D grapher's world has the plot's ``y`` on world **minus** z
    (:func:`gacalc.gl.grapher3d.world_point`), which keeps the plot right-handed.

    >>> in_world(np.array([1.0, 3.0, 2.0, 0.0, 0.0, 0.0], dtype=np.float32)).tolist()
    [1.0, 3.0, -2.0, 0.0, 0.0, 0.0]
    """
    world: np.ndarray = points.astype(np.float32)
    world[2::3] = 0.0 - world[2::3]
    return world


def build_prisms(
    fn: typing.Callable[[Real, Real], Real],
    a: Bound,
    b: Bound,
    c: Bound,
    d: Bound,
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
    positions: list[float] = []
    colors: list[float] = []

    def emit(x: float, y: float, z: float, shade: float) -> None:
        positions.extend([x, y, z])
        colors.extend([color[0] * shade, color[1] * shade, color[2] * shade])

    corner_index: int
    k: int
    x: float
    z: float
    term: PrismTerm
    for term in prism_terms(fn, a, b, c, d, nx, ny, fx, fy):
        h: float = term.height
        corners: list[tuple[float, float]] = [
            (term.x0, term.y0),
            (term.x1, term.y0),
            (term.x1, term.y1),
            (term.x0, term.y1),
        ]
        for corner_index in (0, 1, 2, 0, 2, 3):
            x, z = corners[corner_index]
            emit(x, h, z, 1.0)
        for k in range(4):
            x0: float
            z0: float
            x1: float
            z1: float
            x0, z0 = corners[k]
            x1, z1 = corners[(k + 1) % 4]
            emit(x0, 0.0, z0, SIDE_SHADE)
            emit(x1, 0.0, z1, SIDE_SHADE)
            emit(x1, h, z1, SIDE_SHADE)
            emit(x0, 0.0, z0, SIDE_SHADE)
            emit(x1, h, z1, SIDE_SHADE)
            emit(x0, h, z0, SIDE_SHADE)
    return (
        in_world(np.array(positions, dtype=np.float32)),
        np.array(colors, dtype=np.float32),
    )


def build_prism_wireframe(
    fn: typing.Callable[[Real, Real], Real],
    a: Bound,
    b: Bound,
    c: Bound,
    d: Bound,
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
    terms: tuple[PrismTerm, ...] = prism_terms(fn, a, b, c, d, nx, ny, fx, fy)

    def corners_of(term: PrismTerm) -> list[tuple[float, float]]:
        return [
            (term.x0, term.y0),
            (term.x1, term.y0),
            (term.x1, term.y1),
            (term.x0, term.y1),
        ]

    verts: list[float] = []
    k: int
    x: float
    z: float
    term: PrismTerm
    for height_of in (lambda term: 0.0, lambda term: term.height):
        for term in terms:
            corners: list[tuple[float, float]] = corners_of(term)
            h: float = height_of(term)
            for k in range(4):
                next_x: float
                next_z: float
                x, z = corners[k]
                next_x, next_z = corners[(k + 1) % 4]
                verts.extend([x, h, z, next_x, h, next_z])
    for term in terms:
        for x, z in corners_of(term):
            verts.extend([x, 0.0, z, x, term.height, z])
    return in_world(np.array(verts, dtype=np.float32))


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
    #: The region integrated over, when it is not the rectangle
    #: ``[a, b] x [c, d]``: its two curves take the place of the inner pair of
    #: limits, and ``a, b`` (``c, d`` when the region's inner variable is ``x``)
    #: stay the outer interval.
    region: Region | None = None


def bounds_of(shown: DoubleIntegralState) -> tuple[Bound, Bound, Bound, Bound]:
    """``(a, b, c, d)`` of the state's problem: numbers for the rectangle, and
    the region's two curves in place of the inner pair.

    >>> bounds_of(DoubleIntegralState())
    (0.0, 2.0, 0.0, 2.0)
    """
    if shown.region is None:
        return (shown.a, shown.b, shown.c, shown.d)
    if shown.region.inner is InnerVariable.Y:
        return (shown.a, shown.b, shown.region.lower, shown.region.upper)
    return (shown.region.lower, shown.region.upper, shown.c, shown.d)


def choose_region(shown: DoubleIntegralState, region: Region | None) -> None:
    """Integrate over ``region`` from now on (None: the rectangle again): the
    order of integration becomes the region's, and the outer interval its own.

    >>> shown: DoubleIntegralState = DoubleIntegralState()
    >>> triangle: Region = Region(
    ...     label="right of x = y",
    ...     lower=lambda y: y,
    ...     upper=lambda y: 2 + 0 * y,
    ...     outer_low=0.0,
    ...     outer_high=1.5,
    ...     inner=InnerVariable.X,
    ... )
    >>> choose_region(shown, triangle)
    >>> shown.inner, shown.c, shown.d
    (<InnerVariable.X: 'x'>, 0.0, 1.5)
    """
    shown.region = region
    if region is None:
        return
    shown.inner = region.inner
    if region.inner is InnerVariable.Y:
        shown.a, shown.b = region.outer_low, region.outer_high
    else:
        shown.c, shown.d = region.outer_low, region.outer_high


def other_description(
    region: Region,
    regions: typing.Sequence[Region],
) -> Region | None:
    """The same region described for the other order of integration: the one
    ``region`` names, or the one of ``regions`` that names ``region``."""
    if region.other_order is not None:
        return region.other_order
    return next((each for each in regions if each.other_order is region), None)


@functools.cache
def region_limits_text(region: Region) -> tuple[str, str]:
    """The region's two curves as plain text, ``(lower, upper)``.  SymPy reads
    each curve once per region, so a window may ask every frame.

    >>> region_limits_text(
    ...     Region("between", lambda x: x * x, lambda x: 2 * x, 0.0, 2.0)
    ... )
    ('x^2', '2 * x')
    """
    other: sympy.Symbol = sympy.Symbol(
        "x" if region.inner is InnerVariable.Y else "y",
        real=True,
    )
    return (
        _plain(sympy.sympify(region.lower(other))),
        _plain(sympy.sympify(region.upper(other))),
    )


@dataclasses.dataclass(frozen=True)
class PrismTerm:
    """One prism of the approximation: one term of the double sum."""

    i: int  # the cell's place along x
    j: int  # the cell's place along y
    x0: float  # the cell: [x0, x1] x [y0, y1]
    x1: float
    y0: float
    y1: float
    sample_x: float  # where the height is read
    sample_y: float
    width_x: float  # dx
    width_y: float  # dy
    height: float  # f(sample_x, sample_y)
    volume: float  # height * width_x * width_y


def prism_terms(
    fn: typing.Callable[[Real, Real], Real],
    a: Bound,
    b: Bound,
    c: Bound,
    d: Bound,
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
    x_fixed: bool = _is_number(a) and _is_number(b)
    if not x_fixed and not (_is_number(c) and _is_number(d)):
        raise ValueError("only one pair of limits may be functions")
    terms: list[PrismTerm] = []

    def add(
        i: int,
        j: int,
        xs: tuple[float, ...],
        ys: tuple[float, ...],
        width_x: float,
        width_y: float,
    ) -> None:
        sample_x: float = xs[i] + fx * width_x
        sample_y: float = ys[j] + fy * width_y
        height: float = _value_at(fn, sample_x, sample_y)
        terms.append(
            PrismTerm(
                i=i,
                j=j,
                x0=xs[i],
                x1=xs[i + 1],
                y0=ys[j],
                y1=ys[j + 1],
                sample_x=sample_x,
                sample_y=sample_y,
                width_x=width_x,
                width_y=width_y,
                height=height,
                volume=height * width_x * width_y,
            ),
        )

    i: int
    j: int
    if x_fixed:
        # y between two limits that may follow x: read them at each part's
        # sample point
        x_low: float = bound_at(a, 0.0)
        x_width: float = (bound_at(b, 0.0) - x_low) / nx
        x_edges: tuple[float, ...] = partition(x_low, bound_at(b, 0.0), nx)
        for i in range(nx):
            at_x: float = x_edges[i] + fx * x_width
            low: float = bound_at(c, at_x)
            high: float = bound_at(d, at_x)
            for j in range(ny):
                add(i, j, x_edges, partition(low, high, ny), x_width, (high - low) / ny)
        return tuple(terms)
    # x between two limits that follow y
    y_low: float = bound_at(c, 0.0)
    y_width: float = (bound_at(d, 0.0) - y_low) / ny
    y_edges: tuple[float, ...] = partition(y_low, bound_at(d, 0.0), ny)
    for j in range(ny):
        at_y: float = y_edges[j] + fy * y_width
        low = bound_at(a, at_y)
        high = bound_at(b, at_y)
        for i in range(nx):
            add(i, j, partition(low, high, nx), y_edges, (high - low) / nx, y_width)
    return tuple(sorted(terms, key=lambda term: (term.i, term.j)))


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
    Bound,
    Bound,
    Bound,
    Bound,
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
    #: The edges of the one selected prism.
    selected_edges: grapher3d.LineMesh
    #: The section of the surface the selected outer part's inner sum runs
    #: along.
    section: grapher3d.LineMesh
    #: A curved region's boundary on the ground.
    outline: grapher3d.LineMesh
    #: The prisms and the selection the meshes were built from.
    uploaded_key: tuple[PrismKey, InnerVariable, int | None, int | None] | None = None


@dataclasses.dataclass
class Selection:
    """What is picked out in every window and both panes: an outer part, and
    inside it at most one inner part (one prism).

    A click in any table changes it through :meth:`select`, which also records
    which window the click was in, so that the other tables can scroll to the
    rows it selected and the clicked one stays where it is.

    >>> selection: Selection = Selection()
    >>> selection.select(2, 1, source="Prisms")
    >>> selection.outer, selection.inner
    (2, 1)
    >>> selection.wants_scroll("Prisms"), selection.wants_scroll("Inner sum")
    (False, True)
    >>> selection.wants_scroll("Inner sum")
    False
    """

    outer: int | None = None
    inner: int | None = None
    #: How many times the selection has changed.
    revision: int = 0
    #: The window whose table made the last change ("" for none of them).
    source: str = ""
    #: For each window, the revision it has scrolled to.
    scrolled: dict[str, int] = dataclasses.field(default_factory=dict)

    def select(self, outer: int | None, inner: int | None, source: str = "") -> None:
        """Set the selection, as a click in the window ``source`` does."""
        self.outer = outer
        self.inner = inner if outer is not None else None
        self.revision += 1
        self.source = source

    def wants_scroll(self, window: str) -> bool:
        """True once after each change, for every window but the one whose table
        made it: that window's table should scroll to the selected rows."""
        fresh: bool = self.scrolled.get(window, 0) != self.revision
        self.scrolled[window] = self.revision
        return fresh and self.source != window


def draw_terms_table(
    table_id: str,
    columns: typing.Sequence[str],
    rows: typing.Sequence[typing.Sequence[str]],
    selected_row: int | None,
    marked_rows: typing.Container[int],
    scroll_to: int | None,
) -> int | None:
    """One of the windows' tables of terms: a header, then a row for each of
    ``rows``, each row one thing to click.  Calls no GL.

    Args:
        table_id: the table's name inside its window.
        columns: the header cells.
        rows: the cells of each row; the first names the row.
        selected_row: the row drawn selected, or None.
        marked_rows: rows drawn with a tinted background (the rest of what is
            selected: the other prisms of the selected outer part).
        scroll_to: the row to bring into view this frame, or None.

    Returns:
        int | None: the row clicked this frame, or None.
    """
    clicked_row: int | None = None
    flags: int = (
        imgui.TableFlags_.borders.value
        | imgui.TableFlags_.row_bg.value
        | imgui.TableFlags_.scroll_y.value
    )
    table_height: float = (VISIBLE_ROWS + 1) * imgui.get_text_line_height_with_spacing()
    if imgui.begin_table(
        table_id,
        len(columns),
        flags,
        imgui.ImVec2(0.0, table_height),
    ):
        imgui.table_setup_scroll_freeze(0, 1)  # the header row stays put
        title: str
        for title in columns:
            imgui.table_setup_column(title)
        imgui.table_headers_row()
        marked_color: int = imgui.get_color_u32(imgui.Col_.header.value, 0.45)
        # only the rows in view are submitted
        clipper: typing.Any = imgui.ListClipper()
        clipper.begin(len(rows))
        while clipper.step():
            row: int
            for row in range(clipper.display_start, clipper.display_end):
                imgui.table_next_row()
                if row in marked_rows:
                    imgui.table_set_bg_color(
                        imgui.TableBgTarget_.row_bg1.value,
                        marked_color,
                    )
                imgui.table_next_column()
                # rows repeat their first cell (i is 0 for a whole outer part),
                # and one label twice in a scope loses clicks: the row number
                # is the widget's identity
                imgui.push_id(row)
                clicked: bool
                clicked, _ = imgui.selectable(
                    rows[row][0],
                    row == selected_row,
                    imgui.SelectableFlags_.span_all_columns.value,
                )
                imgui.pop_id()
                if clicked:
                    clicked_row = row
                cell: str
                for cell in rows[row][1:]:
                    imgui.table_next_column()
                    imgui.text(cell)
        if scroll_to is not None and clipper.items_height > 0.0:
            # every row has one height, known once the clipper has measured one
            imgui.set_scroll_y(
                max(0.0, (scroll_to - VISIBLE_ROWS // 2) * clipper.items_height),
            )
        imgui.end_table()
    return clicked_row


def prism_row(
    nx: int, ny: int, inner: InnerVariable, outer_index: int, inner_index: int
) -> int:
    """The row of the "Prisms" table (and the index into :func:`prism_terms`)
    of the prism at outer part ``outer_index``, inner part ``inner_index``.

    The table runs with ``i`` outermost.  In 3 by 4 parts:

    >>> prism_row(3, 4, InnerVariable.Y, 2, 1)   # i = 2, j = 1
    9
    >>> prism_row(3, 4, InnerVariable.X, 2, 1)   # j = 2, i = 1
    6
    """
    i: int
    j: int
    i, j = (
        (outer_index, inner_index)
        if inner is InnerVariable.Y
        else (inner_index, outer_index)
    )
    return i * ny + j


#: The colour of the one selected prism, and of its edges.
SELECTED_PRISM_COLOR: Color = (1.0, 0.62, 0.2)
SELECTED_EDGE_COLOR: Color = (1.0, 1.0, 1.0)

#: The colour of the section the selected outer part's inner sum runs along.
SECTION_COLOR: Color = (1.0, 0.9, 0.3)

#: How many segments the section's curve is drawn with.
SECTION_SEGMENTS: int = 64


def color_prism(colors: np.ndarray, index: int, color: Color) -> np.ndarray:
    """A copy of :func:`build_prisms`'s colours with prism ``index`` (its place in
    :func:`prism_terms`) in ``color``: the top as given, the sides darker by
    ``SIDE_SHADE``, as every prism is shaded.

    >>> black: np.ndarray = np.zeros(2 * 30 * 3, dtype=np.float32)
    >>> lit: np.ndarray = color_prism(black, 1, (1.0, 0.5, 0.0)).reshape(2, 30, 3)
    >>> float(lit[0].max()), lit[1, 0].tolist()
    (0.0, [1.0, 0.5, 0.0])
    >>> [round(part, 3) for part in lit[1, 6].tolist()]
    [0.65, 0.325, 0.0]
    """
    # build_prisms writes 30 vertices a prism: 6 of the top, then 24 of the sides
    by_prism: np.ndarray = colors.reshape(-1, 30, 3).copy()
    by_prism[index, :6] = color
    by_prism[index, 6:] = np.asarray(color, dtype=np.float32) * SIDE_SHADE
    return by_prism.reshape(-1)


def build_prism_edges(term: PrismTerm) -> np.ndarray:
    """The twelve edges of one prism, as ``GL_LINES`` vertices in world
    coordinates (:func:`in_world`: domain ``x`` to world ``x``, height to world
    ``y``, domain ``y`` to world minus ``z``).

    >>> f: typing.Callable[[Real, Real], Real] = lambda x, y: x + y
    >>> term: PrismTerm = prism_terms(f, 0.0, 2.0, 0.0, 2.0, 2, 2, 1.0, 1.0)[3]
    >>> edges: np.ndarray = build_prism_edges(term).reshape(12, 2, 3)
    >>> [float(edges[:, :, 0].min()), float(edges[:, :, 0].max())]
    [1.0, 2.0]
    >>> float(edges[:, :, 1].max())
    4.0
    """
    return _box_edges(term.x0, term.x1, term.y0, term.y1, term.height)


def _box_edges(x0: float, x1: float, z0: float, z1: float, height: float) -> np.ndarray:
    """The twelve edges of the box over ``[x0, x1] x [z0, z1]`` from the ground
    to ``height``, as ``GL_LINES`` vertices."""
    corners: list[tuple[float, float]] = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
    verts: list[float] = []
    k: int
    for k in range(4):
        x: float
        z: float
        x, z = corners[k]
        next_x: float
        next_z: float
        next_x, next_z = corners[(k + 1) % 4]
        verts.extend([x, 0.0, z, next_x, 0.0, next_z])
        verts.extend([x, height, z, next_x, height, next_z])
        verts.extend([x, 0.0, z, x, height, z])
    return in_world(np.asarray(verts, dtype=np.float32))


def build_section(
    fn: typing.Callable[[Real, Real], Real],
    a: Bound,
    b: Bound,
    c: Bound,
    d: Bound,
    inner: InnerVariable,
    outer_value: float,
    segments: int = SECTION_SEGMENTS,
) -> np.ndarray:
    """The plane section of the surface at one value of the outer variable, as
    ``GL_LINES`` vertices: the curve ``f`` traces across the inner interval, the
    ground line under it, and the two uprights that close it.

    The area inside is the inner integral there, which the inner sum of that
    outer part approximates.

    For ``f(x, y) = x + y`` at ``x = 1``, across ``y`` from 0 to 2, in two
    segments: the curve rises from 1 to 3.

    >>> f: typing.Callable[[Real, Real], Real] = lambda x, y: x + y
    >>> inner: InnerVariable = InnerVariable.Y
    >>> lines: np.ndarray = build_section(f, 0.0, 2.0, 0.0, 2.0, inner, 1.0, 2)
    >>> lines.reshape(-1, 2, 3)[:2].tolist()
    [[[1.0, 1.0, 0.0], [1.0, 2.0, -1.0]], [[1.0, 2.0, -1.0], [1.0, 3.0, -2.0]]]
    >>> len(lines) // 6   # two of the curve, the ground line, two uprights
    5
    """
    low: float
    high: float
    low, high = (
        (bound_at(c, outer_value), bound_at(d, outer_value))
        if inner is InnerVariable.Y
        else (bound_at(a, outer_value), bound_at(b, outer_value))
    )

    def point(inner_value: float, on_ground: bool) -> tuple[float, float, float]:
        x: float
        y: float
        x, y = (
            (outer_value, inner_value)
            if inner is InnerVariable.Y
            else (inner_value, outer_value)
        )
        return (x, 0.0 if on_ground else _value_at(fn, x, y), y)

    inner_values: list[float] = [
        low + (high - low) * step / segments for step in range(segments + 1)
    ]
    curve: list[tuple[float, float, float]] = [
        point(inner_value, on_ground=False) for inner_value in inner_values
    ]
    verts: list[float] = []
    start: tuple[float, float, float]
    end: tuple[float, float, float]
    for start, end in zip(curve, curve[1:]):
        verts.extend([*start, *end])
    verts.extend([*point(low, on_ground=True), *point(high, on_ground=True)])
    verts.extend([*point(low, on_ground=True), *curve[0]])
    verts.extend([*point(high, on_ground=True), *curve[-1]])
    return in_world(np.asarray(verts, dtype=np.float32))


#: The colour of a curved region's outline on the ground.
REGION_OUTLINE_COLOR: Color = (1.0, 0.45, 0.75)

#: Straight segments along each of the region's two curves.
OUTLINE_SEGMENTS: int = 64


def build_region_outline(
    a: Bound,
    b: Bound,
    c: Bound,
    d: Bound,
    segments: int = OUTLINE_SEGMENTS,
) -> np.ndarray:
    """The boundary of the region on the ground, as ``GL_LINES`` vertices in
    world coordinates: its two curves across the outer interval, and the two
    straight ends that close it.

    The prisms stand on parts cut at each outer part's sample point, so they
    step along this outline and do not follow it.

    The triangle under ``y = x`` for ``x`` from 0 to 2, each curve as one
    segment: two curves and two ends (one end has no length):

    >>> lines: np.ndarray = build_region_outline(
    ...     0.0, 2.0, lambda x: 0 * x, lambda x: x, 1
    ... )
    >>> lines.reshape(-1, 2, 3).tolist()[1]   # the line y = x, y on world -z
    [[0.0, 0.0, 0.0], [2.0, 0.0, -2.0]]
    >>> len(lines) // 6
    4
    """
    x_fixed: bool = _is_number(a) and _is_number(b)
    low: float
    high: float
    low, high = (_fixed(a), _fixed(b)) if x_fixed else (_fixed(c), _fixed(d))
    curves: tuple[Bound, Bound] = (c, d) if x_fixed else (a, b)

    def point(outer_value: float, curve: Bound) -> tuple[float, float, float]:
        inner_value: float = bound_at(curve, outer_value)
        return (
            (outer_value, 0.0, inner_value)
            if x_fixed
            else (inner_value, 0.0, outer_value)
        )

    outer_values: list[float] = [
        low + (high - low) * step / segments for step in range(segments + 1)
    ]
    verts: list[float] = []
    curve: Bound
    for curve in curves:
        along: list[tuple[float, float, float]] = [
            point(outer_value, curve) for outer_value in outer_values
        ]
        start: tuple[float, float, float]
        end: tuple[float, float, float]
        for start, end in zip(along, along[1:]):
            verts.extend([*start, *end])
    outer_value: float
    for outer_value in (low, high):
        verts.extend([*point(outer_value, curves[0]), *point(outer_value, curves[1])])
    return in_world(np.asarray(verts, dtype=np.float32))


def from_above(world: np.ndarray) -> np.ndarray:
    """Ground points of the 3D scene as points of a 2D plot of the ``x, y``
    plane: the inverse of :func:`in_world` for points at height 0.

    >>> from_above(in_world(np.array([1.0, 0.0, 2.0], dtype=np.float32))).tolist()
    [1.0, 2.0, 0.0]
    """
    points: np.ndarray = world.reshape(-1, 3)
    plot: np.ndarray = np.zeros_like(points)
    plot[:, 0] = points[:, 0]
    plot[:, 1] = -points[:, 2]
    return plot.reshape(-1)


def build_footprints(
    terms: typing.Sequence[PrismTerm],
) -> tuple[np.ndarray, np.ndarray]:
    """``(triangles, lines)``: the cells the prisms stand on, seen from above,
    in plot coordinates at ``z = 0``: two triangles and four edges a cell.

    >>> f: typing.Callable[[Real, Real], Real] = lambda x, y: x * y
    >>> triangles: np.ndarray
    >>> lines: np.ndarray
    >>> triangles, lines = build_footprints(
    ...     prism_terms(f, 0.0, 2.0, lambda x: 0 * x, lambda x: x, 2, 1, 1.0, 0.0)
    ... )
    >>> triangles.reshape(-1, 3, 3).shape, lines.reshape(-1, 2, 3).shape
    ((4, 3, 3), (8, 2, 3))
    >>> triangles.reshape(-1, 3)[:, 1].max()   # the second part reaches y = 2
    np.float32(2.0)
    """
    triangles: list[float] = []
    lines: list[float] = []
    term: PrismTerm
    for term in terms:
        corners: list[tuple[float, float]] = [
            (term.x0, term.y0),
            (term.x1, term.y0),
            (term.x1, term.y1),
            (term.x0, term.y1),
        ]
        k: int
        for k in (0, 1, 2, 0, 2, 3):
            triangles.extend([*corners[k], 0.0])
        for k in range(4):
            lines.extend([*corners[k], 0.0, *corners[(k + 1) % 4], 0.0])
    return (
        np.asarray(triangles, dtype=np.float32),
        np.asarray(lines, dtype=np.float32),
    )


#: The top-down pane: the cells' colour, and how opaque each kind of cell is.
FOOTPRINT_COLOR: Color = (0.45, 0.8, 0.95)
FOOTPRINT_ALPHA: float = 0.22
SELECTED_PART_ALPHA: float = 0.55
SELECTED_CELL_ALPHA: float = 0.9

#: Everything the top-down pane's meshes depend on.
RegionKey: typing.TypeAlias = tuple[
    Bound,
    Bound,
    Bound,
    Bound,
    int,
    int,
    float,
    float,
    InnerVariable,
    int | None,
    int | None,
]


@dataclasses.dataclass
class _RegionDrawn:
    """The 2D grapher's tools and the top-down pane's meshes."""

    tools: grapher2d.LayerTools
    cells: grapher2d.DynamicLines
    edges: grapher2d.DynamicLines
    outline: grapher2d.DynamicLines
    selected_part: grapher2d.DynamicLines
    selected_cell: grapher2d.DynamicLines
    uploaded_key: RegionKey | None = None


def region_layer(
    state: DoubleIntegralState,
    selection: Selection,
) -> grapher2d.Layer:
    """A 2D grapher layer that shows the region of integration from above, in
    the ``x, y`` plane: the cells the prisms stand on, the region's boundary
    over them, the selected outer part's cells brighter, and the selected
    prism's cell in the selected prism's colour.

    With a region bounded by curves the cells step along the boundary, because
    each outer part reads its inner interval at its own sample point.

    Args:
        state: the problem, shared with the other panes.
        selection: what is picked out, shared with them too.
    """
    drawn: _RegionDrawn | None = None

    def setup(tools: grapher2d.LayerTools) -> None:
        nonlocal drawn
        # placeholders; the first frame uploads the real meshes
        drawn = _RegionDrawn(
            tools=tools,
            cells=tools.build_mesh(np.zeros(9, dtype=np.float32)),
            edges=tools.build_mesh(np.zeros(6, dtype=np.float32)),
            outline=tools.build_mesh(np.zeros(6, dtype=np.float32)),
            selected_part=tools.build_mesh(np.zeros(9, dtype=np.float32)),
            selected_cell=tools.build_mesh(np.zeros(9, dtype=np.float32)),
        )

    def draw(w: int, h: int) -> None:
        if drawn is None:
            return
        selected: int | None
        selected_inner: int | None
        selected, selected_inner = selected_parts(state, selection)
        key: RegionKey = (
            *bounds_of(state),
            state.nx,
            state.ny,
            state.fraction_x,
            state.fraction_y,
            state.inner,
            selected,
            selected_inner,
        )
        if key != drawn.uploaded_key:
            # the cells do not depend on the integrand: any function will do
            terms: tuple[PrismTerm, ...] = prism_terms(
                lambda x, y: 0.0,
                *bounds_of(state),
                state.nx,
                state.ny,
                state.fraction_x,
                state.fraction_y,
            )
            triangles: np.ndarray
            lines: np.ndarray
            triangles, lines = build_footprints(terms)
            drawn.tools.update_mesh(drawn.cells, triangles)
            drawn.tools.update_mesh(drawn.edges, lines)
            drawn.tools.update_mesh(
                drawn.outline,
                from_above(build_region_outline(*bounds_of(state))),
            )
            inner_is_y: bool = state.inner is InnerVariable.Y
            if selected is not None:
                drawn.tools.update_mesh(
                    drawn.selected_part,
                    build_footprints(
                        [
                            term
                            for term in terms
                            if (term.i if inner_is_y else term.j) == selected
                        ],
                    )[0],
                )
            if selected is not None and selected_inner is not None:
                index: int = prism_row(
                    state.nx,
                    state.ny,
                    state.inner,
                    selected,
                    selected_inner,
                )
                drawn.tools.update_mesh(
                    drawn.selected_cell,
                    build_footprints([terms[index]])[0],
                )
            drawn.uploaded_key = key
        drawn.tools.draw_mesh_translucent(drawn.cells, FOOTPRINT_COLOR, FOOTPRINT_ALPHA)
        if selected is not None:
            drawn.tools.draw_mesh_translucent(
                drawn.selected_part,
                FOOTPRINT_COLOR,
                SELECTED_PART_ALPHA,
            )
        if selected is not None and selected_inner is not None:
            drawn.tools.draw_mesh_translucent(
                drawn.selected_cell,
                SELECTED_PRISM_COLOR,
                SELECTED_CELL_ALPHA,
            )
        drawn.tools.draw_mesh(drawn.edges, PRISM_EDGE_COLOR, GL.GL_LINES)
        drawn.tools.draw_mesh(drawn.outline, REGION_OUTLINE_COLOR, GL.GL_LINES)

    def windows() -> None:
        # explicit no-op: this layer has no window
        return

    return grapher2d.Layer(setup=setup, draw=draw, windows=windows)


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


def prism_layer(
    state: DoubleIntegralState | None = None,
    window_title: str = "Prisms",
    window_anchor: tuple[float, float] = (0.0, 0.0),
    selection: Selection | None = None,
) -> grapher3d.Layer:
    """The layer that draws the prism approximation of the 3D grapher's current
    surface over ``[a, b] x [c, d]``, and lists the prisms and their sum in an
    ImGui window.

    Args:
        state: what to show; a fresh :class:`DoubleIntegralState` when omitted.
        window_title: the ImGui window's title (and its identity).
        window_anchor: where the window first opens
            (``cayley_gl.place_next_window``).
        selection: what is picked out, to show and to change: the selected
            outer part's prisms are drawn lighter and its rows are tinted,
            and a click on a row selects that prism.  The layer's own
            when omitted.

    Returns:
        grapher3d.Layer: pass it in ``grapher3d.run``'s ``layers``.
    """
    shown: DoubleIntegralState = state if state is not None else DoubleIntegralState()
    picked: Selection = selection if selection is not None else Selection()
    drawn: _PrismsDrawn | None = None
    terms: tuple[PrismTerm, ...] = ()
    terms_key: PrismKey | None = None

    def current_key(tools: grapher3d.LayerTools) -> PrismKey:
        return (
            tools.view.current,
            *bounds_of(shown),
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
                *bounds_of(shown),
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
            selected_edges=tools.build_lines(np.zeros(6, dtype=np.float32)),
            section=tools.build_lines(np.zeros(6, dtype=np.float32)),
            outline=tools.build_lines(np.zeros(6, dtype=np.float32)),
        )

    def draw(w: int, h: int) -> None:
        if drawn is None or not shown.show_prisms:
            return
        selected: int | None
        selected_inner: int | None
        selected, selected_inner = selected_parts(shown, picked)
        key: tuple[PrismKey, InnerVariable, int | None, int | None] = (
            current_key(drawn.tools),
            shown.inner,
            selected,
            selected_inner,
        )
        if key != drawn.uploaded_key:
            surface: grapher3d.Surface = drawn.tools.surfaces[drawn.tools.view.current]
            positions: np.ndarray
            colors: np.ndarray
            positions, colors = build_prisms(
                surface.fn,
                *bounds_of(shown),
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
                drawn.tools.update_lines(
                    drawn.section,
                    build_section(
                        surface.fn,
                        *bounds_of(shown),
                        shown.inner,
                        inner_sum_terms(shown, surface.fn, selected)[0],
                    ),
                )
            if selected is not None and selected_inner is not None:
                index: int = prism_row(
                    shown.nx,
                    shown.ny,
                    shown.inner,
                    selected,
                    selected_inner,
                )
                colors = color_prism(colors, index, SELECTED_PRISM_COLOR)
                drawn.tools.update_lines(
                    drawn.selected_edges,
                    build_prism_edges(current_terms()[index]),
                )
            drawn.tools.update_colored(drawn.solid, positions, colors)
            drawn.tools.update_lines(
                drawn.edges,
                build_prism_wireframe(
                    surface.fn,
                    *bounds_of(shown),
                    shown.nx,
                    shown.ny,
                    shown.fraction_x,
                    shown.fraction_y,
                ),
            )
            if shown.region is not None:
                drawn.tools.update_lines(
                    drawn.outline,
                    build_region_outline(*bounds_of(shown)),
                )
            drawn.uploaded_key = key
        # the edges lie in the faces' planes: push the faces' depth back a
        # little, so that every edge in front wins its depth test whole
        with gl_state.enabled(GL.GL_POLYGON_OFFSET_FILL):
            GL.glPolygonOffset(1.0, 1.0)
            drawn.tools.draw_colored(drawn.solid)
        drawn.tools.draw_lines(drawn.edges, PRISM_EDGE_COLOR)
        if shown.region is not None:
            drawn.tools.draw_lines(drawn.outline, REGION_OUTLINE_COLOR)
        if selected is not None:
            # the section runs through the prisms, and the selected prism may
            # stand behind taller ones: both are drawn over everything, so that
            # they show from any side
            with gl_state.disabled(GL.GL_DEPTH_TEST):
                drawn.tools.draw_lines(drawn.section, SECTION_COLOR)
                if selected_inner is not None:
                    drawn.tools.draw_lines(
                        drawn.selected_edges,
                        SELECTED_EDGE_COLOR,
                    )

    def windows() -> None:
        if drawn is None:
            return
        cayley_gl.place_next_window(window_anchor, 720.0)
        expanded: bool
        expanded, _ = imgui.begin(window_title)
        if expanded:
            current: tuple[PrismTerm, ...] = current_terms()
            inner_is_y: bool = shown.inner is InnerVariable.Y
            n_outer: int = shown.nx if inner_is_y else shown.ny
            n_inner: int = shown.ny if inner_is_y else shown.nx
            outer_index: int | None = (
                picked.outer
                if picked.outer is not None and 0 <= picked.outer < n_outer
                else None
            )
            inner_index: int | None = (
                picked.inner
                if outer_index is not None
                and picked.inner is not None
                and 0 <= picked.inner < n_inner
                else None
            )
            # the rows of the selected outer part, and of those the selected prism
            marked: frozenset[int] = (
                frozenset()
                if outer_index is None
                else frozenset(
                    prism_row(shown.nx, shown.ny, shown.inner, outer_index, part)
                    for part in range(n_inner)
                )
            )
            selected_row: int | None = (
                None
                if outer_index is None or inner_index is None
                else prism_row(
                    shown.nx, shown.ny, shown.inner, outer_index, inner_index
                )
            )
            first_row: int | None = (
                selected_row if selected_row is not None else min(marked, default=None)
            )
            clicked_row: int | None = draw_terms_table(
                "prisms",
                PRISM_COLUMNS,
                [
                    (
                        str(term.i),
                        str(term.j),
                        format_number(term.sample_x),
                        format_number(term.sample_y),
                        format_number(term.width_x),
                        format_number(term.width_y),
                        format_number(term.height),
                        format_number(term.volume),
                    )
                    for term in current
                ],
                selected_row,
                marked,
                first_row if picked.wants_scroll(window_title) else None,
            )
            if clicked_row is not None:
                if clicked_row == selected_row:
                    # a second click on the selected prism clears the selection
                    picked.select(None, None, source=window_title)
                else:
                    clicked: PrismTerm = current[clicked_row]
                    picked.select(
                        clicked.i if inner_is_y else clicked.j,
                        clicked.j if inner_is_y else clicked.i,
                        source=window_title,
                    )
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

#: The title of the outer sum's window.
OUTER_SUM_WINDOW: str = "Outer sum"

#: The colour of the exact reduced function's curve in the left pane.
EXACT_COLOR: Color = (0.95, 0.85, 0.35)

#: The colour of the discrete reduced function's curve and of its rectangles.
DISCRETE_COLOR: Color = (0.45, 0.8, 0.95)

#: Everything the left pane's curves depend on.
ProblemKey: typing.TypeAlias = tuple[
    int,
    Bound,
    Bound,
    Bound,
    Bound,
    int,
    int,
    InnerVariable,
    float,
    float,
]


#: What the written-out formulas depend on: the surface, the region and the
#: order of integration.
FormulaKey: typing.TypeAlias = tuple[int, Bound, Bound, Bound, Bound, InnerVariable]


def exact_reduced_function(
    fn: typing.Callable[[Real, Real], Real],
    a: Bound,
    b: Bound,
    c: Bound,
    d: Bound,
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
    selection: Selection | None = None,
    formula_text: typing.Sequence[str] = (),
    regions: typing.Sequence[Region] = (),
) -> None:
    """The "Double integral" ImGui window: the controls for ``shown``, then the
    parts (``dx``, ``dy``, ``dx * dy``), the sum of the prisms, the exact value
    and their difference, and what is selected.  Calls no GL.

    Args:
        shown: the problem; the controls change it.
        fn: the integrand.
        exact: the integral's exact value, or None when SymPy has none.
        window_anchor: where the window first opens.
        selection: what is picked out; the window says it in words.
        formula_text: the continuous problem as plain text lines, for an
            image that cannot typeset it on the grid; empty for none.
        regions: the regions bounded by curves that the window offers beside
            the rectangle; none for a window on rectangles only.
    """

    def choose(region: Region | None) -> None:
        choose_region(shown, region)
        if selection is not None:
            # the parts are other parts over another region
            selection.select(None, None)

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
        if regions:
            if imgui.begin_combo(
                "region",
                "rectangle" if shown.region is None else shown.region.label,
            ):
                if imgui.selectable("rectangle", shown.region is None)[0]:
                    choose(None)
                index: int
                region: Region
                for index, region in enumerate(regions):
                    # two regions may carry one label
                    imgui.push_id(index)
                    if imgui.selectable(region.label, region is shown.region)[0]:
                        choose(region)
                    imgui.pop_id()
                imgui.end_combo()
        # a region is written for one order of integration; the other order is
        # offered only where its author described the region that way too
        other_way: Region | None = (
            None if shown.region is None else other_description(shown.region, regions)
        )
        variable: InnerVariable
        order: str
        for variable, order in (
            (InnerVariable.Y, "dy, then dx"),
            (InnerVariable.X, "dx, then dy"),
        ):
            if variable is InnerVariable.X:
                imgui.same_line()
            imgui.begin_disabled(
                shown.region is not None
                and variable is not shown.inner
                and other_way is None,
            )
            if imgui.radio_button(order, shown.inner is variable) and (
                shown.inner is not variable
            ):
                if shown.region is None:
                    shown.inner = variable
                else:
                    choose(other_way)
            imgui.end_disabled()
        # a typed number is taken when the field is left, not at each keystroke:
        # every change of a limit makes SymPy integrate again
        on_enter: int = imgui.InputTextFlags_.enter_returns_true.value
        name: str
        curved: dict[str, str] = {}
        if shown.region is not None:
            inner_is_y: bool = shown.region.inner is InnerVariable.Y
            curved = dict(
                zip(
                    ("c", "d") if inner_is_y else ("a", "b"),
                    region_limits_text(shown.region),
                    strict=True,
                ),
            )
        for name in ("a", "b", "c", "d"):
            if name in curved:
                # a curve is picked with its region, not typed
                imgui.text(
                    f"{name}({'x' if name in ('c', 'd') else 'y'}) = {curved[name]}",
                )
                continue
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
        terms: tuple[PrismTerm, ...] = prism_terms(
            fn,
            *bounds_of(shown),
            shown.nx,
            shown.ny,
            shown.fraction_x,
            shown.fraction_y,
        )
        if shown.region is None:
            width_x: float = (shown.b - shown.a) / shown.nx
            width_y: float = (shown.d - shown.c) / shown.ny
            imgui.text(f"dx = (b - a) / nx = {format_number(width_x)}")
            imgui.text(f"dy = (d - c) / ny = {format_number(width_y)}")
            imgui.text(f"dx * dy = {format_number(width_x * width_y)}")
        else:
            line: str
            for line in region_width_lines(shown.region.inner, terms):
                imgui.text(line)
        imgui.separator()
        approximation: float = prism_sum(terms)
        imgui.text(
            f"sum of f(x_i, y_j) * dx * dy  =  {format_number(approximation)}",
        )
        if exact is None:
            imgui.text("exact value: SymPy could not integrate this")
        else:
            imgui.text(f"exact value, from SymPy  =  {format_number(exact)}")
            imgui.text(f"sum - exact  =  {format_number(approximation - exact)}")
        imgui.separator()
        imgui.text_wrapped(describe_selection(shown, fn, selection))
        if formula_text:
            imgui.separator()
            for line in formula_text:
                imgui.text_wrapped(line)
    # end() pairs with begin() whether or not the window is expanded
    imgui.end()


def region_width_lines(
    inner: InnerVariable,
    terms: typing.Sequence[PrismTerm],
) -> tuple[str, str, str]:
    """What the "Double integral" window says of the parts' widths over a
    region bounded by curves: the outer width is one number, the inner width
    is read from the curves at each outer part, so it is a range.

    >>> f: typing.Callable[[Real, Real], Real] = lambda x, y: x * y
    >>> terms: tuple[PrismTerm, ...] = prism_terms(
    ...     f, 0.0, 2.0, lambda x: 0 * x, lambda x: x, 2, 2, 0.5, 0.5
    ... )
    >>> for line in region_width_lines(InnerVariable.Y, terms):
    ...     print(line)
    dx = (b - a) / nx = 1
    dy = (d(x_i) - c(x_i)) / ny: from 0.25 to 0.75
    dx * dy: from 0.25 to 0.75
    """
    inner_is_y: bool = inner is InnerVariable.Y
    outer_widths: list[float] = [
        term.width_x if inner_is_y else term.width_y for term in terms
    ]
    inner_widths: list[float] = [
        term.width_y if inner_is_y else term.width_x for term in terms
    ]
    areas: list[float] = [term.width_x * term.width_y for term in terms]

    def span(values: typing.Sequence[float]) -> str:
        return f"from {format_number(min(values))} to {format_number(max(values))}"

    outer_line: str = (
        f"dx = (b - a) / nx = {format_number(outer_widths[0])}"
        if inner_is_y
        else f"dy = (d - c) / ny = {format_number(outer_widths[0])}"
    )
    inner_line: str = (
        f"dy = (d(x_i) - c(x_i)) / ny: {span(inner_widths)}"
        if inner_is_y
        else f"dx = (b(y_j) - a(y_j)) / nx: {span(inner_widths)}"
    )
    return (outer_line, inner_line, f"dx * dy: {span(areas)}")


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
    a: Bound
    b: Bound
    c: Bound
    d: Bound
    a, b, c, d = bounds_of(shown)
    if shown.inner is InnerVariable.Y:
        outer_value: float = _fixed(a) + (outer_index + shown.fraction_x) * (
            (_fixed(b) - _fixed(a)) / shown.nx
        )
        return (
            outer_value,
            integral_approximation.rectangle_terms(
                lambda y: _value_at(fn, outer_value, y),
                bound_at(c, outer_value),
                bound_at(d, outer_value),
                shown.ny,
                shown.fraction_y,
            ),
        )
    outer_value = _fixed(c) + (outer_index + shown.fraction_y) * (
        (_fixed(d) - _fixed(c)) / shown.ny
    )
    return (
        outer_value,
        integral_approximation.rectangle_terms(
            lambda x: _value_at(fn, x, outer_value),
            bound_at(a, outer_value),
            bound_at(b, outer_value),
            shown.nx,
            shown.fraction_x,
        ),
    )


def selected_parts(
    shown: DoubleIntegralState,
    selection: Selection | None,
) -> tuple[int | None, int | None]:
    """``(outer, inner)``: the selection, with a part that the partition no
    longer has read as None (and no inner part without an outer one).

    >>> selected_parts(DoubleIntegralState(nx=4, ny=4), Selection(outer=2, inner=1))
    (2, 1)
    >>> selected_parts(DoubleIntegralState(nx=2, ny=4), Selection(outer=2, inner=1))
    (None, None)
    >>> selected_parts(DoubleIntegralState(nx=4, ny=1), Selection(outer=2, inner=1))
    (2, None)
    """
    if selection is None or selection.outer is None:
        return (None, None)
    inner_is_y: bool = shown.inner is InnerVariable.Y
    n_outer: int = shown.nx if inner_is_y else shown.ny
    n_inner: int = shown.ny if inner_is_y else shown.nx
    if not 0 <= selection.outer < n_outer:
        return (None, None)
    if selection.inner is None or not 0 <= selection.inner < n_inner:
        return (selection.outer, None)
    return (selection.outer, selection.inner)


def describe_selection(
    shown: DoubleIntegralState,
    fn: typing.Callable[[Real, Real], Real],
    selection: Selection | None,
) -> str:
    """What is selected, in the tables' terms, as one line of text.

    >>> f: typing.Callable[[Real, Real], Real] = lambda x, y: x * y
    >>> shown: DoubleIntegralState = DoubleIntegralState()
    >>> describe_selection(shown, f, None)
    'selected: nothing (click a row of any table)'
    >>> describe_selection(shown, f, Selection(outer=2))
    'selected: outer part 2, x_i = 1:  inner sum = 1.5,  inner sum * dx = 0.75'
    >>> describe_selection(shown, f, Selection(outer=2, inner=1))
    'selected: x_i = 1, y_j = 0.5:  f = 0.5,  f * dx * dy = 0.125'
    """
    outer_index: int | None
    inner_index: int | None
    outer_index, inner_index = selected_parts(shown, selection)
    if outer_index is None:
        return "selected: nothing (click a row of any table)"
    inner_is_y: bool = shown.inner is InnerVariable.Y
    outer_name: str
    inner_name: str
    outer_name, inner_name = ("x_i", "y_j") if inner_is_y else ("y_j", "x_i")
    outer_width_name: str = "dx" if inner_is_y else "dy"
    outer_width: float = (
        (shown.b - shown.a) / shown.nx if inner_is_y else (shown.d - shown.c) / shown.ny
    )
    outer_value: float
    terms: tuple[integral_approximation.RectangleTerm, ...]
    outer_value, terms = inner_sum_terms(shown, fn, outer_index)
    if inner_index is None:
        inner_sum: float = integral_approximation.rectangle_sum(terms)
        return (
            f"selected: outer part {outer_index}, "
            f"{outer_name} = {format_number(outer_value)}:  "
            f"inner sum = {format_number(inner_sum)},  "
            f"inner sum * {outer_width_name} = {format_number(inner_sum * outer_width)}"
        )
    term: integral_approximation.RectangleTerm = terms[inner_index]
    return (
        f"selected: {outer_name} = {format_number(outer_value)}, "
        f"{inner_name} = {format_number(term.sample_x)}:  "
        f"f = {format_number(term.height)},  "
        f"f * dx * dy = {format_number(term.area * outer_width)}"
    )


INNER_SUM_WINDOW: str = "Inner sum"


def draw_inner_sum_window(
    shown: DoubleIntegralState,
    fn: typing.Callable[[Real, Real], Real],
    selection: Selection,
    window_anchor: tuple[float, float],
) -> None:
    """The "Inner sum" ImGui window: the inner sum of one outer part, term by
    term, and its total, which is that part's height in the outer sum.  Shows
    the selected outer part, or the first when none is selected.  A click on a
    row selects that inner part (one prism); a second click on it leaves the
    outer part selected by itself.  Calls no GL.
    """
    inner_is_y: bool = shown.inner is InnerVariable.Y
    selected_outer: int | None
    selected_inner: int | None
    selected_outer, selected_inner = selected_parts(shown, selection)
    outer_index: int = selected_outer if selected_outer is not None else 0
    outer_value: float
    terms: tuple[integral_approximation.RectangleTerm, ...]
    outer_value, terms = inner_sum_terms(shown, fn, outer_index)
    # the names of the outer and the inner variable, and their indices
    outer_name: str
    inner_name: str
    outer_name, inner_name = ("x_i", "y_j") if inner_is_y else ("y_j", "x_i")
    width_name: str = "dy" if inner_is_y else "dx"
    cayley_gl.place_next_window(window_anchor, 460.0)
    expanded: bool
    expanded, _ = imgui.begin(INNER_SUM_WINDOW)
    if expanded:
        imgui.text(
            f"outer part {outer_index}:  {outer_name} = {format_number(outer_value)}",
        )
        clicked_row: int | None = draw_terms_table(
            "inner terms",
            (
                "j" if inner_is_y else "i",
                inner_name,
                width_name,
                "f(x_i, y_j)",
                f"f(x_i, y_j) * {width_name}",
            ),
            [
                (
                    str(row),
                    format_number(term.sample_x),
                    format_number(term.width),
                    format_number(term.height),
                    format_number(term.area),
                )
                for row, term in enumerate(terms)
            ],
            selected_inner,
            frozenset(),
            selected_inner if selection.wants_scroll(INNER_SUM_WINDOW) else None,
        )
        if clicked_row is not None:
            selection.select(
                outer_index,
                None if clicked_row == selected_inner else clicked_row,
                source=INNER_SUM_WINDOW,
            )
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


#: With a third pane: the fractions of the width the reduced function's pane and
#: the top-down pane take; the 3D pane has the rest.
THREE_PANE_FRACTIONS: tuple[float, float] = (0.30, 0.18)


def three_pane_layout(w: int, h: int) -> typing.Sequence[cayley_gl.Rect]:
    """The rectangles of three panes side by side: the reduced function, the
    region from above, the 3D scene.

    The tables open along the bottom of the window and the "Double integral"
    window at its top right, so a column keeps its middle clear of both; the
    3D pane's middle is left of that window.

    >>> three_pane_layout(1000, 600)
    [(0, 0, 300, 600), (300, 0, 180, 600), (480, 0, 520, 600)]
    """
    first: int = int(w * THREE_PANE_FRACTIONS[0])
    second: int = int(w * THREE_PANE_FRACTIONS[1])
    return [
        (0, 0, first, h),
        (first, 0, second, h),
        (first + second, 0, w - first - second, h),
    ]


def run(
    surfaces: typing.Sequence[grapher3d.Surface],
    title: str = "Double integral",
    state: DoubleIntegralState | None = None,
    outer_state: integral_approximation.IntegralState | None = None,
    selection: Selection | None = None,
    regions: typing.Sequence[Region] = (),
) -> None:
    """Open a window on the double integral of each of ``surfaces`` over a
    rectangle, or over one of ``regions``, as a sum of prisms, and run until it
    is closed.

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
        selection: what is picked out in every window, to use and to change;
            nothing when omitted.
        regions: regions bounded by curves, offered beside the rectangle in
            the "Double integral" window; ``state.region`` is the one in use.
            With any, a third pane between the two shows the region from above
            (:func:`region_layer`).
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
    picked: Selection = selection if selection is not None else Selection()
    #: The outer sum's selected term as this function last set it: a
    #: different value there is a click in the outer sum's table.
    outer_term_set: int | None = None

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
            *bounds_of(shown),
            shown.inner,
            outer_value,
            n_inner,
            fraction,
        )

    window: "GLFWWindow"
    impl: "cayley_gl.GlfwRenderer"
    imguiio: "cayley_gl.imgui.IO"
    window, impl, imguiio = cayley_gl.setup(title)
    # the grapher reads each caption from this list every frame; sync_formulas
    # puts a copy with the new caption in place when the problem changes
    curves: list[grapher2d.PlottedFunction] = [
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
    ]
    formulas: ContinuousFormulas | None = None
    formula_key: FormulaKey | None = None
    left: cayley_gl.Pane = grapher2d.open_pane(
        window,
        imguiio,
        curves,
        layers=[
            formula_layer(lambda: formulas),
            integral_approximation.layer(
                outer,
                window_title=OUTER_SUM_WINDOW,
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
                selection=picked,
            ),
        ],
        view_state=surface_view,
        controls_menu="Surface view",
    )

    def sync() -> None:
        """Bring the left pane up to date with the problem, when it changed:
        the outer sum's limits, the exact reduced function, the curves."""
        nonlocal exact, exact_total, synced_key
        previous: ProblemKey | None = synced_key
        key: ProblemKey = (
            surface_view.current,
            *bounds_of(shown),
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
        if previous is not None and previous[7] is not shown.inner:
            # the parts mean something else in the other order
            picked.select(None, None)
        # the layer keys its terms on the limits, not on what the curve means
        outer.revision += 1
        exact = exact_reduced_function(
            surfaces[surface_view.current].fn,
            *bounds_of(shown),
            shown.inner,
        )
        exact_total, _ = exact_value(
            surfaces[surface_view.current].fn,
            *bounds_of(shown),
            shown.inner,
        )
        left.invalidate()
        synced_key = key

    def sync_formulas() -> None:
        """Write the continuous problem out again, once a change of it is
        finished: each new formula is one run of LaTeX, so nothing is
        typeset while a control is still held or typed into."""
        nonlocal formulas, formula_key
        key: FormulaKey = (
            surface_view.current,
            *bounds_of(shown),
            shown.inner,
        )
        if key == formula_key or imgui.is_any_item_active():
            return
        formulas = continuous_formulas(
            surfaces[surface_view.current].fn,
            *bounds_of(shown),
            shown.inner,
        )
        formula_key = key
        if formulas is not None:
            curves[0] = dataclasses.replace(
                curves[0],
                latex=formulas.reduced_name,
            )
            curves[1] = dataclasses.replace(
                curves[1],
                latex=formulas.inner_sum_name,
            )

    def windows() -> None:
        nonlocal outer_term_set
        fn: typing.Callable[[Real, Real], Real] = surfaces[surface_view.current].fn
        if outer.selected_term != outer_term_set:
            # a click in the outer sum's table, which knows nothing of prisms
            picked.select(outer.selected_term, None, source=OUTER_SUM_WINDOW)
        draw_problem_window(
            shown,
            fn,
            exact_total,
            # the top right corner: the top left is where the formulas are
            window_anchor=(1.0, 0.0),
            selection=picked,
            formula_text=(
                formulas.text if formulas is not None and not labels.AVAILABLE else ()
            ),
            regions=regions,
        )
        # after the controls, so that this frame's panes draw this frame's problem
        sync()
        sync_formulas()
        draw_inner_sum_window(shown, fn, picked, window_anchor=(0.42, 1.0))
        # the outer sum's table shows the outer part, and scrolls to one
        # selected in another window
        outer_term_set, _ = selected_parts(shown, picked)
        outer.selected_term = outer_term_set
        if picked.wants_scroll(OUTER_SUM_WINDOW):
            outer.scroll_to_selected = True

    if not regions:
        cayley_gl.run_panes(
            window,
            impl,
            imguiio,
            [left, right],
            split_layout,
            windows=windows,
        )
        return
    above: cayley_gl.Pane = grapher2d.open_pane(
        window,
        imguiio,
        [],
        layers=[region_layer(shown, picked)],
        controls_menu="Region view",
    )
    cayley_gl.run_panes(
        window,
        impl,
        imguiio,
        [left, above, right],
        three_pane_layout,
        windows=windows,
    )


if typing.TYPE_CHECKING:
    # glfw's stubs type every window parameter as `_GLFWwindowPointerT`, which
    # does not exist at runtime: alias it for the annotations above.
    from glfw import _GLFWwindowPointerT

    GLFWWindow: typing.TypeAlias = _GLFWwindowPointerT
