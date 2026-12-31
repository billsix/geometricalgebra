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

"""2D graphing calculator -- plot authored ``f(x)`` functions.

:func:`run` opens a window and plots a list of first-class Python functions --
authored in the caller's source, graphing-calculator style, not typed in at
runtime -- over a pannable, zoomable set of axes with tick marks and a grid.
The imgui menubar's Controls menu sets the view: x/y center (pan), the y
half-height (zoom), and the tick/grid spacing.  A caller writes a short runner::

    import math

    from gacalc.gl import grapher2d

    grapher2d.run(
        [
            grapher2d.PlottedFunction(
                fn=math.sin,
                label="sin(x)",
                color=(0.95, 0.35, 0.35),
                latex=r"\\sin(x)",
            )
        ]
    )

The window, imgui and GL context, the menubar helpers and the frame steps come
from :mod:`gacalc.gl.cayley_gl`; the solid-colour line pipeline and the VAO/VBO
builders from :mod:`gacalc.gl._pipeline`.  The view is the plot->NDC **ortho
edge** realised onto the projection stack (:mod:`gacalc.gl.matrix_stack`): an
affine, invertible map from plot space to NDC, the same Cayley-graph machinery
as :mod:`gacalc.cayley`.

The geometry builders are plain numpy and need no GL context; only :func:`run`
opens a window.
"""

import contextlib
import dataclasses
import enum
import math
import types
import typing

import glfw
import numpy as np
import OpenGL.GL as GL

import gacalc.gl.matrix_stack as ms
from gacalc.base import basis_label
from gacalc.gl import SHADER_DIR, cayley_gl, gl_state, shader_pipelines
from gacalc.gl import _pipeline as _p
from gacalc.gl import labels as _labels

if typing.TYPE_CHECKING:
    # glfw types window handles as `_GLFWwindowPointerT`: private, absent at
    # runtime, so alias it under TYPE_CHECKING for the callback annotation.
    from glfw import _GLFWwindowPointerT

    GLFWWindow: typing.TypeAlias = _GLFWwindowPointerT


# imgui via cayley_gl so glfw + OpenGL.GL import before imgui_bundle.
imgui: types.ModuleType = cayley_gl.imgui

#: An RGB color in 0..1 -- the uniform the line pipeline reads.
Color: typing.TypeAlias = tuple[float, float, float]


@dataclasses.dataclass(frozen=True)
class PlottedFunction:
    """One graphed function: the callable, a label, its colour, and the LaTeX
    (authored in source) that the billboard renderer typesets as its caption."""

    fn: typing.Callable[[float], float]
    label: str
    color: Color
    latex: str


# ---------------------------------------------------------------------------
# Fixed plot extents (world/plot coordinates) for the grid and axes, which are
# built once over this range; pan/zoom only move the ortho window across them.
# The curves instead resample to the visible window each time the view moves.
# ---------------------------------------------------------------------------

PLOT_HALF_RANGE: float = 50.0  # grid/axes span [-50, 50] in x and y

# Pinned labels (LayerTools.draw_pinned_labels), in pixels: where the first
# line's top left corner is (under the menu bar), the first line's height (the
# others are drawn at its scale), and the space between lines.
PINNED_LABEL_LEFT: float = 24.0
PINNED_LABEL_TOP: float = 44.0
PINNED_LABEL_HEIGHT: float = 46.0
PINNED_LABEL_GAP: float = 10.0
TICK_LENGTH: float = 0.15  # half-length of an axis tick mark, world units

GRID_COLOR: Color = (0.16, 0.16, 0.2)
AXIS_COLOR: Color = (0.6, 0.6, 0.72)

# Basis-vector reference frame (the BASIS backdrop): unit e1/e2 arrows measured
# in plot units, so they scale with zoom like the grid, mirroring the 3D
# cayley_gl.draw_axis convention -- e1 red, e2 green, the origin a white dot.
BASIS_HEAD_LEN: float = 0.18  # arrowhead length, fraction of the unit shaft
BASIS_HEAD_HALF_W: float = 0.09  # arrowhead half-width, plot units
ORIGIN_DOT_RADIUS: float = 0.08  # plot units
E1_COLOR: Color = (1.0, 0.25, 0.25)
E2_COLOR: Color = (0.25, 0.95, 0.35)
ORIGIN_COLOR: Color = (1.0, 1.0, 1.0)


class Backdrop(enum.Enum):
    """What reference frame is drawn behind the plotted curves."""

    GRID = enum.auto()  # graph paper: grid + axes + tick marks
    AXES = enum.auto()  # just the axes with tick marks
    BASIS = enum.auto()  # the origin (white dot) and the e1/e2 unit vectors


@dataclasses.dataclass
class View2D:
    """The pannable/zoomable ortho window over plot space."""

    center_x: float = 0.0
    center_y: float = 0.0
    half_height: float = 8.0  # world units from center to top edge (zoom)
    tick_spacing: float = 1.0
    backdrop: Backdrop = Backdrop.GRID
    show_labels: bool = True


@dataclasses.dataclass
class DynamicLines:
    """A GL mesh whose vertices are re-uploaded when the view changes."""

    vao: int
    vbo: int
    count: int


@dataclasses.dataclass(frozen=True)
class LayerTools:
    """What :func:`run` lends a :class:`Layer`: the plotted functions, the view,
    and the grapher's own mesh helpers, so a layer draws with the grapher's
    pipeline in the grapher's plot coordinates."""

    functions: typing.Sequence[PlottedFunction]
    view: View2D
    #: Upload a vertex array (plot coordinates, z = 0) as a new mesh.
    build_mesh: typing.Callable[[np.ndarray], DynamicLines]
    #: Replace a mesh's vertices.
    update_mesh: typing.Callable[[DynamicLines, np.ndarray], None]
    #: Draw a mesh in one colour with the given primitive (``GL.GL_LINES``, ...).
    draw_mesh: typing.Callable[[DynamicLines, Color, int], None]
    #: Draw a ``GL_TRIANGLES`` mesh in one colour, blended over what is already
    #: drawn with the given opacity (0 invisible, 1 opaque).
    draw_mesh_translucent: typing.Callable[[DynamicLines, Color, float], None]
    #: Typeset LaTeX lines, one under the other, from the pane's top left
    #: corner, for a pane ``w`` by ``h`` pixels.  They are pinned to the
    #: screen: panning and zooming do not move them.  Draws nothing while
    #: the labels are switched off or the image has no ``texExpToPng``.
    draw_pinned_labels: typing.Callable[[typing.Sequence[str], int, int], None]


@dataclasses.dataclass(frozen=True)
class Layer:
    """Something a caller draws on top of the grapher: three functions, usually
    closures that share the layer's state.

    ``setup`` runs once, when the window and the GL context exist.  ``draw`` runs
    each frame after the backdrop and before the curves, with the plot's view on
    the matrix stack and the depth test off, so what a layer draws last is on top;
    it takes the framebuffer's width and height.  ``windows`` runs each frame
    where the menu bar is drawn, and draws the layer's ImGui windows; it must not
    call GL."""

    setup: typing.Callable[[LayerTools], None]
    draw: typing.Callable[[int, int], None]
    windows: typing.Callable[[], None]


# ---------------------------------------------------------------------------
# Geometry builders -- plain numpy float arrays of GL_LINES / GL_LINE_STRIP
# vertices in plot coordinates (z = 0).
# ---------------------------------------------------------------------------


#: The largest magnitude a vertex coordinate (a 32-bit float) can hold.
LARGEST_VERTEX_COORDINATE: float = float(np.finfo(np.float32).max)


def value_or_nan(fn: typing.Callable[[float], float], x: float) -> float:
    """``fn(x)``, or NaN where ``fn`` has no value (a pole, a square root of a
    negative number, an overflow), so a plot skips the point and the window stays
    open.

    >>> value_or_nan(lambda x: 1.0 / x, 4.0)
    0.25
    >>> value_or_nan(lambda x: 1.0 / x, 0.0)
    nan
    >>> value_or_nan(math.sqrt, -1.0)
    nan

    A value too large for the 32-bit floats the vertex buffer holds counts as no
    value as well:

    >>> value_or_nan(lambda x: 10.0**x, 300.0)
    nan
    """
    try:
        y: float = float(fn(x))
    except ArithmeticError, ValueError:
        return math.nan
    return y if abs(y) <= LARGEST_VERTEX_COORDINATE else math.nan


def sample_curve(
    fn: typing.Callable[[float], float],
    x_lo: float,
    x_hi: float,
    n_samples: int,
) -> np.ndarray:
    """Sample ``fn`` across ``[x_lo, x_hi]`` into a GL_LINE_STRIP vertex array.

    The sample range and count follow the visible window -- one point per pixel
    column -- the way a graphing calculator plots.  Tying the sampling to the
    view keeps the polyline smooth when zoomed in and stops it degenerating
    into dropped sub-pixel segments (the dashed-at-the-peaks look) when zoomed
    out, which a fixed sample set over a fixed range cannot do at both ends.

    >>> sample_curve(lambda x: 2.0 * x, 0.0, 1.0, 3).reshape(-1, 3).tolist()
    [[0.0, 0.0, 0.0], [0.5, 1.0, 0.0], [1.0, 2.0, 0.0]]

    Where the function has no value the sample is NaN, a gap in the curve:

    >>> sample_curve(lambda x: 1.0 / x, 0.0, 1.0, 2).reshape(-1, 3).tolist()
    [[0.0, nan, 0.0], [1.0, 1.0, 0.0]]
    """
    xs: np.ndarray = np.linspace(x_lo, x_hi, n_samples)
    verts: list[float] = []
    x: np.float64
    for x in xs:
        xf: float = float(x)
        verts.extend([xf, value_or_nan(fn, xf), 0.0])
    return np.array(verts, dtype=np.float32)


def build_grid(spacing: float) -> np.ndarray:
    """Grid lines at every ``spacing`` across the plot range (GL_LINES).

    At spacing 10 the grid has 11 vertical and 11 horizontal lines, 2 vertices each:

    >>> build_grid(10.0).reshape(-1, 3).shape
    (44, 3)
    """
    verts: list[float] = []
    n: int = int(PLOT_HALF_RANGE / spacing)
    i: int
    for i in range(-n, n + 1):
        c: float = i * spacing
        verts.extend([c, -PLOT_HALF_RANGE, 0.0, c, PLOT_HALF_RANGE, 0.0])
        verts.extend([-PLOT_HALF_RANGE, c, 0.0, PLOT_HALF_RANGE, c, 0.0])
    return np.array(verts, dtype=np.float32)


def build_axes_and_ticks(spacing: float) -> np.ndarray:
    """The two axes plus a tick mark at every ``spacing`` (GL_LINES).

    At spacing 10: 2 axis lines plus 10 ticks on each axis (none at the
    origin), two vertices per line:

    >>> build_axes_and_ticks(10.0).reshape(-1, 3).shape
    (44, 3)
    """
    verts: list[float] = []
    # the x axis (y = 0) then the y axis (x = 0)
    verts.extend([-PLOT_HALF_RANGE, 0.0, 0.0, PLOT_HALF_RANGE, 0.0, 0.0])
    verts.extend([0.0, -PLOT_HALF_RANGE, 0.0, 0.0, PLOT_HALF_RANGE, 0.0])
    n: int = int(PLOT_HALF_RANGE / spacing)
    i: int
    for i in range(-n, n + 1):
        if i == 0:
            continue
        c: float = i * spacing
        # tick on the x axis (a short vertical mark), and on the y axis.
        verts.extend([c, -TICK_LENGTH, 0.0, c, TICK_LENGTH, 0.0])
        verts.extend([-TICK_LENGTH, c, 0.0, TICK_LENGTH, c, 0.0])
    return np.array(verts, dtype=np.float32)


def build_basis_head(dx: float, dy: float) -> np.ndarray:
    """A filled triangular arrowhead at the tip of unit vector (dx, dy).

    The tip comes first:

    >>> build_basis_head(1.0, 0.0).reshape(-1, 3)[0].tolist()
    [1.0, 0.0, 0.0]
    """
    perp_x: float = -dy
    perp_y: float = dx
    back_x: float = dx * (1.0 - BASIS_HEAD_LEN)
    back_y: float = dy * (1.0 - BASIS_HEAD_LEN)
    tip: list[float] = [dx, dy, 0.0]
    left: list[float] = [
        back_x + BASIS_HEAD_HALF_W * perp_x,
        back_y + BASIS_HEAD_HALF_W * perp_y,
        0.0,
    ]
    right: list[float] = [
        back_x - BASIS_HEAD_HALF_W * perp_x,
        back_y - BASIS_HEAD_HALF_W * perp_y,
        0.0,
    ]
    return np.array(tip + left + right, dtype=np.float32)


def build_origin_dot() -> np.ndarray:
    """A filled circle at the origin (GL_TRIANGLE_FAN: center then rim).

    >>> build_origin_dot().reshape(-1, 3).shape  # center + 25 rim points
    (26, 3)
    """
    verts: list[float] = [0.0, 0.0, 0.0]
    segments: int = 24
    i: int
    for i in range(segments + 1):
        theta: float = 2.0 * math.pi * float(i) / float(segments)
        verts.extend(
            [
                ORIGIN_DOT_RADIUS * math.cos(theta),
                ORIGIN_DOT_RADIUS * math.sin(theta),
                0.0,
            ]
        )
    return np.array(verts, dtype=np.float32)


# ---------------------------------------------------------------------------
# The program: a window, its GL objects, the input handlers and the loop.
# ---------------------------------------------------------------------------


def open_pane(
    window: "GLFWWindow",
    imguiio: "cayley_gl.imgui.IO",
    functions: typing.Sequence[PlottedFunction],
    layers: typing.Sequence[Layer] = (),
    view_state: View2D | None = None,
    controls_menu: str = "Controls",
) -> cayley_gl.Pane:
    """The 2D grapher for ``functions``, as a pane of a window that is already
    open: everything :func:`run` shows, drawn into whatever rectangle its
    ``frame`` is given.

    Args:
        window: the GLFW window, from ``cayley_gl.setup``.
        imguiio: its ImGui IO.
        functions: what to plot.
        layers: drawn on top of the backdrop and under the curves; each may add
            ImGui windows (see :class:`Layer`).
        view_state: the pan, zoom and draw modes to use and to change; a fresh
            :class:`View2D` when omitted.
        controls_menu: the label of the pane's menu, for a window whose panes
            would otherwise have two menus of one name.

    Returns:
        cayley_gl.Pane: pass it to ``cayley_gl.run_panes``.
    """

    def build_basis_shaft(dx: float, dy: float) -> np.ndarray:
        """The shaft of the unit basis vector along (dx, dy) (GL_LINES)."""
        return np.array([0.0, 0.0, 0.0, dx, dy, 0.0], dtype=np.float32)

    view: View2D = view_state if view_state is not None else View2D()
    #: Previous cursor position while a left-drag pan is in progress (else None).
    mouse_prev: tuple[float, float] | None = None

    @contextlib.contextmanager
    def pane_gl_state() -> typing.Generator[None]:
        """The GL state this pane draws with, for the length of its frame;
        afterwards each capability is as the pane found it.

        Anti-alias the lines.  A curve is thousands of tiny GL_LINE_STRIP
        segments; where it runs near-horizontal (the sin/cos peaks and troughs)
        those sub-pixel segments drop out under GL's diamond-exit rule and the
        curve looks dashed.  Smooth-line coverage, blended in, fills those gaps
        and softens every edge."""
        with gl_state.enabled(GL.GL_DEPTH_TEST, GL.GL_LINE_SMOOTH, GL.GL_BLEND):
            GL.glHint(GL.GL_LINE_SMOOTH_HINT, GL.GL_NICEST)
            GL.glBlendFunc(GL.GL_SRC_ALPHA, GL.GL_ONE_MINUS_SRC_ALPHA)
            yield

    line_pipeline: shader_pipelines.UniformColorPipeline = (
        shader_pipelines.build_uniform_color_pipeline(SHADER_DIR)
    )
    # Runtime TeX billboard labels (no-op if texExpToPng is not on PATH).
    label_renderer: _labels.LabelRenderer = _labels.LabelRenderer(SHADER_DIR)

    def build_dynamic_lines(verts: np.ndarray) -> DynamicLines:
        contiguous: np.ndarray = np.ascontiguousarray(verts, dtype=np.float32)
        vbo: int = _p.make_vbo(contiguous, usage=GL.GL_DYNAMIC_DRAW)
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
        return DynamicLines(
            vao=vao,
            vbo=vbo,
            count=contiguous.size // _p.floats_per_vertex,
        )

    def update_dynamic_lines(lines: DynamicLines, verts: np.ndarray) -> None:
        contiguous: np.ndarray = np.ascontiguousarray(verts, dtype=np.float32)
        with gl_state.bound_buffer(GL.GL_ARRAY_BUFFER, lines.vbo):
            GL.glBufferData(
                GL.GL_ARRAY_BUFFER,
                contiguous.nbytes,
                contiguous,
                GL.GL_DYNAMIC_DRAW,
            )
        lines.count = contiguous.size // _p.floats_per_vertex

    grid_lines: DynamicLines = build_dynamic_lines(build_grid(view.tick_spacing))
    axis_lines: DynamicLines = build_dynamic_lines(
        build_axes_and_ticks(view.tick_spacing)
    )
    # Curves are resampled to the visible window each time the view moves, so
    # they start as tiny placeholder meshes and the first frame fills them.
    curve_lines: list[DynamicLines] = [
        build_dynamic_lines(sample_curve(pf.fn, -1.0, 1.0, 2)) for pf in functions
    ]
    # (x_lo, x_hi, n_samples) the curves were last sampled at (rebuild on change)
    curve_build_key: tuple[float, float, int] | None = None
    # spacing the dynamic grid/axis meshes were last built at (rebuild on change)
    built_spacing: float = view.tick_spacing

    # The basis-vector backdrop is static geometry in plot units (built once;
    # the ortho view scales it with zoom).
    e1_shaft: DynamicLines = build_dynamic_lines(build_basis_shaft(1.0, 0.0))
    e1_head: DynamicLines = build_dynamic_lines(build_basis_head(1.0, 0.0))
    e2_shaft: DynamicLines = build_dynamic_lines(build_basis_shaft(0.0, 1.0))
    e2_head: DynamicLines = build_dynamic_lines(build_basis_head(0.0, 1.0))
    origin_dot: DynamicLines = build_dynamic_lines(build_origin_dot())

    def rebuild_grid_if_needed() -> None:
        nonlocal built_spacing
        if view.tick_spacing == built_spacing:
            return
        update_dynamic_lines(grid_lines, build_grid(view.tick_spacing))
        update_dynamic_lines(axis_lines, build_axes_and_ticks(view.tick_spacing))
        built_spacing = view.tick_spacing

    def rebuild_curves_if_needed(w: int, h: int) -> None:
        """Resample every curve across the visible x window whenever the view
        pans or zooms."""
        nonlocal curve_build_key
        aspect: float = float(w) / float(h) if h else 1.0
        half_w: float = view.half_height * aspect
        x_lo: float = view.center_x - half_w
        x_hi: float = view.center_x + half_w
        n_samples: int = max(2, int(w))  # one sample per pixel column
        key: tuple[float, float, int] = (round(x_lo, 3), round(x_hi, 3), n_samples)
        if key == curve_build_key:
            return
        lines: DynamicLines
        pf: PlottedFunction
        for lines, pf in zip(curve_lines, functions, strict=True):
            update_dynamic_lines(lines, sample_curve(pf.fn, x_lo, x_hi, n_samples))
        curve_build_key = key

    def draw_lines(vao: int, count: int, color: Color, mode: int) -> None:
        with (
            gl_state.use_program(line_pipeline.program),
            gl_state.bound_vertex_array(vao),
        ):
            GL.glUniform3f(line_pipeline.u_color, *color)
            _p.set_uniforms(line_pipeline.u_m, line_pipeline.u_v, line_pipeline.u_p)
            GL.glDrawArrays(mode, 0, count)

    def draw_mesh(mesh: DynamicLines, color: Color, mode: int) -> None:
        draw_lines(mesh.vao, mesh.count, color, mode)

    def draw_mesh_translucent(mesh: DynamicLines, color: Color, alpha: float) -> None:
        """Blend the mesh over the frame by a constant factor (the line shader
        writes an opaque colour), then put back the blend the smooth lines and
        the label pass rely on."""
        GL.glBlendColor(0.0, 0.0, 0.0, alpha)
        GL.glBlendFunc(GL.GL_CONSTANT_ALPHA, GL.GL_ONE_MINUS_CONSTANT_ALPHA)
        draw_lines(mesh.vao, mesh.count, color, GL.GL_TRIANGLES)
        GL.glBlendFunc(GL.GL_SRC_ALPHA, GL.GL_ONE_MINUS_SRC_ALPHA)

    def draw_pinned_labels(lines: typing.Sequence[str], w: int, h: int) -> None:
        if not (view.show_labels and label_renderer.available) or not w or not h:
            return
        # with identity matrices a label's point is in normalized device
        # coordinates: (-1, 1) is the pane's top left corner
        identity: np.ndarray = np.identity(4, dtype=np.float32)
        label_renderer.begin(identity, identity, (w, h))
        # one scale for every line, set by the first: the glyphs of a line with
        # tall fractions are then the size of the others', and the line is taller
        scale: float | None = None
        down: float = PINNED_LABEL_TOP
        latex: str
        for latex in lines:
            size: tuple[int, int] | None = label_renderer.size(latex)
            if size is None:
                continue
            if scale is None:
                scale = PINNED_LABEL_HEIGHT / size[1]
            height_px: float = size[1] * scale
            label_renderer.draw(
                latex,
                (-1.0 + 2.0 * PINNED_LABEL_LEFT / w, 1.0 - 2.0 * down / h, 0.0),
                height_px=height_px,
                anchor=(0.0, 1.0),
            )
            down += height_px + PINNED_LABEL_GAP
        label_renderer.end()

    layer: Layer
    for layer in layers:
        layer.setup(
            LayerTools(
                functions=functions,
                view=view,
                build_mesh=build_dynamic_lines,
                update_mesh=update_dynamic_lines,
                draw_mesh=draw_mesh,
                draw_mesh_translucent=draw_mesh_translucent,
                draw_pinned_labels=draw_pinned_labels,
            ),
        )

    def apply_ortho_view(rect: cayley_gl.Rect) -> None:
        """Set the plot->NDC ortho edge from the current pan/zoom (the Cayley
        edge, realised onto the projection stack)."""
        w: int = rect[2]
        h: int = rect[3]
        GL.glViewport(*rect)
        aspect: float = float(w) / float(h) if h else 1.0
        half_w: float = view.half_height * aspect
        ms.set_to_identity_matrix(ms.MatrixStack.model)
        ms.set_to_identity_matrix(ms.MatrixStack.view)
        ms.set_to_identity_matrix(ms.MatrixStack.projection)
        ms.ortho(
            left=view.center_x - half_w,
            right=view.center_x + half_w,
            bottom=view.center_y - view.half_height,
            top=view.center_y + view.half_height,
            near=0.0,
            far=550.0,
        )
        # push the z=0 plot plane in front of the camera, inside [near, far]
        ms.translate(ms.MatrixStack.view, 0.0, 0.0, -100.0)

    def handle_pan_zoom_keys() -> None:
        """Held-key pan (arrows) and zoom (-/= or +), polled each frame."""
        pan_step: float = view.half_height * 0.04
        if glfw.get_key(window, glfw.KEY_LEFT) == glfw.PRESS:
            view.center_x -= pan_step
        if glfw.get_key(window, glfw.KEY_RIGHT) == glfw.PRESS:
            view.center_x += pan_step
        if glfw.get_key(window, glfw.KEY_DOWN) == glfw.PRESS:
            view.center_y -= pan_step
        if glfw.get_key(window, glfw.KEY_UP) == glfw.PRESS:
            view.center_y += pan_step
        if glfw.get_key(window, glfw.KEY_MINUS) == glfw.PRESS:
            view.half_height = min(PLOT_HALF_RANGE, view.half_height * 1.03)
        if glfw.get_key(window, glfw.KEY_EQUAL) == glfw.PRESS:
            view.half_height = max(0.25, view.half_height / 1.03)

    def mouse_pan(h: int) -> None:
        """Left-drag pans the view so the grabbed plot point tracks the cursor.

        The pixel delta converts to world units by ``2*half_height / height``
        (the ortho window's world-per-pixel, the same on x and y), so a drag
        moves the plot by exactly the distance dragged at any zoom.  Ignored
        while imgui owns the mouse (a menu is open under the pointer).
        """
        nonlocal mouse_prev
        pos: tuple[float, float] = glfw.get_cursor_pos(window)
        down: bool = glfw.get_mouse_button(window, glfw.MOUSE_BUTTON_LEFT) == glfw.PRESS
        if down and not imguiio.want_capture_mouse and mouse_prev is not None:
            world_per_px: float = 2.0 * view.half_height / float(h) if h else 0.0
            view.center_x -= (pos[0] - mouse_prev[0]) * world_per_px
            view.center_y += (pos[1] - mouse_prev[1]) * world_per_px
        mouse_prev = pos if down else None

    def on_scroll(y_off: float) -> None:
        """The mouse wheel scales the zoom (half_height)."""
        view.half_height = min(
            PLOT_HALF_RANGE,
            max(0.25, view.half_height * 0.9**y_off),
        )

    def reset_view() -> None:
        view.center_x = 0.0
        view.center_y = 0.0
        view.half_height = 8.0

    def set_backdrop(mode: Backdrop) -> None:
        view.backdrop = mode

    def cycle_backdrop() -> None:
        members: list[Backdrop] = list(Backdrop)
        idx: int = members.index(view.backdrop)
        view.backdrop = members[(idx + 1) % len(members)]

    def toggle_labels() -> None:
        view.show_labels = not view.show_labels

    def draw_basis_frame() -> None:
        """Draw the BASIS backdrop: the origin (a white dot) and the e1/e2
        unit-vector arrows."""
        # Dot first, so it stays on top at the origin where the shafts begin.
        draw_lines(origin_dot.vao, origin_dot.count, ORIGIN_COLOR, GL.GL_TRIANGLE_FAN)
        draw_lines(e1_shaft.vao, e1_shaft.count, E1_COLOR, GL.GL_LINES)
        draw_lines(e1_head.vao, e1_head.count, E1_COLOR, GL.GL_TRIANGLES)
        draw_lines(e2_shaft.vao, e2_shaft.count, E2_COLOR, GL.GL_LINES)
        draw_lines(e2_head.vao, e2_head.count, E2_COLOR, GL.GL_TRIANGLES)

    def menus() -> None:
        if imgui.begin_menu(controls_menu, True):
            _, view.center_x = imgui.slider_float(
                "X center",
                view.center_x,
                -PLOT_HALF_RANGE,
                PLOT_HALF_RANGE,
            )
            _, view.center_y = imgui.slider_float(
                "Y center",
                view.center_y,
                -PLOT_HALF_RANGE,
                PLOT_HALF_RANGE,
            )
            _, view.half_height = imgui.slider_float(
                "Zoom (Y half-height)",
                view.half_height,
                0.25,
                PLOT_HALF_RANGE,
            )
            _, view.tick_spacing = imgui.slider_float(
                "Tick/grid spacing",
                view.tick_spacing,
                0.25,
                10.0,
            )
            cayley_gl.menu_action(
                "Backdrop: Grid",
                "G",
                lambda: set_backdrop(Backdrop.GRID),
                selected=view.backdrop == Backdrop.GRID,
            )
            cayley_gl.menu_action(
                "Backdrop: Axes + ticks",
                "",
                lambda: set_backdrop(Backdrop.AXES),
                selected=view.backdrop == Backdrop.AXES,
            )
            cayley_gl.menu_action(
                "Backdrop: Origin + e1/e2",
                "",
                lambda: set_backdrop(Backdrop.BASIS),
                selected=view.backdrop == Backdrop.BASIS,
            )
            cayley_gl.menu_action("Reset View", "0", reset_view)
            cayley_gl.menu_action(
                "Labels",
                "L",
                toggle_labels,
                selected=view.show_labels,
            )
            imgui.end_menu()

    def on_key(key: int, action: int) -> None:
        if action != glfw.PRESS:
            return
        match key:
            case glfw.KEY_G:
                cycle_backdrop()
            case glfw.KEY_0:
                reset_view()
            case glfw.KEY_L:
                toggle_labels()
            case _:
                pass  # every other key is the window's (Esc, F11) or ignored

    def draw_labels(w: int, h: int) -> None:
        """Billboard LaTeX captions: one per curve (anchored on the curve, right
        of center) plus the x/y axis names near the visible axis ends."""
        v_m: np.ndarray = ms.get_current_matrix(ms.MatrixStack.view)
        p_m: np.ndarray = ms.get_current_matrix(ms.MatrixStack.projection)
        label_renderer.begin(v_m, p_m, (w, h))
        aspect: float = float(w) / float(h) if h else 1.0
        half_w: float = view.half_height * aspect
        x_at: float = view.center_x + 0.55 * half_w
        pf: PlottedFunction
        for pf in functions:
            y_at: float = value_or_nan(pf.fn, x_at)
            if math.isfinite(y_at):  # no caption where the curve has no point
                label_renderer.draw(pf.latex, (x_at, y_at, 0.0))
        label_renderer.draw(
            basis_label(index=1, default="x"), (view.center_x + 0.9 * half_w, 0.0, 0.0)
        )
        label_renderer.draw(
            basis_label(index=2, default="y"),
            (0.0, view.center_y + 0.9 * view.half_height, 0.0),
        )
        label_renderer.end()

    def frame(rect: cayley_gl.Rect, has_cursor: bool) -> None:
        nonlocal mouse_prev
        w: int = rect[2]
        h: int = rect[3]
        with pane_gl_state():
            if has_cursor:
                handle_pan_zoom_keys()
                mouse_pan(h)
            else:
                mouse_prev = None  # a drag that is not this pane's
            rebuild_grid_if_needed()
            rebuild_curves_if_needed(w, h)
            apply_ortho_view(rect)
            if view.backdrop == Backdrop.GRID:
                draw_lines(grid_lines.vao, grid_lines.count, GRID_COLOR, GL.GL_LINES)
            if view.backdrop in (Backdrop.GRID, Backdrop.AXES):
                draw_lines(axis_lines.vao, axis_lines.count, AXIS_COLOR, GL.GL_LINES)
            if view.backdrop == Backdrop.BASIS:
                draw_basis_frame()
            # The shared GL setup leaves depth-testing on (GL_LESS) and everything
            # here is at z=0, so a curve pixel landing on an already-drawn backdrop
            # pixel has equal depth and is rejected -- which punches holes in a
            # curve right where a sin/cos peak runs along the y=1 grid line.  Clear
            # depth after the backdrop so the plotted curves always draw over it.
            # glClear ignores the viewport: the scissor keeps it to this pane.
            with gl_state.enabled(GL.GL_SCISSOR_TEST):
                GL.glScissor(*rect)
                GL.glClear(GL.GL_DEPTH_BUFFER_BIT)
            # Layers draw with the depth test off, so their own draw order decides
            # what is on top and the depth buffer is still clear for the curves.
            layer: Layer
            with gl_state.disabled(GL.GL_DEPTH_TEST):
                for layer in layers:
                    layer.draw(w, h)
            pf: PlottedFunction
            lines: DynamicLines
            for pf, lines in zip(functions, curve_lines, strict=True):
                draw_lines(lines.vao, lines.count, pf.color, GL.GL_LINE_STRIP)
            if view.show_labels and label_renderer.available:
                draw_labels(w, h)

    def windows() -> None:
        layer: Layer
        for layer in layers:
            layer.windows()

    def invalidate() -> None:
        """Sample the curves again next frame: a plotted function's meaning
        changed, and the samples are otherwise kept until the view moves."""
        nonlocal curve_build_key
        curve_build_key = None

    return cayley_gl.Pane(
        frame=frame,
        menus=menus,
        windows=windows,
        on_key=on_key,
        on_scroll=on_scroll,
        invalidate=invalidate,
        # release the label textures while the GL context still exists
        cleanup=label_renderer.cleanup,
    )


def run(
    functions: typing.Sequence[PlottedFunction],
    title: str = "2D Graphing Calculator",
    layers: typing.Sequence[Layer] = (),
) -> None:
    """Open a window plotting ``functions`` and run until it is closed.

    Each of ``layers`` draws on top of the backdrop and under the curves, and may
    add ImGui windows (see :class:`Layer`).

    Controls: arrows pan, ``-`` / ``=`` and the mouse wheel zoom, left-drag
    pans, ``G`` cycles the backdrop (grid, axes, origin + e1/e2), ``L`` toggles
    the TeX labels, ``0`` resets the view, F11 toggles fullscreen and Esc quits.
    """
    window: "GLFWWindow"
    impl: "cayley_gl.GlfwRenderer"
    imguiio: "cayley_gl.imgui.IO"
    window, impl, imguiio = cayley_gl.setup(title)
    cayley_gl.run_panes(
        window,
        impl,
        imguiio,
        [open_pane(window, imguiio, functions, layers)],
        cayley_gl.whole_framebuffer,
    )
