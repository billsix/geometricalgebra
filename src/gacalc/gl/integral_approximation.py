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
a plotted function and lists them in an ImGui window: the controls (which
function, ``a``, ``b``, ``n``, where in each part the height is read), a table
with one row per rectangle (its width, its height, its area), and the sum over
the whole interval.  Clicking a row picks out its rectangle in the plot.  A
runner adds it to the grapher::

    grapher2d.run(FUNCTIONS, layers=[integral_approximation.layer()])

The window, the view, panning and zooming are the grapher's own.
"""

import dataclasses
import math
import types
import typing

import numpy as np
import OpenGL.GL as GL

from gacalc.gl import cayley_gl, grapher2d

# imgui via cayley_gl so glfw + OpenGL.GL import before imgui_bundle.
imgui: types.ModuleType = cayley_gl.imgui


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

#: The most parts the window's slider offers.
MAX_PARTS: int = 200

#: The window's width when it first opens, in pixels.
WINDOW_WIDTH: float = 460.0

#: How many rows of the table show before it scrolls.
VISIBLE_ROWS: int = 12

#: The table's columns: the term's number, where its height is read, its width,
#: its height, its area.
COLUMN_TITLES: tuple[str, ...] = ("i", "x_i", "dx", "f(x_i)", "f(x_i) * dx")


def format_number(value: float) -> str:
    """A number as the window prints it: six significant digits, and
    ``undefined`` for a value a function does not have.

    >>> format_number(0.375)
    '0.375'
    >>> format_number(2.0 / 3.0)
    '0.666667'
    >>> format_number(math.nan)
    'undefined'
    """
    return "undefined" if math.isnan(value) else f"{value:.6g}"


#: How opaque the selected rectangle's fill is.
SELECTED_ALPHA: float = 0.8

#: The colour of the selected rectangle's edges.
SELECTED_OUTLINE: grapher2d.Color = (1.0, 1.0, 1.0)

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
    #: The term whose row is selected in the table, or None.
    selected_term: int | None = None
    #: Whether the rectangles are drawn (the window shows either way).
    show_rectangles: bool = True
    #: Set by a caller that selected a term itself: the table scrolls to the
    #: selected row once, and clears this.
    scroll_to_selected: bool = False


@dataclasses.dataclass
class _Drawn:
    """The grapher's tools and this layer's meshes, from ``setup`` on."""

    tools: grapher2d.LayerTools
    fill: grapher2d.DynamicLines
    outline: grapher2d.DynamicLines
    selected_fill: grapher2d.DynamicLines
    selected_outline: grapher2d.DynamicLines
    uploaded_key: TermsKey | None = None
    #: The terms and the selection the two ``selected`` meshes were built from.
    uploaded_selection: tuple[TermsKey | None, int | None] | None = None


def layer(
    state: IntegralState | None = None,
    window_title: str = "Integral approximation",
    show_controls: bool = True,
    window_anchor: tuple[float, float] | None = None,
) -> grapher2d.Layer:
    """The layer that draws the rectangle approximation of one of the grapher's
    functions (filled rectangles the grid shows through, and their edges, in the
    function's colour) and lists its terms and their sum in an ImGui window.

    Args:
        state: what to show; a fresh :class:`IntegralState` when omitted.
        window_title: the ImGui window's title (and its identity: two layers in
            one program need two titles).
        show_controls: False leaves the controls out of the window, for a caller
            that sets ``state`` itself.
        window_anchor: where the window first opens
            (``cayley_gl.place_next_window``); the top right when omitted.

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
        # a selection past the last term (n was lowered) is no selection
        if shown.selected_term is not None and not (
            0 <= shown.selected_term < len(terms)
        ):
            shown.selected_term = None
        return terms

    def setup(tools: grapher2d.LayerTools) -> None:
        nonlocal drawn
        # placeholders (one degenerate triangle, one degenerate edge); the first
        # frame uploads the real rectangles
        drawn = _Drawn(
            tools=tools,
            fill=tools.build_mesh(np.zeros(9, dtype=np.float32)),
            outline=tools.build_mesh(np.zeros(6, dtype=np.float32)),
            selected_fill=tools.build_mesh(np.zeros(9, dtype=np.float32)),
            selected_outline=tools.build_mesh(np.zeros(6, dtype=np.float32)),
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
        if drawn is None or not shown.show_rectangles:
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
        # the selected rectangle again, on top: a denser fill and white edges
        selection: tuple[TermsKey | None, int | None] = (
            terms_key,
            shown.selected_term,
        )
        if selection != drawn.uploaded_selection:
            picked: tuple[RectangleTerm, ...] = (
                () if shown.selected_term is None else (current[shown.selected_term],)
            )
            upload(drawn.selected_fill, build_rectangle_fill(picked))
            upload(drawn.selected_outline, build_rectangle_outline(picked))
            drawn.uploaded_selection = selection
        if drawn.selected_fill.count:
            drawn.tools.draw_mesh_translucent(
                drawn.selected_fill,
                color,
                SELECTED_ALPHA,
            )
        if drawn.selected_outline.count:
            drawn.tools.draw_mesh(
                drawn.selected_outline,
                SELECTED_OUTLINE,
                GL.GL_LINES,
            )

    def draw_controls() -> None:
        """Which function, the interval, the number of parts, the sample point."""
        if drawn is None:
            return
        index: int
        plotted: grapher2d.PlottedFunction
        for index, plotted in enumerate(drawn.tools.functions):
            # labels come from the caller: two functions may share one
            imgui.push_id(index)
            if imgui.radio_button(plotted.label, index == shown.function_index):
                shown.function_index = index
            imgui.pop_id()
        _, shown.a = imgui.input_float("a", shown.a, 0.1, 1.0, "%.3f")
        _, shown.b = imgui.input_float("b", shown.b, 0.1, 1.0, "%.3f")
        parts: int
        _, parts = imgui.slider_int("n", shown.n, 1, MAX_PARTS)
        # a typed-in value can be outside the slider's range
        shown.n = max(1, min(parts, MAX_PARTS))
        _, shown.fraction = imgui.slider_float(
            "sample point",
            shown.fraction,
            0.0,
            1.0,
        )
        if imgui.small_button("left"):
            shown.fraction = 0.0
        imgui.same_line()
        if imgui.small_button("midpoint"):
            shown.fraction = 0.5
        imgui.same_line()
        if imgui.small_button("right"):
            shown.fraction = 1.0

    def draw_terms(current: tuple[RectangleTerm, ...]) -> None:
        """The width, then one row per rectangle, then the sum."""
        width: float = (shown.b - shown.a) / shown.n
        imgui.text(f"dx = (b - a) / n = {format_number(width)}")
        flags: int = (
            imgui.TableFlags_.borders.value
            | imgui.TableFlags_.row_bg.value
            | imgui.TableFlags_.scroll_y.value
        )
        table_height: float = (
            VISIBLE_ROWS + 1
        ) * imgui.get_text_line_height_with_spacing()
        if imgui.begin_table(
            "terms",
            len(COLUMN_TITLES),
            flags,
            imgui.ImVec2(0.0, table_height),
        ):
            imgui.table_setup_scroll_freeze(0, 1)  # the header row stays put
            title: str
            for title in COLUMN_TITLES:
                imgui.table_setup_column(title)
            imgui.table_headers_row()
            # only the rows in view are submitted
            clipper: typing.Any = imgui.ListClipper()
            clipper.begin(len(current))
            while clipper.step():
                i: int
                for i in range(clipper.display_start, clipper.display_end):
                    term: RectangleTerm = current[i]
                    imgui.table_next_row()
                    imgui.table_next_column()
                    # the whole row is the thing to click; a second click
                    # on the selected row clears the selection
                    clicked: bool
                    clicked, _ = imgui.selectable(
                        str(i),
                        i == shown.selected_term,
                        imgui.SelectableFlags_.span_all_columns.value,
                    )
                    if clicked:
                        shown.selected_term = None if i == shown.selected_term else i
                    cell: str
                    for cell in (
                        format_number(term.sample_x),
                        format_number(term.width),
                        format_number(term.height),
                        format_number(term.area),
                    ):
                        imgui.table_next_column()
                        imgui.text(cell)
            if shown.scroll_to_selected and clipper.items_height > 0.0:
                # every row has one height, known once the clipper has
                # measured one
                if shown.selected_term is not None:
                    imgui.set_scroll_y(
                        max(
                            0.0,
                            (shown.selected_term - VISIBLE_ROWS // 2)
                            * clipper.items_height,
                        ),
                    )
                shown.scroll_to_selected = False
            imgui.end_table()
        imgui.separator()
        imgui.text(
            f"sum of f(x_i) * dx, i = 0 .. {shown.n - 1}  =  "
            f"{format_number(rectangle_sum(current))}",
        )

    def windows() -> None:
        if drawn is None:
            return
        if window_anchor is None:
            first_use: int = imgui.Cond_.first_use_ever.value
            display_width: float = imgui.get_io().display_size.x
            imgui.set_next_window_pos(
                imgui.ImVec2(max(0.0, display_width - WINDOW_WIDTH - 20.0), 40.0),
                first_use,
            )
            imgui.set_next_window_size(imgui.ImVec2(WINDOW_WIDTH, 0.0), first_use)
        else:
            cayley_gl.place_next_window(window_anchor, WINDOW_WIDTH)
        expanded: bool
        expanded, _ = imgui.begin(window_title)
        if expanded:
            if show_controls:
                draw_controls()
                imgui.separator()
            # after the controls, so the table shows this frame's choices
            draw_terms(current_terms())
        # end() pairs with begin() whether or not the window is expanded
        imgui.end()

    return grapher2d.Layer(setup=setup, draw=draw, windows=windows)
