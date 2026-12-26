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

"""The figure helpers on degenerate plot values, and the label colour they leave set.

A notebook invites its reader to change the plot values, so a helper must either skip
a mark that has nothing to show or raise an error that says to change the values; a
helper that sets the label colour sets it back, because ePiX draws a dot in the label
colour."""

from collections.abc import Callable

import pytest
import sympy

pytest.importorskip("epix")

import epix  # noqa: E402
from epix import Point  # noqa: E402
from epix.figure import _Pending as PendingFigure  # noqa: E402

from gacalc.epixscene import frame_scene, line_scene  # noqa: E402
from gacalc.epixscene.figures import everything_in_2d, one_dimension  # noqa: E402
from gacalc.g2 import Vector, e_1, e_2  # noqa: E402

PURPLE: epix.Color = epix.rgb(r=0.5, g=0.0, b=0.5)


def eepic_of(draw: Callable[[], None]) -> str:
    """The eepic text of a small figure that ``draw`` draws into."""
    fig: PendingFigure
    with epix.figure(
        lower_left=Point(x=-3, y=-3),
        upper_right=Point(x=3, y=3),
        size="2x2in",
    ) as fig:
        draw()
    return eepic_text(fig=fig)


def eepic_text(fig: PendingFigure) -> str:
    """The eepic text of a finished figure."""
    text: str | None = fig.eepic
    assert text is not None
    return text


def nothing() -> None:
    """Draw nothing."""


@pytest.mark.parametrize(
    "draw",
    [
        lambda: frame_scene.right_angle(
            corner=Point(x=0, y=0),
            toward_a=Point(x=0, y=0),
            toward_b=Point(x=0, y=1),
        ),
        lambda: frame_scene.right_angle(
            corner=Point(x=0, y=0),
            toward_a=Point(x=1, y=0),
            toward_b=Point(x=0, y=0),
        ),
        lambda: frame_scene.angle_mark(first=Point(x=0, y=0), second=Point(x=0, y=1)),
        lambda: frame_scene.angle_mark(first=Point(x=1, y=0), second=Point(x=0, y=0)),
        lambda: frame_scene.angle_mark(first=Point(x=1, y=0), second=Point(x=2, y=0)),
        lambda: frame_scene.angle_mark(first=Point(x=1, y=0), second=Point(x=-2, y=0)),
    ],
)
def test_a_mark_with_nothing_to_show_draws_nothing(draw: Callable[[], None]) -> None:
    assert eepic_of(draw=draw) == eepic_of(draw=nothing)


@pytest.mark.parametrize(
    ("first", "second"),
    [
        (Point(x=0, y=0), Point(x=1, y=1)),
        (Point(x=1, y=1), Point(x=0, y=0)),
        (Point(x=1, y=0), Point(x=2, y=0)),
        (Point(x=1, y=0), Point(x=0, y=2)),
    ],
)
def test_product_triangle_names_the_degenerate_values(
    first: Point, second: Point
) -> None:
    with pytest.raises(ValueError, match="change the plot values"):
        frame_scene.product_triangle_corners(first=first, second=second)


def test_slanted_number_line_rejects_a_zero_unit() -> None:
    with pytest.raises(ValueError, match="change the plot values"):
        eepic_of(
            draw=lambda: line_scene.slanted_number_line(
                unit=Point(x=0, y=0),
                low=-1,
                high=1,
                color=PURPLE,
            ),
        )


def test_relative_lines_reject_a_zero_scale() -> None:
    m: sympy.Symbol = sympy.Symbol("m")
    b_1: sympy.Symbol = sympy.Symbol("b_1")
    with pytest.raises(ValueError, match="change the plot values"):
        one_dimension.relative(output_at=lambda k: 1.0, values=[(m, 0), (b_1, 1)])


def test_relative_lines_follow_the_plot_values() -> None:
    m: sympy.Symbol = sympy.Symbol("m")
    b_1: sympy.Symbol = sympy.Symbol("b_1")
    fig: PendingFigure = one_dimension.relative(
        output_at=lambda k: -3.0 * k + 2.0,
        values=[(m, -3), (b_1, 2)],
    )
    # the translated line, unit -3 with its 0 at 2, holds -2..3 between -7 and 9
    assert "$-2$" in eepic_text(fig=fig)
    assert "$3$" in eepic_text(fig=fig)


def test_habit_label_follows_the_plot_values() -> None:
    m: sympy.Symbol = sympy.Symbol("m")
    b_1: sympy.Symbol = sympy.Symbol("b_1")
    fig: PendingFigure = one_dimension.habit(
        inputs=[-1, 0, 1],
        outputs=[-5.0, -2.0, 1.0],
        values=[(m, 3), (b_1, -2)],
    )
    assert "$y = 3 * x + -2$" in eepic_text(fig=fig)


def test_stretched_rejects_parallel_vectors() -> None:
    a: Vector = 1 * e_1 + 0 * e_2
    b: Vector = 2 * e_1 + 0 * e_2
    with pytest.raises(ValueError, match="change the plot values"):
        everything_in_2d.stretched(a=a, b=b, point=a, image=b, values=[])


@pytest.mark.parametrize(
    "helper",
    [
        lambda: line_scene.graph_line(
            start=Point(x=0, y=0),
            end=Point(x=1, y=1),
            color=PURPLE,
            text="$y$",
        ),
        lambda: line_scene.relative_number_line(
            line=0,
            origin=0,
            unit=1,
            low=-1,
            high=1,
            color=PURPLE,
            text="$S_m$",
        ),
        lambda: line_scene.count_across(
            top_line=1,
            top_at=1,
            bottom_line=0,
            bottom_at=1,
            color=PURPLE,
        ),
        lambda: line_scene.slanted_number_line(
            unit=Point(x=1, y=1),
            low=-1,
            high=1,
            color=PURPLE,
            labels=(1,),
        ),
        lambda: line_scene.plot_row(input_value=1, output_value=2, turn=1, text="$p$"),
    ],
)
def test_a_helper_leaves_the_label_colour_black(helper: Callable[[], None]) -> None:
    def then_a_dot() -> None:
        helper()
        epix.dot(at=Point(x=2, y=2))

    def reset_then_a_dot() -> None:
        helper()
        epix.label_color(color=epix.black())
        epix.dot(at=Point(x=2, y=2))

    assert eepic_of(draw=then_a_dot) == eepic_of(draw=reset_then_a_dot)


def test_plot_row_draws_its_dot_in_purple() -> None:
    def row() -> None:
        line_scene.plot_row(input_value=1, output_value=2, turn=1, text="")

    # a dot is a \\circle put in the label colour; purple is rgb(0.5, 0, 0.5)
    dot: str = next(
        line for line in eepic_of(draw=row).splitlines() if "circle" in line
    )
    assert "\\color{rgb_7f007f}" in dot
