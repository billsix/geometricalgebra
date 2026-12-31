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
import typing
from collections.abc import Iterator

import pytest

from gacalc.base import Real

imgui = pytest.importorskip("imgui_bundle.imgui")

from gacalc.gl import (  # noqa: E402  (after the importorskip)
    double_integral,
    integral_approximation,
)
from gacalc.gl.double_integral import (  # noqa: E402
    DoubleIntegralState,
    InnerVariable,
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
        selected_outer=99,
        window_anchor=(0.5, 1.0),
    )
