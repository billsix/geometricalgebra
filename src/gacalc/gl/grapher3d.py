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

"""3D graphing calculator -- plot authored ``f(x, y)`` functions as surfaces.

:func:`run` opens a window and plots one of a list of first-class Python
surfaces -- authored in the caller's source -- as a height field over the x-z
ground plane (the function value is the up/y coordinate), shown as a wireframe
and/or a height-coloured solid mesh.  The imgui Controls menu sets the grid
sampling steps **dx** and **dy** (live rebuild) and toggles wireframe/solid;
the Surface menu picks which function; an orbit camera (left-drag / arrows /
scroll) looks around it.  The solid mesh is lit per fragment with the
Blinn-Phong half-vector model (one directional light, set from the Light menu),
or, with the lighting switched off, shaded by height alone.  The normals are
analytic: the cross product of the surface's two tangents, built from the
partial derivatives that sympy takes of ``fn`` at runtime (central differences
stand in when ``fn`` cannot be called on sympy symbols).

The window, imgui and GL context, the orbit camera, the menubar helpers and the
frame steps come from :mod:`gacalc.gl.cayley_gl`; the line and per-vertex-colour
pipelines and the VAO/VBO builders from :mod:`gacalc.gl._pipeline`; the
perspective view from :mod:`gacalc.gl.matrix_stack` (via ``setup_orbit_view``).

The geometry builders are plain numpy and need no GL context; only :func:`run`
opens a window.
"""

import contextlib
import dataclasses
import math
import types
import typing

import glfw
import numpy as np
import OpenGL.GL as GL
import sympy

import gacalc.gl.matrix_stack as ms
from gacalc import g2, g3
from gacalc.base import Real, basis_label
from gacalc.gl import SHADER_DIR, cayley_gl, gl_state, shader_pipelines
from gacalc.gl import _pipeline as _p
from gacalc.gl import labels as _labels

if typing.TYPE_CHECKING:
    from glfw import _GLFWwindowPointerT

    GLFWWindow: typing.TypeAlias = _GLFWwindowPointerT


imgui: types.ModuleType = cayley_gl.imgui

#: An RGB color in 0..1.
Color: typing.TypeAlias = tuple[float, float, float]


@dataclasses.dataclass(frozen=True)
class Surface:
    """One graphed surface: f(x, y), a label, a colour, and the LaTeX (authored
    in source) that the billboard renderer typesets as its equation caption.

    ``fn`` takes plain numbers.  If it also accepts sympy symbols (no ``float``
    casts), the lit surface's normals come from its exact derivatives."""

    fn: typing.Callable[[Real, Real], Real]
    label: str
    color: Color
    latex: str


DOMAIN_HALF: float = 6.0  # surfaces span [-6, 6] x [-6, 6]
AXIS_LENGTH: float = 7.0
TICK_LENGTH: float = 0.12
AXIS_COLOR: Color = (0.6, 0.6, 0.72)


@dataclasses.dataclass
class View3D:
    """Which surface is shown, the sampling steps, and the draw modes."""

    current: int = 0
    dx: float = 0.5
    dy: float = 0.5
    show_wireframe: bool = True
    show_solid: bool = False  # start as a bare wireframe mesh; solid is opt-in
    show_labels: bool = True
    lit: bool = True  # Blinn-Phong lighting on the solid; off = height colours
    light_azimuth: float = 45.0  # degrees around the up axis, from +z toward +x
    light_elevation: float = 45.0  # degrees above the ground plane
    shininess: float = 64.0  # the specular exponent


@dataclasses.dataclass
class SurfaceMeshes:
    """The rebuildable wireframe + solid meshes for the current surface."""

    wire_vao: int
    wire_vbo: int
    wire_count: int
    solid_vao: int
    solid_pos_vbo: int
    solid_color_vbo: int
    solid_count: int
    lit_vao: int
    solid_normal_vbo: int


@dataclasses.dataclass
class LineMesh:
    """A layer's GL_LINES mesh; ``count`` is in vertices."""

    vao: int
    vbo: int
    count: int


@dataclasses.dataclass
class ColoredMesh:
    """A layer's GL_TRIANGLES mesh with a colour per vertex; ``count`` is in
    vertices."""

    vao: int
    position_vbo: int
    color_vbo: int
    count: int


@dataclasses.dataclass(frozen=True)
class LayerTools:
    """What :func:`run` lends a :class:`Layer`: the surfaces, the view, and mesh
    helpers that draw with the grapher's own pipelines, in the grapher's world
    coordinates (:func:`world_point`: domain x -> world x, domain y -> world -z,
    height -> world y)."""

    surfaces: typing.Sequence[Surface]
    view: View3D
    #: Upload GL_LINES vertices as a new mesh.
    build_lines: typing.Callable[[np.ndarray], LineMesh]
    #: Replace a line mesh's vertices.
    update_lines: typing.Callable[[LineMesh, np.ndarray], None]
    #: Draw a line mesh in one colour.
    draw_lines: typing.Callable[[LineMesh, Color], None]
    #: Upload GL_TRIANGLES positions and their per-vertex colours as a new mesh.
    build_colored: typing.Callable[[np.ndarray, np.ndarray], ColoredMesh]
    #: Replace a coloured mesh's positions and colours.
    update_colored: typing.Callable[[ColoredMesh, np.ndarray, np.ndarray], None]
    #: Draw a coloured mesh, unlit.
    draw_colored: typing.Callable[[ColoredMesh], None]


@dataclasses.dataclass(frozen=True)
class Layer:
    """Something a caller draws in the 3D grapher's scene: three functions,
    usually closures that share the layer's state.

    ``setup`` runs once, when the window and the GL context exist.  ``draw`` runs
    each frame after the axes, the solid and the wireframe and before the labels,
    with the orbit view on the matrix stack and the depth test on; it takes the
    framebuffer's width and height.  ``windows`` runs each frame where the menu
    bar is drawn, and draws the layer's ImGui windows; it must not call GL."""

    setup: typing.Callable[[LayerTools], None]
    draw: typing.Callable[[int, int], None]
    windows: typing.Callable[[], None]


# ---------------------------------------------------------------------------
# Height-field geometry.  Domain x -> world x, domain y -> world -z (ground
# plane), height f(x, y) -> world y (up): see world_point.
# ---------------------------------------------------------------------------


def world_point(x: float, y: float, height: float) -> tuple[float, float, float]:
    """Where the plot's point ``x * e_1 + y * e_2 + height * e_3`` is in
    OpenGL's world: ``e_1`` is world x, ``e_3`` is world y (up) and ``e_2`` is
    world **minus** z.

    OpenGL's world is right-handed with y up, so the two ground directions
    that make the plot right-handed (``e_1 x e_2 = e_3``) are world x and
    world -z:

    >>> first: g3.Vector = sum_of_world(world_point(1.0, 0.0, 0.0))
    >>> second: g3.Vector = sum_of_world(world_point(0.0, 1.0, 0.0))
    >>> third: g3.Vector = sum_of_world(world_point(0.0, 0.0, 1.0))
    >>> first.cross(second) == third
    True
    >>> world_point(1.0, 2.0, 3.0)
    (1.0, 3.0, -2.0)
    """
    return (x, height, 0.0 - y)


def sum_of_world(point: tuple[float, float, float]) -> g3.Vector:
    """A world point as a vector of G3 (world x, y, z on ``e_1, e_2, e_3``)."""
    return point[0] * g3.e_1 + point[1] * g3.e_2 + point[2] * g3.e_3


def _axis_count(step: float) -> int:
    return max(1, int(round((2.0 * DOMAIN_HALF) / step)))


def _triangle_corners(i: int, j: int) -> list[tuple[int, int]]:
    """The grid indices of cell ``(i, j)``'s two triangles, three corners each
    (counter-clockwise seen from above), in the order the solid mesh emits them.

    >>> _triangle_corners(0, 0)
    [(0, 0), (1, 0), (1, 1), (0, 0), (1, 1), (0, 1)]
    """
    return [(i, j), (i + 1, j), (i + 1, j + 1), (i, j), (i + 1, j + 1), (i, j + 1)]


def build_wireframe(surface: Surface, dx: float, dy: float) -> np.ndarray:
    """Grid lines of the height field as GL_LINES (both grid directions).

    A step of 6 gives a 2 x 2 grid of cells: 3 lines of 2 segments in each
    direction, two vertices per segment:

    >>> white: Color = (1.0, 1.0, 1.0)
    >>> flat: Surface = (
    ...     Surface(fn=lambda x, y: 0.0, label="flat", color=white, latex="0")
    ... )
    >>> build_wireframe(flat, 6.0, 6.0).reshape(-1, 3).shape
    (24, 3)
    """
    nx: int = _axis_count(dx)
    ny: int = _axis_count(dy)
    verts: list[float] = []

    def height(i: int, j: int) -> tuple[float, float, float]:
        x: float = -DOMAIN_HALF + i * (2.0 * DOMAIN_HALF) / nx
        y: float = -DOMAIN_HALF + j * (2.0 * DOMAIN_HALF) / ny
        return world_point(x, y, float(surface.fn(x, y)))

    i: int
    j: int
    x0: float
    y0: float
    z0: float
    x1: float
    y1: float
    z1: float
    for j in range(ny + 1):
        for i in range(nx):
            x0, y0, z0 = height(i, j)
            x1, y1, z1 = height(i + 1, j)
            verts.extend([x0, y0, z0, x1, y1, z1])
    for i in range(nx + 1):
        for j in range(ny):
            x0, y0, z0 = height(i, j)
            x1, y1, z1 = height(i, j + 1)
            verts.extend([x0, y0, z0, x1, y1, z1])
    return np.array(verts, dtype=np.float32)


def build_solid(
    surface: Surface,
    dx: float,
    dy: float,
) -> tuple[np.ndarray, np.ndarray]:
    """Two triangles per cell (GL_TRIANGLES) plus a per-vertex colour that
    shades by height.  Returns (positions, colours).

    A step of 6 gives 4 cells, so 8 triangles of 3 vertices, each with a colour:

    >>> white: Color = (1.0, 1.0, 1.0)
    >>> tilt: Surface = Surface(fn=lambda x, y: x, label="tilt", color=white, latex="x")
    >>> positions: np.ndarray
    >>> colors: np.ndarray
    >>> positions, colors = build_solid(tilt, 6.0, 6.0)
    >>> positions.reshape(-1, 3).shape, colors.reshape(-1, 3).shape
    ((24, 3), (24, 3))
    """

    def _height_color(base: Color, t: float) -> list[float]:
        """Shade ``base`` by normalised height ``t`` in 0..1 (dark low, bright
        high) so the solid surface reads without any lighting."""
        scale: float = 0.3 + 0.7 * t
        return [base[0] * scale, base[1] * scale, base[2] * scale]

    nx: int = _axis_count(dx)
    ny: int = _axis_count(dy)
    grid: list[list[tuple[float, float, float]]] = []
    lo: float = math.inf
    hi: float = -math.inf
    i: int
    j: int
    for i in range(nx + 1):
        row: list[tuple[float, float, float]] = []
        for j in range(ny + 1):
            x: float = -DOMAIN_HALF + i * (2.0 * DOMAIN_HALF) / nx
            y: float = -DOMAIN_HALF + j * (2.0 * DOMAIN_HALF) / ny
            height: float = float(surface.fn(x, y))
            lo = min(lo, height)
            hi = max(hi, height)
            row.append(world_point(x, y, height))
        grid.append(row)
    span: float = hi - lo if hi > lo else 1.0

    positions: list[float] = []
    colors: list[float] = []

    def emit(p: tuple[float, float, float]) -> None:
        positions.extend([p[0], p[1], p[2]])
        colors.extend(_height_color(surface.color, (p[1] - lo) / span))

    for i in range(nx):
        for j in range(ny):
            corner_i: int
            corner_j: int
            for corner_i, corner_j in _triangle_corners(i, j):
                emit(grid[corner_i][corner_j])
    return (
        np.array(positions, dtype=np.float32),
        np.array(colors, dtype=np.float32),
    )


def surface_gradient(
    surface: Surface,
) -> typing.Callable[[float, float], g2.Vector]:
    """``(x, y) -> df/dx * e_1 + df/dy * e_2``, the gradient of the surface's ``fn``.

    The derivatives are exact when ``fn`` can be called on sympy symbols, which
    it can when it is built from gacalc operations (the book's graphs are):
    sympy differentiates the expression once and the result is evaluated at each
    point.  A ``fn`` that cannot be (it casts to ``float``), and a point where
    the derivative is undefined (the tip of a cone), use a central difference.

    >>> white: Color = (1.0, 1.0, 1.0)
    >>> saddle: Surface = Surface(
    ...     fn=lambda x, y: (x * x - y * y) / 8, label="s", color=white, latex="s"
    ... )
    >>> [round(float(c), 6) for c in surface_gradient(saddle)(2.0, 4.0)]
    [0.5, -1.0]
    >>> opaque: Surface = Surface(
    ...     fn=lambda x, y: float(x) * 0.5, label="o", color=white, latex="o"
    ... )
    >>> [round(c, 6) for c in surface_gradient(opaque)(1.0, 1.0)]
    [0.5, 0.0]
    """

    def central_difference(x: float, y: float) -> g2.Vector:
        step: float = 1e-4
        return (
            float(surface.fn(x + step, y) - surface.fn(x - step, y))
            / (2.0 * step)
            * g2.e_1
            + float(surface.fn(x, y + step) - surface.fn(x, y - step))
            / (2.0 * step)
            * g2.e_2
        )

    x_symbol: sympy.Symbol = sympy.Symbol("x", real=True)
    y_symbol: sympy.Symbol = sympy.Symbol("y", real=True)
    try:
        height: sympy.Expr = sympy.sympify(surface.fn(x_symbol, y_symbol))
    except TypeError, AttributeError, sympy.SympifyError:
        # the function does not accept symbols (it calls ``math.sin``, or reads
        # an attribute a number has and a symbol lacks)
        return central_difference
    partials: typing.Callable[[float, float], tuple[float, float]] = sympy.lambdify(
        (x_symbol, y_symbol),
        (sympy.diff(height, x_symbol), sympy.diff(height, y_symbol)),
        "math",
    )

    def exact(x: float, y: float) -> g2.Vector:
        try:
            df_dx: float
            df_dy: float
            df_dx, df_dy = partials(x, y)
            if math.isfinite(df_dx) and math.isfinite(df_dy):
                return float(df_dx) * g2.e_1 + float(df_dy) * g2.e_2
        except ArithmeticError, ValueError:
            pass  # undefined here: fall through to the central difference
        return central_difference(x, y)

    return exact


def surface_normal(
    gradient: typing.Callable[[float, float], g2.Vector],
    x: float,
    y: float,
) -> g3.Vector:
    """The unit normal of the height field at domain point ``(x, y)``, pointing up.

    The height field is the world point ``(x, f(x, y), -y)``
    (:func:`world_point`), so its tangents are ``(1, df/dx, 0)`` along domain
    x and ``(0, df/dy, -1)`` along domain y, and the normal is their cross
    product, ``(-df/dx, 1, df/dy)``, normalized.  The tilted plane
    ``f(x, y) = x`` leans its normal away from the rising side, and a plane that
    also rises along domain y leans it toward world +z as well:

    >>> rising: g2.Vector = 1.0 * g2.e_1 + 0.0 * g2.e_2
    >>> n: g3.Vector = surface_normal(lambda x, y: rising, 0.0, 0.0)
    >>> [round(float(c), 4) for c in n]
    [-0.7071, 0.7071, 0.0]
    >>> both: g2.Vector = 1.0 * g2.e_1 + 1.0 * g2.e_2
    >>> [round(float(c), 4) for c in surface_normal(lambda x, y: both, 0.0, 0.0)]
    [-0.5774, 0.5774, 0.5774]
    >>> level: g2.Vector = 0.0 * g2.e_1 + 0.0 * g2.e_2
    >>> up: g3.Vector = surface_normal(lambda x, y: level, 1.0, 2.0)
    >>> up == 1.0 * g3.e_2
    True
    """
    slope: g2.Vector = gradient(x, y)
    df_dx: float = float(slope.coefficient(g2.e_1))
    df_dy: float = float(slope.coefficient(g2.e_2))
    along_x: g3.Vector = 1.0 * g3.e_1 + df_dx * g3.e_2 + 0.0 * g3.e_3
    along_y: g3.Vector = 0.0 * g3.e_1 + df_dy * g3.e_2 + -1.0 * g3.e_3
    return along_x.cross(along_y).normalize()


def build_normals(surface: Surface, dx: float, dy: float) -> np.ndarray:
    """One unit normal per vertex of :func:`build_solid`, in the same order.

    A step of 6 gives 8 triangles of 3 vertices, one normal each; on a flat
    surface every normal is straight up:

    >>> white: Color = (1.0, 1.0, 1.0)
    >>> flat: Surface = Surface(fn=lambda x, y: 0.0, label="f", color=white, latex="0")
    >>> normals: np.ndarray = build_normals(flat, 6.0, 6.0).reshape(-1, 3)
    >>> normals.shape
    (24, 3)
    >>> normals[:, 1].min(), normals[:, 1].max()
    (np.float32(1.0), np.float32(1.0))
    """
    nx: int = _axis_count(dx)
    ny: int = _axis_count(dy)
    gradient: typing.Callable[[float, float], g2.Vector] = surface_gradient(surface)
    grid: list[list[g3.Vector]] = [
        [
            surface_normal(
                gradient,
                -DOMAIN_HALF + i * (2.0 * DOMAIN_HALF) / nx,
                -DOMAIN_HALF + j * (2.0 * DOMAIN_HALF) / ny,
            )
            for j in range(ny + 1)
        ]
        for i in range(nx + 1)
    ]
    normals: list[float] = []
    i: int
    j: int
    corner_i: int
    corner_j: int
    for i in range(nx):
        for j in range(ny):
            for corner_i, corner_j in _triangle_corners(i, j):
                normals.extend(float(c) for c in grid[corner_i][corner_j])
    return np.array(normals, dtype=np.float32)


def light_vector(azimuth: float, elevation: float) -> g3.Vector:
    """The unit world-space direction toward the light, from two angles in degrees.

    The angles are measured in the plot's axes (:func:`world_point`): the
    azimuth turns about the up axis ``e_3`` from the plot's ``+e_2`` toward its
    ``+e_1``; the elevation lifts the light above the ground plane:

    >>> [round(float(c), 4) + 0.0 for c in light_vector(0.0, 90.0)]
    [0.0, 1.0, 0.0]
    >>> [round(float(c), 4) + 0.0 for c in light_vector(90.0, 0.0)]
    [1.0, 0.0, 0.0]
    >>> [round(float(c), 4) + 0.0 for c in light_vector(0.0, 0.0)]   # the plot's +e_2
    [0.0, 0.0, -1.0]
    """
    a: float = math.radians(azimuth)
    e: float = math.radians(elevation)
    return sum_of_world(
        world_point(
            math.cos(e) * math.sin(a),
            math.cos(e) * math.cos(a),
            math.sin(e),
        ),
    )


def build_axes() -> np.ndarray:
    """The three axes (through the origin) plus tick marks (GL_LINES).

    3 axes plus 12 ticks on each (none at the origin), two vertices per line:

    >>> build_axes().reshape(-1, 3).shape
    (78, 3)
    """
    verts: list[float] = [
        -AXIS_LENGTH,
        0.0,
        0.0,
        AXIS_LENGTH,
        0.0,
        0.0,
        0.0,
        -AXIS_LENGTH,
        0.0,
        0.0,
        AXIS_LENGTH,
        0.0,
        0.0,
        0.0,
        -AXIS_LENGTH,
        0.0,
        0.0,
        AXIS_LENGTH,
    ]
    n: int = int(DOMAIN_HALF)
    i: int
    for i in range(-n, n + 1):
        if i == 0:
            continue
        c: float = float(i)
        # ticks along x (mark up), along z (mark up), along y (mark along x)
        verts.extend([c, -TICK_LENGTH, 0.0, c, TICK_LENGTH, 0.0])
        verts.extend([0.0, -TICK_LENGTH, c, 0.0, TICK_LENGTH, c])
        verts.extend([-TICK_LENGTH, c, 0.0, TICK_LENGTH, c, 0.0])
    return np.array(verts, dtype=np.float32)


# ---------------------------------------------------------------------------
# The program: a window, its GL objects, the input handlers and the loop.
# ---------------------------------------------------------------------------


def open_pane(
    window: "GLFWWindow",
    imguiio: "cayley_gl.imgui.IO",
    surfaces: typing.Sequence[Surface],
    layers: typing.Sequence[Layer] = (),
    view_state: View3D | None = None,
    controls_menu: str = "Controls",
) -> cayley_gl.Pane:
    """The 3D grapher for ``surfaces``, as a pane of a window that is already
    open: everything :func:`run` shows, drawn into whatever rectangle its
    ``frame`` is given.

    Args:
        window: the GLFW window, from ``cayley_gl.setup``.
        imguiio: its ImGui IO.
        surfaces: what to plot, one at a time.
        layers: drawn in the scene after the surface; each may add ImGui
            windows (see :class:`Layer`).
        view_state: which surface is shown and the draw modes, to use and to
            change; a fresh :class:`View3D` when omitted.
        controls_menu: the label of the pane's Controls menu, for a window
            whose panes would otherwise have two menus of one name.

    Returns:
        cayley_gl.Pane: pass it to ``cayley_gl.run_panes``.
    """
    view: View3D = view_state if view_state is not None else View3D()
    mouse_prev: tuple[float, float] | None = None
    # over the quadrant where e_1 and e_2 are both positive (world +x, -z):
    # e_1 runs to the lower left, e_2 to the lower right, e_3 up
    camera: _p.Camera = cayley_gl.make_camera(r=22.0, rot_y=math.radians(135.0))

    @contextlib.contextmanager
    def pane_gl_state() -> typing.Generator[None]:
        """The GL state this pane draws with, for the length of its frame:
        depth-tested, lines not smoothed.  Afterwards each capability is as
        the pane found it."""
        with (
            gl_state.enabled(GL.GL_DEPTH_TEST),
            gl_state.disabled(GL.GL_LINE_SMOOTH),
        ):
            yield

    line_pipeline: shader_pipelines.UniformColorPipeline = (
        shader_pipelines.build_uniform_color_pipeline(SHADER_DIR)
    )
    surface_pipeline: shader_pipelines.PerVertexColorPipeline = (
        shader_pipelines.build_per_vertex_color_pipeline(SHADER_DIR)
    )
    lit_pipeline: shader_pipelines.LitSurfacePipeline = (
        shader_pipelines.build_lit_surface_pipeline(SHADER_DIR)
    )
    # Runtime TeX billboard labels (no-op if texExpToPng is not on PATH).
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

    def dynamic_solid(
        positions: np.ndarray,
        colors: np.ndarray,
        normals: np.ndarray,
    ) -> tuple[int, int, int, int, int, int]:
        pos: np.ndarray = np.ascontiguousarray(positions, dtype=np.float32)
        col: np.ndarray = np.ascontiguousarray(colors, dtype=np.float32)
        nor: np.ndarray = np.ascontiguousarray(normals, dtype=np.float32)
        pos_vbo: int = _p.make_vbo(pos, usage=GL.GL_DYNAMIC_DRAW)
        color_vbo: int = _p.make_vbo(col, usage=GL.GL_DYNAMIC_DRAW)
        normal_vbo: int = _p.make_vbo(nor, usage=GL.GL_DYNAMIC_DRAW)
        vao: int = _p.make_vao(
            [
                _p.AttribSpec(
                    vbo=pos_vbo,
                    location=surface_pipeline.attr_position,
                    size=_p.floats_per_vertex,
                    layout=(0, 0),
                ),
                _p.AttribSpec(
                    vbo=color_vbo,
                    location=surface_pipeline.attr_color,
                    size=3,
                    layout=(0, 0),
                ),
            ]
        )
        lit_vao: int = _p.make_vao(
            [
                _p.AttribSpec(
                    vbo=pos_vbo,
                    location=lit_pipeline.attr_position,
                    size=_p.floats_per_vertex,
                    layout=(0, 0),
                ),
                _p.AttribSpec(
                    vbo=normal_vbo,
                    location=lit_pipeline.attr_normal,
                    size=3,
                    layout=(0, 0),
                ),
            ]
        )
        return (
            vao,
            pos_vbo,
            color_vbo,
            pos.size // _p.floats_per_vertex,
            lit_vao,
            normal_vbo,
        )

    def reupload(vbo: int, verts: np.ndarray) -> int:
        data: np.ndarray = np.ascontiguousarray(verts, dtype=np.float32)
        with gl_state.bound_buffer(GL.GL_ARRAY_BUFFER, vbo):
            GL.glBufferData(GL.GL_ARRAY_BUFFER, data.nbytes, data, GL.GL_DYNAMIC_DRAW)
        return data.size

    def build_meshes() -> SurfaceMeshes:
        surface: Surface = surfaces[view.current]
        wire: np.ndarray = build_wireframe(surface, view.dx, view.dy)
        positions: np.ndarray
        colors: np.ndarray
        wire_vao: int
        wire_vbo: int
        wire_n: int
        solid_vao: int
        pos_vbo: int
        color_vbo: int
        solid_n: int
        lit_vao: int
        normal_vbo: int
        positions, colors = build_solid(surface, view.dx, view.dy)
        wire_vao, wire_vbo, wire_n = dynamic_lines(wire)
        solid_vao, pos_vbo, color_vbo, solid_n, lit_vao, normal_vbo = dynamic_solid(
            positions,
            colors,
            build_normals(surface, view.dx, view.dy),
        )
        return SurfaceMeshes(
            wire_vao=wire_vao,
            wire_vbo=wire_vbo,
            wire_count=wire_n,
            solid_vao=solid_vao,
            solid_pos_vbo=pos_vbo,
            solid_color_vbo=color_vbo,
            solid_count=solid_n,
            lit_vao=lit_vao,
            solid_normal_vbo=normal_vbo,
        )

    meshes: SurfaceMeshes = build_meshes()
    axes_vao: int
    axes_count: int
    axes_vao, axes_count = _p.make_lines_vao(build_axes(), line_pipeline.attr_position)
    # (current, dx, dy) the meshes were last built at -- rebuild when it changes.
    built_key: tuple[int, float, float] | None = (view.current, view.dx, view.dy)

    def rebuild_meshes_if_needed() -> None:
        nonlocal built_key
        key: tuple[int, float, float] = (view.current, view.dx, view.dy)
        if key == built_key:
            return
        surface: Surface = surfaces[view.current]
        wire: np.ndarray = build_wireframe(surface, view.dx, view.dy)
        positions: np.ndarray
        colors: np.ndarray
        positions, colors = build_solid(surface, view.dx, view.dy)
        meshes.wire_count = reupload(meshes.wire_vbo, wire) // _p.floats_per_vertex
        reupload(meshes.solid_color_vbo, colors)
        reupload(meshes.solid_normal_vbo, build_normals(surface, view.dx, view.dy))
        meshes.solid_count = (
            reupload(meshes.solid_pos_vbo, positions) // _p.floats_per_vertex
        )
        built_key = key

    def draw_lines(vao: int, count: int, color: Color) -> None:
        with (
            gl_state.use_program(line_pipeline.program),
            gl_state.bound_vertex_array(vao),
        ):
            GL.glUniform3f(line_pipeline.u_color, *color)
            _p.set_uniforms(line_pipeline.u_m, line_pipeline.u_v, line_pipeline.u_p)
            GL.glDrawArrays(GL.GL_LINES, 0, count)

    def draw_lit_solid() -> None:
        with (
            gl_state.use_program(lit_pipeline.program),
            gl_state.bound_vertex_array(meshes.lit_vao),
        ):
            _p.set_uniforms(lit_pipeline.u_m, lit_pipeline.u_v, lit_pipeline.u_p)
            GL.glUniform3f(
                lit_pipeline.u_light_direction,
                *light_vector(view.light_azimuth, view.light_elevation),
            )
            GL.glUniform3f(
                lit_pipeline.u_material_color,
                *surfaces[view.current].color,
            )
            GL.glUniform1f(lit_pipeline.u_shininess, view.shininess)
            GL.glDrawArrays(GL.GL_TRIANGLES, 0, meshes.solid_count)

    def draw_solid() -> None:
        with (
            gl_state.use_program(surface_pipeline.program),
            gl_state.bound_vertex_array(meshes.solid_vao),
        ):
            _p.set_uniforms(
                surface_pipeline.u_m,
                surface_pipeline.u_v,
                surface_pipeline.u_p,
            )
            GL.glDrawArrays(GL.GL_TRIANGLES, 0, meshes.solid_count)

    def build_line_mesh(verts: np.ndarray) -> LineMesh:
        vao: int
        vbo: int
        count: int
        vao, vbo, count = dynamic_lines(verts)
        return LineMesh(vao=vao, vbo=vbo, count=count)

    def update_line_mesh(mesh: LineMesh, verts: np.ndarray) -> None:
        mesh.count = reupload(mesh.vbo, verts) // _p.floats_per_vertex

    def draw_line_mesh(mesh: LineMesh, color: Color) -> None:
        if mesh.count:
            draw_lines(mesh.vao, mesh.count, color)

    def build_colored_mesh(positions: np.ndarray, colors: np.ndarray) -> ColoredMesh:
        pos: np.ndarray = np.ascontiguousarray(positions, dtype=np.float32)
        position_vbo: int = _p.make_vbo(pos, usage=GL.GL_DYNAMIC_DRAW)
        color_vbo: int = _p.make_vbo(
            np.ascontiguousarray(colors, dtype=np.float32),
            usage=GL.GL_DYNAMIC_DRAW,
        )
        vao: int = _p.make_vao(
            [
                _p.AttribSpec(
                    vbo=position_vbo,
                    location=surface_pipeline.attr_position,
                    size=_p.floats_per_vertex,
                    layout=(0, 0),
                ),
                _p.AttribSpec(
                    vbo=color_vbo,
                    location=surface_pipeline.attr_color,
                    size=3,
                    layout=(0, 0),
                ),
            ],
        )
        return ColoredMesh(
            vao=vao,
            position_vbo=position_vbo,
            color_vbo=color_vbo,
            count=pos.size // _p.floats_per_vertex,
        )

    def update_colored_mesh(
        mesh: ColoredMesh,
        positions: np.ndarray,
        colors: np.ndarray,
    ) -> None:
        reupload(mesh.color_vbo, colors)
        mesh.count = reupload(mesh.position_vbo, positions) // _p.floats_per_vertex

    def draw_colored_mesh(mesh: ColoredMesh) -> None:
        if not mesh.count:
            return
        with (
            gl_state.use_program(surface_pipeline.program),
            gl_state.bound_vertex_array(mesh.vao),
        ):
            _p.set_uniforms(
                surface_pipeline.u_m,
                surface_pipeline.u_v,
                surface_pipeline.u_p,
            )
            GL.glDrawArrays(GL.GL_TRIANGLES, 0, mesh.count)

    layer: Layer
    for layer in layers:
        layer.setup(
            LayerTools(
                surfaces=surfaces,
                view=view,
                build_lines=build_line_mesh,
                update_lines=update_line_mesh,
                draw_lines=draw_line_mesh,
                build_colored=build_colored_mesh,
                update_colored=update_colored_mesh,
                draw_colored=draw_colored_mesh,
            ),
        )

    def select(index: int) -> None:
        view.current = index

    def toggle_wire() -> None:
        view.show_wireframe = not view.show_wireframe

    def toggle_solid() -> None:
        view.show_solid = not view.show_solid

    def toggle_lit() -> None:
        view.lit = not view.lit

    def toggle_labels() -> None:
        view.show_labels = not view.show_labels

    def menus() -> None:
        if imgui.begin_menu("Surface", True):
            idx: int
            surface: Surface
            for idx, surface in enumerate(surfaces):
                # the caller chooses the labels, and two may be equal: the
                # surface's place in the list keeps the items' IDs apart
                imgui.push_id(idx)
                cayley_gl.menu_action(
                    surface.label,
                    "",
                    lambda i=idx: select(i),
                    selected=(idx == view.current),
                )
                imgui.pop_id()
            imgui.end_menu()
        if imgui.begin_menu(controls_menu, True):
            _, view.dx = imgui.slider_float("Grid step dx", view.dx, 0.2, 2.0)
            _, view.dy = imgui.slider_float("Grid step dy", view.dy, 0.2, 2.0)
            cayley_gl.menu_action(
                "Wireframe",
                "W",
                toggle_wire,
                selected=view.show_wireframe,
            )
            cayley_gl.menu_action(
                "Solid surface",
                "S",
                toggle_solid,
                selected=view.show_solid,
            )
            cayley_gl.menu_action("Lighting", "T", toggle_lit, selected=view.lit)
            cayley_gl.menu_action(
                "Labels",
                "L",
                toggle_labels,
                selected=view.show_labels,
            )
            imgui.end_menu()
        if imgui.begin_menu("Light", True):
            _, view.light_azimuth = imgui.slider_float(
                "Azimuth (deg)",
                view.light_azimuth,
                -180.0,
                180.0,
            )
            _, view.light_elevation = imgui.slider_float(
                "Elevation (deg)",
                view.light_elevation,
                0.0,
                90.0,
            )
            _, view.shininess = imgui.slider_float(
                "Shininess",
                view.shininess,
                1.0,
                256.0,
            )
            imgui.end_menu()

    def on_key(key: int, action: int) -> None:
        if action != glfw.PRESS:
            return
        match key:
            case glfw.KEY_W:
                toggle_wire()
            case glfw.KEY_S:
                toggle_solid()
            case glfw.KEY_T:
                toggle_lit()
            case glfw.KEY_L:
                toggle_labels()
            case _:
                pass  # every other key is the window's (Esc, F11) or ignored

    def draw_labels(w: int, h: int) -> None:
        """Billboard LaTeX labels: the x/y/z axis tips (domain x -> world x,
        domain y -> world -z, height -> world y) and the current surface's
        equation above the plot."""
        v_m: np.ndarray = ms.get_current_matrix(ms.MatrixStack.view)
        p_m: np.ndarray = ms.get_current_matrix(ms.MatrixStack.projection)
        label_renderer.begin(v_m, p_m, (w, h))
        label_renderer.draw(
            basis_label(index=1, default="x"), (AXIS_LENGTH + 0.4, 0.0, 0.0)
        )
        label_renderer.draw(
            basis_label(index=2, default="y"), (0.0, 0.0, -(AXIS_LENGTH + 0.4))
        )
        label_renderer.draw(
            basis_label(index=3, default="z"), (0.0, AXIS_LENGTH + 0.4, 0.0)
        )
        label_renderer.draw(surfaces[view.current].latex, (0.0, AXIS_LENGTH + 1.6, 0.0))
        label_renderer.end()

    def frame(rect: cayley_gl.Rect, has_cursor: bool) -> None:
        nonlocal mouse_prev
        w: int = rect[2]
        h: int = rect[3]
        with pane_gl_state():
            rebuild_meshes_if_needed()
            # the arrow keys and a drag orbit only the pane that has the cursor
            mouse_prev = (
                cayley_gl.orbit_input(window, imguiio, camera, mouse_prev)
                if has_cursor
                else None
            )
            cayley_gl.setup_orbit_view(camera, w, h)
            draw_lines(axes_vao, axes_count, AXIS_COLOR)
            if view.show_solid:
                if view.lit:
                    draw_lit_solid()
                else:
                    draw_solid()
            if view.show_wireframe:
                draw_lines(
                    meshes.wire_vao, meshes.wire_count, surfaces[view.current].color
                )
            layer: Layer
            for layer in layers:
                layer.draw(w, h)
            if view.show_labels and label_renderer.available:
                draw_labels(w, h)

    def on_scroll(y_off: float) -> None:
        """The mouse wheel moves the camera in and out."""
        camera.r = max(3.0, camera.r - y_off * math.log(camera.r))

    def windows() -> None:
        layer: Layer
        for layer in layers:
            layer.windows()

    def invalidate() -> None:
        """Build the surface's meshes again next frame."""
        nonlocal built_key
        built_key = None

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
    surfaces: typing.Sequence[Surface],
    title: str = "3D Graphing Calculator",
    layers: typing.Sequence[Layer] = (),
) -> None:
    """Open a window plotting ``surfaces``, one at a time, and run until the
    window is closed.

    Each of ``layers`` draws in the scene after the surface and may add ImGui
    windows (see :class:`Layer`).

    Controls: left-drag / arrows orbit, the mouse wheel zooms, the Surface
    menu picks the function, ``W`` / ``S`` toggle the wireframe and the solid
    mesh, ``T`` toggles the lighting, the Light menu sets the light's
    direction and the highlight's sharpness, ``L`` toggles the TeX labels, F11
    toggles fullscreen and Esc quits.
    """
    window: "GLFWWindow"
    impl: "cayley_gl.GlfwRenderer"
    imguiio: "cayley_gl.imgui.IO"
    window, impl, imguiio = cayley_gl.setup(title)
    cayley_gl.run_panes(
        window,
        impl,
        imguiio,
        [open_pane(window, imguiio, surfaces, layers)],
        cayley_gl.whole_framebuffer,
    )
