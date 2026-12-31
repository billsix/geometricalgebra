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

"""Generic GL toolkit for the Cayley-graph visualizations.

This module is **mechanism only** -- the reusable pieces a Cayley demo needs:
standard pipelines + geometry (a :class:`StandardObjects`), ``draw_*``
helpers that read the current model matrix, imgui *widgets* (``render_tree`` /
``gui_button``), the orbit camera + input, and the per-frame steps.  Demos drive
the matrix stack with ``matrix_stack`` directly; this module does not wrap it.

It owns NO policy: not the per-frame draw choreography, not the reveal/graying
decisions, not which imgui panels exist.  Those differ per demo and live in each
demo file (which composes these helpers).

Nor does it own the event loop.  Each demo writes its own, calling the frame
steps in this order::

    window, impl, imguiio = cayley_gl.setup("Title")
    ...
    glfw.set_key_callback(window, on_key)  # after setup: replaces imgui's
    t_prev: float = glfw.get_time()
    while not glfw.window_should_close(window):
        t_prev = cayley_gl.begin_frame(impl, t_prev)
        imgui_menubar()  # after begin_frame, before the clear
        w, h = cayley_gl.clear_viewport(window)
        frame(w, h)
        cayley_gl.end_frame(window, impl)
    cayley_gl.shutdown()
"""

from __future__ import annotations

import dataclasses
import math
import typing

# IMPORT ORDER MATTERS: glfw + OpenGL.GL MUST import before imgui_bundle (its
# own GL loader must come second, or PyOpenGL's context tracking fails at window
# setup).  Demos must get imgui via `cayley_gl.imgui`, never by importing
# imgui_bundle first.
import glfw
import numpy as np
import OpenGL.GL as GL
from imgui_bundle import imgui, imgui_ctx  # noqa: F401  (re-exported for demos)

import gacalc.gl.matrix_stack as ms
from gacalc.cayley import cayleyscene
from gacalc.gl import _pipeline as _p
from gacalc.gl import gl_state

if typing.TYPE_CHECKING:
    # glfw's stubs type every window parameter as `_GLFWwindowPointerT`.  The
    # leading underscore marks it private and it does not exist at runtime, so
    # alias it once, under TYPE_CHECKING, instead of repeating a private import.
    # _GLFWmonitor is likewise a stub-only glfw C-binding type (the fullscreen
    # monitor query); _Pointer is ctypes'.  (glfw's GLFWvidmode return type is
    # not importable/nameable, so `mode` below is annotated Any.)
    from ctypes import _Pointer

    from glfw import _GLFWmonitor, _GLFWwindowPointerT
    from imgui_bundle.python_backends.glfw_backend import GlfwRenderer

    GLFWWindow: typing.TypeAlias = _GLFWwindowPointerT

# The field of view and aspect ratio sent to the squash shaders of a scene that
# has no perspective frustum, and so none of its own.
PIPELINE_FOV: float = 45.0
PIPELINE_ASPECT: float = 1.0


@dataclasses.dataclass
class Frustum:
    """A PERSPECTIVE view volume -- a truncated pyramid whose near/far cross
    sections scale with -z by tan(fov/2).  See :func:`frustum_lines`."""

    field_of_view: float = 45.0
    aspect_ratio: float = 16.0 / 9.0
    near_z: float = -2.0
    far_z: float = -50.0


@dataclasses.dataclass
class RectangularPrism:
    """An ORTHOGRAPHIC view volume -- a box (front == back == ±half_size).  Not a
    frustum: ortho has no perspective foreshortening, so the cross section is
    constant.  See :func:`rectangular_prism_lines`."""

    half_size: float = 5.0
    near_z: float = -0.5
    far_z: float = -15.5


# ---------------------------------------------------------------------------
# Window + camera.
# ---------------------------------------------------------------------------


def setup(title: str) -> tuple["GLFWWindow", "GlfwRenderer", imgui.IO]:
    """Open a window + ImGui; returns ``(window, impl, imguiio)``."""
    window: "GLFWWindow"
    impl: "GlfwRenderer"
    imguiio: imgui.IO
    window, impl, imguiio = _p.setup_window(title)
    _p.install_esc_close(window)
    return window, impl, imguiio


_DEFAULT_ROT_Y: float = math.radians(45.0)
_DEFAULT_ROT_X: float = math.radians(35.264)


def make_camera(
    r: float = 25.0,
    rot_y: float = _DEFAULT_ROT_Y,
    rot_x: float = _DEFAULT_ROT_X,
) -> _p.Camera:
    return _p.Camera(r=r, rot_y=rot_y, rot_x=rot_x)


def install_scroll(window: "GLFWWindow", imguiio: imgui.IO, camera: _p.Camera) -> None:
    _p.install_camera_scroll(window, imguiio, camera)


def orbit_input(
    window: "GLFWWindow",
    imguiio: imgui.IO,
    camera: _p.Camera,
    prev_mouse: tuple[float, float] | None,
) -> tuple[float, float] | None:
    """Arrow keys + left-drag orbit the camera.  Returns the new mouse pos (or
    None when the button is up).  Pure input mechanism."""
    if glfw.get_key(window, glfw.KEY_RIGHT) == glfw.PRESS:
        camera.rot_y -= math.radians(1.0)
    if glfw.get_key(window, glfw.KEY_LEFT) == glfw.PRESS:
        camera.rot_y += math.radians(1.0)
    if glfw.get_key(window, glfw.KEY_UP) == glfw.PRESS:
        camera.rot_x -= math.radians(1.0)
    if glfw.get_key(window, glfw.KEY_DOWN) == glfw.PRESS:
        camera.rot_x += math.radians(1.0)
    new: tuple[float, float] | None = glfw.get_cursor_pos(window)
    if glfw.PRESS == glfw.get_mouse_button(window, glfw.MOUSE_BUTTON_LEFT):
        if not imguiio.want_capture_mouse and prev_mouse:
            camera.rot_y -= 0.2 * math.radians(new[0] - prev_mouse[0])
            camera.rot_x += 0.2 * math.radians(new[1] - prev_mouse[1])
    else:
        new = None
    camera.rot_x = max(-math.pi / 2.0, min(math.pi / 2.0, camera.rot_x))
    return new


def setup_orbit_view(camera: _p.Camera, w: int, h: int) -> None:
    """Reset the matrices and set a perspective projection + 3rd-person orbit
    view.  The demo may add a centering translate afterwards if it wants."""
    ms.set_to_identity_matrix(ms.MatrixStack.model)
    ms.set_to_identity_matrix(ms.MatrixStack.view)
    ms.set_to_identity_matrix(ms.MatrixStack.projection)
    ms.perspective(
        field_of_view=45.0,
        # a minimized window reports a zero height
        aspect_ratio=float(w) / float(h) if h else 1.0,
        near_z=0.1,
        far_z=10000.0,
    )
    ms.translate(ms.MatrixStack.view, 0.0, 0.0, -camera.r)
    ms.rotate_x(ms.MatrixStack.view, camera.rot_x)
    ms.rotate_y(ms.MatrixStack.view, -camera.rot_y)


def setup_ortho_2d_view(
    w: int,
    h: int,
    half_extent: float,
    depth: float = 100.0,
) -> None:
    """Flat 2D ORTHOGRAPHIC view, square-letterboxed -- NO orbit/rotation (the
    scene is 2D, viewed head-on down -z; modelview2d).  ``half_extent`` is the
    ortho half-width (e.g. 15 for the whole scene, 1 to zoom to NDC).  ``depth``
    is a fixed view z-push so the z~=0 scene sits inside [near, far].  The
    viewport is letterboxed to a centered square so that the scene is never
    stretched out of shape."""
    m: int = min(w, h)
    GL.glViewport(int((w - m) / 2.0), int((h - m) / 2.0), m, m)
    ms.set_to_identity_matrix(ms.MatrixStack.model)
    ms.set_to_identity_matrix(ms.MatrixStack.view)
    ms.set_to_identity_matrix(ms.MatrixStack.projection)
    ms.ortho(
        left=-half_extent,
        right=half_extent,
        bottom=-half_extent,
        top=half_extent,
        near=0.0,
        far=550.0,
    )
    ms.translate(ms.MatrixStack.view, 0.0, 0.0, -depth)


# ---------------------------------------------------------------------------
# Standard geometry + pipelines, and the draw helpers that use them.
# ---------------------------------------------------------------------------


#: A GL object name -- a VAO, VBO, texture, or program.  OpenGL hands these back
#: as plain ints; the alias records *which kind* of int a field holds, which the
#: bare `int` did not.
GLHandle: typing.TypeAlias = int
#: How many vertices to draw for a mesh (the count passed to glDrawArrays).
VertexCount: typing.TypeAlias = int
#: A drawable mesh: the VAO to bind and how many vertices to draw.  Was written
#: out as `typing.Tuple[int, int]` at every use.
Mesh: typing.TypeAlias = tuple[GLHandle, VertexCount]
#: A mesh whose vertex data is re-uploaded at runtime, so its VBO is kept too.
#: Was `typing.Optional[typing.Tuple[int, int, int]]` with a `# vao,n,vbo`
#: comment doing the work this name now does.
MutableMesh: typing.TypeAlias = tuple[GLHandle, VertexCount, GLHandle]
#: A 3D point as a plain float triple (edge endpoints in the volume builders).
Point3: typing.TypeAlias = tuple[float, float, float]


@dataclasses.dataclass
class StandardObjects:
    """The standard pipelines + meshes for a Cayley demo, plus draw helpers.
    Each ``draw_*`` reads the current model matrix (set by the caller via
    ``ms.set_current_matrix(ms.MatrixStack.model, ...)``)."""

    triangle_pipeline: _p.Pipeline
    ground_pipeline: _p.Pipeline
    axis_pipeline: _p.Pipeline
    cube_pipeline: _p.Pipeline
    meshes: dict[str, Mesh]
    ground: Mesh
    axis: Mesh
    sphere: Mesh
    cube: Mesh
    #: at most one view volume per demo: a perspective frustum OR an ortho
    #: prism.
    frustum: typing.Optional[Frustum] = None
    rect_prism: typing.Optional[RectangularPrism] = None
    volume_pipeline: _p.Pipeline | None = None
    volume_geo: MutableMesh | None = None

    def _anim(self, p: _p.Pipeline, time: float | None = None) -> None:
        if p.u_fov != -1:  # perspective squash reads fov/aspect/near/far
            GL.glUniform1f(
                p.u_fov,
                PIPELINE_FOV if self.frustum is None else self.frustum.field_of_view,
            )
            GL.glUniform1f(
                p.u_aspect,
                PIPELINE_ASPECT if self.frustum is None else self.frustum.aspect_ratio,
            )
            volume: Frustum | RectangularPrism | None = (
                self.frustum if self.frustum is not None else self.rect_prism
            )
            if volume is not None:
                GL.glUniform1f(p.u_near, volume.near_z)
                GL.glUniform1f(p.u_far, volume.far_z)
        # u_time is INDEPENDENT of u_fov: the ortho / modelview2d squash shaders
        # use only `time` (their fov/near/far are optimized out, so u_fov ==
        # -1), so gating time on u_fov would silently disable those squashes.
        # Axes pass time=None so they hold at 0 and never squash.
        if time is not None and p.u_time != -1:
            GL.glUniform1f(p.u_time, time)

    def draw_mesh(self, name: str, time: float = 0.0) -> None:
        vao: GLHandle
        n: VertexCount
        vao, n = self.meshes[name]
        with (
            gl_state.use_program(self.triangle_pipeline.program),
            gl_state.bound_vertex_array(vao),
        ):
            _p.set_uniforms(
                self.triangle_pipeline.u_m,
                self.triangle_pipeline.u_v,
                self.triangle_pipeline.u_p,
            )
            self._anim(self.triangle_pipeline, time)
            GL.glDrawArrays(GL.GL_TRIANGLES, 0, n)

    def draw_ground(self) -> None:
        vao: GLHandle
        n: VertexCount
        vao, n = self.ground
        with (
            gl_state.use_program(self.ground_pipeline.program),
            gl_state.bound_vertex_array(vao),
        ):
            GL.glUniform3f(self.ground_pipeline.u_color, 0.1, 0.1, 0.1)
            _p.set_uniforms(
                self.ground_pipeline.u_m,
                self.ground_pipeline.u_v,
                self.ground_pipeline.u_p,
            )
            GL.glDrawArrays(GL.GL_TRIANGLES, 0, n)

    def _emit_axis(self, r: float, g: float, b: float, grayed: bool) -> None:
        GL.glUniform3f(
            self.axis_pipeline.u_color,
            *((0.5, 0.5, 0.5) if grayed else (r, g, b)),
        )
        _p.set_uniforms(
            self.axis_pipeline.u_m,
            self.axis_pipeline.u_v,
            self.axis_pipeline.u_p,
        )
        self._anim(self.axis_pipeline)  # no time -> axes never squash
        GL.glDrawArrays(GL.GL_TRIANGLES, 0, self.axis[1])

    def draw_axis(self, grayed: bool = False) -> None:
        with (
            gl_state.use_program(self.axis_pipeline.program),
            ms.push_matrix(ms.MatrixStack.model),
        ):
            with gl_state.bound_vertex_array(self.axis[0]):
                with ms.push_matrix(ms.MatrixStack.model):
                    ms.rotate_z(ms.MatrixStack.model, math.radians(-90.0))
                    self._emit_axis(1.0, 0.0, 0.0, grayed)
                with ms.push_matrix(ms.MatrixStack.model):
                    ms.rotate_y(ms.MatrixStack.model, math.radians(90.0))
                    ms.rotate_z(ms.MatrixStack.model, math.radians(90.0))
                    self._emit_axis(0.0, 0.0, 1.0, grayed)
                self._emit_axis(0.0, 1.0, 0.0, grayed)
            with gl_state.bound_vertex_array(self.sphere[0]):
                GL.glUniform3f(
                    self.axis_pipeline.u_color,
                    *((0.5, 0.5, 0.5) if grayed else (1.0, 1.0, 1.0)),
                )
                _p.set_uniforms(
                    self.axis_pipeline.u_m,
                    self.axis_pipeline.u_v,
                    self.axis_pipeline.u_p,
                )
                self._anim(self.axis_pipeline)
                GL.glDrawArrays(GL.GL_TRIANGLES, 0, self.sphere[1])

    def draw_cube(self) -> None:
        vao: GLHandle
        n: VertexCount
        vao, n = self.cube
        with (
            gl_state.use_program(self.cube_pipeline.program),
            gl_state.bound_vertex_array(vao),
        ):
            GL.glUniform3f(self.cube_pipeline.u_color, 1.0, 1.0, 1.0)
            _p.set_uniforms(
                self.cube_pipeline.u_m,
                self.cube_pipeline.u_v,
                self.cube_pipeline.u_p,
            )
            GL.glDrawArrays(GL.GL_TRIANGLES, 0, n)

    def _draw_volume(
        self,
        p: _p.Pipeline,
        time: float,
        thickness: float,
        w: int,
        h: int,
    ) -> None:
        assert self.volume_geo is not None
        vao: GLHandle
        n: VertexCount
        vao, n, _vbo = self.volume_geo
        # the caller made p.program current: blocks of one kind do not nest
        with gl_state.bound_vertex_array(vao):
            GL.glUniform3f(p.u_color, 1.0, 1.0, 1.0)
            _p.set_uniforms(p.u_m, p.u_v, p.u_p)
            GL.glUniform1f(p.u_time, time)
            GL.glUniform1f(p.u_thickness, thickness)
            GL.glUniform2f(p.u_viewport, w, h)
            GL.glDrawArrays(GL.GL_LINES, 0, n)

    def draw_frustum(self, time: float, thickness: float, w: int, h: int) -> None:
        """Draw the PERSPECTIVE frustum outline, using its fov, aspect, near
        and far."""
        assert self.volume_pipeline is not None
        assert self.frustum is not None
        p: _p.Pipeline = self.volume_pipeline
        with gl_state.use_program(p.program):
            GL.glUniform1f(p.u_fov, self.frustum.field_of_view)
            GL.glUniform1f(p.u_aspect, self.frustum.aspect_ratio)
            GL.glUniform1f(p.u_near, self.frustum.near_z)
            GL.glUniform1f(p.u_far, self.frustum.far_z)
            self._draw_volume(p, time, thickness, w, h)

    def draw_rect_prism(self, time: float, thickness: float, w: int, h: int) -> None:
        """Draw the ORTHOGRAPHIC box outline.  The ortho squash shaders ignore
        fov/aspect, so only near/far/time matter.  fov/aspect are set to the
        pipeline defaults anyway, which keeps the geometry shader's screenspace
        math well defined."""
        assert self.volume_pipeline is not None
        assert self.rect_prism is not None
        p: _p.Pipeline = self.volume_pipeline
        with gl_state.use_program(p.program):
            GL.glUniform1f(p.u_fov, PIPELINE_FOV)
            GL.glUniform1f(p.u_aspect, PIPELINE_ASPECT)
            GL.glUniform1f(p.u_near, self.rect_prism.near_z)
            GL.glUniform1f(p.u_far, self.rect_prism.far_z)
            self._draw_volume(p, time, thickness, w, h)

    def rebuild_frustum(self) -> None:
        """Re-upload the perspective frustum edges after its FOV/aspect/near/far
        changed.  The ortho prism has no sliders, so it is never rebuilt."""
        assert self.frustum is not None
        assert self.volume_geo is not None
        verts: np.ndarray = frustum_lines(self.frustum)
        vbo: GLHandle
        _vao, _n, vbo = self.volume_geo
        with gl_state.bound_buffer(GL.GL_ARRAY_BUFFER, vbo):
            GL.glBufferData(
                GL.GL_ARRAY_BUFFER,
                _p.glfloat_size * verts.size,
                verts,
                GL.GL_STATIC_DRAW,
            )


def build_standard(
    shader_dir: str,
    animated: bool = False,
    project: str = "project_identity.glsl",
    frustum: Frustum | None = None,
    rect_prism: RectangularPrism | None = None,
) -> StandardObjects:
    """Build the standard pipelines + meshes, plus an optional view volume --
    either a perspective ``frustum`` or an orthographic ``rect_prism`` (a demo
    has at most one).  ``shader_dir`` is the calling demo's own directory
    (``os.path.dirname(os.path.abspath(__file__))``), so the shaders load
    relative to the demo.  ``animated`` + ``project`` select the squash shader
    for the triangle/axis pipelines."""

    def rectangular_prism_lines(b: RectangularPrism) -> np.ndarray:
        """The orthographic box outline: front == back == ±half_size (no taper)."""
        h: float = b.half_size
        return _volume_edges(b.near_z, b.far_z, -h, h, h, -h, -h, h, h, -h)

    proj: str = project if animated else "project_identity.glsl"
    triangle: _p.Pipeline = _p.build_pipeline(
        "per_vertex_color.vert",
        "passthrough.frag",
        shader_dir=shader_dir,
        per_vertex_color=True,
        anim=animated,
        project=proj,
    )
    ground_p: _p.Pipeline = _p.build_pipeline(
        "uniform_color.vert",
        "passthrough.frag",
        shader_dir=shader_dir,
        color=True,
    )
    axis_p: _p.Pipeline = _p.build_pipeline(
        "uniform_color.vert",
        "passthrough.frag",
        shader_dir=shader_dir,
        color=True,
        anim=animated,
        project=proj,
    )
    cube_p: _p.Pipeline = _p.build_pipeline(
        "uniform_color.vert",
        "passthrough.frag",
        shader_dir=shader_dir,
        color=True,
    )
    meshes: dict[str, Mesh] = {
        "paddle1": _p.make_triangle_vao(
            _p.paddle_vertices,
            r=0.578123,
            g=0.0,
            b=1.0,
            attr_position=triangle.attr_position,
            attr_color=triangle.attr_color,
        ),
        "paddle2": _p.make_triangle_vao(
            _p.paddle_vertices,
            r=1.0,
            g=1.0,
            b=0.0,
            attr_position=triangle.attr_position,
            attr_color=triangle.attr_color,
        ),
        "square": _p.make_triangle_vao(
            _p.square_vertices,
            r=0.0,
            g=0.0,
            b=1.0,
            attr_position=triangle.attr_position,
            attr_color=triangle.attr_color,
        ),
    }
    standard_objects: StandardObjects = StandardObjects(
        triangle_pipeline=triangle,
        ground_pipeline=ground_p,
        axis_pipeline=axis_p,
        cube_pipeline=cube_p,
        meshes=meshes,
        ground=_p.make_lines_vao(_p.build_ground_cylinders(), ground_p.attr_position),
        axis=_p.make_lines_vao(_p.build_axis_arrow_solid(), axis_p.attr_position),
        sphere=_p.make_lines_vao(_p.build_origin_sphere_solid(), axis_p.attr_position),
        cube=_p.make_lines_vao(_p.build_ndc_cube_cylinders(), cube_p.attr_position),
        frustum=frustum,
        rect_prism=rect_prism,
    )
    volume: Frustum | RectangularPrism | None = (
        frustum if frustum is not None else rect_prism
    )
    if volume is not None:
        vp: _p.Pipeline = _p.build_pipeline(
            "uniform_color.vert",
            "passthrough_geom.frag",
            shader_dir=shader_dir,
            geom="thick_lines.geom",
            color=True,
            anim=True,
            screenspace=True,
            project=project,
        )
        if frustum is not None:
            verts: np.ndarray = frustum_lines(frustum)
        else:
            assert rect_prism is not None
            verts = rectangular_prism_lines(rect_prism)
        vbo: int = _p.make_vbo(verts, usage=GL.GL_DYNAMIC_DRAW)
        vao: int = _p.make_vao(
            [
                _p.AttribSpec(
                    vbo=vbo,
                    location=vp.attr_position,
                    size=_p.floats_per_vertex,
                    layout=(0, 0),
                )
            ]
        )
        standard_objects.volume_pipeline = vp
        standard_objects.volume_geo = (
            vao,
            verts.size // _p.floats_per_vertex,
            vbo,
        )
    return standard_objects


# ---------------------------------------------------------------------------
# imgui widgets (mechanism) -- the PANEL composition stays in the demo.
# ---------------------------------------------------------------------------


def render_tree(
    group: cayleyscene.GuiGroup,
    on_jump: typing.Callable[[float], None],
) -> None:
    """Render a :class:`cayleyscene.GuiGroup` as a nested tree of jump-buttons,
    with `` o `` (the compose operator) between successive buttons so the row
    reads as function composition, e.g. ``[T] o [R_z]``.
    ``on_jump(start_time)``
    is called when a button is clicked.

    Titles come from the caller's scene, so two sibling groups may have the
    same one.  Each child group is drawn under an ID made from its place among
    its siblings, which keeps their tree nodes apart.  A caller that draws
    several groups side by side does the same around each call:
    ``imgui.push_id(index)`` before, ``imgui.pop_id()`` after."""

    def gui_button(
        button: cayleyscene.GuiButton,
        on_jump: typing.Callable[[float], None],
    ) -> None:
        """A highlighted (when active) jump-button for a timeline substep."""
        if button.active:
            imgui.push_style_color(imgui.Col_.button.value, (0.6, 0.2, 0.2, 1.0))
        imgui.push_id(f"{button.label}@{button.start}")
        clicked: bool = imgui.button(button.label)
        imgui.pop_id()
        if button.active:
            imgui.pop_style_color(1)
        if clicked:
            on_jump(button.start)

    imgui.set_next_item_open(True, imgui.Cond_.once)
    if imgui.tree_node(group.title):
        idx: int
        b: cayleyscene.GuiButton
        child: cayleyscene.GuiGroup
        for idx, b in enumerate(group.buttons):
            if idx > 0:  # show composition between successive substeps
                imgui.same_line()
                imgui.text(" o ")
                imgui.same_line()
            gui_button(b, on_jump)
        # no new_line(): the last button isn't followed by same_line(), so the
        # next widget already falls to a new row -- an explicit new_line() here
        # would add a blank gap after each composed row.
        for idx, child in enumerate(group.children):
            imgui.push_id(idx)
            render_tree(child, on_jump)
            imgui.pop_id()
        imgui.tree_pop()


# ---------------------------------------------------------------------------
# Menubar + window state (controls live in the menubar, SuperBible-ports style).
# ---------------------------------------------------------------------------


@dataclasses.dataclass
class WindowState:
    """Window-level UI state.  ``fullscreen`` + ``saved_*`` back the F11/View
    fullscreen toggle (saving the windowed rect to restore to); ``show_graph``
    is the visibility of the floating function-composition tree panel (G / View
    -> Show Graph).  Demos without trees just ignore ``show_graph``."""

    fullscreen: bool = False
    show_graph: bool = True
    saved_x: int = 0
    saved_y: int = 0
    saved_w: int = 0
    saved_h: int = 0


def menu_action(
    label: str,
    key: str,
    action: typing.Callable[[], None],
    *,
    selected: bool = False,
    enabled: bool = True,
) -> None:
    """A menubar item that also shows its keyboard shortcut (``key``, in the
    right-hand column) and an optional check mark (``selected``).  ``enabled``
    False greys it out (unselectable).  Runs ``action()`` once on click.  Call
    inside a ``begin_menu`` block."""
    clicked: bool
    clicked, _ = imgui.menu_item(label, key, selected, enabled)
    if clicked:
        action()


def toggle_fullscreen(window: "GLFWWindow", state: WindowState) -> None:
    """Flip between windowed and exclusive fullscreen on the primary monitor,
    saving/restoring the windowed geometry (mirrors the SuperBible ports)."""
    if state.fullscreen:
        glfw.set_window_monitor(
            window,
            # glfw's stub types `monitor` non-optional, but None IS the
            # documented value that selects windowed (non-fullscreen) mode.
            None,  # ty: ignore[invalid-argument-type]
            state.saved_x,
            state.saved_y,
            state.saved_w,
            state.saved_h,
            0,
        )
        state.fullscreen = False
    else:
        state.saved_x, state.saved_y = glfw.get_window_pos(window)
        state.saved_w, state.saved_h = glfw.get_window_size(window)
        monitor: _Pointer[_GLFWmonitor] | None = glfw.get_primary_monitor()
        if monitor is None:
            return
        # glfw's GLFWvidmode return type is not importable for annotation
        mode: typing.Any = glfw.get_video_mode(monitor)
        glfw.set_window_monitor(
            window,
            monitor,
            0,
            0,
            mode.size.width,
            mode.size.height,
            mode.refresh_rate,
        )
        state.fullscreen = True


def common_key(window: "GLFWWindow", state: WindowState, key: int, action: int) -> None:
    """Handle the keys every demo shares: Esc quits, F11 toggles fullscreen.
    Call it first from the demo's GLFW key callback, then handle the
    demo's own keys."""
    if action != glfw.PRESS:
        return
    if key == glfw.KEY_ESCAPE:
        glfw.set_window_should_close(window, True)
    elif key == glfw.KEY_F11:
        toggle_fullscreen(window, state)


# ---------------------------------------------------------------------------
# Frame steps.  The demo owns its loop and calls these in order each frame.
# ---------------------------------------------------------------------------


def begin_frame(
    impl: "GlfwRenderer",
    t_prev: float,
    target_framerate: int = 60,
) -> float:
    """Wait until ``1 / target_framerate`` seconds have passed since
    ``t_prev``, poll events, and start an ImGui frame.  Returns this frame's
    start time; pass it back as ``t_prev`` next frame.  Draw the menubar after
    this call and before :func:`clear_viewport`."""
    while glfw.get_time() < t_prev + 1.0 / target_framerate:
        pass
    t_start: float = glfw.get_time()
    glfw.poll_events()
    impl.process_inputs()
    imgui.new_frame()
    return t_start


def clear_viewport(window: "GLFWWindow") -> tuple[int, int]:
    """Set the viewport to the whole framebuffer and clear color + depth.
    Returns the framebuffer size ``(w, h)``."""
    w: int
    h: int
    w, h = glfw.get_framebuffer_size(window)
    GL.glViewport(0, 0, w, h)
    mask: int = GL.GL_COLOR_BUFFER_BIT | GL.GL_DEPTH_BUFFER_BIT
    GL.glClear(mask)
    return w, h


def end_frame(window: "GLFWWindow", impl: "GlfwRenderer") -> None:
    """Render this frame's ImGui draw data over the scene and swap buffers."""
    imgui.render()
    impl.render(imgui.get_draw_data())
    glfw.swap_buffers(window)


def shutdown() -> None:
    """Free the GL objects the pipelines registered, then terminate GLFW.
    Call once, after the loop exits."""
    _p.cleanup()
    glfw.terminate()


def _volume_edges(
    n: float,
    fa: float,
    fl: float,
    frr: float,
    ftt: float,
    fb: float,
    bl: float,
    brr: float,
    btt: float,
    bb: float,
) -> np.ndarray:
    """The 12 edges of a view volume (front face at z=n, back at z=fa) as a flat
    GL_LINES vertex array.  Shared by the frustum and the rectangular prism --
    they differ only in whether the front/back cross sections match."""
    edges: list[tuple[Point3, Point3]] = [
        ((fl, ftt, n), (frr, ftt, n)),
        ((frr, ftt, n), (frr, fb, n)),
        ((frr, fb, n), (fl, fb, n)),
        ((fl, fb, n), (fl, ftt, n)),
        ((bl, btt, fa), (brr, btt, fa)),
        ((brr, btt, fa), (brr, bb, fa)),
        ((brr, bb, fa), (bl, bb, fa)),
        ((bl, bb, fa), (bl, btt, fa)),
        ((fl, ftt, n), (bl, btt, fa)),
        ((frr, ftt, n), (brr, btt, fa)),
        ((fl, fb, n), (bl, bb, fa)),
        ((frr, fb, n), (brr, bb, fa)),
    ]
    verts: list[float] = []
    p0: Point3
    p1: Point3
    for p0, p1 in edges:
        verts += [float(p0[0]), float(p0[1]), float(p0[2])]
        verts += [float(p1[0]), float(p1[1]), float(p1[2])]
    return np.array(verts, dtype=np.float32)


def frustum_lines(f: Frustum) -> np.ndarray:
    """The perspective frustum outline: corners scale with -z by tan(fov/2), so
    the back face is larger than the front."""
    ft: float = -f.near_z * math.tan(math.radians(f.field_of_view) / 2.0)
    fr_: float = ft * f.aspect_ratio
    bt: float = -f.far_z * math.tan(math.radians(f.field_of_view) / 2.0)
    br: float = bt * f.aspect_ratio
    return _volume_edges(f.near_z, f.far_z, -fr_, fr_, ft, -ft, -br, br, bt, -bt)


def framebuffer_grid_lines(
    w_px: int,
    h_px: int,
    half_w: float,
    half_h: float,
    z_front: float = 1.0,
    z_back: float = -1.0,
) -> np.ndarray:
    """A ``w_px`` x ``h_px`` pixel grid drawn as GL_LINES on a front face
    (``z_front``) and a back face (``z_back``), with the four corner edges
    joining them -- the framebuffer-as-rectangular-prism wireframe.

    Unlike ``build_ground_vertices`` (a fixed 40x40 floor grid in the X-Z plane
    at y=-5), this is a *configurable* grid in the X-Y plane centred at the
    origin: cells span x in [-half_w, half_w], y in [-half_h, half_h].  Each
    cell is (2*half_w/w_px) x (2*half_h/h_px), so a 20x10 grid over +-10 x +-5
    has square 1x1 pixels.  The two faces plus the connectors let a per-frame
    scale morph it flat (z*0) -> prism (z*1) -> NDC (x,y scaled to +-1)."""
    verts: list[float] = []

    def face(zc: float) -> None:
        # vertical grid lines (constant x), spanning the full height
        i: int
        for i in range(w_px + 1):
            x: float = -half_w + (2.0 * half_w) * i / w_px
            verts.extend([x, -half_h, zc, x, half_h, zc])
        # horizontal grid lines (constant y), spanning the full width
        j: int
        for j in range(h_px + 1):
            y: float = -half_h + (2.0 * half_h) * j / h_px
            verts.extend([-half_w, y, zc, half_w, y, zc])

    face(z_front)
    face(z_back)
    sx: float
    sy: float
    for sx in (-half_w, half_w):  # four corner edges front <-> back
        for sy in (-half_h, half_h):
            verts.extend([sx, sy, z_front, sx, sy, z_back])
    return np.array(verts, dtype=np.float32)


# ---------------------------------------------------------------------------
# Panes.  A grapher is a pane: it draws into a rectangle of the framebuffer it
# is given, and the owner of the window runs the loop.  One pane over the whole
# framebuffer is a grapher by itself; two share a window.
# ---------------------------------------------------------------------------

#: A rectangle of the framebuffer, in pixels, origin at the bottom left (GL's):
#: ``(x, y, width, height)``.
Rect: typing.TypeAlias = tuple[int, int, int, int]

#: The colour every pane is cleared to.
PANE_CLEAR_COLOR: tuple[float, float, float, float] = (0.07, 0.07, 0.09, 1.0)


@dataclasses.dataclass(frozen=True)
class Pane:
    """A grapher that draws into a rectangle it is given: a handful of
    functions, usually closures over the grapher's state."""

    #: Draw one frame into the rectangle (already cleared, the viewport set).
    #: The bool says whether this pane has the cursor: only then does it read
    #: the mouse and the held keys.
    frame: typing.Callable[[Rect, bool], None]
    #: This grapher's own menus, drawn inside the window's menu bar.
    menus: typing.Callable[[], None]
    #: Its layers' ImGui windows.  Calls no GL.
    windows: typing.Callable[[], None]
    #: A key event: ``(key, action)``.
    on_key: typing.Callable[[int, int], None]
    #: The mouse wheel moved by this many steps while this pane had the cursor.
    on_scroll: typing.Callable[[float], None]
    #: Rebuild whatever was computed from state outside the grapher's own view
    #: (a plotted function whose meaning changed).
    invalidate: typing.Callable[[], None]
    #: Release what must be released while the GL context still exists.
    cleanup: typing.Callable[[], None]


def rect_contains(rect: Rect, x: float, y: float) -> bool:
    """Whether the framebuffer point ``(x, y)`` (origin bottom left) is in ``rect``.

    >>> rect_contains((100, 0, 50, 80), 120.0, 10.0)
    True
    >>> rect_contains((100, 0, 50, 80), 150.0, 10.0)
    False
    """
    return rect[0] <= x < rect[0] + rect[2] and rect[1] <= y < rect[1] + rect[3]


def run_panes(
    window: "GLFWWindow",
    impl: "GlfwRenderer",
    imguiio: imgui.IO,
    panes: typing.Sequence[Pane],
    layout: typing.Callable[[int, int], typing.Sequence[Rect]],
    windows: typing.Callable[[], None] | None = None,
) -> None:
    """Run the window's loop until it is closed, then clean up.

    Each frame: one menu bar (File, each pane's menus, View), the panes' ImGui
    windows and the owner's (``windows``), then each pane drawn into its
    rectangle.  ``layout`` gives the rectangles for a framebuffer of a given
    width and height, one per pane.

    Input goes to one pane, the active one: the pane under the cursor, or the
    last one that was while the cursor is over none.  A drag belongs to the pane
    it started in, so the active pane does not change while the left button is
    held.  Key events go to every pane.
    """
    win_state: WindowState = WindowState()
    active: int = 0
    was_down: bool = False
    rects: typing.Sequence[Rect] = ()

    def pane_under_cursor() -> int | None:
        """The pane whose rectangle holds the cursor, or None."""
        window_w: int
        window_h: int
        window_w, window_h = glfw.get_window_size(window)
        fb_w: int
        fb_h: int
        fb_w, fb_h = glfw.get_framebuffer_size(window)
        if not window_w or not window_h:
            return None
        cursor: tuple[float, float] = glfw.get_cursor_pos(window)
        # window coordinates have their origin at the top left; a rectangle's
        # is at the bottom left, in framebuffer pixels
        x: float = cursor[0] * fb_w / window_w
        y: float = fb_h - cursor[1] * fb_h / window_h
        index: int
        rect: Rect
        for index, rect in enumerate(rects):
            if rect_contains(rect, x, y):
                return index
        return None

    def on_key(
        window: "GLFWWindow",
        key: int,
        scancode: int,
        action: int,
        mods: int,
    ) -> None:
        common_key(window, win_state, key, action)
        pane: Pane
        for pane in panes:
            pane.on_key(key, action)

    # None is glfw's documented "clear and return the previous callback" value;
    # the stub types it as the callback, hence the suppression.
    prev_scroll: list[typing.Any] = [glfw.set_scroll_callback(window, None)]  # ty: ignore[invalid-argument-type]

    def on_scroll(win: "GLFWWindow", x_off: float, y_off: float) -> None:
        # imgui's own scroll callback runs first
        if prev_scroll[0] is not None:
            prev_scroll[0](win, x_off, y_off)
        if not imguiio.want_capture_mouse:
            panes[active].on_scroll(y_off)

    def menubar() -> None:
        if not imgui.begin_main_menu_bar():
            return
        if imgui.begin_menu("File", True):
            menu_action(
                "Quit",
                "Esc",
                lambda: glfw.set_window_should_close(window, True),
            )
            imgui.end_menu()
        pane: Pane
        for pane in panes:
            pane.menus()
        if imgui.begin_menu("View", True):
            menu_action(
                "Fullscreen",
                "F11",
                lambda: toggle_fullscreen(window, win_state),
                selected=win_state.fullscreen,
            )
            imgui.end_menu()
        imgui.end_main_menu_bar()

    GL.glClearColor(*PANE_CLEAR_COLOR)
    glfw.set_scroll_callback(window, on_scroll)
    # The key callback goes in after setup created the GlfwRenderer, so it
    # replaces imgui's key handling.
    glfw.set_key_callback(window, on_key)
    t_prev: float = glfw.get_time()
    while not glfw.window_should_close(window):
        t_prev = begin_frame(impl, t_prev)
        menubar()
        pane: Pane
        for pane in panes:
            pane.windows()
        if windows is not None:
            windows()
        w: int
        h: int
        w, h = glfw.get_framebuffer_size(window)
        rects = layout(w, h)
        down: bool = glfw.get_mouse_button(window, glfw.MOUSE_BUTTON_LEFT) == glfw.PRESS
        under: int | None = pane_under_cursor()
        if under is not None and not (down and was_down):
            active = under
        was_down = down
        index: int
        rect: Rect
        for index, (pane, rect) in enumerate(zip(panes, rects, strict=True)):
            # glClear ignores the viewport: the scissor keeps it to this pane
            GL.glViewport(*rect)
            with gl_state.enabled(GL.GL_SCISSOR_TEST):
                GL.glScissor(*rect)
                GL.glClear(GL.GL_COLOR_BUFFER_BIT | GL.GL_DEPTH_BUFFER_BIT)
            pane.frame(rect, index == active)
        end_frame(window, impl)
    for pane in panes:
        pane.cleanup()
    shutdown()


def place_next_window(anchor: tuple[float, float], width: float) -> None:
    """Give the next ImGui window the place and width it first opens with.

    ``anchor`` says which part of the display the window goes to, and which part
    of the window goes there: ``(0, 0)`` puts its top left corner at the top left
    (under the menu bar), ``(1, 1)`` its bottom right corner at the bottom right,
    ``(0.5, 1)`` the middle of its bottom edge at the middle of the bottom.  A
    window the user has moved stays where it was put.
    """
    margin: float = 20.0
    top: float = 40.0  # below the menu bar
    display: imgui.ImVec2 = imgui.get_io().display_size
    first_use: int = imgui.Cond_.first_use_ever.value
    imgui.set_next_window_pos(
        imgui.ImVec2(
            margin + (display.x - 2.0 * margin) * anchor[0],
            top + (display.y - top - margin) * anchor[1],
        ),
        first_use,
        imgui.ImVec2(anchor[0], anchor[1]),
    )
    imgui.set_next_window_size(imgui.ImVec2(width, 0.0), first_use)


def whole_framebuffer(w: int, h: int) -> typing.Sequence[Rect]:
    """The layout of a window with one pane.

    >>> whole_framebuffer(800, 600)
    [(0, 0, 800, 600)]
    """
    return [(0, 0, w, h)]
