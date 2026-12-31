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

"""Context managers for the OpenGL calls that change what is current.

OpenGL keeps a current program, a current vertex array, current buffers and
textures and a current framebuffer, and a draw call uses whichever are current.
Each function here sets one for the length of a ``with`` block and puts it back
when the block ends, however it ends::

    with use_program(pipeline.program), bound_vertex_array(mesh.vao):
        GL.glUniform3f(pipeline.u_color, *color)
        GL.glDrawArrays(GL.GL_LINES, 0, mesh.count)
    # here no program is current, and the default vertex array is bound

They are the OpenGL analogue of a matrix stack's push and pop
(:func:`gacalc.gl.matrix_stack.push_matrix`): the ``finally`` runs whether the
block finishes or raises, so a draw routine that fails cannot leave its program
current for everything drawn later.

**A binding goes back to its default, not to what it was before:** program 0,
buffer 0, texture 0 on unit ``GL_TEXTURE0``, framebuffer 0, and for the vertex
array the window's default one (see :func:`make_default_vertex_array`).  So
**blocks of one kind do not nest**: leaving an inner ``use_program`` block
leaves no program current for the rest of the outer one.  Nothing checks this
at run time.

**A capability goes back to what it was** (:func:`enabled`, :func:`disabled`).
Capabilities have no one default: the 2D grapher draws with blending on and the
3D grapher with it off, and code that both of them call (the label renderer)
must leave each as it found it.

Calls that set a value (``glViewport``, ``glScissor``, ``glBlendFunc``,
``glPolygonOffset``) are not wrapped.
"""

import contextlib
import typing

import OpenGL.GL as GL

_default_vertex_array: int = 0


def make_default_vertex_array() -> int:
    """Create a vertex array, bind it, and make it the default that
    :func:`bound_vertex_array` goes back to.  Call it once, after the context
    is current.

    A core-profile context has no vertex array 0 to draw with, and Apple's
    driver refuses a draw or an attribute call made while 0 is bound (Mesa and
    NVIDIA let it pass).  So a window keeps one vertex array of its own bound
    whenever no mesh's is.
    """
    return set_default_vertex_array(GL.glGenVertexArrays(1))


def set_default_vertex_array(vertex_array: int) -> int:
    """Bind ``vertex_array`` and make it the default; returns it.  For a
    program that already made its own default vertex array."""
    global _default_vertex_array  # noqa: PLW0603  (one per GL context, like the context)
    _default_vertex_array = vertex_array
    GL.glBindVertexArray(vertex_array)
    return vertex_array


@contextlib.contextmanager
def use_program(program: int) -> typing.Generator[None]:
    """Make ``program`` current for the block; afterwards none is."""
    GL.glUseProgram(program)
    try:
        yield
    finally:
        GL.glUseProgram(0)


@contextlib.contextmanager
def bound_vertex_array(vertex_array: int) -> typing.Generator[None]:
    """Bind ``vertex_array`` for the block; afterwards the default one is bound."""
    GL.glBindVertexArray(vertex_array)
    try:
        yield
    finally:
        GL.glBindVertexArray(_default_vertex_array)


@contextlib.contextmanager
def bound_buffer(target: int, buffer: int) -> typing.Generator[None]:
    """Bind ``buffer`` to ``target`` for the block; afterwards 0 is bound to it.

    A vertex array remembers the buffer each of its attributes was pointed at
    (``glVertexAttribPointer``), so unbinding ``GL_ARRAY_BUFFER`` afterwards
    takes nothing away from it.  ``GL_ELEMENT_ARRAY_BUFFER`` is different: that
    binding belongs to the bound vertex array, so leave its block before the
    vertex array's only if the vertex array should lose its index buffer.
    """
    GL.glBindBuffer(target, buffer)
    try:
        yield
    finally:
        GL.glBindBuffer(target, 0)


@contextlib.contextmanager
def bound_texture(
    target: int,
    texture: int,
    unit: int = GL.GL_TEXTURE0,
) -> typing.Generator[None]:
    """Bind ``texture`` to ``target`` on texture unit ``unit`` for the block;
    afterwards 0 is bound there and ``GL_TEXTURE0`` is the active unit."""
    GL.glActiveTexture(unit)
    GL.glBindTexture(target, texture)
    try:
        yield
    finally:
        GL.glActiveTexture(unit)
        GL.glBindTexture(target, 0)
        GL.glActiveTexture(GL.GL_TEXTURE0)


@contextlib.contextmanager
def bound_framebuffer(target: int, framebuffer: int) -> typing.Generator[None]:
    """Bind ``framebuffer`` to ``target`` for the block; afterwards the
    window's framebuffer (0) is bound to it.  The viewport is not changed:
    set it for the framebuffer's size inside the block, and again after it."""
    GL.glBindFramebuffer(target, framebuffer)
    try:
        yield
    finally:
        GL.glBindFramebuffer(target, 0)


@contextlib.contextmanager
def enabled(*capabilities: int) -> typing.Generator[None]:
    """Turn each capability on for the block; afterwards each is as it was."""
    were_on: list[bool] = [bool(GL.glIsEnabled(each)) for each in capabilities]
    capability: int
    for capability in capabilities:
        GL.glEnable(capability)
    try:
        yield
    finally:
        was_on: bool
        for capability, was_on in zip(capabilities, were_on, strict=True):
            if not was_on:
                GL.glDisable(capability)


@contextlib.contextmanager
def disabled(*capabilities: int) -> typing.Generator[None]:
    """Turn each capability off for the block; afterwards each is as it was."""
    were_on: list[bool] = [bool(GL.glIsEnabled(each)) for each in capabilities]
    capability: int
    for capability in capabilities:
        GL.glDisable(capability)
    try:
        yield
    finally:
        was_on: bool
        for capability, was_on in zip(capabilities, were_on, strict=True):
            if was_on:
                GL.glEnable(capability)
