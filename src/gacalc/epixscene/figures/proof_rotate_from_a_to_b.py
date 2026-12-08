"""The live figures of ``notebooks/proof-rotate-from-a-to-b.py``: two rotations
commute, and three turns carry ``a`` onto ``b``'s direction.

CC0, like the other figure helpers.
"""

from __future__ import annotations

__all__: list[str] = ["commute", "given", "turn_1", "turn_2", "turn_3"]

from gacalc.epixscene.bootstrap_live import (
    BLACK,
    BLUE,
    GREEN,
    PURPLE,
    LabelPos,
    PendingFigure,
    Point,
    arrow,
    dashed_arrow,
    scene_around,
)
from gacalc.epixscene.figures import PlotValues, point_at
from gacalc.g2 import Vector


def commute(
    x: Vector,
    first_only: Vector,
    second_only: Vector,
    first_then_second: Vector,
    values: PlotValues,
) -> PendingFigure:
    """``x`` turned by ``theta_1`` first (green) or ``theta_2`` first (blue), and both
    orders landing on the same vector (purple)."""
    P_X: Point = point_at(value=x, values=values)
    P_AFTER_1: Point = point_at(value=first_only, values=values)
    P_AFTER_2: Point = point_at(value=second_only, values=values)
    P_BOTH: Point = point_at(value=first_then_second, values=values)
    fig: PendingFigure
    with scene_around(
        points=[P_X, P_AFTER_1, P_AFTER_2, P_BOTH],
        unit_circle=True,
    ) as fig:
        arrow(head=P_X, color=BLACK, text=r"$\vec{\mathbf{x}}$")
        arrow(
            head=P_BOTH,
            color=PURPLE,
            text=(
                r"$\vec{\mathbf{r}}(\vec{\mathbf{r}}(\vec{\mathbf{x}};\theta_1);"
                r"\theta_2)$"
            ),
            align=LabelPos.l,
        )
        dashed_arrow(
            tail=Point(x=0, y=0),
            head=P_AFTER_1,
            color=GREEN,
            text=r"$\vec{\mathbf{r}}(\vec{\mathbf{x}};\theta_1)$",
        )
        dashed_arrow(
            tail=Point(x=0, y=0),
            head=P_AFTER_2,
            color=BLUE,
            text=r"$\vec{\mathbf{r}}(\vec{\mathbf{x}};\theta_2)$",
            align=LabelPos.l,
        )
    return fig


def given(a: Vector, b: Vector, values: PlotValues) -> PendingFigure:
    """``a`` and ``b``."""
    P_A: Point = point_at(value=a, values=values)
    P_B: Point = point_at(value=b, values=values)
    fig: PendingFigure
    with scene_around(points=[P_A, P_B], unit_circle=True) as fig:
        arrow(head=P_A, color=BLACK, text=r"$\vec{\mathbf{a}}$")
        arrow(head=P_B, color=BLACK, text=r"$\vec{\mathbf{b}}$")
    return fig


def turn_1(
    a: Vector, b: Vector, a_on_axis: Vector, b_prime: Vector, values: PlotValues
) -> PendingFigure:
    """Turn 1: ``a`` swung onto the ``e_1`` axis, ``b`` riding along to ``b'``."""
    P_A: Point = point_at(value=a, values=values)
    P_B: Point = point_at(value=b, values=values)
    P_A_ON_AXIS: Point = point_at(value=a_on_axis, values=values)
    P_B_PRIME: Point = point_at(value=b_prime, values=values)
    fig: PendingFigure
    with scene_around(
        points=[P_A, P_B, P_A_ON_AXIS, P_B_PRIME],
        unit_circle=True,
    ) as fig:
        dashed_arrow(
            tail=Point(x=0, y=0),
            head=P_A,
            color=BLACK,
            text=r"$\vec{\mathbf{a}}$",
        )
        dashed_arrow(
            tail=Point(x=0, y=0),
            head=P_B,
            color=BLACK,
            text=r"$\vec{\mathbf{b}}$",
        )
        arrow(
            head=P_A_ON_AXIS,
            color=BLACK,
            text=r"$|\vec{\mathbf{a}}| * \vec{\mathbf{e}}_1$",
            offset=Point(x=-6, y=-8),
            align=LabelPos.bl,
        )
        arrow(head=P_B_PRIME, color=BLACK, text=r"$\vec{\mathbf{b}}'$")
    return fig


def turn_2(
    a_on_axis: Vector, b_prime: Vector, a_turned: Vector, values: PlotValues
) -> PendingFigure:
    """Turn 2: ``|a| * e_1`` turned onto ``b'``'s direction (purple)."""
    P_A_ON_AXIS: Point = point_at(value=a_on_axis, values=values)
    P_B_PRIME: Point = point_at(value=b_prime, values=values)
    P_A_TURNED: Point = point_at(value=a_turned, values=values)
    fig: PendingFigure
    with scene_around(
        points=[P_A_ON_AXIS, P_B_PRIME, P_A_TURNED],
        unit_circle=True,
    ) as fig:
        arrow(
            head=P_A_ON_AXIS,
            color=BLACK,
            text=r"$|\vec{\mathbf{a}}| * \vec{\mathbf{e}}_1$",
            offset=Point(x=-6, y=-8),
            align=LabelPos.bl,
        )
        arrow(
            head=P_A_TURNED,
            color=PURPLE,
            text=(
                r"$\tfrac{|\vec{\mathbf{a}}|}{|\vec{\mathbf{b}}|} "
                r"* \vec{\mathbf{b}}'$"
            ),
            align=LabelPos.l,
        )
        arrow(
            head=P_B_PRIME,
            color=BLACK,
            text=r"$\vec{\mathbf{b}}'$",
            offset=Point(x=8, y=-6),
            align=LabelPos.br,
        )
    return fig


def turn_3(a: Vector, b: Vector, a_image: Vector, values: PlotValues) -> PendingFigure:
    """Turn 3: the three turns land ``a`` on ``b``'s direction (purple)."""
    P_A: Point = point_at(value=a, values=values)
    P_B: Point = point_at(value=b, values=values)
    P_A_IMAGE: Point = point_at(value=a_image, values=values)
    fig: PendingFigure
    with scene_around(points=[P_A, P_B, P_A_IMAGE], unit_circle=True) as fig:
        arrow(head=P_A, color=BLACK, text=r"$\vec{\mathbf{a}}$")
        arrow(
            head=P_A_IMAGE,
            color=PURPLE,
            text=(
                r"$\vec{\mathbf{r}}(\vec{\mathbf{a}}; "
                r"\vec{\mathbf{a}}, \vec{\mathbf{b}})$"
            ),
            align=LabelPos.l,
        )
        arrow(
            head=P_B,
            color=BLACK,
            text=r"$\vec{\mathbf{b}}$",
            offset=Point(x=8, y=-6),
            align=LabelPos.br,
        )
    return fig
