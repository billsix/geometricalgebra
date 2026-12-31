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

"""One pipeline object for each shader program the graphers draw with.

A pipeline object is a shader program together with the locations of that
program's own uniforms and attributes, and nothing else: no vertex arrays (one
program draws many meshes) and no location that another program has.  Each
program has a class named for it, so a draw routine that reaches for a uniform
its program lacks is an attribute error to the type checker, where a shared
class with optional fields would hold ``-1`` and OpenGL would ignore the call.

Uniform fields begin ``u_`` and attribute fields ``attr_``.  The three
matrices stay three uniforms (``u_m``, ``u_v``, ``u_p``), which
:func:`gacalc.gl._pipeline.set_uniforms` writes from the matrix stacks.

The pattern is the one github.com/billsix/Programming3DComputerGraphics uses
from its demo 21 on (``TrianglePipeline``, ``GroundPipeline``).
"""

import dataclasses

import OpenGL.GL as GL

from gacalc.gl import _pipeline as _p


@dataclasses.dataclass(frozen=True)
class UniformColorPipeline:
    """``uniform_color.vert`` + ``passthrough.frag``: one color for the whole
    draw call, set through ``u_color``.  Lines, in both graphers."""

    program: int
    u_m: int
    u_v: int
    u_p: int
    u_color: int
    attr_position: int


def build_uniform_color_pipeline(shader_dir: str) -> UniformColorPipeline:
    """Compile the program from ``shader_dir`` and look up its locations."""
    program: int = _p.compile_program(
        "uniform_color.vert",
        "passthrough.frag",
        project="project_identity.glsl",
        shader_dir=shader_dir,
    )
    return UniformColorPipeline(
        program=program,
        u_m=GL.glGetUniformLocation(program, "mMatrix"),
        u_v=GL.glGetUniformLocation(program, "vMatrix"),
        u_p=GL.glGetUniformLocation(program, "pMatrix"),
        u_color=GL.glGetUniformLocation(program, "color"),
        attr_position=GL.glGetAttribLocation(program, "position"),
    )


@dataclasses.dataclass(frozen=True)
class PerVertexColorPipeline:
    """``per_vertex_color.vert`` + ``passthrough.frag``: each vertex carries its
    own color (``attr_color``).  The 3D grapher's unlit solid and its layers'
    colored meshes."""

    program: int
    u_m: int
    u_v: int
    u_p: int
    attr_position: int
    attr_color: int


def build_per_vertex_color_pipeline(shader_dir: str) -> PerVertexColorPipeline:
    """Compile the program from ``shader_dir`` and look up its locations."""
    program: int = _p.compile_program(
        "per_vertex_color.vert",
        "passthrough.frag",
        project="project_identity.glsl",
        shader_dir=shader_dir,
    )
    return PerVertexColorPipeline(
        program=program,
        u_m=GL.glGetUniformLocation(program, "mMatrix"),
        u_v=GL.glGetUniformLocation(program, "vMatrix"),
        u_p=GL.glGetUniformLocation(program, "pMatrix"),
        attr_position=GL.glGetAttribLocation(program, "position"),
        attr_color=GL.glGetAttribLocation(program, "color_in"),
    )


@dataclasses.dataclass(frozen=True)
class LitSurfacePipeline:
    """``lit_surface.vert`` + ``lit_surface.frag``: Blinn-Phong lighting per
    fragment, from a normal at each vertex (``attr_normal``), one light
    direction and one material color.  The 3D grapher's lit solid."""

    program: int
    u_m: int
    u_v: int
    u_p: int
    u_light_direction: int
    u_material_color: int
    u_shininess: int
    attr_position: int
    attr_normal: int


def build_lit_surface_pipeline(shader_dir: str) -> LitSurfacePipeline:
    """Compile the program from ``shader_dir`` and look up its locations."""
    program: int = _p.compile_program(
        "lit_surface.vert",
        "lit_surface.frag",
        project="project_identity.glsl",
        shader_dir=shader_dir,
    )
    return LitSurfacePipeline(
        program=program,
        u_m=GL.glGetUniformLocation(program, "mMatrix"),
        u_v=GL.glGetUniformLocation(program, "vMatrix"),
        u_p=GL.glGetUniformLocation(program, "pMatrix"),
        u_light_direction=GL.glGetUniformLocation(program, "light_direction"),
        u_material_color=GL.glGetUniformLocation(program, "material_color"),
        u_shininess=GL.glGetUniformLocation(program, "shininess"),
        attr_position=GL.glGetAttribLocation(program, "position"),
        attr_normal=GL.glGetAttribLocation(program, "normal_in"),
    )
