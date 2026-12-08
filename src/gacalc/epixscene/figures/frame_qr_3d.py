"""The live figures of ``notebooks/frame-qr-3d.py``: a numeric frame in space, its
orthogonal set, the volume it spans, the forward map, and the inverse peeled one frame
vector at a time.

CC0, like the other figure helpers.
"""

from __future__ import annotations

from gacalc.epixscene.figures import point_of

__all__: list[str] = [
    "forward",
    "orthogonal",
    "reciprocal",
    "result",
    "step_0",
    "step_1",
    "step_2",
    "step_3",
    "volume",
]

import sympy

from gacalc.base import MultiVectorBase, Real
from gacalc.epixscene.figures import PlotValues, point_at, tex
from gacalc.epixscene.frame_scene import (
    BLUE,
    GRAY_EDGE,
    GREEN,
    ORIGIN3,
    PLANE_FILL,
    RED,
    LabelPos,
    PendingFigure,
    Point,
    arrow,
    box_edges,
    coordinate_grid,
    dashed_arrow,
    note,
    patch,
    right_angle,
    scene_3d,
)
from gacalc.g3 import G, Vector

# the projected extent of the parallelepiped and axes from CAMERA, plus room for labels
LOWER_LEFT: Point = Point(x=-0.8, y=-1.9)
UPPER_RIGHT: Point = Point(x=6.0, y=3.6)
# where a step's equation goes: high on the z axis, the text running to the right
EQUATION_AT: Point = Point(x=0, y=0, z=3.4)


def orthogonal(
    v_1: Vector,
    v_2: Vector,
    v_3: Vector,
    w_2: MultiVectorBase,
    w_3: MultiVectorBase,
) -> PendingFigure:
    """The frame (blue) and its orthogonal set (green), ``w_3`` normal to the plane of
    ``v_1`` and ``v_2``."""
    P_V1: Point = point_of(value=v_1)
    P_V2: Point = point_of(value=v_2)
    P_V3: Point = point_of(value=v_3)
    P_W2: Point = point_of(value=w_2)
    P_W3: Point = point_of(value=w_3)
    fig: PendingFigure
    with scene_3d(lower_left=LOWER_LEFT, upper_right=UPPER_RIGHT) as fig:
        coordinate_grid()
        patch(corners=[ORIGIN3, P_V1, P_V1 + P_V2, P_V2], color=PLANE_FILL)
        arrow(
            head=P_V1,
            color=BLUE,
            text=r"$\vec{\mathbf{v}}_1 = \vec{\mathbf{w}}_1$",
            offset=Point(x=12, y=4),
        )
        arrow(
            head=P_V2, color=BLUE, text=r"$\vec{\mathbf{v}}_2$", offset=Point(x=4, y=4)
        )
        arrow(
            head=P_V3, color=BLUE, text=r"$\vec{\mathbf{v}}_3$", offset=Point(x=4, y=4)
        )
        arrow(
            head=P_W2,
            color=GREEN,
            text=r"$\vec{\mathbf{w}}_2$",
            offset=Point(x=8, y=-10),
            align=LabelPos.r,
        )
        arrow(
            head=P_W3,
            color=GREEN,
            text=r"$\vec{\mathbf{w}}_3$",
            offset=Point(x=-4, y=4),
            align=LabelPos.l,
        )
        right_angle(corner=ORIGIN3, toward_a=P_V1, toward_b=P_W2)
        right_angle(corner=ORIGIN3, toward_a=P_W2, toward_b=P_W3)
        # w_3 is v_3 less its shadow in the plane: the dashed drop from v_3 to the plane
        dashed_arrow(tail=P_V3, head=P_V3 + (-1) * P_W3, color=GREEN)
    return fig


def volume(
    v_1: Vector,
    v_2: Vector,
    v_3: Vector,
    w_3: MultiVectorBase,
    height: Real,
    base_area: Real,
) -> PendingFigure:
    """The parallelepiped: its base area ``|w_1| * |w_2|`` and its height ``|w_3|``."""
    P_V1: Point = point_of(value=v_1)
    P_V2: Point = point_of(value=v_2)
    P_V3: Point = point_of(value=v_3)
    P_W3: Point = point_of(value=w_3)
    fig: PendingFigure
    with scene_3d(lower_left=LOWER_LEFT, upper_right=UPPER_RIGHT) as fig:
        coordinate_grid()
        patch(corners=[ORIGIN3, P_V1, P_V1 + P_V2, P_V2], color=PLANE_FILL)
        box_edges(a=P_V1, b=P_V2, c=P_V3, color=BLUE, width=0.8)
        dashed_arrow(tail=P_V3 + (-1) * P_W3, head=P_V3, color=GREEN)
        # left of the box's top corner and below its front corner, the plot's open parts
        note(
            at=P_V3,
            text=rf"$|\vec{{\mathbf{{w}}}}_3| = {sympy.latex(height)}$",
            color=GREEN,
            offset=Point(x=-10, y=0),
            align=LabelPos.l,
        )
        note(
            at=P_V1,
            offset=Point(x=-10, y=-20),
            align=LabelPos.bl,
            text=(
                r"$|\vec{\mathbf{w}}_1| * |\vec{\mathbf{w}}_2| = "
                rf"{sympy.latex(base_area)}$"
            ),
        )
    return fig


def forward(v_1: Vector, v_2: Vector, v_3: Vector) -> PendingFigure:
    """The unit cube (gray) and the frame's parallelepiped (blue) it maps to."""
    P_V1: Point = point_of(value=v_1)
    P_V2: Point = point_of(value=v_2)
    P_V3: Point = point_of(value=v_3)
    fig: PendingFigure
    with scene_3d(lower_left=LOWER_LEFT, upper_right=UPPER_RIGHT) as fig:
        coordinate_grid()
        box_edges(
            a=Point(x=1, y=0, z=0),
            b=Point(x=0, y=1, z=0),
            c=Point(x=0, y=0, z=1),
            color=GRAY_EDGE,
            width=1.2,
        )
        box_edges(a=P_V1, b=P_V2, c=P_V3, color=BLUE, width=0.8)
        arrow(
            head=P_V1,
            color=BLUE,
            text=r"$\vec{\mathbf{v}}_1$",
            offset=Point(x=4, y=-10),
            align=LabelPos.br,
        )
        arrow(
            head=P_V2,
            color=BLUE,
            text=r"$\vec{\mathbf{v}}_2$",
            offset=Point(x=8, y=-14),
            align=LabelPos.r,
        )
        arrow(
            head=P_V3,
            color=BLUE,
            text=r"$\vec{\mathbf{v}}_3$",
            offset=Point(x=-6, y=4),
            align=LabelPos.l,
        )
    return fig


def step_0(
    v_1: Vector,
    v_2: Vector,
    v_3: Vector,
    w_3: MultiVectorBase,
    y: Vector,
    values: PlotValues,
) -> PendingFigure:
    """The peel's setup: the plane of ``v_1``, ``v_2``, ``v_3`` over it, ``w_3``
    (green) and ``y`` (red)."""
    P_V1: Point = point_of(value=v_1)
    P_V2: Point = point_of(value=v_2)
    P_V3: Point = point_of(value=v_3)
    P_W3: Point = point_of(value=w_3)
    P_Y: Point = point_at(value=y, values=values)
    fig: PendingFigure
    with scene_3d(lower_left=LOWER_LEFT, upper_right=UPPER_RIGHT) as fig:
        coordinate_grid()
        patch(corners=[ORIGIN3, P_V1, P_V1 + P_V2, P_V2], color=PLANE_FILL)
        arrow(
            head=P_V1, color=BLUE, text=r"$\vec{\mathbf{v}}_1$", offset=Point(x=4, y=-8)
        )
        arrow(
            head=P_V2, color=BLUE, text=r"$\vec{\mathbf{v}}_2$", offset=Point(x=4, y=4)
        )
        arrow(
            head=P_V3, color=BLUE, text=r"$\vec{\mathbf{v}}_3$", offset=Point(x=4, y=4)
        )
        arrow(
            head=P_W3,
            color=GREEN,
            text=r"$\vec{\mathbf{w}}_3$",
            offset=Point(x=-4, y=4),
            align=LabelPos.l,
        )
        right_angle(corner=ORIGIN3, toward_a=P_V1, toward_b=P_W3)
        arrow(head=P_Y, color=RED, text=r"$\vec{\mathbf{y}}$")
    return fig


def step_1(
    v_1: Vector,
    v_2: Vector,
    v_3: Vector,
    w_3: MultiVectorBase,
    y: Vector,
    height: Real,
    x_3: Real,
    values: PlotValues,
) -> PendingFigure:
    """Reading ``x_3``: ``y``'s height above the plane over ``v_3``'s."""
    P_V1: Point = point_of(value=v_1)
    P_V2: Point = point_of(value=v_2)
    P_V3: Point = point_of(value=v_3)
    P_W3: Point = point_of(value=w_3)
    P_Y: Point = point_at(value=y, values=values)
    w_3_dot_y: Real = w_3.dot(y).scalar_part()
    fig: PendingFigure
    with scene_3d(lower_left=LOWER_LEFT, upper_right=UPPER_RIGHT) as fig:
        coordinate_grid()
        patch(corners=[ORIGIN3, P_V1, P_V1 + P_V2, P_V2], color=PLANE_FILL)
        arrow(
            head=P_V3,
            color=BLUE,
            text=r"$\vec{\mathbf{v}}_3$",
            offset=Point(x=-4, y=4),
            align=LabelPos.l,
        )
        arrow(head=P_Y, color=RED, text=r"$\vec{\mathbf{y}}$")
        dashed_arrow(
            tail=P_V3,
            head=P_V3 + (-1) * P_W3,
            color=BLUE,
            text=rf"$|\vec{{\mathbf{{w}}}}_3| = {sympy.latex(height)}$",
            offset=Point(x=-6, y=-14),
            align=LabelPos.l,
        )
        dashed_arrow(
            tail=P_Y,
            head=Point(x=P_Y.x1(), y=P_Y.x2(), z=0),
            color=RED,
            text=(
                r"$\frac{\vec{\mathbf{w}}_3 \cdot \vec{\mathbf{y}}}"
                r"{|\vec{\mathbf{w}}_3|} = "
                rf"{tex(value=w_3_dot_y / height, values=values)}$"
            ),
            offset=Point(x=6, y=-14),
        )
        note(
            at=EQUATION_AT,
            text=(
                r"$x_3 = \frac{\vec{\mathbf{w}}_3 \cdot \vec{\mathbf{y}}}"
                r"{|\vec{\mathbf{w}}_3|^2} = "
                rf"\frac{{{tex(value=w_3_dot_y, values=values)}}}"
                rf"{{{sympy.latex(height**2)}}} = {tex(value=x_3, values=values)}$"
            ),
            align=LabelPos.r,
        )
    return fig


def step_2(
    v_1: Vector,
    v_2: Vector,
    v_3: Vector,
    y: Vector,
    r_1: Vector,
    values: PlotValues,
) -> PendingFigure:
    """``y`` slid back along ``v_3`` into the plane: the remainder ``r_1``."""
    P_V1: Point = point_of(value=v_1)
    P_V2: Point = point_of(value=v_2)
    P_V3: Point = point_of(value=v_3)
    P_Y: Point = point_at(value=y, values=values)
    P_R1: Point = point_at(value=r_1, values=values)
    fig: PendingFigure
    with scene_3d(lower_left=LOWER_LEFT, upper_right=UPPER_RIGHT) as fig:
        coordinate_grid()
        patch(corners=[ORIGIN3, P_V1, P_V1 + P_V2, P_V2], color=PLANE_FILL)
        arrow(
            head=P_V3,
            color=BLUE,
            text=r"$\vec{\mathbf{v}}_3$",
            offset=Point(x=-4, y=4),
            align=LabelPos.l,
        )
        arrow(head=P_Y, color=RED, text=r"$\vec{\mathbf{y}}$")
        dashed_arrow(
            tail=P_Y,
            head=P_R1,
            color=BLUE,
            text=r"$-x_3 * \vec{\mathbf{v}}_3$",
            offset=Point(x=8, y=10),
        )
        arrow(
            head=P_R1,
            color=RED,
            text=r"$\vec{\mathbf{r}}_1$",
            offset=Point(x=6, y=-10),
            width=2.2,
        )
    return fig


def step_3(
    v_1: Vector,
    v_2: Vector,
    w_1: MultiVectorBase,
    w_2: MultiVectorBase,
    r_1: Vector,
    r_2: Vector,
    x_1: Real,
    x_2: Real,
    values: PlotValues,
) -> PendingFigure:
    """The 2D peel inside the plane: reading ``x_2``, removing ``x_2 * v_2``, and
    reading ``x_1``."""
    P_V1: Point = point_of(value=v_1)
    P_V2: Point = point_of(value=v_2)
    P_R1: Point = point_at(value=r_1, values=values)
    P_R2: Point = point_at(value=r_2, values=values)
    w_2_dot_r_1: Real = w_2.dot(r_1).scalar_part()
    fig: PendingFigure
    with scene_3d(lower_left=LOWER_LEFT, upper_right=UPPER_RIGHT) as fig:
        coordinate_grid()
        patch(corners=[ORIGIN3, P_V1, P_V1 + P_V2, P_V2], color=PLANE_FILL)
        arrow(
            head=P_V2,
            color=BLUE,
            text=r"$\vec{\mathbf{v}}_2$",
            offset=Point(x=-4, y=4),
            align=LabelPos.l,
        )
        arrow(
            head=P_R1, color=RED, text=r"$\vec{\mathbf{r}}_1$", offset=Point(x=6, y=4)
        )
        P_DROP: Point = Point(x=P_R1.x1(), y=0, z=0)
        dashed_arrow(tail=P_R1, head=P_DROP, color=RED)
        note(
            at=0.5 * (P_R1 + P_DROP),
            text=(
                r"$\frac{\vec{\mathbf{w}}_2 \cdot \vec{\mathbf{r}}_1}"
                r"{|\vec{\mathbf{w}}_2|} = "
                rf"{tex(value=w_2_dot_r_1 / w_2.magnitude(), values=values)}$"
            ),
            color=RED,
            offset=Point(x=8, y=0),
            align=LabelPos.r,
        )
        dashed_arrow(tail=P_R1, head=P_R2, color=BLUE)
        note(
            at=0.2 * P_R1 + 0.8 * P_R2,
            text=r"$-x_2 * \vec{\mathbf{v}}_2$",
            color=BLUE,
            offset=Point(x=0, y=4),
            align=LabelPos.tl,
        )
        arrow(
            head=P_R2,
            color=RED,
            text=r"$\vec{\mathbf{r}}_2 = x_1 * \vec{\mathbf{v}}_1$",
            offset=Point(x=-4, y=-10),
            align=LabelPos.bl,
            width=2.2,
        )
        note(
            at=EQUATION_AT,
            text=(
                rf"$x_2 = \frac{{{tex(value=w_2_dot_r_1, values=values)}}}"
                rf"{{{sympy.latex(w_2.magnitude_squared())}}} = "
                rf"{tex(value=x_2, values=values)}, \quad"
                r" x_1 = \frac{\vec{\mathbf{w}}_1 \cdot \vec{\mathbf{r}}_2}"
                r"{|\vec{\mathbf{w}}_1|^2} = "
                rf"\frac{{{tex(value=w_1.dot(r_2).scalar_part(), values=values)}}}"
                rf"{{{sympy.latex(w_1.magnitude_squared())}}} = "
                rf"{tex(value=x_1, values=values)}$"
            ),
            align=LabelPos.r,
        )
    return fig


def result(
    v_1: Vector,
    v_2: Vector,
    y: Vector,
    x: Vector,
    x_1: Real,
    x_2: Real,
    values: PlotValues,
) -> PendingFigure:
    """The recovered ``x`` (black), and ``x_1 * v_1 + x_2 * v_2 + x_3 * v_3`` tip to
    tail (blue) ending on ``y``."""
    P_Y: Point = point_at(value=y, values=values)
    P_X: Point = point_at(value=x, values=values)
    P_X1_V1: Point = point_at(value=G.from_real(x_1) * v_1, values=values)
    P_X2_V2: Point = point_at(value=G.from_real(x_2) * v_2, values=values)
    fig: PendingFigure
    with scene_3d(lower_left=LOWER_LEFT, upper_right=UPPER_RIGHT) as fig:
        coordinate_grid()
        arrow(
            head=P_Y,
            color=RED,
            text=(
                r"$\vec{\mathbf{y}} = f(\vec{\mathbf{x}}; "
                r"\vec{\mathbf{v}}_1, \vec{\mathbf{v}}_2, \vec{\mathbf{v}}_3)$"
            ),
        )
        arrow(
            head=P_X1_V1,
            color=BLUE,
            text=r"$x_1 * \vec{\mathbf{v}}_1$",
            offset=Point(x=4, y=-8),
        )
        dashed_arrow(tail=P_X1_V1, head=P_X1_V1 + P_X2_V2, color=BLUE)
        dashed_arrow(tail=P_X1_V1 + P_X2_V2, head=P_Y, color=BLUE)
        arrow(
            head=P_X,
            text=r"$\vec{\mathbf{x}}$",
            offset=Point(x=-4, y=4),
            align=LabelPos.l,
            width=2.2,
        )
    return fig


def reciprocal(
    v_1: Vector,
    v_2: Vector,
    v_3: Vector,
    reciprocal_3: MultiVectorBase,
) -> PendingFigure:
    """The last reciprocal vector (green), normal to the plane of ``v_1``, ``v_2``."""
    P_V1: Point = point_of(value=v_1)
    P_V2: Point = point_of(value=v_2)
    P_V3: Point = point_of(value=v_3)
    fig: PendingFigure
    with scene_3d(lower_left=LOWER_LEFT, upper_right=UPPER_RIGHT) as fig:
        coordinate_grid()
        patch(corners=[ORIGIN3, P_V1, P_V1 + P_V2, P_V2], color=PLANE_FILL)
        arrow(
            head=P_V1, color=BLUE, text=r"$\vec{\mathbf{v}}_1$", offset=Point(x=4, y=-8)
        )
        arrow(
            head=P_V2, color=BLUE, text=r"$\vec{\mathbf{v}}_2$", offset=Point(x=4, y=4)
        )
        arrow(
            head=P_V3, color=BLUE, text=r"$\vec{\mathbf{v}}_3$", offset=Point(x=4, y=4)
        )
        arrow(
            head=point_of(value=reciprocal_3),
            color=GREEN,
            text=(
                r"$\vec{\mathbf{v}}^3 = "
                r"\frac{\vec{\mathbf{w}}_3}{|\vec{\mathbf{w}}_3|^2}$"
            ),
            offset=Point(x=-4, y=4),
            align=LabelPos.l,
            width=2.4,
        )
    return fig
