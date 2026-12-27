"""The live figures of ``notebooks/frame-qr-2d.py``: a frame in the plane, its
orthogonal and orthonormal sets, the forward map and its QR split, and the inverse
peeled one frame vector at a time.

CC0, like the other figure helpers.
"""

from __future__ import annotations

__all__: list[str] = [
    "base_height",
    "forward",
    "orthogonal",
    "qr",
    "r_map",
    "reciprocal",
    "shadow",
    "step_0",
    "step_1",
    "step_2",
    "step_3",
]

from gacalc.base import MultiVectorBase, Real, with_basis_names
from gacalc.epixscene.figures import PlotValues, point_at, tex
from gacalc.epixscene.frame_scene import (
    BLUE,
    GRAY_FILL,
    GREEN,
    ORIGIN2,
    PURPLE,
    PURPLE_FILL,
    RED,
    LabelPos,
    PendingFigure,
    Point,
    arrow,
    dashed_arrow,
    note,
    patch,
    right_angle,
    scene_2d,
)
from gacalc.g2 import G, Vector

# the corners of every figure of the peel; they fit its plot values
PEEL_LOWER_LEFT: Point = Point(x=-0.6, y=-0.6)
PEEL_UPPER_RIGHT: Point = Point(x=4.0, y=3.8)


def orthogonal(
    v_1: Vector,
    v_2: Vector,
    w_2: MultiVectorBase,
    u_1: MultiVectorBase,
    u_2: MultiVectorBase,
    values: PlotValues,
) -> PendingFigure:
    """The frame (blue), its orthogonal set (green) and its orthonormal set
    (purple)."""
    P_V1: Point = point_at(value=v_1, values=values)
    P_V2: Point = point_at(value=v_2, values=values)
    P_W2: Point = point_at(value=w_2, values=values)
    P_U1: Point = point_at(value=u_1, values=values)
    P_U2: Point = point_at(value=u_2, values=values)
    fig: PendingFigure
    with scene_2d(
        lower_left=Point(x=-1.2, y=-0.6),
        upper_right=Point(x=3.0, y=2.6),
        unit_circle=True,
    ) as fig:
        arrow(head=P_V1, color=BLUE, text=r"$\vec{\mathbf{v}}_1 = \vec{\mathbf{w}}_1$")
        arrow(
            head=P_V2, color=BLUE, text=r"$\vec{\mathbf{v}}_2$", offset=Point(x=6, y=2)
        )
        arrow(
            head=P_W2,
            color=GREEN,
            text=r"$\vec{\mathbf{w}}_2$",
            offset=Point(x=-6, y=0),
            align=LabelPos.l,
        )
        right_angle(corner=ORIGIN2, toward_a=P_V1, toward_b=P_W2)
        # w_2 is v_2 minus its shadow on v_1: the dashed drop from v_2 to the v_1 line
        dashed_arrow(tail=P_V2, head=P_V2 - P_W2, color=GREEN)
        # the unit vectors last, so they sit on top of the longer w's they point along
        arrow(
            head=P_U1,
            color=PURPLE,
            width=3.0,
            text=r"$\hat{\mathbf{u}}_1$",
            offset=Point(x=4, y=-10),
        )
        arrow(
            head=P_U2,
            color=PURPLE,
            width=3.0,
            text=r"$\hat{\mathbf{u}}_2$",
            offset=Point(x=8, y=0),
        )
    return fig


def shadow(
    v_1: Vector,
    v_2: Vector,
    w_2: MultiVectorBase,
    v_2_shadow: MultiVectorBase,
    c_21: Real,
    values: PlotValues,
) -> PendingFigure:
    """``v_2``'s shadow ``c_21 * w_1`` on ``w_1`` (green), and ``w_2`` the rest."""
    P_V1: Point = point_at(value=v_1, values=values)
    P_V2: Point = point_at(value=v_2, values=values)
    P_W2: Point = point_at(value=w_2, values=values)
    P_SHADOW: Point = point_at(value=v_2_shadow, values=values)
    fig: PendingFigure
    with scene_2d(
        lower_left=Point(x=-1.2, y=-0.6),
        upper_right=Point(x=3.0, y=2.6),
    ) as fig:
        arrow(
            head=P_V1, color=BLUE, text=r"$\vec{\mathbf{w}}_1$", offset=Point(x=6, y=-4)
        )
        arrow(
            head=P_V2, color=BLUE, text=r"$\vec{\mathbf{v}}_2$", offset=Point(x=0, y=6)
        )
        arrow(
            head=P_SHADOW,
            color=GREEN,
            text=rf"${tex(value=c_21, values=values)} * \vec{{\mathbf{{w}}}}_1$",
            offset=Point(x=4, y=-10),
        )
        dashed_arrow(tail=P_SHADOW, head=P_V2, color=GREEN)
        note(
            at=0.5 * (P_SHADOW + P_V2),
            text=r"$\vec{\mathbf{w}}_2$",
            color=GREEN,
            offset=Point(x=8, y=0),
            align=LabelPos.r,
        )
        right_angle(corner=P_SHADOW, toward_a=P_V1, toward_b=P_W2)
    return fig


def base_height(
    v_1: Vector,
    v_2: Vector,
    w_2: MultiVectorBase,
    v_2_shadow: MultiVectorBase,
    base: Real,
    height: Real,
    area: Real,
    values: PlotValues,
) -> PendingFigure:
    """The frame's parallelogram, its base ``|w_1|`` and height ``|w_2|``."""
    P_V1: Point = point_at(value=v_1, values=values)
    P_V2: Point = point_at(value=v_2, values=values)
    P_W2: Point = point_at(value=w_2, values=values)
    P_SHADOW: Point = point_at(value=v_2_shadow, values=values)
    fig: PendingFigure
    with scene_2d(
        lower_left=Point(x=-1.2, y=-0.6),
        upper_right=Point(x=3.4, y=3.4),
    ) as fig:
        patch(corners=[ORIGIN2, P_V1, P_V1 + P_V2, P_V2], color=PURPLE_FILL)
        arrow(
            head=P_V1,
            color=BLUE,
            text=rf"$|\vec{{\mathbf{{w}}}}_1| = {tex(value=base, values=values)}$",
            offset=Point(x=6, y=-6),
        )
        arrow(
            head=P_V2,
            color=BLUE,
            text=r"$\vec{\mathbf{v}}_2$",
            offset=Point(x=-6, y=4),
            align=LabelPos.l,
        )
        dashed_arrow(tail=P_SHADOW, head=P_V2, color=GREEN)
        note(
            at=0.5 * (P_SHADOW + P_V2),
            text=rf"$|\vec{{\mathbf{{w}}}}_2| = {tex(value=height, values=values)}$",
            color=GREEN,
            offset=Point(x=-6, y=0),
            align=LabelPos.l,
        )
        right_angle(corner=P_SHADOW, toward_a=P_V1, toward_b=P_W2)
        note(
            at=Point(x=2.1, y=2.0),
            text=(
                rf"area $= |\vec{{\mathbf{{w}}}}_1| * |\vec{{\mathbf{{w}}}}_2| = "
                rf"{tex(value=area, values=values)}$"
            ),
        )
    return fig


def forward(v_1: Vector, v_2: Vector, values: PlotValues) -> PendingFigure:
    """The unit square (gray) and the frame's parallelogram (purple) it maps to."""
    P_V1: Point = point_at(value=v_1, values=values)
    P_V2: Point = point_at(value=v_2, values=values)
    P_E1: Point = Point(x=1, y=0)
    P_E2: Point = Point(x=0, y=1)
    fig: PendingFigure
    with scene_2d(
        lower_left=Point(x=-0.6, y=-0.6),
        upper_right=Point(x=3.4, y=3.4),
        basis=False,
    ) as fig:
        patch(corners=[ORIGIN2, P_V1, P_V1 + P_V2, P_V2], color=PURPLE_FILL)
        patch(corners=[ORIGIN2, P_E1, P_E1 + P_E2, P_E2], color=GRAY_FILL)
        arrow(
            head=P_E1,
            text=with_basis_names(latex=r"$\vec{\mathbf{e}}_1$"),
            offset=Point(x=0, y=-8),
            align=LabelPos.b,
        )
        arrow(
            head=P_E2,
            text=with_basis_names(latex=r"$\vec{\mathbf{e}}_2$"),
            offset=Point(x=-6, y=0),
            align=LabelPos.l,
        )
        arrow(head=P_V1, color=BLUE, text=r"$\vec{\mathbf{v}}_1$")
        arrow(
            head=P_V2,
            color=BLUE,
            text=r"$\vec{\mathbf{v}}_2$",
            offset=Point(x=0, y=8),
            align=LabelPos.t,
        )
    return fig


def r_map(
    r_e_1: MultiVectorBase, r_e_2: MultiVectorBase, values: PlotValues
) -> PendingFigure:
    """The unit square (gray) and its image under ``R`` (purple)."""
    P_E1: Point = Point(x=1, y=0)
    P_E2: Point = Point(x=0, y=1)
    P_R1: Point = point_at(value=r_e_1, values=values)
    P_R2: Point = point_at(value=r_e_2, values=values)
    fig: PendingFigure
    with scene_2d(
        lower_left=Point(x=-0.6, y=-0.6),
        upper_right=Point(x=4.6, y=2.2),
    ) as fig:
        patch(corners=[ORIGIN2, P_R1, P_R1 + P_R2, P_R2], color=PURPLE_FILL)
        patch(corners=[ORIGIN2, P_E1, P_E1 + P_E2, P_E2], color=GRAY_FILL)
        arrow(
            head=P_R1,
            color=BLUE,
            text=with_basis_names(latex=r"$R(\vec{\mathbf{e}}_1)$"),
            offset=Point(x=0, y=-8),
            align=LabelPos.b,
        )
        arrow(
            head=P_R2,
            color=BLUE,
            text=with_basis_names(latex=r"$R(\vec{\mathbf{e}}_2)$"),
            offset=Point(x=0, y=8),
            align=LabelPos.t,
        )
    return fig


def qr(
    r_e_1: MultiVectorBase,
    r_e_2: MultiVectorBase,
    v_1: Vector,
    v_2: Vector,
    u_1: MultiVectorBase,
    u_2: MultiVectorBase,
    values: PlotValues,
) -> PendingFigure:
    """``R``'s parallelogram (gray) turned by ``Q`` onto the frame's (purple)."""
    P_R1: Point = point_at(value=r_e_1, values=values)
    P_R2: Point = point_at(value=r_e_2, values=values)
    P_V1: Point = point_at(value=v_1, values=values)
    P_V2: Point = point_at(value=v_2, values=values)
    P_U1: Point = point_at(value=u_1, values=values)
    P_U2: Point = point_at(value=u_2, values=values)
    fig: PendingFigure
    with scene_2d(
        lower_left=Point(x=-1.2, y=-0.6),
        upper_right=Point(x=4.6, y=3.4),
        unit_circle=True,
    ) as fig:
        patch(corners=[ORIGIN2, P_R1, P_R1 + P_R2, P_R2], color=GRAY_FILL)
        patch(corners=[ORIGIN2, P_V1, P_V1 + P_V2, P_V2], color=PURPLE_FILL)
        arrow(
            head=P_U1,
            color=PURPLE,
            width=2.6,
            text=r"$\hat{\mathbf{u}}_1$",
            offset=Point(x=4, y=-8),
        )
        arrow(
            head=P_U2,
            color=PURPLE,
            width=2.6,
            text=r"$\hat{\mathbf{u}}_2$",
            offset=Point(x=-6, y=0),
            align=LabelPos.l,
        )
        arrow(
            head=P_V1,
            color=BLUE,
            text=with_basis_names(
                latex=r"$Q(R(\vec{\mathbf{e}}_1)) = \vec{\mathbf{v}}_1$"
            ),
        )
        arrow(
            head=P_V2,
            color=BLUE,
            text=with_basis_names(
                latex=r"$Q(R(\vec{\mathbf{e}}_2)) = \vec{\mathbf{v}}_2$"
            ),
            offset=Point(x=0, y=8),
            align=LabelPos.t,
        )
    return fig


def step_0(
    a_1: Vector,
    a_2: Vector,
    b_2: MultiVectorBase,
    y: Vector,
    w_1_dot_v_2: Real,
    values: PlotValues,
) -> PendingFigure:
    """The peel's setup: the frame (blue), ``y`` (red), the orthogonal set (green)."""
    P_A1: Point = point_at(value=a_1, values=values)
    P_A2: Point = point_at(value=a_2, values=values)
    P_B2: Point = point_at(value=b_2, values=values)
    P_Y: Point = point_at(value=y, values=values)
    fig: PendingFigure
    with scene_2d(lower_left=PEEL_LOWER_LEFT, upper_right=PEEL_UPPER_RIGHT) as fig:
        patch(corners=[ORIGIN2, P_A1, P_A1 + P_A2, P_A2], color=PURPLE_FILL)
        arrow(
            head=P_A1,
            color=BLUE,
            text=r"$\vec{\mathbf{v}}_1 = \vec{\mathbf{w}}_1$",
            offset=Point(x=0, y=-8),
            align=LabelPos.b,
        )
        arrow(
            head=P_A2,
            color=BLUE,
            text=r"$\vec{\mathbf{v}}_2$",
            offset=Point(x=-6, y=0),
            align=LabelPos.l,
        )
        arrow(
            head=P_B2,
            color=GREEN,
            text=r"$\vec{\mathbf{w}}_2$",
            offset=Point(x=-6, y=0),
            align=LabelPos.l,
            width=2.2,
        )
        right_angle(corner=ORIGIN2, toward_a=P_A1, toward_b=P_B2)
        arrow(head=P_Y, color=RED, text=r"$\vec{\mathbf{y}}$")
        note(
            at=Point(x=2.0, y=3.5),
            text=(
                r"$\vec{\mathbf{w}}_2 \cdot \vec{\mathbf{v}}_1 = 0$, but "
                r"$\vec{\mathbf{w}}_1 \cdot \vec{\mathbf{v}}_2 = "
                rf"{tex(value=w_1_dot_v_2, values=values)}$"
            ),
        )
    return fig


def step_1(
    a_1: Vector,
    a_2: Vector,
    b_2: MultiVectorBase,
    y: Vector,
    x_2: Real,
    values: PlotValues,
) -> PendingFigure:
    """Reading ``x_2``: ``y``'s height above ``v_1``'s line over ``v_2``'s."""
    P_A1: Point = point_at(value=a_1, values=values)
    P_A2: Point = point_at(value=a_2, values=values)
    P_Y: Point = point_at(value=y, values=values)
    w_2_dot_y: Real = b_2.dot(y).scalar_part()
    fig: PendingFigure
    with scene_2d(lower_left=PEEL_LOWER_LEFT, upper_right=PEEL_UPPER_RIGHT) as fig:
        arrow(
            head=P_A1,
            color=BLUE,
            text=r"$\vec{\mathbf{v}}_1$",
            offset=Point(x=0, y=-8),
            align=LabelPos.b,
        )
        arrow(
            head=P_A2,
            color=BLUE,
            text=r"$\vec{\mathbf{v}}_2$",
            offset=Point(x=-6, y=0),
            align=LabelPos.l,
        )
        arrow(head=P_Y, color=RED, text=r"$\vec{\mathbf{y}}$")
        dashed_arrow(
            tail=P_A2,
            head=Point(x=P_A2.x1(), y=0),
            color=BLUE,
            text=(
                r"$|\vec{\mathbf{w}}_2| = "
                rf"{tex(value=b_2.magnitude(), values=values)}$"
            ),
            offset=Point(x=-6, y=24),
            align=LabelPos.l,
        )
        dashed_arrow(
            tail=P_Y,
            head=Point(x=P_Y.x1(), y=0),
            color=RED,
            text=(
                r"$\frac{\vec{\mathbf{w}}_2 \cdot \vec{\mathbf{y}}}"
                r"{|\vec{\mathbf{w}}_2|} = "
                rf"{tex(value=w_2_dot_y / b_2.magnitude(), values=values)}$"
            ),
            offset=Point(x=6, y=24),
        )
        note(
            at=Point(x=2.0, y=3.5),
            text=(
                r"$x_2 = \frac{\vec{\mathbf{w}}_2 \cdot \vec{\mathbf{y}}}"
                r"{|\vec{\mathbf{w}}_2|^2} = "
                rf"\frac{{{tex(value=w_2_dot_y, values=values)}}}"
                rf"{{{tex(value=b_2.magnitude_squared(), values=values)}}}"
                rf" = {tex(value=x_2, values=values)}$"
            ),
        )
    return fig


def step_2(
    a_2: Vector, y: Vector, remainder: Vector, values: PlotValues
) -> PendingFigure:
    """``y`` slid back along ``v_2`` onto ``v_1``'s line: the remainder ``r``."""
    P_A2: Point = point_at(value=a_2, values=values)
    P_Y: Point = point_at(value=y, values=values)
    P_R: Point = point_at(value=remainder, values=values)
    fig: PendingFigure
    with scene_2d(lower_left=PEEL_LOWER_LEFT, upper_right=PEEL_UPPER_RIGHT) as fig:
        arrow(
            head=P_A2,
            color=BLUE,
            text=r"$\vec{\mathbf{v}}_2$",
            offset=Point(x=-6, y=0),
            align=LabelPos.l,
        )
        arrow(head=P_Y, color=RED, text=r"$\vec{\mathbf{y}}$")
        dashed_arrow(tail=P_Y, head=P_R, color=BLUE)
        note(
            at=0.5 * (P_Y + P_R),
            text=r"$-x_2 * \vec{\mathbf{v}}_2$",
            color=BLUE,
            offset=Point(x=8, y=0),
            align=LabelPos.r,
        )
        arrow(
            head=P_R,
            color=RED,
            text=r"$\vec{\mathbf{r}} = \vec{\mathbf{y}} - x_2 * \vec{\mathbf{v}}_2$",
            offset=Point(x=0, y=-20),
            align=LabelPos.b,
            width=2.2,
        )
    return fig


def step_3(
    a_1: Vector,
    a_2: Vector,
    b_1: MultiVectorBase,
    y: Vector,
    remainder: Vector,
    x: Vector,
    x_1: Real,
    x_2: Real,
    values: PlotValues,
) -> PendingFigure:
    """The recovered ``x`` (black), and ``x_1 * v_1 + x_2 * v_2`` (blue) ending on
    ``y``."""
    P_Y: Point = point_at(value=y, values=values)
    P_X: Point = point_at(value=x, values=values)
    fig: PendingFigure
    with scene_2d(lower_left=PEEL_LOWER_LEFT, upper_right=PEEL_UPPER_RIGHT) as fig:
        P_X1_A1: Point = point_at(value=G.from_real(x_1) * a_1, values=values)
        P_X2_A2: Point = point_at(value=G.from_real(x_2) * a_2, values=values)
        arrow(
            head=P_Y,
            color=RED,
            text=(
                r"$\vec{\mathbf{y}} = "
                r"f(\vec{\mathbf{x}})$"
            ),
        )
        arrow(
            head=P_X1_A1,
            color=BLUE,
            text=r"$x_1 * \vec{\mathbf{v}}_1$",
            offset=Point(x=0, y=-8),
            align=LabelPos.b,
        )
        dashed_arrow(tail=P_X1_A1, head=P_X1_A1 + P_X2_A2, color=BLUE)
        note(
            at=P_X1_A1 + 0.5 * P_X2_A2,
            text=r"$x_2 * \vec{\mathbf{v}}_2$",
            color=BLUE,
            offset=Point(x=8, y=0),
            align=LabelPos.r,
        )
        # x can lie along y, so it is drawn after y, thicker, to stay visible
        arrow(
            head=P_X,
            text=r"$\vec{\mathbf{x}}$",
            offset=Point(x=-6, y=4),
            align=LabelPos.l,
            width=3.0,
        )
        note(
            at=Point(x=2.0, y=3.5),
            text=(
                r"$x_1 = \frac{\vec{\mathbf{w}}_1 \cdot \vec{\mathbf{r}}}"
                r"{|\vec{\mathbf{w}}_1|^2} = "
                r"\frac{"
                rf"{tex(value=b_1.dot(remainder).scalar_part(), values=values)}"
                r"}"
                rf"{{{tex(value=b_1.magnitude_squared(), values=values)}}}"
                rf" = {tex(value=x_1, values=values)}$"
            ),
        )
    return fig


def reciprocal(
    a_1: Vector,
    a_2: Vector,
    b_2: MultiVectorBase,
    reciprocal_2: MultiVectorBase,
    values: PlotValues,
) -> PendingFigure:
    """The last reciprocal vector (green), at a right angle to ``v_1``."""
    P_A1: Point = point_at(value=a_1, values=values)
    P_A2: Point = point_at(value=a_2, values=values)
    P_B2: Point = point_at(value=b_2, values=values)
    fig: PendingFigure
    with scene_2d(
        lower_left=PEEL_LOWER_LEFT,
        upper_right=PEEL_UPPER_RIGHT,
        unit_circle=True,
    ) as fig:
        arrow(
            head=P_A1,
            color=BLUE,
            text=r"$\vec{\mathbf{v}}_1$",
            offset=Point(x=0, y=-8),
            align=LabelPos.b,
        )
        arrow(
            head=P_A2,
            color=BLUE,
            text=r"$\vec{\mathbf{v}}_2$",
            offset=Point(x=-6, y=0),
            align=LabelPos.l,
        )
        arrow(
            head=point_at(value=reciprocal_2, values=values),
            color=GREEN,
            text=(
                r"$\vec{\mathbf{v}}^2 = "
                r"\frac{\vec{\mathbf{w}}_2}{|\vec{\mathbf{w}}_2|^2}$"
            ),
            offset=Point(x=-6, y=6),
            align=LabelPos.l,
            width=2.4,
        )
        right_angle(corner=ORIGIN2, toward_a=P_A1, toward_b=P_B2, size=0.12)
    return fig
