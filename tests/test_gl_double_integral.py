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

"""The double-integral grapher's numbers and windows, with no GL context.

The same double sum is computed three ways, one for each window that prints it:
as the sum of the prisms, as the rectangle sum over the cells, and as the outer
sum of inner sums the left pane draws.  They must agree.  The windows are drawn
in a Dear ImGui frame with no window behind it.
"""

import itertools
import math
import typing
from collections.abc import Iterator

import pytest
import sympy

from gacalc.base import Real

imgui = pytest.importorskip("imgui_bundle.imgui")

from gacalc.gl import (  # noqa: E402  (after the importorskip)
    double_integral,
    grapher3d,
    integral_approximation,
)
from gacalc.gl.double_integral import (  # noqa: E402
    DoubleIntegralState,
    InnerVariable,
    Region,
    Selection,
)


def bowl(x: Real, y: Real) -> Real:
    """x² + y² + x: not symmetric in x and y, so a swapped index shows."""
    return x * x + y * y + x


@pytest.fixture
def frame() -> Iterator[None]:
    """One Dear ImGui frame, and no renderer behind it."""
    context: imgui.internal.Context = imgui.create_context()
    io: imgui.IO = imgui.get_io()
    io.display_size = imgui.ImVec2(1280, 800)
    io.delta_time = 1.0 / 60.0
    # no settings file: a saved window layout would be read by the next real run
    io.set_ini_filename("")
    # no renderer uploads the font texture, so say one would on request
    io.backend_flags |= imgui.BackendFlags_.renderer_has_textures.value
    imgui.new_frame()
    yield
    imgui.end_frame()
    imgui.destroy_context(context)


@pytest.mark.parametrize(
    ("inner", "fraction_x", "fraction_y"),
    list(itertools.product(InnerVariable, (0.0, 0.5, 1.0), (0.0, 0.25))),
)
def test_the_three_sums_agree(
    inner: InnerVariable,
    fraction_x: float,
    fraction_y: float,
) -> None:
    """The prisms' sum, the rectangle sum, and the outer sum of inner sums."""
    shown: DoubleIntegralState = DoubleIntegralState(
        a=-1.0,
        b=2.0,
        c=0.5,
        d=1.5,
        nx=5,
        ny=3,
        inner=inner,
        fraction_x=fraction_x,
        fraction_y=fraction_y,
    )
    prisms: float = double_integral.prism_sum(
        double_integral.prism_terms(
            bowl,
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
    cells: float = double_integral.rectangle_sum(
        bowl,
        shown.a,
        shown.b,
        shown.c,
        shown.d,
        shown.nx,
        shown.ny,
        shown.fraction_x,
        shown.fraction_y,
    )
    # the outer sum, as the left pane's layer computes it: rectangles under the
    # discrete reduced function, whose value at a point is an inner sum
    inner_is_y: bool = inner is InnerVariable.Y

    def discrete_reduced(outer_value: float) -> float:
        return double_integral.reduced_at(
            bowl,
            shown.a,
            shown.b,
            shown.c,
            shown.d,
            inner,
            outer_value,
            shown.ny if inner_is_y else shown.nx,
            shown.fraction_y if inner_is_y else shown.fraction_x,
        )

    outer_terms: tuple[integral_approximation.RectangleTerm, ...] = (
        integral_approximation.rectangle_terms(
            discrete_reduced,
            shown.a if inner_is_y else shown.c,
            shown.b if inner_is_y else shown.d,
            shown.nx if inner_is_y else shown.ny,
            shown.fraction_x if inner_is_y else shown.fraction_y,
        )
    )
    outer: float = integral_approximation.rectangle_sum(outer_terms)
    assert prisms == pytest.approx(cells)
    assert outer == pytest.approx(cells)
    # each row of the "Inner sum" window adds up to its row of the outer sum
    outer_index: int
    outer_term: integral_approximation.RectangleTerm
    for outer_index, outer_term in enumerate(outer_terms):
        inner_terms: tuple[integral_approximation.RectangleTerm, ...]
        _, inner_terms = double_integral.inner_sum_terms(shown, bowl, outer_index)
        assert integral_approximation.rectangle_sum(inner_terms) == pytest.approx(
            outer_term.height,
        )


def test_sample_point_buttons_for_x_and_y_get_different_ids(
    frame: None,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The "Double integral" window draws left, midpoint and right twice, once
    for each variable: six buttons, six widget IDs."""
    ids: list[int] = []
    draw_small_button: typing.Callable[[str], bool] = imgui.small_button

    def watched(label: str) -> bool:
        pressed: bool = draw_small_button(label)
        ids.append(imgui.get_item_id())
        return pressed

    with monkeypatch.context() as patch:
        patch.setattr(imgui, "small_button", watched)
        double_integral.draw_problem_window(
            DoubleIntegralState(),
            bowl,
            exact=None,
            window_anchor=(0.0, 0.0),
        )
    assert len(ids) == 6
    assert len(set(ids)) == 6


@pytest.mark.parametrize("inner", list(InnerVariable))
def test_the_windows_draw_without_a_gl_context(
    frame: None,
    inner: InnerVariable,
) -> None:
    """Both of the owner's windows draw for either inner variable, and a selected
    outer part past the last one falls back to the first."""
    shown: DoubleIntegralState = DoubleIntegralState(inner=inner)
    double_integral.draw_problem_window(
        shown,
        bowl,
        exact=1.0,
        window_anchor=(0.0, 0.0),
    )
    double_integral.draw_inner_sum_window(
        shown,
        bowl,
        Selection(outer=99),
        window_anchor=(0.5, 1.0),
    )


def prism_layer_for(
    shown: DoubleIntegralState,
    selection: Selection,
) -> grapher3d.Layer:
    """The prism layer on one surface, set up with mesh helpers that call no GL."""
    layer: grapher3d.Layer = double_integral.prism_layer(shown, selection=selection)
    layer.setup(
        grapher3d.LayerTools(
            surfaces=[
                grapher3d.Surface(
                    fn=bowl,
                    label="bowl",
                    color=(0.5, 0.5, 0.5),
                    latex="f",
                ),
            ],
            view=grapher3d.View3D(),
            build_lines=lambda verts: grapher3d.LineMesh(vao=0, vbo=0, count=0),
            update_lines=lambda mesh, verts: None,
            draw_lines=lambda mesh, color: None,
            build_colored=lambda positions, colors: grapher3d.ColoredMesh(
                vao=0,
                position_vbo=0,
                color_vbo=0,
                count=0,
            ),
            update_colored=lambda mesh, positions, colors: None,
            draw_colored=lambda mesh: None,
        ),
    )
    return layer


class Table:
    """Stands in for ``double_integral.draw_terms_table``: records what a window
    asked it to draw, and answers with the row a test wants clicked.

    The real table submits only the rows in view, and on a window's first frame
    that is one or two, so a test of which rows are selected reads the request.
    """

    def __init__(
        self, monkeypatch: pytest.MonkeyPatch, click: int | None = None
    ) -> None:
        self.rows: int = 0
        self.selected_row: int | None = None
        self.marked_rows: list[int] = []

        def record(
            table_id: str,
            columns: typing.Sequence[str],
            rows: typing.Sequence[typing.Sequence[str]],
            selected_row: int | None,
            marked_rows: typing.Container[int],
            scroll_to: int | None,
        ) -> int | None:
            self.rows = len(rows)
            self.selected_row = selected_row
            self.marked_rows = [row for row in range(len(rows)) if row in marked_rows]
            return click

        monkeypatch.setattr(double_integral, "draw_terms_table", record)


@pytest.mark.parametrize(
    ("inner", "selected_row", "marked_rows"),
    [
        (InnerVariable.Y, 2 * 3 + 1, [6, 7, 8]),
        (InnerVariable.X, 1 * 3 + 2, [2, 5, 8]),
    ],
)
def test_the_prisms_table_shows_the_selection(
    frame: None,
    monkeypatch: pytest.MonkeyPatch,
    inner: InnerVariable,
    selected_row: int,
    marked_rows: typing.Sequence[int],
) -> None:
    """With outer part 2 and inner part 1 selected, "Prisms" draws that prism's
    row selected and tints the rows of the whole outer part."""
    shown: DoubleIntegralState = DoubleIntegralState(nx=3, ny=3, inner=inner)
    layer: grapher3d.Layer = prism_layer_for(shown, Selection(outer=2, inner=1))
    table: Table = Table(monkeypatch)
    layer.windows()
    assert table.rows == 9
    assert table.selected_row == selected_row
    assert table.marked_rows == list(marked_rows)


def test_a_click_in_the_prisms_table_selects_that_prism(
    frame: None,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Row 7 of 3 by 3 parts is ``i = 2, j = 1``: with ``dx, then dy`` its outer
    part is ``j`` and its inner part ``i``.  A second click clears it."""
    shown: DoubleIntegralState = DoubleIntegralState(nx=3, ny=3, inner=InnerVariable.X)
    selection: Selection = Selection()
    layer: grapher3d.Layer = prism_layer_for(shown, selection)
    Table(monkeypatch, click=7)
    layer.windows()
    assert (selection.outer, selection.inner) == (1, 2)
    assert selection.source == "Prisms"
    layer.windows()
    assert (selection.outer, selection.inner) == (None, None)


def test_the_inner_sum_window_shows_and_takes_the_selection(
    frame: None,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """ "Inner sum" draws the selected inner part's row selected; a click on
    another row selects it in the same outer part, and a click on the selected
    row leaves the outer part selected by itself."""
    shown: DoubleIntegralState = DoubleIntegralState()
    selection: Selection = Selection(outer=2, inner=1)
    table: Table = Table(monkeypatch, click=3)
    double_integral.draw_inner_sum_window(shown, bowl, selection, (0.5, 1.0))
    assert (table.rows, table.selected_row) == (4, 1)
    assert (selection.outer, selection.inner) == (2, 3)
    double_integral.draw_inner_sum_window(shown, bowl, selection, (0.5, 1.0))
    assert (selection.outer, selection.inner) == (2, None)


def test_rows_with_one_first_cell_get_different_ids(
    frame: None,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Rows of a table may begin with the same cell (every row of "Prisms" in
    one outer part begins with the same ``i``): each is still its own widget.
    The table is drawn twice, since on a window's first frame it has no height
    yet and submits one row."""
    ids: list[int] = []
    draw_selectable: typing.Callable[..., tuple[bool, bool]] = imgui.selectable

    def watched(label: str, selected: bool, flags: int) -> tuple[bool, bool]:
        result: tuple[bool, bool] = draw_selectable(label, selected, flags)
        ids.append(imgui.get_item_id())
        return result

    monkeypatch.setattr(imgui, "selectable", watched)

    def draw() -> None:
        imgui.begin("table")
        double_integral.draw_terms_table(
            "rows",
            ("i", "value"),
            [("0", str(row)) for row in range(6)],
            None,
            frozenset({2}),
            None,
        )
        imgui.end()

    draw()
    imgui.end_frame()
    imgui.new_frame()
    ids.clear()
    draw()
    assert len(ids) == 6
    assert len(set(ids)) == 6


def product(x: Real, y: Real) -> Real:
    """x * y."""
    return x * y


def test_the_window_writes_the_formulas_as_text_when_asked(
    frame: None,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """An image with no texExpToPng shows the continuous problem as text in the
    "Double integral" window."""
    written: list[str] = []
    real_text_wrapped: typing.Callable[[str], None] = imgui.text_wrapped

    def record(text: str) -> None:
        written.append(text)
        real_text_wrapped(text)

    monkeypatch.setattr(imgui, "text_wrapped", record)
    shown: double_integral.DoubleIntegralState = double_integral.DoubleIntegralState()
    formulas: double_integral.ContinuousFormulas | None = (
        double_integral.continuous_formulas(
            product,
            shown.a,
            shown.b,
            shown.c,
            shown.d,
            shown.inner,
        )
    )
    assert formulas is not None
    double_integral.draw_problem_window(
        shown,
        product,
        4.0,
        window_anchor=(0.0, 0.0),
        formula_text=formulas.text,
    )
    assert written[-3:] == [
        "integral from x = 0 to 2 of integral from y = 0 to 2 of x * y dy dx = 4",
        "g(x) = integral from y = 0 to 2 of x * y dy = 2 * x",
        "integral from x = 0 to 2 of g(x) dx = 4",
    ]


@pytest.mark.parametrize("fn", [product, bowl])
@pytest.mark.parametrize(
    "inner",
    [double_integral.InnerVariable.Y, double_integral.InnerVariable.X],
)
def test_formulas_name_the_order_and_write_every_star(
    fn: typing.Callable[[Real, Real], Real],
    inner: double_integral.InnerVariable,
) -> None:
    """Two integrands, in both orders: the iterated integral
    names both variables in the order integrated, and no product is written by
    juxtaposition (SymPy's default)."""
    formulas: double_integral.ContinuousFormulas | None = (
        double_integral.continuous_formulas(fn, 0.0, 2.0, 0.0, 2.0, inner)
    )
    assert formulas is not None
    order: str = (
        r"\, dy \, dx" if inner is double_integral.InnerVariable.Y else r"\, dx \, dy"
    )
    assert order in formulas.iterated
    assert r"x y" not in formulas.iterated and r"2 x" not in formulas.reduced


def product_of(x: Real, y: Real) -> Real:
    """x * y."""
    return x * y


#: y from 0 up to the line y = x, for x from 0 to 2: a triangle.
UNDER_THE_LINE: Region = Region(
    label="under the line y = x",
    lower=lambda x: 0 * x,
    upper=lambda x: x,
    outer_low=0.0,
    outer_high=2.0,
)
#: y between the parabolas x² and 2 - x², for x from -1 to 1.
BETWEEN_PARABOLAS: Region = Region(
    label="between y = x² and y = 2 - x²",
    lower=lambda x: x * x,
    upper=lambda x: 2 - x * x,
    outer_low=-1.0,
    outer_high=1.0,
)
#: The triangle again, described the other way: x from y to 2, for y from 0 to 2.
RIGHT_OF_THE_LINE: Region = Region(
    label="right of the line x = y",
    lower=lambda y: y,
    upper=lambda y: 2 + 0 * y,
    outer_low=0.0,
    outer_high=2.0,
    inner=InnerVariable.X,
)
REGIONS: list[Region] = [UNDER_THE_LINE, BETWEEN_PARABOLAS, RIGHT_OF_THE_LINE]


def state_over(
    region: Region, nx: int, ny: int, fraction: float
) -> DoubleIntegralState:
    """A state that integrates over ``region``, its outer interval the region's."""
    inner_is_y: bool = region.inner is InnerVariable.Y
    return DoubleIntegralState(
        a=region.outer_low if inner_is_y else 0.0,
        b=region.outer_high if inner_is_y else 0.0,
        c=0.0 if inner_is_y else region.outer_low,
        d=0.0 if inner_is_y else region.outer_high,
        nx=nx,
        ny=ny,
        inner=region.inner,
        fraction_x=fraction,
        fraction_y=fraction,
        region=region,
    )


@pytest.mark.parametrize("region", REGIONS, ids=lambda region: region.label)
@pytest.mark.parametrize("fraction", [0.0, 0.5, 1.0])
def test_the_sums_agree_over_a_region_bounded_by_curves(
    region: Region,
    fraction: float,
) -> None:
    """The prisms' sum, the outer sum of inner sums, the sum of the discrete
    reduced values, and a double loop written here."""
    shown: DoubleIntegralState = state_over(region, nx=5, ny=3, fraction=fraction)
    inner_is_y: bool = region.inner is InnerVariable.Y
    n_outer: int = shown.nx if inner_is_y else shown.ny
    n_inner: int = shown.ny if inner_is_y else shown.nx
    outer_width: float = (region.outer_high - region.outer_low) / n_outer
    # written out here, with nothing of the module's: at each outer sample point
    # the inner interval is read from the two curves and cut into equal parts
    by_hand: float = 0.0
    outer_index: int
    for outer_index in range(n_outer):
        at: float = region.outer_low + (outer_index + fraction) * outer_width
        low: float = float(region.lower(at))
        inner_width: float = (float(region.upper(at)) - low) / n_inner
        inner_index: int
        for inner_index in range(n_inner):
            along: float = low + (inner_index + fraction) * inner_width
            height: float = float(bowl(at, along) if inner_is_y else bowl(along, at))
            by_hand += height * inner_width * outer_width
    terms: tuple[double_integral.PrismTerm, ...] = double_integral.prism_terms(
        bowl,
        *double_integral.bounds_of(shown),
        shown.nx,
        shown.ny,
        shown.fraction_x,
        shown.fraction_y,
    )
    assert double_integral.prism_sum(terms) == pytest.approx(by_hand)
    assert double_integral.discrete_reduced_sum(
        bowl,
        *double_integral.bounds_of(shown),
        shown.nx,
        shown.ny,
        shown.inner,
        shown.fraction_x,
        shown.fraction_y,
    ) == pytest.approx(by_hand)

    def discrete_reduced(outer_value: float) -> float:
        return double_integral.reduced_at(
            bowl,
            *double_integral.bounds_of(shown),
            shown.inner,
            outer_value,
            n_inner,
            fraction,
        )

    outer_terms: tuple[integral_approximation.RectangleTerm, ...] = (
        integral_approximation.rectangle_terms(
            discrete_reduced,
            region.outer_low,
            region.outer_high,
            n_outer,
            fraction,
        )
    )
    assert integral_approximation.rectangle_sum(outer_terms) == pytest.approx(by_hand)
    outer_term: integral_approximation.RectangleTerm
    for outer_index, outer_term in enumerate(outer_terms):
        inner_terms: tuple[integral_approximation.RectangleTerm, ...]
        _, inner_terms = double_integral.inner_sum_terms(shown, bowl, outer_index)
        assert integral_approximation.rectangle_sum(inner_terms) == pytest.approx(
            outer_term.height,
        )
    # every prism stands inside the region: between the two curves at its
    # part's sample point
    term: double_integral.PrismTerm
    for term in terms:
        at = term.sample_x if inner_is_y else term.sample_y
        inner_low: float = term.y0 if inner_is_y else term.x0
        inner_high: float = term.y1 if inner_is_y else term.x1
        assert float(region.lower(at)) <= inner_low + 1e-12
        assert inner_high <= float(region.upper(at)) + 1e-12


def test_the_exact_value_over_a_region_is_sympys() -> None:
    """x * y under the line y = x, for x from 0 to 2, integrates to 2; the
    midpoint sums approach it; and both descriptions of the triangle agree."""
    shown: DoubleIntegralState = state_over(UNDER_THE_LINE, nx=40, ny=40, fraction=0.5)
    numeric: float | None
    symbolic: sympy.Expr | None
    numeric, symbolic = double_integral.exact_value(
        product_of,
        *double_integral.bounds_of(shown),
        shown.inner,
    )
    assert symbolic == 2
    assert numeric == pytest.approx(2.0)
    approximation: float = double_integral.rectangle_sum(
        product_of,
        *double_integral.bounds_of(shown),
        shown.nx,
        shown.ny,
        shown.fraction_x,
        shown.fraction_y,
    )
    assert math.isclose(approximation, 2.0, rel_tol=1e-3)
    other_way: DoubleIntegralState = state_over(
        RIGHT_OF_THE_LINE,
        nx=40,
        ny=40,
        fraction=0.5,
    )
    assert (
        double_integral.exact_value(
            product_of,
            *double_integral.bounds_of(other_way),
            other_way.inner,
        )[1]
        == 2
    )


def test_the_exact_value_between_two_parabolas() -> None:
    """Against the integral written out with SymPy here."""
    x: sympy.Symbol
    y: sympy.Symbol
    x, y = sympy.symbols("x y", real=True)
    expected: sympy.Expr = sympy.integrate(
        sympy.integrate(x * x + y * y + x, (y, x * x, 2 - x * x)),
        (x, -1, 1),
    )
    shown: DoubleIntegralState = state_over(BETWEEN_PARABOLAS, nx=4, ny=4, fraction=0.0)
    assert (
        double_integral.exact_value(
            bowl,
            *double_integral.bounds_of(shown),
            shown.inner,
        )[1]
        == expected
    )


def test_two_pairs_of_curved_limits_are_refused() -> None:
    with pytest.raises(ValueError, match="only one pair"):
        double_integral.prism_terms(
            bowl,
            lambda y: y,
            2.0,
            lambda x: x,
            2.0,
            2,
            2,
        )


@pytest.mark.parametrize(
    "region",
    [None, *REGIONS],
    ids=lambda region: "rectangle" if region is None else region.label,
)
def test_the_window_offers_the_regions_without_a_gl_context(
    frame: None,
    region: Region | None,
) -> None:
    """The region list, the limits written as formulas and the widths as a
    range are drawn, and drawing them changes nothing."""
    shown: DoubleIntegralState = (
        DoubleIntegralState()
        if region is None
        else state_over(region, nx=4, ny=3, fraction=0.5)
    )
    before: DoubleIntegralState = DoubleIntegralState(**vars(shown))
    double_integral.draw_problem_window(
        shown,
        bowl,
        exact=None,
        window_anchor=(1.0, 0.0),
        selection=Selection(),
        regions=REGIONS,
    )
    assert shown == before


def test_choosing_a_region_takes_its_order_and_its_outer_interval() -> None:
    shown: DoubleIntegralState = DoubleIntegralState(a=-3.0, b=3.0, c=-1.0, d=1.0)
    double_integral.choose_region(shown, BETWEEN_PARABOLAS)
    assert (shown.inner, shown.a, shown.b) == (InnerVariable.Y, -1.0, 1.0)
    # the other pair is kept for the rectangle to come back to
    assert (shown.c, shown.d) == (-1.0, 1.0)
    double_integral.choose_region(shown, None)
    assert double_integral.bounds_of(shown) == (-1.0, 1.0, -1.0, 1.0)


def test_the_other_order_is_found_from_either_description() -> None:
    both_ways: Region = Region(
        label="under the line, both ways",
        lower=UNDER_THE_LINE.lower,
        upper=UNDER_THE_LINE.upper,
        outer_low=0.0,
        outer_high=2.0,
        other_order=RIGHT_OF_THE_LINE,
    )
    listed: list[Region] = [both_ways, BETWEEN_PARABOLAS]
    assert double_integral.other_description(both_ways, listed) is RIGHT_OF_THE_LINE
    assert double_integral.other_description(RIGHT_OF_THE_LINE, listed) is both_ways
    assert double_integral.other_description(BETWEEN_PARABOLAS, listed) is None


def test_the_cells_seen_from_above_are_the_prisms_bases() -> None:
    shown: DoubleIntegralState = state_over(BETWEEN_PARABOLAS, nx=4, ny=3, fraction=0.5)
    terms: tuple[double_integral.PrismTerm, ...] = double_integral.prism_terms(
        bowl,
        *double_integral.bounds_of(shown),
        shown.nx,
        shown.ny,
        shown.fraction_x,
        shown.fraction_y,
    )
    triangles: typing.Any
    lines: typing.Any
    triangles, lines = double_integral.build_footprints(terms)
    assert triangles.reshape(-1, 3, 3).shape[0] == 2 * len(terms)
    assert lines.reshape(-1, 2, 3).shape[0] == 4 * len(terms)
    # flat on the plot, and inside the box that holds the region
    assert not triangles.reshape(-1, 3)[:, 2].any()
    assert triangles.reshape(-1, 3)[:, 0].min() == pytest.approx(-1.0)
    assert triangles.reshape(-1, 3)[:, 1].max() <= 2.0
